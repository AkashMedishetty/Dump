/**
 * A four-drum risograph press, simulated per pixel.
 *
 * Scenes draw *coverage* (alpha) into two masters per ink: `solid` (prints as a flat ink field, edges roughened by
 * the paper) and `tint` (screened into halftone dots at that drum's angle). The press then prints every drum onto
 * warm stock, multiplying ink over ink (riso inks are translucent, so violet over grey prints darker), with:
 *   - misregistration: each drum lands at its own pixel offset, which the film animates;
 *   - halftone: an AM cosine dot per drum angle, dot gain wobbling with the paper;
 *   - ink: density mottles, paper fibre voids, ragged edges;
 *   - paper: warm stock, fibre, grain and stray drum specks.
 * Each print (every 2 frames) re-seeds the paper and the drum jitter, so no two frames are the same sheet.
 * Everything is a pure function of (masters, print number): deterministic for Remotion.
 */

export type InkName = "grey" | "violet" | "blue" | "night";

export interface InkSpec {
  name: InkName;
  hex: string;
  /** screen angle in degrees */
  angle: number;
  /** screen cell in px (lines per inch, at 1080 px wide) */
  cell: number;
}

/** Brand inks. Violet and Electric Blue are the PhE inks; cool grey is the third drum; Night Ink is the key for small type. */
export const INKS: InkSpec[] = [
  { name: "grey", hex: "#9098A9", angle: 45, cell: 9 },
  { name: "violet", hex: "#2A0D6E", angle: 75, cell: 8 },
  { name: "blue", hex: "#2563EB", angle: 15, cell: 8 },
  { name: "night", hex: "#1A1033", angle: 0, cell: 7 },
];
export const INK_ORDER: InkName[] = INKS.map((i) => i.name);
export const PAPER = "#F4F1EB";

const hexRgb = (h: string) => [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255];

// ------------------------------------------------------------------ seeded noise (built once per page)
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
export const hash = (n: number) => {
  let x = Math.imul((n | 0) ^ 0x9e3779b9, 0x85ebca6b);
  x ^= x >>> 13;
  x = Math.imul(x, 0xc2b2ae35);
  x ^= x >>> 16;
  return (x >>> 0) / 4294967296;
};

const PAD = 192;

/** value noise on a lattice of `step` px, bilinear with smoothstep, written into a W x H float field (0..1) */
function valueNoise(W: number, H: number, step: number, rnd: () => number, stretchX = 1) {
  const sx = step * stretchX, sy = step;
  const gw = Math.ceil(W / sx) + 2, gh = Math.ceil(H / sy) + 2;
  const g = new Float32Array(gw * gh);
  for (let i = 0; i < g.length; i++) g[i] = rnd();
  const out = new Float32Array(W * H);
  for (let y = 0; y < H; y++) {
    const fy = y / sy, iy = fy | 0;
    let ty = fy - iy;
    ty = ty * ty * (3 - 2 * ty);
    for (let x = 0; x < W; x++) {
      const fx = x / sx, ix = fx | 0;
      let tx = fx - ix;
      tx = tx * tx * (3 - 2 * tx);
      const a = g[iy * gw + ix], b = g[iy * gw + ix + 1], c = g[(iy + 1) * gw + ix], d = g[(iy + 1) * gw + ix + 1];
      out[y * W + x] = a + (b - a) * tx + (c - a) * ty + (a - b - c + d) * tx * ty;
    }
  }
  return out;
}

interface Fields {
  TW: number;
  TH: number;
  /** fine grain, -1..1, softened white noise */
  grain: Float32Array;
  /** ink mottle 0..1 (fbm 6-60 px) */
  mottle: Float32Array;
  /** paper fibre 0..1, horizontally stretched */
  fiber: Float32Array;
  /** per-column drum streak 0..1 */
  streak: Float32Array;
}

