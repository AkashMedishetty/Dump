// doodles.js — the drawing "score": strokes as timed points, a library of hand-drawn motifs for the
// sample wall and the demo guests, and the geometry every medium needs (smoothed, resampled strokes,
// nib ribbons, wash shapes, a pixel raster, and a film timeline that keeps the hand's own rhythm).
// Original code. Idea after alexgreensh/anidoodle (Apache-2.0): a picture is a list of marks, and the
// film of it being made replays those marks in the order an artist in that medium works.

export function mulberry(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const TAU = Math.PI * 2;
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;

// ---------------------------------------------------------------- motif construction (unit square)
// A shape is a function s∈[0,1] → [x, y]. trace() samples it with a slow, low-frequency hand wobble,
// and lets closed shapes overshoot their start a little, the way a quick hand closes a loop.
function wobble(r, amp) {
  const f1 = 1.2 + r() * 1.6, f2 = 2.8 + r() * 2.4, p1 = r() * TAU, p2 = r() * TAU, p3 = r() * TAU, p4 = r() * TAU;
  return (s) => [amp * (Math.sin(s * f1 * TAU + p1) * 0.7 + Math.sin(s * f2 * TAU + p2) * 0.3), amp * (Math.sin(s * f1 * TAU + p3) * 0.7 + Math.sin(s * f2 * TAU + p4) * 0.3)];
}
function trace(r, fn, { n = 40, closed = false, amp = 0.0045, over = 0.04 } = {}) {
  const w = wobble(r, amp), end = closed ? 1 + over * (0.6 + r() * 0.8) : 1, pts = [];
  const drift = closed ? [(r() - 0.5) * 0.02, (r() - 0.5) * 0.02] : [0, 0];
  const m = Math.max(8, Math.round(n * end * 2.5));
  for (let i = 0; i <= m; i++) {
    const s = (i / m) * end, [x, y] = fn(closed ? s % 1 : s), [dx, dy] = w(s);
    const k = s > 1 ? (s - 1) / over : 0;
    pts.push([x + dx + drift[0] * k, y + dy + drift[1] * k]);
  }
  return { pts, closed };
}
const ell = (cx, cy, rx, ry, rot = 0, a0 = -Math.PI / 2, dir = 1, shape = null) => (s) => {
  const a = a0 + dir * s * TAU, rr = shape ? shape(a) : 1, x = Math.cos(a) * rx * rr, y = Math.sin(a) * ry * rr;
  const c = Math.cos(rot), sn = Math.sin(rot); return [cx + x * c - y * sn, cy + x * sn + y * c];
};
// piecewise-linear path through points (s by arc length)
const poly = (P, closed = false) => {
  const Q = closed ? [...P, P[0]] : P, L = [0];
  for (let i = 1; i < Q.length; i++) L.push(L[i - 1] + Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1]));
  const T = L[L.length - 1];
  return (s) => { const d = s * T; let i = 1; while (i < L.length - 1 && L[i] < d) i++; const f = (d - L[i - 1]) / ((L[i] - L[i - 1]) || 1); return [Q[i - 1][0] + (Q[i][0] - Q[i - 1][0]) * f, Q[i - 1][1] + (Q[i][1] - Q[i - 1][1]) * f]; };
};
const polyLen = (P, closed) => { let l = 0; const Q = closed ? [...P, P[0]] : P; for (let i = 1; i < Q.length; i++) l += Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1]); return l; };
const line = (r, a, b, o = {}) => trace(r, poly([a, b]), { n: Math.max(6, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) * 60)), amp: 0.003, ...o });
const P = (r, pts, closed = false, o = {}) => trace(r, poly(pts, closed), { n: Math.max(10, Math.round(polyLen(pts, closed) * 70)), closed, amp: 0.0035, ...o });
const E = (r, cx, cy, rx, ry, o = {}) => (rx = Math.max(rx, 0.017), ry = Math.max(ry, 0.017), trace(r, ell(cx, cy, rx, ry, o.rot || 0, o.a0 ?? (-Math.PI / 2 - 0.5 + r()), o.dir || 1, o.shape), { n: Math.max(16, Math.round((rx + ry) * 160)), closed: o.closed ?? true, amp: o.amp ?? 0.004 }));
const arc = (r, cx, cy, rx, ry, a0, a1, o = {}) => trace(r, (s) => { const a = a0 + (a1 - a0) * s; return [cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]; }, { n: Math.max(10, Math.round(Math.abs(a1 - a0) * (rx + ry) * 60)), amp: 0.003, ...o });
const wave = (r, x0, x1, y, amp, waves, o = {}) => trace(r, (s) => [x0 + (x1 - x0) * s, y + Math.sin(s * waves * TAU) * amp], { n: Math.round(waves * 16), amp: 0.002, ...o });
const spiral = (r, cx, cy, r0, r1, turns) => trace(r, (s) => { const a = s * turns * TAU, rr = r0 + (r1 - r0) * s; return [cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]; }, { n: Math.round(turns * 40), amp: 0.002 });

