/**
 * PheWeek-08 "Logbook: four badges" (Field Notes 01): the data and the clock. Pure TS, no DOM: the same module feeds
 * the Remotion film (Week08.tsx) and the sound-cue export (cues.ts).
 *
 * A pen plotter draws four delegate badges on die-cut white cards, one per bar, and each new blank card lands on the
 * stack: OPAI 2025, MBSE Summit 2025 (INCOSE India, PCCOE Pune), ANMPICON 2025 (AIG Hospital, Hyderabad),
 * TG ASICON 2026 (ESCI, Gachibowli, Hyderabad, 11–13 Sept 2026). Names, places and dates only.
 * The stack fans out into a cascade, the plotter writes "Four rooms. One call." above it, and the camera travels up
 * the same sheet to the signature: the marker inks the PhE mark on its master centre lines, a blue pen dabs the three
 * dots on the beat, and "We compose experiences." is plotted glyph by glyph (the plotter medium's end card).
 *
 * Plot planning (greedy linesort, pen-up travel and servo-lift costs) comes from mediums/plotter/scene.ts; the end-card
 * layout from mediums/plotter/layouts.ts, so the series' plotter films resolve identically.
 */
import { GEOMETRY } from "../../../phe/brand/phe-logo.js";
import { planPlot, penAt, flattenLogoPath, type Plot, type Scene, type Stroke } from "../../mediums/plotter/scene";
import { LAYOUTS } from "../../mediums/plotter/layouts";
import { layout, textStrokes, hatch, mkStroke, roundRect, type TextRun } from "./text";

export const FPS = 30;
export const BPM = 100;
export const BEAT = 18; // frames per beat at 100 bpm / 30 fps
export const DURATION = 594; // 19.8 s

// ------------------------------------------------------------------ easing

export const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
export const seg = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));
export const inOut = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - (-2 * u + 2) ** 3 / 2);
export const outCubic = (u: number) => 1 - (1 - u) ** 3;
export const outQuint = (u: number) => 1 - (1 - u) ** 5;
export const inOutSine = (u: number) => -(Math.cos(Math.PI * u) - 1) / 2;

/** monotone cubic (Fritsch–Carlson) through [x, y] keys: smooth, never overshoots, never runs backwards */
export function monotone(keys: Array<[number, number]>): (x: number) => number {
  const n = keys.length;
  const xs = keys.map((k) => k[0]), ys = keys.map((k) => k[1]);
  const d: number[] = [], m: number[] = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
  }
  return (x: number) => {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[n - 1]) return ys[n - 1];
    let i = 0;
    while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h;
    const t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}

// ------------------------------------------------------------------ the card

export const CARD = { w: 600, h: 880, r: 26, slot: { cx: 300, cy: 66, w: 132, h: 26 }, margin: 56 };
export const BAND = { x: 36, y: CARD.h - 36 - 104, w: CARD.w - 72, h: 104 };

export interface BadgeSpec { no: string; title: [string, string]; places: string[]; date: string | null }
export const BADGES: BadgeSpec[] = [
  { no: "01", title: ["OPAI", "2025"], places: [], date: null },
  { no: "02", title: ["MBSE Summit", "2025"], places: ["INCOSE India", "PCCOE, Pune"], date: null },
  { no: "03", title: ["ANMPICON", "2025"], places: ["AIG Hospital", "Hyderabad"], date: null },
  { no: "04", title: ["TG ASICON", "2026"], places: ["ESCI, Gachibowli", "Hyderabad"], date: "11\u201313 Sept 2026" },
];

export type Tool = "liner" | "violet" | "blue" | "marker";
export const INK: Record<Tool, string> = { liner: "#1A1033", violet: "#2A0D6E", blue: "#2563EB", marker: "#2A0D6E" };
/** ink line widths (paper units) per tool for the badge cards */
export const LINE_W = { text: 1.3, rule: 1.75, band: 1.5 };

