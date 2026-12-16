/**
 * World geometry and the camera for PheMedium_onetake. Everything lives on one big warm-white plane (world units);
 * the camera is a pure function of the frame (centre, zoom, roll) plus a hand-held float and impact shakes.
 *
 * World unit = 1 px of the final 9:16 frame, so the 9:16 end card is the identity camera.
 */
import { GEOMETRY, placeLogo } from "../../../phe/Logo";
import { EASE, clamp01, lerp } from "../../../phe/motion";
import { DRAW, T } from "./timeline";

export type Fmt = "9x16" | "16x9";
export const DIM: Record<Fmt, { W: number; H: number }> = { "9x16": { W: 1080, H: 1920 }, "16x9": { W: 1920, H: 1080 } };

// ------------------------------------------------------------------ path sampling (DOM, once)

export interface Poly { x: Float64Array; y: Float64Array; len: number; n: number }
const cache = new Map<string, Poly>();
let host: SVGSVGElement | null = null;

export function sample(d: string, step = 1): Poly {
  const hit = cache.get(d + "|" + step);
  if (hit) return hit;
  if (!host) {
    host = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    host.setAttribute("style", "position:absolute;width:0;height:0;overflow:hidden;visibility:hidden");
    document.body.appendChild(host);
  }
  const p = document.createElementNS("http://www.w3.org/2000/svg", "path");
  p.setAttribute("d", d);
  host.appendChild(p);
  const len = p.getTotalLength();
  const n = Math.max(2, Math.ceil(len / step) + 1);
  const x = new Float64Array(n), y = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const q = p.getPointAtLength((i / (n - 1)) * len);
    x[i] = q.x;
    y[i] = q.y;
  }
  host.removeChild(p);
  const r = { x, y, len, n };
  cache.set(d + "|" + step, r);
  return r;
}

/** point + tangent angle (radians) at arc length s */
export function at(P: Poly, s: number) {
  const u = Math.min(Math.max(s / P.len, 0), 1) * (P.n - 1);
  const i = Math.min(Math.floor(u), P.n - 2), t = u - i;
  const x = lerp(P.x[i], P.x[i + 1], t), y = lerp(P.y[i], P.y[i + 1], t);
  const a = Math.atan2(P.y[i + 1] - P.y[i], P.x[i + 1] - P.x[i]);
  return { x, y, a };
}

/** polyline "M..L.." for the arc-length range [s0, s1] */
export function sub(P: Poly, s0: number, s1: number) {
  if (s1 - s0 <= 0.01) return "";
  const a = at(P, s0), b = at(P, s1);
  const i0 = Math.ceil((s0 / P.len) * (P.n - 1)), i1 = Math.floor((s1 / P.len) * (P.n - 1));
  let d = `M${a.x.toFixed(2)} ${a.y.toFixed(2)}`;
  for (let i = i0; i <= i1; i++) d += `L${P.x[i].toFixed(2)} ${P.y[i].toFixed(2)}`;
  return d + `L${b.x.toFixed(2)} ${b.y.toFixed(2)}`;
}

// ------------------------------------------------------------------ the world

export const HOLE = { x: 540, y: 2600, r: 20 };
export const CARD = { x: 360, y: 2540, w: 360, h: 500, r: 22 };
export const BAND_W = 22;
/** the lanyard is the straight part of the path from s=0 (hole top) up to BAND_END; it frays into dashes over TAPER */
export const BAND_END = 700;
/** length of the fray behind the plane where the band narrows into the dash line */
export const TAPER = 46;
/** plane nose at launch (s along the strap): the top of the folded badge */
export const S_LAUNCH = 40;
export const DASH = { on: 11, period: 30, w: 4.6 };
export const GLOBE = { x: 540, y: 860, r: 250 };
/** lanyard -> flight path: up the lanyard, round the globe's left, over the top on an orbit, down onto the globe */
export const STRAP_D = "M540 2580 L540 1560 C540 1330 215 1170 215 860 A325 325 0 0 1 865 860 C865 908 834 946 787 946";

export const strap = () => sample(STRAP_D, 1);
export const sArcStart = () => sample("M540 2580 L540 1560 C540 1330 215 1170 215 860", 1).len;

/** browser window (world) per format */
export const WINDOW: Record<Fmt, { x: number; y: number; w: number; h: number }> = {
  "9x16": { x: 40, y: 300, w: 1000, h: 1040 },
  "16x9": { x: -250, y: 300, w: 1580, h: 920 },
};
export const TOOLBAR_H = 72;

export const LOGO = () => placeLogo("primary", { width: 600, left: 90, top: 560 });

// ------------------------------------------------------------------ plane

