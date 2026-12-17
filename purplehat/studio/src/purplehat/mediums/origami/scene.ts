/**
 * "We compose experiences." in folded paper. One Canvas 2D renderer, two layouts (9:16 and a 16:9 recomposition).
 *
 * Story: one sheet of white paper (violet on the back, like kami) floats down onto a warm-white table. Its crease
 * pattern is drawn on in origami notation, then it folds itself into a small stage: the side and front skirts fold
 * down (the corners tuck in as box gussets) and lift the floor, the backdrop stands up, the wings and the header fold
 * forward into a proscenium. The camera comes round to look at it. Then everything unfolds, the sheet lies flat
 * again with the memory of its creases, and a knife travels along the PhE mark's centre lines: the lips of each cut
 * fold down and open onto a violet sheet underneath. Three punches knock the dots through to a blue sheet below.
 * The type is printed on the same paper: "We compose experiences."
 *
 * Units: one sheet unit ~ 1 px at zoom 1. The table is z = 0, z is up, +y is the front (towards the viewer).
 */
import TL from "./timeline.json";
import {
  type Cam, type CamBasis, type V2, type V3, type Xf,
  IDENT, add, apply, basis, bez, clamp01, compose, cross, dot, foldCurve, grainTile, hex, inOutCubic, inOutQuint, len, lerp, mix,
  mul, norm, outCubic, planeAffine, project, rgb, rotAbout, seg, smooth, sub, translate, trilaterate,
} from "./fold";
import { MARK, strokeLines } from "./mark";
import { WORDMARK, LOCKUPS } from "../../../phe/brand/phe-logo.js";

const FONT = "PheSans, 'DM Sans', Arial, sans-serif";
const DEG = Math.PI / 180;

// ------------------------------------------------------------------ palette

const COL = {
  table: hex("#F4F1EB"),
  paper: hex("#FFFFFF"),
  paperShade: hex("#B9B3C2"),
  violet: hex("#2A0D6E"),
  violetLit: hex("#43278F"),
  violetShade: hex("#150A33"),
  blue: hex("#2563EB"),
  ink: hex("#1A1033"),
};

// light: up, to the left and behind the stage (shadows fall forward and to the right)
const LIGHT = norm([-0.42, -0.5, 0.86]);

// ------------------------------------------------------------------ the sheet (sheet units)

const SW = 330; // half width
const PW = 250; // platform half width
const SK = 80; // skirt depth
const VT = -550; // top edge
const VH = -480; // header crease
const VB = -250; // backdrop crease
const VF = 465; // front crease
const VBOT = 545; // bottom edge

type PanelId = "plat" | "L" | "R" | "F" | "B" | "wingL" | "wingR" | "header";
const POLY: Record<PanelId, V2[]> = {
  plat: [[-PW, VB], [PW, VB], [PW, VF], [-PW, VF]],
  L: [[-SW, VB], [-PW, VB], [-PW, VF], [-SW, VF]],
  R: [[PW, VB], [SW, VB], [SW, VF], [PW, VF]],
  F: [[-PW, VF], [PW, VF], [PW, VBOT], [-PW, VBOT]],
  B: [[-PW, VH], [PW, VH], [PW, VB], [-PW, VB]],
  wingL: [[-SW, VH], [-PW, VH], [-PW, VB], [-SW, VB]],
  wingR: [[PW, VH], [SW, VH], [SW, VB], [PW, VB]],
  header: [[-SW, VT], [SW, VT], [SW, VH], [-SW, VH]],
};

/** crease pattern in origami notation: valley folds dashed, mountain folds dash-dot, cuts solid */
type CreaseKind = "valley" | "mountain" | "cut";
const CREASES: Array<{ a: V2; b: V2; kind: CreaseKind; group: number }> = [
  // skirts fold down (seen from the top: mountain folds)
  { a: [-PW, VB], b: [-PW, VF], kind: "mountain", group: 0 },
  { a: [PW, VB], b: [PW, VF], kind: "mountain", group: 0 },
  { a: [-PW, VF], b: [PW, VF], kind: "mountain", group: 0 },
  { a: [-PW, VF], b: [-PW, VBOT], kind: "mountain", group: 1 },
  { a: [PW, VF], b: [PW, VBOT], kind: "mountain", group: 1 },
  { a: [-SW, VF], b: [-PW, VF], kind: "mountain", group: 1 },
  { a: [PW, VF], b: [SW, VF], kind: "mountain", group: 1 },
  // gussets
  { a: [-PW, VF], b: [-SW, VBOT], kind: "valley", group: 1 },
  { a: [PW, VF], b: [SW, VBOT], kind: "valley", group: 1 },
  // backdrop stands up
  { a: [-PW, VB], b: [PW, VB], kind: "valley", group: 2 },
  { a: [-SW, VB], b: [-PW, VB], kind: "cut", group: 2 },
  { a: [PW, VB], b: [SW, VB], kind: "cut", group: 2 },
  // wings + header fold forward
  { a: [-PW, VH], b: [-PW, VB], kind: "valley", group: 3 },
  { a: [PW, VH], b: [PW, VB], kind: "valley", group: 3 },
  { a: [-PW, VH], b: [PW, VH], kind: "valley", group: 3 },
  { a: [-SW, VH], b: [-PW, VH], kind: "cut", group: 3 },
  { a: [PW, VH], b: [SW, VH], kind: "cut", group: 3 },
];

// ------------------------------------------------------------------ layout specs

