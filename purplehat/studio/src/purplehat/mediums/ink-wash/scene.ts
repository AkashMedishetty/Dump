/**
 * The painting as a list of brush acts (no canvas here): every stroke, wash, dab, knock-out and mist pass with the
 * frame it is laid down on. raster.ts turns the acts into ink layers; cues.mts reads the same acts for the sound.
 *
 * Subject: the Deccan around Hyderabad as an ink hanging scroll. Granite tors and a balancing rock, palmyra palms,
 * a lake, and on the near shore a small chhatri where a gathering sits under one blue lantern. Below it, the
 * paper is left empty for the colophon: the PhE mark, painted with the same brush.
 */
import { rng, fbm1, clamp, lerp, type P } from "./rng";
import TL from "./timeline.json";

export type Layer = "wash" | "line" | "blue" | "mark";
export interface StrokeOpts {
  layer?: Layer;
  /** full width in px at the stroke's belly */
  w: number;
  /** ink load 0..1 (1 = full-strength ink) */
  ink: number;
  /** how far the brush runs dry along the stroke (0 wet .. 1 flying-white) */
  dry?: number;
  t0: number;
  dur: number;
  seed: number;
  /** fraction of length spent pressing in / lifting off */
  taper?: [number, number];
  /** edge raggedness (px) */
  rough?: number;
  /** foley: a brush sound for this stroke */
  sound?: number;
}
export interface WashOpts {
  layer?: Layer;
  ink: number;
  t0: number;
  dur: number;
  seed: number;
  origin?: P;
  blur?: number;
  /** pigment pooled at the wash's edge */
  edge?: number;
  passes?: number;
  /** ink fades from full at fade[0] to nothing at fade[1] (mist at the foot) */
  fade?: [P, P];
  sound?: number;
}
export interface Ellipse { x: number; y: number; rx: number; ry: number; rot?: number }
export interface Emitter {
  stroke(pts: P[], o: StrokeOpts): void;
  wash(poly: P[], o: WashOpts): void;
  /** a soft ellipse of wash, clipped to `clip` (shading inside a rock) */
  shade(clip: P[], blob: P[], o: WashOpts): void;
  dab(e: Ellipse, o: { layer?: Layer; ink: number; t0: number; dur: number; seed: number; sound?: number }): void;
  /** erase ink already on the paper inside poly (what is in front hides what is behind) */
  knock(poly: P[], soft?: number, layers?: Layer[]): void;
  /** soft round knock-out (negative space: light) */
  knockEllipse(e: Ellipse, soft: number, layers?: Layer[]): void;
  /** mist: ink dissolves upward/downward over a band, broken by the paper's own noise */
  mist(x0: number, y0: number, x1: number, y1: number, strength: number, dir: "down" | "up" | "left" | "right"): void;
  /** water: erase thin horizontal bands so a reflection breaks into ripples */
  ripples(x0: number, y0: number, x1: number, y1: number, seed: number): void;
  /** the PhE strokes, brushed along the master centre lines (world placement + timing) */
  markStroke(id: string, place: { x: number; y: number; k: number }, t0: number, dur: number): void;
}

export const FPS = TL.fps;
export const FRAMES = TL.frames;

// ------------------------------------------------------------------ geometry helpers

const rot = (x: number, y: number, a: number): P => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];

