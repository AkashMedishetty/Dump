/**
 * Raster stage: turns the painting's brush acts (scene.ts) into ink layers, once per page.
 *
 * Each layer is two maps the size of the world: D, how much ink lands on each pixel (0..255), and T, the frame on
 * which that pixel is touched by the brush (so ink can bloom into the paper per frame in composite.ts). Washes are
 * glazed in several jittered, blurred passes with pigment pooled at their edges; strokes are a pressure-shaped body
 * with dry-brush streaks (flying white) scraped out of it; anything painted in front knocks out what is behind.
 */
import { GEOMETRY } from "../../../phe/brand/phe-logo.js";
import { rng, fbm1, clamp, type P } from "./rng";
import type { Emitter, Layer, StrokeOpts, WashOpts, Ellipse } from "./scene";
import TL from "./timeline.json";

export const LAYERS: Layer[] = ["wash", "line", "blue", "mark"];
const TMAX = TL.tmax;
const tcode = (t: number) => Math.max(0, Math.min(254, Math.round((t / TMAX) * 254)));

export interface World {
  W: number;
  H: number;
  D: Record<Layer, Uint8Array>;
  T: Record<Layer, Uint8Array>;
  /** fractal value noise 0..255 (bloom thresholds, mottling) */
  noise: Uint8Array;
  /** fine paper grain + fibres, 128 = neutral */
  grain: Uint8Array;
}

// ------------------------------------------------------------------ noise fields (plain JS, deterministic)

function valueNoise(W: number, H: number, seed: number, octaves: [number, number][]): Float32Array {
  const out = new Float32Array(W * H);
  let norm = 0;
  for (const [cell, amp] of octaves) {
    norm += amp;
    const gw = Math.ceil(W / cell) + 2, gh = Math.ceil(H / cell) + 2;
    const R = rng(seed + cell * 31);
    const g = new Float32Array(gw * gh);
    for (let i = 0; i < g.length; i++) g[i] = R();
    for (let y = 0; y < H; y++) {
      const fy = y / cell, iy = Math.floor(fy), ty = fy - iy, uy = ty * ty * (3 - 2 * ty);
      const r0 = iy * gw, r1 = r0 + gw;
      for (let x = 0; x < W; x++) {
        const fx = x / cell, ix = Math.floor(fx), tx = fx - ix, ux = tx * tx * (3 - 2 * tx);
        const a = g[r0 + ix] + (g[r0 + ix + 1] - g[r0 + ix]) * ux;
        const b = g[r1 + ix] + (g[r1 + ix + 1] - g[r1 + ix]) * ux;
        out[y * W + x] += amp * (a + (b - a) * uy);
      }
    }
  }
  for (let i = 0; i < out.length; i++) out[i] /= norm;
  return out;
}

/** smooth gradient (Perlin) noise, 0..1, several octaves; no lattice blockiness */
function gradNoise(W: number, H: number, seed: number, octaves: [number, number][]): Float32Array {
  const out = new Float32Array(W * H);
  let norm = 0;
  for (const [cell, amp] of octaves) {
    norm += amp;
    const gw = Math.ceil(W / cell) + 2, gh = Math.ceil(H / cell) + 2;
    const R = rng(seed + cell * 57);
    const gx = new Float32Array(gw * gh), gy = new Float32Array(gw * gh);
    for (let i = 0; i < gx.length; i++) { const a = R() * Math.PI * 2; gx[i] = Math.cos(a); gy[i] = Math.sin(a); }
    const fade = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
    for (let y = 0; y < H; y++) {
      const fy = y / cell + 0.37, iy = Math.floor(fy), ty = fy - iy, uy = fade(ty);
      for (let x = 0; x < W; x++) {
        const fx = x / cell + 0.61, ix = Math.floor(fx), tx = fx - ix, ux = fade(tx);
        const i00 = iy * gw + ix, i10 = i00 + 1, i01 = i00 + gw, i11 = i01 + 1;
        const n00 = gx[i00] * tx + gy[i00] * ty;
        const n10 = gx[i10] * (tx - 1) + gy[i10] * ty;
        const n01 = gx[i01] * tx + gy[i01] * (ty - 1);
        const n11 = gx[i11] * (tx - 1) + gy[i11] * (ty - 1);
        const a = n00 + (n10 - n00) * ux, b = n01 + (n11 - n01) * ux;
        out[y * W + x] += amp * (a + (b - a) * uy);
      }
    }
  }
  for (let i = 0; i < out.length; i++) out[i] = 0.5 + (out[i] / norm) * 1.1;
  return out;
}

