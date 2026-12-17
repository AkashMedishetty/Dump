/**
 * PheWeek-09 · Dot Study 02 · "Orbit", in folded paper. One Canvas 2D renderer, deterministic per frame.
 *
 * Shot from straight above a warm-white sheet, like a flat-lay stop-motion table. The PhE mark is already there as a
 * blind deboss: the place, pressed into the paper and waiting. Three blue paper rosettes (discs pleated along twelve
 * radial creases, mountain and valley in turn, so their facets catch the light like little planets) circle it,
 * hovering over their own shadows. The film opens in macro on their lanes, then pulls back to the whole system.
 * Violet paper ribbons are laid into the debossed grooves, leading end lifted, and pressed flat. Then, one per beat,
 * the rosettes leave their orbits, tuck their pleats, drop into their seats and snap open flat: the three dots of the
 * mark. The lockup's wordmark and "We compose experiences." are printed in under it.
 *
 * Reuses the origami medium's paper engine (mediums/origami/fold.ts: fibre grain tiles, colour, easing, fold curve)
 * and its centre-line sampling of the master mark (mediums/origami/mark.ts). The logo comes only from the master
 * geometry (src/phe/brand/phe-logo.js), scaled uniformly: when everything has landed, the ribbons are the master
 * strokes (width 24, round caps) and the opened rosettes are the master dots (r 12.75).
 *
 * World units: screen px at camera zoom 1 (the end-card framing). z is height above the table.
 */
import TL from "./timeline.json";
import { grainTile, hex, rgb, mix, clamp01, lerp, seg, smooth, inOutCubic, outCubic, bez, foldCurve, type V3 } from "../../mediums/origami/fold";
import { strokeLines } from "../../mediums/origami/mark";
import { GEOMETRY, drawCanvas, drop, restPose } from "../../../phe/brand/phe-logo.js";

export const FPS: number = TL.fps;
export const FRAMES: number = TL.frames;
export const W = 1080, H = 1920;
/** beat n -> frame */
export const B = (n: number) => TL.offset + n * TL.beat;

const FONT = "PheSans, 'DM Sans', Arial, sans-serif";
const TAU = Math.PI * 2;

const COL = {
  table: hex("#F4F1EB"),
  blue: hex("#2563EB"),
  blueLit: hex("#5E8FF3"),
  blueShade: hex("#173C9E"),
  violet: hex("#2A0D6E"),
  violetLit: hex("#4A2E98"),
  violetShade: hex("#170741"),
  shadow: hex("#2B2238"),
};

// light: high, from the upper left. L points towards the light.
const L: V3 = (() => {
  const v: V3 = [-0.45, -0.56, 0.7];
  const n = Math.hypot(...v);
  return [v[0] / n, v[1] / n, v[2] / n];
})();
const SHX = -L[0] / L[2], SHY = -L[1] / L[2]; // shadow shift per unit height

// ------------------------------------------------------------------ layout (end-card framing = world)

const K = 1.75; // px per logo unit
const MX = (W - GEOMETRY.width * K) / 2;
const MY = 600;
const MC: [number, number] = [W / 2, MY + (GEOMETRY.height * K) / 2];
const DOT_R = 12.75 * K;
const DOTS = GEOMETRY.dots as { id: "P" | "h" | "E"; x: number; y: number; r: number }[];
const seatOf = (i: number): [number, number] => [MX + DOTS[i].x * K, MY + DOTS[i].y * K];
const WORD_BASE = MY + 238.27 * K; // primary lockup wordmark baseline
const TAG_X = MX + 0.75 * K;
const TAG_BASE = [WORD_BASE + 152, WORD_BASE + 240];
const URL_BASE = WORD_BASE + 352;

// ------------------------------------------------------------------ camera (straight down, long lens)

interface Cam { F: [number, number]; z: number; roll: number }
const S: [number, number] = [W / 2, H / 2];
const HC = 1500; // camera height, world units (perspective on lifted things only)