export interface Pass {
  tool: Tool;
  plot: Plot;
  /** frames the pass runs over */
  f0: number;
  f1: number;
  /** film frame -> plot clock */
  clock: (f: number) => number;
  /** line width per stroke group (falls back to `w`) */
  w: number;
  ruleGroups?: Set<string>;
  /** pen scale (1 = the medium's fine-liner) */
  penScale: number;
}

interface BadgeLayout { strokes: { liner: Stroke[]; violet: Stroke[] }; titleSize: number; titleBottom: number; runs: Record<string, TextRun[]> }

function badgeLayout(b: BadgeSpec): BadgeLayout {
  const M = CARD.margin;
  const avail = CARD.w - 2 * M;
  const S = Math.min(112, Math.floor((avail / Math.max(...b.title.map((t) => layout("title", t, 1000, 0, 0).w))) * 1000));
  const capTop = 150;
  const b1 = capTop + 0.72 * S, b2 = b1 + 0.96 * S;
  const t1 = layout("title", b.title[0], S, M, b1), t2 = layout("title", b.title[1], S, M, b2);
  const liner: Stroke[] = [];
  const violet: Stroke[] = [];
  const title1 = textStrokes(t1, "b-ti", { spacing: 1.85, idx0: 0 });
  const title2 = textStrokes(t2, "b-ti", { spacing: 1.85, idx0: t1.glyphs.length });
  liner.push(...title1.strokes, ...title2.strokes);
  const no = layout("label", b.no, 26, M, CARD.slot.cy + 9);
  liner.push(...textStrokes(no, "c-no", { spacing: 1.5 }).strokes);
  let y = b2 + 0.26 * S + 40;
  const runs: Record<string, TextRun[]> = { title: [t1, t2], no: [no], places: [], date: [] };
  if (b.places.length) {
    liner.push({ ...mkStroke([M, y, CARD.w - M, y], 0, "d-rule") });
    y += 64;
    b.places.forEach((p, i) => {
      const r = layout("body", p, 34, M, y);
      runs.places.push(r);
      liner.push(...textStrokes(r, `e-pl${i}`, { spacing: 1.5 }).strokes);
      y += 48;
    });
  }
  if (b.date) {
    y += 22;
    const r = layout("body", b.date, 34, M, y);
    runs.date.push(r);
    liner.push(...textStrokes(r, "f-dt", { spacing: 1.5 }).strokes);
  }
  // the role band: a Violet hatched pill with DELEGATE knocked out of the paper
  const pill = roundRect(BAND.x, BAND.y, BAND.w, BAND.h, BAND.h / 2);
  const ko = layout("label", "DELEGATE", 36, CARD.w / 2, BAND.y + BAND.h / 2 + 0.35 * 36, "center");
  violet.push(mkStroke(pill, 0, "g-band-a"));
  for (const s of hatch([pill, ...ko.glyphs.flatMap((g) => g.polys)], -Math.PI / 4, 2.35)) violet.push(mkStroke(s, 0, "g-band-c"));
  return { strokes: { liner, violet }, titleSize: S, titleBottom: b2 + 0.26 * S, runs };
}

const LINER_ORDER = ["b-ti*", "c-no*", "d-rule", "e-pl0*", "e-pl1*", "f-dt*"];
const VIOLET_ORDER = ["g-band-a", "g-band-c", "g-band-b"];
const HOME: [number, number] = [CARD.w + 160, CARD.h + 260];

const plotOf = (strokes: Stroke[], order: string[], start: [number, number]) => planPlot({ strokes } as unknown as Scene, order, start);

// ------------------------------------------------------------------ the timeline (frames; 100 bpm, one beat = 18 f)

