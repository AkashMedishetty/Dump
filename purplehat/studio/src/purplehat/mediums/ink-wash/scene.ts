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
  shade(clip: P[], e: Ellipse, o: WashOpts): void;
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

/** a granite boulder: rounded, loaf-like (superellipse), sitting flat on its base */
export interface Boulder { cx: number; cy: number; rx: number; ry: number; rot: number; seed: number }
export function boulderOutline(b: Boulder, n = 96): { pts: P[]; ang: number[] } {
  const pts: P[] = [], ang: number[] = [];
  const p = 2.5;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const c = Math.cos(a), s = Math.sin(a);
    const r = Math.pow(Math.pow(Math.abs(c), p) + Math.pow(Math.abs(s), p), -1 / p);
    const wob = 1 + 0.07 * (fbm1(i / n * 7 + b.seed * 3.1, b.seed, 3) - 0.5) * 2;
    let x = b.rx * r * c * wob, y = b.ry * r * s * wob;
    if (y > 0.55 * b.ry) y = 0.55 * b.ry + (y - 0.55 * b.ry) * 0.45; // settles on its base
    if (y < 0) x *= 1 - 0.1 * (-y / b.ry); // a touch narrower at the crown
    const [rx, ry] = rot(x, y, b.rot);
    pts.push([b.cx + rx, b.cy + ry]);
    ang.push(a);
  }
  return { pts, ang };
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

/** one boulder painted the way an ink painter builds a rock: tone, shadow, contour, texture strokes, moss dots */
export function paintBoulder(e: Emitter, b: Boulder, tone: Tone, t0: number, opts: { reflect?: number; moss?: number } = {}) {
  const R = rng(b.seed * 7 + 3);
  const o = boulderOutline(b);
  e.knock(o.pts, 1.5);
  const tl: P = [b.cx - b.rx * 0.6, b.cy - b.ry * 0.7];
  // the body: a pale tone, then the shadow side (light comes from the upper left)
  e.wash(o.pts, { ink: 0.07 * tone.ink, t0, dur: 16, seed: b.seed, origin: tl, blur: 1.5, edge: 0.2 * tone.ink, passes: 3, sound: 0.3 });
  e.shade(o.pts, { x: b.cx + b.rx * 0.42, y: b.cy + b.ry * 0.38, rx: b.rx * 0.95, ry: b.ry * 0.8, rot: b.rot }, { ink: 0.34 * tone.ink, t0: t0 + 5, dur: 18, seed: b.seed + 1, origin: [b.cx + b.rx, b.cy + b.ry], blur: b.rx * 0.3 });
  // contour: one firm stroke round the shadow side and base, one light broken stroke over the crown
  const st = R.range(-0.25, 0.1);
  e.stroke(arcOf(o, Math.PI * 1.06 + st, -Math.PI * 0.2 + st), { w: tone.lw, ink: 0.9 * tone.ink, dry: 0.4, t0: t0 + 3, dur: 16, seed: b.seed + 2, rough: tone.lw * 0.25, sound: 0.6 });
  e.stroke(arcOf(o, -Math.PI * 0.32 + st * 0.5, -Math.PI * 0.86 + R.range(-0.08, 0.08)), { w: tone.lw * 0.55, ink: 0.7 * tone.ink, dry: 0.75, t0: t0 + 15, dur: 9, seed: b.seed + 3, sound: 0.3 });
  // texture (hemp-fibre cun): short arcs echoing the outline on the shadow side
  const nc = Math.round(tone.cun * (b.rx / 60));
  for (let k = 0; k < nc; k++) {
    const a = R.range(-0.15, 1.6) + Math.PI * 0.0;
    const span = R.range(0.25, 0.6);
    const f = R.range(0.52, 0.9);
    const arc = toward(arcOf(o, a, a + span), [b.cx - b.rx * 0.2, b.cy - b.ry * 0.25], f);
    e.stroke(arc, { w: tone.lw * R.range(0.28, 0.45), ink: 0.75 * tone.ink, dry: 0.85, t0: t0 + 20 + k * 1.3, dur: 6, seed: b.seed + 10 + k, taper: [0.2, 0.5] });
  }
  // granite splits: one fine fracture on some rocks
  if (R() < 0.45 && b.rx > 50) {
    const x = b.cx + R.range(-0.2, 0.35) * b.rx;
    const top = b.cy - b.ry * R.range(0.65, 0.85);
    e.stroke(spline([[x, top], [x + R.range(-6, 6), top + b.ry * 0.5], [x + R.range(-10, 10), top + b.ry * R.range(0.9, 1.3)]], 8), { w: tone.lw * 0.35, ink: 0.7 * tone.ink, dry: 0.7, t0: t0 + 24, dur: 6, seed: b.seed + 40 });
  }
  // moss dots (dian tai) along the crown
  const nm = opts.moss ?? Math.round(R.range(1, 4));
  for (let k = 0; k < nm; k++) {
    const a = -Math.PI * R.range(0.3, 0.75);
    const p = o.pts[Math.round(((a + Math.PI * 2) / (Math.PI * 2)) * o.pts.length) % o.pts.length];
    e.dab({ x: p[0] + R.range(-4, 4), y: p[1] + R.range(-2, 3), rx: tone.lw * R.range(0.7, 1.2), ry: tone.lw * R.range(0.5, 0.8), rot: R.range(-0.4, 0.4) }, { layer: "line", ink: 0.95 * tone.ink, t0: t0 + 30 + k * 2, dur: 4, seed: b.seed + 60 + k });
  }
  return o;
}

