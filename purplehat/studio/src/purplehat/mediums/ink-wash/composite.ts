/**
 * Per-frame stage: ink blooms into paper.
 *
 * A pixel takes its ink once the brush has touched it (T) plus a delay from the paper's noise, so every wash and
 * stroke wicks outward along the fibres instead of appearing. At the moving wet front pigment pools (darker), and
 * ink dries a little lighter than it went down. Colour is subtractive: each layer's ink is an optical density per
 * channel, so glazes darken where they overlap, as real ink does. Pigments: a violet-grey wash (Night Ink diluted),
 * Violet for line, Electric Blue for the lantern only.
 */
import type { World } from "./raster";
import type { Layer } from "./scene";
import TL from "./timeline.json";

const PAPER = [244, 241, 235];
/** per-channel optical density of each pigment at full strength: -ln(colour / paper) */
const od = (rgb: number[]) => rgb.map((c, i) => -Math.log(Math.max(1, c) / PAPER[i]));
const VIOLET = [42, 13, 110], NIGHT = [26, 16, 51], BLUE = [37, 99, 235];
const mix = (a: number[], b: number[], t: number) => a.map((v, i) => v * (1 - t) + b[i] * t);

interface LayerLook { k: number[]; spread: number; soft: number; gran: number; pool: number }
const LOOK: Record<Layer, LayerLook> = {
  /** Night Ink, diluted: its blue is held back a little so washes go grey-mauve, not lavender */
  wash: { k: od(NIGHT).map((v, i) => v * [0.94, 0.9, 1.14][i]), spread: 20, soft: 5, gran: 0.6, pool: 0.45 },
  line: { k: od(mix(VIOLET, NIGHT, 0.5)), spread: 5, soft: 2.5, gran: 0.25, pool: 0.3 },
  blue: { k: od(BLUE), spread: 7, soft: 3, gran: 0.15, pool: 0.25 },
  mark: { k: od(VIOLET), spread: 3, soft: 2, gran: 0.2, pool: 0.35 },
};
const ORDER: Layer[] = ["wash", "line", "blue", "mark"];
const TS = TL.tmax / 254;

// transmittance lookup: exp(-x) for x in [0, 8)
const LUT_N = 4096, LUT_S = LUT_N / 8;
const EXP = new Float32Array(LUT_N);
for (let i = 0; i < LUT_N; i++) EXP[i] = Math.exp(-i / LUT_S);

export interface FrameOpts {
  /** scale applied to the mark layer's ink (the brushed PhE strokes dry back once the mark is set) */
  markInk?: number;
}

/**
 * Composite the window [cx, cx+w) x [cy, cy+h) of the world at frame f into `out` (RGBA, w x h).
 */
export function compositeFrame(out: Uint8ClampedArray, w: number, h: number, world: World, cx: number, cy: number, f: number, o: FrameOpts = {}) {
  const { W, H, D, T, noise, grain } = world;
  const looks = ORDER.map((l) => LOOK[l]);
  const Ds = ORDER.map((l) => D[l]), Ts = ORDER.map((l) => T[l]);
  const scale = ORDER.map((l) => (l === "mark" ? o.markInk ?? 1 : 1));
  for (let y = 0; y < h; y++) {
    const wy = y + cy;
    for (let x = 0; x < w; x++) {
      const wx = x + cx;
      const oi = (y * w + x) * 4;
      let r = PAPER[0], g = PAPER[1], b = PAPER[2];
      if (wy < 0 || wy >= H || wx < 0 || wx >= W) {
        out[oi] = r; out[oi + 1] = g; out[oi + 2] = b; out[oi + 3] = 255;
        continue;
      }
      const i = wy * W + wx;
      const n = noise[i] / 255;
      const gr = grain[i];
      let o0 = 0, o1 = 0, o2 = 0;
      for (let L = 0; L < 4; L++) {
        const d = Ds[L][i];
        if (d === 0) continue;
        const t = Ts[L][i];
        if (t >= 255) continue;
        const lk = looks[L];
        const a = f - t * TS - n * lk.spread;
        if (a <= 0) continue;
        const m = a < lk.soft ? a / lk.soft : 1;
        const wet = Math.exp(-a / 26);
        const pool = a < 10 ? (1 - a / 10) * lk.pool : 0;
        // granulation: pigment settles into the paper's tooth
        const gz = 1 + lk.gran * ((gr - 128) / 128) * 1.4 + (L === 0 ? (n - 0.5) * 1.1 : lk.gran * (n - 0.5) * 0.6);
        const e = (d / 255) * m * (0.88 + 0.12 * wet + pool) * gz * scale[L];
        o0 += e * lk.k[0];
        o1 += e * lk.k[1];
        o2 += e * lk.k[2];
      }
      // paper: tooth, fibres and a slow cloudiness of its own
      const pm = 1 + ((gr - 128) / 128) * 0.045 + (n - 0.5) * 0.025;
      r *= pm; g *= pm; b *= pm;
      if (o0 > 0 || o1 > 0 || o2 > 0) {
        r *= EXP[Math.min(LUT_N - 1, (o0 * LUT_S) | 0)];
        g *= EXP[Math.min(LUT_N - 1, (o1 * LUT_S) | 0)];
        b *= EXP[Math.min(LUT_N - 1, (o2 * LUT_S) | 0)];
      }
      out[oi] = r; out[oi + 1] = g; out[oi + 2] = b; out[oi + 3] = 255;
    }
  }
}
