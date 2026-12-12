// "T–8" — the countdown to doors. Shared system: palette, clock, easing.
// 1080×1920 · 60 fps · 128 BPM · one bar per number · 12 bars · seamless loop.

export const W = 1080;
export const H = 1920;
export const FPS = 60;

export const C = {
  purple: "#5E44E8",
  deep: "#3A22B8",
  lavender: "#D7CFFF",
  cream: "#F6F4EF",
  paper: "#EFEAE0",
  ink: "#17112B",
  ink2: "#251C45",
  white: "#FFFFFF",
};

export const BPM = 128;
export const BEAT = 60 / BPM; // 0.46875
export const BAR = BEAT * 4; // 1.875
/** start of the bar for number n (8 → 0) */
export const AT = (n: number) => (8 - n) * BAR;
export const DROP = 9 * BAR; // 16.875 — doors
export const LOCK = 10 * BAR; // 18.75 — lockup
export const LOOP = 11 * BAR; // 20.625 — collapse back to the dot
export const END = 12 * BAR; // 22.5
export const FRAMES = Math.round(END * FPS); // 1350

export const SERVICES: Record<number, string> = {
  8: "Design & branding",
  7: "Production",
  6: "Conferences & PCO",
  5: "Event management",
  4: "Lighting & experiential",
  3: "Brand activations",
  2: "Corporate & awards",
  1: "Websites, apps & software",
  0: "Doors open",
};

// ── easing
export const cl = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
export const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
export const smooth = (x: number) => x * x * (3 - 2 * x);
export const smoother = (x: number) => x * x * x * (x * (x * 6 - 15) + 10);
export const outCubic = (x: number) => 1 - Math.pow(1 - x, 3);
export const inCubic = (x: number) => x * x * x;
export const inOutCubic = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
export const outExpo = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
export const inExpo = (x: number) => (x <= 0 ? 0 : Math.pow(2, 10 * x - 10));
export const inOutExpo = (x: number) =>
  x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2;
export const outBack = (x: number, s = 1.70158) => 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);
export const inBack = (x: number, s = 1.70158) => (s + 1) * x * x * x - s * x * x;
/** damped spring step response, t in seconds (0 → 1 with overshoot) */
export const spring = (t: number, freq = 2.2, zeta = 0.42) => {
  if (t <= 0) return 0;
  const w = 2 * Math.PI * freq;
  const wd = w * Math.sqrt(1 - zeta * zeta);
  return 1 - Math.exp(-zeta * w * t) * (Math.cos(wd * t) + ((zeta * w) / wd) * Math.sin(wd * t));
};
/** a decaying impulse at t0: 0 before, 1 at t0, then e^-k(t-t0) */
export const kick = (t: number, t0: number, k = 9) => (t < t0 ? 0 : Math.exp(-(t - t0) * k));

/** seeded PRNG (mulberry32) */
export const rng = (seed: number) => {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let r = Math.imul(s ^ (s >>> 15), 1 | s);
    r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
};

const parse = (c: string): number[] => {
  if (c.startsWith("#")) return [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
  const m = c.match(/[\d.]+/g);
  return m ? m.slice(0, 3).map(Number) : [0, 0, 0];
};
/** blend two colours (hex or rgb()) */
export const mix = (a: string, b: string, x: number) => {
  const pa = parse(a);
  const pb = parse(b);
  return `rgb(${pa.map((v, i) => Math.round(lerp(v, pb[i], cl(x)))).join(",")})`;
};
