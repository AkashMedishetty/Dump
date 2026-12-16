/**
 * PheReel2027W03 "Sankranti: everyone looks up" timeline: 14.4 s, 30 fps, 100 bpm (one beat = 18 frames).
 * Pure data, no imports, so scripts/phe-cues.mjs can read it with Node and write the cue list for scripts/phe_score.py.
 *
 * Beat sheet
 *   f1-27   three Violet strings whip up into the sky (two from below the bottom edge, one from low on the left);
 *           a kite (dot) rides each tip and arrives with an overshoot: right kite on B0.5, left on B1, the blue
 *           kite (the hero) on B1.5.
 *   B2      "Moments" / "Week 03 of 52" settle in. The kites sway on the wind from here on.
 *   B3      "Sankranti / week." rises, line by line; it lifts out on B6.5.
 *   B5-B7   the blue kite loops the loop.
 *   B7      "Everyone / looks up." rises (B7, B7.5) and looks up and out just before B10, with the header.
 *   B10     on a clear stage the blue kite swoops over the left kite, across its string (the fight).
 *   B11     two tugs (B11, B11.5); on B12 the blue string is cut where the strings cross.
 *   B12-B16 the free blue dot is carried up, then floats down, swaying (its extremes on the half beats); the
 *           Violet kites soar off the top on B12.5 and their strings fall away on B13.5.
 *   B16-B17 the logo draws on; the P and h dots drop on B16 and B16.5; the blue dot falls the last stretch and
 *           lands as the E dot on B17.
 *   B17+    "Happy Sankranti, / Hyderabad." and the URL rise; hold to the end (3.5 s).
 */
export const FPS = 30;
export const BPM = 100;
export const BEAT = (60 / BPM) * FPS; // 18 frames
export const DURATION = 432; // 14.4 s = 24 beats
const B = (n: number) => Math.round(n * BEAT);

/** fraction of the whip (overshoot bezier) at which the kite first reaches its height */
export const WHIP_CROSS = 0.42;
export const WHIP_DUR = 20;

export const TL = {
  /** arrival frames of the left, right and blue kites */
  arrive: [B(1), B(1.5), B(0.5)] as number[], // indexed left, blue, right: right on 9, left on 18, blue (the hero) on 27
  header: B(2), // 36
  head1: B(3), // 54: "Sankranti / week."
  loop: [B(5), B(7)] as [number, number], // 90-126: the blue kite loops
  head1Out: B(6.5) - 3, // 114
  head2: B(7), // 126: "Everyone / looks up."
  head2Out: B(10) - 5, // 175: the line looks up and leaves; the stage is clear for the fight
  headerOut: B(10) - 3, // 177
  swoop: [B(10), B(11)] as [number, number], // 180-198: the blue kite crosses the left string
  tugs: [B(11), B(11.5)] as number[], // 198, 207
  cut: B(12), // 216
  soar: B(12.5), // 225: the Violet kites soar off the top
  reel: B(13.5), // 243: their strings fall away
  hover: B(16), // 288: the blue dot is over the E; it falls the last stretch
  beats: [B(16), B(16.5), B(17)] as [number, number, number], // 288, 297, 306: P, h, E land
};

/**
 * Sound cues (seconds) for scripts/phe_score.py. kinds: land | bounce | pop | tick | toggle | whoosh | draw | rise | sign.
 * Key D major (the spec's D, G, Em7, A). Chords: Iadd9 -> IVmaj7 -> IIm7 -> Vsus (the fight) -> VIm7 on the cut ->
 * IVmaj7 while it floats -> Vsus -> Imaj9 as it lands in the logo.
 */