export const T = {
  /** card landings: B1 is already on the bed; B2..B4 land on bars (beats 5, 9, 13) */
  land: [0, 90, 162, 234],
  arrive: 12,
  /** the stack fans out into a cascade (cards 1..3 start sliding at these frames) */
  cascade: [315, 312, 309, 306],
  cascadeDur: 18,
  /** "Four rooms." / "One call" + the blue full stop (complete on beat 21) */
  line: { arm: [326, 336] as [number, number], l1: [336, 358] as [number, number], l2: [359, 370] as [number, number], dot: [372, 378] as [number, number], leave: [379, 390] as [number, number] },
  /** the camera travels up the sheet to the signature */
  pan: [390, 412] as [number, number],
  armIn: [398, 410] as [number, number],
  marker: { P: [410, 419], "h-stem": [421, 424], "h-arch": [425, 431], "E-top": [433, 436], "E-bowl": [437, 443] } as Record<string, [number, number]>,
  /** dots complete on beat 25, its "and", beat 26 */
  dots: [450, 459, 468] as [number, number, number],
  dotFill: 6,
  armLeave: [469, 482] as [number, number],
  word: [470, 484] as [number, number],
  tag: [474, 504] as [number, number],
  url: 506,
  end: DURATION,
};

// ------------------------------------------------------------------ world layout

/** poster zoom: the cascade + line frame, and the end card, are seen at this zoom */
export const ZP = 0.56;
/** resting zoom while a badge is plotted */
export const ZR = 1.15;
export const STACK_C: [number, number] = [540, 960];
/** cascade: each card slides down far enough to show its title */
export const POSTER: { cx: number; cy: number; z: number } = { cx: 540, cy: 960, z: ZP };
/** cascade: card centres on screen at the poster zoom, a staircase down-left, each card showing its title */
const CASC_SCREEN: Array<[number, number, number]> = [[820, 596, 2.0], [645, 795, -1.2], [470, 994, 1.3], [295, 1193, -0.5]];
export const ENDCAM = { cx: 540, cy: POSTER.cy - 1920 / ZP, z: ZP };
const toWorld = (cam: { cx: number; cy: number; z: number }, sx: number, sy: number): [number, number] => [cam.cx + (sx - 540) / cam.z, cam.cy + (sy - 960) / cam.z];

export interface Pose { x: number; y: number; rot: number; lift: number }
const REST: Pose[] = [
  { x: -4, y: 6, rot: -1.5, lift: 0 },
  { x: 6, y: -4, rot: 1.1, lift: 0 },
  { x: -3, y: 3, rot: -0.7, lift: 0 },
  { x: 2, y: 0, rot: 0.35, lift: 0 },
];
const CASC: Pose[] = CASC_SCREEN.map(([x, y, rot]) => ({ x: (x - 540) / ZP, y: (y - 960) / ZP, rot, lift: 0 }));

/** a card's pose (offset of its centre from STACK_C, degrees, and how far it is off the paper 0..1) */
export function cardPose(i: number, f: number): Pose | null {
  const land = T.land[i];
  if (f < land - T.arrive) return null;
  const r = REST[i];
  let p: Pose = { ...r };
  if (f < land) {
    const u = outQuint(seg(f, land - T.arrive, land));
    p = { x: r.x + 640 * (1 - u), y: r.y - 1450 * (1 - u), rot: r.rot + 13 * (1 - u), lift: 1 - u };
  } else if (f < land + 10) {
    // paper settles: one small rotational rebound
    const v = (f - land) / 10;
    p.rot = r.rot - 0.9 * Math.sin(v * Math.PI) * (1 - v);
  }
  const s0 = T.cascade[i];
  if (f >= s0) {
    const u = seg(f, s0, s0 + T.cascadeDur);
    const e = inOut(u);
    const c = CASC[i];
    p = { x: r.x + (c.x - r.x) * e, y: r.y + (c.y - r.y) * e, rot: r.rot + (c.rot - r.rot) * e, lift: Math.sin(Math.PI * u) * 0.35 };
  }
  return p;
}