export const MOTIFS = {
  sun: (r) => {
    const out = [E(r, 0.5, 0.5, 0.17, 0.17)];
    for (let i = 0; i < 10; i++) { const a = i / 10 * TAU + 0.15, l0 = 0.24, l1 = i % 2 ? 0.33 : 0.38; out.push(line(r, [0.5 + Math.cos(a) * l0, 0.5 + Math.sin(a) * l0], [0.5 + Math.cos(a) * l1, 0.5 + Math.sin(a) * l1])); }
    out.push(arc(r, 0.5, 0.5, 0.08, 0.06, 0.4, Math.PI - 0.4));
    out.push(E(r, 0.44, 0.45, 0.012, 0.012), E(r, 0.56, 0.45, 0.012, 0.012));
    return out;
  },
  house: (r) => [
    P(r, [[0.24, 0.48], [0.24, 0.84], [0.76, 0.84], [0.76, 0.48]], true),
    P(r, [[0.17, 0.52], [0.5, 0.2], [0.83, 0.52]]),
    P(r, [[0.63, 0.32], [0.63, 0.2], [0.71, 0.2], [0.71, 0.4]]),
    P(r, [[0.43, 0.84], [0.43, 0.64], [0.55, 0.64], [0.55, 0.84]]),
    P(r, [[0.3, 0.56], [0.39, 0.56], [0.39, 0.65], [0.3, 0.65]], true),
    P(r, [[0.62, 0.56], [0.71, 0.56], [0.71, 0.65], [0.62, 0.65]], true),
    line(r, [0.1, 0.86], [0.9, 0.86]),
  ],
  flower: (r) => {
    const out = [], cx = 0.5, cy = 0.34;
    for (let i = 0; i < 6; i++) { const a = i / 6 * TAU - Math.PI / 2; out.push(E(r, cx + Math.cos(a) * 0.12, cy + Math.sin(a) * 0.12, 0.085, 0.05, { rot: a })); }
    out.unshift(E(r, cx, cy, 0.06, 0.06));
    out.push(trace(r, (s) => [cx + Math.sin(s * 3) * 0.03, cy + 0.15 + s * 0.48], { n: 30 }));
    out.push(E(r, 0.6, 0.66, 0.09, 0.035, { rot: -0.6 }), E(r, 0.4, 0.76, 0.08, 0.03, { rot: 0.6 }));
    return out;
  },
  fish: (r) => [
    trace(r, (s) => { const a = s * TAU; return [0.47 + Math.cos(a) * 0.27, 0.5 + Math.sin(a) * 0.15 * (0.75 + 0.25 * Math.cos(a))]; }, { n: 60, closed: true }),
    P(r, [[0.73, 0.5], [0.89, 0.36], [0.86, 0.5], [0.89, 0.64]], true),
    E(r, 0.32, 0.46, 0.025, 0.025),
    arc(r, 0.42, 0.5, 0.05, 0.11, -1.2, 1.2),
    P(r, [[0.5, 0.36], [0.57, 0.27], [0.63, 0.37]]),
    E(r, 0.17, 0.3, 0.025, 0.025), E(r, 0.12, 0.2, 0.017, 0.017), E(r, 0.16, 0.12, 0.011, 0.011),
  ],
  heart: (r) => [
    trace(r, (s) => { const a = s * TAU; return [0.5 + 0.3 * Math.pow(Math.sin(a), 3), 0.47 - 0.024 * (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a))]; }, { n: 70, closed: true }),
    arc(r, 0.5, 0.5, 0.17, 0.15, -2.6, -1.9),
    line(r, [0.84, 0.2], [0.84, 0.3]), line(r, [0.79, 0.25], [0.89, 0.25]),
    line(r, [0.14, 0.72], [0.14, 0.8]), line(r, [0.1, 0.76], [0.18, 0.76]),
  ],
  balloon: (r) => [
    E(r, 0.42, 0.33, 0.15, 0.19),
    P(r, [[0.42, 0.52], [0.39, 0.56], [0.45, 0.56]], true),
    trace(r, (s) => [0.42 + Math.sin(s * 9) * 0.03, 0.56 + s * 0.34], { n: 36 }),
    E(r, 0.67, 0.42, 0.1, 0.13),
    trace(r, (s) => [0.67 - s * 0.2 + Math.sin(s * 8) * 0.02, 0.55 + s * 0.33], { n: 30 }),
    arc(r, 0.42, 0.33, 0.09, 0.13, -2.7, -2.1),
  ],
  cat: (r) => [
    trace(r, ell(0.5, 0.55, 0.26, 0.22, 0, -Math.PI / 2, 1, (a) => 1 - 0.06 * Math.sin(a) ** 2), { n: 60, closed: true }),
    P(r, [[0.29, 0.43], [0.3, 0.2], [0.43, 0.35]]), P(r, [[0.57, 0.35], [0.7, 0.2], [0.71, 0.43]]),
    E(r, 0.41, 0.52, 0.032, 0.04), E(r, 0.59, 0.52, 0.032, 0.04),
    P(r, [[0.47, 0.6], [0.53, 0.6], [0.5, 0.64]], true),
    trace(r, (s) => [0.44 + s * 0.12, 0.67 + Math.abs(Math.sin(s * TAU)) * 0.025], { n: 24 }),
    line(r, [0.36, 0.62], [0.16, 0.58]), line(r, [0.36, 0.65], [0.15, 0.67]),
    line(r, [0.64, 0.62], [0.84, 0.58]), line(r, [0.64, 0.65], [0.85, 0.67]),
  ],
  tree: (r) => [
    trace(r, ell(0.5, 0.38, 0.27, 0.24, 0, -Math.PI / 2, 1, (a) => 1 + 0.09 * Math.sin(a * 7)), { n: 80, closed: true }),
    P(r, [[0.45, 0.6], [0.46, 0.86]]), P(r, [[0.55, 0.6], [0.54, 0.86]]),
    P(r, [[0.5, 0.72], [0.58, 0.64]]),
    trace(r, (s) => [0.12 + s * 0.76, 0.87 + Math.sin(s * 5) * 0.008], { n: 30 }),
    E(r, 0.4, 0.33, 0.02, 0.02), E(r, 0.6, 0.42, 0.02, 0.02), E(r, 0.52, 0.27, 0.02, 0.02),
  ],
  rocket: (r) => [
    trace(r, (s) => { const a = s * TAU; const y = Math.cos(a), x = Math.sin(a); return [0.5 + x * 0.12 * (y < 0 ? 1 : 1 - 0.75 * y * y), 0.46 - y * 0.3]; }, { n: 60, closed: true }),
    E(r, 0.5, 0.4, 0.05, 0.05),
    P(r, [[0.39, 0.6], [0.26, 0.76], [0.4, 0.74]], true), P(r, [[0.61, 0.6], [0.74, 0.76], [0.6, 0.74]], true),
    P(r, [[0.42, 0.78], [0.45, 0.9], [0.5, 0.82], [0.55, 0.92], [0.58, 0.78]], true),
    line(r, [0.43, 0.25], [0.57, 0.25]),
    line(r, [0.2, 0.21], [0.2, 0.29]), line(r, [0.16, 0.25], [0.24, 0.25]), line(r, [0.82, 0.48], [0.82, 0.56]), line(r, [0.78, 0.52], [0.86, 0.52]),
  ],
  cup: (r) => [
    P(r, [[0.26, 0.45], [0.31, 0.78], [0.63, 0.78], [0.68, 0.45]], true),
    trace(r, ell(0.71, 0.58, 0.07, 0.08, 0, -Math.PI / 2 - 0.2, 1), { n: 26, amp: 0.003 }),
    arc(r, 0.47, 0.82, 0.3, 0.05, 0.1, Math.PI - 0.1),
    ...[0.38, 0.47, 0.56].map((x, i) => trace(r, (s) => [x + Math.sin(s * 6 + i) * 0.025, 0.38 - s * 0.2], { n: 24 })),
  ],
  bulb: (r) => [
    trace(r, (s) => { const a = -Math.PI / 2 + 0.8 + s * (TAU - 1.6); return [0.5 + Math.cos(a) * 0.2 * (Math.sin(a) > 0.45 ? 0.62 : 1), 0.4 - Math.sin(a) * -0.2]; }, { n: 60, closed: true }),
    line(r, [0.42, 0.66], [0.58, 0.66]), line(r, [0.42, 0.71], [0.58, 0.71]), line(r, [0.44, 0.76], [0.56, 0.76]),
    P(r, [[0.45, 0.6], [0.45, 0.45], [0.48, 0.4], [0.5, 0.45], [0.52, 0.4], [0.55, 0.45], [0.55, 0.6]]),
    ...[-2.4, -1.9, -1.57, -1.24, -0.74].map(a => line(r, [0.5 + Math.cos(a) * 0.27, 0.4 + Math.sin(a) * 0.27], [0.5 + Math.cos(a) * 0.36, 0.4 + Math.sin(a) * 0.36])),
  ],
  mountain: (r) => [
    P(r, [[0.08, 0.8], [0.36, 0.34], [0.52, 0.58], [0.66, 0.42], [0.92, 0.8]], true),
    P(r, [[0.29, 0.46], [0.33, 0.5], [0.37, 0.45], [0.41, 0.51], [0.44, 0.47]]),
    E(r, 0.76, 0.24, 0.07, 0.07),
    P(r, [[0.15, 0.26], [0.18, 0.29], [0.21, 0.26]]), P(r, [[0.24, 0.2], [0.27, 0.23], [0.3, 0.2]]),
  ],
  sailboat: (r) => [
    P(r, [[0.22, 0.66], [0.78, 0.66], [0.7, 0.76], [0.3, 0.76]], true),
    line(r, [0.5, 0.66], [0.5, 0.18]),
    P(r, [[0.5, 0.2], [0.5, 0.6], [0.27, 0.6]], true),
    P(r, [[0.52, 0.28], [0.7, 0.6], [0.52, 0.6]], true),
    wave(r, 0.12, 0.88, 0.82, 0.015, 4), wave(r, 0.2, 0.7, 0.88, 0.012, 3),
  ],
  planet: (r) => [
    E(r, 0.5, 0.5, 0.2, 0.2),
    trace(r, ell(0.5, 0.5, 0.36, 0.09, -0.35, 0.1, 1), { n: 60, closed: false }),
    arc(r, 0.5, 0.5, 0.13, 0.13, 3.6, 4.4),
    line(r, [0.16, 0.18], [0.16, 0.26]), line(r, [0.12, 0.22], [0.2, 0.22]),
    line(r, [0.82, 0.72], [0.82, 0.8]), line(r, [0.78, 0.76], [0.86, 0.76]),
    E(r, 0.8, 0.22, 0.012, 0.012),
  ],
  snail: (r) => [
    spiral(r, 0.55, 0.47, 0.2, 0.02, 2.3),
    P(r, [[0.32, 0.62], [0.72, 0.65], [0.86, 0.7], [0.12, 0.7], [0.18, 0.56]], false),
    P(r, [[0.19, 0.58], [0.13, 0.4]]), P(r, [[0.22, 0.58], [0.24, 0.4]]),
    E(r, 0.13, 0.38, 0.015, 0.015), E(r, 0.24, 0.38, 0.015, 0.015),
  ],
  icecream: (r) => [
    P(r, [[0.36, 0.5], [0.5, 0.9], [0.64, 0.5]], true),
    line(r, [0.4, 0.6], [0.56, 0.75]), line(r, [0.6, 0.6], [0.44, 0.75]),
    trace(r, ell(0.5, 0.44, 0.17, 0.11, 0, Math.PI, 1, (a) => 1 + 0.06 * Math.sin(a * 6)), { n: 50, closed: true }),
    trace(r, ell(0.5, 0.3, 0.13, 0.1, 0, Math.PI, 1, (a) => 1 + 0.05 * Math.sin(a * 5)), { n: 40, closed: true }),
    E(r, 0.53, 0.17, 0.035, 0.035),
    P(r, [[0.54, 0.14], [0.58, 0.07]]),
  ],
  umbrella: (r) => [
    trace(r, (s) => { if (s < 0.5) { const a = Math.PI + s * 2 * Math.PI; return [0.5 + Math.cos(a) * 0.33, 0.48 + Math.sin(a) * 0.27]; } const q = (s - 0.5) * 2; return [0.83 - q * 0.66, 0.48 - Math.abs(Math.sin(q * 4 * Math.PI)) * 0.04]; }, { n: 80, closed: true }),
    P(r, [[0.5, 0.21], [0.5, 0.48]]),
    trace(r, (s) => s < 0.7 ? [0.5, 0.48 + s / 0.7 * 0.32] : [0.5 - (1 - Math.cos((s - 0.7) / 0.3 * Math.PI)) * 0.05, 0.8 + Math.sin((s - 0.7) / 0.3 * Math.PI) * 0.06], { n: 30 }),
    ...[[0.2, 0.62], [0.78, 0.66], [0.3, 0.84], [0.72, 0.86]].map(([x, y]) => trace(r, (s) => { const a = s * TAU; return [x + Math.sin(a) * 0.018 * (1 - Math.cos(a)) * 0.6, y + (Math.cos(a) * -0.03)]; }, { n: 18, closed: true })),
  ],
  star: (r) => {
    const st = (cx, cy, R) => { const pts = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i / 10 * TAU, rr = i % 2 ? R * 0.45 : R; pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } return pts; };
    return [P(r, st(0.56, 0.42, 0.27), true), trace(r, (s) => [0.1 + s * 0.3, 0.78 - Math.sin(s * Math.PI) * 0.08 - s * 0.1], { n: 20 }), trace(r, (s) => [0.12 + s * 0.3, 0.86 - Math.sin(s * Math.PI) * 0.07 - s * 0.12], { n: 20 }), P(r, st(0.2, 0.22, 0.07), true), P(r, st(0.86, 0.8, 0.05), true)];
  },
  cloud: (r) => [
    trace(r, (s) => { const a = s * TAU; const bump = 1 + 0.13 * Math.abs(Math.sin(a * 3.5)); return [0.5 + Math.cos(a) * 0.3 * bump, 0.36 + Math.sin(a) * 0.14 * bump]; }, { n: 70, closed: true }),
    P(r, [[0.52, 0.52], [0.42, 0.68], [0.52, 0.68], [0.44, 0.86], [0.62, 0.62], [0.53, 0.62], [0.6, 0.52]], true),
    line(r, [0.28, 0.6], [0.25, 0.68]), line(r, [0.34, 0.66], [0.31, 0.74]), line(r, [0.72, 0.6], [0.69, 0.68]), line(r, [0.78, 0.66], [0.75, 0.74]),
  ],
  smile: (r) => [
    E(r, 0.5, 0.5, 0.3, 0.3),
    E(r, 0.4, 0.42, 0.03, 0.045), E(r, 0.6, 0.42, 0.03, 0.045),
    arc(r, 0.5, 0.52, 0.17, 0.15, 0.35, Math.PI - 0.35),
    line(r, [0.3, 0.62], [0.34, 0.6]), line(r, [0.7, 0.62], [0.66, 0.6]),
  ],
  bird: (r) => [
    trace(r, (s) => { const a = s * TAU; return [0.48 + Math.cos(a) * 0.22, 0.52 + Math.sin(a) * 0.16 * (1 + 0.25 * Math.cos(a))]; }, { n: 56, closed: true }),
    E(r, 0.72, 0.36, 0.1, 0.1),
    P(r, [[0.81, 0.33], [0.92, 0.37], [0.81, 0.4]], true),
    E(r, 0.74, 0.33, 0.016, 0.016),
    P(r, [[0.38, 0.48], [0.5, 0.58], [0.62, 0.48]]),
    P(r, [[0.27, 0.46], [0.1, 0.36], [0.16, 0.52]]),
    line(r, [0.44, 0.67], [0.42, 0.8]), line(r, [0.54, 0.67], [0.56, 0.8]),
    line(r, [0.2, 0.82], [0.8, 0.82]),
  ],
};
export const MOTIF_NAMES = Object.keys(MOTIFS);

