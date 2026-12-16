/**
 * Collage materials, built once per layout into offscreen canvases (deterministic: every random choice is seeded).
 *
 *  - paperGround: the warm sheet the collage is laid on (mottling + tooth + a few fibres).
 *  - buildPiece:  a photo torn or scissor-cut out of a printed page. The photo is screened into an AM halftone
 *                 (one ink, rotated screen, dot gain), printed on bright stock; torn sides show the white paper core.
 *  - buildStrip:  a hand-cut type label (scissor-cut strip, slightly skewed ends, type printed or knocked out).
 *  - buildTape:   a strip of translucent paper tape with torn zig-zag ends.
 */

export type Pt = [number, number];

// ------------------------------------------------------------------ seeded randomness + 1D noise

export function rng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function hash(i: number, seed = 0) {
  let h = Math.imul((i | 0) ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(seed | 0, 0xc2b2ae35);
  h ^= h >>> 13;
  h = Math.imul(h, 0x27d4eb2d);
  h ^= h >>> 15;
  return (h >>> 0) / 4294967296;
}
export function strHash(s: string) {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return h >>> 0;
}
export function noise1(x: number, seed: number) {
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return (hash(i, seed) * (1 - u) + hash(i + 1, seed) * u) * 2 - 1;
}
/** fractal 1D noise in about -1..1 */
export function fbm1(x: number, seed: number, octaves: Array<[number, number]>) {
  let s = 0, n = 0;
  octaves.forEach(([freq, amp], k) => {
    s += amp * noise1(x * freq, seed + k * 101);
    n += amp;
  });
  return s / n;
}

export function canvas(w: number, h: number) {
  const c = document.createElement("canvas");
  c.width = Math.max(1, Math.ceil(w));
  c.height = Math.max(1, Math.ceil(h));
  return c;
}
const ctx2 = (c: HTMLCanvasElement) => c.getContext("2d", { willReadFrequently: false })!;

export function hexRgb(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

// ------------------------------------------------------------------ paper

/** the warm sheet: #F4F1EB with low mottling, tooth and sparse fibres */
export function paperGround(W: number, H: number, base: string, seed: number) {
  const c = canvas(W, H), g = ctx2(c);
  const [r0, g0, b0] = hexRgb(base);
  const R = rng(seed);
  // low-frequency mottling: a tiny random field scaled up smoothly
  const mw = Math.ceil(W / 90), mh = Math.ceil(H / 90);
  const m = canvas(mw, mh), mg = ctx2(m);
  const md = mg.createImageData(mw, mh);
  for (let i = 0; i < mw * mh; i++) {
    const v = 128 + (R() - 0.5) * 60;
    md.data[i * 4] = md.data[i * 4 + 1] = md.data[i * 4 + 2] = v;
    md.data[i * 4 + 3] = 255;
  }
  mg.putImageData(md, 0, 0);
  const big = canvas(W, H), bg = ctx2(big);
  bg.imageSmoothingEnabled = true;
  bg.imageSmoothingQuality = "high";
  bg.drawImage(m, 0, 0, W, H);
  const low = bg.getImageData(0, 0, W, H).data;
  const id = g.createImageData(W, H);
  const d = id.data;
  for (let i = 0, p = 0; i < W * H; i++, p += 4) {
    const mott = (low[p] - 128) / 128; // -0.23..0.23
    const tooth = (R() - 0.5) * 2;
    const k = mott * 3.2 + tooth * 2.6;
    d[p] = r0 + k;
    d[p + 1] = g0 + k;
    d[p + 2] = b0 + k * 1.1;
    d[p + 3] = 255;
  }
  g.putImageData(id, 0, 0);
  fibres(g, W, H, Math.round((W * H) / 5200), R, "rgba(120,100,80,", 0.05);
  fibres(g, W, H, Math.round((W * H) / 9000), R, "rgba(255,255,255,", 0.35);
  return c;
}

function fibres(g: CanvasRenderingContext2D, W: number, H: number, n: number, R: () => number, rgba: string, alpha: number) {
  g.lineCap = "round";
  for (let i = 0; i < n; i++) {
    const x = R() * W, y = R() * H, L = 4 + R() * 16, a = R() * Math.PI * 2, bend = (R() - 0.5) * 0.9;
    g.strokeStyle = `${rgba}${(alpha * (0.4 + R() * 0.6)).toFixed(3)})`;
    g.lineWidth = 0.5 + R() * 0.7;
    g.beginPath();
    g.moveTo(x, y);
    g.quadraticCurveTo(x + Math.cos(a + bend) * L * 0.5, y + Math.sin(a + bend) * L * 0.5, x + Math.cos(a) * L, y + Math.sin(a) * L);
    g.stroke();
  }
}

/** sparse speckle: small paper-white holes in solid ink, like a real print */
function speckle(g: CanvasRenderingContext2D, w: number, h: number, R: () => number, density: number) {
  g.save();
  g.globalCompositeOperation = "destination-out";
  const n = Math.round(w * h * density);
  for (let i = 0; i < n; i++) {
    g.globalAlpha = 0.25 + R() * 0.6;
    g.beginPath();
    g.arc(R() * w, R() * h, 0.4 + R() * 0.9, 0, Math.PI * 2);
    g.fill();
  }
  g.restore();
}

// ------------------------------------------------------------------ edges

export type Edge = "torn" | "cut";

/**
 * Outline of a w x h piece (origin top-left) with each side torn or scissor-cut.
 * Returns the outer outline and the inner (printed-layer) outline: on torn sides the print tears back from the edge,
 * leaving a ragged band of white core.
 */
export function pieceOutline(w: number, h: number, edges: [Edge, Edge, Edge, Edge], seed: number, tear = 1) {
  const outer: Pt[] = [], inner: Pt[] = [];
  const corners: Pt[] = [[0, 0], [w, 0], [w, h], [0, h]];
  const normals: Pt[] = [[0, 1], [-1, 0], [0, -1], [1, 0]]; // inward
  const R = rng(seed);
  // scissor cuts: each side gets a slight tilt
  const tilt = [0, 1, 2, 3].map(() => (R() - 0.5) * 5);
  for (let s = 0; s < 4; s++) {
    const [ax, ay] = corners[s], [bx, by] = corners[(s + 1) % 4], [nx, ny] = normals[s];
    const L = Math.hypot(bx - ax, by - ay);
    const steps = Math.max(2, Math.round(L / 2.5));
    for (let i = 0; i < steps; i++) {
      const u = i / steps, x = ax + (bx - ax) * u, y = ay + (by - ay) * u, sd = s * 1000 + seed;
      if (edges[s] === "torn") {
        const pos = u * L;
        // a torn edge wanders slowly and is jagged at the fibre scale
        const d = tear * (7 + 9 * fbm1(pos, sd, [[1 / 140, 1], [1 / 45, 0.55], [1 / 14, 0.32], [1 / 4, 0.2], [1 / 1.6, 0.12]]));
        const rim = tear * (2.5 + 5.5 * (0.5 + 0.5 * fbm1(pos, sd + 7, [[1 / 60, 1], [1 / 18, 0.5], [1 / 5, 0.35]])));
        outer.push([x + nx * d, y + ny * d]);
        inner.push([x + nx * (d + rim), y + ny * (d + rim)]);
      } else {
        const d = 2 + tilt[s] * (u - 0.5) + 0.25 * noise1(u * L / 30, sd);
        outer.push([x + nx * d, y + ny * d]);
        inner.push([x + nx * d, y + ny * d]);
      }
    }
  }
  return { outer, inner };
}

export function pathOf(pts: Pt[], dx = 0, dy = 0) {
  const p = new Path2D();
  pts.forEach(([x, y], i) => (i ? p.lineTo(x + dx, y + dy) : p.moveTo(x + dx, y + dy)));
  p.closePath();
  return p;
}

// ------------------------------------------------------------------ halftone

export interface ScreenOpts {
  cell: number; // dot pitch, px
  angle: number; // screen angle, degrees
  ink: string;
  black?: number; // levels
  white?: number;
  gamma?: number;
  local?: number; // local-contrast boost
  gain?: number; // dot size factor (dot gain)
}

/**
 * Screen a photo crop into AM halftone dots drawn into g at (ox, oy), size w x h.
 * Dot radius follows ink coverage (area), with print dot gain; paper stays paper where the photo is bright.
 */
export function screenPhoto(g: CanvasRenderingContext2D, img: CanvasImageSource, crop: [number, number, number, number], ox: number, oy: number, w: number, h: number, o: ScreenOpts, seed: number) {
  const W = Math.ceil(w), H = Math.ceil(h);
  const t = canvas(W, H), tg = t.getContext("2d", { willReadFrequently: true })!;
  tg.imageSmoothingQuality = "high";
  tg.drawImage(img, crop[0], crop[1], crop[2], crop[3], 0, 0, W, H);
  const px = tg.getImageData(0, 0, W, H).data;
  const L = new Float32Array(W * H);
  // a light red filter, as for B&W film: skin and red fabric open up, blue sky and violet darken
  for (let i = 0, p = 0; i < W * H; i++, p += 4) L[i] = (0.5 * px[p] + 0.42 * px[p + 1] + 0.08 * px[p + 2]) / 255;
  // auto levels: stretch the 1st..99th percentile to the full range
  {
    const hist = new Uint32Array(256);
    for (let i = 0; i < W * H; i++) hist[Math.min(255, Math.round(L[i] * 255))]++;
    const pct = (q: number) => {
      let acc = 0;
      for (let v = 0; v < 256; v++) if ((acc += hist[v]) >= q * W * H) return v / 255;
      return 1;
    };
    const lo = pct(0.01), hi = pct(0.99), span = Math.max(0.05, hi - lo);
    for (let i = 0; i < W * H; i++) L[i] = Math.min(1, Math.max(0, (L[i] - lo) / span));
  }
  // local contrast (unsharp on a wide box) so the dots carry form, not just tone
  const blur = boxBlur(L, W, H, Math.round(o.cell * 2.2));
  const k = o.local ?? 0.7, b = o.black ?? 0.06, wt = o.white ?? 0.9, gm = o.gamma ?? 1.0, gain = o.gain ?? 1.0;
  const tone = (x: number, y: number) => {
    const xi = Math.min(W - 1, Math.max(0, Math.round(x))), yi = Math.min(H - 1, Math.max(0, Math.round(y)));
    let s = 0, n = 0;
    const r = Math.max(1, Math.floor(o.cell * 0.45));
    for (let yy = -r; yy <= r; yy += r) for (let xx = -r; xx <= r; xx += r) {
      const xs = Math.min(W - 1, Math.max(0, xi + xx)), ys = Math.min(H - 1, Math.max(0, yi + yy));
      const q = ys * W + xs;
      s += L[q] + k * (L[q] - blur[q]);
      n++;
    }
    let v = (s / n - b) / (wt - b);
    v = Math.min(1, Math.max(0, v));
    return Math.pow(v, gm);
  };
  const a = (o.angle * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a), c = o.cell;
  const R = rng(seed);
  const diag = Math.hypot(W, H);
  const n = Math.ceil(diag / c) + 2;
  g.save();
  g.fillStyle = o.ink;
  g.beginPath();
  for (let j = -n; j <= n; j++) {
    for (let i = -n; i <= n; i++) {
      const x = W / 2 + (i * ca - j * sa) * c, y = H / 2 + (i * sa + j * ca) * c;
      if (x < -c || y < -c || x > W + c || y > H + c) continue;
      const dark = 1 - tone(x, y);
      if (dark < 0.035) continue;
      // area-true dots (coverage = tone) until they touch, then the cells close up into the shadows; light dot gain
      const dg = Math.pow(dark, 0.9) * gain;
      const r = (dg < 0.785 ? c * Math.sqrt(dg / Math.PI) : c * (0.5 + 0.21 * ((dg - 0.785) / 0.215))) * (0.95 + 0.1 * R());
      if (r < 0.45) continue;
      const jx = (R() - 0.5) * 0.5, jy = (R() - 0.5) * 0.5;
      g.moveTo(ox + x + jx + r, oy + y + jy);
      g.arc(ox + x + jx, oy + y + jy, r, 0, Math.PI * 2);
    }
  }
  g.fill();
  g.restore();
}

function boxBlur(src: Float32Array, W: number, H: number, r: number) {
  const tmp = new Float32Array(W * H), out = new Float32Array(W * H);
  for (let y = 0; y < H; y++) {
    let s = 0;
    const row = y * W;
    for (let x = -r; x <= r; x++) s += src[row + Math.min(W - 1, Math.max(0, x))];
    for (let x = 0; x < W; x++) {
      tmp[row + x] = s / (2 * r + 1);
      s += src[row + Math.min(W - 1, x + r + 1)] - src[row + Math.max(0, x - r)];
    }
  }
  for (let x = 0; x < W; x++) {
    let s = 0;
    for (let y = -r; y <= r; y++) s += tmp[Math.min(H - 1, Math.max(0, y)) * W + x];
    for (let y = 0; y < H; y++) {
      out[y * W + x] = s / (2 * r + 1);
      s += tmp[Math.min(H - 1, y + r + 1) * W + x] - tmp[Math.max(0, y - r) * W + x];
    }
  }
  return out;
}

// ------------------------------------------------------------------ pieces

export interface Built {
  c: HTMLCanvasElement;
  /** offset of the piece's own origin inside c */
  pad: number;
  w: number;
  h: number;
}

export const STOCK = "#FCFBF7"; // bright coated stock the photos are printed on
const CORE = "#FFFFFF";

/**
 * A shape cut with scissors: the blade goes round in short straight snips, so curves are faceted and a little off.
 * circle: the brand's person; pill: the brand's place.
 */
export function scissorShape(w: number, h: number, shape: "circle" | "pill", seed: number): Pt[] {
  const R = rng(seed);
  const pts: Pt[] = [];
  const r = h / 2;
  const per = shape === "circle" ? Math.PI * w : 2 * (w - h) + Math.PI * h;
  const n = Math.max(24, Math.round(per / 15));
  const drift = (u: number) => 1.6 * noise1(u * 5, seed) + (R() - 0.5) * 0.8;
  for (let i = 0; i < n; i++) {
    const u = i / n;
    let x: number, y: number, nx: number, ny: number;
    if (shape === "circle") {
      const a = u * Math.PI * 2;
      nx = Math.cos(a);
      ny = Math.sin(a);
      x = w / 2 + nx * (w / 2);
      y = h / 2 + ny * (h / 2);
    } else {
      // walk the stadium: top edge, right cap, bottom edge, left cap
      const s = u * per, L = w - h;
      if (s < L) { x = r + s; y = 0; nx = 0; ny = -1; }
      else if (s < L + Math.PI * r) { const a = -Math.PI / 2 + (s - L) / r; nx = Math.cos(a); ny = Math.sin(a); x = w - r + nx * r; y = r + ny * r; }
      else if (s < 2 * L + Math.PI * r) { x = w - r - (s - L - Math.PI * r); y = h; nx = 0; ny = 1; }
      else { const a = Math.PI / 2 + (s - 2 * L - Math.PI * r) / r; nx = Math.cos(a); ny = Math.sin(a); x = r + nx * r; y = r + ny * r; }
    }
    const d = drift(u);
    pts.push([x + nx * d, y + ny * d]);
  }
  return pts;
}

export function buildPiece(img: CanvasImageSource, crop: [number, number, number, number], w: number, h: number, edges: [Edge, Edge, Edge, Edge], screen: ScreenOpts, seed: number, shape: "rect" | "circle" | "pill" = "rect"): Built {
  const pad = 24;
  const c = canvas(w + pad * 2, h + pad * 2), g = ctx2(c);
  const { outer, inner } = shape === "rect" ? pieceOutline(w, h, edges, seed) : (() => { const o = scissorShape(w, h, shape, seed); return { outer: o, inner: o }; })();
  if (shape !== "rect") edges = ["cut", "cut", "cut", "cut"];
  const R = rng(seed + 3);
  // white core + fibres poking out of torn edges
  g.fillStyle = CORE;
  g.fill(pathOf(outer, pad, pad));
  g.strokeStyle = "rgba(255,255,255,0.9)";
  g.lineCap = "round";
  outer.forEach(([x, y], i) => {
    const s = Math.floor(i / (outer.length / 4));
    if (edges[Math.min(3, s)] !== "torn" || R() > 0.22) return;
    const a = R() * Math.PI * 2, L = 1.5 + R() * 4;
    g.lineWidth = 0.6 + R() * 0.6;
    g.beginPath();
    g.moveTo(x + pad, y + pad);
    g.lineTo(x + pad + Math.cos(a) * L, y + pad + Math.sin(a) * L);
    g.stroke();
  });
  // the printed layer
  const pr = canvas(w + pad * 2, h + pad * 2), pg = ctx2(pr);
  pg.fillStyle = STOCK;
  pg.fillRect(0, 0, pr.width, pr.height);
  screenPhoto(pg, img, crop, pad, pad, w, h, screen, seed + 11);
  speckle(pg, pr.width, pr.height, R, 0.0016);
  pg.globalCompositeOperation = "destination-in";
  pg.fill(pathOf(inner, pad, pad));
  g.drawImage(pr, 0, 0);
  // a faint grey line where the print layer tore (the torn fibres catch light)
  g.save();
  g.strokeStyle = "rgba(60,50,70,0.10)";
  g.lineWidth = 0.8;
  g.stroke(pathOf(inner, pad, pad));
  g.restore();
  return { c, pad, w, h };
}

export interface StripOpts {
  text: string;
  size: number;
  weight?: number;
  tracking?: number; // em
  caps?: boolean;
  fg: string;
  bg: string;
  padX?: number;
  padY?: number;
  font: string;
}

/** a scissor-cut paper strip carrying one line of type */
export function buildStrip(o: StripOpts, seed: number): Built {
  const text = o.caps ? o.text.toUpperCase() : o.text;
  const m = canvas(4, 4), mg = ctx2(m);
  const fontStr = `${o.weight ?? 500} ${o.size}px ${o.font}`;
  mg.font = fontStr;
  const track = (o.tracking ?? 0) * o.size;
  (mg as unknown as { letterSpacing: string }).letterSpacing = `${track}px`;
  const tw = mg.measureText(text).width - track; // trailing tracking does not count
  const cap = o.size * 0.7;
  const padX = o.padX ?? o.size * 0.42, padY = o.padY ?? o.size * 0.36;
  const w = Math.round(tw + padX * 2), h = Math.round(cap + padY * 2);
  const pad = 20;
  const c = canvas(w + pad * 2, h + pad * 2), g = ctx2(c);
  const R = rng(seed);
  // scissor-cut quad: ends are cut at a slight angle, long sides very slightly off-parallel
  const e1 = (R() - 0.5) * h * 0.22, e2 = (R() - 0.5) * h * 0.22, s1 = (R() - 0.5) * 1.6, s2 = (R() - 0.5) * 1.6;
  const quad: Pt[] = [
    [pad + e1, pad + s1],
    [pad + w + e2 * 0.6, pad - s1 * 0.5],
    [pad + w - e2 * 0.4, pad + h + s2],
    [pad - e1 * 0.5, pad + h - s2 * 0.4],
  ];
  // tiny scissor steps (where the blade was re-opened) along one long side
  const poly: Pt[] = [];
  for (let i = 0; i < 4; i++) {
    const [ax, ay] = quad[i], [bx, by] = quad[(i + 1) % 4];
    const n = i % 2 === 0 ? 6 : 1;
    for (let k = 0; k < n; k++) {
      const u = k / n;
      const jog = i % 2 === 0 && k > 0 && R() < 0.35 ? (R() - 0.5) * 1.4 : 0;
      poly.push([ax + (bx - ax) * u, ay + (by - ay) * u + jog]);
    }
  }
  g.fillStyle = o.bg;
  g.fill(pathOf(poly));
  // print grain on the strip
  const tooth = canvas(c.width, c.height), tg = ctx2(tooth);
  fibres(tg, c.width, c.height, Math.round((c.width * c.height) / 900), R, o.bg === CORE || o.bg === STOCK ? "rgba(120,100,80," : "rgba(255,255,255,", 0.14);
  g.save();
  g.clip(pathOf(poly));
  g.drawImage(tooth, 0, 0);
  g.restore();
  // type (printed: slight ink speckle)
  const tc = canvas(c.width, c.height), tcg = ctx2(tc);
  tcg.font = fontStr;
  (tcg as unknown as { letterSpacing: string }).letterSpacing = `${track}px`;
  tcg.fillStyle = o.fg;
  tcg.textBaseline = "alphabetic";
  tcg.fillText(text, pad + padX, pad + padY + cap);
  speckle(tcg, tc.width, tc.height, R, 0.004);
  g.drawImage(tc, 0, 0);
  return { c, pad, w, h };
}

/** translucent paper tape with torn ends */
export function buildTape(w: number, h: number, seed: number): Built {
  const pad = 8;
  const c = canvas(w + pad * 2, h + pad * 2), g = ctx2(c);
  const R = rng(seed);
  const pts: Pt[] = [];
  const zig = (x: number, flip: number) => {
    const n = Math.round(h / 3);
    for (let i = 0; i <= n; i++) {
      const y = flip > 0 ? (i / n) * h : h - (i / n) * h;
      pts.push([x + flip * (i % 2 ? 1.6 : -1.2) * (0.6 + R()) + (R() - 0.5) * 1.5, y]);
    }
  };
  pts.push([2, 0], [w - 2, 0]);
  zig(w, 1);
  pts.push([2, h]);
  zig(0, -1);
  g.fillStyle = "rgba(240,234,218,0.78)";
  g.fill(pathOf(pts, pad, pad));
  g.strokeStyle = "rgba(150,135,110,0.22)";
  g.lineWidth = 1;
  g.stroke(pathOf(pts, pad, pad));
  g.save();
  g.clip(pathOf(pts, pad, pad));
  fibres(g, c.width, c.height, Math.round((w * h) / 120), R, "rgba(255,255,255,", 0.3);
  g.strokeStyle = "rgba(255,255,255,0.35)";
  g.lineWidth = 1;
  for (let i = 0; i < 3; i++) {
    const x = pad + R() * w;
    g.beginPath();
    g.moveTo(x, pad);
    g.lineTo(x + (R() - 0.5) * 10, pad + h);
    g.stroke();
  }
  g.restore();
  return { c, pad, w, h };
}
