/**
 * Folded-paper engine (Canvas 2D, deterministic). Rigid origami: the sheet is a tree of flat panels joined by
 * hinge creases; each panel's pose is its parent's pose times a rotation about its crease. Faces are projected
 * through a long-lens camera, sorted back to front and flat-shaded (one Lambert value per face, no speculars), the
 * sheet's two sides are two papers (warm white face, violet back, like kami), and every face carries the sheet's own
 * fibre grain, mapped through the face so it travels and turns with the paper.
 *
 * Written for the PhE origami film. Rigid-panel kinematics after the rigid-origami model in Ghassaei, Demaine &
 * Gershenfeld, "Fast, Interactive Origami Simulation using GPU Computation" (OSME 2018): here the crease angles are
 * authored per frame instead of solved, and the one non-rigid corner (the tray gusset) is solved by trilateration.
 */

export type V3 = [number, number, number];
export type V2 = [number, number];

// ------------------------------------------------------------------ vectors

export const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const mul = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
export const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const len = (a: V3) => Math.hypot(a[0], a[1], a[2]);
export const norm = (a: V3): V3 => mul(a, 1 / (len(a) || 1));

// ------------------------------------------------------------------ rigid transforms (3x3 rotation + translation)

export interface Xf { m: number[]; t: V3 }
export const IDENT: Xf = { m: [1, 0, 0, 0, 1, 0, 0, 0, 1], t: [0, 0, 0] };
export const apply = (x: Xf, p: V3): V3 => [
  x.m[0] * p[0] + x.m[1] * p[1] + x.m[2] * p[2] + x.t[0],
  x.m[3] * p[0] + x.m[4] * p[1] + x.m[5] * p[2] + x.t[1],
  x.m[6] * p[0] + x.m[7] * p[1] + x.m[8] * p[2] + x.t[2],
];
export const applyDir = (x: Xf, p: V3): V3 => [
  x.m[0] * p[0] + x.m[1] * p[1] + x.m[2] * p[2],
  x.m[3] * p[0] + x.m[4] * p[1] + x.m[5] * p[2],
  x.m[6] * p[0] + x.m[7] * p[1] + x.m[8] * p[2],
];
export function compose(a: Xf, b: Xf): Xf {
  // a ∘ b
  const m = new Array(9).fill(0);
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) m[i * 3 + j] += a.m[i * 3 + k] * b.m[k * 3 + j];
  return { m, t: apply(a, b.t) };
}
/** rotation by angle about the line through p with direction axis (right-handed) */
export function rotAbout(p: V3, axis: V3, ang: number): Xf {
  const [x, y, z] = norm(axis), c = Math.cos(ang), s = Math.sin(ang), C = 1 - c;
  const m = [c + x * x * C, x * y * C - z * s, x * z * C + y * s, y * x * C + z * s, c + y * y * C, y * z * C - x * s, z * x * C - y * s, z * y * C + x * s, c + z * z * C];
  const r: Xf = { m, t: [0, 0, 0] };
  const rp = apply(r, p);
  return { m, t: sub(p, rp) };
}
export const translate = (t: V3): Xf => ({ m: IDENT.m.slice(), t });

/** the point(s) at distances r0, r1, r2 from p0, p1, p2 (three-sphere intersection); null if degenerate */
export function trilaterate(p0: V3, p1: V3, p2: V3, r0: number, r1: number, r2: number): [V3, V3] | null {
  const ex = norm(sub(p1, p0));
  const i = dot(ex, sub(p2, p0));
  const tmp = sub(sub(p2, p0), mul(ex, i));
  if (len(tmp) < 1e-6 || len(sub(p1, p0)) < 1e-6) return null;
  const ey = norm(tmp);
  const ez = cross(ex, ey);
  const d = len(sub(p1, p0));
  const j = dot(ey, sub(p2, p0));
  const x = (r0 * r0 - r1 * r1 + d * d) / (2 * d);
  const y = (r0 * r0 - r2 * r2 + i * i + j * j) / (2 * j) - (i / j) * x;
  const z2 = r0 * r0 - x * x - y * y;
  const z = Math.sqrt(Math.max(0, z2));
  const base = add(add(p0, mul(ex, x)), mul(ey, y));
  return [add(base, mul(ez, z)), sub(base, mul(ez, z))];
}

