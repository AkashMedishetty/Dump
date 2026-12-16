/**
 * Paper engine (Canvas 2D, deterministic): scissor-cut edges, card thickness, paper grain, contact shadows.
 * Everything is seeded, so every Remotion tab renders identical frames. Written for the PhE paper-cut film.
 *
 * A "piece" is a Path2D in world px. Drawing one = (1) a soft lift shadow and a tight contact shadow,
 * (2) the card itself with a 1 px lighter cut face on the upper-left edges, (3) the sheet's own fibre grain,
 * which travels with the sheet.
 */

export type Pt = [number, number];

// ------------------------------------------------------------------ seeded randomness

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
export const hash = (n: number, s = 0) => {
  let h = Math.imul((n | 0) ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(s + 0x27d4eb2f, 0xc2b2ae35);
  h ^= h >>> 13;
  h = Math.imul(h, 0x5bd1e995);
  h ^= h >>> 15;
  return (h >>> 0) / 4294967296;
};
/** smooth 1D value noise, -1..1 */
export function noise1(x: number, seed: number) {
  const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
  return (hash(i, seed) * 2 - 1) * (1 - u) + (hash(i + 1, seed) * 2 - 1) * u;
}
export const strHash = (s: string) => {
  let h = 2166136261;
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  return h >>> 0;
};

// ------------------------------------------------------------------ cut edges

export interface CutOpts {
  /** wobble of the scissor line, px (low frequency) */
  amp?: number;
  /** fine tooth of the cut, px */
  fine?: number;
  /** wavelength of the low wobble, px */
  wave?: number;
  /** subdivision step, px */
  step?: number;
  seed?: number;
}

/**
 * Turn a closed polygon into a hand-cut outline: every edge is subdivided and pushed along its normal by low-frequency
 * noise (the hand drifting) plus a finer tooth (the blade). Corners stay put, so cards keep their crisp corners.
 */
export function cut(poly: Pt[], o: CutOpts = {}): Pt[] {
  const amp = o.amp ?? 1.4, fine = o.fine ?? 0.35, wave = o.wave ?? 70, step = o.step ?? 6, seed = o.seed ?? 1;
  const out: Pt[] = [];
  let s = 0;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy);
    if (L < 1e-6) continue;
    const nx = -dy / L, ny = dx / L;
    const n = Math.max(1, Math.round(L / step));
    for (let j = 0; j < n; j++) {
      const u = j / n;
      // taper the wobble to zero at the corners
      const taper = Math.min(1, Math.min(u, 1 - u) * L / 10);
      const d = (noise1((s + u * L) / wave, seed) * amp + noise1((s + u * L) / 5.5, seed + 7) * fine) * taper;
      out.push([a[0] + dx * u + nx * d, a[1] + dy * u + ny * d]);
    }
    s += L;
  }
  return out;
}

/** a polygon approximating a circle (for cut dots) */
export function circlePoly(cx: number, cy: number, r: number, n = 0): Pt[] {
  const N = n || Math.max(18, Math.round(r * 1.6));
  return Array.from({ length: N }, (_, i) => {
    const a = (i / N) * Math.PI * 2;
    return [cx + Math.cos(a) * r, cy + Math.sin(a) * r] as Pt;
  });
}
/** a circle cut by hand: radius wobbles slowly around the rim */
export function cutCircle(cx: number, cy: number, r: number, seed: number, amp = 0.9): Pt[] {
  const N = Math.max(28, Math.round(r * 2.2));
  return Array.from({ length: N }, (_, i) => {
    const a = (i / N) * Math.PI * 2;
    const rr = r + noise1(i / (N / 5), seed) * amp + noise1(i / 2.3, seed + 3) * amp * 0.25;
    return [cx + Math.cos(a) * rr, cy + Math.sin(a) * rr] as Pt;
  });
}
export const rectPoly = (x: number, y: number, w: number, h: number): Pt[] => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];

/** rounded rectangle polygon (corner radius r) */
export function roundRectPoly(x: number, y: number, w: number, h: number, r: number, seg = 6): Pt[] {
  const pts: Pt[] = [];
  const corner = (cx: number, cy: number, a0: number) => {
    for (let i = 0; i <= seg; i++) {
      const a = a0 + (i / seg) * (Math.PI / 2);
      pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]);
    }
  };
  corner(x + w - r, y + r, -Math.PI / 2);
  corner(x + w - r, y + h - r, 0);
  corner(x + r, y + h - r, Math.PI / 2);
  corner(x + r, y + r, Math.PI);
  return pts;
}

export function pathOf(polys: Pt[][]): Path2D {
  const p = new Path2D();
  for (const poly of polys) {
    if (!poly.length) continue;
    p.moveTo(poly[0][0], poly[0][1]);
    for (let i = 1; i < poly.length; i++) p.lineTo(poly[i][0], poly[i][1]);
    p.closePath();
  }
  return p;
}