const camEase = bez(0.62, 0, 0.18, 1);
const mixCam = (a: Cam, b: Cam, u: number): Cam => ({
  F: [lerp(a.F[0], b.F[0], u), lerp(a.F[1], b.F[1], u)],
  z: Math.exp(lerp(Math.log(a.z), Math.log(b.z), u)),
  roll: lerp(a.roll, b.roll, u),
});
/** where the strip is being laid right now (world), before smoothing */
function penRaw(f: number): [number, number] {
  const st = TL.strokes as unknown as Record<string, [number, number]>;
  let best: [number, number] | null = null;
  for (const line of LINES()) {
    const [a, b] = st[line.id];
    if (f < B(a) - 4) continue;
    const s = pen(seg(f, B(a), B(b)));
    const target = s * line.len;
    let p = line.pts[0];
    for (const q of line.pts) if (q.s <= target) p = q;
    best = [MX + p.p[0] * K, MY + p.p[1] * K];
  }
  return best ?? [MX + 12.75 * K, MY + 60 * K];
}
const penCache = new Map<number, [number, number]>();
/** the camera's follow point: the pen, averaged over a second so it glides between strokes */
function penSmooth(f: number): [number, number] {
  const hit = penCache.get(f);
  if (hit) return hit;
  let x = 0, y = 0, wsum = 0;
  for (let k = -16; k <= 16; k++) {
    const w = Math.cos((k / 17) * (Math.PI / 2)) ** 2;
    const p = penRaw(f + k);
    x += w * p[0];
    y += w * p[1];
    wsum += w;
  }
  const r: [number, number] = [x / wsum, y / wsum];
  penCache.set(f, r);
  return r;
}
function camAt(f: number): Cam {
  const C = TL.camera;
  const um = clamp01(f / B(C.macroUntil));
  let c: Cam = { F: [lerp(262, 272, um), lerp(730, 745, um)], z: lerp(3.0, 2.8, um), roll: -0.1 };
  // pull back: the whole system, orbiting
  c = mixCam(c, { F: [540, 790], z: 1.2, roll: 0 }, camEase(seg(f, B(C.macroUntil), B(C.wideAt))));
  // in again, riding along with the strip as it is laid
  const p = penSmooth(f);
  c = mixCam(c, { F: [lerp(540, p[0], 0.8), p[1] + 40], z: 1.8, roll: 0.02 }, camEase(seg(f, B(C.trackFrom), B(C.trackTo))));
  // out for the landings
  c = mixCam(c, { F: [540, 820], z: 1.14, roll: 0 }, camEase(seg(f, B(C.landFrom), B(C.landTo))));
  // and settle on the end card
  c = mixCam(c, { F: [540, 960], z: 1.0, roll: 0 }, bez(0.5, 0, 0.2, 1)(seg(f, B(C.pushFrom), B(C.pushTo))));
  return c;
}
/** world (x, y, h) -> screen */
function proj(c: Cam, x: number, y: number, h = 0): [number, number] {
  const fac = HC / (HC - h);
  const dx = (x - c.F[0]) * fac, dy = (y - c.F[1]) * fac;
  const cs = Math.cos(c.roll), sn = Math.sin(c.roll);
  return [S[0] + c.z * (cs * dx - sn * dy), S[1] + c.z * (sn * dx + cs * dy)];
}
/** canvas transform for the table plane (h = 0) */
function planeT(c: Cam): DOMMatrix {
  const cs = Math.cos(c.roll), sn = Math.sin(c.roll);
  const a = c.z * cs, b = c.z * sn, cc = -c.z * sn, d = c.z * cs;
  return new DOMMatrix([a, b, cc, d, S[0] - (a * c.F[0] + cc * c.F[1]), S[1] - (b * c.F[0] + d * c.F[1])]);
}
/** canvas transform for the mark (logo units) on the table */
const markT = (c: Cam) => planeT(c).translate(MX, MY).scale(K);

// ------------------------------------------------------------------ canvases

const pool = new Map<string, HTMLCanvasElement>();
function layer(name: string): CanvasRenderingContext2D {
  let c = pool.get(name);
  if (!c) {
    c = document.createElement("canvas");
    c.width = W;
    c.height = H;
    pool.set(name, c);
  }
  const g = c.getContext("2d")!;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalCompositeOperation = "source-over";
  g.globalAlpha = 1;
  g.filter = "none";
  g.clearRect(0, 0, W, H);
  return g;
}

const patterns = new Map<string, CanvasPattern>();
function pattern(g: CanvasRenderingContext2D, seed: number, kind: "white" | "colour" | "table"): CanvasPattern {
  const key = `${seed}:${kind}`;
  let p = patterns.get(key);
  if (!p) {
    p = g.createPattern(grainTile(seed, kind), "repeat")!;
    patterns.set(key, p);
  }
  return p;
}

// ------------------------------------------------------------------ paths of the master mark

