/**
 * W07 materials: the printed matter the four letters are cut from, and the scissors that cut them.
 *
 * Paper, halftone screening, torn edges, strips and tape come from the collage medium
 * (mediums/collage/paper.ts, imported unchanged). New here:
 *  - cutLetter:   a DM Sans capital cut out of a printed piece with scissors (the blade wobbles, corners soften,
 *                 the coated print sits a hair inside the white core). Returns the letter and the piece with the hole.
 *  - contentPiece: any printed canvas (boarding pass, floor plan, key card) torn or cut out like a photo piece.
 *  - tint:        a flat tint printed as a halftone screen (how a real print shop prints a 30% violet).
 *  - boardingPass, keyCard, floorPlan: the ephemera, drawn as print in two inks on stock.
 */
import { buildPiece, canvas, hash, paperGround, pathOf, pieceOutline, rng, STOCK, type Built, type Edge, type ScreenOpts } from "../../mediums/collage/paper";

export const FONT = "PheSans, 'DM Sans', Arial, sans-serif";
export const COL = { warm: "#F4F1EB", white: "#FFFFFF", violet: "#2A0D6E", blue: "#2563EB", ink: "#1A1033", stock: STOCK };

const ctx = (c: HTMLCanvasElement) => c.getContext("2d")!;
const smooth = (a: number, b: number, v: number) => {
  const u = Math.min(1, Math.max(0, (v - a) / (b - a)));
  return u * u * (3 - 2 * u);
};

/** 2D value noise, about -1..1 */
function noise2(x: number, y: number, seed: number) {
  const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
  const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const h = (i: number, j: number) => hash((Math.imul(i, 73856093) ^ Math.imul(j, 19349663)) | 0, seed);
  const a = h(xi, yi) + (h(xi + 1, yi) - h(xi, yi)) * u;
  const b = h(xi, yi + 1) + (h(xi + 1, yi + 1) - h(xi, yi + 1)) * u;
  return (a + (b - a) * v) * 2 - 1;
}

function blur(src: Float32Array, W: number, H: number, r: number) {
  const tmp = new Float32Array(W * H), out = new Float32Array(W * H), n = 2 * r + 1;
  for (let y = 0; y < H; y++) {
    let s = 0;
    const row = y * W;
    for (let x = -r; x <= r; x++) s += src[row + Math.min(W - 1, Math.max(0, x))];
    for (let x = 0; x < W; x++) {
      tmp[row + x] = s / n;
      s += src[row + Math.min(W - 1, x + r + 1)] - src[row + Math.max(0, x - r)];
    }
  }
  for (let x = 0; x < W; x++) {
    let s = 0;
    for (let y = -r; y <= r; y++) s += tmp[Math.min(H - 1, Math.max(0, y)) * W + x];
    for (let y = 0; y < H; y++) {
      out[y * W + x] = s / n;
      s += tmp[Math.min(H - 1, y + r + 1) * W + x] - tmp[Math.max(0, y - r) * W + x];
    }
  }
  return out;
}

// ------------------------------------------------------------------ halftone tint

/** a flat tint as an AM screen: round dots of constant coverage, clipped to `clip` (or the rect) */
export function tint(g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, coverage: number, cell: number, angle: number, ink: string, seed = 1, clip?: Path2D) {
  const a = (angle * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a);
  const R = rng(seed);
  const n = Math.ceil(Math.hypot(w, h) / cell) + 2;
  const cx = x + w / 2, cy = y + h / 2;
  g.save();
  if (clip) g.clip(clip);
  else {
    g.beginPath();
    g.rect(x, y, w, h);
    g.clip();
  }
  g.fillStyle = ink;
  g.beginPath();
  for (let j = -n; j <= n; j++)
    for (let i = -n; i <= n; i++) {
      const px = cx + (i * ca - j * sa) * cell, py = cy + (i * sa + j * ca) * cell;
      if (px < x - cell || py < y - cell || px > x + w + cell || py > y + h + cell) continue;
      const r = cell * Math.sqrt(coverage / Math.PI) * (0.94 + 0.12 * R());
      g.moveTo(px + r, py);
      g.arc(px + (R() - 0.5) * 0.4, py + (R() - 0.5) * 0.4, r, 0, Math.PI * 2);
    }
  g.fill();
  g.restore();
}