function toBytes(f: Float32Array, contrast = 1): Uint8Array {
  const o = new Uint8Array(f.length);
  for (let i = 0; i < f.length; i++) o[i] = Math.max(0, Math.min(255, Math.round(((f[i] - 0.5) * contrast + 0.5) * 255)));
  return o;
}

/** paper: fine tooth plus long pale fibres, laid with a canvas then read back */
function paperGrain(W: number, H: number, seed: number): Uint8Array {
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  const g = c.getContext("2d")!;
  g.fillStyle = "rgb(128,128,128)";
  g.fillRect(0, 0, W, H);
  const R = rng(seed);
  const n = Math.round((W * H) / 900);
  g.lineCap = "round";
  for (let i = 0; i < n; i++) {
    const x = R() * W, y = R() * H, L = R.range(6, 38), a = R() * Math.PI * 2, bend = R.range(-0.4, 0.4);
    const light = R() < 0.55;
    g.strokeStyle = light ? `rgba(255,255,255,${R.range(0.08, 0.22)})` : `rgba(40,30,20,${R.range(0.05, 0.14)})`;
    g.lineWidth = R.range(0.5, 1.3);
    g.beginPath();
    g.moveTo(x, y);
    g.quadraticCurveTo(x + Math.cos(a + bend) * L * 0.5, y + Math.sin(a + bend) * L * 0.5, x + Math.cos(a) * L, y + Math.sin(a) * L);
    g.stroke();
  }
  const img = g.getImageData(0, 0, W, H).data;
  const tooth = valueNoise(W, H, seed + 5, [[2, 0.6], [5, 0.4]]);
  const out = new Uint8Array(W * H);
  for (let i = 0; i < out.length; i++) out[i] = Math.max(0, Math.min(255, Math.round(img[i * 4] + (tooth[i] - 0.5) * 70)));
  c.width = c.height = 1;
  return out;
}

// ------------------------------------------------------------------ the canvas emitter

/** cubic-bezier(.25,.5,.25,1): the kit's EASE.pen, inverted numerically (where along the path is the brush at t) */
function bezierEase(x1: number, y1: number, x2: number, y2: number) {
  const bx = (t: number) => 3 * (1 - t) * (1 - t) * t * x1 + 3 * (1 - t) * t * t * x2 + t * t * t;
  const by = (t: number) => 3 * (1 - t) * (1 - t) * t * y1 + 3 * (1 - t) * t * t * y2 + t * t * t;
  const N = 256, xs: number[] = [], ys: number[] = [];
  for (let i = 0; i <= N; i++) { xs.push(bx(i / N)); ys.push(by(i / N)); }
  /** time fraction at which progress reaches u */
  return (u: number) => {
    let i = 0;
    while (i < N && ys[i + 1] < u) i++;
    const f = ys[i + 1] === ys[i] ? 0 : (u - ys[i]) / (ys[i + 1] - ys[i]);
    return xs[i] + (xs[i + 1] - xs[i]) * clamp(f);
  };
}
const PEN_INV = bezierEase(0.25, 0.5, 0.25, 1);
/** ordinary strokes: the brush eases in and out of the paper */
const BRUSH_INV = bezierEase(0.45, 0.05, 0.55, 0.95);