// timed strokes from a motif: a pen that moves faster on straights and slows through corners
export function motifScore(name, seed) {
  const r = mulberry(seed * 7919 + 13);
  const strokes = MOTIFS[name](r), out = [];
  let t = 0;
  for (const s of strokes) {
    const v = 0.85 + r() * 0.45, pts = [];
    for (let i = 0; i < s.pts.length; i++) {
      const p = s.pts[i];
      if (i) {
        const q = s.pts[i - 1], d = Math.hypot(p[0] - q[0], p[1] - q[1]);
        let turn = 0; if (i > 1) { const o = s.pts[i - 2]; const a1 = Math.atan2(q[1] - o[1], q[0] - o[0]), a2 = Math.atan2(p[1] - q[1], p[0] - q[0]); turn = Math.abs(((a2 - a1 + 3 * Math.PI) % TAU) - Math.PI); }
        const ramp = Math.min(1, 0.45 + i / 6);
        t += d / (v * ramp) * (1 + turn * 1.6);
      }
      pts.push([p[0], p[1], t]);
    }
    out.push({ pts, closed: s.closed });
    t += 0.14 + r() * 0.22;
  }
  return out;
}

// ---------------------------------------------------------------- preparation
// strokes: [{ pts:[[x,y,t]...] (unit square), closed }]. Produces everything the media need.
export const SPACING = 0.0055;
export function prepare(d) {
  const r = mulberry((d.seed || 1) * 31 + 7);
  const strokes = [];
  for (const s0 of d.strokes) {
    let p = s0.pts.filter(Boolean);
    if (p.length < 2) { if (p.length === 1) p = [p[0], [p[0][0] + 0.004, p[0][1] + 0.004, p[0][2] + 0.05]]; else continue; }
    // Chaikin once (keeps ends), then resample at even spacing with time interpolated
    if (p.length > 3) { const q = [p[0]]; for (let i = 0; i < p.length - 1; i++) { const a = p[i], b = p[i + 1]; q.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25, a[2] * 0.75 + b[2] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75, a[2] * 0.25 + b[2] * 0.75]); } q.push(p[p.length - 1]); p = q; }
    const res = [p[0]]; let acc = 0;
    for (let i = 1; i < p.length; i++) {
      const a = res[res.length - 1], b = p[i]; let d0 = Math.hypot(b[0] - a[0], b[1] - a[1]);
      let from = a;
      while (d0 >= SPACING) { const f = SPACING / d0; const n = [from[0] + (b[0] - from[0]) * f, from[1] + (b[1] - from[1]) * f, from[2] + (b[2] - from[2]) * f]; res.push(n); from = n; d0 = Math.hypot(b[0] - from[0], b[1] - from[1]); }
    }
    const last = p[p.length - 1]; if (Math.hypot(last[0] - res[res.length - 1][0], last[1] - res[res.length - 1][1]) > SPACING * 0.3) res.push(last);
    const n = res.length, X = new Float32Array(n), Y = new Float32Array(n), T = new Float32Array(n), C = new Float32Array(n);
    for (let i = 0; i < n; i++) { X[i] = res[i][0]; Y[i] = res[i][1]; T[i] = res[i][2]; if (i) C[i] = C[i - 1] + Math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]); }
    const len = C[n - 1];
    const closed = s0.closed ?? (len > 0.15 && Math.hypot(X[0] - X[n - 1], Y[0] - Y[n - 1]) < Math.max(0.05, len * 0.12));
    strokes.push({ X, Y, T, C, n, len, closed, t0: T[0], t1: T[n - 1] });
  }
  d.S = strokes;
  let bx0 = 1, by0 = 1, bx1 = 0, by1 = 0;
  for (const s of strokes) for (let i = 0; i < s.n; i++) { bx0 = Math.min(bx0, s.X[i]); bx1 = Math.max(bx1, s.X[i]); by0 = Math.min(by0, s.Y[i]); by1 = Math.max(by1, s.Y[i]); }
  d.bb = [bx0, by0, bx1, by1];
  // ---- film timeline: each stroke keeps its own pace; rests between strokes are kept but bounded
  let t = 0; const tl = [];
  for (let i = 0; i < strokes.length; i++) {
    const s = strokes[i], dur = Math.max(0.12, s.t1 - s.t0);
    const gap = i ? clamp(s.t0 - strokes[i - 1].t1, 0.05, 0.3) : 0;
    t += gap; tl.push([t, t + dur]); t += dur;
  }
  const total = t || 1;
  strokes.forEach((s, i) => { s.a = tl[i][0] / total; s.b = tl[i][1] / total; });
  d.totalLen = strokes.reduce((a, s) => a + s.len, 0);
  d.drawSeconds = total;
  // ---- nib ribbon: taper in and out, thicker where the hand slowed down
  const W0 = 0.0115;
  for (const s of strokes) {
    const { X, Y, T, C, n, len } = s, w = new Float32Array(n);
    let vsum = 0; const v = new Float32Array(n);
    for (let i = 1; i < n; i++) { v[i] = (C[i] - C[i - 1]) / Math.max(1e-3, T[i] - T[i - 1]); vsum += v[i]; }
    v[0] = v[1] || 0; const vm = vsum / Math.max(1, n - 1) || 1;
    const tin = Math.min(0.045, len * 0.25), tout = Math.min(0.08, len * 0.35);
    for (let i = 0; i < n; i++) {
      let sv = 0, c = 0; for (let j = Math.max(0, i - 3); j <= Math.min(n - 1, i + 3); j++) { sv += v[j]; c++; }
      const spd = clamp(1.18 - 0.32 * (sv / c) / vm, 0.72, 1.18);
      const ein = clamp(C[i] / (tin || 1)), eout = clamp((len - C[i]) / (tout || 1));
      w[i] = W0 * spd * (0.3 + 0.7 * Math.sin(ein * Math.PI / 2)) * (0.22 + 0.78 * Math.sin(eout * Math.PI / 2));
    }
    const LX = new Float32Array(n), LY = new Float32Array(n), RX = new Float32Array(n), RY = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const a = Math.max(0, i - 1), b = Math.min(n - 1, i + 1); let tx = X[b] - X[a], ty = Y[b] - Y[a]; const tl2 = Math.hypot(tx, ty) || 1; tx /= tl2; ty /= tl2;
      LX[i] = X[i] - ty * w[i]; LY[i] = Y[i] + tx * w[i]; RX[i] = X[i] + ty * w[i]; RY[i] = Y[i] - tx * w[i];
    }
    Object.assign(s, { w, LX, LY, RX, RY });
    // pencil: the same path, drawn a little looser (construction line)
    const pw = wobble(r, 0.0055), PX = new Float32Array(n), PY = new Float32Array(n);
    for (let i = 0; i < n; i++) { const [dx, dy] = pw(C[i] * 1.7); PX[i] = X[i] + dx; PY[i] = Y[i] + dy; }
    s.PX = PX; s.PY = PY;
    // wash: the closed shape, slightly off-register, with a soft irregular edge (still a flat colour)
    if (s.closed) {
      const ox = 0.007 + r() * 0.006, oy = 0.005 + r() * 0.006, ww = wobble(r, 0.007), step = Math.max(1, Math.floor(n / 90));
      const poly2 = [];
      for (let i = 0; i < n; i += step) { const [dx, dy] = ww(i / n); poly2.push(X[i] + ox + dx, Y[i] + oy + dy); }
      s.wash = new Float32Array(poly2);
      let md = 0; for (let i = 0; i < n; i++) md = Math.max(md, Math.hypot(X[i] - X[0], Y[i] - Y[0]));
      s.washR = md + 0.03;
      s.bloom = Array.from({ length: 28 }, () => 0.86 + r() * 0.2);
    }
  }
  d.pix = null;
  return d;
}

