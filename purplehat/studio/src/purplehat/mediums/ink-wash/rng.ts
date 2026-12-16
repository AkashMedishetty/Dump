/** Deterministic randomness for the ink-wash film: a seeded PRNG and a 1D value noise (no Math.random anywhere). */
export type P = [number, number];

export function rng(seed: number) {
  let a = (seed * 2654435761) >>> 0 || 1;
  const next = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const f = Object.assign(next, {
    range: (a0: number, a1: number) => a0 + (a1 - a0) * next(),
    pick: <T,>(xs: T[]) => xs[Math.floor(next() * xs.length)],
    gauss: () => (next() + next() + next() - 1.5) / 1.5,
  });
  return f;
}
export type Rng = ReturnType<typeof rng>;

const hash = (i: number, s: number) => {
  let h = (i * 374761393 + s * 668265263) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};
/** smooth 1D value noise in 0..1 */
export function noise1(x: number, seed = 0): number {
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return hash(i, seed) * (1 - u) + hash(i + 1, seed) * u;
}
/** fractal 1D noise, 0..1 */
export function fbm1(x: number, seed = 0, oct = 3): number {
  let s = 0, a = 0.5, n = 0;
  for (let o = 0; o < oct; o++) { s += a * noise1(x * (1 << o), seed + o * 17); n += a; a *= 0.5; }
  return s / n;
}

export const clamp = (v: number, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const smooth = (u: number) => { const x = clamp(u); return x * x * (3 - 2 * x); };