export class CanvasEmitter implements Emitter {
  W: number;
  H: number;
  d: Record<Layer, CanvasRenderingContext2D>;
  /** when the brush reaches each pixel, frames scaled to 0..254 (255 = never), kept as min over all acts */
  t: Record<Layer, Uint8Array>;
  noise: Float32Array;
  private scratch: HTMLCanvasElement;
  private sx: CanvasRenderingContext2D;

  constructor(W: number, H: number, seed = 2027) {
    this.W = W;
    this.H = H;
    const mk = (opaque: boolean) => {
      const c = document.createElement("canvas");
      c.width = W;
      c.height = H;
      const g = c.getContext("2d", { willReadFrequently: true })!;
      if (opaque) {
        g.fillStyle = "#fff";
        g.fillRect(0, 0, W, H);
      }
      return g;
    };
    this.d = Object.fromEntries(LAYERS.map((l) => [l, mk(false)])) as Record<Layer, CanvasRenderingContext2D>;
    this.t = Object.fromEntries(LAYERS.map((l) => [l, new Uint8Array(W * H).fill(255)])) as Record<Layer, Uint8Array>;
    this.noise = gradNoise(W, H, seed, [[140, 0.4], [48, 0.32], [16, 0.2], [6, 0.08]]);
    this.scratch = document.createElement("canvas");
    this.scratch.width = 64;
    this.scratch.height = 64;
    this.sx = this.scratch.getContext("2d", { willReadFrequently: true })!;
  }

  /** a cleared scratch canvas at least w x h */
  private tmp(w: number, h: number) {
    w = Math.ceil(w);
    h = Math.ceil(h);
    if (this.scratch.width < w || this.scratch.height < h) {
      this.scratch.width = Math.max(this.scratch.width, w);
      this.scratch.height = Math.max(this.scratch.height, h);
    }
    const g = this.sx;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalCompositeOperation = "source-over";
    g.globalAlpha = 1;
    g.filter = "none";
    g.clearRect(0, 0, w, h);
    return g;
  }