const STROKES = GEOMETRY.strokes as { id: string; d: string; len: number }[];
const paths = new Map<string, Path2D>();
const P2 = (id: string, d: string) => {
  let p = paths.get(id);
  if (!p) {
    p = new Path2D(d);
    paths.set(id, p);
  }
  return p;
};
const LINES = () => strokeLines();

// ------------------------------------------------------------------ the table

function drawTable(g: CanvasRenderingContext2D, c: Cam) {
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = rgb(COL.table);
  g.fillRect(0, 0, W, H);
  const T = planeT(c);
  // pulp cockle (large, very faint) and the sheet's tooth (fine), both fixed to the paper
  const big = pattern(g, 31, "table");
  big.setTransform(T.scale(2.6).rotate(17));
  g.globalAlpha = 0.1;
  g.fillStyle = big;
  g.fillRect(0, 0, W, H);
  for (const [seed, sc, rot] of [[9, 0.24, 0], [13, 0.17, 33]] as const) {
    const fine = pattern(g, seed, "table");
    fine.setTransform(T.scale(sc).rotate(rot));
    g.globalAlpha = clamp01(0.2 + 0.12 * c.z);
    g.fillStyle = fine;
    g.fillRect(0, 0, W, H);
  }
  g.globalAlpha = 1;
}

// ------------------------------------------------------------------ the deboss (grooves 27 units wide, seats)

function markShape(g: CanvasRenderingContext2D, T: DOMMatrix, grooveW: number, seatR: number) {
  g.setTransform(T);
  g.lineCap = "round";
  g.lineJoin = "round";
  g.lineWidth = grooveW;
  g.strokeStyle = "#000";
  g.fillStyle = "#000";
  for (const st of STROKES) g.stroke(P2(st.id, st.d));
  for (const d of DOTS) {
    g.beginPath();
    g.arc(d.x, d.y, seatR, 0, TAU);
    g.fill();
  }
}

function drawDeboss(g: CanvasRenderingContext2D, c: Cam) {
  const T = markT(c);
  const depth = 2.0 * c.z; // screen px
  const gw = 27, sr = 12.75 + 1.8;
  // floor of the impression, a touch darker
  const fl = layer("deb-floor");
  markShape(fl, T, gw, sr);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalAlpha = 0.035;
  g.drawImage(fl.canvas, 0, 0);
  // the wall away from the light throws a crescent of shade onto the floor
  for (const [name, sx, sy, col, alpha, op] of [
    ["deb-shade", 1, 1, "rgb(52,40,70)", 0.3, "multiply"],
    ["deb-lit", -1, -1, "rgb(255,255,255)", 0.85, "source-over"],
  ] as const) {
    const l = layer(name);
    markShape(l, T, gw, sr);
    l.globalCompositeOperation = "destination-out";
    const dx = sx * depth * -L[0] / Math.hypot(L[0], L[1]), dy = sy * depth * -L[1] / Math.hypot(L[0], L[1]);
    markShape(l, new DOMMatrix().translate(dx, dy).multiply(T), gw, sr);
    l.setTransform(1, 0, 0, 1, 0, 0);
    l.globalCompositeOperation = "source-in";
    l.fillStyle = col;
    l.fillRect(0, 0, W, H);
    g.globalCompositeOperation = op;
    g.globalAlpha = alpha;
    g.filter = `blur(${Math.max(0.4, 0.45 * c.z).toFixed(2)}px)`;
    g.drawImage(l.canvas, 0, 0);
    g.filter = "none";
    g.globalCompositeOperation = "source-over";
  }
  // the lip on the lit side of the impression catches a hairline of light
  g.globalAlpha = 1;
}

// ------------------------------------------------------------------ ribbons (violet paper strips laid in the grooves)

const pen = bez(0.42, 0, 0.32, 1);
interface Ribbon { id: string; s: number; lift: number }
function ribbonsAt(f: number): Ribbon[] {
  return STROKES.map((st) => {
    const [a, b] = (TL.strokes as unknown as Record<string, [number, number]>)[st.id];
    const s = pen(seg(f, B(a), B(b)));
    // the leading end is lifted while the strip is laid, then pressed down with a small spring
    const press = foldCurve(f, B(b) - 1, B(b) + 5, { antic: 0, over: 0.25, settle: 5 });
    const lift = s <= 0 ? 0 : 1 - press;
    return { id: st.id, s, lift };
  });
}