// ------------------------------------------------------------------ camera

export interface Cam {
  /** world point that lands on (cx, cy) */
  target: V3;
  /** 90° = straight down */
  elev: number;
  /** 0 = camera on the +Y (front) side */
  azim: number;
  /** distance to target (world units); long = flatter */
  dist: number;
  /** px per world unit at the target */
  zoom: number;
  cx: number;
  cy: number;
  /** screen roll (radians) */
  roll?: number;
}
export interface CamBasis { C: V3; r: V3; u: V3; f: V3; F: number; cx: number; cy: number; roll: number }
export function basis(c: Cam): CamBasis {
  const ce = Math.cos(c.elev), se = Math.sin(c.elev), ca = Math.cos(c.azim), sa = Math.sin(c.azim);
  const dir: V3 = [sa * ce, ca * ce, se];
  const C = add(c.target, mul(dir, c.dist));
  const f = norm(sub(c.target, C));
  const r: V3 = [ca, -sa, 0];
  const u = cross(f, r);
  return { C, r, u, f, F: c.zoom * c.dist, cx: c.cx, cy: c.cy, roll: c.roll ?? 0 };
}
/** world -> screen [x, y, depth] */
export function project(b: CamBasis, p: V3): V3 {
  const d = sub(p, b.C);
  const zc = Math.max(1e-3, dot(d, b.f));
  let x = (b.F * dot(d, b.r)) / zc, y = (-b.F * dot(d, b.u)) / zc;
  if (b.roll) {
    const c = Math.cos(b.roll), s = Math.sin(b.roll);
    [x, y] = [x * c - y * s, x * s + y * c];
  }
  return [b.cx + x, b.cy + y, zc];
}
/** the affine map (canvas setTransform args) that takes plane coords (u, v) at height h to screen; exact when the
 *  plane is seen straight on, a close fit otherwise (used for print/grain on flat sheets) */
export function planeAffine(b: CamBasis, o: V3, ex: V3 = [1, 0, 0], ey: V3 = [0, 1, 0]): [number, number, number, number, number, number] {
  const p0 = project(b, o), p1 = project(b, add(o, ex)), p2 = project(b, add(o, ey));
  return [p1[0] - p0[0], p1[1] - p0[1], p2[0] - p0[0], p2[1] - p0[1], p0[0], p0[1]];
}

// ------------------------------------------------------------------ randomness

