/**
 * PheReel2027W04 "Doors" (Show Call · 01) timeline: 20 s, 30 fps, 120 bpm (one beat = 15 frames, one second = 2 beats).
 * Pure data, no imports, so scripts/phe-cues.mjs can read it with Node and write the cue list for scripts/phe_score.py.
 *
 * The first ten seconds run in real time: frame 0 is 19:29:50, frame 300 is 19:30:00 (doors).
 *
 * Beat sheet
 *   B0-B1   hook: the show clock reads 19:29:50 at full size; the blue cue light blinks beside STANDBY (B0, B1).
 *   B1.6-B3 the clock steps up into the header; the cue sheet builds (rules draw, rows rise, the five toggles draw).
 *           The cue light hops into Q1's toggle and lands on B3 (standby).
 *   B4, 8, 12, 16, 20   GO on every second downbeat (19:29:52, :54, :56, :58, 19:30:00): the blue knob travels and
 *           switches its toggle on; one beat later it hops down to the next cue (standby), leaving a violet knob on.
 *   B20     Q5 Doors GO = 19:30:00 (the hit). Every toggle is on; the knobs pulse up the column.
 *   B21     the doors open: the cue sheet splits down the middle and slides apart. The cue light hops out and lands
 *           as the full stop of "Doors." on B22.
 *   B24-25  "You will never / hear the call."
 *   B29     everything drops away; the full stop leaps up to become the logo's E dot (P, h, E land on B31, B31.5, B32).
 *   B32+    tagline, URL, hold to the end (4 s).
 */
export const FPS = 30;
export const BPM = 120;
export const DURATION = 600; // 20.0 s
const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

/** the cues (from specs/w04.json): GO frames are real time, 19:29:50 + n s */
export const CUES = [
  { q: "Q1", dept: "Lighting", text: "House to half" },
  { q: "Q2", dept: "Sound", text: "Walk-in music out" },
  { q: "Q3", dept: "Video", text: "LED wall: opener" },
  { q: "Q4", dept: "Stage", text: "Presenter mic live" },
  { q: "Q5", dept: "Front of house", text: "Doors" },
];

export const TL = {
  /** the clock's first second (19:29:50) */
  clockStart: 19 * 3600 + 29 * 60 + 50,
  blinks: [B(0), B(1)] as number[], // 0, 15: the cue light blinks (hook)
  standbyOut: B(1.4), // 21: "Standby" lifts out
  build: B(1.4), // 21: the clock moves up; the sheet builds under it
  buildDur: 15,
  hopIn: B(1.8), // 27: the cue light leaves the hook (the sheet builds bottom-up behind the rising clock)
  landQ1: B(3), // 45: lands in Q1's toggle (standby)
  go: [B(4), B(8), B(12), B(16), B(20)] as number[], // 60, 120, 180, 240, 300
  travel: 9, // frames of knob travel, ending on the GO beat
  hopOff: 15, // frames after a GO that the dot hops to the next cue
  hopDur: 15, // lands on the beat after
  doors: B(20), // 300: 19:30:00
  ripple: B(20) + 4, // the knobs pulse up the column
  split: B(21), // 315: the doors open, one beat after the hit
  splitDur: 14,
  stopLand: B(22), // 330: the cue light lands as the full stop of "Doors."
  line1: B(24), // 360
  line2: B(25), // 375
  breaths: [B(26.5), B(27.5)] as number[], // the full stop breathes while the line holds
  exitAt: B(29) - 2, // 433: line and word drop away
  heroDepart: B(30) - 3, // 447: the full stop leaps to the E
  beats: [B(31), B(31.5), B(32)] as [number, number, number], // 465, 473, 480: P, h, E land
};