export interface Spec {
  name: "9x16" | "16x9";
  W: number;
  H: number;
  camFlat: Cam;
  camStage: Cam;
  camStageEnd: Cam;
  /** final camera: zoom (px per unit) and the sheet point at the frame centre */
  end: { zoom: number; uc: number; vc: number; lockLeft: number; lockTop: number; k: number; tagX: number; tagBase: number[]; tagSize: number; urlX: number; urlBase: number };
}

const camBase = (W: number, H: number): Omit<Cam, "target" | "elev" | "azim" | "zoom"> => ({ dist: 2600, cx: W / 2, cy: H / 2 });

/** 9:16: the end card follows the kit's endCardLayout (primary lockup 600 px at left 90, top 560) */
const k916 = 600 / 438.99;
const tagBase916 = Math.round((560 + 250.55 * k916 + 51 * k916 * 2.3 + 76 * 0.7) / 8) * 8;
export const SPEC_9x16: Spec = {
  name: "9x16",
  W: 1080,
  H: 1920,
  camFlat: { ...camBase(1080, 1920), target: [0, -2.5, 0], elev: 90 * DEG, azim: 0, zoom: 1.34 },
  camStage: { ...camBase(1080, 1920), target: [0, -60, 120], elev: 31 * DEG, azim: 24 * DEG, zoom: 1.2, cy: 1010 },
  camStageEnd: { ...camBase(1080, 1920), target: [0, -60, 120], elev: 27 * DEG, azim: 13 * DEG, zoom: 1.26, cy: 1010 },
  end: { zoom: 2.278, uc: 0, vc: 105.6, lockLeft: 90, lockTop: 560, k: k916, tagX: 90 + 0.75 * k916, tagBase: [tagBase916, tagBase916 + 88], tagSize: 76, urlX: 90 + 0.75 * k916, urlBase: Math.round((1920 - 420 - 56) / 8) * 8 },
};

/** 16:9 recomposition: the lockup on the left, the tagline in a second column, framed by the side creases */
const k169 = 1.17;
export const SPEC_16x9: Spec = {
  name: "16x9",
  W: 1920,
  H: 1080,
  camFlat: { ...camBase(1920, 1080), target: [0, -2.5, 0], elev: 90 * DEG, azim: 0, zoom: 0.84 },
  camStage: { ...camBase(1920, 1080), target: [0, -90, 120], elev: 29 * DEG, azim: 26 * DEG, zoom: 1.06, cy: 560 },
  camStageEnd: { ...camBase(1920, 1080), target: [0, -90, 120], elev: 25 * DEG, azim: 14 * DEG, zoom: 1.1, cy: 560 },
  end: { zoom: 2.6, uc: 0, vc: 100, lockLeft: 430, lockTop: 540 - (250.55 * k169) / 2, k: k169, tagX: 1060, tagBase: [520, 608], tagSize: 76, urlX: 1062, urlBase: 712 },
};

// ------------------------------------------------------------------ fold state per frame

interface FoldState {
  aL: number; aR: number; aF: number; gus: number; back: number; wings: number; header: number;
  /** the sheet's float down at the start: height, spin, drift */
  drop: { z: number; rot: number; dx: number; dy: number };
}

const RES = 3.2 * DEG; // crease memory once unfolded
const TF = TL.fold, TU = TL.unfold;

function foldState(f: number): FoldState {
  // folding (0..1 each, with springback)
  const fL = foldCurve(f, TF.L[0], TF.L[1]);
  const fR = foldCurve(f, TF.R[0], TF.R[1]);
  const fF = foldCurve(f, TF.F[0], TF.F[1]);
  const fG = smooth(seg(f, TF.gusset[0], TF.gusset[1]));
  const fB = foldCurve(f, TF.back[0], TF.back[1], { antic: 0.07, over: 0.05, settle: 16 });
  const fW = foldCurve(f, TF.wings[0], TF.wings[1]);
  const fH = foldCurve(f, TF.header[0], TF.header[1]);
  // unfolding (1 -> residual)
  const uEase = bez(0.5, 0, 0.2, 1);
  const uH = uEase(seg(f, TU.header[0], TU.header[1]));
  const uW = uEase(seg(f, TU.wings[0], TU.wings[1]));
  const uB = uEase(seg(f, TU.back[0], TU.back[1]));
  const uG = smooth(seg(f, TU.gusset[0], TU.gusset[1]));
  const uS = uEase(seg(f, TU.skirts[0], TU.skirts[1]));
  const was = f >= TU.header[0];
  const span = (folded: number, done: number, target: number) => (was ? lerp(target, RES, done) : folded * target);
  const skirtHold = (x: number) => span(x, uS, 90 * DEG);
  // the sheet floats down: a slow sideways drift, a last-moment flatten, and a small slide on the air cushion
  const tl = f - TL.land;
  let z = 0, rot = 0, dx = 0, dy = 0;
  if (tl < 0) {
    const u = clamp01(f / TL.land);
    const e = 1 - outCubic(u);
    z = 760 * e;
    rot = -7 * DEG * e;
    dx = -46 * e + 8 * Math.sin(u * 3.1) * e;
    dy = -30 * e;
  } else if (tl < 12) {
    const u = tl / 12;
    dx = 5 * outCubic(u);
    dy = 3 * outCubic(u);
    rot = 0.35 * DEG * outCubic(u);
  } else {
    dx = 5;
    dy = 3;
    rot = 0.35 * DEG;
  }
  return {
    aL: skirtHold(fL), aR: skirtHold(fR), aF: skirtHold(fF),
    gus: was ? 1 - uG : fG,
    back: span(fB, uB, 90 * DEG),
    wings: span(fW, uW, 78 * DEG),
    header: span(fH, uH, 90 * DEG),
    drop: { z, rot, dx, dy },
  };
}