/** Catmull-Rom through control points, n samples per span */
export function spline(cp: P[], n = 10): P[] {
  const out: P[] = [];
  for (let i = 0; i < cp.length - 1; i++) {
    const p0 = cp[Math.max(0, i - 1)], p1 = cp[i], p2 = cp[i + 1], p3 = cp[Math.min(cp.length - 1, i + 2)];
    for (let k = 0; k < n; k++) {
      const t = k / n, t2 = t * t, t3 = t2 * t;
      const f = (a: number, b: number, c: number, d: number) => 0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      out.push([f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  out.push(cp[cp.length - 1]);
  return out;
}

/** a granite boulder: rounded, loaf-like (superellipse), sitting flat on its base, each one its own shape */
export interface Boulder { cx: number; cy: number; rx: number; ry: number; rot: number; seed: number }
export function boulderOutline(b: Boulder, n = 96): { pts: P[]; ang: number[] } {
  const R = rng(b.seed * 13 + 1);
  const pts: P[] = [], ang: number[] = [];
  const p = R.range(1.9, 2.5);
  const skew = R.range(-0.18, 0.18), crown = R.range(-0.25, 0.25), flatTop = R.range(0, 0.3);
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const c = Math.cos(a), s = Math.sin(a);
    const r = Math.pow(Math.pow(Math.abs(c), p) + Math.pow(Math.abs(s), p), -1 / p);
    const wob = 1 + 0.11 * (fbm1(i / n * 4 + b.seed * 3.1, b.seed, 2) - 0.5) * 2 + 0.035 * (fbm1(i / n * 22, b.seed + 5, 2) - 0.5) * 2;
    let x = b.rx * r * c * wob, y = b.ry * r * s * wob;
    if (y > 0.5 * b.ry) y = 0.5 * b.ry + (y - 0.5 * b.ry) * 0.4; // settles on its base
    if (y < 0) {
      const v = -y / b.ry;
      x = x * (1 - 0.12 * v) + crown * b.rx * v * v; // the crown leans
      y *= 1 - flatTop * v * v;
    }
    x += skew * y;
    const [rx, ry] = rot(x, y, b.rot);
    pts.push([b.cx + rx, b.cy + ry]);
    ang.push(a);
  }
  return { pts, ang };
}
/** an irregular blob polygon (a puddle of wash) */
export function blob(c: Ellipse, seed: number, amp = 0.16, n = 48): P[] {
  const out: P[] = [];
  const cr = Math.cos(c.rot ?? 0), sr = Math.sin(c.rot ?? 0);
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const r = 1 + amp * (fbm1(i / n * 5 + seed, seed, 3) - 0.5) * 2;
    const x = c.rx * r * Math.cos(a), y = c.ry * r * Math.sin(a);
    out.push([c.x + x * cr - y * sr, c.y + x * sr + y * cr]);
  }
  return out;
}
/** sub-arc of a closed outline between angles a0 -> a1 (radians, can run either way and wrap) */
function arcOf(o: { pts: P[] }, a0: number, a1: number): P[] {
  const n = o.pts.length, out: P[] = [];
  const i0 = Math.round((a0 / (Math.PI * 2)) * n), i1 = Math.round((a1 / (Math.PI * 2)) * n);
  const step = i1 >= i0 ? 1 : -1;
  for (let i = i0; step > 0 ? i <= i1 : i >= i1; i += step) out.push(o.pts[((i % n) + n) % n]);
  return out;
}
const toward = (pts: P[], c: P, f: number): P[] => pts.map(([x, y]) => [c[0] + (x - c[0]) * f, c[1] + (y - c[1]) * f]);

// ------------------------------------------------------------------ motifs

export interface Tone { ink: number; lw: number; cun: number }

/**
 * One boulder, built the way an ink painter builds a rock: outline (gou), texture strokes (cun), dry rubbing (ca),
 * a wash laid from the shadow side that leaves the lit crown as paper (ran), then a few dots (dian).
 */
export function paintBoulder(e: Emitter, b: Boulder, tone: Tone, t0: number, opts: { moss?: number; lost?: number } = {}) {
  const R = rng(b.seed * 7 + 3);
  const o = boulderOutline(b);
  e.knock(o.pts, 1.2);
  const sh: P = [b.cx + b.rx * 0.55, b.cy + b.ry * 0.5], lit: P = [b.cx - b.rx * 0.55, b.cy - b.ry * 0.75];
  // outline: a firm stroke round the shadow side and base, a lighter, broken one over the crown; the lit left edge is lost
  const st = R.range(-0.2, 0.15);
  const lost = opts.lost ?? R.range(0.05, 0.2);
  e.stroke(arcOf(o, Math.PI * (1.0 - lost) + st, -Math.PI * 0.18 + st), { w: tone.lw * 1.25, ink: 0.92 * tone.ink, dry: 0.45, t0, dur: 15, seed: b.seed + 2, rough: tone.lw * 0.3, taper: [0.06, 0.3], sound: 0.6 });
  e.stroke(arcOf(o, -Math.PI * 0.12 + st, -Math.PI * R.range(0.55, 0.8)), { w: tone.lw * 0.7, ink: 0.62 * tone.ink, dry: 0.7, t0: t0 + 12, dur: 8, seed: b.seed + 3, taper: [0.1, 0.5], sound: 0.25 });
  if (R() < 0.6) e.stroke(arcOf(o, -Math.PI * R.range(0.82, 0.9), -Math.PI * R.range(0.95, 1.05)), { w: tone.lw * 0.5, ink: 0.5 * tone.ink, dry: 0.8, t0: t0 + 18, dur: 4, seed: b.seed + 4, taper: [0.2, 0.6] });
  // texture: arcs that follow the rounded form, gathered on the shadow side
  const nc = Math.round(tone.cun * (0.8 + b.rx / 80));
  for (let k = 0; k < nc; k++) {
    const a = R.range(-0.35, 1.75);
    const span = R.range(0.3, 0.8);
    const f = R.range(0.5, 0.92);
    const arc = toward(arcOf(o, a, a + span), [b.cx - b.rx * 0.35, b.cy - b.ry * 0.45], f);
    e.stroke(arc, { w: tone.lw * R.range(0.45, 0.85), ink: R.range(0.5, 0.9) * tone.ink, dry: 0.7, t0: t0 + 16 + k * 1.1, dur: 5, seed: b.seed + 10 + k, taper: [0.12, 0.6] });
  }
  // dry rubbing: pale, nearly dry strokes that grey the shadow side without a smooth gradient
  const nr = Math.round(4 + b.rx / 25);
  for (let k = 0; k < nr; k++) {
    const a = R.range(-0.1, 1.5);
    const arc = toward(arcOf(o, a, a + R.range(0.5, 1.1)), sh, R.range(0.25, 0.85));
    e.stroke(arc, { layer: "wash", w: tone.lw * R.range(1.8, 3.4), ink: 0.5 * tone.ink, dry: 0.88, t0: t0 + 22 + k, dur: 6, seed: b.seed + 70 + k, taper: [0.2, 0.4] });
  }
  // wash: laid from the shadow side, fading out before the lit crown
  e.wash(o.pts, { ink: 0.13 * tone.ink, t0: t0 + 24, dur: 18, seed: b.seed, origin: sh, blur: 1.2, edge: 0.2 * tone.ink, passes: 3, fade: [[b.cx + b.rx * 0.2, b.cy + b.ry * 0.1], lit], sound: 0.3 });
  e.shade(o.pts, blob({ x: b.cx + b.rx * 0.62, y: b.cy + b.ry * 0.6, rx: b.rx * 0.85, ry: b.ry * 0.62, rot: b.rot + 0.35 }, b.seed + 1, 0.25), { ink: 0.18 * tone.ink, t0: t0 + 30, dur: 16, seed: b.seed + 1, origin: sh, blur: 7, edge: 0.12 });
  // granite splits: a fine fracture on some rocks
  if (R() < 0.4 && b.rx > 60) {
    const x = b.cx + R.range(-0.1, 0.4) * b.rx;
    const top = b.cy - b.ry * R.range(0.6, 0.8);
    e.stroke(spline([[x, top], [x + R.range(-6, 6), top + b.ry * 0.5], [x + R.range(-10, 10), top + b.ry * R.range(0.9, 1.3)]], 8), { w: tone.lw * 0.45, ink: 0.75 * tone.ink, dry: 0.6, t0: t0 + 26, dur: 6, seed: b.seed + 40, taper: [0.1, 0.6] });
  }
  // moss dots: a small cluster in one crevice, not a row
  const nm = opts.moss ?? (R() < 0.5 ? 0 : 3);
  if (nm) {
    const a = -Math.PI * R.range(0.05, 0.35);
    const p = o.pts[Math.round(((a + Math.PI * 2) / (Math.PI * 2)) * o.pts.length) % o.pts.length];
    for (let k = 0; k < nm; k++) {
      const sz = tone.lw * R.range(0.55, 1.15);
      e.dab({ x: p[0] + R.range(-10, 6), y: p[1] + R.range(-3, 8), rx: sz, ry: sz * R.range(0.55, 0.8), rot: R.range(-0.5, 0.5) }, { layer: "line", ink: R.range(0.7, 1) * tone.ink, t0: t0 + 34 + k * 2, dur: 4, seed: b.seed + 60 + k });
    }
  }
  return o;
}

/** a reflection: pale vertical dry strokes hanging from the waterline under the rock (the water breaks them later) */
export function reflectBoulder(e: Emitter, b: Boulder, waterY: number, tone: Tone, t0: number) {
  const R = rng(b.seed + 900);
  const n = Math.round(b.rx / 22);
  for (let i = 0; i < n; i++) {
    const u = (i + 0.5) / n;
    const x = b.cx - b.rx * 0.9 + u * b.rx * 1.8 + R.range(-6, 6);
    const L = b.ry * (0.5 + 0.9 * Math.sin(u * Math.PI)) * R.range(0.6, 1.1);
    const dark = u > 0.45 ? 1 : 0.6; // the shadow side reflects darker
    e.stroke([[x, waterY + R.range(2, 8)], [x + R.range(-2, 2), waterY + L * 0.5], [x + R.range(-3, 3), waterY + L]], {
      layer: "wash", w: R.range(24, 38), ink: 0.12 * tone.ink * dark, dry: 0.5, t0: t0 + i * 0.8, dur: 6, seed: b.seed + 910 + i, taper: [0.05, 0.6],
    });
  }
}

/** palmyra (toddy) palm: a tall dry-brushed trunk, a skirt of dead fronds, a round head of stiff fan leaves */
export function palm(e: Emitter, x: number, y: number, h: number, lean: number, s: number, t0: number, seed: number, tone: Tone) {
  const R = rng(seed);
  const trunk: P[] = [];
  for (let i = 0; i <= 24; i++) {
    const u = i / 24;
    trunk.push([x + lean * h * Math.pow(u, 1.4) + (fbm1(u * 3, seed) - 0.5) * 6 * s, y - h * u]);
  }
  e.stroke(trunk, { w: 9 * s, ink: 0.8 * tone.ink, dry: 0.75, t0, dur: 16, seed, taper: [0.02, 0.1], rough: 1.5 * s, sound: 0.7 });
  // leaf-base scars up the trunk
  for (let i = 4; i < 23; i += 2) {
    const [px, py] = trunk[i];
    e.stroke([[px - 4.5 * s, py + 1.5], [px + 4.5 * s, py - 1.5]], { w: 1.4 * s, ink: 0.55 * tone.ink, dry: 0.5, t0: t0 + 6 + i * 0.4, dur: 2, seed: seed + i });
  }
  const [cx, cy] = trunk[24];
  // skirt of hanging dead fronds
  for (let k = 0; k < 9; k++) {
    const a = Math.PI / 2 + R.range(-0.7, 0.7);
    const L = R.range(22, 40) * s;
    const ox = R.range(-10, 10) * s;
    e.stroke(spline([[cx + ox, cy + 2 * s], [cx + ox + Math.cos(a) * L * 0.5, cy + 6 * s + Math.sin(a) * L * 0.5], [cx + ox + Math.cos(a) * L * 0.8, cy + 6 * s + Math.sin(a) * L]], 5), { layer: k % 2 ? "wash" : "line", w: 3.6 * s, ink: (k % 2 ? 0.7 : 0.6) * tone.ink, dry: 0.7, t0: t0 + 14 + k, dur: 4, seed: seed + 30 + k, taper: [0.1, 0.5] });
  }
  // fan leaves: a petiole, then a half-round fan of stiff segments over a pale wash of the blade
  const nl = 8;
  for (let l = 0; l < nl; l++) {
    const th = -Math.PI / 2 + (l / (nl - 1) - 0.5) * Math.PI * 1.7 + R.range(-0.12, 0.12);
    const L1 = R.range(16, 34) * s;
    const ex = cx + Math.cos(th) * L1, ey = cy + Math.sin(th) * L1 * 0.85 + Math.abs(Math.cos(th)) * 6 * s;
    const tl = t0 + 18 + l * 2;
    e.stroke(spline([[cx, cy + 2 * s], [cx + Math.cos(th) * L1 * 0.5, cy + Math.sin(th) * L1 * 0.45], [ex, ey]], 4), { w: 2.6 * s, ink: 0.8 * tone.ink, dry: 0.25, t0: tl, dur: 3, seed: seed + 50 + l, taper: [0.05, 0.3] });
    const nf = 13, spread = R.range(2.3, 2.8);
    const Lf = R.range(26, 44) * s;
    const fan: P[] = [[ex, ey]];
    for (let f = 0; f < nf; f++) {
      const u = f / (nf - 1);
      const a = th + (u - 0.5) * spread + R.range(-0.04, 0.04);
      const L = Lf * (0.72 + 0.28 * Math.sin(u * Math.PI)) * R.range(0.9, 1.08);
      const sag = Math.max(0, Math.cos(a) * Math.cos(th)) * 4 * s + Math.abs(Math.cos(a)) * 5 * s;
      const tip: P = [ex + Math.cos(a) * L, ey + Math.sin(a) * L + sag];
      fan.push(tip);
      e.stroke(spline([[ex + Math.cos(a) * 4 * s, ey + Math.sin(a) * 4 * s], [ex + Math.cos(a) * L * 0.55, ey + Math.sin(a) * L * 0.55 + sag * 0.3], tip], 4), {
        w: 2.4 * s, ink: 0.85 * tone.ink, dry: 0.35, t0: tl + 2 + f * 0.25, dur: 3, seed: seed + 100 + l * 13 + f, taper: [0.06, 0.7],
      });
    }
    e.wash(fan, { ink: R.range(0.35, 0.6) * tone.ink, t0: tl + 3, dur: 8, seed: seed + 300 + l, origin: [ex, ey], blur: 1.2, edge: 0.2, passes: 2 });
  }
  // the head's dark core
  e.dab({ x: cx, y: cy + 2 * s, rx: 17 * s, ry: 13 * s }, { layer: "line", ink: 0.85 * tone.ink, t0: t0 + 20, dur: 6, seed: seed + 9 });
}

/** a scrub bush in mi dots: a pale layer of dabs, then darker ones on top, a few twigs */
export function shrub(e: Emitter, cx: number, cy: number, rx: number, ry: number, n: number, t0: number, seed: number, tone: Tone) {
  const R = rng(seed);
  for (let k = 0; k < 3; k++) {
    const x = cx + R.range(-0.6, 0.6) * rx;
    e.stroke(spline([[x, cy + ry * 0.9], [x + R.range(-6, 6), cy + ry * 0.2], [x + R.range(-12, 12), cy - ry * 0.4]], 5), { w: 1.4, ink: 0.7 * tone.ink, dry: 0.5, t0: t0 + k, dur: 4, seed: seed + k });
  }
  for (let i = 0; i < n; i++) {
    const dark = i > n * 0.55;
    const a = R() * Math.PI * 2, r = Math.sqrt(R());
    const x = cx + Math.cos(a) * r * rx, y = cy + Math.sin(a) * r * ry - (dark ? ry * 0.2 : 0);
    const sz = R.range(3.2, 6.5) * (tone.lw / 3);
    e.dab({ x, y, rx: sz, ry: sz * R.range(0.45, 0.7), rot: R.range(-0.35, 0.35) }, { layer: dark ? "line" : "wash", ink: (dark ? 0.75 : 0.32) * tone.ink, t0: t0 + 4 + i * 0.35, dur: 5, seed: seed + 20 + i });
  }
}

/** ripple lines on open water: a pressure-shaped mark that swells and thins, a little wavy */
export function ripple(e: Emitter, x0: number, x1: number, y: number, w: number, t0: number, seed: number, ink = 0.55) {
  const pts: P[] = [];
  const n = Math.max(6, Math.round((x1 - x0) / 12));
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    pts.push([lerp(x0, x1, u), y + Math.sin(u * 6 + seed) * 1.4 + (fbm1(u * 3, seed) - 0.5) * 3]);
  }
  e.stroke(pts, { w, ink, dry: 0.6, t0, dur: Math.max(4, (x1 - x0) / 45), seed, taper: [0.3, 0.55], sound: 0.25 });
}
/** a cluster of two or three short ripple marks, staggered like a painter's "~ ~" */
export function rippleSet(e: Emitter, x: number, y: number, len: number, t0: number, seed: number, ink = 0.6) {
  const R = rng(seed);
  const n = 2 + (R() < 0.5 ? 1 : 0);
  for (let i = 0; i < n; i++) {
    const L = len * R.range(0.45, 1);
    const xs = x + R.range(-0.35, 0.35) * len + i * len * 0.18;
    ripple(e, xs, xs + L, y + i * R.range(7, 12), R.range(2.2, 3.6), t0 + i * 2, seed + i * 7, ink * R.range(0.7, 1));
  }
}

/**
 * Chhatri: the small domed pavilion of the Deccan (plinth, four slender pillars, a deep eave, a drum and an onion
 * dome with a finial). The room under the eave is washed dark around the lantern, so the light is the paper.
 */
export function chhatri(e: Emitter, cx: number, by: number, s: number, T: { build: number; light: number; lantern: number }, tone: Tone) {
  const t0 = T.build;
  const W2 = 62 * s, EAVE = 72 * s, PH = 68 * s;
  // plinth and steps
  e.wash([[cx - W2 - 8 * s, by], [cx + W2 + 8 * s, by], [cx + W2 + 14 * s, by + 18 * s], [cx - W2 - 14 * s, by + 18 * s]], { ink: 0.12 * tone.ink, t0, dur: 12, seed: 501, blur: 1, edge: 0.25 });
  e.stroke([[cx - W2 - 8 * s, by], [cx + W2 + 8 * s, by]], { w: 3.2 * s, ink: 0.9, dry: 0.35, t0, dur: 6, seed: 502, sound: 0.5 });
  e.stroke([[cx - W2 - 14 * s, by + 18 * s], [cx + W2 + 14 * s, by + 18 * s]], { w: 2.6 * s, ink: 0.85, dry: 0.5, t0: t0 + 4, dur: 6, seed: 503 });
  e.stroke([[cx - W2 - 8 * s, by], [cx - W2 - 14 * s, by + 18 * s]], { w: 2 * s, ink: 0.8, dry: 0.3, t0: t0 + 6, dur: 2, seed: 504 });
  e.stroke([[cx + W2 + 8 * s, by], [cx + W2 + 14 * s, by + 18 * s]], { w: 2 * s, ink: 0.8, dry: 0.3, t0: t0 + 6, dur: 2, seed: 505 });
  // the room: dark wash, then the lantern's light taken back out of it (the light is the paper)
  const lx = cx + 6 * s, ly = by - PH + 30 * s;
  e.wash([[cx - W2, by - PH + 4 * s], [cx + W2, by - PH + 4 * s], [cx + W2, by - 1], [cx - W2, by - 1]], { ink: 0.72 * tone.ink, t0: T.light - 18, dur: 16, seed: 506, origin: [cx - W2, by - PH], blur: 1.5, edge: 0.3, passes: 3, sound: 0.5 });
  e.knockEllipse({ x: lx, y: ly + 12 * s, rx: 40 * s, ry: 34 * s }, 11 * s, ["wash"]);
  // pillars: outer pair firm, inner pair fainter
  for (const [dx, k] of [[-W2, 1], [W2, 1], [-W2 * 0.36, 0.55], [W2 * 0.36, 0.55]] as const) {
    e.stroke([[cx + dx, by - PH], [cx + dx + 0.6, by]], { w: (k === 1 ? 3 : 2.2) * s, ink: 0.85 * k + 0.1, dry: 0.3, t0: t0 + 8 + (k === 1 ? 0 : 4), dur: 6, seed: 510 + Math.round(dx), taper: [0.08, 0.1] });
  }
  // eave (chhajja): a deep slab, ends drooping
  const eave = spline([[cx - EAVE, by - PH + 5 * s], [cx - EAVE * 0.6, by - PH - 1 * s], [cx, by - PH - 2 * s], [cx + EAVE * 0.6, by - PH - 1 * s], [cx + EAVE, by - PH + 5 * s]], 6);
  e.stroke(eave, { w: 4.2 * s, ink: 0.92, dry: 0.3, t0: t0 + 14, dur: 9, seed: 520, sound: 0.6 });
  e.stroke([[cx - W2 + 2 * s, by - PH - 9 * s], [cx + W2 - 2 * s, by - PH - 9 * s]], { w: 2.2 * s, ink: 0.8, dry: 0.5, t0: t0 + 20, dur: 6, seed: 521 });
  // drum and onion dome, each half brushed from the finial down
  const db = by - PH - 14 * s;
  e.stroke([[cx - 40 * s, db], [cx + 40 * s, db]], { w: 2.4 * s, ink: 0.85, dry: 0.4, t0: t0 + 24, dur: 5, seed: 522 });
  const half = (sg: number): P[] => spline([[cx, db - 54 * s], [cx + sg * 18 * s, db - 50 * s], [cx + sg * 38 * s, db - 36 * s], [cx + sg * 47 * s, db - 17 * s], [cx + sg * 40 * s, db - 2 * s]], 7);
  const domePoly: P[] = [...half(-1).reverse(), ...half(1), [cx + 38 * s, db], [cx - 38 * s, db]];
  e.wash(domePoly, { ink: 0.1 * tone.ink, t0: t0 + 26, dur: 14, seed: 523, origin: [cx - 30 * s, db - 50 * s], blur: 1.5, edge: 0.2 });
  e.shade(domePoly, blob({ x: cx + 30 * s, y: db - 18 * s, rx: 26 * s, ry: 34 * s }, 524), { ink: 0.24 * tone.ink, t0: t0 + 30, dur: 14, seed: 524, blur: 3 });
  e.stroke(half(-1), { w: 3 * s, ink: 0.88, dry: 0.35, t0: t0 + 27, dur: 8, seed: 525, sound: 0.5 });
  e.stroke(half(1), { w: 3.4 * s, ink: 0.9, dry: 0.3, t0: t0 + 30, dur: 8, seed: 526 });
  // finial
  e.stroke([[cx, db - 54 * s], [cx, db - 74 * s]], { w: 1.8 * s, ink: 0.9, dry: 0.2, t0: t0 + 36, dur: 3, seed: 527 });
  e.dab({ x: cx, y: db - 66 * s, rx: 4.2 * s, ry: 2.6 * s }, { layer: "line", ink: 0.95, t0: t0 + 38, dur: 3, seed: 528 });
  e.dab({ x: cx, y: db - 77 * s, rx: 2.2 * s, ry: 2.6 * s }, { layer: "line", ink: 0.95, t0: t0 + 39, dur: 3, seed: 529 });
  // the gathering: seated figures turned to the light, one standing at the steps
  const seats: [number, number, number][] = [[-44, 0, 0.9], [-28, 2, 1], [-10, 0, 0.95], [22, 1, 1], [38, 0, 0.9], [50, 2, 0.85]];
  seats.forEach(([dx, dy, k], i) => {
    const fx = cx + dx * s, fy = by - 2 * s + dy * 0.5;
    const tf = T.light + 4 + i * 2.2;
    e.dab({ x: fx, y: fy - 8 * s * k, rx: 5 * s * k, ry: 8.5 * s * k, rot: (dx < 6 ? 0.12 : -0.12) }, { layer: "wash", ink: 0.55, t0: tf, dur: 5, seed: 530 + i });
    e.dab({ x: fx + (dx < 6 ? 1 : -1) * s, y: fy - 19.5 * s * k, rx: 3.3 * s * k, ry: 3.6 * s * k }, { layer: "line", ink: 0.92, t0: tf + 2, dur: 3, seed: 540 + i, sound: 0.15 });
  });
  e.dab({ x: cx - W2 - 24 * s, y: by + 4 * s, rx: 4.2 * s, ry: 12 * s, rot: 0.05 }, { layer: "wash", ink: 0.55, t0: T.light + 18, dur: 5, seed: 550 });
  e.dab({ x: cx - W2 - 24.5 * s, y: by - 11.5 * s, rx: 3.2 * s, ry: 3.6 * s }, { layer: "line", ink: 0.92, t0: T.light + 20, dur: 3, seed: 551 });
  // the lantern: a cord, then one round dab of blue
  e.stroke([[lx, by - PH], [lx, ly - 7 * s]], { w: 1.1 * s, ink: 0.8, dry: 0.1, t0: T.lantern - 8, dur: 5, seed: 560 });
  e.dab({ x: lx, y: ly, rx: 6.6 * s, ry: 6.6 * s }, { layer: "blue", ink: 1, t0: T.lantern, dur: 7, seed: 561, sound: 1 });
  return { lantern: { x: lx, y: ly, r: 6.6 * s } };
}

/** low granite hills on the horizon: one pale range with a bumpy crest, dissolving into mist below */
export function farRidge(e: Emitter, x0: number, x1: number, y: number, t0: number, seed: number, tone: Tone, dur = 50, depth = 140) {
  const R = rng(seed);
  const crest: P[] = [];
  const bumps: { x: number; w: number; h: number }[] = [];
  for (let x = x0; x < x1; ) {
    const w = R.range(60, 190);
    bumps.push({ x: x + w / 2, w, h: R.range(14, 60) * (w / 120) });
    x += w * R.range(0.55, 0.9);
  }
  for (let x = x0; x <= x1; x += 6) {
    let h = 0;
    for (const b of bumps) {
      const u = (x - b.x) / (b.w / 2);
      if (Math.abs(u) < 1) h = Math.max(h, b.h * Math.sqrt(1 - u * u));
    }
    crest.push([x, y - h + (fbm1(x / 30, seed) - 0.5) * 3]);
  }
  const poly: P[] = [...crest, [x1, y + depth], [x0, y + depth]];
  e.wash(poly, { ink: 0.2 * tone.ink, t0, dur, seed, origin: [x0, y], blur: 2, edge: 0.3 * tone.ink, passes: 3, fade: [[0, y - 20], [0, y + depth]], sound: 0.5 });
  // the crest, brushed in a few dry pieces
  let i = 0;
  while (i < crest.length - 8) {
    const n = Math.round(R.range(14, 40));
    const seg = crest.slice(i, Math.min(crest.length, i + n));
    if (R() < 0.7) e.stroke(seg, { w: tone.lw * 0.7, ink: 0.45 * tone.ink, dry: 0.75, t0: t0 + (i / crest.length) * dur, dur: 8, seed: seed + i, taper: [0.15, 0.4] });
    i += n + Math.round(R.range(2, 10));
  }
}

// ------------------------------------------------------------------ the two compositions

export interface Layout {
  W: number;
  H: number;
  /** camera position in world px at film progress u (0..1) */
  cam: (u: number) => P;
  /** the PhE lockup, world placement (the end card's frame placement + the camera's end) */
  logo: { x: number; y: number; k: number };
  lantern: { x: number; y: number; r: number };
}

/** world sizes (px) of the two scrolls */
export const WORLD = { "9x16": { W: 1080, H: 4030, camEnd: 2110, camStart: 0 }, "16x9": { W: 5240, H: 1080, camEnd: 900, camStart: 3300 } } as const;

/** shared timing */
export const T = TL;

/** camera progress: monotone cubic through the timeline's keys */
export function camU(f: number): number {
  const K = TL.cam as [number, number][];
  if (f <= K[0][0]) return K[0][1];
  if (f >= K[K.length - 1][0]) return K[K.length - 1][1];
  const n = K.length;
  const d: number[] = [];
  for (let i = 0; i < n - 1; i++) d.push((K[i + 1][1] - K[i][1]) / (K[i + 1][0] - K[i][0]));
  const m: number[] = [0];
  for (let i = 1; i < n - 1; i++) m.push(d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2);
  m.push(0);
  // Fritsch-Carlson limiter
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
  }
  let i = 0;
  while (f > K[i + 1][0]) i++;
  const h = K[i + 1][0] - K[i][0], t = (f - K[i][0]) / h;
  const h00 = 2 * t ** 3 - 3 * t ** 2 + 1, h10 = t ** 3 - 2 * t ** 2 + t, h01 = -2 * t ** 3 + 3 * t ** 2, h11 = t ** 3 - t ** 2;
  return h00 * K[i][1] + h10 * h * m[i] + h01 * K[i + 1][1] + h11 * h * m[i + 1];
}

