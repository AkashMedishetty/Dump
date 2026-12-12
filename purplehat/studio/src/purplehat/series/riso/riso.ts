/** A riso print simulator for canvas (our own implementation).
 *  Each ink is drawn as a coverage mask on its own canvas; tints are halftone patterns (angled dot screens, one angle
 *  per ink); the inks are then printed onto paper with misregistration, mottling and multiply overprint. */

export type InkName = "v" | "p" | "k";
export const INK: Record<InkName, { rgb: [number, number, number]; angle: number }> = {
  v: { rgb: [96, 58, 222], angle: 15 }, // brand violet
  p: { rgb: [255, 72, 176], angle: 75 }, // fluorescent pink
  k: { rgb: [30, 25, 38], angle: 45 }, // riso black (warm)
};
export const PAPER = "#f2ede2";

const mulberry = (a: number) => () => {
  a |= 0;
  a = (a + 0x6d2b79f5) | 0;
  let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

const cache: Record<string, HTMLCanvasElement> = {};
const mk = (w: number, h: number) => {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c;
};

/** paper: warm cream with fibres and tooth, generated once per size */
export function paper(w: number, h: number) {
  const key = `paper${w}x${h}`;
  if (cache[key]) return cache[key];
  const c = mk(w, h);
  const g = c.getContext("2d")!;
  g.fillStyle = PAPER;
  g.fillRect(0, 0, w, h);
  const id = g.getImageData(0, 0, w, h);
  const r = mulberry(7);
  for (let i = 0; i < id.data.length; i += 4) {
    const n = (r() - 0.5) * 14;
    id.data[i] += n;
    id.data[i + 1] += n;
    id.data[i + 2] += n * 0.9;
  }
  g.putImageData(id, 0, 0);
  g.globalAlpha = 0.05;
  g.strokeStyle = "#8a7d66";
  for (let i = 0; i < (w * h) / 900; i++) {
    const x = r() * w;
    const y = r() * h;
    const a = r() * Math.PI;
    const l = 4 + r() * 18;
    g.lineWidth = 0.6;
    g.beginPath();
    g.moveTo(x, y);
    g.quadraticCurveTo(x + Math.cos(a) * l * 0.5 + (r() - 0.5) * 4, y + Math.sin(a) * l * 0.5, x + Math.cos(a) * l, y + Math.sin(a) * l);
    g.stroke();
  }
  cache[key] = c;
  return c;
}

/** mottling: soft low-frequency ink starvation + speckle, alpha mask (white = ink kept) */
function mottle(w: number, h: number, seed: number) {
  const key = `mot${w}x${h}s${seed}`;
  if (cache[key]) return cache[key];
  const sw = Math.ceil(w / 8);
  const sh = Math.ceil(h / 8);
  const small = mk(sw, sh);
  const sg = small.getContext("2d")!;
  const id = sg.createImageData(sw, sh);
  const r = mulberry(seed);
  for (let i = 0; i < id.data.length; i += 4) {
    const v = 255 - r() * 70;
    id.data[i] = id.data[i + 1] = id.data[i + 2] = 255;
    id.data[i + 3] = 255 - v;
  }
  sg.putImageData(id, 0, 0);
  const c = mk(w, h);
  const g = c.getContext("2d")!;
  g.imageSmoothingEnabled = true;
  g.filter = "blur(6px)";
  g.drawImage(small, 0, 0, w, h);
  g.filter = "none";
  // speckles where the drum skipped
  g.fillStyle = "rgba(255,255,255,1)";
  for (let i = 0; i < (w * h) / 2500; i++) {
    g.globalAlpha = 0.35 + r() * 0.5;
    g.beginPath();
    g.arc(r() * w, r() * h, 0.6 + r() * 1.6, 0, Math.PI * 2);
    g.fill();
  }
  g.globalAlpha = 1;
  cache[key] = c;
  return c;
}

/** a halftone tint as a fill pattern: angled dot screen, `level` 0–1 ink coverage */
export function tint(ctx: CanvasRenderingContext2D, ink: InkName, level: number, cell = 9) {
  if (level >= 0.97) return "#000";
  const lv = Math.round(Math.max(0.03, level) * 20) / 20;
  const key = `ht${ink}${lv}${cell}`;
  let tile = cache[key];
  if (!tile) {
    tile = mk(cell, cell);
    const g = tile.getContext("2d")!;
    g.fillStyle = "#000";
    const rr = Math.sqrt(lv / Math.PI) * cell * 1.02;
    for (const [cx, cy] of [[cell / 2, cell / 2], [0, 0], [cell, 0], [0, cell], [cell, cell]]) {
      g.beginPath();
      g.arc(cx, cy, Math.min(rr, cell * 0.72), 0, Math.PI * 2);
      g.fill();
    }
    cache[key] = tile;
  }
  const pat = ctx.createPattern(tile, "repeat")!;
  pat.setTransform(new DOMMatrix().rotate(INK[ink].angle));
  return pat;
}

export type Inks = Record<InkName, CanvasRenderingContext2D>;

/** one printed frame: draw(inks) paints coverage masks in black; then each ink is coloured, roughened, mottled,
 *  offset (misregistration) and multiplied onto paper. */
export function printFrame(out: HTMLCanvasElement, draw: (inks: Inks) => void, opts: { seed: number; frame: number; mis: number; jitter: number }) {
  const w = out.width;
  const h = out.height;
  const inks = {} as Inks;
  const layers = {} as Record<InkName, HTMLCanvasElement>;
  for (const k of ["v", "p", "k"] as InkName[]) {
    const key = `layer${k}${w}x${h}`;
    const c = cache[key] || (cache[key] = mk(w, h));
    const g = c.getContext("2d")!;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, w, h);
    g.fillStyle = "#000";
    g.strokeStyle = "#000";
    layers[k] = c;
    inks[k] = g;
  }
  draw(inks);
  const o = out.getContext("2d")!;
  o.setTransform(1, 0, 0, 1, 0, 0);
  o.globalCompositeOperation = "source-over";
  o.drawImage(paper(w, h), 0, 0);
  const r = mulberry(opts.seed);
  const rj = mulberry(opts.frame * 977 + 13);
  (["k", "v", "p"] as InkName[]).forEach((k, i) => {
    const c = layers[k];
    const g = inks[k];
    g.setTransform(1, 0, 0, 1, 0, 0);
    // colour the mask: keep alpha, replace colour
    g.globalCompositeOperation = "source-in";
    const [R, G, B] = INK[k].rgb;
    g.fillStyle = `rgb(${R},${G},${B})`;
    g.fillRect(0, 0, w, h);
    // mottling: knock out a little ink
    g.globalCompositeOperation = "destination-out";
    g.drawImage(mottle(w, h, 11 + i * 7), 0, 0);
    g.globalCompositeOperation = "source-over";
    // misregistration: a per-print offset per ink + a tiny per-frame jitter
    const dx = (r() - 0.5) * opts.mis * 2 + (rj() - 0.5) * opts.jitter;
    const dy = (r() - 0.5) * opts.mis * 2 + (rj() - 0.5) * opts.jitter;
    const rot = (r() - 0.5) * 0.002;
    o.save();
    o.globalCompositeOperation = "multiply";
    o.globalAlpha = k === "p" ? 0.92 : 0.9;
    o.translate(w / 2 + dx, h / 2 + dy);
    o.rotate(rot);
    o.filter = "url(#riso-rough)";
    o.drawImage(c, -w / 2, -h / 2);
    o.restore();
  });
  o.filter = "none";
  o.globalAlpha = 1;
  o.globalCompositeOperation = "source-over";
}