/** card-local -> world */
export function cardToWorld(p: Pose, x: number, y: number): [number, number] {
  const a = (p.rot * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
  const lx = x - CARD.w / 2, ly = y - CARD.h / 2;
  return [STACK_C[0] + p.x + lx * c - ly * s, STACK_C[1] + p.y + lx * s + ly * c];
}

// ------------------------------------------------------------------ build everything (once per tab)

export interface Badge { spec: BadgeSpec; lay: BadgeLayout; passes: Pass[] }
export interface Film {
  badges: Badge[];
  line: { pass: Pass; runs: TextRun[]; dot: { x: number; y: number; r: number } };
  mark: { x: number; y: number; k: number; strokes: Array<{ id: string; pts: number[]; acc: number[]; len: number }>; dots: Array<{ x: number; y: number; r: number }> };
  end: { tag: TextRun[]; tagStrokes: Stroke[]; glyphT: number[]; urlX: number; urlBaseline: number };
}

let FILM: Film | null = null;

/** group start / end plot times, tolerant of the subgroup naming */
const gStart = (pl: Plot, prefix: string) => Math.min(...Object.entries(pl.groupStart).filter(([k]) => k.startsWith(prefix)).map(([, v]) => v));
const gEnd = (pl: Plot, prefix: string) => Math.max(...Object.entries(pl.groupEnd).filter(([k]) => k.startsWith(prefix)).map(([, v]) => v));

function mkPass(tool: Tool, plot: Plot, keys: Array<[number, number]>, w: number, penScale = 1): Pass {
  const fn = monotone(keys);
  const f0 = keys[0][0], f1 = keys[keys.length - 1][0];
  return { tool, plot, f0, f1, clock: (f: number) => (f < f0 ? -1 : f > f1 ? plot.total + 1 : fn(f)), w, penScale };
}

export function getFilm(): Film {
  if (FILM) return FILM;
  const lays = BADGES.map(badgeLayout);
  const badges: Badge[] = lays.map((lay, i) => {
    const spec = BADGES[i];
    const L = plotOf(lay.strokes.liner, LINER_ORDER, [CARD.margin, 150]);
    const V = plotOf(lay.strokes.violet, VIOLET_ORDER, [BAND.x, BAND.y + BAND.h / 2]);
    const passes: Pass[] = [];
    const Lt = L.total, Vt = V.total;
    if (i === 0) {
      // macro, close to real time: the first glyph's contour and fill, then the plot speeds up
      const o = gEnd(L, "b-ti-00");
      const a0 = L.items[0].t0;
      passes.push(mkPass("liner", L, [[0, a0 + 70], [18, a0 + (o - a0) * 0.42], [30, o], [42, gEnd(L, "b-ti-03")], [56, Lt]], LINE_W.text));
      passes.push(mkPass("violet", V, [[62, 0], [70, Vt]], LINE_W.band));
    } else if (i === 1) {
      // push in on the places as they are written
      const p0 = gStart(L, "e-pl0"), p1 = gEnd(L, "e-pl1");
      passes.push(mkPass("liner", L, [[93, 0], [108, p0], [128, p0 + (p1 - p0) * 0.75], [133, Lt]], LINE_W.text));
      passes.push(mkPass("violet", V, [[139, 0], [146, Vt]], LINE_W.band));
    } else if (i === 2) {
      passes.push(mkPass("liner", L, [[165, 0], [191, Lt]], LINE_W.text));
      // macro on the band: the zig-zag fill sweeps across, DELEGATE stays paper
      const c0 = gStart(V, "g-band-c"), c1 = gEnd(V, "g-band-c");
      passes.push(mkPass("violet", V, [[197, 0], [200, c0], [209, c0 + (c1 - c0) * 0.72], [212, Vt]], LINE_W.band));
    } else {
      passes.push(mkPass("violet", V, [[237, 0], [247, Vt]], LINE_W.band));
      // the date goes in last, in real time, in close-up
      const d0 = gStart(L, "f-dt");
      passes.push(mkPass("liner", L, [[253, 0], [280, d0], [304, Lt]], LINE_W.text));
    }
    passes.forEach((p) => { p.ruleGroups = new Set(["d-rule", "g-band-a", "g-band-b", "g-band-c"]); });
    return { spec, lay, passes };
  });

  // "Four rooms. / One call" on the sheet above the cascade (screen layout at the poster zoom), Violet, plotted
  const sz = 104 / ZP;
  const [lx, ly1] = toWorld(POSTER, 90, 352);
  const ly2 = toWorld(POSTER, 90, 464)[1];
  const r1 = layout("title", "Four rooms.", sz, lx, ly1);
  const r2full = layout("title", "One call.", sz, lx, ly2);
  const per = r2full.glyphs.find((g) => g.ch === ".")!;
  const r2: TextRun = { ...r2full, glyphs: r2full.glyphs.filter((g) => g.ch !== ".") };
  const sp = 2.15 / ZP;
  const ls = [...textStrokes(r1, "a-l1", { spacing: sp, outline: false }).strokes, ...textStrokes(r2, "b-l2", { spacing: sp, outline: false }).strokes];
  const LP = plotOf(ls, ["a-l1*", "b-l2*"], [lx - 200, ly1 - 300]);
  const e1 = gEnd(LP, "a-l1");
  const linePass = mkPass("violet", LP, [[T.line.l1[0], 0], [T.line.l1[1], e1], [T.line.l2[0], e1 + 1], [T.line.l2[1], LP.total]], 1.6 / ZP, 1 / ZP * 0.55);
  const dot = { x: (per.bb[0] + per.bb[2]) / 2, y: (per.bb[1] + per.bb[3]) / 2, r: ((per.bb[2] - per.bb[0]) / 2) * 1.05 };

  // the signature: the plotter medium's end-card layout, placed on the sheet one screen above the poster
  const E = LAYOUTS["9x16"].end;
  const kS = 720 / GEOMETRY.width;
  const [mx, my] = toWorld(ENDCAM, E.markX, E.markY);
  const k = kS / ZP;
  const strokes = GEOMETRY.strokes.map((s) => {
    const pts = flattenLogoPath(s.d, 0.75)[0].map((v, i) => (i % 2 ? my + v * k : mx + v * k));
    const acc = [0];
    for (let i = 2; i < pts.length; i += 2) acc.push(acc[acc.length - 1] + Math.hypot(pts[i] - pts[i - 2], pts[i + 1] - pts[i - 1]));
    return { id: s.id, pts, acc, len: acc[acc.length - 1] };
  });
  const dots = GEOMETRY.dots.map((d) => ({ x: mx + d.x * k, y: my + d.y * k, r: d.r * k }));
  const tsz = E.tagSize / ZP;
  const [tx, tb1] = toWorld(ENDCAM, E.tagX, E.tagBaselines[0]);
  const tb2 = toWorld(ENDCAM, E.tagX, E.tagBaselines[1])[1];
  const tag = [layout("title", "We compose", tsz, tx, tb1), layout("title", "experiences.", tsz, tx, tb2)];
  const tagStrokes: Stroke[] = [];
  const glyphT: number[] = [];
  let gi = 0;
  const nG = tag[0].glyphs.length + tag[1].glyphs.length;
  tag.forEach((run) => run.glyphs.forEach((g) => {
    for (const s of hatch(g.polys, 0, 2.15 / ZP)) tagStrokes.push(mkStroke(s, 1, `t-${String(gi).padStart(2, "0")}`));
    glyphT.push(T.tag[0] + (gi * (T.tag[1] - T.tag[0])) / nG);
    gi++;
  }));
  FILM = {
    badges,
    line: { pass: linePass, runs: [r1, r2], dot },
    mark: { x: mx, y: my, k, strokes, dots },
    end: { tag, tagStrokes, glyphT, urlX: E.urlX, urlBaseline: E.urlBaseline },
  };
  return FILM;
}

// ------------------------------------------------------------------ camera

export interface Cam { cx: number; cy: number; z: number }

/** world position of a badge pass's pen at frame f (smoothed for the camera) */
function penWorld(F: Film, bi: number, f: number): [number, number] | null {
  const b = F.badges[bi];
  const pass = b.passes.find((p) => f >= p.f0 && f <= p.f1);
  const pose = cardPose(bi, f);
  if (!pass || !pose) return null;
  const pp = penAt(pass.plot, pass.clock(f), HOME);
  return cardToWorld(pose, pp.x, pp.y);
}
function smoothPen(F: Film, bi: number, f: number, lo: number, hi: number): [number, number] {
  let sx = 0, sy = 0, n = 0;
  for (let k = -8; k <= 8; k += 2) {
    const p = penWorld(F, bi, Math.min(hi, Math.max(lo, f + k)));
    if (p) { sx += p[0]; sy += p[1]; n++; }
  }
  return n ? [sx / n, sy / n] : STACK_C;
}

/** camera keys: [frame, cx, cy, z]; zoom interpolates in log space; `follow` blends toward the pen */
type Key = [number, number, number, number];
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
function keyed(keys: Key[], f: number): Cam {
  if (f <= keys[0][0]) return { cx: keys[0][1], cy: keys[0][2], z: keys[0][3] };
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (f <= b[0]) {
      const u = inOut(seg(f, a[0], b[0]));
      return { cx: lerp(a[1], b[1], u), cy: lerp(a[2], b[2], u), z: Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), u)) };
    }
  }
  const l = keys[keys.length - 1];
  return { cx: l[1], cy: l[2], z: l[3] };
}

