/**
 * Score: the music and the clock. One file, import-free, read by the film (Score.tsx) and by the sound
 * (tools/cues.mjs -> tools/synth.py), so every pen touch, notehead and hop lands on the sample it sounds on.
 *
 * The piece: 4 bars of 4/4 at 120 bpm in C major, an original 21-note melody on a treble staff, then a coda bar
 * whose notation is the PhE mark itself (three notes on the bottom line, E4). One note, the G5 at the top of
 * the phrase (bar 3, beat 1), is written in Electric Blue: the spark.
 */

export const FPS = 30;
export const BPM = 120;
/** frames per beat */
export const FPB = (60 / BPM) * FPS; // 15
/** frame of beat 0 (bar 1, beat 1) */
export const BEAT0 = 48;
export const beatF = (b: number) => Math.round(BEAT0 + b * FPB);

/** diatonic steps above E4 (the bottom line of the treble staff): E4 0, F4 1, G4 2 ... F5 8, G5 9 */
export const STEP_MIDI = (step: number) => {
  const scale = [64, 65, 67, 69, 71, 72, 74]; // E F G A B C D
  const o = Math.floor(step / 7);
  return scale[((step % 7) + 7) % 7] + 12 * o;
};

export interface Note {
  /** diatonic step (E4 = 0) */
  step: number;
  /** beat it sounds on (0-based, 4 per bar) */
  beat: number;
  /** length in beats: 1 quarter, 0.5 eighth */
  dur: number;
  /** the blue note */
  spark?: boolean;
}

// G4 C5 D5 E5 C5 | A4 C5 E5 D5 E5 F5 | G5* E5 C5 D5 A4 | D5 C5 B4 A4 G4
export const NOTES: Note[] = [
  { step: 2, beat: 0, dur: 1 },
  { step: 5, beat: 1, dur: 0.5 },
  { step: 6, beat: 1.5, dur: 0.5 },
  { step: 7, beat: 2, dur: 1 },
  { step: 5, beat: 3, dur: 1 },

  { step: 3, beat: 4, dur: 1 },
  { step: 5, beat: 5, dur: 0.5 },
  { step: 7, beat: 5.5, dur: 0.5 },
  { step: 6, beat: 6, dur: 1 },
  { step: 7, beat: 7, dur: 0.5 },
  { step: 8, beat: 7.5, dur: 0.5 },

  { step: 9, beat: 8, dur: 1, spark: true },
  { step: 7, beat: 9, dur: 0.5 },
  { step: 5, beat: 9.5, dur: 0.5 },
  { step: 6, beat: 10, dur: 1 },
  { step: 3, beat: 11, dur: 1 },

  { step: 6, beat: 12, dur: 1 },
  { step: 5, beat: 13, dur: 0.5 },
  { step: 4, beat: 13.5, dur: 0.5 },
  { step: 3, beat: 14, dur: 1 },
  { step: 2, beat: 15, dur: 1 },
];

/** chord plan under the melody (beats, root midi, chord tones above root) */
export const CHORDS: { beat: number; root: number; tones: number[]; name: string }[] = [
  { beat: 0, root: 48, tones: [0, 7, 11, 16], name: "Cmaj7" },
  { beat: 4, root: 45, tones: [0, 7, 10, 15], name: "Am7" },
  { beat: 8, root: 41, tones: [0, 7, 11, 14, 16], name: "Fmaj9" },
  { beat: 10, root: 43, tones: [0, 7, 10, 14], name: "G9sus" },
  { beat: 12, root: 50, tones: [0, 7, 10, 15], name: "Dm7" },
  { beat: 14, root: 43, tones: [0, 5, 7, 10, 14], name: "G7sus" },
  // coda: the pen writes the mark over an open Am9, the notes condense, the blue spark runs IV - V - I
  { beat: 16, root: 45, tones: [0, 7, 10, 14, 15], name: "Am9" },
  { beat: 22, root: 41, tones: [0, 7, 11, 16], name: "Fmaj7" },
  { beat: 23, root: 43, tones: [0, 7, 14, 16], name: "G6/9" },
  { beat: 24, root: 36, tones: [0, 7, 12, 16, 19, 26], name: "C(add9)" },
];