/** a reflection: the rock's tone and shadow mirrored about the waterline and squashed */
export function reflectBoulder(e: Emitter, b: Boulder, waterY: number, tone: Tone, t0: number) {
  const o = boulderOutline(b);
  const m: P[] = o.pts.map(([x, y]) => [x, waterY + (waterY - y) * 0.78]);
  e.wash(m, { ink: 0.1 * tone.ink, t0, dur: 20, seed: b.seed + 900, origin: [b.cx, waterY], blur: 4, edge: 0.05, passes: 2 });
  e.shade(m, { x: b.cx + b.rx * 0.4, y: waterY + (waterY - b.cy - b.ry * 0.3) * 0.78, rx: b.rx * 0.9, ry: b.ry * 0.7 }, { ink: 0.16 * tone.ink, t0: t0 + 6, dur: 20, seed: b.seed + 901, blur: b.rx * 0.35 });
}

/** palmyra (toddy) palm: a tall dry-brushed trunk, a skirt of dead fronds, a crown of stiff fan leaves */
export function palm(e: Emitter, x: number, y: number, h: number, lean: number, s: number, t0: number, seed: number, tone: Tone) {
  const R = rng(seed);
  const trunk: P[] = [];
  for (let i = 0; i <= 24; i++) {
    const u = i / 24;
    trunk.push([x + lean * h * Math.pow(u, 1.4) + (fbm1(u * 3, seed) - 0.5) * 6 * s, y - h * u]);
  }
  e.stroke(trunk, { w: 6.5 * s, ink: 0.85 * tone.ink, dry: 0.55, t0, dur: 16, seed, taper: [0.02, 0.15], rough: 1.2 * s, sound: 0.7 });
  // bark rings
  for (let i = 3; i < 22; i += 2) {
    const [px, py] = trunk[i];
    e.stroke([[px - 3.5 * s, py + 1], [px + 3.5 * s, py - 1]], { w: 1.3 * s, ink: 0.7 * tone.ink, dry: 0.4, t0: t0 + 6 + i * 0.4, dur: 2, seed: seed + i });
  }
  const [cx, cy] = trunk[24];
  // skirt of hanging dead fronds
  for (let k = 0; k < 7; k++) {
    const a = Math.PI / 2 + R.range(-0.55, 0.55);
    const L = R.range(18, 32) * s;
    e.stroke(spline([[cx + R.range(-5, 5) * s, cy + 4 * s], [cx + Math.cos(a) * L * 0.5, cy + 4 * s + Math.sin(a) * L * 0.5], [cx + Math.cos(a) * L, cy + 4 * s + Math.sin(a) * L]], 5), { w: 2.6 * s, ink: 0.75 * tone.ink, dry: 0.6, t0: t0 + 14 + k, dur: 4, seed: seed + 30 + k });
  }
  // fan leaves: petiole then a fan of stiff segments
  const nl = 11;
  for (let l = 0; l < nl; l++) {
    const th = -Math.PI / 2 + (l / (nl - 1) - 0.5) * Math.PI * 1.45 + R.range(-0.12, 0.12);
    const L1 = R.range(16, 26) * s;
    const ex = cx + Math.cos(th) * L1, ey = cy + Math.sin(th) * L1 + (Math.abs(Math.cos(th)) > 0.7 ? 6 * s : 0);
    const tl = t0 + 18 + l * 1.6;
    e.stroke([[cx, cy], [ex, ey]], { w: 1.6 * s, ink: 0.8 * tone.ink, dry: 0.3, t0: tl, dur: 3, seed: seed + 50 + l });
    const nf = 9, spread = R.range(0.9, 1.25);
    for (let f = 0; f < nf; f++) {
      const a = th + (f / (nf - 1) - 0.5) * spread + R.range(-0.04, 0.04);
      const L = R.range(20, 32) * s * (1 - 0.25 * Math.abs(f / (nf - 1) - 0.5) * 2);
      const droop = 0.12 * Math.cos(a) * Math.sign(Math.cos(a)); // outer segments bend a little under gravity
      e.stroke(spline([[ex, ey], [ex + Math.cos(a) * L * 0.55, ey + Math.sin(a) * L * 0.55], [ex + Math.cos(a + droop) * L, ey + Math.sin(a + droop) * L + Math.abs(Math.cos(a)) * 5 * s]], 4), {
        w: 2.4 * s, ink: 0.82 * tone.ink, dry: 0.25, t0: tl + 1 + f * 0.25, dur: 3, seed: seed + 100 + l * 13 + f, taper: [0.05, 0.6],
      });
    }
  }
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

/** ripple lines on open water: long thin dry strokes, a little wavy */
export function ripple(e: Emitter, x0: number, x1: number, y: number, w: number, t0: number, seed: number, ink = 0.55) {
  const pts: P[] = [];
  const n = Math.max(6, Math.round((x1 - x0) / 14));
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    pts.push([lerp(x0, x1, u), y + Math.sin(u * 9 + seed) * 1.6 + (fbm1(u * 4, seed) - 0.5) * 3]);
  }
  e.stroke(pts, { w, ink, dry: 0.8, t0, dur: Math.max(5, (x1 - x0) / 40), seed, taper: [0.15, 0.4], sound: 0.25 });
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
  e.wash([[cx - W2, by - PH + 4 * s], [cx + W2, by - PH + 4 * s], [cx + W2, by - 1], [cx - W2, by - 1]], { ink: 0.5 * tone.ink, t0: T.light - 18, dur: 16, seed: 506, origin: [cx - W2, by - PH], blur: 1.5, edge: 0.3, passes: 3, sound: 0.5 });
  e.knockEllipse({ x: lx, y: ly + 10 * s, rx: 44 * s, ry: 38 * s }, 16 * s, ["wash"]);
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
  const half = (sg: number): P[] => spline([[cx, db - 64 * s], [cx + sg * 12 * s, db - 57 * s], [cx + sg * 34 * s, db - 42 * s], [cx + sg * 46 * s, db - 20 * s], [cx + sg * 38 * s, db - 2 * s]], 7);
  const domePoly: P[] = [...half(-1).reverse(), ...half(1), [cx + 38 * s, db], [cx - 38 * s, db]];
  e.wash(domePoly, { ink: 0.1 * tone.ink, t0: t0 + 26, dur: 14, seed: 523, origin: [cx - 30 * s, db - 50 * s], blur: 1.5, edge: 0.2 });
  e.shade(domePoly, { x: cx + 30 * s, y: db - 18 * s, rx: 30 * s, ry: 36 * s }, { ink: 0.28 * tone.ink, t0: t0 + 30, dur: 14, seed: 524, blur: 12 * s });
  e.stroke(half(-1), { w: 3 * s, ink: 0.88, dry: 0.35, t0: t0 + 27, dur: 8, seed: 525, sound: 0.5 });
  e.stroke(half(1), { w: 3.4 * s, ink: 0.9, dry: 0.3, t0: t0 + 30, dur: 8, seed: 526 });
  // finial
  e.stroke([[cx, db - 64 * s], [cx, db - 82 * s]], { w: 1.8 * s, ink: 0.9, dry: 0.2, t0: t0 + 36, dur: 3, seed: 527 });
  e.dab({ x: cx, y: db - 84 * s, rx: 2.6 * s, ry: 3 * s }, { layer: "line", ink: 0.95, t0: t0 + 38, dur: 3, seed: 528 });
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

/** low granite hills on the horizon: a run of small domes, pale, dissolving into mist */
export function farRidge(e: Emitter, x0: number, x1: number, y: number, t0: number, seed: number, tone: Tone, dur = 50) {
  const R = rng(seed);
  let x = x0;
  let i = 0;
  while (x < x1) {
    const rx = R.range(30, 80), ry = rx * R.range(0.45, 0.8);
    const b: Boulder = { cx: x + rx, cy: y - ry * 0.35 + R.range(-14, 10), rx, ry, rot: R.range(-0.15, 0.15), seed: seed + i };
    const t = t0 + ((x - x0) / (x1 - x0)) * dur;
    const o = boulderOutline(b, 64);
    e.knock(o.pts, 2);
    e.wash(o.pts, { ink: 0.1 * tone.ink, t0: t, dur: 24, seed: b.seed, origin: [b.cx, b.cy - b.ry], blur: 3, edge: 0.08 * tone.ink });
    e.shade(o.pts, { x: b.cx + b.rx * 0.4, y: b.cy + b.ry * 0.2, rx: b.rx * 0.9, ry: b.ry }, { ink: 0.18 * tone.ink, t0: t + 4, dur: 22, seed: b.seed + 1, blur: b.rx * 0.35 });
    if (R() < 0.7) e.stroke(arcOf(o, Math.PI * 1.1, Math.PI * 1.9), { w: tone.lw * 0.6, ink: 0.55 * tone.ink, dry: 0.8, t0: t + 6, dur: 10, seed: b.seed + 2 });
    x += rx * R.range(1.0, 1.7);
    i++;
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

const FAR: Tone = { ink: 0.55, lw: 2.2, cun: 2 };
const MID: Tone = { ink: 0.85, lw: 3.6, cun: 6 };
const NEAR: Tone = { ink: 1.0, lw: 5.2, cun: 7 };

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
export function buildVertical(e: Emitter, logoFrame: { x: number; y: number; k: number }): Layout {
  const W = 1080, CAM_END = 2420, H = CAM_END + 1920;
  // sky stays paper; low hills on the horizon
  farRidge(e, -40, 1120, 700, T.ridge, 11, FAR, 40);
  e.mist(-40, 640, 1120, 800, 0.95, "down");
  // far tors to the right, pale
  const far: Boulder[] = [
    { cx: 860, cy: 1010, rx: 95, ry: 62, rot: 0.05, seed: 201 },
    { cx: 760, cy: 1050, rx: 80, ry: 52, rot: -0.1, seed: 202 },
    { cx: 960, cy: 1060, rx: 110, ry: 60, rot: 0.03, seed: 203 },
    { cx: 850, cy: 935, rx: 55, ry: 40, rot: 0.2, seed: 204 },
  ];
  far.forEach((b, i) => paintBoulder(e, b, FAR, T.farTors + i * 6));
  e.mist(640, 1020, 1120, 1130, 0.95, "down");
  // the main tors: a stack with the balancing rock on top (painted back to front)
  const tors: Boulder[] = [
    { cx: 300, cy: 1020, rx: 92, ry: 70, rot: -0.12, seed: 301 }, // balancing rock (crown)
    { cx: 190, cy: 1170, rx: 120, ry: 92, rot: 0.15, seed: 302 },
    { cx: 420, cy: 1185, rx: 130, ry: 88, rot: -0.08, seed: 303 },
    { cx: 560, cy: 1350, rx: 150, ry: 100, rot: 0.06, seed: 304 },
    { cx: 110, cy: 1370, rx: 150, ry: 110, rot: -0.05, seed: 305 },
    { cx: 330, cy: 1395, rx: 170, ry: 120, rot: 0.02, seed: 306 },
    { cx: 690, cy: 1560, rx: 120, ry: 70, rot: 0.04, seed: 307 },
    { cx: 200, cy: 1585, rx: 190, ry: 105, rot: -0.03, seed: 308 },
    { cx: 470, cy: 1610, rx: 160, ry: 90, rot: 0.05, seed: 309 },
  ];
  tors.forEach((b, i) => paintBoulder(e, b, MID, T.tors + i * 9, { moss: i === 0 ? 4 : undefined }));
  // palmyra palms beside the tors
  palm(e, 760, 1630, 420, 0.08, 1.15, T.palms, 401, MID);
  palm(e, 845, 1650, 330, -0.06, 1.0, T.palms + 14, 402, MID);
  palm(e, 1010, 1180, 210, 0.03, 0.7, T.palms + 24, 403, FAR);
  shrub(e, 640, 1660, 70, 24, 40, T.palms + 10, 410, MID);
  shrub(e, 30, 1690, 80, 22, 36, T.palms + 20, 411, MID);
  shrub(e, 920, 1675, 60, 20, 30, T.palms + 30, 412, MID);
  // the far shore and its reflections
  const WY = 1712;
  e.mist(-40, 1640, 1120, 1720, 0.7, "down");
  e.wash([[-20, WY - 6], [1100, WY - 10], [1100, WY + 8], [-20, WY + 10]], { ink: 0.22, t0: T.shore, dur: 20, seed: 601, origin: [0, WY], blur: 2.5, edge: 0.2, sound: 0.4 });
  ripple(e, -10, 420, WY + 4, 2.6, T.shore + 2, 602, 0.75);
  ripple(e, 470, 1090, WY + 2, 2.2, T.shore + 10, 603, 0.65);
  [tors[4], tors[5], tors[7], tors[8], tors[6]].forEach((b, i) => reflectBoulder(e, b, WY + 6, MID, T.lake + i * 4));
  palmReflect(e, 760, WY + 6, 0.08, T.lake + 12);
  e.ripples(-20, WY + 10, 1100, WY + 520, 620);
  e.mist(-20, WY + 260, 1100, WY + 520, 0.9, "down");
  // open water: a few ripple lines, sparser and longer toward us
  const R = rng(640);
  let y = WY + 40, gap = 26;
  for (let i = 0; i < 13; i++) {
    const len = R.range(140, 380) * (1 + i * 0.06), x0 = R.range(-60, 1080 - len * 0.6);
    ripple(e, x0, x0 + len, y, 1.5 + i * 0.08, T.lake + 6 + i * 4.5, 650 + i, 0.5);
    y += gap;
    gap *= 1.12;
  }
  // the near shore: an outcrop of dark boulders carrying the chhatri
  const BY = 2680;
  const out: Boulder[] = [
    { cx: 900, cy: 2770, rx: 170, ry: 110, rot: 0.04, seed: 701 },
    { cx: 600, cy: 2790, rx: 150, ry: 85, rot: -0.05, seed: 702 },
    { cx: 1060, cy: 2830, rx: 140, ry: 100, rot: 0.1, seed: 703 },
    { cx: 760, cy: 2850, rx: 190, ry: 80, rot: 0.0, seed: 704 },
    { cx: 470, cy: 2880, rx: 110, ry: 50, rot: 0.06, seed: 705 },
  ];
  palm(e, 1000, 2700, 300, 0.05, 0.95, T.outcrop - 6, 404, NEAR);
  out.forEach((b, i) => paintBoulder(e, b, NEAR, T.outcrop + i * 6));
  shrub(e, 1000, 2700, 70, 24, 34, T.outcrop + 30, 420, NEAR);
  shrub(e, 520, 2745, 46, 16, 22, T.outcrop + 34, 421, NEAR);
  const c = chhatri(e, 770, BY, 1.85, { build: T.chhatri, light: T.light, lantern: T.lantern }, NEAR);
  e.mist(360, 2860, 1120, 2930, 0.9, "down");
  // the colophon: the PhE strokes, brushed
  const logo = { x: logoFrame.x, y: logoFrame.y + CAM_END, k: logoFrame.k };
  for (const [id, t0, dur] of MARK_STROKES) e.markStroke(id, logo, t0, dur);
  return { W, H, cam: (u) => [0, u * CAM_END], logo, lantern: c.lantern };
}

function palmReflect(e: Emitter, x: number, wy: number, lean: number, t0: number) {
  const pts: P[] = [];
  for (let i = 0; i <= 10; i++) pts.push([x + lean * 300 * Math.pow(i / 10, 1.4), wy + i * 26]);
  e.stroke(pts, { w: 5, ink: 0.25, dry: 0.6, t0, dur: 14, seed: 990 });
}

export { clamp };

/** 16:9 handscroll: placeholder until the wide composition is laid out */
export function buildWide(e: Emitter, logoFrame: { x: number; y: number; k: number }): Layout {
  void e; void logoFrame;
  throw new Error("ink-wash: wide layout not built yet");
}