const FAR: Tone = { ink: 0.5, lw: 3.4, cun: 2 };
const MID: Tone = { ink: 0.85, lw: 6.2, cun: 6 };
const NEAR: Tone = { ink: 1.0, lw: 7.6, cun: 7 };

/** PhE strokes, timed like the brand's draw (DRAW_DROP_STING proportions) across T.mark */
export const MARK_STROKES: [string, number, number][] = (() => {
  const S: Record<string, [number, number]> = { P: [0.0, 0.5], "h-stem": [0.2, 0.46], "h-arch": [0.38, 0.68], "E-top": [0.46, 0.7], "E-bowl": [0.52, 0.9] };
  const [m0, m1] = TL.mark, k = (m1 - m0) / 0.9;
  return Object.entries(S).map(([id, [a, b]]) => [id, m0 + a * k, (b - a) * k]);
})();

/**
 * 9:16 hanging scroll, read top to bottom: sky, horizon hills, the tors, the lake, the near shore with the chhatri,
 * then empty paper for the mark. World 1080 x 4340; the camera descends 2420 px.
 */
/** an emitter that places a group painted in its own coordinates: uniform scale s, then offset (ox, oy) */
export function placed(e: Emitter, ox: number, oy: number, s: number): Emitter {
  const p = ([x, y]: P): P => [ox + x * s, oy + y * s];
  const ps = (a: P[]) => a.map(p);
  const el = (q: Ellipse): Ellipse => ({ ...q, x: ox + q.x * s, y: oy + q.y * s, rx: q.rx * s, ry: q.ry * s });
  return {
    stroke: (pts, o) => e.stroke(ps(pts), { ...o, w: o.w * s, rough: o.rough !== undefined ? o.rough * s : undefined }),
    wash: (poly, o) => e.wash(ps(poly), { ...o, origin: o.origin && p(o.origin), blur: (o.blur ?? 2) * s, fade: o.fade && [p(o.fade[0]), p(o.fade[1])] }),
    shade: (c, bl, o) => e.shade(ps(c), ps(bl), { ...o, origin: o.origin && p(o.origin), blur: (o.blur ?? 3) * s }),
    dab: (q, o) => e.dab(el(q), o),
    knock: (poly, soft, layers) => e.knock(ps(poly), soft, layers),
    knockEllipse: (q, soft, layers) => e.knockEllipse(el(q), soft * s, layers),
    mist: (x0, y0, x1, y1, st, dir) => e.mist(ox + x0 * s, oy + y0 * s, ox + x1 * s, oy + y1 * s, st, dir),
    ripples: (x0, y0, x1, y1, seed) => e.ripples(ox + x0 * s, oy + y0 * s, ox + x1 * s, oy + y1 * s, seed),
    markStroke: (id, pl, t0, dur) => e.markStroke(id, pl, t0, dur),
  };
}