function tipSamples(id: string, s: number, lenU: number) {
  const line = LINES().find((l) => l.id === id)!;
  const end = s * line.len, start = Math.max(0, end - lenU);
  return line.pts.filter((p) => p.s >= start && p.s <= end);
}

function drawRibbons(g: CanvasRenderingContext2D, c: Cam, f: number) {
  const T = markT(c);
  const rb = layer("ribbons");
  rb.setTransform(T);
  rb.lineCap = "round";
  rb.lineJoin = "round";
  rb.lineWidth = 24;
  rb.strokeStyle = rgb(COL.violet);
  const R = ribbonsAt(f);
  for (const r of R) {
    if (r.s <= 0) continue;
    const st = STROKES.find((x) => x.id === r.id)!;
    rb.setLineDash([r.s * st.len, st.len * 4]);
    rb.stroke(P2(st.id, st.d));
  }
  rb.setLineDash([]);
  // the strip's own fibres
  rb.setTransform(1, 0, 0, 1, 0, 0);
  rb.globalCompositeOperation = "source-atop";
  const gp = pattern(rb, 77, "colour");
  gp.setTransform(planeT(c).scale(0.3));
  rb.fillStyle = gp;
  rb.globalAlpha = 0.9;
  rb.fillRect(0, 0, W, H);
  rb.globalAlpha = 1;
  rb.globalCompositeOperation = "source-over";
  // contact shadow (paper thickness), on the table only: strips never shade each other, the mark stays one outline
  const sh = layer("rshadow");
  sh.save();
  sh.setTransform(new DOMMatrix().translate(SHX * 1.2 * c.z, SHY * 1.2 * c.z).multiply(T));
  sh.filter = `blur(${(0.9 * c.z).toFixed(2)}px)`;
  sh.globalAlpha = 0.5;
  sh.lineCap = "round";
  sh.lineWidth = 24;
  sh.strokeStyle = "#000";
  for (const r of R) {
    if (r.s <= 0) continue;
    const st = STROKES.find((x) => x.id === r.id)!;
    sh.setLineDash([r.s * st.len, st.len * 4]);
    sh.stroke(P2(st.id, st.d));
  }
  sh.setLineDash([]);
  sh.restore();
  sh.setTransform(1, 0, 0, 1, 0, 0);
  sh.globalCompositeOperation = "source-in";
  sh.fillStyle = rgb(COL.shadow);
  sh.fillRect(0, 0, W, H);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalCompositeOperation = "multiply";
  g.globalAlpha = 0.62;
  g.drawImage(sh.canvas, 0, 0);
  g.globalCompositeOperation = "source-over";
  g.globalAlpha = 1;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.drawImage(rb.canvas, 0, 0);
  return R;
}

