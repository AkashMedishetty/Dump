/**
 * PheReel2027W13 "Corporate Events" (Anatomy · Fig. 03): 22.5 s, 30 fps, 120 bpm (one beat = 15 frames).
 * Pure data, no imports, so scripts/phe-cues.mjs can read it with Node and write the cue list for phe_score.py.
 *
 * Beat sheet (B = beat, 0-based)
 *   B0-B3  hook: "Annual day." "Launch." "Town hall." "Offsite." stack, one line per beat (a kick on each)
 *   B4     the blue dot drops from the top of the frame and lands as the full stop of "Offsite"
 *   B4.5   gloss: "Every one is built in five layers."
 *   B5     the words drop away; the dot hops down to where the figure will stand
 *   B6-B10 five capsule plates drop in and stack, one per beat; the dot rides the top plate, hopping up each time
 *   B10.4  the stack explodes: plates 02-05 lift off plate 01 (anticipation dip, overshoot)
 *   B12    01 The story   : the dot dives to plate 01 and lands as the full stop of the story's middle line
 *   B16    02 The stage   : plate 02 settles down onto its place, the dot hops up and lands centre stage
 *   B20    03 The room    : plate 03 settles, seats pop in on 16ths, the dot takes the empty seat
 *   B24    04 The guests  : plate 04 settles, the dot lands in the arrival capsule; B25 it switches on (welcome)
 *   B28    05 The moment  : plate 05 settles, the dot lands at its centre; rings ripple out on B29, B29.5, B30
 *   B32    the plates drop back into one, on 16ths
 *   B33    "Fig. 03 / 07" + "Corporate / Events" rise; B34 the dot lands as the title's full stop
 *   B35.5  the title drops away, the stack sinks out
 *   B37    end card: P and h dots land (B37, B37.5); the hero hops in and lands as the E dot on B38. Hold to B45.
 */
export const FPS = 30;
export const BPM = 120;
export const BEAT = 15;
export const DURATION = 675;
const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

/** callout landing frames (the hero lands on its layer on the beat) */
export const CALLOUTS = [B(12), B(16), B(20), B(24), B(28)] as const;
/** plate landings during the build (plate 01 first) */
export const PLATE_LAND = [B(6), B(7), B(8), B(9), B(10)] as const;
/** the hook lines rise on these frames */
export const HOOK_LINES = [B(0) - 6, B(1) - 6, B(2) - 6, B(3) - 6] as const;

export const TL = {
  stopLand: B(4), // 60 the dot lands as the full stop
  gloss: B(4.5), // 68
  hookExit: B(5) - 4, // 71 words drop away
  heroDepart: B(5) + 3, // 78 the dot hops to the first plate
  explode: B(10.5), // 158 the stack lifts apart (after a 4-frame dip)
  explodeDur: 16,
  diveDepart: B(11) + 2, // 167 the dot leaves the top plate for plate 01
  /** each callout: the plate above settles over [C - 14, C - 2]; the dot hops over [C - 12, C] */
  settleLead: 12,
  hopLead: 14,
  storyDraw: B(12) + 2,
  stageDraw: B(16) - 10,
  seats: B(20) + 3, // seats pop row by row on 16ths after the dot has taken its place
  seatStep: 4,
  guestsIn: B(24) - 8, // guests hop into the queue on 16ths
  guestStep: 4,
  toggleOn: B(25), // 375 the capsule switches on
  rings: [B(29), B(29.5), B(30)] as [number, number, number],
  close: B(32), // 480 plates drop back into one
  closeStep: 3, // just under 16ths: a quick roll
  titleIn: B(33) - 4, // 491
  titleStop: B(34), // 510
  outro: B(35.5), // 533
  heroToE: B(38) - 20, // 550
  beats: [B(37), B(37.5), B(38)] as [number, number, number], // 555 563 570
};

/**
 * Sound cues (seconds) for scripts/phe_score.py. Anatomy sound: kicks under the hook, a marimba-like pluck bed,
 * pitched stamps as the plates stack (an ascending scale), a click on every callout, a chord change per layer.
 */