export function mulberry(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ------------------------------------------------------------------ paper grain (a seeded fibre tile)

const tiles = new Map<string, HTMLCanvasElement>();
/**
 * A 512 px tile of paper: pulp mottling (soft blobs, light and dark) and short fibres. Drawn over a face at low alpha,
 * it reads as the paper's own tooth. dark=true gives the tile for coloured stock (lighter fibres show on violet).
 */
export function grainTile(seed: number, kind: "white" | "colour" | "table"): HTMLCanvasElement {
  const key = `${seed}:${kind}`;
  const hit = tiles.get(key);
  if (hit) return hit;
  const S = 512;
  const c = document.createElement("canvas");
  c.width = S;
  c.height = S;
  const g = c.getContext("2d")!;
  const R = mulberry(seed);
  const wrap = (fn: (dx: number, dy: number) => void) => {
    for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) fn(dx, dy);
  };
  // pulp mottling
  const blobs = kind === "table" ? 260 : 200;
  for (let i = 0; i < blobs; i++) {
    const x = R() * S, y = R() * S, r = 10 + R() * 46, light = R() < 0.5;
    const a = (kind === "colour" ? 0.05 : 0.035) * (0.4 + R() * 0.6);
    wrap((dx, dy) => {
      const gr = g.createRadialGradient(x + dx, y + dy, 0, x + dx, y + dy, r);
      const col = light ? "255,255,255" : kind === "colour" ? "10,4,30" : "92,78,58";
      gr.addColorStop(0, `rgba(${col},${a})`);
      gr.addColorStop(1, `rgba(${col},0)`);
      g.fillStyle = gr;
      g.fillRect(x + dx - r, y + dy - r, 2 * r, 2 * r);
    });
  }
  // fibres: short curved hairs, mostly a touch darker than the sheet, some lighter
  const fibres = kind === "table" ? 700 : 1100;
  g.lineCap = "round";
  for (let i = 0; i < fibres; i++) {
    const x = R() * S, y = R() * S, L = 3 + R() * (kind === "table" ? 10 : 16), a0 = R() * Math.PI * 2, bend = (R() - 0.5) * 0.9;
    const light = R() < (kind === "colour" ? 0.6 : 0.35);
    const alpha = (light ? 0.16 : 0.07) * (0.35 + R() * 0.65);
    g.strokeStyle = light ? `rgba(255,255,255,${alpha})` : kind === "colour" ? `rgba(8,2,26,${alpha * 1.4})` : `rgba(70,58,40,${alpha})`;
    g.lineWidth = 0.5 + R() * 0.7;
    wrap((dx, dy) => {
      g.beginPath();
      let px = x + dx, py = y + dy, a = a0;
      g.moveTo(px, py);
      for (let k = 0; k < 4; k++) {
        a += bend * 0.5;
        px += (Math.cos(a) * L) / 4;
        py += (Math.sin(a) * L) / 4;
        g.lineTo(px, py);
      }
      g.stroke();
    });
  }
  // fine tooth
  const img = g.getImageData(0, 0, S, S);
  const d = img.data;
  for (let i = 0; i < d.length; i += 4) {
    if (R() < 0.18) {
      const v = R() < 0.5 ? 0 : 255;
      const a = (kind === "colour" ? 10 : 7) * R();
      const ai = d[i + 3] / 255, an = a / 255, out = an + ai * (1 - an);
      if (out > 0) {
        for (let k = 0; k < 3; k++) d[i + k] = (v * an + d[i + k] * ai * (1 - an)) / out;
        d[i + 3] = out * 255;
      }
    }
  }
  g.putImageData(img, 0, 0);
  tiles.set(key, c);
  return c;
}

// ------------------------------------------------------------------ colour

export const hex = (h: string): V3 => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
export const rgb = (c: V3, a = 1) => (a >= 1 ? `rgb(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])})` : `rgba(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])},${a})`);
export const mix = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];

// ------------------------------------------------------------------ easing

export const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const seg = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));
export const smooth = (u: number) => u * u * (3 - 2 * u);
export const inOutCubic = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - (-2 * u + 2) ** 3 / 2);
export const inOutQuint = (u: number) => (u < 0.5 ? 16 * u ** 5 : 1 - (-2 * u + 2) ** 5 / 2);
export const outCubic = (u: number) => 1 - (1 - u) ** 3;
export const inCubic = (u: number) => u * u * u;
export const outQuint = (u: number) => 1 - (1 - u) ** 5;
/** cubic bezier ease (CSS style) */
export function bez(x1: number, y1: number, x2: number, y2: number) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const X = (t: number) => ((ax * t + bx) * t + cx) * t;
  const Y = (t: number) => ((ay * t + by) * t + cy) * t;
  return (x: number) => {
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    let t = x;
    for (let i = 0; i < 8; i++) {
      const dx = X(t) - x;
      const d = (3 * ax * t + 2 * bx) * t + cx;
      if (Math.abs(dx) < 1e-6 || Math.abs(d) < 1e-6) break;
      t -= dx / d;
    }
    return Y(Math.min(1, Math.max(0, t)));
  };
}
/** a fold that is pressed home and springs back a touch: anticipation, travel, a small overshoot, a damped settle */
export function foldCurve(f: number, a: number, b: number, o: { antic?: number; over?: number; settle?: number } = {}) {
  const antic = o.antic ?? 0.05, over = o.over ?? 0.06, settle = o.settle ?? 14;
  if (f <= a) return 0;
  const u = (f - a) / (b - a);
  if (u < 1) {
    const e = bez(0.55, 0, 0.25, 1)(u);
    const pre = -antic * Math.sin(Math.PI * clamp01(u / 0.28)) * (u < 0.28 ? 1 : 0);
    return e * (1 + over * smooth(clamp01((u - 0.6) / 0.4))) + pre;
  }
  const dt = f - b;
  return 1 + over * Math.cos((dt / settle) * Math.PI * 1.1) * Math.exp(-dt / (settle * 0.55));
}