/** the sky: a pale wash laid around the moon, which is left as paper (hong yun tuo yue) */
function moonSky(e: Emitter, x0: number, x1: number, y1: number, moon: Ellipse, t0: number) {
  e.wash([[x0, -20], [x1, -20], [x1, y1], [x0, y1]], { ink: 0.13, t0, dur: 40, seed: 101, origin: [moon.x, moon.y], blur: 6, edge: 0, passes: 3, fade: [[0, moon.y - moon.ry * 0.5], [0, y1]], sound: 0.6 });
  // the moon is the paper itself: a clean disc, its edge only softened by the wet wash around it
  e.knockEllipse(moon, 1.5, ["wash"]);
}

/** far tors (pale, misty), local coordinates of the 9:16 scroll */
function farTors(e: Emitter) {
  const far: Boulder[] = [
    { cx: 860, cy: 1010, rx: 95, ry: 62, rot: 0.05, seed: 201 },
    { cx: 760, cy: 1050, rx: 80, ry: 52, rot: -0.1, seed: 202 },
    { cx: 960, cy: 1060, rx: 110, ry: 60, rot: 0.03, seed: 203 },
    { cx: 850, cy: 965, rx: 55, ry: 40, rot: 0.2, seed: 204 },
  ];
  far.forEach((b, i) => paintBoulder(e, b, FAR, T.farTors + i * 6));
  e.mist(640, 1020, 1120, 1130, 0.95, "down");
}

