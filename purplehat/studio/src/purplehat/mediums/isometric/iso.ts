/**
 * Hairline isometric kernel (written for this film; the drawing rules follow the study behind
 * lucasmarkes/hairline, MIT, and the "build it as a machine" method of wheresryan22/anatomy, MIT —
 * no code is copied from either).
 *
 * World: x/y on the ground (logo units, y = south), z up. Orthographic camera: turn the ground by an azimuth,
 * squash y by k = sin(elevation), lift z by cos(elevation). k = 0.5 is the 2:1 isometric rest view; k = 1 with
 * az = 0 is the plan view, where world x/y map 1:1 to the screen (this is how the machine becomes the mark).
 *
 * Solids are the hull of two rounded rings (foot + lid): no vertical corner is ever drawn. Their only inner
 * line is one dim crease on the lid. Plates are filled with paper and painted back to front, so near things
 * hide far things honestly (no hidden-line maths needed).
 */
export type V2 = [number, number];
export type V3 = [number, number, number];

export interface Cam { az: number; k: number; S: number; ox: number; oy: number }

export const rad = (d: number) => (d * Math.PI) / 180;
export const clamp = (v: number, a: number, b: number) => (v < a ? a : v > b ? b : v);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

export function project(C: Cam) {
  const c = Math.cos(C.az), s = Math.sin(C.az), zf = Math.sqrt(Math.max(0, 1 - C.k * C.k));
  return (x: number, y: number, z: number): V2 => {
    const X = x * c - y * s, Y = x * s + y * c;
    return [C.ox + C.S * X, C.oy + C.S * (Y * C.k - z * zf)];
  };
}
export type Proj = ReturnType<typeof project>;

/** A camera that puts world point `t` at screen point `at`. */
export function camLook(t: V3, at: V2, azDeg: number, k: number, S: number): Cam {
  const C: Cam = { az: rad(azDeg), k, S, ox: 0, oy: 0 };
  const p = project(C)(t[0], t[1], t[2]);
  C.ox = at[0] - p[0];
  C.oy = at[1] - p[1];
  return C;
}

/** Depth toward the viewer (bigger = nearer). Used to paint back to front. */
export function depthOf(C: Cam) {
  const s = Math.sin(C.az), c = Math.cos(C.az), ce = Math.sqrt(Math.max(0, 1 - C.k * C.k));
  return (x: number, y: number, z: number) => (x * s + y * c) * ce + z * C.k;
}

/* ---------------------------------------------------------------- 2D rings (local u/v with outward normals) */

export type Sample = { u: number; v: number; nu: number; nv: number };

export function rrect(u0: number, v0: number, u1: number, v1: number, r: number, n = 5): Sample[] {
  r = Math.max(0, Math.min(r, (u1 - u0) / 2, (v1 - v0) / 2));
  const out: Sample[] = [];
  const corners: Array<[number, number, number]> = [[u1 - r, v1 - r, 0], [u0 + r, v1 - r, 90], [u0 + r, v0 + r, 180], [u1 - r, v0 + r, 270]];
  for (const [cu, cv, a0] of corners)
    for (let i = 0; i <= n; i++) {
      const a = rad(a0 + (90 * i) / n);
      out.push({ u: cu + r * Math.cos(a), v: cv + r * Math.sin(a), nu: Math.cos(a), nv: Math.sin(a) });
    }
  return out;
}
export function circle(R: number, n = 48, cu = 0, cv = 0): Sample[] {
  const out: Sample[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    out.push({ u: cu + R * Math.cos(a), v: cv + R * Math.sin(a), nu: Math.cos(a), nv: Math.sin(a) });
  }
  return out;
}

export function hull(input: V2[]): V2[] {
  const pts = input.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o: V2, a: V2, b: V2) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: V2[] = [], up: V2[] = [];
  for (const p of pts) { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
  for (let i = pts.length - 1; i >= 0; i--) { const p = pts[i]; while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p); }
  lo.pop(); up.pop();
  return lo.concat(up);
}

/* ---------------------------------------------------------------- frames: local (u, v, w) -> world */