// ------------------------------------------------------------------ geometry

interface Face {
  id: string;
  uv: V2[];
  w: V3[];
  /** true for faces that receive the backdrop's cast shadow */
  floor?: boolean;
}

function zRot(a: number): Xf {
  return rotAbout([0, 0, 0], [0, 0, 1], a);
}

function buildFaces(st: FoldState): { faces: Face[]; xf: Record<PanelId, Xf>; zP: number } {
  const base = compose(translate([st.drop.dx, st.drop.dy, st.drop.z]), zRot(st.drop.rot));
  const lift = SK * Math.sin(Math.min(Math.min(st.aL, st.aR, st.aF), 90 * DEG));
  const plat = compose(base, translate([0, 0, lift]));
  const L = compose(plat, rotAbout([-PW, 0, 0], [0, 1, 0], -st.aL));
  const R = compose(plat, rotAbout([PW, 0, 0], [0, 1, 0], st.aR));
  const F = compose(plat, rotAbout([0, VF, 0], [1, 0, 0], -st.aF));
  const B = compose(plat, rotAbout([0, VB, 0], [1, 0, 0], -st.back));
  const wingL = compose(B, rotAbout([-PW, 0, 0], [0, 1, 0], st.wings));
  const wingR = compose(B, rotAbout([PW, 0, 0], [0, 1, 0], -st.wings));
  const header = compose(B, rotAbout([0, VH, 0], [1, 0, 0], -st.header));
  const xf: Record<PanelId, Xf> = { plat, L, R, F, B, wingL, wingR, header };
  const faces: Face[] = [];
  (Object.keys(POLY) as PanelId[]).forEach((id) => {
    faces.push({ id, uv: POLY[id], w: POLY[id].map(([u, v]) => apply(xf[id], [u, v, 0])), floor: id === "plat" });
  });
  // gussets at the two front corners: two triangles hinged to the side skirt and the front skirt, sharing the
  // diagonal; their free corner is found by trilateration, then the closed fin wraps flat against the side skirt
  for (const sx of [-1, 1]) {
    const P0: V2 = [sx * PW, VF], A: V2 = [sx * SW, VF], C: V2 = [sx * SW, VBOT], D: V2 = [sx * PW, VBOT];
    const side = sx < 0 ? L : R;
    const p0 = apply(plat, [P0[0], P0[1], 0]);
    const a = apply(side, [A[0], A[1], 0]);
    const d = apply(F, [D[0], D[1], 0]);
    const out = norm([sx, 1, 0]);
    let X: V3;
    const sol = len(sub(a, d)) > 0.5 ? trilaterate(p0, a, d, Math.hypot(SK, SK), SK, SK) : null;
    if (sol) {
      X = dot(sub(sol[0], p0), out) >= dot(sub(sol[1], p0), out) ? sol[0] : sol[1];
    } else {
      X = add(a, mul(out, SK));
    }
    // wrap the fin back along the side skirt
    if (st.gus > 0) {
      const ax = norm(sub(p0, a));
      const ang = -sx * 135 * DEG * inOutCubic(clamp01(st.gus));
      X = apply(rotAbout(a, ax, ang), X);
    }
    faces.push({ id: `gA${sx}`, uv: [P0, A, C], w: [p0, a, X] });
    faces.push({ id: `gD${sx}`, uv: [P0, D, C], w: [p0, d, X] });
  }
  return { faces, xf, zP: lift + st.drop.z };
}

// ------------------------------------------------------------------ shading

function topNormal(f: Face): V3 {
  const [a, b, c] = f.w;
  const n = norm(cross(sub(b, a), sub(c, a)));
  const s = (f.uv[1][0] - f.uv[0][0]) * (f.uv[2][1] - f.uv[0][1]) - (f.uv[1][1] - f.uv[0][1]) * (f.uv[2][0] - f.uv[0][0]);
  return s >= 0 ? n : mul(n, -1);
}
const lambert = (n: V3) => {
  const a = 0.5, d = 0.5;
  return (a + d * Math.max(0, dot(n, LIGHT))) / (a + d * LIGHT[2]);
};
function paperColour(I: number, back: boolean): string {
  if (back) return rgb(I >= 1 ? mix(COL.violet, COL.violetLit, clamp01((I - 1) * 2.2)) : mix(COL.violet, COL.violetShade, clamp01((1 - I) * 1.25)));
  return rgb(I >= 1 ? COL.paper : mix(COL.paper, COL.paperShade, clamp01((1 - I) * 1.15)));
}

// ------------------------------------------------------------------ canvases

let scratch: Record<string, HTMLCanvasElement> = {};
function canvasFor(name: string, W: number, H: number) {
  const k = `${name}:${W}x${H}`;
  if (!scratch[k]) {
    const c = document.createElement("canvas");
    c.width = W;
    c.height = H;
    scratch[k] = c;
  }
  const c = scratch[k];
  const g = c.getContext("2d")!;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.clearRect(0, 0, W, H);
  return { c, g };
}

function polyPath(g: CanvasRenderingContext2D, pts: Array<V2 | V3>) {
  g.beginPath();
  pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
  g.closePath();
}

/** fill the current clip with a grain tile, mapped through the affine uv -> screen */
function grainFill(g: CanvasRenderingContext2D, tile: HTMLCanvasElement, aff: number[], alpha: number, uvScale: number, off: V2) {
  const pat = g.createPattern(tile, "repeat")!;
  g.save();
  g.globalAlpha = alpha;
  g.setTransform(aff[0] * uvScale, aff[1] * uvScale, aff[2] * uvScale, aff[3] * uvScale, aff[4], aff[5]);
  g.translate(off[0], off[1]);
  g.fillStyle = pat;
  g.fillRect(-4000, -4000, 8000, 8000);
  g.restore();
}