/** the main tors, palms, the far shore and the reflections; local coordinates, waterline at y = 1712 */
export const WY = 1712;
function torsGroup(e: Emitter) {
  // a jumble of granite with a balancing rock on its crown (painted back to front)
  const back: Boulder[] = [
    { cx: 430, cy: 1290, rx: 165, ry: 140, rot: 0.08, seed: 321 },
    { cx: 150, cy: 1320, rx: 150, ry: 128, rot: -0.1, seed: 322 },
  ];
  back.forEach((b, i) => paintBoulder(e, b, { ...MID, ink: 0.7 }, T.tors + i * 10));
  const crown: Boulder[] = [
    { cx: 300, cy: 1150, rx: 118, ry: 96, rot: 0.15, seed: 323 },
    { cx: 266, cy: 1024, rx: 96, ry: 66, rot: -0.3, seed: 324 },
  ];
  crown.forEach((b, i) => paintBoulder(e, b, MID, T.tors + 22 + i * 12, { moss: i === 1 ? 3 : undefined, lost: 0.2 }));
  palm(e, 770, 1640, 440, 0.07, 1.1, T.palms, 401, MID);
  palm(e, 880, 1660, 330, -0.05, 0.95, T.palms + 14, 402, MID);
  palm(e, 1010, 1170, 190, 0.03, 0.62, T.palms + 24, 403, FAR);
  const front: Boulder[] = [
    { cx: 470, cy: 1540, rx: 200, ry: 135, rot: -0.05, seed: 325 },
    { cx: 110, cy: 1520, rx: 210, ry: 150, rot: 0.06, seed: 326 },
    { cx: 720, cy: 1600, rx: 150, ry: 92, rot: 0.04, seed: 327 },
    { cx: 300, cy: 1655, rx: 150, ry: 66, rot: -0.03, seed: 328 },
  ];
  front.forEach((b, i) => paintBoulder(e, b, MID, T.tors + 46 + i * 10));
  shrub(e, 880, 1668, 70, 22, 40, T.palms + 10, 410, MID);
  shrub(e, 120, 1675, 60, 20, 30, T.palms + 20, 411, MID);
  shrub(e, 1000, 1680, 60, 18, 30, T.palms + 30, 412, MID);
  e.mist(-40, 1640, 1120, 1720, 0.7, "down");
  ripple(e, -10, 300, WY + 2, 3.4, T.shore, 602, 0.8);
  ripple(e, 250, 640, WY + 6, 2.4, T.shore + 6, 603, 0.6);
  ripple(e, 700, 1090, WY + 1, 3, T.shore + 12, 604, 0.75);
  for (const [gx, n] of [[120, 7], [560, 5], [880, 6]] as const) reeds(e, gx, WY + 2, n, T.shore + 8, 610 + gx);
  front.forEach((b, i) => reflectBoulder(e, b, WY + 6, MID, T.lake + i * 4));
  e.ripples(-40, WY + 10, 1120, WY + 420, 620);
  e.mist(-40, WY + 150, 1120, WY + 400, 0.95, "down");
}