/** the lifted leading end of each strip being laid: its shadow, then the strip itself, shaded by its slope */
function drawRibbonTips(g: CanvasRenderingContext2D, sh: CanvasRenderingContext2D | null, c: Cam, R: Ribbon[]) {
  const TIP = 56; // logo units
  for (const r of R) {
    if (r.s <= 0 || r.lift <= 0.002) continue;
    const pts = tipSamples(r.id, r.s, TIP);
    if (pts.length < 2) continue;
    const endS = pts[pts.length - 1].s;
    const hMax = 22 * r.lift; // world px
    const hAt = (s: number) => hMax * Math.pow(clamp01(1 - (endS - s) / TIP), 2.2);
    const wp = (p: { p: [number, number] }, h: number) => proj(c, MX + p.p[0] * K, MY + p.p[1] * K, h);
    if (sh) {
      for (let i = 1; i < pts.length; i++) {
        const h = hAt((pts[i].s + pts[i - 1].s) / 2);
        const a = proj(c, MX + pts[i - 1].p[0] * K + SHX * h, MY + pts[i - 1].p[1] * K + SHY * h, 0);
        const b = proj(c, MX + pts[i].p[0] * K + SHX * h, MY + pts[i].p[1] * K + SHY * h, 0);
        sh.setTransform(1, 0, 0, 1, 0, 0);
        sh.globalAlpha = 0.42 * (1 - h / 80);
        sh.filter = `blur(${((0.9 + 0.12 * h) * c.z).toFixed(2)}px)`;
        sh.lineCap = "round";
        sh.lineWidth = 24 * K * c.z;
        sh.strokeStyle = "#000";
        sh.beginPath();
        sh.moveTo(a[0], a[1]);
        sh.lineTo(b[0], b[1]);
        sh.stroke();
      }
      sh.filter = "none";
      sh.globalAlpha = 1;
      continue;
    }
    // the strip: slope rises along the tangent, so its normal leans back against the direction of laying
    for (let i = 1; i < pts.length; i++) {
      const p0 = pts[i - 1], p1 = pts[i];
      const h0 = hAt(p0.s), h1 = hAt(p1.s);
      const tx = p1.p[0] - p0.p[0], ty = p1.p[1] - p0.p[1], tl = Math.hypot(tx, ty) || 1;
      const slope = Math.atan2(h1 - h0, (tl * K));
      const n: V3 = [(-tx / tl) * Math.sin(slope), (-ty / tl) * Math.sin(slope), Math.cos(slope)];
      const k = (n[0] * L[0] + n[1] * L[1] + n[2] * L[2]) / L[2];
      const col = k >= 1 ? mix(COL.violet, COL.violetLit, clamp01((k - 1) * 2.2)) : mix(COL.violet, COL.violetShade, clamp01((1 - k) * 1.6));
      const a = wp(p0, h0), b = wp(p1, h1);
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.lineCap = "round";
      g.lineWidth = 24 * K * c.z * (HC / (HC - (h0 + h1) / 2));
      g.strokeStyle = rgb(col);
      g.beginPath();
      g.moveTo(a[0], a[1]);
      g.lineTo(b[0], b[1]);
      g.stroke();
    }
    // the cut end catches a hairline of light
    const e = pts[pts.length - 1];
    const ep = wp(e, hAt(e.s));
    g.globalAlpha = 0.35 * r.lift;
    g.strokeStyle = "rgb(255,255,255)";
    g.lineWidth = Math.max(0.6, 0.5 * c.z);
    g.beginPath();
    const tdir = Math.atan2(-e.n[0], e.n[1]);
    g.arc(ep[0], ep[1], 12 * K * c.z, tdir - Math.PI / 2 - 0.3 + c.roll, tdir + Math.PI / 2 + 0.3 + c.roll);
    g.stroke();
    g.globalAlpha = 1;
  }
}

// ------------------------------------------------------------------ the rosettes (pleated blue discs)

interface Rosette { x: number; y: number; h: number; spin: number; pleat: number; landed: number }

const ORB = [
  // radius, angular speed (rad/s, + is clockwise on screen), phase (rad at t = 0)
  { r: 205, w: 1.2, ph: Math.PI - 1.5 },
  { r: 292, w: 0.88, ph: Math.PI - 0.15 },
  { r: 380, w: 0.66, ph: Math.PI - 1.2 },
];
const HOVER = 30;
const IDS = ["P", "h", "E"] as const;

function orbitAt(i: number, t: number) {
  const o = ORB[i];
  const th = o.ph + o.w * t;
  return { x: MC[0] + o.r * Math.cos(th), y: MC[1] + o.r * Math.sin(th), vx: -o.r * o.w * Math.sin(th), vy: o.r * o.w * Math.cos(th) };
}

/** each rosette flutters (pleats tighten and relax) on its own beats */
function flutter(i: number, f: number) {
  let a = 0;
  for (let n = i % 3; n < 40; n += 3) {
    const f0 = B(n * TL.flutter);
    if (f < f0 - 2) break;
    const dt = (f - f0) / FPS;
    if (dt < -0.07) continue;
    a += dt < 0 ? 0 : Math.exp(-dt / 0.22) * Math.sin(Math.min(Math.PI / 2, dt / 0.06));
  }
  return Math.min(1, a);
}

