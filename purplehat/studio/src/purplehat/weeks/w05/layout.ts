/**
 * Staircase: page layout (engraving) for 9:16, in px from the staff space `s`, the way the score medium engraves
 * (mediums/score/layout.ts): staff lines 0.085 s, noteheads 0.95 s tall, ledger lines 0.13 s.
 *
 * Two systems carry the staircase (bars 1-2 and 3-4) with their note columns aligned, so the second flight sits
 * exactly over the first; the coda staff below is scaled so its top and bottom lines run through the PhE mark's top
 * strokes and its dots (the score medium's MARK_TOP / MARK_SPACE), and the mark is written into it.
 */
import { GEOMETRY } from "../../../phe/Logo";
import { MARK_SPACE, MARK_TOP, yOf, type Sys } from "../../mediums/score/layout";
import { NOTES, TOP, DOTS, MARK_OF, beatF, contactBeat, markBeat, FALL, T, REBOUND, type Note } from "./timeline";

export const W = 1080;
export const H = 1920;
export const S = 40;
const CLEF_W = 664 / 250; // spaces
const SHARP_W = (412 / 250) * 0.86;
const TS_W = (633 / 250) * 0.5;
export const HEAD_W = 0.967 * S;
/** a dot standing on a notehead touches it this far above the note's centre */
export const HEAD_TOP = 0.47 * S;

export interface NoteGeo {
  n: Note;
  sys: number;
  x: number;
  y: number;
  ledgers: number[];
  frame: number;
}

export interface Page {
  s: number;
  systems: Sys[];
  notes: NoteGeo[];
  barlines: { x: number; sys: number; frame: number; final?: boolean }[];
  /** header x positions per system */
  head: { clefX: number; keyX: number; tsX: number }[];
  mark: { x: number; y: number; k: number; w: number; h: number };
  /** dot radius (the mark's own dot, at coda scale) */
  R: number;
  /** dot targets in the mark (centres) */
  markDot: { x: number; y: number }[];
  tempo: { x: number; baseline: number };
  dynP: { x: number; y: number };
  end: { scale: number; cy: number; tagLines: string[] };
}

export function makePage(): Page {
  const s = S;
  const x0 = 50, x1 = W - 50;
  const tops = [580, 1000];
  const clefX = x0 + 0.5 * s;
  const keyX = clefX + CLEF_W * s + 0.55 * s;
  const tsX = keyX + 2 * SHARP_W * s - 0.1 * s + 0.6 * s;
  const ms = tsX + TS_W * s + 0.5 * s;
  const PADL = 0.9 * s, PADR = 0.55 * s;
  const u = (x1 - ms - 2 * (PADL + PADR)) / 8;
  const bw = PADL + 4 * u + PADR;
  const systems: Sys[] = tops.map((top, si) => ({
    key: `s${si}`,
    top,
    x0,
    x1,
    clef: true,
    timeSig: si === 0,
    rule: T.rule[si],
    bars: [0, 1].map((b) => ({ x0: ms + b * bw, x1: ms + (b + 1) * bw, beat0: si * 8 + b * 4, unit: u })),
  }));
  const head = systems.map(() => ({ clefX, keyX, tsX }));

  // coda: clef + the mark + final barline, centred
  const k = s / MARK_SPACE;
  const markW = GEOMETRY.width * k;
  const codaTop = 1320;
  const codaLen = 0.5 * s + CLEF_W * s + 1.4 * s + markW + 1.3 * s + 0.9 * s;
  const cx0 = (W - codaLen) / 2;
  systems.push({ key: "coda", top: codaTop, x0: cx0, x1: cx0 + codaLen, clef: true, timeSig: false, coda: true, rule: T.rule[2], bars: [] });
  head.push({ clefX: cx0 + 0.5 * s, keyX: 0, tsX: 0 });
  const markX = cx0 + 0.5 * s + CLEF_W * s + 1.4 * s;
  const mark = { x: markX, y: codaTop - MARK_TOP * k, k, w: markW, h: GEOMETRY.height * k };
  const D = Object.fromEntries(GEOMETRY.dots.map((d) => [d.id, d]));
  const markDot = MARK_OF.map((id) => ({ x: mark.x + D[id].x * k, y: mark.y + D[id].y * k }));
  const R = GEOMETRY.rd * k;

  // notes
  const notes: NoteGeo[] = NOTES.map((n) => {
    const si = n.beat < 8 ? 0 : 1;
    const sy = systems[si];
    const bar = sy.bars.find((b) => n.beat >= b.beat0 && n.beat < b.beat0 + 4)!;
    const x = bar.x0 + PADL + (n.beat - bar.beat0) * u + HEAD_W / 2;
    const y = yOf(sy, s, n.step);
    const ledgers: number[] = [];
    for (let st = 10; st <= n.step; st += 2) ledgers.push(yOf(sy, s, st));
    for (let st = -2; st >= n.step; st -= 2) ledgers.push(yOf(sy, s, st));
    return { n, sys: si, x, y, ledgers, frame: beatF(n.beat) };
  });

  const barlines: Page["barlines"] = [];
  systems.slice(0, 2).forEach((sy, si) =>
    sy.bars.forEach((b, bi) => barlines.push({ x: si === 0 && bi === 1 ? b.x1 : b.x1, sys: si, frame: beatF(b.beat0 + 3) + 12 })),
  );
  barlines.push({ x: systems[2].x1 - 0.9 * s, sys: 2, frame: T.codaBar, final: true });

  const s0 = systems[0];
  const tempo = { x: 90, baseline: s0.top - 2.3 * s };
  const dynP = { x: notes[0].x - 0.3 * s, y: s0.top + 4 * s + 2.1 * s };

  return { s, systems, notes, barlines, head, mark, R, markDot, tempo, dynP, end: { scale: 1.16, cy: 760, tagLines: ["We compose", "experiences."] } };
}