// ------------------------------------------------------------------ grain

let grainCanvas: HTMLCanvasElement | null = null;
/**
 * A 512 px tile of paper: slow mottling (pulp density) plus short fibres, light and dark, as alpha over the card's
 * colour. Seeded: identical in every tab.
 */
export function grainTile(): HTMLCanvasElement {
  if (grainCanvas) return grainCanvas;
  const S = 512;
  const c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!;
  const img = g.createImageData(S, S);
  const rnd = mulberry(20270101);
  // tileable value noise on a lattice
  const lat = (n: number, seed: number) => {
    const L = new Float32Array(n * n);
    const r = mulberry(seed);
    for (let i = 0; i < L.length; i++) L[i] = r() * 2 - 1;
    return (x: number, y: number) => {
      const fx = (x / S) * n, fy = (y / S) * n;
      const ix = Math.floor(fx), iy = Math.floor(fy), ux = fx - ix, uy = fy - iy;
      const sx = ux * ux * (3 - 2 * ux), sy = uy * uy * (3 - 2 * uy);
      const at = (i: number, j: number) => L[((j + n) % n) * n + ((i + n) % n)];
      return (at(ix, iy) * (1 - sx) + at(ix + 1, iy) * sx) * (1 - sy) + (at(ix, iy + 1) * (1 - sx) + at(ix + 1, iy + 1) * sx) * sy;
    };
  };
  const n1 = lat(8, 11), n2 = lat(32, 12), n3 = lat(128, 13);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const v = n1(x, y) * 0.22 + n2(x, y) * 0.26 + n3(x, y) * 0.22 + (rnd() * 2 - 1) * 0.3;
      const i = (y * S + x) * 4;
      if (v > 0) {
        img.data[i] = 255; img.data[i + 1] = 255; img.data[i + 2] = 250;
      } else {
        img.data[i] = 40; img.data[i + 1] = 26; img.data[i + 2] = 50;
      }
      img.data[i + 3] = Math.min(255, Math.abs(v) * 30);
    }
  }
  g.putImageData(img, 0, 0);
  // fibres: short slightly curved hairs, wrapped so the tile repeats
  g.lineCap = "round";
  for (let k = 0; k < 900; k++) {
    const x = rnd() * S, y = rnd() * S, len = 4 + rnd() * 16, a = rnd() * Math.PI * 2, bend = (rnd() - 0.5) * 0.8;
    const light = rnd() < 0.7;
    g.strokeStyle = light ? `rgba(255,255,252,${0.10 + rnd() * 0.16})` : `rgba(40,26,50,${0.03 + rnd() * 0.04})`;
    g.lineWidth = 0.6 + rnd() * 0.7;
    for (const ox of [-S, 0, S]) for (const oy of [-S, 0, S]) {
      if (x + ox < -30 || x + ox > S + 30 || y + oy < -30 || y + oy > S + 30) continue;
      g.beginPath();
      g.moveTo(x + ox, y + oy);
      g.quadraticCurveTo(x + ox + Math.cos(a + bend) * len * 0.5, y + oy + Math.sin(a + bend) * len * 0.5, x + ox + Math.cos(a) * len, y + oy + Math.sin(a) * len);
      g.stroke();
    }
  }
  grainCanvas = c;
  return c;
}

const patterns = new WeakMap<CanvasRenderingContext2D, CanvasPattern>();
export function grainPattern(ctx: CanvasRenderingContext2D) {
  let p = patterns.get(ctx);
  if (!p) {
    p = ctx.createPattern(grainTile(), "repeat")!;
    patterns.set(ctx, p);
  }
  return p;
}

// ------------------------------------------------------------------ drawing

/** Night Ink shadow colour */
const SH = (a: number) => `rgba(26,16,51,${a})`;

export interface PieceStyle {
  fill: string;
  /** lighter cut face on the upper-left edges */
  rim?: string;
  /** height above the sheet below, px (shadow size) */
  elev: number;
  /** grain strength 0..1 */
  grain?: number;
  /** seed for the grain offset (so neighbouring sheets don't share fibres) */
  seed?: number;
  /** evenodd for cards with holes */
  rule?: CanvasFillRule;
  /** current on-screen scale of the piece (shadows are in device px) */
  scale?: number;
  /** extra shadow darkness (0..1), for pieces lifted by hand */
  lift?: number;
  /** opacity (vellum) */
  alpha?: number;
}

/**
 * Draw one card. The context's transform must already map the piece's world coordinates to the screen.
 * Shadows: a tight dark contact shadow (where the card touches) + a soft wide one (its height).
 */