/** uv -> screen affine for a face, from three of its vertices */
function faceAffine(cb: CamBasis, f: Face): number[] {
  // pick the three vertices spanning the largest uv area for stability
  const n = f.uv.length;
  let best = [0, 1, 2], area = 0;
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) for (let k = j + 1; k < n; k++) {
    const a = Math.abs((f.uv[j][0] - f.uv[i][0]) * (f.uv[k][1] - f.uv[i][1]) - (f.uv[j][1] - f.uv[i][1]) * (f.uv[k][0] - f.uv[i][0]));
    if (a > area) {
      area = a;
      best = [i, j, k];
    }
  }
  const [i, j, k] = best;
  const s0 = project(cb, f.w[i]), s1 = project(cb, f.w[j]), s2 = project(cb, f.w[k]);
  const u0 = f.uv[i], u1 = f.uv[j], u2 = f.uv[k];
  // solve [a c e; b d f] * [u v 1]^T = screen for the three points
  const du1 = u1[0] - u0[0], dv1 = u1[1] - u0[1], du2 = u2[0] - u0[0], dv2 = u2[1] - u0[1];
  const det = du1 * dv2 - du2 * dv1;
  const dx1 = s1[0] - s0[0], dy1 = s1[1] - s0[1], dx2 = s2[0] - s0[0], dy2 = s2[1] - s0[1];
  const a = (dx1 * dv2 - dx2 * dv1) / det, c = (dx2 * du1 - dx1 * du2) / det;
  const b = (dy1 * dv2 - dy2 * dv1) / det, d = (dy2 * du1 - dy1 * du2) / det;
  const e = s0[0] - a * u0[0] - c * u0[1], ff = s0[1] - b * u0[0] - d * u0[1];
  return [a, b, c, d, e, ff];
}

// ------------------------------------------------------------------ camera per frame

function lerpCam(a: Cam, b: Cam, u: number): Cam {
  return {
    target: [lerp(a.target[0], b.target[0], u), lerp(a.target[1], b.target[1], u), lerp(a.target[2], b.target[2], u)],
    elev: lerp(a.elev, b.elev, u),
    azim: lerp(a.azim, b.azim, u),
    dist: lerp(a.dist, b.dist, u),
    zoom: Math.exp(lerp(Math.log(a.zoom), Math.log(b.zoom), u)),
    cx: lerp(a.cx, b.cx, u),
    cy: lerp(a.cy, b.cy, u),
    roll: lerp(a.roll ?? 0, b.roll ?? 0, u),
  };
}

function endCam(sp: Spec, zP: number): Cam {
  return { target: [sp.end.uc, sp.end.vc, zP], elev: 90 * DEG, azim: 0, dist: 2600, zoom: sp.end.zoom, cx: sp.W / 2, cy: sp.H / 2 };
}

function cameraAt(sp: Spec, f: number, zP: number): Cam {
  const flat = { ...sp.camFlat };
  if (f < TL.tiltIn[0]) {
    // a slow settle as the sheet lands
    const u = seg(f, 0, TL.tiltIn[0]);
    return { ...flat, zoom: flat.zoom * (1 + 0.035 * (1 - outCubic(u))) };
  }
  if (f < TL.tiltIn[1]) return lerpCam(flat, sp.camStage, inOutQuint(seg(f, TL.tiltIn[0], TL.tiltIn[1])));
  if (f < TL.tiltOut[0]) return lerpCam(sp.camStage, sp.camStageEnd, smooth(seg(f, TL.tiltIn[1], TL.tiltOut[0])));
  const back = { ...flat, target: [0, -2.5, zP] as V3 };
  if (f < TL.tiltOut[1]) return lerpCam(sp.camStageEnd, back, inOutQuint(seg(f, TL.tiltOut[0], TL.tiltOut[1])));
  return lerpCam(back, endCam(sp, zP), bez(0.6, 0, 0.15, 1)(seg(f, TL.push[0], TL.push[1])));
}

// ------------------------------------------------------------------ the mark, cut and folded open

const LIPS_DUR = 13;
const LIPS_LAG = 3;
function markPlace(sp: Spec) {
  // sheet units per logo unit, and where the logo origin sits on the sheet
  const q = sp.end.k / sp.end.zoom;
  const u0 = sp.end.uc + (sp.end.lockLeft - sp.W / 2) / sp.end.zoom;
  const v0 = sp.end.vc + (sp.end.lockTop - sp.H / 2) / sp.end.zoom;
  return { q, u0, v0 };
}

type StrokeId = keyof typeof TL.cuts;
/** lip angle (0..pi/2) at arc length s along a stroke */
function lipAngle(id: StrokeId, s: number, L: number, f: number) {
  const [c0, c1] = TL.cuts[id];
  const at = c0 + (c1 - c0) * (s / L) + LIPS_LAG;
  return (Math.PI / 2) * bez(0.45, 0, 0.2, 1)(seg(f, at, at + LIPS_DUR));
}

