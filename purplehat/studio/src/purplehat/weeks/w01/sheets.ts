/**
 * PheWeek-01 "2027. Standby... GO." — the sheets of a riso gig-poster run.
 *
 * The press (mediums/riso/press.ts) prints four translucent drums (cool grey, violet, Electric Blue, Night Ink) onto
 * warm stock with misregistration, halftone and paper. This file only draws coverage into its masters, one sheet per
 * cue of the call:
 *   standby  the poster prints; the cue light (the one blue dot) blinks twice, then holds
 *   three / two / one   the count, a sheet a beat, the light still lit
 *   go       the blue drum floods the sheet; GO is the paper left unprinted
 *   year     the cue dot drops; each bounce stamps a digit of 2027; two lines print; the dot becomes their full stop
 *   poster   the drums pull into register as the PhE mark draws and its dots land; "We compose experiences."
 */
import { drawCanvas } from "../../../phe/brand/phe-logo.js";
import { drawDropPose, placeLogo } from "../../../phe/Logo";
import { EASE, dropLand, hopPx } from "../../../phe/motion";
import { FONT_STACK } from "../../../phe/tokens";
import { hash, type DrawOpts, type InkName, type Painter, type Press } from "../../mediums/riso/press";
import TL from "./timeline.json";

export const FPS = TL.fps;
export const FRAMES = TL.frames;
export const BEAT = TL.beat;
export const FEED = TL.feed;
export type SheetId = keyof typeof TL.sheets;
export const SHEETS = TL.sheets as Record<SheetId, [number, number]>;
export const SHEET_ORDER = Object.keys(SHEETS) as SheetId[];
export const CUE = TL.cues;