export interface Frame3 { o: V3; U: V3; V: V3; W: V3 }
export const upright = (x: number, y: number, z: number, yawDeg = 0): Frame3 => {
  const a = rad(yawDeg), c = Math.cos(a), s = Math.sin(a);
  return { o: [x, y, z], U: [c, s, 0], V: [-s, c, 0], W: [0, 0, 1] };
};
/** rotate a frame about its local U axis (pitch) by deg */
export function pitchU(F: Frame3, deg: number): Frame3 {
  const a = rad(deg), c = Math.cos(a), s = Math.sin(a);
  const V: V3 = [F.V[0] * c + F.W[0] * s, F.V[1] * c + F.W[1] * s, F.V[2] * c + F.W[2] * s];
  const W: V3 = [F.W[0] * c - F.V[0] * s, F.W[1] * c - F.V[1] * s, F.W[2] * c - F.V[2] * s];
  return { o: F.o, U: F.U, V, W };
}
/** rotate a frame about its local V axis by deg */
export function pitchV(F: Frame3, deg: number): Frame3 {
  const a = rad(deg), c = Math.cos(a), s = Math.sin(a);
  const W: V3 = [F.W[0] * c + F.U[0] * s, F.W[1] * c + F.U[1] * s, F.W[2] * c + F.U[2] * s];
  const U: V3 = [F.U[0] * c - F.W[0] * s, F.U[1] * c - F.W[1] * s, F.U[2] * c - F.W[2] * s];
  return { o: F.o, U, V: F.V, W };
}
export const at = (F: Frame3, u: number, v: number, w: number): V3 => [
  F.o[0] + F.U[0] * u + F.V[0] * v + F.W[0] * w,
  F.o[1] + F.U[1] * u + F.V[1] * v + F.W[1] * w,
  F.o[2] + F.U[2] * u + F.V[2] * v + F.W[2] * w,
];

/* ---------------------------------------------------------------- polylines */

export const plen = (pts: V2[]) => {
  let L = 0;
  for (let i = 1; i < pts.length; i++) L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
  return L;
};
/** the part of a polyline between fractions a and b of its length */
export function part(pts: V2[], a: number, b: number): V2[] {
  if (b <= a || pts.length < 2) return [];
  if (a <= 0 && b >= 1) return pts;
  const L = plen(pts), A = a * L, B = b * L;
  const out: V2[] = [];
  let acc = 0;
  for (let i = 1; i < pts.length; i++) {
    const p = pts[i - 1], q = pts[i];
    const d = Math.hypot(q[0] - p[0], q[1] - p[1]);
    const s0 = acc, s1 = acc + d;
    if (s1 >= A && s0 <= B && d > 0) {
      const ta = clamp((A - s0) / d, 0, 1), tb = clamp((B - s0) / d, 0, 1);
      const pa: V2 = [p[0] + (q[0] - p[0]) * ta, p[1] + (q[1] - p[1]) * ta];
      const pb: V2 = [p[0] + (q[0] - p[0]) * tb, p[1] + (q[1] - p[1]) * tb];
      if (!out.length) out.push(pa);
      out.push(pb);
    }
    acc = s1;
    if (acc > B) break;
  }
  return out;
}
export const r1 = (n: number) => Math.round(n * 10) / 10;
export const dOpen = (pts: V2[]) => (pts.length < 2 ? "" : "M" + pts.map((p) => r1(p[0]) + " " + r1(p[1])).join("L"));
export const dClosed = (pts: V2[]) => (pts.length < 3 ? "" : dOpen(pts) + "Z");

/* ---------------------------------------------------------------- ground paths (world x/y, sampled) */