function drawMark(g: CanvasRenderingContext2D, sp: Spec, aff: number[], f: number, pxPerUnit: number) {
  const { q, u0, v0 } = markPlace(sp);
  const lines = strokeLines();
  const W2 = MARK.w / 2;
  if (f < TL.cuts.P[0] - 1) return;
  g.save();
  // logo units -> screen
  g.setTransform(aff[0], aff[1], aff[2], aff[3], aff[4], aff[5]);
  g.translate(u0, v0);
  g.scale(q, q);
  const px = 1 / (pxPerUnit * q); // one screen px in logo units
  const allOpen = f >= TL.cuts["E-bowl"][1] + LIPS_LAG + LIPS_DUR + 1;
  const pressed = clamp01(seg(f, TL.punch.P - 4, TL.punch.P + 2));
  if (!allOpen) {
    // 1. lips (white paper folding down into the cut), shaded by their tilt
    for (const st of lines) {
      const id = st.id as StrokeId;
      const head = st.len * seg(f, TL.cuts[id][0], TL.cuts[id][1]);
      if (head <= 0) continue;
      const th = st.pts.map((p) => (p.s <= head ? lipAngle(id, p.s, st.len, f) : 0));
      for (const side of [1, -1]) {
        for (let i = 0; i < st.pts.length - 1; i++) {
          const a = st.pts[i], b = st.pts[i + 1];
          const ta = th[i], tb = th[i + 1];
          if (ta <= 0.001 && tb <= 0.001) continue;
          const ha = W2 * (1 - Math.cos(ta)), hb = W2 * (1 - Math.cos(tb));
          // tilted normal: towards the cut centre (screen y down == world +y)
          const tm = (ta + tb) / 2;
          const nx = -side * a.n[0] * Math.sin(tm), ny = -side * a.n[1] * Math.sin(tm);
          const I = lambert([nx, ny, Math.cos(tm)]);
          g.fillStyle = paperColour(I, false);
          g.beginPath();
          g.moveTo(a.p[0] + side * a.n[0] * W2, a.p[1] + side * a.n[1] * W2);
          g.lineTo(b.p[0] + side * b.n[0] * W2, b.p[1] + side * b.n[1] * W2);
          g.lineTo(b.p[0] + side * b.n[0] * hb, b.p[1] + side * b.n[1] * hb);
          g.lineTo(a.p[0] + side * a.n[0] * ha, a.p[1] + side * a.n[1] * ha);
          g.closePath();
          g.fill();
          g.strokeStyle = g.fillStyle;
          g.lineWidth = px * 0.6;
          g.stroke();
        }
      }
      // petals at the two ends (radial cuts, like a pencil pushed through)
      const ends: Array<[number, number]> = [[0, -1], [st.pts.length - 1, 1]];
      for (const [i, dir] of ends) {
        const t = th[i];
        if (t <= 0.001) continue;
        const p = st.pts[i];
        const tx = p.n[1] * dir, ty = -p.n[0] * dir; // outward tangent
        const a0 = Math.atan2(ty, tx);
        const N = 6, r0 = W2 * (1 - Math.cos(t));
        for (let k = 0; k < N; k++) {
          const aa = a0 - Math.PI / 2 + (Math.PI * k) / N, ab = a0 - Math.PI / 2 + (Math.PI * (k + 1)) / N, am = (aa + ab) / 2;
          const I = lambert([-Math.cos(am) * Math.sin(t), -Math.sin(am) * Math.sin(t), Math.cos(t)]);
          g.fillStyle = paperColour(I, false);
          g.beginPath();
          g.arc(p.p[0], p.p[1], W2, aa + 0.012, ab - 0.012);
          g.arc(p.p[0], p.p[1], Math.max(0.01, r0), ab - 0.012, aa + 0.012, true);
          g.closePath();
          g.fill();
        }
      }
    }
  }
  // 2. the opening: violet paper below, variable width while the lips fold
  const violetPath = new Path2D();
  g.lineCap = "round";
  g.strokeStyle = rgb(COL.violet);
  g.fillStyle = rgb(COL.violet);
  if (allOpen) {
    for (const st of lines) violetPath.addPath(new Path2D(st.d));
    g.lineWidth = MARK.w;
    g.stroke(violetPath);
  } else {
    for (const st of lines) {
      const id = st.id as StrokeId;
      const head = st.len * seg(f, TL.cuts[id][0], TL.cuts[id][1]);
      if (head <= 0) continue;
      for (let i = 0; i < st.pts.length - 1; i++) {
        const a = st.pts[i], b = st.pts[i + 1];
        if (a.s > head) break;
        const ha = W2 * (1 - Math.cos(lipAngle(id, a.s, st.len, f))), hb = W2 * (1 - Math.cos(lipAngle(id, b.s, st.len, f)));
        const h = (ha + hb) / 2;
        if (h < px * 0.3) continue;
        g.lineWidth = 2 * h;
        g.beginPath();
        g.moveTo(a.p[0], a.p[1]);
        g.lineTo(b.p[0], b.p[1]);
        g.stroke();
      }
      // the knife line, ahead of the opening
      g.save();
      g.lineWidth = px * 1.5;
      g.strokeStyle = rgb(COL.ink, 0.85);
      g.beginPath();
      let started = false;
      for (const p of st.pts) {
        if (p.s > head) break;
        if (!started) g.moveTo(p.p[0], p.p[1]);
        else g.lineTo(p.p[0], p.p[1]);
        started = true;
      }
      g.stroke();
      g.restore();
    }
  }
  // 3. the edge of the white sheet throws a hairline shadow into the opening, until the punch presses the stack flat
  const shade = (1 - pressed) * clamp01(seg(f, TL.cuts.P[0] + 6, TL.cuts.P[0] + 16));
  if (shade > 0 && allOpen) {
    g.save();
    g.clip(strokeOutline(lines));
    g.globalAlpha = 0.5 * shade;
    g.lineWidth = MARK.w;
    g.strokeStyle = rgb(COL.violetShade);
    g.translate(-3.2 * px, -3.2 * px);
    g.globalCompositeOperation = "source-over";
    // draw the shadow as (opening) minus (opening shifted towards the light)
    g.restore();
  }
  g.restore();
}

