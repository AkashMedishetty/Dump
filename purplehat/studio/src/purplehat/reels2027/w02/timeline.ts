/**
 * PheReel2027W02 "Conferences & PCO" (Anatomy · Fig. 01): 23 s, 30 fps, 120 bpm (one beat = 15 frames).
 * Pure data, no imports, so scripts/phe-cues.mjs can read it with Node and write the cue list for phe_score.py.
 *
 * Beat sheet (B = beat, 0-based)
 *   B0   hook: "What a PCO / actually does" rises line by line on White
 *   B2   the blue dot drops from the top of the frame and lands as the headline's full stop
 *   B2.5 gloss: "Professional Conference Organiser"
 *   B4   the words drop away; the full stop hops into the figure
 *   B5   it lands in an agenda slot and the slot draws around it: the plan of a plenary hall builds out of it
 *        (agenda board, hall walls, stage, screens, seat rows on 16ths, desks, the journey row)
 *   B9   camera dives in, a rule rises to open the caption band. 01 Programme & abstracts; B10 the slot switches on
 *   B13  02 Speakers & sessions: the dot hops to the wing; B14 it walks to the lectern, the lectern draws round it
 *   B17  03 Hall, stage & AV: the dot takes a seat; B18 sightlines draw to both screens
 *   B21  04 Registration & badging: the dot lands at the desk; B22 a badge draws round it
 *   B25  05 Delegate journey: the dot hops stop to stop on B25, B26, B27
 *   B29  pull back to the whole plate, numbered; B31 the dot lands as the full stop of "Conferences / & PCO."
 *   B34.2 the title drops away and the plate collapses into its full stop (swallowed on B35)
 *   B37  end card: P and h dots land (B37, B37.5); the hero hops in and lands as the E dot on B38. Hold to B46.
 */
export const FPS = 30;
export const BPM = 120;
export const DURATION = 690;
const B = (n: number) => Math.round(n * (60 / BPM) * FPS);
export const BEAT = 15;

/** callout landing frames (camera + hero arrive on the beat) */
export const CALLOUTS = [B(9), B(13), B(17), B(21), B(25)] as const;

export const TL = {
  hookIn: -6, // line 1 is already rising on frame 0
  stopLand: B(2), // 30 the full stop lands
  gloss: B(2.5), // 38
  hookExit: B(4) - 6, // 54 words drop away
  heroDepart: B(4), // 60
  slotLand: B(5), // 75 the dot lands in the agenda slot
  slotDraw: B(5) + 1,
  board: B(5) + 6, // 81 the other agenda pills
  hall: B(5.5), // 83 the hall walls draw from the doors
  stage: B(6) - 3, // 87
  screens: B(6) + 3, // 93
  rows: B(6), // 90: nine seat rows pop on 16ths -> 120
  desks: B(7) + 3, // 108
  journey: B(7.5), // 113
  plateIn: B(9) - 14, // 121 camera + rule start
  toggleOn: B(10), // 150 the slot switches on (knob lands)
  wing: CALLOUTS[1], // 195
  lectern: B(14), // 210
  seat: CALLOUTS[2], // 255
  sightlines: B(18), // 270
  desk: CALLOUTS[3], // 315
  badge: B(22), // 330
  stops: [B(25), B(26), B(27)] as [number, number, number], // 375 390 405
  pullBack: B(29), // 435
  tags: B(29.5), // 443 tags on 16ths
  titleIn: B(29) - 2, // 433
  titleStop: B(31), // 465
  outro: B(35) - 12, // 513 the plate collapses into the full stop, swallowed on B35
  heroToE: B(38) - 22, // 548
  beats: [B(37), B(37.5), B(38)] as [number, number, number], // 555 563 570
};

/**
 * Sound cues (seconds) for scripts/phe_score.py. Measured Anatomy sound: marimba-like pluck arpeggio,
 * a click on every callout, pitched pops on every landing, a chord change on every callout.
 */
