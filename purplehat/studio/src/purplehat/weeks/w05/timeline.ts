/**
 * PheWeek-05 · Dot Study 01 · "Staircase". One clock, import-free, read by the film (Staircase.tsx) and by the
 * sound (tools/cues.mjs -> score.py), so every contact lands on the sample it sounds on.
 *
 * The piece: 4 bars of 4/4 at 90 bpm in D major. The melody is a staircase: a two-octave D major scale, one step
 * a beat, written by the blue dot as it climbs (D4 -> D6, the top step a half note). Two violet dots follow, a beat
 * apart: a three-voice canon at the octave (each dot plays the step it lands on, in its own register).
 * From the top step each dot falls down the page into the coda staff, where the pen has written the PhE mark:
 * blue -> P, then h, then E, one beat apart, on IV - V - I.
 */

export const FPS = 30;
export const BPM = 90;
/** frames per beat */
export const FPB = (60 / BPM) * FPS; // 20
/** frame of beat 0 (bar 1, beat 1): the first contact */
export const BEAT0 = 20;
export const beatF = (b: number) => Math.round(BEAT0 + b * FPB);

/** diatonic steps above E4 (the bottom line of the treble staff), D major */
export const STEP_MIDI = (step: number) => {
  const scale = [64, 66, 67, 69, 71, 73, 74]; // E F# G A B C# D
  const o = Math.floor(step / 7);
  return scale[((step % 7) + 7) % 7] + 12 * o;
};

export interface Note {
  /** index on the staircase */
  k: number;
  /** diatonic step (E4 = 0) */
  step: number;
  /** beat it is written on (0-based, 4 per bar) */
  beat: number;
  /** length in beats */
  dur: number;
}

/** D4 E4 F#4 G4 | A4 B4 C#5 D5 | E5 F#5 G5 A5 | B5 C#6 D6 (half) */
export const NOTES: Note[] = Array.from({ length: 15 }, (_, k) => ({ k, step: k - 1, beat: k, dur: k === 14 ? 2 : 1 }));
export const TOP = 14;
/** the three dots; dot i is a beat behind dot i-1. Dot 0 is the blue one. */
export const DOTS = [0, 1, 2] as const;
export const MARK_OF = ["P", "h", "E"] as const;
/** beat dot i lands on step k */
export const contactBeat = (i: number, k: number) => k + i;
/** dot i leaves the top step on contactBeat(i, TOP) and lands in the mark FALL beats later */
export const FALL = 2;
export const markBeat = (i: number) => contactBeat(i, TOP) + FALL;

/** chord plan (beats, root midi, chord tones above root) */
export const CHORDS: { beat: number; root: number; tones: number[]; name: string }[] = [
  { beat: 0, root: 50, tones: [0, 7, 11, 16], name: "Dmaj7" },
  { beat: 4, root: 47, tones: [0, 7, 10, 15], name: "Bm7" },
  { beat: 8, root: 43, tones: [0, 7, 11, 16], name: "Gmaj7" },
  { beat: 12, root: 45, tones: [0, 7, 12, 16, 18], name: "A6" },
  // the fall: the dominant holds its breath
  { beat: 14, root: 45, tones: [0, 7, 10, 14, 17], name: "A9sus4" },
  // landings: IV - V - I
  { beat: 16, root: 43, tones: [0, 7, 11, 14, 16], name: "Gmaj9" },
  { beat: 17, root: 45, tones: [0, 7, 10, 16, 19], name: "A7" },
  { beat: 18, root: 38, tones: [0, 7, 12, 16, 19, 26], name: "D(add9)" },
];

/** the film's clock, in frames */
export const T = {
  /** five-nib pen (rastrum) rules the staves: system 1, system 2, coda */
  rule: [
    [-9, 11],
    [6, 30],
    [16, 40],
  ] as [number, number][],
  clefs: [-3, 22, 32],
  keys: [3, 25],
  timeSig: 7,
  title: 66,
  /** dynamics + hairpin */
  dynP: 26,
  /** the pen writes the PhE mark into the coda staff */
  markDraw: beatF(11), // 240
  /** final barline of the coda */
  codaBar: beatF(13) + 4,
  /** the page is taken back (staves pulled left to right, title out) */
  lift: [beatF(18) + 8, 28] as [number, number], // 388
  /** camera settles on the mark */
  camera: [beatF(18) + 12, 46] as [number, number],
  tagline: beatF(18) + 52, // 432
  url: beatF(18) + 66,
  end: 540,
};
export const DURATION = T.end;

/** small rebound after each mark landing (the brand's dots bounce at most twice) */
export const REBOUND = { frames: 9, px: 22 };

/** Sound cues for score.py (seconds). */
export function cues() {
  const s = (f: number) => f / FPS;
  const ev: Record<string, unknown>[] = [];
  T.rule.forEach(([a, b], i) => ev.push({ t: s(Math.max(0, a)), kind: "rastrum", dur: s(b - Math.max(0, a)), v: 0.75 - 0.15 * i }));
  T.clefs.forEach((f, i) => ev.push({ t: s(Math.max(0, f)), kind: "scratch", dur: 0.3, v: i === 0 ? 0.55 : 0.3 }));
  T.keys.forEach((f) => ev.push({ t: s(f), kind: "scratch", dur: 0.18, v: 0.3 }));
  ev.push({ t: s(T.timeSig), kind: "scratch", dur: 0.2, v: 0.3 });
  // contacts: every dot plays the step it lands on, in its own register
  DOTS.forEach((i) => {
    NOTES.forEach((n) => {
      const t = s(beatF(contactBeat(i, n.k)));
      const midi = STEP_MIDI(n.step) - 12 * i;
      const grow = n.k / TOP;
      const len = n.k === TOP ? 2 : 1;
      ev.push({ t, kind: "note", voice: i, midi, dur: len * (60 / BPM), v: [0.78, 0.6, 0.62][i] * (0.72 + 0.4 * grow), k: n.k });
      if (i === 0) ev.push({ t, kind: "tap", v: 0.45 });
    });
    // the fall
    ev.push({ t: s(beatF(contactBeat(i, TOP))) + 0.05, kind: "air", dur: (FALL * 60) / BPM, v: 0.5 });
    const land = beatF(markBeat(i));
    ev.push({ t: s(land), kind: "land", id: MARK_OF[i], midi: [74, 78, 81][i], v: [0.85, 0.85, 1][i] });
    ev.push({ t: s(land + REBOUND.frames), kind: "rebound", midi: [74, 78, 81][i] + 12, v: 0.35 });
  });
  ev.push({ t: s(T.markDraw), kind: "pen", dur: 1.6, v: 0.8 });
  ev.push({ t: s(T.lift[0]), kind: "lift", dur: s(T.lift[1]), v: 0.55 });
  return {
    duration: s(T.end),
    bpm: BPM,
    beat0: s(BEAT0),
    chords: CHORDS.map((c) => ({ ...c, t: s(beatF(c.beat)) })),
    cues: ev.sort((a, b) => (a.t as number) - (b.t as number)),
  };
}