  stroke(pts: P[], o: StrokeOpts & { timeInv?: (u: number) => number; caps?: boolean }) {
    const layer = o.layer ?? "line";
    // resample at ~1.2 px
    const xs: number[] = [], ys: number[] = [], ss: number[] = [];
    let acc = 0;
    xs.push(pts[0][0]); ys.push(pts[0][1]); ss.push(0);
    for (let i = 1; i < pts.length; i++) {
      const dx = pts[i][0] - pts[i - 1][0], dy = pts[i][1] - pts[i - 1][1], L = Math.hypot(dx, dy);
      const n = Math.max(1, Math.ceil(L / 1.2));
      for (let k = 1; k <= n; k++) {
        xs.push(pts[i - 1][0] + (dx * k) / n);
        ys.push(pts[i - 1][1] + (dy * k) / n);
        ss.push(acc + (L * k) / n);
      }
      acc += L;
    }
    const N = xs.length, L = acc;
    if (L < 1.5) {
      this.dab({ x: xs[0], y: ys[0], rx: o.w / 2, ry: o.w / 2 }, { layer, ink: o.ink, t0: o.t0, dur: 2, seed: o.seed });
      return;
    }
    const R = rng(o.seed);
    const [ta, tb] = o.taper ?? [0.1, 0.32];
    const rough = o.rough ?? o.w * 0.12;
    const hw: number[] = [], nx: number[] = [], ny: number[] = [];
    for (let i = 0; i < N; i++) {
      const u = ss[i] / L;
      const press = u < ta ? 0.5 + 0.5 * Math.sin((u / ta) * Math.PI * 0.5) : 1;
      const bump = 1 + 0.12 * Math.exp(-(((u - ta) / 0.05) ** 2)); // the brush settles after pressing in
      const lift = u > 1 - tb ? Math.pow(Math.max(0, (1 - u) / tb), 0.7) * 0.88 + 0.12 : 1;
      const wob = 1 + (o.layer === "mark" ? 0.06 : 0.42) * (fbm1(ss[i] / 46, o.seed, 2) - 0.5) * 2;
      hw.push(Math.max(0.35, (o.w / 2) * press * bump * lift * wob));
      const a = Math.max(0, i - 2), b = Math.min(N - 1, i + 2);
      const tx = xs[b] - xs[a], ty = ys[b] - ys[a], tl = Math.hypot(tx, ty) || 1;
      nx.push(-ty / tl);
      ny.push(tx / tl);
    }
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (let i = 0; i < N; i++) {
      x0 = Math.min(x0, xs[i] - hw[i]); x1 = Math.max(x1, xs[i] + hw[i]);
      y0 = Math.min(y0, ys[i] - hw[i]); y1 = Math.max(y1, ys[i] + hw[i]);
    }
    const pad = 6 + rough * 2;
    const ox = Math.floor(x0 - pad), oy = Math.floor(y0 - pad);
    const g = this.tmp(x1 - x0 + 2 * pad + 2, y1 - y0 + 2 * pad + 2);
    g.translate(-ox, -oy);
    // body: left edge out, right edge back, each edge ragged on its own noise
    g.beginPath();
    for (let i = 0; i < N; i++) {
      const r = hw[i] + rough * (fbm1(ss[i] / 6, o.seed + 1) - 0.5) * 2;
      const p = [xs[i] + nx[i] * r, ys[i] + ny[i] * r];
      i === 0 ? g.moveTo(p[0], p[1]) : g.lineTo(p[0], p[1]);
    }
    for (let i = N - 1; i >= 0; i--) {
      const r = hw[i] + rough * (fbm1(ss[i] / 6, o.seed + 2) - 0.5) * 2;
      g.lineTo(xs[i] - nx[i] * r, ys[i] - ny[i] * r);
    }
    g.closePath();
    g.fillStyle = "#fff";
    g.fill();
    if (o.caps) {
      for (const i of [0, N - 1]) {
        g.beginPath();
        g.arc(xs[i], ys[i], hw[i], 0, Math.PI * 2);
        g.fill();
      }
    }
    // bristle streaks: scrape thin lanes out of the body where the brush runs dry (outer hairs go first)
    const dry = o.dry ?? 0.4;
    const nb = Math.max(3, Math.min(30, Math.round(o.w / 1.5)));
    g.globalCompositeOperation = "destination-out";
    g.lineCap = "butt";
    for (let k = 0; k < nb; k++) {
      const off = -1 + ((k + 0.5) / nb) * 2 + R.range(-0.3, 0.3) / nb;
      const edge = Math.abs(off);
      const freq = R.range(0.02, 0.07);
      const phase = R() * 100;
      const meanHw = hw.reduce((a, b) => a + b, 0) / N;
      // dry: deep white streaks; wet: faint bristle lines only
      for (const [thr, alpha, wf] of [[1, 0.9, 0.7], [0, 0.18, 0.35]] as const) {
        g.strokeStyle = `rgba(0,0,0,${alpha})`;
        g.lineWidth = Math.max(0.5, ((2 * meanHw) / nb) * wf);
        g.beginPath();
        let pen = false;
        for (let i = 0; i < N; i += 1) {
          const u = ss[i] / L;
          const dryness = thr ? dry * (0.15 + 1.05 * Math.pow(u, 1.3)) * (0.55 + 0.75 * edge) : (k % 3 === 0 ? 1 : 0);
          const v = fbm1(ss[i] * freq + phase, o.seed + 7 + k, 2);
          const cut = v < dryness - 0.12;
          const px = xs[i] + nx[i] * off * hw[i], py = ys[i] + ny[i] * off * hw[i];
          if (cut) {
            pen ? g.lineTo(px, py) : g.moveTo(px, py);
            pen = true;
          } else pen = false;
        }
        g.stroke();
      }
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
    const D = this.d[layer];
    D.globalAlpha = clamp(o.ink);
    D.drawImage(this.scratch, 0, 0, Math.ceil(x1 - x0 + 2 * pad + 2), Math.ceil(y1 - y0 + 2 * pad + 2), ox, oy, Math.ceil(x1 - x0 + 2 * pad + 2), Math.ceil(y1 - y0 + 2 * pad + 2));
    D.globalAlpha = 1;
    // when each part of the stroke is touched
    const inv = o.timeInv ?? BRUSH_INV;
    for (let i = 0; i < N; i += 2) this.stampDisc(layer, xs[i], ys[i], hw[i] + rough + 2.5, tcode(o.t0 + o.dur * inv(ss[i] / L)));
    this.stampDisc(layer, xs[N - 1], ys[N - 1], hw[N - 1] + rough + 2.5, tcode(o.t0 + o.dur));
  }

  private stampDisc(layer: Layer, cx: number, cy: number, r: number, code: number) {
    const T = this.t[layer], W = this.W, H = this.H;
    const x0 = Math.max(0, Math.floor(cx - r)), x1 = Math.min(W - 1, Math.ceil(cx + r));
    const y0 = Math.max(0, Math.floor(cy - r)), y1 = Math.min(H - 1, Math.ceil(cy + r));
    const r2 = r * r;
    for (let y = y0; y <= y1; y++) {
      const dy = y - cy, row = y * W;
      for (let x = x0; x <= x1; x++) {
        const dx = x - cx;
        if (dx * dx + dy * dy <= r2 && T[row + x] > code) T[row + x] = code;
      }
    }
  }

  private jitter(poly: P[], amp: number, seed: number): P[] {
    let cx = 0, cy = 0;
    for (const [x, y] of poly) { cx += x; cy += y; }
    cx /= poly.length; cy /= poly.length;
    return poly.map(([x, y], i) => {
      const dx = x - cx, dy = y - cy, l = Math.hypot(dx, dy) || 1;
      const r = (fbm1(i * 0.21, seed, 3) - 0.5) * 2 * amp;
      return [x + (dx / l) * r, y + (dy / l) * r];
    });
  }

  private bbox(poly: P[], pad: number) {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const [x, y] of poly) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
    return { x0: Math.floor(x0 - pad), y0: Math.floor(y0 - pad), w: Math.ceil(x1 - x0 + 2 * pad), h: Math.ceil(y1 - y0 + 2 * pad) };
  }