function rosetteAt(i: number, f: number): Rosette {
  const t = f / FPS;
  const land = B((TL.land as Record<string, number>)[IDS[i]]);
  const dep = land - TL.depart * TL.beat;
  const spin0 = i * 0.7 + t * (0.55 + 0.15 * i);
  if (f < dep) {
    const o = orbitAt(i, t);
    const bob = 3 * Math.sin(t * 2.1 + i * 2);
    return { x: o.x, y: o.y, h: HOVER + bob, spin: spin0, pleat: 0.5 + 0.38 * flutter(i, f), landed: 0 };
  }
  const o = orbitAt(i, dep / FPS);
  const T = (land - dep) / FPS;
  const [sx, sy] = seatOf(i);
  if (f < land) {
    const u = (f - dep) / (land - dep);
    // cubic Hermite: leave along the orbit, arrive straight down onto the seat
    const h00 = 2 * u ** 3 - 3 * u ** 2 + 1, h10 = u ** 3 - 2 * u ** 2 + u, h01 = -2 * u ** 3 + 3 * u ** 2;
    const x = h00 * o.x + h10 * o.vx * T * 0.9 + h01 * sx;
    const y = h00 * o.y + h10 * o.vy * T * 0.9 + h01 * sy;
    const bob = 3 * Math.sin((dep / FPS) * 2.1 + i * 2);
    const h = (1 - u) * ((HOVER + bob) * (1 - u) + 150 * u);
    const pleat = lerp(0.5, 0.95, smooth(clamp01(u * 1.6)));
    return { x, y, h, spin: spin0 + 2.2 * smooth(u), pleat, landed: 0 };
  }
  // landed: the paper's small rebound, and the pleats snap open flat with a little overshoot into reverse
  const tl = (f - land) / FPS;
  const d = drop(tl, { h1: 7, e: 0.3, squash: 0 });
  const open = foldCurve(f, land, land + 7, { antic: 0, over: 0.16, settle: 6 });
  return { x: sx, y: sy, h: -d.y * K * 0.7, spin: (dep / FPS) * (0.55 + 0.15 * i) + i * 0.7 + 2.2 + 0 * t, pleat: 0.95 * (1 - open), landed: 1 };
}

const NP = 12; // creases
const ARC = 5; // samples per wedge rim

interface Face { pts: [number, number, number][]; n: V3; hMean: number; crease0: boolean }
function rosetteFaces(r: Rosette): { faces: Face[]; rim: [number, number, number][]; creases: { a: V3; b: V3; mountain: boolean }[] } {
  const R = DOT_R;
  const amp = 0.27 * R * r.pleat;
  const base = Math.abs(amp);
  const hc = base;
  const cr: { th: number; h: number; rr: number }[] = [];
  for (let i = 0; i < NP; i++) {
    const th = r.spin + (i * TAU) / NP;
    const h = base + (i % 2 === 0 ? amp : -amp);
    const dz = h - hc;
    cr.push({ th, h, rr: Math.sqrt(Math.max(0, R * R - dz * dz)) });
  }
  const O: V3 = [r.x, r.y, r.h + hc];
  const faces: Face[] = [];
  const rim: [number, number, number][] = [];
  for (let i = 0; i < NP; i++) {
    const a = cr[i], b = cr[(i + 1) % NP];
    const A: V3 = [r.x + a.rr * Math.cos(a.th), r.y + a.rr * Math.sin(a.th), r.h + a.h];
    const Bp: V3 = [r.x + b.rr * Math.cos(b.th + (i === NP - 1 ? 0 : 0)), r.y + b.rr * Math.sin(b.th), r.h + b.h];
    const u: V3 = [A[0] - O[0], A[1] - O[1], A[2] - O[2]], v: V3 = [Bp[0] - O[0], Bp[1] - O[1], Bp[2] - O[2]];
    let n: V3 = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    if (n[2] < 0) n = [-n[0], -n[1], -n[2]];
    const nl = Math.hypot(...n) || 1;
    n = [n[0] / nl, n[1] / nl, n[2] / nl];
    const pts: [number, number, number][] = [O as [number, number, number], A as [number, number, number]];
    for (let k = 1; k < ARC; k++) {
      const q = k / ARC;
      const th = a.th + ((b.th - a.th + TAU) % TAU) * q;
      const rr = lerp(a.rr, b.rr, q);
      const x = r.x + rr * Math.cos(th), y = r.y + rr * Math.sin(th);
      const z = O[2] - (n[0] * (x - O[0]) + n[1] * (y - O[1])) / n[2];
      pts.push([x, y, z]);
      rim.push([x, y, z]);
    }
    pts.push(Bp as [number, number, number]);
    rim.unshift();
    rim.push(Bp as [number, number, number]);
    faces.push({ pts, n, hMean: (O[2] + A[2] + Bp[2]) / 3, crease0: i % 2 === 0 });
  }
  const creases = cr.map((c, i) => ({ a: O, b: [r.x + c.rr * Math.cos(c.th), r.y + c.rr * Math.sin(c.th), r.h + c.h] as V3, mountain: (i % 2 === 0) === amp >= 0 }));
  return { faces, rim, creases };
}