export interface GPath { pts: V2[]; s: number[]; len: number }
export function gpath(pts: V2[]): GPath {
  const s = [0];
  for (let i = 1; i < pts.length; i++) s.push(s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return { pts, s, len: s[s.length - 1] };
}
/** point + unit tangent at arc length d */
export function along(P: GPath, d: number): { p: V2; t: V2 } {
  d = clamp(d, 0, P.len);
  let lo = 0, hi = P.s.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (P.s[m] <= d) lo = m; else hi = m; }
  const a = P.pts[lo], b = P.pts[hi], seg = P.s[hi] - P.s[lo] || 1, u = (d - P.s[lo]) / seg;
  const tx = (b[0] - a[0]) / seg, ty = (b[1] - a[1]) / seg;
  return { p: [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u], t: [tx, ty] };
}
export function lineTo(out: V2[], a: V2, b: V2, step = 1.5) {
  const n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / step));
  for (let i = out.length && out[out.length - 1][0] === a[0] && out[out.length - 1][1] === a[1] ? 1 : 0; i <= n; i++)
    out.push([a[0] + ((b[0] - a[0]) * i) / n, a[1] + ((b[1] - a[1]) * i) / n]);
}
export function arcTo(out: V2[], c: V2, r: number, a0: number, a1: number, step = 1.5) {
  const n = Math.max(2, Math.ceil((Math.abs(a1 - a0) * r) / step));
  for (let i = out.length ? 1 : 0; i <= n; i++) {
    const a = a0 + ((a1 - a0) * i) / n;
    out.push([c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)]);
  }
}

/** Sample an absolute SVG path made of M / L / A (circular arcs) — the master logo's centre lines. */
export function sampleSvg(d: string, step = 1.5): V2[] {
  const tok = d.match(/[MLA]|-?\d*\.?\d+(?:e-?\d+)?/g) ?? [];
  const out: V2[] = [];
  let i = 0, cur: V2 = [0, 0];
  const num = () => parseFloat(tok[i++]);
  while (i < tok.length) {
    const cmd = tok[i++];
    if (cmd === "M") { cur = [num(), num()]; out.push(cur); }
    else if (cmd === "L") { const p: V2 = [num(), num()]; lineTo(out, cur, p, step); cur = p; }
    else if (cmd === "A") {
      const r = num(); num(); num(); const large = num(); const sweep = num(); const p: V2 = [num(), num()];
      // endpoint -> centre (rx = ry, no rotation)
      const mx = (cur[0] - p[0]) / 2, my = (cur[1] - p[1]) / 2;
      const dd = mx * mx + my * my, rr = Math.max(r * r, dd);
      let f = Math.sqrt(Math.max(0, (rr - dd) / dd));
      if (large === sweep) f = -f;
      const cx = (cur[0] + p[0]) / 2 + f * my, cy = (cur[1] + p[1]) / 2 - f * mx;
      const R = Math.sqrt(rr);
      let a0 = Math.atan2(cur[1] - cy, cur[0] - cx), a1 = Math.atan2(p[1] - cy, p[0] - cx);
      if (sweep && a1 < a0) a1 += Math.PI * 2;
      if (!sweep && a1 > a0) a1 -= Math.PI * 2;
      arcTo(out, [cx, cy], R, a0, a1, step);
      cur = p;
    }
  }
  return out;
}

/** Closed outline of a round-capped stroke of half-width h along a centre line (the groove the ink will fill). */
export function strokeOutline(c: V2[], h: number): V2[] {
  const n = c.length;
  const nrm = (i: number): V2 => {
    const a = c[Math.max(0, i - 1)], b = c[Math.min(n - 1, i + 1)];
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    return [-(b[1] - a[1]) / L, (b[0] - a[0]) / L];
  };
  const left: V2[] = [], right: V2[] = [];
  for (let i = 0; i < n; i++) { const m = nrm(i); left.push([c[i][0] + m[0] * h, c[i][1] + m[1] * h]); right.push([c[i][0] - m[0] * h, c[i][1] - m[1] * h]); }
  const cap = (p: V2, m: V2, from: 1 | -1): V2[] => {
    const a0 = Math.atan2(m[1] * from, m[0] * from), out: V2[] = [];
    for (let k = 1; k < 16; k++) { const a = a0 - (Math.PI * k) / 16; out.push([p[0] + h * Math.cos(a), p[1] + h * Math.sin(a)]); }
    return out;
  };
  const mEnd = nrm(n - 1), mStart = nrm(0);
  return [...left, ...cap(c[n - 1], mEnd, 1), ...right.reverse(), ...cap(c[0], mStart, -1)];
}