  private path(g: CanvasRenderingContext2D, poly: P[]) {
    g.beginPath();
    poly.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
    g.closePath();
  }

  /**
   * When the brush reaches each pixel of a shape: concentric bands of flat grey (no canvas gradients: their dither
   * would print as a dot screen in the bloom) from the origin outward, limited to the shape plus a margin.
   */
  /** when the brush reaches each pixel of a shape (plus a margin): growing outward from the origin */
  private timeFill(layer: Layer, poly: P[], o: { t0: number; dur: number; origin?: P }, grow: number) {
    const b = this.bbox(poly, grow + 2);
    const org = o.origin ?? [b.x0 + b.w / 2, b.y0 + b.h / 2];
    let rmax = 1;
    for (const [x, y] of [[b.x0, b.y0], [b.x0 + b.w, b.y0], [b.x0, b.y0 + b.h], [b.x0 + b.w, b.y0 + b.h]]) rmax = Math.max(rmax, Math.hypot(x - org[0], y - org[1]));
    const g = this.tmp(b.w, b.h);
    g.translate(-b.x0, -b.y0);
    g.fillStyle = "#000";
    g.strokeStyle = "#000";
    g.lineWidth = grow * 2;
    g.lineJoin = "round";
    this.path(g, poly);
    g.fill();
    if (grow > 0) g.stroke();
    g.setTransform(1, 0, 0, 1, 0, 0);
    const m = g.getImageData(0, 0, b.w, b.h).data;
    const T = this.t[layer], W = this.W, H = this.H;
    for (let y = 0; y < b.h; y++) {
      const wy = y + b.y0;
      if (wy < 0 || wy >= H) continue;
      for (let x = 0; x < b.w; x++) {
        const wx = x + b.x0;
        if (wx < 0 || wx >= W || m[(y * b.w + x) * 4 + 3] < 64) continue;
        const c = tcode(o.t0 + o.dur * Math.pow(Math.hypot(wx - org[0], wy - org[1]) / rmax, 0.8));
        const i = wy * W + wx;
        if (T[i] > c) T[i] = c;
      }
    }
  }