/** plane arc length along the strap path */
export function sPlane(f: number) {
  const P = strap();
  const u = clamp01((f - T.launch) / (T.land - T.launch));
  const e = bez(0.42, 0.0, 0.3, 1)(u);
  return S_LAUNCH + (P.len - S_LAUNCH) * e;
}
/** tail of the dashed trail */
export function sTail(f: number) {
  const a = sArcStart();
  const u = clamp01((f - (T.whip[1] - 4)) / (T.land - 4 - (T.whip[1] - 4)));
  return S_LAUNCH + (a - S_LAUNCH) * EASE.travel(u);
}

// cubic bezier easing (CSS semantics)
export function bez(x1: number, y1: number, x2: number, y2: number) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const X = (t: number) => ((ax * t + bx) * t + cx) * t;
  const Y = (t: number) => ((ay * t + by) * t + cy) * t;
  const dX = (t: number) => (3 * ax * t + 2 * bx) * t + cx;
  return (x: number) => {
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    let t = x;
    for (let i = 0; i < 8; i++) {
      const e = X(t) - x;
      const d = dX(t);
      if (Math.abs(e) < 1e-6 || Math.abs(d) < 1e-6) break;
      t -= e / d;
    }
    return Y(Math.min(1, Math.max(0, t)));
  };
}

// ------------------------------------------------------------------ cursor

const LOGO_STROKES = Object.fromEntries(GEOMETRY.strokes.map((s) => [s.id, s.d]));
export const strokeSampler = (id: string) => sample(LOGO_STROKES[id], 0.5);

export interface CursorState { x: number; y: number; pen: boolean; scale: number; stroke?: { id: string; u: number } }

/** press point + drag on the page (world) */
export const PRESS: Record<Fmt, { x: number; y: number; dy: number }> = {
  "9x16": { x: 650, y: 830, dy: -150 },
  "16x9": { x: 650, y: 830, dy: -150 },
};
const LANDED = { x: 779, y: 946 };

export function cursorAt(f: number, fmt: Fmt): CursorState {
  const L = LOGO();
  const pr = PRESS[fmt];
  if (f < T.fold[1] + 2) return { ...LANDED, pen: false, scale: 1 };
  if (f < T.press) {
    const u = EASE.travel(clamp01((f - (T.fold[1] + 2)) / (T.press - T.fold[1] - 2)));
    return { x: lerp(LANDED.x, pr.x, u), y: lerp(LANDED.y, pr.y, u) - Math.sin(Math.PI * u) * 30, pen: false, scale: 1 };
  }
  if (f < DRAW[0].f[0]) {
    const u = EASE.travel(clamp01((f - T.scroll[0]) / (T.scroll[1] - 6 - T.scroll[0])));
    const press = f >= T.press && f < T.scroll[1] - 4 ? 0.9 : 1;
    return { x: pr.x, y: pr.y + pr.dy * u, pen: false, scale: press };
  }
  // drawing
  let prev = { x: pr.x, y: pr.y + pr.dy };
  for (let i = 0; i < DRAW.length; i++) {
    const d = DRAW[i];
    const id = d.id.replace("up:", "");
    if (d.id === "out") {
      const u = clamp01((f - d.f[0]) / (d.f[1] - d.f[0]));
      const sc = u < 0.35 ? 1 + 0.12 * EASE.arrive(u / 0.35) : 1.12 * (1 - EASE.anticipate((u - 0.35) / 0.65));
      return { ...prev, pen: false, scale: Math.max(0, sc) };
    }
    if (d.id.startsWith("up:")) {
      const S = strokeSampler(id), p0 = at(S, 0), q = L.px(p0.x, p0.y);
      if (f < d.f[1]) {
        const u = EASE.travel(clamp01((f - d.f[0]) / (d.f[1] - d.f[0])));
        const lift = Math.sin(Math.PI * u) * Math.min(60, Math.hypot(q.x - prev.x, q.y - prev.y) * 0.25);
        return { x: lerp(prev.x, q.x, u), y: lerp(prev.y, q.y, u) - lift, pen: false, scale: 1 };
      }
      prev = q;
    } else {
      const S = strokeSampler(id);
      if (f < d.f[1]) {
        const u = EASE.pen(clamp01((f - d.f[0]) / (d.f[1] - d.f[0])));
        const p = at(S, u * S.len), q = L.px(p.x, p.y);
        return { x: q.x, y: q.y, pen: true, scale: 1, stroke: { id, u } };
      }
      const pe = at(S, S.len);
      prev = L.px(pe.x, pe.y);
    }
  }
  return { ...prev, pen: false, scale: 0 };
}

/** drawn progress (0..1) of each logo stroke at frame f */
export function strokeProgress(f: number): Record<string, number> {
  const out: Record<string, number> = {};
  for (const d of DRAW) {
    if (d.id.startsWith("up:") || d.id === "out") continue;
    out[d.id] = EASE.pen(clamp01((f - d.f[0]) / (d.f[1] - d.f[0])));
  }
  return out;
}

