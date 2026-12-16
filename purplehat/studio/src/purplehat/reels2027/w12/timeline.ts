/**
 * PheReel2027W12 "Holi, in three colours": 14 s, 30 fps, 120 bpm (one beat = 15 frames).
 * Pure data, no imports, so scripts/phe-cues.mjs can read it with Node and write the cue list for phe_score.py.
 *
 * Beat sheet
 *   B1   the blue dot bursts: a flat Electric Blue circle floods the frame (the one sanctioned blue moment)
 *   B3   the blue closes back into a dot that lands as the full stop of "Happy Holi." (B4)
 *   B5   "In three colours." rises
 *   B6   the full stop splashes a White circle across the frame (ground Warm White -> White)
 *   B7   a violet dot is thrown in and bursts into the Violet swatch
 *   B8   a ring draws on and the Warm White swatch bursts inside it
 *   B9   the full stop hops down and bursts into the Electric Blue swatch
 *   B12  the three swatches hop, one after another (B12, B12.5, B13)
 *   B14  collapse: copy drops away, violet and warm swatches close, blue shrinks back to a dot
 *   B15  the dot splashes Warm White back across the frame
 *   B17  end card: P and h dots land (B17, B17.5); the blue dot hops in and lands as the E dot on B18
 */
export const FPS = 30;
export const BPM = 120;
export const DURATION = 420;
const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

export const TL = {
  dotLand: 9, // the blue dot lands at centre
  burst: B(1), // 15 flood
  burstDur: 15,
  close: B(2), // 30 blue closes into the full stop (keeps the blue field to about half a second: the spark, not the room)
  stopLand: B(4), // 60
  head: B(4) - 12, // 48 headline rises to meet its full stop
  sub: B(5), // 75
  whiteWipe: B(6), // 90
  whiteDur: 18,
  violetThrow: B(7) - 13, // 92
  violet: B(7), // 105
  ringAt: B(8) - 10, // 110
  warm: B(8), // 120
  heroHop: B(9) - 12, // 123
  blue: B(9), // 135
  names: B(9) + 7, // 142
  dance: [B(12), B(12.5), B(13)] as [number, number, number], // 180, 188, 195
  collapse: B(14), // 210
  warmWipe: B(15), // 225
  warmDur: 18,
  heroDepart: B(17) - 3, // 252
  beats: [B(17), B(17.5), B(18)] as [number, number, number], // 255, 263, 270
};

/** Sound cues (seconds) for scripts/phe_score.py */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  const groove: Array<Record<string, unknown>> = [];
  // a light shaker/hat groove on the eighths while the swatches play (B4 -> B14), accents on the off-beats
  for (let b = 4; b < 14; b += 0.5) {
    const off = Math.abs(b - Math.round(b)) > 1e-6;
    groove.push({ t: s(B(b)), kind: "tick", v: off ? 0.16 : 0.09, pan: off ? 0.3 : -0.3 });
  }
  // a soft pitched kick on beats 2 and 4 of each bar where nothing else lands
  for (const b of [10, 11]) groove.push({ t: s(B(b)), kind: "land", v: 0.32, pan: 0, note: 0 });
  return {
    name: "phe-2027-w12-holi",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "D",
    // D - G - Em7 - A, resolving to Dmaj9 as the logo signs
    chords: [
      { beat: 0, chord: "Iadd9" },
      { beat: 4, chord: "IVmaj7" },
      { beat: 8, chord: "IIm7" },
      { beat: 12, chord: "V" },
      { beat: 16, chord: "Imaj9" },
    ],
    plucks: { from: 4, to: 16, every: 0.5, v: 0.28 },
    cues: [
      { t: s(TL.dotLand), kind: "pop", v: 0.55, pan: 0, note: 4 },
      { t: s(TL.burst), kind: "land", v: 1, pan: 0, note: 0 },
      { t: s(TL.burst), kind: "whoosh", dur: 0.45, v: 0.55, pan: 0 },
      { t: s(TL.close), kind: "whoosh", dur: (TL.stopLand - TL.close) / FPS, v: 0.45, pan: 0.15 },
      { t: s(TL.head), kind: "rise", dur: 0.4, v: 0.22, pan: -0.15, note: 2 },
      { t: s(TL.stopLand), kind: "pop", v: 0.95, pan: 0.25, note: 2 },
      { t: s(TL.sub), kind: "rise", dur: 0.35, v: 0.18, pan: -0.1, note: 4 },
      { t: s(TL.whiteWipe), kind: "land", v: 0.8, pan: 0.2, note: 0 },
      { t: s(TL.whiteWipe), kind: "whoosh", dur: 0.55, v: 0.45, pan: 0 },
      { t: s(TL.violetThrow), kind: "whoosh", dur: (TL.violet - TL.violetThrow) / FPS, v: 0.3, pan: -0.5 },
      { t: s(TL.violet), kind: "land", v: 0.9, pan: -0.45, note: 2 },
      { t: s(TL.heroHop), kind: "whoosh", dur: (TL.blue - TL.heroHop) / FPS, v: 0.3, pan: 0.35 },
      { t: s(TL.blue), kind: "land", v: 1, pan: 0.45, note: 7 },
      { t: s(TL.ringAt), kind: "draw", dur: 0.4, v: 0.45, pan: 0 },
      { t: s(TL.warm), kind: "land", v: 0.9, pan: 0, note: 4 },
      { t: s(TL.names), kind: "tick", v: 0.3, pan: -0.4 },
      { t: s(TL.names + 7), kind: "tick", v: 0.3, pan: 0 },
      { t: s(TL.names + 14), kind: "tick", v: 0.3, pan: 0.4 },
      { t: s(TL.dance[0]), kind: "bounce", v: 0.8, pan: -0.45, note: 2 },
      { t: s(TL.dance[1]), kind: "bounce", v: 0.8, pan: 0, note: 4 },
      { t: s(TL.dance[2]), kind: "bounce", v: 0.9, pan: 0.45, note: 7 },
      { t: s(TL.collapse), kind: "whoosh", dur: 0.45, v: 0.45, pan: 0 },
      { t: s(TL.warmWipe), kind: "land", v: 0.8, pan: 0, note: 0 },
      { t: s(TL.warmWipe), kind: "whoosh", dur: 0.6, v: 0.4, pan: 0 },
      { t: s(TL.warmWipe + 3), kind: "rise", dur: 1.4, v: 0.4, pan: 0, note: 4 },
      { t: s(TL.beats[0] - 14), kind: "draw", dur: 0.6, v: 0.45, pan: -0.3 },
      { t: s(TL.heroDepart), kind: "whoosh", dur: (TL.beats[2] - TL.heroDepart) / FPS, v: 0.3, pan: 0.2 },
      { t: s(TL.beats[0]), kind: "land", v: 1, pan: -0.35, note: 0, bounces: { h1: 42, e: 0.36 } },
      { t: s(TL.beats[1]), kind: "land", v: 1, pan: 0, note: 2, bounces: { h1: 42, e: 0.36 } },
      { t: s(TL.beats[2]), kind: "land", v: 1, pan: 0.35, note: 4 },
      { t: s(TL.beats[2]), kind: "sign", v: 0.8 },
      { t: s(TL.beats[2] + 2), kind: "rise", dur: 0.4, v: 0.4, pan: 0 },
      { t: s(TL.beats[2] + 8), kind: "tick", v: 0.3, pan: -0.3 },
      ...groove,
    ],
  };
}