const fieldCache = new Map<string, Fields>();
function fields(W: number, H: number): Fields {
  const key = `${W}x${H}`;
  const hit = fieldCache.get(key);
  if (hit) return hit;
  const TW = W + PAD, TH = H + PAD, N = TW * TH;
  const rnd = mulberry(20270117);
  const white = new Float32Array(N);
  for (let i = 0; i < N; i++) white[i] = rnd() * 2 - 1;
  // soften: 3-tap cross blur so grain reads as paper tooth, not pixel salt
  const grain = new Float32Array(N);
  for (let y = 1; y < TH - 1; y++)
    for (let x = 1; x < TW - 1; x++) {
      const i = y * TW + x;
      grain[i] = (white[i] * 2 + white[i - 1] + white[i + 1] + white[i - TW] + white[i + TW]) / 3.2;
    }
  const n1 = valueNoise(TW, TH, 60, rnd), n2 = valueNoise(TW, TH, 19, rnd), n3 = valueNoise(TW, TH, 6, rnd);
  const mottle = new Float32Array(N);
  for (let i = 0; i < N; i++) mottle[i] = n1[i] * 0.5 + n2[i] * 0.32 + n3[i] * 0.18;
  const f1 = valueNoise(TW, TH, 2.5, rnd, 4), f2 = valueNoise(TW, TH, 50, rnd, 2);
  const fiber = new Float32Array(N);
  for (let i = 0; i < N; i++) fiber[i] = Math.max(0, f1[i] - 0.6) * 2.5 * (0.3 + f2[i]);
  // drum streaks: ink starves and floods in bands along the feed direction (a function of x only)
  const streak = new Float32Array(TW);
  const s1 = valueNoise(TW, 1, 23, rnd), s2 = valueNoise(TW, 1, 5, rnd);
  for (let x = 0; x < TW; x++) streak[x] = Math.max(0, s1[x] * 0.7 + s2[x] * 0.3 - 0.45) * 1.8;
  const F = { TW, TH, grain, mottle, fiber, streak };
  fieldCache.set(key, F);
  return F;
}

const COS = new Float32Array(1024);
for (let i = 0; i < 1024; i++) COS[i] = Math.cos((i / 1024) * Math.PI * 2);

// ------------------------------------------------------------------ the masters
type Ctx = CanvasRenderingContext2D;
export const newCanvas = (W: number, H: number) => {
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  return c;
};
interface Master {
  canvas: HTMLCanvasElement;
  g: Ctx;
  dirty: boolean;
}
const mk = (W: number, H: number): Master => {
  const canvas = newCanvas(W, H);
  const g = canvas.getContext("2d", { willReadFrequently: true }) as Ctx;
  return { canvas, g, dirty: false };
};

export interface DrawOpts {
  /** tint density 0..1 (prints as halftone). Omit for solid ink. */
  tint?: number;
  /** knock the shape out of these other inks first ("paint", opaque). true = all other inks. */
  knock?: boolean | InkName[];
  /** clip to y < clipY (the drum's leading edge while a pass is printing) */
  clipY?: number;
  /** clip to y > clipTop */
  clipTop?: number;
}

export type Painter = (g: Ctx) => void;

export class Press {
  W: number;
  H: number;
  solid: Record<InkName, Master>;
  tint: Record<InkName, Master>;
  private F: Fields;
  private out: ImageData | null = null;

  constructor(W: number, H: number) {
    this.W = W;
    this.H = H;
    this.solid = Object.fromEntries(INK_ORDER.map((n) => [n, mk(W, H)])) as Record<InkName, Master>;
    this.tint = Object.fromEntries(INK_ORDER.map((n) => [n, mk(W, H)])) as Record<InkName, Master>;
    this.F = fields(W, H);
  }

  begin() {
    for (const n of INK_ORDER) {
      for (const m of [this.solid[n], this.tint[n]]) {
        m.g.setTransform(1, 0, 0, 1, 0, 0);
        m.g.globalCompositeOperation = "source-over";
        m.g.clearRect(0, 0, this.W, this.H);
        m.dirty = false;
      }
    }
  }

  private run(m: Master, alpha: number, o: DrawOpts, paint: Painter, mode: GlobalCompositeOperation) {
    const g = m.g;
    g.save();
    if (o.clipY !== undefined || o.clipTop !== undefined) {
      const top = o.clipTop ?? -10;
      const bot = o.clipY ?? this.H + 10;
      if (bot <= top) {
        g.restore();
        return;
      }
      g.beginPath();
      g.rect(-10, top, this.W + 20, bot - top);
      g.clip();
    }
    g.globalCompositeOperation = mode;
    g.fillStyle = g.strokeStyle = `rgba(0,0,0,${alpha})`;
    paint(g);
    g.restore();
    if (mode === "source-over") m.dirty = true;
  }