/** type set on print: DM Sans, tracking in em, ink speckle where the coverage breaks up */
export function text(g: CanvasRenderingContext2D, s: string, x: number, y: number, size: number, o: { weight?: number; tracking?: number; color?: string; align?: CanvasTextAlign; caps?: boolean } = {}) {
  g.save();
  g.font = `${o.weight ?? 500} ${size}px ${FONT}`;
  (g as unknown as { letterSpacing: string }).letterSpacing = `${(o.tracking ?? 0) * size}px`;
  g.fillStyle = o.color ?? COL.ink;
  g.textAlign = o.align ?? "left";
  g.textBaseline = "alphabetic";
  g.fillText(o.caps ? s.toUpperCase() : s, x, y);
  g.restore();
}

// ------------------------------------------------------------------ pieces from printed content

/** a printed canvas torn / cut out like a photo piece: white core, the print a hair (torn: a band) inside it */
export function contentPiece(content: HTMLCanvasElement, edges: [Edge, Edge, Edge, Edge], seed: number, tear = 0.8): Built {
  const w = content.width, h = content.height, pad = 24;
  const c = canvas(w + pad * 2, h + pad * 2), g = ctx(c);
  const { outer, inner } = pieceOutline(w, h, edges, seed, tear);
  g.fillStyle = "#FFFFFF";
  g.fill(pathOf(outer, pad, pad));
  const pr = canvas(c.width, c.height), pg = ctx(pr);
  pg.drawImage(content, pad, pad);
  pg.globalCompositeOperation = "destination-in";
  pg.fill(pathOf(inner, pad, pad));
  g.drawImage(pr, 0, 0);
  g.strokeStyle = "rgba(60,50,70,0.10)";
  g.lineWidth = 0.8;
  g.stroke(pathOf(inner, pad, pad));
  return { c, pad, w, h };
}

/** a photo crop screened into one-ink halftone and torn / cut out (the collage medium's buildPiece) */
export function photoPiece(img: CanvasImageSource, crop: [number, number, number, number], w: number, h: number, edges: [Edge, Edge, Edge, Edge], screen: ScreenOpts, seed: number, shape: "rect" | "circle" | "pill" = "rect") {
  return buildPiece(img, crop, w, h, edges, screen, seed, shape);
}

// ------------------------------------------------------------------ the scissors

export interface Cut {
  /** the cut-out letter: white core with the print inside, centred on (w/2, h/2) of its canvas */
  letter: HTMLCanvasElement;
  /** the source piece with the letter-shaped hole (same size and pad as the source Built) */
  holed: Built;
  w: number;
  h: number;
}

/**
 * Cut capital `ch` (DM Sans, `size` px, `weight`) out of `src` with its centre at (u, v) in the piece's own px
 * (origin = the piece's top-left, before pad). The blade wanders a little and snips the corners soft.
 */
export function cutLetter(src: Built, ch: string, size: number, weight: number, u: number, v: number, seed: number, tilt = 0): Cut {
  const m = canvas(8, 8), mg = ctx(m);
  const font = `${weight} ${size}px ${FONT}`;
  mg.font = font;
  const mt = mg.measureText(ch);
  const L = mt.actualBoundingBoxLeft, Rr = mt.actualBoundingBoxRight, A = mt.actualBoundingBoxAscent, D = mt.actualBoundingBoxDescent;
  const pad = 22;
  const W = Math.ceil(L + Rr) + pad * 2, H = Math.ceil(A + D) + pad * 2;
  const gc = canvas(W, H), gg = ctx(gc);
  gg.font = font;
  gg.fillStyle = "#000";
  gg.translate(W / 2, H / 2);
  gg.rotate((tilt * Math.PI) / 180);
  gg.translate(-W / 2, -H / 2);
  gg.fillText(ch, pad + L, pad + A);
  const px = gg.getImageData(0, 0, W, H).data;
  let a = new Float32Array(W * H);
  for (let i = 0; i < W * H; i++) a[i] = px[i * 4 + 3] / 255;
  a = blur(blur(a, W, H, 2), W, H, 2);
  const sample = (x: number, y: number) => {
    const x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0;
    const at = (xx: number, yy: number) => (xx < 0 || yy < 0 || xx >= W || yy >= H ? 0 : a[yy * W + xx]);
    return (at(x0, y0) * (1 - fx) + at(x0 + 1, y0) * fx) * (1 - fy) + (at(x0, y0 + 1) * (1 - fx) + at(x0 + 1, y0 + 1) * fx) * fy;
  };
  // the blade: a slow wander along the outline plus short snip facets
  const outer = new Float32Array(W * H), inner = new Float32Array(W * H);
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      const dx = 2.4 * noise2(x / 46, y / 46, seed) + 0.9 * noise2(x / 11, y / 11, seed + 1);
      const dy = 2.4 * noise2(x / 46, y / 46, seed + 2) + 0.9 * noise2(x / 11, y / 11, seed + 3);
      const s = sample(x + dx, y + dy);
      outer[y * W + x] = smooth(0.38, 0.52, s);
      inner[y * W + x] = smooth(0.6, 0.74, s);
    }
  const mk = (al: Float32Array) => {
    const c = canvas(W, H), g = ctx(c), id = g.createImageData(W, H);
    for (let i = 0; i < W * H; i++) {
      id.data[i * 4] = id.data[i * 4 + 1] = id.data[i * 4 + 2] = 255;
      id.data[i * 4 + 3] = Math.round(al[i] * 255);
    }
    g.putImageData(id, 0, 0);
    return c;
  };
  const outerC = mk(outer), innerC = mk(inner);
  // where the letter sits in the source canvas
  const sx = src.pad + u - W / 2, sy = src.pad + v - H / 2;
  const letter = canvas(W, H), lg = ctx(letter);
  lg.drawImage(innerC, 0, 0);
  lg.globalCompositeOperation = "source-in";
  lg.drawImage(src.c, -sx, -sy);
  const core = canvas(W, H), cg = ctx(core);
  cg.drawImage(outerC, 0, 0);
  cg.drawImage(letter, 0, 0);
  const hc = canvas(src.c.width, src.c.height), hg = ctx(hc);
  hg.drawImage(src.c, 0, 0);
  hg.globalCompositeOperation = "destination-out";
  hg.drawImage(outerC, sx, sy);
  return { letter: core, holed: { c: hc, pad: src.pad, w: src.w, h: src.h }, w: W, h: H };
}