/** the near shore: an outcrop of dark boulders carrying the chhatri (local coordinates, plinth at y = 2530) */
function nearShore(e: Emitter) {
  const out: Boulder[] = [
    { cx: 900, cy: 2620, rx: 170, ry: 115, rot: 0.04, seed: 701 },
    { cx: 600, cy: 2645, rx: 150, ry: 92, rot: -0.05, seed: 702 },
    { cx: 1060, cy: 2680, rx: 140, ry: 105, rot: 0.1, seed: 703 },
    { cx: 770, cy: 2700, rx: 200, ry: 86, rot: 0.0, seed: 704 },
    { cx: 470, cy: 2725, rx: 110, ry: 56, rot: 0.06, seed: 705 },
  ];
  palm(e, 1000, 2550, 300, 0.05, 0.95, T.outcrop - 6, 404, NEAR);
  out.forEach((b, i) => paintBoulder(e, b, NEAR, T.outcrop + i * 6));
  shrub(e, 1010, 2552, 70, 24, 34, T.outcrop + 30, 420, NEAR);
  shrub(e, 520, 2598, 46, 16, 22, T.outcrop + 34, 421, NEAR);
  rippleSet(e, 330, 2700, 120, T.outcrop + 20, 690, 0.55);
  rippleSet(e, 150, 2650, 90, T.outcrop + 26, 691, 0.5);
  const c = chhatri(e, 770, 2530, 1.85, { build: T.chhatri, light: T.light, lantern: T.lantern }, NEAR);
  e.mist(360, 2710, 1120, 2780, 0.9, "down");
  return c.lantern;
}