// ------------------------------------------------------------------ shapes (morphable polygons)

type Pt = [number, number];
/** paper plane, top-down, nose at origin, heading +x */
export const PLANE: Pt[] = ([[0, 0], [-46, -19], [-33, -3.5], [-38, 0], [-33, 3.5], [-46, 19]] as Pt[]).map(([x, y]) => [x * 1.45, y * 1.45] as Pt);
/** arrow cursor, tip at origin (screen orientation) */
export const CURSOR: Pt[] = ([[0, 0], [0, 37], [8.6, 28.6], [14.8, 42.2], [21, 39.5], [14.9, 26.1], [26.5, 26.1]] as Pt[]).map(([x, y]) => [x * 1.12, y * 1.12] as Pt);
/** heading of the cursor's tip (body -> tip), radians */
export const CURSOR_HEADING = Math.atan2(-25, -11);

export function resample(poly: Pt[], n: number): Pt[] {
  const segs: number[] = [];
  let tot = 0;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    segs.push(l);
    tot += l;
  }
  const out: Pt[] = [];
  let i = 0, acc = 0;
  for (let k = 0; k < n; k++) {
    const s = (k / n) * tot;
    while (acc + segs[i] < s && i < poly.length - 1) acc += segs[i++];
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const t = segs[i] > 0 ? (s - acc) / segs[i] : 0;
    out.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t)]);
  }
  return out;
}
export const rot = ([x, y]: Pt, a: number): Pt => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];
export const polyD = (pts: Pt[]) => "M" + pts.map((p) => `${p[0].toFixed(2)} ${p[1].toFixed(2)}`).join("L") + "Z";

// ------------------------------------------------------------------ camera

export interface Cam { x: number; y: number; z: number; r: number }

const logLerp = (a: number, b: number, u: number) => a * Math.pow(b / a, u);
const mixCam = (a: Cam, b: Cam, u: number): Cam => ({ x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), z: logLerp(a.z, b.z, u), r: lerp(a.r, b.r, u) });

/**
 * Per-format framing. "hole" is where the light's circle sits on screen during the stage beat.
 */
const FR = {
  "9x16": { stageZ: [5.7, 6.4], holeY: 860, badge: { x: 540, y: 2790 + 40 / 2.2, z: 2.2 }, fold: { x: 540, y: 2590, z: 3.3 }, followZ: 1.5, lead: 150, globe: { x: 540, y: 845, z: 1.0 }, web: { x: 540, y: 820, z: 0.9 }, drawZ: 1.32 },
  "16x9": { stageZ: [4.1, 4.6], holeY: 470, badge: { x: 540, y: 2790, z: 1.62 }, fold: { x: 540, y: 2585, z: 2.5 }, followZ: 1.15, lead: 170, globe: { x: 600, y: 860, z: 0.98 }, web: { x: 540, y: 770, z: 1.0 }, drawZ: 1.25 },
} as const;

let finalCam16: Cam | null = null;
export function setFinal16(c: Cam) {
  finalCam16 = c;
}
export const finalCam = (fmt: Fmt): Cam => (fmt === "9x16" ? { x: 540, y: 960, z: 1, r: 0 } : finalCam16 ?? { x: 700, y: 731, z: 1.25, r: 0 });