let outlineCache: Path2D | null = null;
function strokeOutline(lines: ReturnType<typeof strokeLines>) {
  if (outlineCache) return outlineCache;
  const p = new Path2D();
  for (const st of lines) p.addPath(new Path2D(st.d));
  outlineCache = p;
  return p;
}

// ------------------------------------------------------------------ punched dots and their chads

const DOT_IDS = ["P", "h", "E"] as const;
function drawHoles(g: CanvasRenderingContext2D, sp: Spec, aff: number[], f: number) {
  const { q, u0, v0 } = markPlace(sp);
  g.save();
  g.setTransform(aff[0], aff[1], aff[2], aff[3], aff[4], aff[5]);
  g.translate(u0, v0);
  g.scale(q, q);
  for (const d of MARK.dots) {
    const fp = TL.punch[d.id];
    if (f < fp - 6) continue;
    if (f < fp) {
      // the die presses in: a ring, and the disc inside darkens a touch
      const u = seg(f, fp - 6, fp);
      g.strokeStyle = rgb(COL.ink, 0.35 * smooth(u));
      g.lineWidth = 1.2;
      g.beginPath();
      g.arc(d.x, d.y, d.r, 0, Math.PI * 2);
      g.stroke();
      g.fillStyle = rgb(COL.ink, 0.06 * u);
      g.fill();
      continue;
    }
    g.fillStyle = rgb(COL.blue);
    g.beginPath();
    g.arc(d.x, d.y, d.r, 0, Math.PI * 2);
    g.fill();
    // a crescent of shadow from the hole's upper-left wall, fading as the stack settles
    const sh = 1 - seg(f, fp + 4, fp + 30);
    if (sh > 0) {
      g.save();
      g.clip();
      g.fillStyle = rgb(hex("#0B2A7A"), 0.55 * sh);
      g.beginPath();
      g.rect(d.x - 40, d.y - 40, 80, 80);
      g.arc(d.x + 2.4, d.y + 2.4, d.r, 0, Math.PI * 2, true);
      g.fill();
      g.restore();
    }
  }
  g.restore();
}

function drawChads(g: CanvasRenderingContext2D, sp: Spec, cb: CamBasis, f: number, zP: number, shadowPass: boolean) {
  const { q, u0, v0 } = markPlace(sp);
  DOT_IDS.forEach((id, i) => {
    const d = MARK.dots.find((x) => x.id === id)!;
    const fp = TL.punch[id];
    const t = f - fp;
    if (t < 0 || t > 22) return;
    const u = t / 22;
    const c0: V3 = [u0 + d.x * q, v0 + d.y * q, zP];
    const r = d.r * q;
    // the chad leaps up towards the lens, drifting out and tumbling
    const dirs: V2[] = [[-0.8, -0.6], [0.35, -1], [1, -0.45]];
    const dr = dirs[i];
    const z = 1900 * Math.pow(u, 1.25) + 30 * Math.sin(Math.min(1, u * 6) * Math.PI) * (1 - u);
    const c: V3 = [c0[0] + dr[0] * 170 * outCubic(u), c0[1] + dr[1] * 170 * outCubic(u), c0[2] + z];
    const axis = norm([dr[1], -dr[0], 0.2]);
    const ang = (1.6 + 0.4 * i) * Math.PI * outCubic(u) + 0.2;
    const R = rotAbout([0, 0, 0], axis, ang);
    const rim: V3[] = [];
    for (let k = 0; k < 28; k++) {
      const a = (k / 28) * Math.PI * 2;
      rim.push(add(c, apply(R, [r * Math.cos(a), r * Math.sin(a), 0])));
    }
    if (shadowPass) {
      // shadow on the sheet, along the light, softening with height
      const hgt = c[2] - zP;
      const pts = rim.map((p) => project(cb, sub(p, mul(LIGHT, (p[2] - zP) / LIGHT[2]))));
      g.save();
      g.filter = `blur(${(1 + hgt * 0.012 * cb.F / 2600).toFixed(1)}px)`;
      g.fillStyle = rgb(COL.ink, 0.22 * Math.max(0, 1 - hgt / 900));
      polyPath(g, pts);
      g.fill();
      g.restore();
      return;
    }
    const n = applyDirSafe(R, [0, 0, 1]);
    const toCam = sub(cb.C, c);
    const top = dot(n, toCam) > 0;
    const I = lambert(top ? n : mul(n, -1));
    const pts = rim.map((p) => project(cb, p));
    if (pts.some((p) => p[2] < 50)) return;
    g.fillStyle = paperColour(I, !top);
    polyPath(g, pts);
    g.fill();
    // the paper's thickness: a hairline of the other colour on the rim
    g.strokeStyle = top ? rgb(COL.violet, 0.8) : rgb(COL.paper, 0.6);
    g.lineWidth = 1;
    g.stroke();
  });
}
const applyDirSafe = (x: Xf, v: V3): V3 => {
  const p = apply(x, v), o = apply(x, [0, 0, 0]);
  return norm(sub(p, o));
};

// ------------------------------------------------------------------ type, printed on the sheet