// pixel raster: masses first (spreading out from where the brush touched), then the line in drawing
// order, then a few highlight clusters
export function rasterize(d, G = 30) {
  if (d.pix && d.pix.G === G) return d.pix;
  const cell = new Int8Array(G * G).fill(-1), at = new Float32Array(G * G).fill(9);
  const S = d.S;
  // line cells
  for (const s of S) for (let i = 0; i < s.n; i++) {
    const gx = Math.floor(s.X[i] * G), gy = Math.floor(s.Y[i] * G); if (gx < 0 || gy < 0 || gx >= G || gy >= G) continue;
    const k = gy * G + gx, ft = s.a + (s.b - s.a) * (s.T[i] - s.t0) / Math.max(1e-3, s.t1 - s.t0);
    const a = 0.38 + 0.52 * ft; if (cell[k] !== 1 || a < at[k]) { cell[k] = 1; at[k] = Math.min(at[k], a); }
  }
  // fills
  const closed = S.filter(s => s.closed);
  const fills = [];
  closed.forEach((s, si) => {
    let x0 = 1, y0 = 1, x1 = 0, y1 = 0; for (let i = 0; i < s.n; i++) { x0 = Math.min(x0, s.X[i]); x1 = Math.max(x1, s.X[i]); y0 = Math.min(y0, s.Y[i]); y1 = Math.max(y1, s.Y[i]); }
    for (let gy = Math.max(0, Math.floor(y0 * G)); gy <= Math.min(G - 1, Math.floor(y1 * G)); gy++) for (let gx = Math.max(0, Math.floor(x0 * G)); gx <= Math.min(G - 1, Math.floor(x1 * G)); gx++) {
      const k = gy * G + gx; if (cell[k] === 1 || cell[k] === 0) continue;
      const px = (gx + 0.5) / G, py = (gy + 0.5) / G; let inside = false;
      for (let i = 0, j = s.n - 1; i < s.n; j = i++) { if ((s.Y[i] > py) !== (s.Y[j] > py) && px < (s.X[j] - s.X[i]) * (py - s.Y[i]) / (s.Y[j] - s.Y[i] + 1e-9) + s.X[i]) inside = !inside; }
      if (inside) { cell[k] = 0; fills.push([k, si, Math.hypot(px - s.X[0], py - s.Y[0])]); }
    }
  });
  fills.sort((a, b) => a[1] - b[1] || a[2] - b[2]);
  fills.forEach((f, i) => { at[f[0]] = 0.02 + 0.34 * (i / Math.max(1, fills.length)); });
  // highlights: fill cells on the upper-left rim of a mass
  const hi = [];
  for (const [k] of fills) { const gx = k % G, gy = (k / G) | 0; const up = gy > 0 ? cell[k - G] : -1, lf = gx > 0 ? cell[k - 1] : -1; if (up === 1 && lf === 1) hi.push(k); }
  hi.forEach((k, i) => { cell[k] = 2; at[k] = 0.9 + 0.08 * (i / Math.max(1, hi.length)); });
  const list = [];
  for (let k = 0; k < G * G; k++) if (cell[k] >= 0) list.push(k);
  list.sort((a, b) => at[a] - at[b]);
  d.pix = { G, cell, at, list };
  return d.pix;
}

// compact (de)serialisation for the archive
export function pack(d) { return { no: d.no, seed: d.seed, from: d.from, motif: d.motif || null, strokes: d.strokes.map(s => ({ c: s.closed === undefined ? undefined : s.closed ? 1 : 0, p: s.pts.map(q => [+q[0].toFixed(4), +q[1].toFixed(4), +q[2].toFixed(3)]) })) }; }
export function unpack(o) { return { no: o.no, seed: o.seed || o.no, from: o.from || 'guest', motif: o.motif, strokes: o.strokes.map(s => ({ closed: s.c === undefined ? undefined : !!s.c, pts: s.p })) }; }