function rosetteShadow(sh: CanvasRenderingContext2D, c: Cam, r: Rosette) {
  const { rim } = rosetteFaces(r);
  const hm = r.h + 0.2 * DOT_R * Math.abs(r.pleat);
  sh.setTransform(1, 0, 0, 1, 0, 0);
  sh.globalAlpha = 0.5 * (1 - Math.min(0.55, hm / 260));
  sh.filter = `blur(${((0.8 + 0.085 * hm) * c.z).toFixed(2)}px)`;
  sh.fillStyle = "#000";
  sh.beginPath();
  rim.forEach((p, k) => {
    const s = proj(c, p[0] + SHX * p[2], p[1] + SHY * p[2], 0);
    if (k === 0) sh.moveTo(s[0], s[1]);
    else sh.lineTo(s[0], s[1]);
  });
  sh.closePath();
  sh.fill();
  sh.filter = "none";
  sh.globalAlpha = 1;
}

function drawRosette(g: CanvasRenderingContext2D, c: Cam, r: Rosette, seed: number) {
  const { faces, rim, creases } = rosetteFaces(r);
  faces.sort((a, b) => a.hMean - b.hMean);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.lineJoin = "round";
  for (const fc of faces) {
    const k = (fc.n[0] * L[0] + fc.n[1] * L[1] + fc.n[2] * L[2]) / L[2];
    const col = k >= 1 ? mix(COL.blue, COL.blueLit, clamp01((k - 1) * 3.2)) : mix(COL.blue, COL.blueShade, clamp01((1 - k) * 2.2));
    g.fillStyle = rgb(col);
    g.strokeStyle = rgb(col);
    g.lineWidth = 0.7;
    g.beginPath();
    fc.pts.forEach((p, i) => {
      const s = proj(c, p[0], p[1], p[2]);
      if (i === 0) g.moveTo(s[0], s[1]);
      else g.lineTo(s[0], s[1]);
    });
    g.closePath();
    g.fill();
    g.stroke();
  }
  // outline for clipping the fibres and drawing the cut edge
  const outline = new Path2D();
  rim.forEach((p, k) => {
    const s = proj(c, p[0], p[1], p[2]);
    if (k === 0) outline.moveTo(s[0], s[1]);
    else outline.lineTo(s[0], s[1]);
  });
  outline.closePath();
  g.save();
  g.clip(outline);
  const gp = pattern(g, seed, "colour");
  const [ox, oy] = proj(c, r.x, r.y, r.h);
  gp.setTransform(new DOMMatrix().translate(ox, oy).rotate(((r.spin + c.roll) * 180) / Math.PI).scale(0.16 * c.z));
  g.fillStyle = gp;
  g.globalAlpha = 0.85;
  g.fillRect(ox - 200, oy - 200, 400, 400);
  g.globalAlpha = 1;
  g.restore();
  // creases: mountain ridges catch a hairline of light, valleys hold a hairline of shade; both fade as it opens
  const pa = Math.abs(r.pleat);
  const lw = Math.max(0.5, 0.42 * c.z);
  for (const cr of creases) {
    const a = proj(c, cr.a[0], cr.a[1], cr.a[2]), b = proj(c, cr.b[0], cr.b[1], cr.b[2]);
    g.globalAlpha = (cr.mountain ? 0.38 : 0.3) * clamp01(pa * 3) + 0.07;
    g.strokeStyle = cr.mountain ? "rgb(255,255,255)" : "rgb(8,20,70)";
    g.lineWidth = lw;
    g.beginPath();
    g.moveTo(a[0], a[1]);
    g.lineTo(b[0], b[1]);
    g.stroke();
  }
  // the cut edge: the paper's white core shows as a hairline
  g.globalAlpha = 0.28;
  g.strokeStyle = "rgb(255,255,255)";
  g.lineWidth = lw * 0.9;
  g.stroke(outline);
  g.globalAlpha = 1;
}

// ------------------------------------------------------------------ type

function setFont(g: CanvasRenderingContext2D, size: number, tracking: number, weight = 500) {
  g.font = `${weight} ${size}px ${FONT}`;
  (g as unknown as { letterSpacing: string }).letterSpacing = `${(tracking * size).toFixed(2)}px`;
}
/** a line rising through a mask on its own band (the kit's reveal), optionally leaving the same way */
function riseText(g: CanvasRenderingContext2D, text: string, x: number, base: number, size: number, f: number, start: number, dur: number, exitAt?: number, color = rgb(COL.violet)) {
  const e = outCubic(seg(f, start, start + dur));
  const x2 = exitAt !== undefined ? inOutCubic(seg(f, exitAt, exitAt + 10)) : 0;
  if (e <= 0 || x2 >= 1) return;
  const band = size * 1.1;
  g.save();
  g.beginPath();
  g.rect(0, base - size * 0.95, W, size * 1.25);
  g.clip();
  g.fillStyle = color;
  g.fillText(text, x, base + (1 - e) * band - x2 * band);
  g.restore();
}