function revealLine(g: CanvasRenderingContext2D, text: string, x: number, base: number, size: number, f: number, start: number, opts: { tracking?: number; weight?: number; colour?: string }) {
  const u = bez(0.2, 0.9, 0.25, 1)(seg(f, start, start + 14));
  if (u <= 0) return;
  g.save();
  g.beginPath();
  g.rect(x - 20, base - size * 1.05, 2000, size * 1.38);
  g.clip();
  g.font = `${opts.weight ?? 500} ${size}px ${FONT}`;
  (g as unknown as { letterSpacing: string }).letterSpacing = `${(opts.tracking ?? 0) * size}px`;
  g.fillStyle = opts.colour ?? rgb(COL.violet);
  g.textBaseline = "alphabetic";
  g.fillText(text, x, base + (1 - u) * size * 1.2);
  g.restore();
}

function drawWordmark(g: CanvasRenderingContext2D, sp: Spec, f: number) {
  const W = LOCKUPS.primary.words[0];
  const k = sp.end.k;
  const x = sp.end.lockLeft + W.x * k, y = sp.end.lockTop + W.y * k;
  const u = bez(0.2, 0.9, 0.25, 1)(seg(f, TL.end.word, TL.end.word + 14));
  if (u <= 0) return;
  const cap = 100 * W.k * k;
  g.save();
  g.beginPath();
  g.rect(x - 10, y - cap * 1.15, 1400, cap * 1.5);
  g.clip();
  g.translate(x, y + (1 - u) * cap * 1.3);
  g.scale(W.k * k, W.k * k);
  g.fillStyle = rgb(COL.violet);
  g.fill(new Path2D(WORDMARK.texts["PurpleHat Events"].d));
  g.restore();
}

// ------------------------------------------------------------------ crease lines

function drawCreasePattern(g: CanvasRenderingContext2D, aff: number[], f: number, scale: number) {
  const fade = 1 - smooth(seg(f, TF.L[0] - 2, TF.L[0] + 12));
  if (fade <= 0) return;
  g.save();
  g.setTransform(aff[0], aff[1], aff[2], aff[3], aff[4], aff[5]);
  const px = 1 / scale;
  CREASES.forEach((c, i) => {
    const t0 = TL.creases[c.group] + (i % 3) * 2;
    const u = bez(0.4, 0, 0.2, 1)(seg(f, t0, t0 + 10));
    if (u <= 0) return;
    const bx = c.a[0] + (c.b[0] - c.a[0]) * u, by = c.a[1] + (c.b[1] - c.a[1]) * u;
    g.strokeStyle = rgb(COL.violet, 0.9 * fade);
    g.lineWidth = (c.kind === "cut" ? 2.2 : 1.8) * px;
    g.lineCap = "butt";
    g.setLineDash(c.kind === "valley" ? [10 * px, 7 * px] : c.kind === "mountain" ? [14 * px, 5 * px, 2.2 * px, 5 * px] : []);
    g.beginPath();
    g.moveTo(c.a[0], c.a[1]);
    g.lineTo(bx, by);
    g.stroke();
  });
  g.setLineDash([]);
  g.restore();
}

/** after unfolding: the paper remembers each crease as a hairline ridge (dark on the side away from the light) */
function drawCreaseMemory(g: CanvasRenderingContext2D, cb: CamBasis, xf: Record<PanelId, Xf>, f: number) {
  const a = smooth(seg(f, TU.skirts[0], TU.skirts[1] + 10));
  if (a <= 0) return;
  g.save();
  for (const c of CREASES) {
    const pa = project(cb, apply(xf.plat, [c.a[0], c.a[1], 0]));
    const pb = project(cb, apply(xf.plat, [c.b[0], c.b[1], 0]));
    const dx = pb[0] - pa[0], dy = pb[1] - pa[1], l = Math.hypot(dx, dy) || 1;
    const nx = -dy / l, ny = dx / l;
    const lit = nx * -LIGHT[0] + ny * -LIGHT[1] > 0 ? 1 : -1;
    if (c.kind === "cut") {
      g.strokeStyle = rgb(COL.ink, 0.28 * a);
      g.lineWidth = 1;
      g.beginPath();
      g.moveTo(pa[0], pa[1]);
      g.lineTo(pb[0], pb[1]);
      g.stroke();
      continue;
    }
    g.lineWidth = 1;
    g.strokeStyle = rgb(COL.ink, 0.1 * a);
    g.beginPath();
    g.moveTo(pa[0] + nx * 0.6 * lit, pa[1] + ny * 0.6 * lit);
    g.lineTo(pb[0] + nx * 0.6 * lit, pb[1] + ny * 0.6 * lit);
    g.stroke();
    g.strokeStyle = `rgba(255,255,255,${0.7 * a})`;
    g.beginPath();
    g.moveTo(pa[0] - nx * 0.7 * lit, pa[1] - ny * 0.7 * lit);
    g.lineTo(pb[0] - nx * 0.7 * lit, pb[1] - ny * 0.7 * lit);
    g.stroke();
  }
  g.restore();
}

// ------------------------------------------------------------------ the frame