const W = 1080, H = 1920, SIDE = 90;
const TAU = Math.PI * 2;
const clamp = (v: number, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;

// ------------------------------------------------------------------ type
let mctx: CanvasRenderingContext2D | null = null;
function setFont(g: CanvasRenderingContext2D, size: number, weight: number, track: number) {
  g.font = `${weight} ${size}px ${FONT_STACK}`;
  (g as unknown as { letterSpacing: string }).letterSpacing = `${(track * size).toFixed(2)}px`;
  g.textBaseline = "alphabetic";
  g.textAlign = "left";
}
export function textW(s: string, size: number, weight = 500, track = 0) {
  if (!mctx) mctx = document.createElement("canvas").getContext("2d")!;
  setFont(mctx, size, weight, track);
  return mctx.measureText(s).width - track * size;
}
/** ink box of a string (left bearing, ascent, descent) */
function inkBox(s: string, size: number, weight = 500, track = 0) {
  if (!mctx) mctx = document.createElement("canvas").getContext("2d")!;
  setFont(mctx, size, weight, track);
  const m = mctx.measureText(s);
  return { l: m.actualBoundingBoxLeft, r: m.actualBoundingBoxRight - track * size, a: m.actualBoundingBoxAscent, d: m.actualBoundingBoxDescent };
}
interface TextOpts extends DrawOpts {
  weight?: number;
  track?: number;
  align?: "left" | "center" | "right";
}
const textPainter = (s: string, x: number, y: number, size: number, o: TextOpts = {}): Painter => (g) => {
  const weight = o.weight ?? 500, track = o.track ?? 0;
  setFont(g, size, weight, track);
  const w = textW(s, size, weight, track);
  const x0 = o.align === "center" ? x - w / 2 : o.align === "right" ? x - w : x;
  g.fillText(s, x0, y);
};
function text(P: Press, ink: InkName, s: string, x: number, y: number, size: number, o: TextOpts = {}) {
  P.draw(ink, textPainter(s, x, y, size, o), o);
}
/** labels: Medium caps, wide tracking */
const label = (P: Press, ink: InkName, s: string, x: number, y: number, o: TextOpts = {}) =>
  text(P, ink, s.toUpperCase(), x, y, 27, { track: 0.2, weight: 500, ...o });

/** the drum's leading edge sweeping down over [top, bot] from frame f0 over dur frames: clipY, or -1 before */
function pass(f: number, f0: number, top: number, bot: number, dur = 5) {
  if (f < f0) return -1;
  return lerp(top, bot + 2, clamp((f - f0 + 1) / dur));
}
const circ = (g: CanvasRenderingContext2D, x: number, y: number, r: number) => {
  g.beginPath();
  g.arc(x, y, Math.max(0.01, r), 0, TAU);
};
const rect = (x: number, y: number, w: number, h: number): Painter => (g) => g.fillRect(x, y, w, h);

// ------------------------------------------------------------------ printer's furniture
function marks(P: Press, colourBar: boolean) {
  const m = 60, L = 34, o = 12;
  const crop: Painter = (g) => {
    g.lineWidth = 2;
    g.beginPath();
    for (const [cx, cy, sx, sy] of [[m, m, -1, -1], [W - m, m, 1, -1], [m, H - m, -1, 1], [W - m, H - m, 1, 1]] as const) {
      g.moveTo(cx + sx * o, cy);
      g.lineTo(cx + sx * (o + L), cy);
      g.moveTo(cx, cy + sy * o);
      g.lineTo(cx, cy + sy * (o + L));
    }
    g.stroke();
  };
  const target = (x: number, y: number): Painter => (g) => {
    g.lineWidth = 2;
    g.beginPath();
    g.arc(x, y, 11, 0, TAU);
    g.moveTo(x - 20, y);
    g.lineTo(x + 20, y);
    g.moveTo(x, y - 20);
    g.lineTo(x, y + 20);
    g.stroke();
  };
  for (const ink of ["grey", "violet", "blue", "night"] as InkName[]) {
    P.draw(ink, crop);
    P.draw(ink, target(W / 2, m / 2 + 2));
    P.draw(ink, target(W / 2, H - m / 2 - 2));
  }
  if (colourBar) {
    const s = 26, gap = 6, x0 = W - SIDE - 12 * (s + gap) + gap, y0 = H - m - s + 1;
    (["violet", "blue", "grey", "night"] as InkName[]).forEach((ink, i) =>
      [1, 0.6, 0.3].forEach((t, j) => {
        const sq = rect(x0 + (i * 3 + j) * (s + gap), y0, s, s);
        if (t === 1) P.draw(ink, sq);
        else P.draw(ink, sq, { tint: t });
      }),
    );
  }
}

/** the gig-poster frame: header label row + rule, footer rule + label row (all Night Ink, the key drum) */
const HEAD_Y = 300, HEAD_RULE = 330, FOOT_RULE = 1404, FOOT_Y = 1458;
function frameRows(P: Press, head: [string, string], foot: [string, string] | null, o: DrawOpts & { ink?: InkName; rightGap?: number } = {}) {
  const ink = o.ink ?? "night";
  label(P, ink, head[0], SIDE, HEAD_Y, o);
  label(P, ink, head[1], W - SIDE - (o.rightGap ?? 0), HEAD_Y, { ...o, align: "right" });
  P.draw(ink, rect(SIDE, HEAD_RULE, W - 2 * SIDE, 3), o);
  if (foot) {
    P.draw(ink, rect(SIDE, FOOT_RULE, W - 2 * SIDE, 3), o);
    label(P, ink, foot[0], SIDE, FOOT_Y, o);
    label(P, ink, foot[1], W - SIDE, FOOT_Y, { ...o, align: "right" });
  }
}

/** the cue light: the one blue dot, at the end of the header row */
const LIGHT = { x: W - SIDE - 17, y: HEAD_Y - 10, r: 17 };
const LIGHT_GAP = 2 * LIGHT.r + 20;

// ------------------------------------------------------------------ sheet: standby
const HEAD = ["PurpleHat Events", "Standby"] as [string, string];
const FOOT = ["Cue 01 · 2027", "Fri 1 January"] as [string, string];

function sheetStandby(P: Press, f: number) {
  // grey drum: the lamp of the cue light, a big flat disc running off the right edge (violet overprints it darker)
  P.draw("grey", (g) => {
    circ(g, 830, 1000, 390);
    g.fill();
  });
  // the poster's two words, printed by the violet drum as it passes
  const size = 352, tr = -0.05;
  const c1 = pass(f, 2, 360, 800, 5), c2 = pass(f, 6, 820, 1180, 5);
  if (c1 > 0) text(P, "violet", "Stand", SIDE - 14, 780, size, { track: tr, clipY: c1 });
  if (c2 > 0) text(P, "violet", "by", SIDE - 14, 1120, size, { track: tr, clipY: c2 });
  const c3 = pass(f, 0, 240, 1500, 4);
  frameRows(P, HEAD, FOOT, { clipY: c3, rightGap: LIGHT_GAP });
  // the light: blinks twice (on the cue ticks), then holds through the count
  const [b1, b2] = CUE.blink;
  const lit = (f >= b1 && f < CUE.blinkOff) || f >= b2;
  if (lit) cueLight(P, f, f >= b2 ? b2 : b1);
}
function cueLight(P: Press, f: number, onAt: number) {
  const u = clamp((f - onAt) / 4);
  const r = LIGHT.r * (u < 1 ? EASE.overshoot(u) : 1);
  P.draw("blue", (g) => {
    circ(g, LIGHT.x, LIGHT.y, r);
    g.fill();
  });
}

// ------------------------------------------------------------------ sheets: three, two, one
const COUNT_STYLE: Record<"three" | "two" | "one", { s: string; key: InkName; shadow: InkName; dx: number; dy: number; tint: number }> = {
  three: { s: "3", key: "violet", shadow: "grey", dx: 30, dy: 26, tint: 0.62 },
  two: { s: "2", key: "grey", shadow: "violet", dx: -28, dy: 24, tint: 0.5 },
  one: { s: "1", key: "violet", shadow: "grey", dx: 30, dy: -24, tint: 0.62 },
};
function sheetCount(P: Press, which: "three" | "two" | "one", f: number) {
  const st = COUNT_STYLE[which];
  const size = 1240;
  const b = inkBox(st.s, size, 500, 0);
  const x = W / 2 - (b.r - b.l) / 2 + b.l, mid = (HEAD_RULE + FOOT_RULE) / 2;
  const y = mid + (b.a - b.d) / 2;
  // shadow first (a tint, offset) then the key: the overprint is where riso earns its colours
  text(P, st.shadow, st.s, x + st.dx, y + st.dy, size, { tint: st.tint });
  if (st.key === "grey") text(P, "grey", st.s, x, y, size);
  else text(P, st.key, st.s, x, y, size);
  // pinstripes knocked out of the key (a gig-poster trick: the paper shows in the figure)
  if (which === "two") {
    P.knock(["grey"], (g) => {
      for (let yy = y - b.a + 40; yy < y; yy += 34) g.fillRect(0, yy, W, 7);
    }, { clipTop: y - b.a - 4 });
  }
  frameRows(P, HEAD, [FOOT[0], which === "three" ? "Three" : which === "two" ? "Two" : "One"], { rightGap: LIGHT_GAP });
  cueLight(P, f, -99);
}

// ------------------------------------------------------------------ sheet: go
function sheetGo(P: Press, f: number) {
  // the flood: on the cue the blue drum rolls down the sheet to the trim; GO is the paper it leaves
  const c = pass(f, SHEETS.go[0], -40, H + 40, 4);
  if (c < 0) return;
  P.draw("blue", rect(-40, -40, W + 80, c + 40));
  const size = 640, s = "GO";
  const b = inkBox(s, size, 500, -0.04);
  const x = W / 2 - (b.r - b.l) / 2 + b.l, y = 960 + (b.a - b.d) / 2;
  P.knock(["blue"], textPainter(s, x, y, size, { track: -0.04 }));
  // the header and footer, knocked out of the flood
  const ko = (pt: Painter) => P.knock(["blue"], pt);
  ko(textPainter(HEAD[0].toUpperCase(), SIDE, HEAD_Y, 27, { track: 0.2 }));
  ko(textPainter("GO", W - SIDE, HEAD_Y, 27, { track: 0.2, align: "right" }));
  ko(rect(SIDE, HEAD_RULE, W - 2 * SIDE, 3));
  ko(rect(SIDE, FOOT_RULE, W - 2 * SIDE, 3));
  ko(textPainter(FOOT[0].toUpperCase(), SIDE, FOOT_Y, 27, { track: 0.2 }));
  ko(textPainter("HAPPY NEW YEAR", W - SIDE, FOOT_Y, 27, { track: 0.2, align: "right" }));
}

// ------------------------------------------------------------------ sheet: year (2 0 / 2 7)
const DIG = { size: 560, cx: [W / 2 - 212, W / 2 + 212], base: [760, 1260] };
const DIGITS = ["2", "0", "2", "7"];
const LINES = {
  size: 74,
  y: [1392, 1470],
  /** the caption hangs from the digits' left ink edge, so 2027 and its two lines read as one block */
  get x() {
    const b = inkBox("2", DIG.size), f = inkBox("F", 74);
    return digitAt(0).x - b.l + f.l;
  },
};
const DOT_R = 34;
const STOP_R = 13;
/** where each digit's ink sits, and where the dot touches down: on the digit's top, like a hand on a stamp */
function digitAt(i: number) {
  const cx = DIG.cx[i % 2], base = DIG.base[i >> 1];
  const b = inkBox(DIGITS[i], DIG.size);
  return { cx, base, x: cx - (b.r - b.l) / 2 + b.l, a: b.a, top: base - b.a };
}
function stopAt() {
  const w = textW("Every one called", LINES.size, 500, -0.025);
  return { x: LINES.x + w + 4 + STOP_R, y: LINES.y[1] - STOP_R };
}
/** the cue dot's path through the year sheet: drop, four stamps, a hop to the full stop */
export function yearDot(f: number): { x: number; y: number; r: number; sx: number; sy: number } {
  const C = CUE.contacts;
  const fps = FPS;
  if (f < C[0]) {
    // dropped from above the sheet (off the top as the sheet lands); touches the first digit's top on the beat
    const d = digitAt(0);
    const t = (f - C[0]) / fps;
    const g = 3700; // px/s^2
    const y = d.top - DOT_R - 0.5 * g * t * t;
    const v = g * -t;
    const s = Math.min(0.2, v / 9000);
    return { x: d.cx, y, r: DOT_R, sx: 1 - s * 0.45, sy: 1 + s };
  }
  for (let i = 0; i < 3; i++) {
    if (f < C[i + 1]) {
      const a = digitAt(i), b = digitAt(i + 1);
      const h = hopPx(f, C[i], C[i + 1], a.cx, a.top - DOT_R, b.cx, b.top - DOT_R, i === 1 ? 110 : 190, fps);
      const sq = squashAt(f, C[i]);
      return { x: h.x, y: h.y, r: DOT_R, sx: h.sx * (1 + 0.75 * sq), sy: h.sy * (1 - sq) };
    }
  }
  const last = digitAt(3), st = stopAt();
  if (f < CUE.stopLand) {
    // waits on the 7 through the first line, then hops to the end of the second, shrinking to a full stop
    const hop0 = CUE.stopLand - 12;
    if (f < hop0) {
      const sq = squashAt(f, C[3]);
      return { x: last.cx, y: last.top - DOT_R, r: DOT_R, sx: 1 + 0.75 * sq, sy: 1 - sq };
    }
    const u = (f - hop0) / 12;
    const r = lerp(DOT_R, STOP_R, EASE.travel(u));
    const h = hopPx(f, hop0, CUE.stopLand, last.cx, last.top - DOT_R, st.x, st.y + STOP_R - r, 36, fps);
    return { x: h.x, y: h.y, r, sx: h.sx, sy: h.sy };
  }
  const d = dropLand((f - CUE.stopLand) / fps, { unit: 0.6, fromPx: 0.01, h1: 18 });
  return { x: st.x, y: st.y, r: STOP_R, sx: d.sx, sy: d.sy };
}
/** a contact squash with a damped jelly afterwards (frames) */
function squashAt(f: number, c: number) {
  const dt = (f - c) / FPS;
  if (dt < 0 || dt > 0.5) return 0;
  return 0.34 * Math.cos(dt * 34) * Math.exp(-dt / 0.07);
}

function sheetYear(P: Press, f: number) {
  // no header here: the top of the sheet belongs to the dot's arcs
  const C = CUE.contacts;
  DIGITS.forEach((s, i) => {
    if (f < C[i]) return;
    const d = digitAt(i);
    const age = f - C[i];
    // the stamp: it bites in a little proud (ink gain), then settles to the plate size
    const k = 1 + 0.05 * Math.exp(-age / 1.6);
    const gain = Math.max(0, 7 - age * 2.4);
    const at = (fn: Painter): Painter => (g) => {
      g.translate(d.cx, d.top);
      g.scale(k, k);
      g.translate(-d.cx, -d.top);
      fn(g);
    };
    const glyph = textPainter(s, d.x, d.base, DIG.size);
    text(P, "grey", s, d.x + 22, d.base + 18, DIG.size, { tint: 0.6 });
    P.draw("violet", at(glyph));
    if (gain > 0)
      P.draw("violet", at((g) => {
        setFont(g, DIG.size, 500, 0);
        g.lineWidth = gain;
        g.lineJoin = "round";
        g.strokeText(s, d.x, d.base);
      }));
  });
  // the two lines, printed by the key drum as it passes
  const [l1, l2] = CUE.lines;
  const p1 = pass(f, l1, LINES.y[0] - 70, LINES.y[0] + 20, 5);
  const p2 = pass(f, l2, LINES.y[1] - 70, LINES.y[1] + 20, 5);
  if (p1 > 0) text(P, "night", "Fifty-two Fridays.", LINES.x, LINES.y[0], LINES.size, { track: -0.025, clipY: p1 });
  if (p2 > 0) text(P, "night", "Every one called", LINES.x, LINES.y[1], LINES.size, { track: -0.025, clipY: p2 });
  // the cue dot
  const dot = yearDot(f);
  if (dot.y > -60)
    P.draw("blue", (g) => {
      g.translate(dot.x, dot.y + dot.r);
      g.scale(dot.sx, dot.sy);
      circ(g, 0, -dot.r, dot.r);
      g.fill();
    });
}

// ------------------------------------------------------------------ sheet: poster (the signature)
export function posterLayout() {
  const place = placeLogo("primary", { width: 760, left: SIDE, top: 470 });
  return { place, tx: place.x + 0.75 * place.k, tsize: 118, t1: 1196, t2: 1314, url: 1472, usize: 34 };
}
function sheetPoster(P: Press, f: number) {
  const L = posterLayout();
  const pl = L.place;
  const t = (f - CUE.strokes0) / FPS;
  const st = { P: [0.0, 0.5], "h-stem": [0.2, 0.46], "h-arch": [0.38, 0.68], "E-top": [0.46, 0.7], "E-bowl": [0.52, 0.9] } as Record<string, [number, number]>;
  const strokes = Object.fromEntries(Object.entries(st).map(([k, [a, b]]) => [k, [a * 0.95, b * 0.95]])) as never;
  const beats = CUE.dots.map((b) => (b - CUE.strokes0) / FPS) as [number, number, number];
  const word: [number, number] = [(CUE.word - CUE.strokes0) / FPS, (CUE.word + 12 - CUE.strokes0) / FPS];
  const pose = drawDropPose(Math.max(0, t), { drawEase: EASE.pen, strokes, beats, word, dropHeight: (pl.dot("P").y + 80) / pl.k });
  const opts = { layout: "primary" as const, x: pl.x, y: pl.y, scale: pl.k, pose };
  // strokes and wordmark on the violet drum, the dots on the blue drum: two separations of the master
  P.draw("violet", (g) => drawCanvas(g, { ...opts, color: "#000", dotColor: "rgba(0,0,0,0)" }));
  P.draw("blue", (g) => drawCanvas(g, { ...opts, color: "rgba(0,0,0,0)", dotColor: "#000" }));
  const c0 = pass(f, CUE.strokes0 - 4, 240, 340, 4);
  if (c0 > 0) {
    label(P, "night", "Happy New Year", SIDE, HEAD_Y, { clipY: c0 });
    label(P, "night", "2027", W - SIDE, HEAD_Y, { clipY: c0, align: "right" });
  }
  const c1 = pass(f, CUE.tag, L.t1 - L.tsize, L.t1 + 30, 4);
  const c2 = pass(f, CUE.tag + 3, L.t2 - L.tsize, L.t2 + 30, 4);
  if (c1 > 0) text(P, "violet", "We compose", L.tx, L.t1, L.tsize, { track: -0.035, clipY: c1 });
  if (c2 > 0) text(P, "violet", "experiences.", L.tx, L.t2, L.tsize, { track: -0.035, clipY: c2 });
  const cu = pass(f, CUE.url, L.url - 40, L.url + 10, 3);
  if (cu > 0) text(P, "night", "purplehatevents.in", L.tx, L.url, L.usize, { track: 0.02, clipY: cu });
}

// ------------------------------------------------------------------ the run
type Off = Record<InkName, [number, number]>;
const BASE: Record<SheetId, Off> = {
  standby: { grey: [-9, 7], violet: [0, 0], blue: [6, -5], night: [-3, 3] },
  three: { grey: [8, -6], violet: [-3, 2], blue: [-6, 6], night: [3, -4] },
  two: { grey: [-7, -7], violet: [4, 4], blue: [7, 2], night: [0, 0] },
  one: { grey: [8, 6], violet: [-2, -3], blue: [-6, 5], night: [3, 2] },
  go: { grey: [-10, 8], violet: [0, 0], blue: [5, -4], night: [0, 0] },
  year: { grey: [7, -6], violet: [-2, 2], blue: [-5, 5], night: [2, -3] },
  poster: { grey: [-34, 22], violet: [0, 0], blue: [30, -26], night: [-22, -16] },
};
/** each sheet lands a little askew on the stack: the last one lands square */
export const SKEW: Record<SheetId, number> = { standby: 0, three: -0.008, two: 0.007, one: -0.006, go: 0.005, year: -0.003, poster: 0 };

export function sheetAt(f: number): SheetId {
  for (const k of SHEET_ORDER) if (f >= SHEETS[k][0] && f < SHEETS[k][1]) return k;
  return "poster";
}
/** the next sheet slides over the last print for FEED frames, landing on its first beat */
export function feedAt(f: number): { prev: SheetId; next: SheetId; u: number } | null {
  for (let i = 1; i < SHEET_ORDER.length; i++) {
    const k = SHEET_ORDER[i], b = SHEETS[k][0];
    if (f >= b - FEED && f < b) return { prev: SHEET_ORDER[i - 1], next: k, u: (f - (b - FEED) + 1) / FEED };
  }
  return null;
}

/** draw one sheet's masters for frame f (f may be outside the sheet's span when it is the incoming/under sheet) */
export function drawSheet(P: Press, sheet: SheetId, fIn: number): { off: Off; seed: number } {
  const [s0, s1] = SHEETS[sheet];
  const f = Math.max(s0 - 1, Math.min(s1 - 1, fIn));
  const seed = Math.floor(fIn / 2) + 1 + SHEET_ORDER.indexOf(sheet) * 1000;
  marks(P, sheet === "poster");
  if (sheet === "standby") sheetStandby(P, f);
  else if (sheet === "three" || sheet === "two" || sheet === "one") sheetCount(P, sheet, f);
  else if (sheet === "go") sheetGo(P, f);
  else if (sheet === "year") sheetYear(P, f);
  else sheetPoster(P, f);

  const base = BASE[sheet];
  const off = {} as Off;
  (["grey", "violet", "blue", "night"] as InkName[]).forEach((ink, k) => {
    let [x, y] = base[ink];
    let boil = 1.2;
    if (sheet === "poster") {
      // the drums pull into register: a damped settle onto zero, locked from CUE.register
      const t = Math.max(0, (fIn - s0) / FPS);
      const k2 = Math.exp(-t / 0.36) * Math.cos(t * 7);
      x *= k2;
      y *= k2;
      if (fIn >= CUE.register) x = y = boil = 0;
    }
    x += (hash(seed * 17 + k * 3) - 0.5) * 2 * boil;
    y += (hash(seed * 29 + k * 7) - 0.5) * 2 * boil;
    off[ink] = [x, y];
  });
  return { off, seed };
}