function drawTitle(g: CanvasRenderingContext2D, f: number) {
  const t = TL.title;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.textBaseline = "alphabetic";
  const lp = outCubic(seg(f, B(t.label), B(t.label) + 22));
  setFont(g, 30, lerp(0.42, 0.2, lp));
  riseText(g, "DOT STUDY 02", 90, 304, 30, f, B(t.label), 14, B(t.out));
  setFont(g, 152, -0.035);
  riseText(g, "Orbit.", 84, 456, 152, f, B(t.head), 16, B(t.out) + 2);
}

function drawPrint(g: CanvasRenderingContext2D, c: Cam, f: number) {
  const e = TL.end;
  const pr = layer("print");
  // wordmark of the primary lockup, from the master paths (no mark strokes or dots here: those are paper)
  const wp = clamp01(seg(f, B(e.word), B(e.word) + 14));
  if (wp > 0) {
    const pose = restPose();
    for (const id of Object.keys(pose.strokes)) (pose.strokes as Record<string, [number, number]>)[id] = [0, 0];
    for (const id of Object.keys(pose.dots)) (pose.dots as Record<string, { o: number }>)[id].o = 0;
    pose.word = { y: (1 - outCubic(wp)) * 70, o: 1 };
    const T = planeT(c);
    pr.setTransform(T);
    drawCanvas(pr, { layout: "primary", x: MX, y: MY, scale: K, variant: "twotone", pose });
  }
  // tagline and url, printed on the same sheet
  const T = planeT(c);
  pr.setTransform(T);
  pr.textBaseline = "alphabetic";
  setFont(pr, 76, -0.02);
  riseText(pr, "We compose", TAG_X, TAG_BASE[0], 76, f, B(e.tag[0]), 14);
  riseText(pr, "experiences.", TAG_X, TAG_BASE[1], 76, f, B(e.tag[1]), 14);
  const up = outCubic(seg(f, B(e.url), B(e.url) + 22));
  setFont(pr, 30, lerp(0.42, 0.2, up));
  riseText(pr, "PURPLEHATEVENTS.IN", TAG_X + 2, URL_BASE, 30, f, B(e.url), 14);
  // ink on paper: the tooth breaks the solids a little
  pr.setTransform(1, 0, 0, 1, 0, 0);
  pr.globalCompositeOperation = "destination-out";
  const gp = pattern(pr, 5, "white");
  gp.setTransform(T.scale(0.35));
  pr.fillStyle = gp;
  pr.globalAlpha = 0.55;
  pr.fillRect(0, 0, W, H);
  pr.globalAlpha = 1;
  pr.globalCompositeOperation = "source-over";
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.drawImage(pr.canvas, 0, 0);
}

// ------------------------------------------------------------------ frame

export function renderFrame(g: CanvasRenderingContext2D, f: number) {
  const c = camAt(f);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalCompositeOperation = "source-over";
  g.globalAlpha = 1;
  g.filter = "none";
  drawTable(g, c);
  drawDeboss(g, c);
  drawPrint(g, c, f);
  drawTitle(g, f);
  const sh = layer("shadow");
  const R = drawRibbons(g, c, f);
  drawRibbonTips(g, sh, c, R);
  const ros = [0, 1, 2].map((i) => rosetteAt(i, f));
  ros.forEach((r) => rosetteShadow(sh, c, r));
  // shadows land on everything below them, tinted warm-violet
  sh.setTransform(1, 0, 0, 1, 0, 0);
  sh.globalCompositeOperation = "source-in";
  sh.fillStyle = rgb(COL.shadow);
  sh.fillRect(0, 0, W, H);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalCompositeOperation = "multiply";
  g.globalAlpha = 0.62;
  g.drawImage(sh.canvas, 0, 0);
  g.globalCompositeOperation = "source-over";
  g.globalAlpha = 1;
  drawRibbonTips(g, null, c, R);
  ros
    .map((r, i) => ({ r, i }))
    .sort((a, b) => a.r.h - b.r.h)
    .forEach(({ r, i }) => drawRosette(g, c, r, 101 + i));
}

/** sound cues for score.py: frames of every event */
export const CUES = { B };