export function renderFrame(g: CanvasRenderingContext2D, sp: Spec, f: number) {
  const { W, H } = sp;
  const st = foldState(f);
  const { faces, xf, zP } = buildFaces(st);
  const cam = cameraAt(sp, f, Math.max(0, zP));
  const cb = basis(cam);

  // table
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalAlpha = 1;
  g.filter = "none";
  g.fillStyle = rgb(COL.table);
  g.fillRect(0, 0, W, H);
  const tableAff = planeAffine(cb, [0, 0, 0]);
  g.save();
  g.beginPath();
  g.rect(0, 0, W, H);
  g.clip();
  grainFill(g, grainTile(11, "table"), tableAff, 0.9, 0.85, [0, 0]);
  g.restore();

  // shadows on the table: every face projected along the light onto z = 0
  {
    const { c: sc, g: sg } = canvasFor("shadow", W, H);
    sg.fillStyle = "#000";
    let maxZ = 0;
    for (const fc of faces) {
      const pts = fc.w.map((p) => {
        maxZ = Math.max(maxZ, p[2]);
        return project(cb, sub(p, mul(LIGHT, p[2] / LIGHT[2])));
      });
      polyPath(sg, pts);
      sg.fill();
    }
    const k = cb.F / 2600;
    g.save();
    g.globalAlpha = 0.2;
    g.filter = `blur(${(1.2 * k + 0.6).toFixed(2)}px)`;
    g.drawImage(sc, 0, 0);
    g.globalAlpha = 0.13;
    g.filter = `blur(${(5 + 0.035 * maxZ * k).toFixed(1)}px)`;
    g.drawImage(sc, 0, 0);
    g.globalAlpha = 0.07;
    g.filter = `blur(${(14 + 0.09 * maxZ * k).toFixed(1)}px)`;
    g.drawImage(sc, 0, 0);
    g.restore();
  }

  // faces, back to front
  const toDraw = faces.map((fc) => {
    const sp3 = fc.w.map((p) => project(cb, p));
    const depth = sp3.reduce((s, p) => s + p[2], 0) / sp3.length;
    return { fc, sp3, depth };
  });
  // the platform is the floor: draw it first so everything standing on it covers it
  toDraw.sort((a, b) => (a.fc.floor ? -1 : b.fc.floor ? 1 : b.depth - a.depth));
  const white = grainTile(5, "white"), colour = grainTile(23, "colour");
  for (const { fc, sp3 } of toDraw) {
    const nTop = topNormal(fc);
    const cen = fc.w.reduce((s, p) => add(s, mul(p, 1 / fc.w.length)), [0, 0, 0] as V3);
    const back = dot(nTop, sub(cb.C, cen)) < 0;
    const n = back ? mul(nTop, -1) : nTop;
    const I = lambert(n);
    g.save();
    polyPath(g, sp3);
    g.fillStyle = paperColour(I, back);
    g.fill();
    // hairline in the face's own colour closes anti-aliasing seams between panels
    g.strokeStyle = g.fillStyle;
    g.lineWidth = 0.8;
    g.lineJoin = "round";
    g.stroke();
    g.clip();
    const aff = faceAffine(cb, fc);
    grainFill(g, back ? colour : white, aff, back ? 0.7 : 1, 0.6, [37, 11]);
    if (fc.floor) drawCastOnFloor(g, cb, faces, xf, zP, sp3);
    g.restore();
  }

  // paper edge: the sheet's cut edge catches the light on the far side, darkens on the near
  // (only while flat: in 3D the faces carry it)

  // crease pattern (act 1) and crease memory (act 3 on)
  const flatAff = planeAffine(cb, [st.drop.dx, st.drop.dy, st.drop.z], apply(zRot(st.drop.rot), [1, 0, 0]), apply(zRot(st.drop.rot), [0, 1, 0]));
  drawCreasePattern(g, flatAff, f, Math.hypot(flatAff[0], flatAff[1]));
  drawCreaseMemory(g, cb, xf, f);

  // act 4: the mark, the punches, the type
  if (f >= TL.cuts.P[0] - 1) {
    const aff = planeAffine(cb, [0, 0, zP]);
    const scale = Math.hypot(aff[0], aff[1]);
    drawMark(g, sp, aff, f, scale);
    drawHoles(g, sp, aff, f);
    g.setTransform(1, 0, 0, 1, 0, 0);
    drawWordmark(g, sp, f);
    const tagLines = ["We compose", "experiences."];
    tagLines.forEach((t, i) => revealLine(g, t, sp.end.tagX, sp.end.tagBase[i], sp.end.tagSize, f, TL.end.tag[i], { tracking: -0.02 }));
    revealLine(g, "PURPLEHATEVENTS.IN", sp.end.urlX, sp.end.urlBase, 30, f, TL.end.url, { tracking: 0.2, colour: rgb(COL.ink) });
    // chads above everything
    drawChads(g, sp, cb, f, zP, true);
    drawChads(g, sp, cb, f, zP, false);
  }
}

/** shadows that the backdrop, wings and header throw onto the stage floor */
function drawCastOnFloor(g: CanvasRenderingContext2D, cb: CamBasis, faces: Face[], xf: Record<PanelId, Xf>, zP: number, floorPts: V3[]) {
  const casters = faces.filter((fc) => fc.id === "B" || fc.id === "wingL" || fc.id === "wingR" || fc.id === "header");
  const maxH = Math.max(...casters.flatMap((c) => c.w.map((p) => p[2] - zP)));
  if (maxH < 4) return;
  const { c: sc, g: sg } = canvasFor("cast", g.canvas.width, g.canvas.height);
  sg.fillStyle = "#000";
  for (const fc of casters) {
    const pts = fc.w.map((p) => project(cb, sub(p, mul(LIGHT, (p[2] - zP) / LIGHT[2]))));
    polyPath(sg, pts);
    sg.fill();
  }
  void xf;
  void floorPts;
  g.save();
  g.setTransform(1, 0, 0, 1, 0, 0);
  const k = cb.F / 2600;
  g.globalAlpha = 0.16 * clamp01(maxH / 60);
  g.filter = `blur(${(2 + 0.02 * maxH * k).toFixed(1)}px)`;
  g.drawImage(sc, 0, 0);
  g.globalAlpha = 0.08 * clamp01(maxH / 60);
  g.filter = `blur(${(8 + 0.06 * maxH * k).toFixed(1)}px)`;
  g.drawImage(sc, 0, 0);
  g.restore();
}

export { IDENT };
