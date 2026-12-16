/**
 * Score: page layout (engraving) for each aspect. Everything is computed in px from the staff space `s`, the way
 * an engraver works: staff lines 0.085 s, stems 0.12 s, beams 0.5 s, stems 3.5 s long, slurs 0.1 -> 0.22 s thick
 * (Petaluma's engraving defaults, slightly finer for a pen on paper).
 *
 * The coda staff is scaled so its top and bottom lines coincide with the PhE mark's own top strokes (y 12.6 units)
 * and its baseline (dots and bowls, y 147.09): the mark is written into the staff, not laid over it.
 */
import { GEOMETRY } from "../../../phe/Logo";
import { NOTES, T, beatF, type DotId, type Note, noteFrame } from "./timeline";

export type Aspect = "9x16" | "16x9";

export interface Sys {
  key: string;
  top: number;
  x0: number;
  x1: number;
  clef: boolean;
  timeSig: boolean;
  /** bars on this system: x range + first beat */
  bars: { x0: number; x1: number; beat0: number; unit: number }[];
  /** frame the rastrum rules it */
  rule: [number, number];
  /** a short final system (the coda): staff only as long as its music */
  coda?: boolean;
}

export interface NoteGeo {
  i: number;
  n: Note;
  sys: number;
  x: number;
  y: number;
  up: boolean;
  /** stem x and tip y */
  sx: number;
  tip: number;
  frame: number;
  dot: DotId;
}

export interface Beam {
  a: number;
  b: number;
  /** beam edge line at the stem tips */
  x0: number;
  y0: number;
  x1: number;
  y1: number;
  up: boolean;
  frame: number;
}

export interface Slur {
  d: string;
  /** centre line for the pen mask */
  c: string;
  from: number;
  to: number;
  /** note x positions + frames for the pen to follow */
  track: { x: number; f: number }[];
  x0: number;
  x1: number;
}

export interface Page {
  W: number;
  H: number;
  s: number;
  systems: Sys[];
  notes: NoteGeo[];
  beams: Beam[];
  slurs: Slur[];
  barlines: { x: number; sys: number; frame: number; final?: boolean }[];
  /** the mark in the coda: px of logo origin + px per unit */
  mark: { x: number; y: number; k: number; w: number; h: number };
  /** end framing: camera scale + where the mark's centre lands; text baselines */
  end: { scale: number; cx: number; cy: number; tagBaseline: number; urlBaseline: number; tagLines: string[]; tagRole: "h2" | "h3" };
  labels: { left: { x: number; baseline: number }; right: { x: number; baseline: number } };
  tempo: { x: number; baseline: number };
  dyn: { x: number; y: number };
  hairpin: { x0: number; x1: number; y: number; f0: number; f1: number } | null;
}

/** the staff lines of the mark's geometry: top line through the P / E top strokes, bottom line through the dots */
export const MARK_TOP = (12.0 + 13.26) / 2;
export const MARK_BASE = 147.09;
export const MARK_SPACE = (MARK_BASE - MARK_TOP) / 4;

const CLEF_W = 664 / 250; // spaces
const TS_W = (633 / 250) * 0.5;

export const yOf = (sys: Sys, s: number, step: number) => sys.top + 4 * s - (step * s) / 2;