export function cues() {
  const s = (f: number) => +(Math.max(0, f) / FPS).toFixed(4);
  const cs: Array<Record<string, unknown>> = [];
  // hook: one kick per line, pitched up the scale, light rise under each line
  HOOK_LINES.forEach((f, i) => {
    cs.push({ t: s(f + 6), kind: "land", v: 0.62 + 0.04 * i, pan: -0.15 + 0.1 * i, note: [0, 2, 4, 5][i] });
    cs.push({ t: s(f), kind: "rise", dur: 0.2, v: 0.14, pan: 0 });
  });
  cs.push({ t: s(TL.stopLand - 12), kind: "whoosh", dur: 0.38, v: 0.22, pan: 0.2 });
  cs.push({ t: s(TL.stopLand), kind: "land", v: 1, pan: 0.2, note: 7, bounces: { h1: 16, e: 0.3 } });
  cs.push({ t: s(TL.gloss), kind: "rise", dur: 0.3, v: 0.16, pan: -0.2 });
  cs.push({ t: s(TL.hookExit), kind: "whoosh", dur: 0.35, v: 0.32, pan: 0 });
  // build: five plates stamp in, the dot pops as it rides each one
  PLATE_LAND.forEach((f, i) => {
    cs.push({ t: s(f - 7), kind: "whoosh", dur: 0.22, v: 0.16, pan: 0 });
    cs.push({ t: s(f), kind: "land", v: 0.72, pan: -0.2 + 0.1 * i, note: [0, 1, 2, 3, 4][i] });
    cs.push({ t: s(f + 3), kind: "pop", v: 0.42, pan: 0.1, note: [7, 8, 9, 10, 11][i] });
  });
  // explode
  cs.push({ t: s(TL.explode - 4), kind: "tick", v: 0.35, pan: 0 });
  cs.push({ t: s(TL.explode), kind: "rise", dur: TL.explodeDur / FPS, v: 0.32, pan: 0 });
  cs.push({ t: s(TL.explode), kind: "whoosh", dur: TL.explodeDur / FPS, v: 0.3, pan: 0 });
  cs.push({ t: s(TL.diveDepart), kind: "whoosh", dur: (CALLOUTS[0] - TL.diveDepart) / FPS, v: 0.24, pan: -0.1 });
  // callouts
  const notes = [2, 4, 3, 5, 7];
  CALLOUTS.forEach((f, i) => {
    if (i > 0) cs.push({ t: s(f - TL.hopLead), kind: "whoosh", dur: TL.hopLead / FPS, v: 0.22, pan: i % 2 ? 0.2 : -0.2 });
    if (i > 0) cs.push({ t: s(f), kind: "land", v: 0.42, pan: 0, note: 0 }); // the plate settles as the dot lands
    cs.push({ t: s(f), kind: "tick", v: 0.75, pan: 0 });
    cs.push({ t: s(f), kind: "pop", v: 0.9, pan: 0.1 * (i - 2), note: notes[i] });
  });
  cs.push({ t: s(TL.storyDraw), kind: "draw", dur: 0.6, v: 0.35, pan: -0.2 });
  cs.push({ t: s(TL.stageDraw), kind: "draw", dur: 0.6, v: 0.35, pan: 0.2 });
  for (let i = 0; i < 5; i++) cs.push({ t: s(TL.seats + i * TL.seatStep), kind: "tick", v: 0.3 + 0.05 * i, pan: -0.3 + 0.15 * i });
  for (let i = 0; i < 4; i++) cs.push({ t: s(TL.guestsIn + i * TL.guestStep + 7), kind: "bounce", v: 0.45, pan: -0.4 + 0.1 * i, note: 4 });
  cs.push({ t: s(TL.toggleOn), kind: "toggle", v: 0.9, pan: 0.1 });
  TL.rings.forEach((f, i) => cs.push({ t: s(f), kind: "draw", dur: 0.4, v: 0.3, pan: 0 }));
  TL.rings.forEach((f, i) => cs.push({ t: s(f), kind: "bounce", v: 0.6 - 0.12 * i, pan: 0, note: [9, 11, 14][i] }));
  // close: plates drop back into one on 16ths
  cs.push({ t: s(TL.close - 6), kind: "whoosh", dur: 0.3, v: 0.3, pan: 0 });
  for (let i = 0; i < 4; i++) cs.push({ t: s(TL.close + 4 + i * TL.closeStep), kind: "land", v: 0.55 + 0.08 * i, pan: 0, note: 4 - i });
  // title
  cs.push({ t: s(TL.titleIn), kind: "rise", dur: 0.4, v: 0.3, pan: -0.1 });
  cs.push({ t: s(TL.titleStop - 12), kind: "whoosh", dur: 0.4, v: 0.25, pan: 0.1 });
  cs.push({ t: s(TL.titleStop), kind: "land", v: 1, pan: -0.15, note: 4, bounces: { h1: 16, e: 0.3 } });
  // outro + end card
  cs.push({ t: s(TL.outro), kind: "whoosh", dur: 0.45, v: 0.42, pan: 0 });
  cs.push({ t: s(TL.beats[0] - 14), kind: "draw", dur: 0.6, v: 0.45, pan: -0.3 });
  cs.push({ t: s(TL.heroToE), kind: "whoosh", dur: (TL.beats[2] - TL.heroToE) / FPS, v: 0.28, pan: 0.2 });
  cs.push({ t: s(TL.beats[0]), kind: "land", v: 1, pan: -0.35, note: 0, bounces: { h1: 42, e: 0.36 } });
  cs.push({ t: s(TL.beats[1]), kind: "land", v: 1, pan: 0, note: 2, bounces: { h1: 42, e: 0.36 } });
  cs.push({ t: s(TL.beats[2]), kind: "land", v: 1, pan: 0.35, note: 4 });
  cs.push({ t: s(TL.beats[2]), kind: "sign", v: 0.8 });
  cs.push({ t: s(TL.beats[2] + 2), kind: "rise", dur: 0.4, v: 0.4, pan: 0 });
  cs.push({ t: s(TL.beats[2] + 8), kind: "tick", v: 0.3, pan: -0.3 });
  return {
    name: "phe-reel-2027-w13",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "D",
    // hook floats on IV, the stack builds on I, one chord per layer, the moment arrives on I, V lifts into the logo
    chords: [
      { beat: 0, chord: "IVmaj9" },
      { beat: 6, chord: "Imaj7" },
      { beat: 12, chord: "VIm7" },
      { beat: 16, chord: "IVmaj7" },
      { beat: 20, chord: "IIm7" },
      { beat: 24, chord: "V6sus" },
      { beat: 28, chord: "Imaj9" },
      { beat: 32, chord: "IVmaj9" },
      { beat: 35, chord: "V6sus" },
      { beat: 37, chord: "Imaj9" },
    ],
    plucks: { from: 6, to: 35, every: 0.5, v: 0.3 },
    cues: cs.sort((a, b) => (a.t as number) - (b.t as number)),
  };
}