// ------------------------------------------------------------------ the dots

export interface DotState {
  x: number;
  /** contact point (bottom of the dot) */
  y: number;
  sx: number;
  sy: number;
  lit: boolean;
  /** resting in the mark */
  home: boolean;
}

const contactSquash = (frame: number, f: number, hold = 3) => {
  const dt = frame - f;
  return dt >= 0 && dt < hold ? Math.sin((Math.PI * (dt + 0.5)) / hold) : 0;
};
const settle = (frame: number, f: number) => {
  const dt = (frame - f) / 30;
  return dt >= 0 && dt < 0.6 ? -0.3 * Math.sin((2 * Math.PI * dt) / 0.2) * Math.exp(-dt / 0.11) : 0;
};
const sq = (q: number) => ({ sx: 1 + 0.75 * q, sy: 1 - q });
/** ballistic hop between contact points (y down), apex px above the higher end; returns pos + vertical speed */
function hop(frame: number, f0: number, f1: number, ax: number, ay: number, bx: number, by: number, apex: number) {
  const u = Math.max(0, Math.min(1, (frame - f0) / (f1 - f0)));
  const k = ay - (Math.min(ay, by) - apex), d = by - ay;
  const b = -2 * (k + Math.sqrt(k * k + k * d)), c = d - b;
  return { x: ax + (bx - ax) * u, y: ay + b * u + c * u * u, vy: ((b + 2 * c * u) / (f1 - f0)) * 30 };
}
/**
 * A swoop between two contacts that are far apart (the carriage return to system 2, the fall into the mark):
 * the dot steps off the end of the step, drops through the gap below it, crosses and comes down onto the target
 * from above (a cubic: drop, cross, land). Time eases in like a fall and keeps its speed into the contact.
 */