  wash(poly: P[], o: WashOpts) {
    const layer = o.layer ?? "wash";
    const blur = o.blur ?? 2;
    const passes = o.passes ?? 3;
    const b = this.bbox(poly, blur * 3 + 12);
    const g = this.tmp(b.w, b.h);
    g.translate(-b.x0, -b.y0);
    const R = rng(o.seed);
    const a = Math.min(1, 1.05 / passes);
    for (let p = 0; p < passes; p++) {
      g.filter = `blur(${(blur * R.range(0.5, 1.4)).toFixed(2)}px)`;
      g.fillStyle = `rgba(255,255,255,${a})`;
      this.path(g, this.jitter(poly, 1.5 + blur * 0.8, o.seed + p * 13));
      g.fill();
    }
    // pigment pools where the wet edge stopped
    const edge = o.edge ?? 0.15;
    if (edge > 0) {
      g.filter = `blur(${Math.max(0.4, blur * 0.25).toFixed(2)}px)`;
      g.strokeStyle = `rgba(255,255,255,${clamp(edge / Math.max(0.05, o.ink) * 0.35)})`;
      g.lineWidth = 1.4 + blur * 0.25;
      this.path(g, this.jitter(poly, 1 + blur * 0.6, o.seed + 99));
      g.stroke();
    }
    g.filter = "none";
    if (o.fade) {
      const [f0, f1] = o.fade;
      const grd = g.createLinearGradient(f0[0], f0[1], f1[0], f1[1]);
      grd.addColorStop(0, "rgba(0,0,0,1)");
      grd.addColorStop(1, "rgba(0,0,0,0)");
      g.globalCompositeOperation = "destination-in";
      g.fillStyle = grd;
      g.fillRect(b.x0, b.y0, b.w, b.h);
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
    const D = this.d[layer];
    D.globalAlpha = clamp(o.ink);
    D.drawImage(this.scratch, 0, 0, b.w, b.h, b.x0, b.y0, b.w, b.h);
    D.globalAlpha = 1;
    this.timeFill(layer, poly, o, blur * 2 + 4);
  }

  shade(clip: P[], blobPoly: P[], o: WashOpts) {
    const layer = o.layer ?? "wash";
    const blur = o.blur ?? 3;
    const b = this.bbox(clip, 4);
    const g = this.tmp(b.w, b.h);
    g.translate(-b.x0, -b.y0);
    g.save();
    this.path(g, clip);
    g.clip();
    const R = rng(o.seed);
    for (let p = 0; p < 3; p++) {
      g.filter = `blur(${(blur * R.range(0.5, 1.5)).toFixed(2)}px)`;
      g.fillStyle = "rgba(255,255,255,0.36)";
      this.path(g, this.jitter(blobPoly, 2 + blur, o.seed + p * 7));
      g.fill();
    }
    const edge = o.edge ?? 0.25;
    g.filter = `blur(${Math.max(0.5, blur * 0.3).toFixed(2)}px)`;
    g.strokeStyle = `rgba(255,255,255,${clamp(edge)})`;
    g.lineWidth = 1.6;
    this.path(g, this.jitter(blobPoly, 2, o.seed + 31));
    g.stroke();
    g.restore();
    g.filter = "none";
    g.setTransform(1, 0, 0, 1, 0, 0);
    const D = this.d[layer];
    D.globalAlpha = clamp(o.ink);
    D.drawImage(this.scratch, 0, 0, b.w, b.h, b.x0, b.y0, b.w, b.h);
    D.globalAlpha = 1;
    this.timeFill(layer, clip, o, 3);
  }

  dab(e: Ellipse, o: { layer?: Layer; ink: number; t0: number; dur: number; seed: number }) {
    const layer = o.layer ?? "line";
    const R = rng(o.seed);
    const rm = Math.max(e.rx, e.ry) * 1.2 + 6;
    const x0 = Math.floor(e.x - rm), y0 = Math.floor(e.y - rm), sz = Math.ceil(2 * rm) + 2;
    const g = this.tmp(sz, sz);
    g.translate(-x0, -y0);
    for (let p = 0; p < 3; p++) {
      g.filter = `blur(${R.range(0.3, 0.9).toFixed(2)}px)`;
      g.fillStyle = "rgba(255,255,255,0.5)";
      g.beginPath();
      const n = 20;
      for (let i = 0; i <= n; i++) {
        const a = (i / n) * Math.PI * 2;
        const r = 1 + 0.09 * (fbm1(i * 0.5 + p * 7, o.seed + p) - 0.5) * 2;
        const x = e.rx * r * Math.cos(a), y = e.ry * r * Math.sin(a), c = Math.cos(e.rot ?? 0), s = Math.sin(e.rot ?? 0);
        const px = e.x + x * c - y * s + R.range(-0.3, 0.3), py = e.y + x * s + y * c;
        i ? g.lineTo(px, py) : g.moveTo(px, py);
      }
      g.fill();
    }
    g.filter = "none";
    g.setTransform(1, 0, 0, 1, 0, 0);
    const D = this.d[layer];
    D.globalAlpha = clamp(o.ink);
    D.drawImage(this.scratch, 0, 0, sz, sz, x0, y0, sz, sz);
    D.globalAlpha = 1;
    this.stampDisc(layer, e.x, e.y, Math.max(e.rx, e.ry) + 3, tcode(o.t0 + o.dur * 0.3));
  }

  /** erase what is drawn into the scratch canvas (bbox at x0,y0) from the given layers */
  private eraseWith(x0: number, y0: number, w: number, h: number, layers: Layer[]) {
    for (const l of layers) {
      const D = this.d[l];
      D.globalCompositeOperation = "destination-out";
      D.drawImage(this.scratch, 0, 0, w, h, x0, y0, w, h);
      D.globalCompositeOperation = "source-over";
    }
  }

  knock(poly: P[], soft = 1.5, layers: Layer[] = ["wash", "line"]) {
    const b = this.bbox(poly, soft * 3 + 4);
    const g = this.tmp(b.w, b.h);
    g.translate(-b.x0, -b.y0);
    g.filter = `blur(${soft}px)`;
    g.fillStyle = "#000";
    this.path(g, poly);
    g.fill();
    g.filter = "none";
    g.setTransform(1, 0, 0, 1, 0, 0);
    this.eraseWith(b.x0, b.y0, b.w, b.h, layers);
  }

  knockEllipse(e: Ellipse, soft: number, layers: Layer[] = ["wash", "line"]) {
    const rm = Math.max(e.rx, e.ry) + soft * 3 + 4;
    const x0 = Math.floor(e.x - rm), y0 = Math.floor(e.y - rm), sz = Math.ceil(2 * rm);
    const g = this.tmp(sz, sz);
    g.translate(-x0, -y0);
    g.filter = `blur(${soft}px)`;
    g.fillStyle = "#000";
    g.beginPath();
    g.ellipse(e.x, e.y, e.rx, e.ry, e.rot ?? 0, 0, Math.PI * 2);
    g.fill();
    g.filter = "none";
    g.setTransform(1, 0, 0, 1, 0, 0);
    this.eraseWith(x0, y0, sz, sz, layers);
  }

  /** run a per-pixel alpha multiplier over a region of the wash and line layers */
  private alphaPass(x0: number, y0: number, x1: number, y1: number, fn: (x: number, y: number) => number) {
    x0 = Math.max(0, Math.floor(x0)); y0 = Math.max(0, Math.floor(y0));
    x1 = Math.min(this.W, Math.ceil(x1)); y1 = Math.min(this.H, Math.ceil(y1));
    const w = x1 - x0, h = y1 - y0;
    if (w <= 0 || h <= 0) return;
    const k = new Float32Array(w * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) k[y * w + x] = fn(x + x0, y + y0);
    for (const l of ["wash", "line"] as Layer[]) {
      const D = this.d[l];
      const img = D.getImageData(x0, y0, w, h);
      const a = img.data;
      for (let i = 0; i < w * h; i++) a[i * 4 + 3] = Math.round(a[i * 4 + 3] * k[i]);
      D.putImageData(img, x0, y0);
    }
  }

  mist(x0: number, y0: number, x1: number, y1: number, strength: number, dir: "down" | "up" | "left" | "right") {
    const W = this.W, nz = this.noise;
    this.alphaPass(x0, y0, x1, y1, (x, y) => {
      const u = dir === "down" ? (y - y0) / (y1 - y0) : dir === "up" ? (y1 - y) / (y1 - y0) : dir === "right" ? (x - x0) / (x1 - x0) : (x1 - x) / (x1 - x0);
      const n = nz[y * W + x];
      // mist eats ink unevenly: the paper's own noise decides where it thins first
      const m = clamp((u - 0.15) * 1.5 + (n - 0.5) * 0.9);
      return 1 - strength * m * m * (3 - 2 * m);
    });
  }

  ripples(x0: number, y0: number, x1: number, y1: number, seed: number) {
    this.alphaPass(x0, y0, x1, y1, (x, y) => {
      const depth = (y - y0) / (y1 - y0);
      const wave = 6 * Math.sin(x / 70 + seed) + 10 * (fbm1(x / 160, seed + 3, 2) - 0.5);
      const v = fbm1((y + wave) * 0.12, seed, 2) + 0.35 * (fbm1(x / 45 + y * 0.02, seed + 1, 2) - 0.5);
      const thr = 0.66 - 0.2 * depth;
      return 1 - 0.9 * clamp((v - thr) / 0.05);
    });
  }

  markStroke(id: string, place: { x: number; y: number; k: number }, t0: number, dur: number) {
    const s = GEOMETRY.strokes.find((q: { id: string }) => q.id === id)!;
    const el = document.createElementNS("http://www.w3.org/2000/svg", "path");
    el.setAttribute("d", s.d);
    const L = el.getTotalLength();
    const pts: P[] = [];
    const n = Math.ceil(L / 1.5);
    for (let i = 0; i <= n; i++) {
      const q = el.getPointAtLength((i / n) * L);
      pts.push([place.x + q.x * place.k, place.y + q.y * place.k]);
    }
    this.stroke(pts, { layer: "mark", w: GEOMETRY.w * place.k * 1.1, ink: 1, dry: 0.55, t0, dur, seed: 800 + id.length * 17 + id.charCodeAt(0), taper: [0.04, 0.12], rough: 1.6, timeInv: PEN_INV, caps: true });
  }

  /** read every layer back into byte maps */
  finish(): World {
    const W = this.W, H = this.H;
    const D = {} as Record<Layer, Uint8Array>, T = {} as Record<Layer, Uint8Array>;
    for (const l of LAYERS) {
      const a = this.d[l].getImageData(0, 0, W, H).data;
      const dd = new Uint8Array(W * H);
      for (let i = 0; i < W * H; i++) dd[i] = a[i * 4 + 3];
      D[l] = dd;
      T[l] = this.t[l];
      this.d[l].canvas.width = 1;
    }
    return { W, H, D, T, noise: toBytes(this.noise, 1.3), grain: paperGrain(W, H, 77) };
  }
}