export function makePage(aspect: Aspect): Page {
  const W = aspect === "9x16" ? 1080 : 1920;
  const H = aspect === "9x16" ? 1920 : 1080;
  const s = aspect === "9x16" ? 40 : 34;
  const k = s / MARK_SPACE;
  const markW = GEOMETRY.width * k;

  // ---- systems
  const systems: Sys[] = [];
  const musicStart = (x0: number, clef: boolean, ts: boolean) => x0 + (clef ? 0.5 * s + CLEF_W * s : 0) + (ts ? 0.7 * s + TS_W * s : 0) + 0.3 * s;
  // proportional spacing (engraver's rule of thumb): a quarter takes 3 units, an eighth 2
  const units = (n: Note) => (n.dur >= 1 ? 3 : 2);
  const barUnits = (b: number) => NOTES.filter((n) => n.beat >= b * 4 && n.beat < b * 4 + 4).reduce((a, n) => a + units(n), 0);
  const PADL = 1.0 * s, PADR = 0.7 * s;
  const buildBars = (ms: number, x1: number, bars: number[]) => {
    const tot = bars.reduce((a, b) => a + barUnits(b), 0);
    const unit = (x1 - ms - bars.length * (PADL + PADR)) / tot;
    let x = ms;
    return bars.map((b) => {
      const w = barUnits(b) * unit + PADL + PADR;
      const bar = { x0: x, x1: x + w, beat0: b * 4, unit };
      x += w;
      return bar;
    });
  };
  if (aspect === "9x16") {
    const x0 = 50, x1 = W - 50;
    const tops = [520, 900];
    [[0, 1], [2, 3]].forEach((bars, si) => {
      const ms = musicStart(x0, true, si === 0);
      systems.push({ key: `s${si}`, top: tops[si], x0, x1, clef: true, timeSig: si === 0, rule: T.rule[si], bars: buildBars(ms, x1, bars) });
    });
  } else {
    const x0 = 110, x1 = W - 110;
    const ms = musicStart(x0, true, true);
    systems.push({ key: "s0", top: 300, x0, x1, clef: true, timeSig: true, rule: [T.rule[0][0], T.rule[0][1] + 6], bars: buildBars(ms, x1, [0, 1, 2, 3]) });
  }
  // coda: clef + the mark + final barline, centred on the page
  const codaTop = aspect === "9x16" ? 1250 : 620;
  const codaLen = 0.5 * s + CLEF_W * s + 1.4 * s + markW + 1.3 * s + 0.9 * s;
  const cx0 = (W - codaLen) / 2;
  const coda: Sys = { key: "coda", top: codaTop, x0: cx0, x1: cx0 + codaLen, clef: true, timeSig: false, coda: true, rule: aspect === "9x16" ? T.rule[2] : [T.rule[1][0] + 4, T.rule[1][1] + 4], bars: [] };
  systems.push(coda);
  const markX = cx0 + 0.5 * s + CLEF_W * s + 1.4 * s;
  // logo origin so that unit y MARK_TOP sits on the top line
  const mark = { x: markX, y: codaTop - MARK_TOP * k, k, w: markW, h: GEOMETRY.height * k };

  // ---- notes
  const notes: NoteGeo[] = [];
  const headW = 0.967 * s; // Petaluma noteheadBlack scaled to 0.95 s tall
  NOTES.forEach((n, i) => {
    const si = systems.findIndex((sy) => !sy.coda && sy.bars.some((b) => n.beat >= b.beat0 && n.beat < b.beat0 + 4));
    const sy = systems[si];
    const bar = sy.bars.find((b) => n.beat >= b.beat0 && n.beat < b.beat0 + 4)!;
    const before = NOTES.filter((m) => m.beat >= bar.beat0 && m.beat < n.beat).reduce((a, m) => a + units(m), 0);
    const x = bar.x0 + PADL + before * bar.unit + headW / 2;
    const y = yOf(sy, s, n.step);
    const up = n.step < 4;
    const sx = up ? x + headW / 2 - 0.06 * s : x - headW / 2 + 0.06 * s;
    const tip = up ? y - 3.5 * s : y + 3.5 * s;
    notes.push({ i, n, sys: si, x, y, up, sx, tip, frame: noteFrame(n), dot: "P" });
  });

  // condense targets: thirds of the music span (across systems) -> P, h, E
  const xs = notes.map((g) => g.x);
  const lo = Math.min(...xs), hi = Math.max(...xs);
  notes.forEach((g) => {
    const u = (g.x - lo) / (hi - lo);
    g.dot = u < 0.36 ? "P" : u < 0.7 ? "h" : "E";
  });

  // ---- beams: consecutive eighth pairs
  const beams: Beam[] = [];
  for (let i = 0; i + 1 < notes.length; i++) {
    const a = notes[i], b = notes[i + 1];
    if (a.n.dur === 0.5 && b.n.dur === 0.5 && Math.floor(a.n.beat) === Math.floor(b.n.beat)) {
      // direction by the note furthest from the middle line
      const up = Math.abs(a.n.step - 4) >= Math.abs(b.n.step - 4) ? a.n.step < 4 : b.n.step < 4;
      for (const g of [a, b]) {
        g.up = up;
        g.sx = up ? g.x + headW / 2 - 0.06 * s : g.x - headW / 2 + 0.06 * s;
      }
      const slope = Math.max(-0.12, Math.min(0.12, (b.y - a.y) / (b.sx - a.sx))) * 0.6;
      const L = 3.4 * s;
      // place the beam line so both stems are at least L long
      const ref = up ? Math.min(a.y - L, b.y - L - slope * (b.sx - a.sx)) : Math.max(a.y + L, b.y + L - slope * (b.sx - a.sx));
      const y0 = ref, y1 = ref + slope * (b.sx - a.sx);
      a.tip = y0;
      b.tip = y1;
      beams.push({ a: i, b: i + 1, x0: a.sx, y0, x1: b.sx, y1, up, frame: b.frame });
      i++;
    }
  }

  // ---- slurs: one phrase mark per system, above, drawn by the pen as the phrase plays
  const slurs: Slur[] = [];
  systems.forEach((sy, si) => {
    const ns = notes.filter((g) => g.sys === si);
    if (!ns.length) return;
    const top = (g: NoteGeo) => Math.min(g.y - 0.55 * s, g.up ? g.tip : g.y);
    const first = ns[0], last = ns[ns.length - 1];
    const xA = first.x - 0.1 * s, xB = last.up ? last.sx + 0.2 * s : last.x + 0.2 * s;
    const yA = top(first) - 0.7 * s, yB = top(last) - 0.7 * s;
    const minY = Math.min(...ns.map(top)) - 0.75 * s;
    // cubic with controls at 1/4, 3/4: peak ~= 0.25*ends + 0.75*ctrl
    const cy = (minY - 0.125 * (yA + yB)) / 0.75;
    const c1x = xA + (xB - xA) * 0.22, c2x = xA + (xB - xA) * 0.78;
    const mid = 0.22 * s, end = 0.1 * s;
    const c = `M${xA} ${yA}C${c1x} ${cy} ${c2x} ${cy} ${xB} ${yB}`;
    // crescent: outer and inner offsets (thicker in the middle, fine at the tips)
    const d = `M${xA} ${yA - end / 2}C${c1x} ${cy - mid} ${c2x} ${cy - mid} ${xB} ${yB - end / 2}L${xB} ${yB + end / 2}C${c2x} ${cy + mid * 0.2} ${c1x} ${cy + mid * 0.2} ${xA} ${yA + end / 2}Z`;
    slurs.push({ d, c, from: first.frame, to: last.frame + 6, track: ns.map((g) => ({ x: g.x, f: g.frame })), x0: xA, x1: xB });
  });

  // ---- barlines
  const barlines: Page["barlines"] = [];
  systems.forEach((sy, si) => {
    sy.bars.forEach((b) => barlines.push({ x: b.x1, sys: si, frame: beatF(b.beat0 + 4) - 5 }));
  });
  const codaIdx = systems.length - 1;
  barlines.push({ x: coda.x1 - 0.9 * s, sys: codaIdx, frame: T.markDraw + 24, final: true });

  // ---- type positions
  const SIDE = aspect === "9x16" ? 90 : 120;
  const labels = aspect === "9x16"
    ? { left: { x: SIDE, baseline: 288 }, right: { x: W - SIDE, baseline: 288 } }
    : { left: { x: SIDE, baseline: 112 }, right: { x: W - SIDE, baseline: 112 } };
  const s0 = systems[0];
  const tempo = { x: Math.max(s0.x0 + 0.3 * s, SIDE - 0.15 * s), baseline: s0.top - 2.3 * s };
  const n0 = notes[0];
  const dyn = { x: n0.x - 0.5 * s, y: s0.top + 4 * s + 2.6 * s };
  // crescendo hairpin under bar 2 (towards the blue note)
  const b2 = s0.bars[1];
  const hairpin = b2 ? { x0: b2.x0 + 1.0 * s + 5 * b2.unit, x1: b2.x1 - 0.5 * s, y: s0.top + 4 * s + 2.2 * s, f0: beatF(5), f1: beatF(7.75) } : null;
  if (hairpin && aspect === "16x9") {
    // single system: run it across bar 2 into bar 3's blue note
    const sp = notes.find((g) => g.n.spark)!;
    hairpin.x1 = sp.x - 0.8 * s;
  }

  const end = aspect === "9x16"
    ? { scale: 1.16, cx: W / 2, cy: 760, tagBaseline: 1080, urlBaseline: 1920 - 420 - 56, tagLines: ["We compose", "experiences."], tagRole: "h2" as const }
    : { scale: 1.3, cx: W / 2, cy: 420, tagBaseline: 700, urlBaseline: 880, tagLines: ["We compose experiences."], tagRole: "h2" as const };

  return { W, H, s, systems, notes, beams, slurs, barlines, mark, end, labels, tempo, dyn, hairpin };
}

/** hop schedule for the condense (melody order) */
export function hopSchedule(page: Page) {
  const ink = page.notes.filter((g) => !g.n.spark);
  return ink.map((g, k) => {
    const f0 = Math.round(T.hops.start + k * T.hops.stagger);
    return { g, f0, f1: f0 + T.hops.dur };
  });
}
