/**
 * PheWeek-06 walking: smooth paths (Catmull-Rom, arc-length parametrised) and footsteps on the beat grid.
 * Pure data + maths, no imports, so the score script can read the same steps with Node.
 */
export type P2 = [number, number];

export interface Path { xs: Float64Array; ys: Float64Array; ss: Float64Array; len: number }

/** Catmull-Rom through the waypoints, densely sampled, with a cumulative arc-length table */
export function makePath(pts: P2[], per = 48): Path {
  const P = [pts[0], ...pts, pts[pts.length - 1]];
  const xs: number[] = [], ys: number[] = [];
  for (let i = 1; i < P.length - 2; i++) {
    const [p0, p1, p2, p3] = [P[i - 1], P[i], P[i + 1], P[i + 2]];
    for (let k = 0; k < per; k++) {
      const t = k / per, t2 = t * t, t3 = t2 * t;
      const f = (a: number, b: number, c: number, d: number) => 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      xs.push(f(p0[0], p1[0], p2[0], p3[0]));
      ys.push(f(p0[1], p1[1], p2[1], p3[1]));
    }
  }
  xs.push(pts[pts.length - 1][0]);
  ys.push(pts[pts.length - 1][1]);
  const ss = new Float64Array(xs.length);
  for (let i = 1; i < xs.length; i++) ss[i] = ss[i - 1] + Math.hypot(xs[i] - xs[i - 1], ys[i] - ys[i - 1]);
  return { xs: Float64Array.from(xs), ys: Float64Array.from(ys), ss, len: ss[ss.length - 1] };
}

/** point and heading (radians) at arc length s */
export function pathAt(p: Path, s: number) {
  s = Math.min(Math.max(s, 0), p.len);
  let lo = 0, hi = p.ss.length - 1;
  while (hi - lo > 1) {
    const m = (lo + hi) >> 1;
    if (p.ss[m] <= s) lo = m;
    else hi = m;
  }
  const seg = p.ss[hi] - p.ss[lo] || 1;
  const u = (s - p.ss[lo]) / seg;
  const x = p.xs[lo] + (p.xs[hi] - p.xs[lo]) * u, y = p.ys[lo] + (p.ys[hi] - p.ys[lo]) * u;
  // heading from a short chord, so it is smooth
  const a0 = Math.max(0, s - 6), a1 = Math.min(p.len, s + 6);
  const q0 = raw(p, a0), q1 = raw(p, a1);
  return { x, y, a: Math.atan2(q1[1] - q0[1], q1[0] - q0[0]) };
}
function raw(p: Path, s: number): P2 {
  let lo = 0, hi = p.ss.length - 1;
  while (hi - lo > 1) {
    const m = (lo + hi) >> 1;
    if (p.ss[m] <= s) lo = m;
    else hi = m;
  }
  const u = (s - p.ss[lo]) / (p.ss[hi] - p.ss[lo] || 1);
  return [p.xs[lo] + (p.xs[hi] - p.xs[lo]) * u, p.ys[lo] + (p.ys[hi] - p.ys[lo]) * u];
}

/** A leg is walked one step per beat from beat b0 to b1; a stop leg ends with the feet together half a beat later. */
export interface Leg { pts: P2[]; b0: number; b1: number; stop?: boolean }
export interface VisitorDef { id: string; legs: Leg[]; /** this visitor becomes a logo dot */ dot?: "P" | "h" | "E" }

export interface Step { v: number; k: number; f: number; x: number; y: number; a: number; side: -1 | 1; /** frame this foot lifts again (Infinity = stays) */ lift: number; together?: boolean }

export interface Walker { def: VisitorDef; paths: Path[]; steps: Step[]; f0: number; fEnd: number; legF: Array<[number, number]> }

/** lateral offset of each foot from the walking line, world units (1 unit = 1 px of the final frame) */
export const FOOT_SPREAD = 11;

export function buildWalker(def: VisitorDef, vi: number, beatF: (b: number) => number): Walker {
  const paths = def.legs.map((l) => makePath(l.pts));
  const steps: Step[] = [];
  let side: -1 | 1 = vi % 2 ? 1 : -1;
  const legF: Array<[number, number]> = [];
  def.legs.forEach((leg, li) => {
    const P = paths[li];
    const N = Math.round(leg.b1 - leg.b0);
    legF.push([beatF(leg.b0), beatF(leg.b1)]);
    for (let k = li === 0 ? 0 : 1; k <= N; k++) {
      const s = (k / N) * P.len;
      const q = pathAt(P, s);
      const nx = -Math.sin(q.a), ny = Math.cos(q.a);
      steps.push({ v: vi, k: steps.length, f: beatF(leg.b0 + k), x: q.x + nx * side * FOOT_SPREAD, y: q.y + ny * side * FOOT_SPREAD, a: q.a, side, lift: Infinity });
      side = (side === 1 ? -1 : 1) as -1 | 1;
    }
    if (leg.stop) {
      const q = pathAt(P, P.len);
      const nx = -Math.sin(q.a), ny = Math.cos(q.a);
      steps.push({ v: vi, k: steps.length, f: beatF(leg.b1 + 0.5), x: q.x + nx * side * FOOT_SPREAD, y: q.y + ny * side * FOOT_SPREAD, a: q.a, side, lift: Infinity, together: true });
      side = (side === 1 ? -1 : 1) as -1 | 1;
    }
  });
  // a foot lifts when the same foot steps again
  for (let i = 0; i < steps.length; i++) {
    const nxt = steps.slice(i + 1).find((s) => s.side === steps[i].side);
    if (nxt) steps[i].lift = nxt.f - 7;
  }
  return { def, paths, steps, f0: steps[0].f, fEnd: steps[steps.length - 1].f, legF };
}

/** the visitor's body centre (what the tracker reports) at frame f; null before they arrive */
export function centroid(w: Walker, f: number): { x: number; y: number; a: number } | null {
  if (f < w.f0 - 4) return null;
  for (let i = w.def.legs.length - 1; i >= 0; i--) {
    const [a, b] = w.legF[i];
    if (f >= a || i === 0) {
      const P = w.paths[i];
      const u = Math.min(Math.max((f - a) / (b - a), 0), 1);
      // a small surge on each step, so the body is not on rails
      const N = Math.round(w.def.legs[i].b1 - w.def.legs[i].b0);
      const ph = u * N;
      const surge = u > 0 && u < 1 ? (Math.sin(2 * Math.PI * ph) * 0.12) / N : 0;
      return pathAt(P, (u + surge) * P.len);
    }
  }
  return null;
}