export function cues() {
  const s = (f: number) => +(Math.max(0, f) / FPS).toFixed(4);
  const C = CALLOUTS;
  const cs: Array<Record<string, unknown>> = [
    { t: 0, kind: "tick", v: 0.55, pan: -0.2 },
    { t: s(0), kind: "rise", dur: 0.35, v: 0.25, pan: -0.1 },
    { t: s(6), kind: "rise", dur: 0.35, v: 0.2, pan: 0.1 },
    { t: s(TL.stopLand), kind: "land", v: 1, pan: 0.25, note: 0, bounces: { h1: 16, e: 0.3 } },
    { t: s(TL.gloss), kind: "rise", dur: 0.3, v: 0.18, pan: -0.2 },
    { t: s(TL.hookExit), kind: "whoosh", dur: 0.35, v: 0.35, pan: 0 },
    { t: s(TL.heroDepart), kind: "whoosh", dur: (TL.slotLand - TL.heroDepart) / FPS, v: 0.3, pan: -0.2 },
    { t: s(TL.slotLand), kind: "pop", v: 0.95, pan: -0.25, note: 2 },
    { t: s(TL.slotDraw), kind: "draw", dur: 0.4, v: 0.45, pan: -0.25 },
    { t: s(TL.board), kind: "draw", dur: 0.7, v: 0.3, pan: 0.2 },
    { t: s(TL.hall), kind: "draw", dur: 0.7, v: 0.35, pan: 0 },
    { t: s(TL.desks), kind: "draw", dur: 0.5, v: 0.25, pan: 0.15 },
  ];
  for (let i = 0; i < 9; i++) cs.push({ t: s(TL.rows + i * (BEAT / 4)), kind: "tick", v: 0.3 + 0.03 * i, pan: -0.4 + 0.1 * i });
  // callouts: camera whoosh into the beat, a click on the callout, a pitched pop where the dot lands
  const notes = [2, 4, 3, 5, 4];
  C.forEach((f, i) => {
    cs.push({ t: s(f - 14), kind: "whoosh", dur: 14 / FPS, v: 0.32, pan: i % 2 ? 0.2 : -0.2 });
    cs.push({ t: s(f), kind: "tick", v: 0.8, pan: 0 });
    if (i > 0) cs.push({ t: s(f), kind: "pop", v: 0.85, pan: 0.1 * (i - 2), note: notes[i] });
  });
  cs.push({ t: s(C[0] - 14), kind: "draw", dur: 0.45, v: 0.25, pan: 0 }); // the rule rises
  cs.push({ t: s(TL.toggleOn - 9), kind: "whoosh", dur: 0.3, v: 0.2, pan: -0.1 });
  cs.push({ t: s(TL.toggleOn), kind: "toggle", v: 0.9, pan: -0.1 });
  cs.push({ t: s(TL.lectern), kind: "pop", v: 0.8, pan: 0, note: 7 });
  cs.push({ t: s(TL.lectern + 1), kind: "draw", dur: 0.4, v: 0.3, pan: 0 });
  cs.push({ t: s(TL.sightlines - 2), kind: "draw", dur: 0.45, v: 0.35, pan: 0.3 });
  cs.push({ t: s(TL.badge), kind: "draw", dur: 0.4, v: 0.35, pan: 0 });
  cs.push({ t: s(TL.badge + 12), kind: "tick", v: 0.4, pan: 0.1 });
  TL.stops.slice(1).forEach((f, i) => cs.push({ t: s(f), kind: "pop", v: 0.8, pan: i ? 0.3 : 0, note: 5 + i }));
  // pull back + title
  cs.push({ t: s(TL.pullBack - 14), kind: "whoosh", dur: 0.5, v: 0.4, pan: 0 });
  for (let i = 0; i < 5; i++) cs.push({ t: s(TL.tags + i * (BEAT / 4)), kind: "tick", v: 0.35, pan: 0.35 });
  cs.push({ t: s(TL.titleIn), kind: "rise", dur: 0.4, v: 0.3, pan: -0.1 });
  cs.push({ t: s(TL.titleStop - 12), kind: "whoosh", dur: 0.4, v: 0.25, pan: 0.1 });
  cs.push({ t: s(TL.titleStop), kind: "land", v: 1, pan: -0.15, note: 4, bounces: { h1: 16, e: 0.3 } });
  // outro + end card
  cs.push({ t: s(TL.outro - 4), kind: "whoosh", dur: 0.5, v: 0.45, pan: 0 });
  cs.push({ t: s(TL.outro + 12), kind: "pop", v: 0.9, pan: -0.1, note: 0 });
  cs.push({ t: s(TL.beats[0] - 14), kind: "draw", dur: 0.6, v: 0.45, pan: -0.3 });
  cs.push({ t: s(TL.heroToE), kind: "whoosh", dur: (TL.beats[2] - TL.heroToE) / FPS, v: 0.3, pan: 0.2 });
  cs.push({ t: s(TL.beats[0]), kind: "land", v: 1, pan: -0.35, note: 0, bounces: { h1: 42, e: 0.36 } });
  cs.push({ t: s(TL.beats[1]), kind: "land", v: 1, pan: 0, note: 2, bounces: { h1: 42, e: 0.36 } });
  cs.push({ t: s(TL.beats[2]), kind: "land", v: 1, pan: 0.35, note: 4 });
  cs.push({ t: s(TL.beats[2]), kind: "sign", v: 0.8 });
  cs.push({ t: s(TL.beats[2] + 2), kind: "rise", dur: 0.4, v: 0.4, pan: 0 });
  cs.push({ t: s(TL.beats[2] + 8), kind: "tick", v: 0.3, pan: -0.3 });
  return {
    name: "phe-reel-2027-w02",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "D",
    // a chord change on every section: hook floats on IV, the build sits on I, the callouts walk vi-IV-V-I-vi,
    // the pull-back opens on IV, V lifts into the end card, I resolves as the logo lands (beats 0-based)
    chords: [
      { beat: 0, chord: "IVmaj9" },
      { beat: 5, chord: "Imaj7" },
      { beat: 9, chord: "VIm7" },
      { beat: 13, chord: "IVmaj7" },
      { beat: 17, chord: "V6sus" },
      { beat: 21, chord: "Imaj7" },
      { beat: 25, chord: "VIm9" },
      { beat: 29, chord: "IVmaj9" },
      { beat: 34, chord: "V6sus" },
      { beat: 37, chord: "Imaj9" },
    ],
    plucks: { from: 5, to: 37, every: 0.5, v: 0.32 },
    cues: cs.sort((a, b) => (a.t as number) - (b.t as number)),
  };
}