export function cues() {
  const s = (f: number) => +(Math.max(0, f) / FPS).toFixed(4);
  const notes = [2, 4, 0]; // left, blue, right: the right kite arrives first (D), then F#, then A
  const cs: Array<Record<string, unknown>> = [];
  // the strings whip up: a short air rush each, a pitched pluck where each kite arrives
  TL.arrive.forEach((f, i) => {
    const start = f - Math.round(WHIP_CROSS * WHIP_DUR);
    cs.push({ t: s(start), kind: "whoosh", dur: 0.32, v: 0.42, pan: -0.4 + 0.4 * i });
    cs.push({ t: s(start), kind: "draw", dur: 0.28, v: 0.3, pan: -0.4 + 0.4 * i });
    cs.push({ t: s(f), kind: "pop", v: 0.8, pan: -0.45 + 0.45 * i, note: notes[i] });
  });
  cs.push({ t: s(TL.header), kind: "tick", v: 0.3, pan: -0.3 });
  cs.push({ t: s(TL.header + 2), kind: "tick", v: 0.22, pan: 0.3 });
  cs.push({ t: s(TL.head1), kind: "rise", dur: 0.4, v: 0.28, pan: -0.1 });
  cs.push({ t: s(TL.head1 + BEAT / 2), kind: "rise", dur: 0.4, v: 0.24, pan: 0.1 });
  // the loop: one long breath of air, a bell at the top of the loop
  cs.push({ t: s(TL.loop[0]), kind: "whoosh", dur: (TL.loop[1] - TL.loop[0]) / FPS, v: 0.3, pan: 0.15 });
  cs.push({ t: s((TL.loop[0] + TL.loop[1]) / 2), kind: "pop", v: 0.45, pan: 0.2, note: 7 });
  cs.push({ t: s(TL.head1Out), kind: "whoosh", dur: 0.25, v: 0.22, pan: -0.1 });
  cs.push({ t: s(TL.head2Out), kind: "whoosh", dur: 0.25, v: 0.22, pan: 0.1 });
  cs.push({ t: s(TL.head2), kind: "rise", dur: 0.4, v: 0.28, pan: -0.1 });
  cs.push({ t: s(TL.head2 + BEAT / 2), kind: "rise", dur: 0.4, v: 0.24, pan: 0.1 });
  // the fight: a swoop, two tugs on the string, the snap
  cs.push({ t: s(TL.swoop[0]), kind: "whoosh", dur: 0.55, v: 0.4, pan: -0.3 });
  TL.tugs.forEach((f, i) => cs.push({ t: s(f), kind: "tick", v: 0.5 + 0.15 * i, pan: -0.2 }));
  cs.push({ t: s(TL.cut), kind: "toggle", v: 1, pan: -0.25 });
  cs.push({ t: s(TL.cut), kind: "pop", v: 0.6, pan: -0.25, note: 9 });
  // it floats down: a long air glide and a falling bell on each sway (the half beats)
  cs.push({ t: s(TL.cut + 2), kind: "whoosh", dur: (TL.hover - TL.cut) / FPS, v: 0.22, pan: 0 });
  [6, 5, 3, 2].forEach((n, i) => cs.push({ t: s(TL.cut + BEAT / 2 + i * BEAT), kind: "pop", v: 0.42 - 0.04 * i, pan: i % 2 ? 0.3 : -0.3, note: n }));
  cs.push({ t: s(TL.soar), kind: "rise", dur: 0.6, v: 0.25, pan: 0.3 });
  cs.push({ t: s(TL.reel), kind: "whoosh", dur: 0.5, v: 0.2, pan: 0.4 });
  // the logo signs
  cs.push({ t: s(TL.beats[0] - 14), kind: "draw", dur: 0.6, v: 0.45, pan: -0.3 });
  cs.push({ t: s(TL.beats[0]), kind: "land", v: 0.95, pan: -0.35, note: 0, bounces: { h1: 42, e: 0.36 } });
  cs.push({ t: s(TL.beats[1]), kind: "land", v: 0.95, pan: 0, note: 2, bounces: { h1: 42, e: 0.36 } });
  cs.push({ t: s(TL.beats[2]), kind: "land", v: 1, pan: 0.35, note: 4 });
  cs.push({ t: s(TL.beats[2]), kind: "sign", v: 0.8 });
  cs.push({ t: s(TL.beats[2] + 4), kind: "rise", dur: 0.4, v: 0.35, pan: 0 });
  cs.push({ t: s(TL.beats[2] + 8), kind: "tick", v: 0.28, pan: -0.3 });
  cs.sort((a, b) => (a.t as number) - (b.t as number));
  return {
    name: "phe-reel-2027-w03",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "D",
    chords: [
      { beat: 0, chord: "Iadd9" },
      { beat: 4, chord: "IVmaj7" },
      { beat: 8, chord: "IIm7" },
      { beat: 10, chord: "Vsus" },
      { beat: 12, chord: "VIm7" },
      { beat: 14, chord: "IVmaj7" },
      { beat: 15.5, chord: "Vsus" },
      { beat: 17, chord: "Imaj9" },
    ],
    plucks: { from: 2, to: 12, every: 0.5, v: 0.28 },
    cues: cs,
  };
}
