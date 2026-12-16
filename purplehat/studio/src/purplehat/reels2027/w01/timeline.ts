/**
 * PheReel2027W01 "2027. Standby... GO." timeline: 14 s, 30 fps, 120 bpm (one beat = 15 frames).
 * Pure data, no imports, so scripts/phe-cues.mjs can read it with Node and write the cue list for scripts/phe_score.py.
 *
 * Beat sheet
 *   B0  "Standby." holds; its full stop is the cue light (blue). It pulses on B1 and B2 (cue ticks).
 *   B3  the call: "Standby" lifts out, "Go." rises at four times the size; the full stop slides and swells into it.
 *   B4  the dot launches out of "Go." (anticipation squash first); "Go" drops away under it.
 *   B5-B8  four contacts on the baseline: each one stamps a digit, 2 . 0 . 2 . 7 (D, F#, A, D').
 *          The dot always lands where the full stop would be, so the fourth contact is the full stop of "2027."
 *   B8+   52 small dots run out under the year (fifty-two Fridays); the line rises on B10 and B11.
 *   B16   everything drops away; the full stop leaps up and becomes the logo's E dot (P, h, E land on B18, B18.5, B19).
 *   B19+  tagline, URL, hold to the end (3.8 s).
 */
export const FPS = 30;
export const BPM = 120;
export const DURATION = 420; // 14.0 s
const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

export const TL = {
  pulses: [B(1), B(2)] as number[], // 15, 30: the cue light blinks
  swapAt: B(3) - 9, // 36: "Standby" lifts out
  goAt: B(3), // 45: "Go." is in, the dot has arrived (on the beat)
  launch: B(4), // 60: the dot leaves "Go."
  stamps: [B(5), B(6), B(7), B(8)] as number[], // 75, 90, 105, 120: digit contacts
  hold: 2, // frames on the ground at each contact (squash) before the next take-off
  ruleAt: B(8) + 2, // 122: the 52 dots run out
  ruleStep: 0.42,
  line1: B(10), // 150
  line2: B(11), // 165
  breaths: [B(13), B(14.5)] as number[], // the full stop breathes while the line holds
  exitAt: B(16) - 4, // 236: line, dots and year drop away
  heroDepart: B(18) - 3, // 267: the full stop leaps to the E
  beats: [B(18), B(18.5), B(19)] as [number, number, number], // 270, 278, 285: P, h, E land
};

/**
 * Sound cues (seconds) for scripts/phe_score.py. kinds: land | bounce | pop | tick | toggle | whoosh | draw | rise | sign.
 * Key D major. Chords: Vsus (standby, held breath) -> I on the call -> VIm7 -> IVmaj7 -> Vsus -> Imaj9 as the logo lands.
 */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  const notes = [0, 2, 4, 7]; // D F# A D'
  return {
    name: "phe-reel-2027-w01",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "D",
    chords: [
      { beat: 0, chord: "Vsus" },
      { beat: 3, chord: "Iadd9" },
      { beat: 8, chord: "VIm7" },
      { beat: 12, chord: "IVmaj7" },
      { beat: 16, chord: "Vsus" },
      { beat: 18, chord: "Imaj9" },
    ],
    plucks: { from: 4, to: 16, every: 0.5, v: 0.3 },
    cues: [
      ...TL.pulses.map((f) => ({ t: s(f), kind: "tick", v: 0.55, pan: 0.1 })),
      ...TL.pulses.map((f) => ({ t: s(f), kind: "pop", v: 0.35, pan: 0.1, note: 4 })),
      { t: s(TL.swapAt), kind: "whoosh", dur: 0.3, v: 0.35, pan: -0.1 },
      { t: s(TL.goAt), kind: "toggle", v: 0.9, pan: 0 },
      { t: s(TL.goAt), kind: "rise", dur: 0.3, v: 0.3, pan: 0 },
      { t: s(TL.launch), kind: "whoosh", dur: 0.45, v: 0.4, pan: -0.2 },
      ...TL.stamps.map((f, i) => ({ t: s(f), kind: "land", v: 0.8 + i * 0.05, pan: -0.45 + i * 0.3, note: notes[i] })),
      { t: s(TL.ruleAt), kind: "draw", dur: 0.75, v: 0.45, pan: 0 },
      { t: s(TL.line1), kind: "rise", dur: 0.4, v: 0.25, pan: -0.1 },
      { t: s(TL.line2), kind: "rise", dur: 0.4, v: 0.22, pan: 0.1 },
      ...TL.breaths.map((f) => ({ t: s(f + 6), kind: "tick", v: 0.18, pan: 0.35 })),
      { t: s(TL.exitAt), kind: "whoosh", dur: 0.45, v: 0.45, pan: 0 },
      { t: s(TL.beats[0] - 14), kind: "draw", dur: 0.6, v: 0.45, pan: -0.3 },
      { t: s(TL.heroDepart), kind: "whoosh", dur: (TL.beats[2] - TL.heroDepart) / FPS, v: 0.3, pan: 0.2 },
      { t: s(TL.beats[0]), kind: "land", v: 1, pan: -0.35, note: 0, bounces: { h1: 42, e: 0.36 } },
      { t: s(TL.beats[1]), kind: "land", v: 1, pan: 0, note: 2, bounces: { h1: 42, e: 0.36 } },
      { t: s(TL.beats[2]), kind: "land", v: 1, pan: 0.35, note: 4 },
      { t: s(TL.beats[2]), kind: "sign", v: 0.8 },
      { t: s(TL.beats[2] + 2), kind: "rise", dur: 0.4, v: 0.4, pan: 0 },
      { t: s(TL.beats[2] + 8), kind: "tick", v: 0.3, pan: -0.3 },
    ],
  };
}