/** just the letter, cut from a printed piece (no hole needed) */
export const letterOnly = (src: Built, ch: string, size: number, weight: number, u: number, v: number, seed: number) => cutLetter(src, ch, size, weight, u, v, seed).letter;

// ------------------------------------------------------------------ ephemera

/** a barcode in thin and thick bars (seeded), as a thermal printer would lay it down */
function barcode(g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, seed: number, color: string) {
  const R = rng(seed);
  g.fillStyle = color;
  let px = x;
  while (px < x + w) {
    const bw = [1.6, 1.6, 3.2, 4.8][Math.floor(R() * 4)];
    if (R() > 0.45) g.fillRect(px, y, bw, h);
    px += bw + 1.6;
  }
}

/** the boarding pass, landscape 880 x 360: violet screened header, fields, perforated stub, barcode */
export function boardingPass(seed: number) {
  const W = 880, H = 360;
  const c = paperGround(W, H, "#FCFBF8", seed);
  const g = ctx(c);
  const stubX = 640;
  // header band: a 55% violet screen with the title knocked out
  const band = new Path2D();
  band.rect(0, 0, W, 78);
  tint(g, 0, 0, W, 78, 0.55, 6, 15, COL.violet, seed + 1);
  text(g, "Boarding pass", 30, 52, 30, { caps: true, tracking: 0.16, color: COL.warm, weight: 600 });
  text(g, "Boarding pass", stubX + 24, 52, 20, { caps: true, tracking: 0.16, color: COL.warm, weight: 600 });
  // fields
  const lab = (s: string, x: number, y: number) => text(g, s, x, y, 15, { caps: true, tracking: 0.2, color: COL.violet, weight: 600 });
  const val = (s: string, x: number, y: number, size = 40) => text(g, s, x, y, size, { tracking: -0.01, color: COL.ink, weight: 600 });
  lab("Passenger", 30, 122);
  val("The team", 30, 166, 36);
  lab("Class", 360, 122);
  val("Incentive", 360, 166, 36);
  lab("From", 30, 218);
  val("HYD", 30, 268, 54);
  // a flight path: stroke, gap, dot (the brand's own pattern), ending in the open
  g.save();
  g.strokeStyle = COL.ink;
  g.lineWidth = 3;
  g.lineCap = "round";
  g.setLineDash([16, 12]);
  g.beginPath();
  g.moveTo(160, 250);
  g.lineTo(300, 250);
  g.stroke();
  g.restore();
  g.fillStyle = COL.ink;
  g.beginPath();
  g.arc(318, 250, 6, 0, Math.PI * 2);
  g.fill();
  lab("Seat", 360, 218);
  val("01A", 360, 268, 54);
  lab("Gate", 500, 218);
  val("—", 500, 268, 54);
  barcode(g, 30, 296, 580, 40, seed + 5, COL.ink);
  // perforation
  g.fillStyle = "rgba(26,16,51,0.55)";
  for (let y = 92; y < H - 6; y += 11) {
    g.beginPath();
    g.arc(stubX, y, 2.2, 0, Math.PI * 2);
    g.fill();
  }
  lab("Seat", stubX + 24, 122);
  val("01A", stubX + 24, 166, 36);
  lab("Class", stubX + 24, 218);
  val("Incentive", stubX + 24, 258, 30);
  barcode(g, stubX + 24, 296, 190, 40, seed + 6, COL.ink);
  return c;
}