/**
 * 9:16 hanging scroll, read top to bottom: the moon, horizon hills, the tors, the lake, the near shore with the
 * chhatri, then empty paper for the mark. The camera descends WORLD.camEnd px.
 */
export function buildVertical(e: Emitter, logoFrame: { x: number; y: number; k: number }): Layout {
  const { W, H, camEnd: CAM_END } = WORLD["9x16"];
  moonSky(e, -20, 1100, 700, { x: 700, y: 330, rx: 104, ry: 104 }, T.sky);
  farRidge(e, -40, 1120, 720, T.ridge, 11, FAR, 40);
  e.mist(-40, 690, 1120, 860, 0.9, "down");
  farTors(e);
  torsGroup(e);
  // open water: left as paper, with a few ripple marks and a coracle
  const R = rng(640);
  const marks: [number, number, number][] = [[140, WY + 70, 120], [620, WY + 120, 150], [380, WY + 230, 110], [860, WY + 300, 130], [90, WY + 420, 160], [560, WY + 520, 140], [250, WY + 640, 170]];
  marks.forEach(([x, y, len], i) => rippleSet(e, x + R.range(-20, 20), y, len, T.lake + 8 + i * 6, 650 + i * 11, 0.5));
  coracle(e, 330, WY + 330, 1.6, T.lake + 30, MID);
  const lantern = nearShore(e);
  // the colophon: the PhE strokes, brushed
  const logo = { x: logoFrame.x, y: logoFrame.y + CAM_END, k: logoFrame.k };
  for (const [id, t0, dur] of MARK_STROKES) e.markStroke(id, logo, t0, dur);
  return { W, H, cam: (u) => [0, u * CAM_END], logo, lantern };
}