  /** draw coverage in `ink`. The painter fills/strokes with whatever style is preset; it must not change colours. */
  draw(ink: InkName, paint: Painter, o: DrawOpts = {}) {
    if (o.knock) {
      const others = o.knock === true ? INK_ORDER.filter((n) => n !== ink) : o.knock;
      for (const n of others) {
        this.run(this.solid[n], 1, o, paint, "destination-out");
        this.run(this.tint[n], 1, o, paint, "destination-out");
      }
    }
    if (o.tint !== undefined) this.run(this.tint[ink], Math.max(0, Math.min(1, o.tint)), o, paint, "source-over");
    else this.run(this.solid[ink], 1, o, paint, "source-over");
  }

  /** erase paper back into these inks (light is paper) */
  knock(inks: InkName[] | true, paint: Painter, o: DrawOpts = {}, amount = 1) {
    const list = inks === true ? INK_ORDER : inks;
    for (const n of list) {
      this.run(this.solid[n], amount, o, paint, "destination-out");
      this.run(this.tint[n], amount, o, paint, "destination-out");
    }
  }

  /** draw a pre-separated density canvas (alpha = density) into an ink's tint master */
  image(ink: InkName, src: HTMLCanvasElement, x: number, y: number, w: number, h: number, o: DrawOpts & { rot?: number } = {}) {
    this.draw(ink, (g) => {
      g.translate(x + w / 2, y + h / 2);
      if (o.rot) g.rotate(o.rot);
      g.drawImage(src as CanvasImageSource, -w / 2, -h / 2, w, h);
    }, { ...o, tint: o.tint ?? 1 });
  }

  /**
   * Print every drum onto the stock and put the sheet into `target`.
   * off: per-ink misregistration in px. seed: the print number (re-seeds paper and drum noise).
   */
  print(target: CanvasRenderingContext2D, off: Record<InkName, [number, number]>, seed: number, opts: { specks?: number } = {}) {
    const { W, H, F } = this;
    const { TW, grain, mottle, fiber, streak } = F;
    // stray drum specks: a few dots of ink thrown onto the sheet each print
    const nSpecks = opts.specks ?? 26;
    for (let i = 0; i < nSpecks; i++) {
      const r = hash(seed * 977 + i * 31);
      const ink = INK_ORDER[(hash(seed * 131 + i) * 3) | 0];
      const x = hash(seed * 7 + i * 13) * W, y = hash(seed * 11 + i * 17) * H;
      const rad = 0.8 + r * r * 2.4;
      this.draw(ink, (g) => {
        g.beginPath();
        g.ellipse(x, y, rad * (0.7 + hash(i + seed) * 0.6), rad, hash(i * 3 + seed) * 3, 0, Math.PI * 2);
        g.fill();
      });
    }

    if (!this.out) this.out = target.createImageData(W, H);
    const out = this.out.data;
    const P = hexRgb(PAPER);
    // per-print noise offsets (inside PAD)
    const po = (k: number) => [((hash(seed * 53 + k) * (PAD - 2)) | 0) + 1, ((hash(seed * 71 + k * 5) * (PAD - 2)) | 0) + 1];
    const [pox, poy] = po(0);

    const live = INKS.map((spec, k) => {
      const s = this.solid[spec.name], t = this.tint[spec.name];
      const [ox, oy] = po(k + 1);
      const [mx, my] = po(k + 11);
      const a = (spec.angle * Math.PI) / 180;
      return {
        spec,
        rgb: hexRgb(spec.hex),
        S: s.dirty ? s.g.getImageData(0, 0, W, H).data : null,
        T: t.dirty ? t.g.getImageData(0, 0, W, H).data : null,
        dx: Math.round(off[spec.name][0]),
        dy: Math.round(off[spec.name][1]),
        ca: Math.cos(a) / spec.cell,
        sa: Math.sin(a) / spec.cell,
        aa: spec.cell / Math.PI,
        go: oy * TW + ox,
        mo: my * TW + mx,
        so: mx,
        /** dark inks show their mottle more */
        mot: spec.name === "grey" ? 0.22 : 0.34,
      };
    }).filter((l) => l.S || l.T);

    for (let y = 0; y < H; y++) {
      const prow = (y + poy) * TW + pox;
      for (let x = 0; x < W; x++) {
        const pi = prow + x;
        // stock
        const tooth = 1 - 0.03 * fiber[pi] - 0.02 * grain[pi];
        let r = P[0] * tooth, g = P[1] * tooth, b = P[2] * tooth;
        for (let li = 0; li < live.length; li++) {
          const L = live[li];
          const sx = x - L.dx, sy = y - L.dy;
          if (sx < 0 || sy < 0 || sx >= W || sy >= H) continue;
          const j = ((sy * W + sx) << 2) + 3;
          const gi = y * TW + x + L.go;
          const gn = grain[gi];
          let cov = 0;
          if (L.S) {
            const s = L.S[j];
            if (s > 0) {
              const e = s / 255 + 0.3 * gn;
              cov = (e - 0.5) * 4 + 0.5;
              if (cov > 1) cov = 1;
              else if (cov < 0) cov = 0;
            }
          }
          if (L.T && cov < 1) {
            const tv = L.T[j];
            if (tv > 2) {
              const t = tv / 255;
              // the screen is on the master, so it moves with the drum
              const u = sx * L.ca + sy * L.sa, v = sy * L.ca - sx * L.sa;
              const spot = 0.5 * (COS[(u * 1024) & 1023] + COS[(v * 1024) & 1023]);
              const thr = 1 - 2 * Math.pow(t, 0.82) + 0.16 * gn;
              let h = (spot - thr) * L.aa + 0.5;
              if (h > 1) h = 1;
              else if (h < 0) h = 0;
              if (h > cov) cov = h;
            }
          }
          if (cov > 0) {
            const mi = gi - L.go + L.mo;
            let d = cov * (1 - L.mot + L.mot * mottle[mi]) * (1 - 0.12 * streak[x + L.so]);
            // fibre voids: paper tooth that the drum never reached
            if (grain[mi] > 0.86) d *= 0.45;
            r *= 1 - d * (1 - L.rgb[0]);
            g *= 1 - d * (1 - L.rgb[1]);
            b *= 1 - d * (1 - L.rgb[2]);
          }
        }
        const o = (y * W + x) << 2;
        out[o] = r * 255;
        out[o + 1] = g * 255;
        out[o + 2] = b * 255;
        out[o + 3] = 255;
      }
    }
    target.putImageData(this.out, 0, 0);
  }
}