/** the hotel key card in its paper sleeve, 340 x 216 */
export function keyCard(seed: number) {
  const W = 340, H = 216;
  const c = paperGround(W, H, "#FFFFFF", seed);
  const g = ctx(c);
  tint(g, 0, 0, W, H, 0.16, 5, 45, COL.violet, seed + 1);
  // a pill window (the brand's place) with the room line
  g.fillStyle = "#FFFFFF";
  const pill = new Path2D();
  pill.roundRect(26, 118, W - 52, 66, 33);
  g.fill(pill);
  text(g, "Hotel key", 28, 58, 30, { weight: 600, color: COL.violet, tracking: -0.01 });
  text(g, "Room", 54, 160, 16, { caps: true, tracking: 0.24, color: COL.violet, weight: 600 });
  g.strokeStyle = COL.ink;
  g.lineWidth = 2;
  g.beginPath();
  g.moveTo(130, 162);
  g.lineTo(W - 56, 162);
  g.stroke();
  text(g, "Insert", 28, 92, 14, { caps: true, tracking: 0.26, color: COL.ink, weight: 600 });
  // insert arrow
  g.fillStyle = COL.ink;
  g.beginPath();
  g.moveTo(112, 87);
  g.lineTo(124, 80);
  g.lineTo(112, 73);
  g.closePath();
  g.fill();
  return c;
}

/** an expo floor plan, w x h: hall outline, booth grid with numbers, screened booked booths, aisles, entry */
export function floorPlan(w: number, h: number, seed: number, youAreHere: [number, number] | null) {
  const c = paperGround(w, h, "#FCFBF8", seed);
  const g = ctx(c);
  const R = rng(seed + 9);
  const m = 46;
  text(g, "Expo floor · Hall plan", m, 62, 22, { caps: true, tracking: 0.18, weight: 600, color: COL.violet });
  const top = 96, bot = h - 70;
  g.strokeStyle = COL.ink;
  g.lineWidth = 4;
  g.strokeRect(m, top, w - 2 * m, bot - top);
  // booth blocks: 3 islands of 2 x n booths, aisles between
  const cols = 6, aisle = 34, bw = (w - 2 * m - 40 - aisle * 2) / cols;
  const rowsTop = top + 28, bh = 60;
  const nRows = Math.floor((bot - rowsTop - 30) / (bh * 2 + aisle));
  g.lineWidth = 1.8;
  let k = 0;
  for (let r = 0; r < nRows; r++) {
    for (let cIdx = 0; cIdx < cols; cIdx++) {
      for (let s = 0; s < 2; s++) {
        const x = m + 20 + cIdx * bw + Math.floor(cIdx / 2) * aisle;
        const y = rowsTop + r * (bh * 2 + aisle) + s * bh;
        k++;
        // every stand is screened: booked ones dense, open ones a light tint
        const booked = R() < 0.55;
        tint(g, x, y, bw, bh, booked ? 0.5 + 0.3 * R() : 0.14 + 0.1 * R(), 5, 15, COL.violet, seed + k);
        g.strokeStyle = COL.ink;
        g.strokeRect(x, y, bw, bh);
        const label = `${String.fromCharCode(65 + r)}${String(cIdx * 2 + s + 1).padStart(2, "0")}`;
        g.fillStyle = "#FCFBF8";
        g.fillRect(x + 4, y + 5, 40, 21);
        text(g, label, x + 8, y + 21, 15, { tracking: 0.08, weight: 600, color: COL.ink });
      }
    }
  }
  // entry
  const ex = w / 2;
  g.fillStyle = "#FCFBF8";
  g.fillRect(ex - 60, bot - 3, 120, 6);
  text(g, "Entry", ex, bot + 40, 18, { caps: true, tracking: 0.24, weight: 600, align: "center", color: COL.ink });
  g.fillStyle = COL.ink;
  g.beginPath();
  g.moveTo(ex - 10, bot + 12);
  g.lineTo(ex + 10, bot + 12);
  g.lineTo(ex, bot - 2);
  g.closePath();
  g.fill();
  if (youAreHere) {
    const [yx, yy] = youAreHere;
    g.fillStyle = "#FFFFFF";
    g.fillRect(yx + 22, yy - 20, 156, 34);
    text(g, "You are here", yx + 30, yy + 4, 16, { caps: true, tracking: 0.2, weight: 600, color: COL.ink });
  }
  return c;
}

export { rng, hash, canvas };