/**
 * Sound cues (seconds) for scripts/phe_score.py. kinds: land | bounce | pop | tick | toggle | whoosh | draw | rise | sign.
 * Key D major, read from its relative minor (the spec's Bm - G - D - A): vi -> IV -> I -> V per cue, the doors on I.
 */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  const goNotes = [5, 6, 7, 8, 9]; // B, C#, D', E', F#' : each call one step higher
  const seconds = Array.from({ length: 10 }, (_, k) => k * FPS).filter((f) => !TL.go.includes(f) && f !== 0);
  return {
    name: "phe-reel-2027-w04",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "D",
    chords: [
      { beat: 0, chord: "VIm7" },
      { beat: 4, chord: "IVmaj7" },
      { beat: 8, chord: "VIm9" },
      { beat: 12, chord: "IVmaj9" },
      { beat: 16, chord: "V6sus" },
      { beat: 20, chord: "Imaj9" },
      { beat: 22, chord: "VIm7" },
      { beat: 24, chord: "IVmaj9" },
      { beat: 29, chord: "Vsus" },
      { beat: 31, chord: "Imaj9" },
    ],
    plucks: { from: 20, to: 29, every: 0.5, v: 0.26 },
    cues: [
      // the show clock: one tick per second until doors
      { t: 0, kind: "tick", v: 0.5, pan: -0.2 },
      ...seconds.map((f) => ({ t: s(f), kind: "tick", v: 0.42, pan: -0.2 })),
      // cue light blinks (hook)
      ...TL.blinks.map((f) => ({ t: s(f + 2), kind: "pop", v: 0.28, pan: -0.3, note: 5 })),
      { t: s(TL.build), kind: "draw", dur: 0.7, v: 0.35, pan: 0 },
      { t: s(TL.hopIn), kind: "whoosh", dur: (TL.landQ1 - TL.hopIn) / FPS, v: 0.25, pan: 0.2 },
      { t: s(TL.landQ1), kind: "land", v: 0.6, pan: 0.45, note: 2, bounces: { h1: 14, e: 0.3 } },
      // the calls: toggle on each GO, a pitched pop climbing the scale, a hop down to the next standby
      ...TL.go.flatMap((g, i) => [
        { t: s(g), kind: "toggle", v: 0.85 + i * 0.03, pan: 0.45 },
        { t: s(g), kind: "pop", v: 0.55, pan: 0.45, note: goNotes[i] },
        ...(i < 4
          ? [
              { t: s(g + TL.hopOff), kind: "whoosh", dur: TL.hopDur / FPS, v: 0.16, pan: 0.4 },
              { t: s(g + TL.hopOff + TL.hopDur), kind: "land", v: 0.45, pan: 0.45, note: goNotes[i] - 3 },
              { t: s(g + 45), kind: "tick", v: 0.16, pan: 0.45 },
            ]
          : []),
      ]),
      // 19:30:00, doors: the hit
      { t: s(TL.doors), kind: "land", v: 1, pan: 0, note: 0 },
      { t: s(TL.doors), kind: "sign", v: 0.55 },
      ...[0, 1, 2, 3, 4].map((k) => ({ t: s(TL.ripple + k * 2), kind: "bounce", v: 0.3, pan: 0.45, note: 7 + k })),
      { t: s(TL.split - 4), kind: "whoosh", dur: (TL.splitDur + 4) / FPS, v: 0.55, pan: 0 },
      { t: s(TL.split), kind: "whoosh", dur: (TL.stopLand - TL.split) / FPS, v: 0.2, pan: -0.2 },
      { t: s(TL.stopLand), kind: "land", v: 0.85, pan: 0.1, note: 4, bounces: { h1: 20, e: 0.3 } },
      { t: s(TL.line1), kind: "rise", dur: 0.4, v: 0.24, pan: -0.1 },
      { t: s(TL.line2), kind: "rise", dur: 0.4, v: 0.2, pan: 0.1 },
      ...TL.breaths.map((f) => ({ t: s(f + 6), kind: "tick", v: 0.14, pan: 0.3 })),
      { t: s(TL.exitAt), kind: "whoosh", dur: 0.45, v: 0.42, pan: 0 },
      { t: s(TL.beats[0] - 14), kind: "draw", dur: 0.6, v: 0.45, pan: -0.3 },
      { t: s(TL.heroDepart), kind: "whoosh", dur: (TL.beats[2] - TL.heroDepart) / FPS, v: 0.28, pan: 0.2 },
      { t: s(TL.beats[0]), kind: "land", v: 1, pan: -0.35, note: 0, bounces: { h1: 42, e: 0.36 } },
      { t: s(TL.beats[1]), kind: "land", v: 1, pan: 0, note: 2, bounces: { h1: 42, e: 0.36 } },
      { t: s(TL.beats[2]), kind: "land", v: 1, pan: 0.35, note: 4 },
      { t: s(TL.beats[2]), kind: "sign", v: 0.8 },
      { t: s(TL.beats[2] + 2), kind: "rise", dur: 0.4, v: 0.4, pan: 0 },
      { t: s(TL.beats[2] + 8), kind: "tick", v: 0.3, pan: -0.3 },
    ],
  };
}