/**
 * 16:9 handscroll, unrolled right to left: the moon and the tors at the right end, open water, the near shore with
 * the chhatri, then empty paper at the left end for the colophon. The camera pans left from WORLD.camStart.
 */
export function buildWide(e: Emitter, logoFrame: { x: number; y: number; k: number }): Layout {
  const { W, H, camEnd: CAM_END, camStart: CAM_START } = WORLD["16x9"];
  moonSky(e, 2340, 5220, 440, { x: 4330, y: 175, rx: 88, ry: 88 }, T.sky);
  e.mist(2240, -40, 3100, 480, 1, "left");
  farRidge(e, 2200, 5240, 500, T.ridge, 12, FAR, 40, 110);
  e.mist(2200, 470, 5240, 610, 0.9, "down");
  e.mist(2200, 380, 2800, 620, 1, "left");
  farTors(placed(e, 4300, -60, 0.6));
  const ts = 0.8, tox = 3620, toy = 840 - WY * ts;
  torsGroup(placed(e, tox, toy, ts));
  // the far shore of the open water: a low pale bank and a few distant rocks
  farRidge(e, 2400, 3680, 640, T.shore, 13, { ...FAR, ink: 0.4 }, 30, 40);
  e.mist(2400, 620, 3680, 690, 0.95, "down");
  e.mist(2400, 560, 2900, 700, 1, "left");
  const R = rng(641);
  const marks: [number, number, number][] = [[3500, 700, 110], [3150, 760, 140], [2850, 690, 90], [3400, 900, 160], [2950, 980, 130], [3650, 1010, 150], [2700, 860, 120]];
  marks.forEach(([x, y, len], i) => rippleSet(e, x + R.range(-20, 20), y, len, T.lake + 8 + i * 6, 660 + i * 11, 0.5));
  coracle(e, 3160, 850, 1.5, T.lake + 30, MID);
  const ns = 0.9, nox = 2350 - 770 * ns, noy = 770 - 2530 * ns;
  const l = nearShore(placed(e, nox, noy, ns));
  const lantern = { x: nox + l.x * ns, y: noy + l.y * ns, r: l.r * ns };
  const logo = { x: logoFrame.x + CAM_END, y: logoFrame.y, k: logoFrame.k };
  for (const [id, t0, dur] of MARK_STROKES) e.markStroke(id, logo, t0, dur);
  return { W, H, cam: (u) => [CAM_START + (CAM_END - CAM_START) * u, 0], logo, lantern };
}

/** a coracle: the round basket boat of the Deccan rivers, one figure poling it */
function coracle(e: Emitter, x: number, y: number, s: number, t0: number, tone: Tone) {
  const rim: P[] = [];
  for (let i = 0; i <= 40; i++) {
    const a = Math.PI * (i / 40);
    rim.push([x - Math.cos(a) * 26 * s, y + Math.sin(a) * 9 * s]);
  }
  const top: P[] = [];
  for (let i = 0; i <= 40; i++) {
    const a = Math.PI * (i / 40);
    top.push([x - Math.cos(a) * 26 * s, y - Math.sin(a) * 6 * s]);
  }
  e.wash([...rim, ...top.slice().reverse()], { ink: 0.35 * tone.ink, t0: t0 + 2, dur: 8, seed: 801, blur: 1, edge: 0.3 });
  e.stroke(rim, { w: 3.2 * s, ink: 0.9, dry: 0.4, t0, dur: 6, seed: 802, sound: 0.4 });
  e.stroke(top.slice(4, 37), { w: 1.6 * s, ink: 0.6, dry: 0.6, t0: t0 + 4, dur: 4, seed: 803 });
  // the boatman and his pole
  e.dab({ x: x + 4 * s, y: y - 12 * s, rx: 4 * s, ry: 9 * s, rot: 0.15 }, { layer: "wash", ink: 0.6, t0: t0 + 6, dur: 4, seed: 804 });
  e.dab({ x: x + 6 * s, y: y - 24 * s, rx: 3 * s, ry: 3.3 * s }, { layer: "line", ink: 0.95, t0: t0 + 8, dur: 3, seed: 805 });
  e.stroke([[x + 22 * s, y - 34 * s], [x - 6 * s, y + 22 * s]], { w: 1.5 * s, ink: 0.85, dry: 0.3, t0: t0 + 9, dur: 4, seed: 806, taper: [0.05, 0.3] });
  rippleSet(e, x - 40 * s, y + 14 * s, 60 * s, t0 + 10, 807, 0.5);
}

/** a tuft of reeds at the water's edge */
function reeds(e: Emitter, x: number, y: number, n: number, t0: number, seed: number) {
  const R = rng(seed);
  for (let i = 0; i < n; i++) {
    const bx = x + R.range(-22, 22), h = R.range(18, 46), lean = R.range(-14, 14);
    e.stroke(spline([[bx, y], [bx + lean * 0.3, y - h * 0.5], [bx + lean, y - h]], 5), { w: 2.2, ink: R.range(0.5, 0.85), dry: 0.3, t0: t0 + i, dur: 3, seed: seed + i, taper: [0.05, 0.8] });
  }
}


export { clamp };