export function camera(F: Film, f: number): Cam {
  const [sx, sy] = STACK_C;
  const glyph0 = (bi: number, run: "title" | "places" | "date", gi = 0): [number, number] => {
    const r = F.badges[bi].lay.runs[run][0];
    const g = r.glyphs[gi];
    return cardToWorld(REST[bi], (g.bb[0] + g.bb[2]) / 2, (g.bb[1] + g.bb[3]) / 2);
  };
  // shot 1: macro on the O of OPAI, pull back as the plot speeds up
  if (f < 90) {
    const o = glyph0(0, "title");
    const base = keyed([[0, o[0], o[1], 5.4], [20, o[0] + 30, o[1] + 20, 4.4], [56, sx, sy - 10, 1.2], [90, sx, sy, ZR]], f);
    const w = 0.35 * (1 - seg(f, 16, 46));
    const p = smoothPen(F, 0, f, 0, 56);
    return { cx: lerp(base.cx, p[0], w), cy: lerp(base.cy, p[1], w), z: base.z };
  }
  // shot 2: card lands; push in on the places line while it is written
  if (f < 162) {
    const pl = glyph0(1, "places", 4);
    const base = keyed([[92, sx, sy, ZR], [110, pl[0] + 40, pl[1] + 20, 2.35], [126, pl[0] + 90, pl[1] + 30, 2.2], [142, sx, sy, ZR]], f);
    const w = 0.4 * seg(f, 104, 112) * (1 - seg(f, 126, 134));
    const p = smoothPen(F, 1, f, 108, 133);
    return { cx: lerp(base.cx, p[0], w), cy: lerp(base.cy, p[1], w), z: base.z };
  }
  // shot 3: a slow drift while the title goes in, then a macro on the band's fill
  if (f < 234) {
    const bandC = cardToWorld(REST[2], CARD.w / 2, BAND.y + BAND.h / 2);
    const base = keyed([[162, sx, sy, ZR], [190, sx - 10, sy + 40, 1.3], [200, bandC[0] - 40, bandC[1], 2.9], [209, bandC[0] + 60, bandC[1], 2.75], [222, sx, sy, ZR]], f);
    const w = 0.25 * seg(f, 197, 202) * (1 - seg(f, 207, 212));
    const p = smoothPen(F, 2, f, 200, 212);
    return { cx: lerp(base.cx, p[0], w), cy: lerp(base.cy, p[1], w), z: base.z };
  }
  // shot 4: the last card; the date written in real time, close up; then the pull back to the poster
  if (f < 390) {
    const d = glyph0(3, "date", 0);
    const dEnd = glyph0(3, "date", F.badges[3].lay.runs.date[0].glyphs.length - 1);
    const base = keyed([
      [234, sx, sy, ZR], [262, sx, sy - 20, 1.25], [281, d[0] + 120, d[1], 3.0], [302, dEnd[0] - 60, dEnd[1], 3.0],
      [340, POSTER.cx, POSTER.cy, POSTER.z],
    ], f);
    const w = 0.5 * seg(f, 276, 284) * (1 - seg(f, 300, 308));
    const p = smoothPen(F, 3, f, 281, 304);
    return { cx: lerp(base.cx, p[0], w), cy: lerp(base.cy, p[1], w), z: base.z };
  }
  // the travel up the sheet to the signature
  const u = inOut(seg(f, T.pan[0], T.pan[1]));
  return { cx: POSTER.cx, cy: lerp(POSTER.cy, ENDCAM.cy, u), z: ZP };
}