export function drawPiece(ctx: CanvasRenderingContext2D, path: Path2D, st: PieceStyle) {
  const k = st.scale ?? 1, e = st.elev * k, lift = st.lift ?? 0, rule = st.rule ?? "nonzero";
  ctx.save();
  if (st.alpha !== undefined) ctx.globalAlpha = st.alpha;
  ctx.fillStyle = st.fill;
  // soft height shadow (light from upper left)
  ctx.shadowColor = SH(0.22 + 0.1 * lift);
  ctx.shadowBlur = Math.max(1, e * 1.6);
  ctx.shadowOffsetX = e * 0.35;
  ctx.shadowOffsetY = e * 0.75;
  ctx.fill(path, rule);
  // tight contact shadow
  ctx.shadowColor = SH(0.38 * (1 - 0.6 * lift));
  ctx.shadowBlur = Math.max(1, 1.6 * k);
  ctx.shadowOffsetX = 0.6 * k;
  ctx.shadowOffsetY = 1.2 * k;
  ctx.fill(path, rule);
  ctx.shadowColor = "transparent";
  ctx.shadowBlur = 0;
  ctx.shadowOffsetX = ctx.shadowOffsetY = 0;
  // cut face: lighter rim upper-left (offset fill inside a clip)
  if (st.rim) {
    ctx.save();
    ctx.clip(path, rule);
    ctx.fillStyle = st.rim;
    ctx.fill(path, rule);
    const m = ctx.getTransform();
    const sx = Math.hypot(m.a, m.b) || 1;
    ctx.translate(1.1 / sx, 1.3 / sx);
    ctx.fillStyle = st.fill;
    ctx.fill(path, rule);
    ctx.restore();
  }
  // grain travels with the sheet; its scale is held near 1 device px per tile px so zooms don't blow it up
  const g = st.grain ?? 1;
  if (g > 0) {
    const pat = grainPattern(ctx);
    const m = ctx.getTransform();
    const sx = Math.hypot(m.a, m.b) || 1;
    const gk = Math.pow(sx, 0.2) / sx;
    const sd = st.seed ?? 0;
    pat.setTransform(new DOMMatrix().translate((sd * 137) % 512, (sd * 251) % 512).scale(gk, gk));
    ctx.globalAlpha = (st.alpha ?? 1) * g;
    ctx.fillStyle = pat;
    ctx.fill(path, rule);
  }
  ctx.restore();
}

// ------------------------------------------------------------------ stamps (text, logo): drawn flat, then laid as one card

const scratch: Record<string, HTMLCanvasElement> = {};
export function scratchCanvas(key: string, w: number, h: number) {
  let c = scratch[key];
  if (!c) {
    c = document.createElement("canvas");
    scratch[key] = c;
  }
  if (c.width !== w || c.height !== h) {
    c.width = w;
    c.height = h;
  }
  const g = c.getContext("2d")!;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.clearRect(0, 0, w, h);
  return { c, g };
}

/**
 * Lay a flat drawing (cut letters, the die-cut mark) on the sheet as one card: grain inside its silhouette, then a
 * contact shadow from the silhouette only (so overlapping strokes never shadow each other).
 */
export function layStamp(ctx: CanvasRenderingContext2D, src: HTMLCanvasElement, x: number, y: number, st: { elev: number; lift?: number; grain?: number; seed?: number; rot?: number; px?: number; py?: number }) {
  const g = src.getContext("2d")!;
  if ((st.grain ?? 0.8) > 0) {
    g.save();
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.globalCompositeOperation = "source-atop";
    g.globalAlpha = st.grain ?? 0.8;
    const pat = grainPattern(g);
    const sd = st.seed ?? 0;
    pat.setTransform(new DOMMatrix().translate((sd * 137) % 512, (sd * 251) % 512));
    g.fillStyle = pat;
    g.fillRect(0, 0, src.width, src.height);
    g.restore();
  }
  const e = st.elev, lift = st.lift ?? 0;
  ctx.save();
  if (st.rot) {
    ctx.translate(x + (st.px ?? 0), y + (st.py ?? 0));
    ctx.rotate(st.rot);
    ctx.translate(-(x + (st.px ?? 0)), -(y + (st.py ?? 0)));
  }
  ctx.shadowColor = SH(0.15 + 0.12 * lift);
  ctx.shadowBlur = Math.max(1, e * 1.6);
  ctx.shadowOffsetX = e * 0.35;
  ctx.shadowOffsetY = e * 0.75;
  ctx.drawImage(src, x, y);
  ctx.shadowColor = SH(0.28 * (1 - 0.6 * lift));
  ctx.shadowBlur = 1.6;
  ctx.shadowOffsetX = 0.6;
  ctx.shadowOffsetY = 1.2;
  ctx.drawImage(src, x, y);
  ctx.restore();
}