// ------------------------------------------------------------------ photo separation (duotone)
/**
 * Separate a photo into two riso masters: `key` (violet: the shadows, a punchy curve) and `mid` (grey: the
 * middle tones, which fill the dot screen between). Returns density canvases (alpha = ink density).
 */
export function separatePhoto(img: HTMLImageElement, crop: { x: number; y: number; w: number; h: number }, outW: number, outH: number) {
  const c = newCanvas(outW, outH);
  const g = c.getContext("2d", { willReadFrequently: true }) as Ctx;
  g.drawImage(img, crop.x, crop.y, crop.w, crop.h, 0, 0, outW, outH);
  const src = g.getImageData(0, 0, outW, outH).data;
  const key = newCanvas(outW, outH), mid = newCanvas(outW, outH);
  const kg = key.getContext("2d") as Ctx, mg = mid.getContext("2d") as Ctx;
  const kd = kg.createImageData(outW, outH), md = mg.createImageData(outW, outH);
  // auto levels
  let lo = 1, hi = 0;
  const lum = new Float32Array(outW * outH);
  for (let i = 0; i < lum.length; i++) {
    const l = (0.2126 * src[i * 4] + 0.7152 * src[i * 4 + 1] + 0.0722 * src[i * 4 + 2]) / 255;
    lum[i] = l;
  }
  const sorted = Array.from(lum).sort((a, b) => a - b);
  lo = sorted[Math.floor(sorted.length * 0.02)];
  hi = sorted[Math.floor(sorted.length * 0.98)];
  for (let i = 0; i < lum.length; i++) {
    const l = Math.max(0, Math.min(1, (lum[i] - lo) / Math.max(0.05, hi - lo)));
    const dark = 1 - l;
    const k = Math.max(0, Math.min(1, (dark - 0.28) / 0.62));
    const m = Math.max(0, Math.min(1, dark * 1.05 - 0.04));
    kd.data[i * 4 + 3] = Math.pow(k, 1.15) * 255;
    md.data[i * 4 + 3] = m * 0.85 * 255;
  }
  kg.putImageData(kd, 0, 0);
  mg.putImageData(md, 0, 0);
  return { key, mid };
}