// ------------------------------------------------------------------ the pen

export interface PenState { x: number; y: number; down: boolean; tool: Tool; visible: boolean; scale: number }
/** the arm comes and goes along the pen's own axis (down-right), so it never sweeps across a drawing */
export const AXIS = (36 * Math.PI) / 180;
const away = (x: number, y: number, u: number, dist: number): [number, number] => [x + Math.cos(AXIS) * dist * u, y + Math.sin(AXIS) * dist * u];

export function markerPoint(ms: { pts: number[]; acc: number[]; len: number }, u: number): [number, number] {
  const L = ms.len * clamp01(u);
  let i = 1;
  while (i < ms.acc.length - 1 && ms.acc[i] < L) i++;
  const a = ms.acc[i - 1], b = ms.acc[i];
  const t = b > a ? (L - a) / (b - a) : 0;
  return [ms.pts[(i - 1) * 2] + (ms.pts[i * 2] - ms.pts[(i - 1) * 2]) * t, ms.pts[(i - 1) * 2 + 1] + (ms.pts[i * 2 + 1] - ms.pts[(i - 1) * 2 + 1]) * t];
}
export const spiralPoint = (d: { x: number; y: number; r: number }, u: number): [number, number] => {
  const a = u * 4.2 * Math.PI * 2;
  const rr = d.r * Math.sqrt(u) * 0.92;
  return [d.x + rr * Math.cos(a), d.y + rr * Math.sin(a)];
};
export const strokeEase = (u: number) => 1 - (1 - u) ** 2.2;