function swoop(frame: number, f0: number, f1: number, a: { x: number; y: number }, b: { x: number; y: number }, drop: number, over: number, side = 40) {
  const P = (u: number) => {
    const t = Math.max(0, Math.min(1, u));
    const w = 0.35 * t + 0.39 * t * t * (3 - 2 * t) + 0.26 * t * t; // eases in, arrives with speed (w(1) = 1)
    const p1 = { x: a.x + 34, y: a.y + drop }, p2 = { x: b.x + side, y: b.y - over };
    const m = 1 - w;
    return {
      x: m * m * m * a.x + 3 * m * m * w * p1.x + 3 * m * w * w * p2.x + w * w * w * b.x,
      y: m * m * m * a.y + 3 * m * m * w * p1.y + 3 * m * w * w * p2.y + w * w * w * b.y,
    };
  };
  const u = (frame - f0) / (f1 - f0), du = 0.5 / (f1 - f0);
  const p = P(u), q0 = P(u - du), q1 = P(u + du);
  return { x: p.x, y: p.y, vy: (q1.y - q0.y) * 30 };
}
const stretch = (vy: number) => {
  const s = Math.min(0.2, Math.abs(vy) / 9000);
  return { sx: 1 - 0.45 * s, sy: 1 + s };
};

/** the contact point on step k (a dot stands on the notehead) */
export const stepPoint = (p: Page, k: number) => ({ x: p.notes[k].x + 0.04 * S, y: p.notes[k].y - HEAD_TOP });

export function dotAt(p: Page, i: number, frame: number): DotState | null {
  const R = p.R;
  const first = beatF(contactBeat(i, 0));
  const s0 = stepPoint(p, 0);
  // entry: falls in from above the frame
  if (frame < first) {
    // the blue dot is already falling on the first frame; the other two drop in from above the page
    const f0 = first - (i === 0 ? 30 : 16);
    if (frame < f0) return null;
    const h = hop(frame, f0, first, s0.x, s0.y - (i === 0 ? 551 : 760), s0.x, s0.y, 0);
    return { x: h.x, y: h.y, ...stretch(h.vy), lit: true, home: false };
  }
  const topF = beatF(contactBeat(i, TOP));
  if (frame < topF) {
    const k = Math.min(TOP - 1, Math.floor((frame - BEAT(i)) / 20));
    const fa = beatF(contactBeat(i, k)), fb = beatF(contactBeat(i, k + 1));
    const a = stepPoint(p, k), b = stepPoint(p, k + 1);
    // in contact for the first frames of the beat: squash about the contact point
    const q = 0.34 * contactSquash(frame, fa, 4);
    if (q > 0) return { x: a.x, y: a.y, ...sq(q), lit: true, home: false };
    const h = k === 7 ? swoop(frame, fa + 2, fb, a, b, 200, 190) : hop(frame, fa + 2, fb, a.x, a.y, b.x, b.y, 30);
    return { x: h.x, y: h.y, ...stretch(h.vy), lit: true, home: false };
  }
  // the fall into the mark
  const land = beatF(markBeat(i));
  const md = p.markDot[i];
  const target = { x: md.x, y: md.y + R };
  if (frame < land) {
    const a = stepPoint(p, TOP);
    const q = 0.34 * contactSquash(frame, topF, 4);
    if (q > 0) return { x: a.x, y: a.y, ...sq(q), lit: true, home: false };
    // each dot comes down outside the mark's strokes: P from the left, h through the gap after its arch, E from the right
    const h = swoop(frame, topF + 2, land, a, target, 300, 280, [-90, 70, 80][i]);
    return { x: h.x, y: h.y, ...stretch(h.vy), lit: true, home: false };
  }
  // landed: squash, one small rebound, jelly settle
  const rb = REBOUND.frames;
  if (frame < land + rb) {
    const q = 0.36 * contactSquash(frame, land, 4);
    if (q > 0) return { x: target.x, y: target.y, ...sq(q), lit: true, home: true };
    const h = hop(frame, land + 2, land + rb, target.x, target.y, target.x, target.y, REBOUND.px);
    return { x: h.x, y: h.y, ...stretch(h.vy), lit: true, home: true };
  }
  const q = 0.22 * contactSquash(frame, land + rb, 3) + settle(frame, land + rb + 3);
  return { x: target.x, y: target.y, ...sq(q), lit: true, home: true };
}
const BEAT = (i: number) => beatF(contactBeat(i, 0));

/** first frame each dot is home (for the cover and QA) */
export const homeFrame = (i: number) => beatF(markBeat(i));
export { DOTS, FALL };