/** the film's clock, in frames */
export const T = {
  /** five-nib pen (rastrum) rules the staves, one system after another */
  rule: [
    [-5, 26],
    [8, 36],
    [18, 44],
  ] as [number, number][],
  clefs: [22, 30],
  timeSig: 32,
  labels: 40,
  tempo: 30,
  /** coda: notation lifts (stems, beams, slurs, marks), pen writes the mark */
  erase: [beatF(16) - 4, 14] as [number, number],
  markDraw: beatF(16), // 288
  /** the notes condense into the mark's three dots: start, stagger (frames), flight (frames) */
  hops: { start: beatF(16) + 20, stagger: 1.8, dur: 17 },
  /** staves are pulled away (left to right) */
  lift: [beatF(16) + 62, 26] as [number, number],
  /** the blue spark runs P -> h -> E, one beat each */
  run: { depart: beatF(22) - 15, P: beatF(22), h: beatF(23), E: beatF(24) },
  /** camera settles on the mark */
  camera: [beatF(16) + 72, 50] as [number, number],
  tagline: beatF(24) + 12,
  url: beatF(24) + 24,
  end: 540,
};
export const DURATION = T.end;

/** absolute frame each note is written (pen touch) */
export const noteFrame = (n: Note) => beatF(n.beat);

/** which mark dot each ink note condenses into (left third of the page -> P, middle -> h, right -> E); set by the layout */
export type DotId = "P" | "h" | "E";

/** Sound cues for tools/synth.py (seconds). */
export function cues() {
  const hopOrder = NOTES.map((n, i) => ({ n, i }))
    .filter((x) => !x.n.spark)
    .map((x, k) => ({ i: x.i, land: Math.round(T.hops.start + k * T.hops.stagger) + T.hops.dur }));
  const s = (f: number) => f / FPS;
  const ev: Record<string, unknown>[] = [];
  T.rule.forEach(([a, b], i) => ev.push({ t: s(a), kind: "rastrum", dur: s(b - a), v: 0.9 - 0.15 * i }));
  T.clefs.forEach((f) => ev.push({ t: s(f), kind: "scratch", dur: 0.35, v: 0.5 }));
  ev.push({ t: s(T.timeSig), kind: "scratch", dur: 0.25, v: 0.35 });
  NOTES.forEach((n) => {
    ev.push({ t: s(noteFrame(n)), kind: "note", midi: STEP_MIDI(n.step) + 12, dur: n.dur * (60 / BPM), v: n.spark ? 1 : 0.8, spark: !!n.spark });
    ev.push({ t: s(noteFrame(n)), kind: "tap", v: 0.5 });
  });
  ev.push({ t: s(T.markDraw), kind: "pen", dur: 0.9, v: 0.9 });
  hopOrder.forEach((h, k) => ev.push({ t: s(h.land), kind: "drop", midi: STEP_MIDI(NOTES[h.i].step) + 24, v: 0.55 + 0.25 * (k / Math.max(1, hopOrder.length - 1)) }));
  ev.push({ t: s(T.lift[0]), kind: "lift", dur: s(T.lift[1]), v: 0.6 });
  (["P", "h", "E"] as const).forEach((id, i) => ev.push({ t: s(T.run[id]), kind: "spark", midi: 76 + (i === 2 ? 12 : 0), v: i === 2 ? 1 : 0.8, id }));
  return {
    duration: s(T.end),
    bpm: BPM,
    beat0: s(BEAT0),
    chords: CHORDS.map((c) => ({ ...c, t: s(beatF(c.beat)) })),
    cues: ev.sort((a, b) => (a.t as number) - (b.t as number)),
  };
}