const HIDDEN: PenState = { x: 0, y: 0, down: false, tool: "liner", visible: false, scale: 1 };

export function penState(F: Film, f: number): PenState {
  const OUT = 9; // frames to leave / arrive around a pass
  // badges
  for (let bi = 0; bi < F.badges.length; bi++) {
    const b = F.badges[bi];
    const pose = cardPose(bi, f);
    if (!pose) continue;
    for (let pi = 0; pi < b.passes.length; pi++) {
      const p = b.passes[pi];
      const s = p.penScale;
      if (f >= p.f0 && f <= p.f1) {
        const q = penAt(p.plot, p.clock(f), HOME);
        const [x, y] = cardToWorld(pose, q.x, q.y);
        return { x, y, down: q.down && p.clock(f) >= 0, tool: p.tool, visible: true, scale: s };
      }
      if (f < p.f0 && f >= p.f0 - OUT) {
        // arriving at the first point
        const q = penAt(p.plot, 0, HOME);
        const [x, y] = cardToWorld(pose, q.x, q.y);
        const [ax, ay] = away(x, y, 1 - outCubic(seg(f, p.f0 - OUT, p.f0)), 1400);
        return { x: ax, y: ay, down: false, tool: p.tool, visible: true, scale: s };
      }
      if (f > p.f1 && f <= p.f1 + OUT) {
        const q = penAt(p.plot, p.plot.total + 1, HOME);
        const [x, y] = cardToWorld(pose, q.x, q.y);
        const [ax, ay] = away(x, y, inOut(seg(f, p.f1, p.f1 + OUT)), 1400);
        return { x: ax, y: ay, down: false, tool: p.tool, visible: true, scale: s };
      }
    }
  }
  // the line and its blue full stop
  const L = F.line.pass;
  const Ls = L.penScale;
  if (f >= T.line.arm[0] && f < T.line.l1[0]) {
    const q = penAt(L.plot, 0, [0, 0]);
    const [x, y] = away(q.x, q.y, 1 - outCubic(seg(f, T.line.arm[0], T.line.arm[1])), 1500 / ZP);
    return { x, y, down: false, tool: "violet", visible: true, scale: Ls };
  }
  if (f >= T.line.l1[0] && f <= T.line.l2[1]) {
    const q = penAt(L.plot, L.clock(f), [0, 0]);
    return { x: q.x, y: q.y, down: q.down, tool: "violet", visible: true, scale: Ls };
  }
  const D = F.line.dot;
  if (f > T.line.l2[1] && f < T.line.dot[0]) {
    const e = penAt(L.plot, L.plot.total + 1, [0, 0]);
    const to = spiralPoint(D, 0);
    const u = inOut(seg(f, T.line.l2[1], T.line.dot[0]));
    return { x: e.x + (to[0] - e.x) * u, y: e.y + (to[1] - e.y) * u, down: false, tool: u < 0.5 ? "violet" : "blue", visible: true, scale: Ls };
  }
  if (f >= T.line.dot[0] && f <= T.line.dot[1]) {
    const [x, y] = spiralPoint(D, seg(f, T.line.dot[0], T.line.dot[1]));
    return { x, y, down: true, tool: "blue", visible: true, scale: Ls };
  }
  if (f > T.line.dot[1] && f < T.line.leave[1]) {
    const [x, y] = away(D.x, D.y, inOut(seg(f, T.line.dot[1], T.line.leave[1])), 1500 / ZP);
    return { x, y, down: false, tool: "blue", visible: true, scale: Ls };
  }
  // the signature: marker strokes, then the three blue dabs
  const M = F.mark;
  const ms = M.strokes;
  const mk = T.marker;
  const sM = 1 / ZP;
  if (f >= T.armIn[0] && f < mk.P[0]) {
    const s = ms[0].pts;
    const [x, y] = away(s[0], s[1], 1 - outCubic(seg(f, T.armIn[0], T.armIn[1])), 1500 / ZP);
    return { x, y, down: false, tool: "marker", visible: true, scale: sM };
  }
  if (f >= mk.P[0] && f <= mk["E-bowl"][1]) {
    for (let i = 0; i < ms.length; i++) {
      const [a, b] = mk[ms[i].id];
      if (f <= b) {
        if (f >= a) { const [x, y] = markerPoint(ms[i], strokeEase(seg(f, a, b))); return { x, y, down: true, tool: "marker", visible: true, scale: sM }; }
        const pb = mk[ms[i - 1].id][1];
        const e = markerPoint(ms[i - 1], 1), s = markerPoint(ms[i], 0);
        const u = inOut(seg(f, pb, a));
        return { x: e[0] + (s[0] - e[0]) * u, y: e[1] + (s[1] - e[1]) * u, down: false, tool: "marker", visible: true, scale: sM };
      }
    }
  }
  if (f > mk["E-bowl"][1] && f <= T.dots[2]) {
    let from = markerPoint(ms[ms.length - 1], 1);
    let fromF = mk["E-bowl"][1];
    for (let i = 0; i < 3; i++) {
      const d = M.dots[i];
      const s0 = T.dots[i] - T.dotFill;
      if (f < s0) {
        const u = inOut(seg(f, fromF, s0));
        const to = spiralPoint(d, 0);
        return { x: from[0] + (to[0] - from[0]) * u, y: from[1] + (to[1] - from[1]) * u, down: false, tool: i === 0 && u < 0.5 ? "marker" : "blue", visible: true, scale: sM };
      }
      if (f <= T.dots[i]) {
        const [x, y] = spiralPoint(d, seg(f, s0, T.dots[i]));
        return { x, y, down: true, tool: "blue", visible: true, scale: sM };
      }
      from = spiralPoint(d, 1);
      fromF = T.dots[i];
    }
  }
  if (f > T.dots[2] && f < T.armLeave[1]) {
    const d = M.dots[2];
    const [x, y] = away(d.x, d.y, inOut(seg(f, T.dots[2], T.armLeave[1])), 1500 / ZP);
    return { x, y, down: false, tool: "blue", visible: true, scale: sM };
  }
  return HIDDEN;
}