function baseCam(f: number, fmt: Fmt): Cam {
  const F = FR[fmt];
  const { H } = DIM[fmt];
  // stage: a slow push in on the light
  const zS = logLerp(F.stageZ[0], F.stageZ[1], bez(0.33, 0, 0.4, 1)(clamp01(f / T.pull[0])));
  const stage: Cam = { x: HOLE.x, y: HOLE.y + (H / 2 - F.holeY) / zS, z: zS, r: 0 };
  const badge: Cam = { ...F.badge, r: 0 };
  if (f < T.pull[0]) return stage;
  const foldC: Cam = { ...F.fold, r: 0 };
  if (f < T.release) return mixCam(stage, badge, bez(0.6, 0, 0.2, 1)(clamp01((f - T.pull[0]) / (T.pull[1] - T.pull[0]))));
  if (f < T.whip[0]) return mixCam(badge, foldC, bez(0.5, 0, 0.35, 1)(clamp01((f - T.release) / (T.dart[1] - T.release))));
  // follow: the camera leads the plane along the path
  const P = strap();
  const s = sPlane(f);
  const c = at(P, Math.min(P.len, s + F.lead));
  // a chase camera banks into the turn over the top of the orbit, then levels out
  const follow: Cam = { x: c.x, y: c.y, z: F.followZ, r: 5.5 * Math.max(0, Math.sin(c.a + Math.PI / 2)) * clamp01((f - T.whip[1] + 10) / 20) };
  const globe: Cam = { ...F.globe, r: 0 };
  const web: Cam = { ...F.web, r: 0 };
  if (f < T.toGlobe[0]) {
    const u = bez(0.7, 0, 0.25, 1)(clamp01((f - T.whip[0]) / (T.whip[1] - T.whip[0])));
    return mixCam(foldC, follow, u);
  }
  if (f < T.window[0]) return mixCam(follow, globe, EASE.travel(clamp01((f - T.toGlobe[0]) / (T.toGlobe[1] - T.toGlobe[0]))));
  const toWeb = mixCam(globe, web, EASE.travel(clamp01((f - T.window[0]) / (T.window[1] + 6 - T.window[0]))));
  if (f < T.draw0 - 10) return toWeb;
  // drawing: the camera leans in and leads the cursor (smoothed over its path)
  let sx = 0, sy = 0, n = 0;
  for (let k = -6; k <= 12; k += 2) {
    const c2 = cursorAt(Math.min(f + k, T.toFinal[0] + 10), fmt);
    sx += c2.x;
    sy += c2.y;
    n++;
  }
    // keep the whole mark in frame: lean along x only a little around the mark's centre, follow y more
  const L = LOGO();
  const mx = L.x + L.w / 2;
  const draw: Cam = { x: Math.min(mx + 50, Math.max(mx - 50, lerp(mx, sx / n, 0.3))), y: lerp(L.y + 140, sy / n, 0.5), z: F.drawZ, r: 0 };
  const inDraw = mixCam(web, draw, EASE.travel(clamp01((f - (T.draw0 - 10)) / 22)));
  if (f < T.toFinal[0]) return inDraw;
  return mixCam(inDraw, finalCam(fmt), bez(0.55, 0, 0.2, 1)(clamp01((f - T.toFinal[0]) / (T.toFinal[1] - T.toFinal[0]))));
}

/** hand-held float envelope: alive while we're travelling / waiting, dead still at the rests and the end card */
function floatEnv(f: number) {
  const k = (a: number, b: number, c: number, d: number) => clamp01((f - a) / (b - a)) * (1 - clamp01((f - c) / (d - c)));
  return 0.8 * k(-1, 0, 40, 56) + 1.0 * k(186, 204, 244, 258) + 0.55 * k(258, 272, 330, 345);
}
const n1 = (f: number, s: number) => Math.sin(f * 0.071 + s) * 0.55 + Math.sin(f * 0.137 + 2.1 * s) * 0.3 + Math.sin(f * 0.031 + 0.7 * s) * 0.15;

function shake(f: number) {
  let x = 0, y = 0;
  const hit = (f0: number, amp: number) => {
    const dt = f - f0;
    if (dt < 0 || dt > 14) return;
    const e = amp * Math.exp(-dt / 3.2);
    y += e * Math.sin(dt * 2.6);
    x += e * 0.35 * Math.sin(dt * 3.7 + 1);
  };
  hit(T.clip, 10);
  hit(T.land, 4);
  return { x, y };
}

/** camera + screen-space offsets */
export function camAt(f: number, fmt: Fmt) {
  const c = baseCam(f, fmt);
  const e = floatEnv(f);
  const sh = shake(f);
  return { ...c, ox: e * 4.5 * n1(f, 0.3) + sh.x, oy: e * 3.5 * n1(f, 1.9) + sh.y, roll: e * 0.22 * n1(f, 4.1) };
}

export function camTransform(f: number, fmt: Fmt) {
  const { W, H } = DIM[fmt];
  const c = camAt(f, fmt);
  return `translate(${(W / 2 + c.ox).toFixed(3)} ${(H / 2 + c.oy).toFixed(3)}) rotate(${(c.r + c.roll).toFixed(4)}) scale(${c.z.toFixed(5)}) translate(${(-c.x).toFixed(3)} ${(-c.y).toFixed(3)})`;
}

/** world -> screen (for motion-blur sampling decisions) */
export function toScreen(f: number, fmt: Fmt, wx: number, wy: number) {
  const { W, H } = DIM[fmt];
  const c = camAt(f, fmt);
  const a = ((c.r + c.roll) * Math.PI) / 180;
  const [rx, ry] = rot([(wx - c.x) * c.z, (wy - c.y) * c.z], a);
  return { x: W / 2 + c.ox + rx, y: H / 2 + c.oy + ry };
}
export function fromScreen(f: number, fmt: Fmt, sx: number, sy: number) {
  const { W, H } = DIM[fmt];
  const c = camAt(f, fmt);
  const a = ((c.r + c.roll) * Math.PI) / 180;
  const [rx, ry] = rot([sx - W / 2 - c.ox, sy - H / 2 - c.oy], -a);
  return { x: c.x + rx / c.z, y: c.y + ry / c.z };
}
