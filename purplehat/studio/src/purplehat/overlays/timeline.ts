/**
 * TemplateDemo timeline: 12 s, 30 fps, 120 bpm (one beat = 15 frames). Pure data, no imports, so
 * scripts/phe-cues.mjs can read it and write the cue list for scripts/phe_score.py:
 *
 *   node --no-warnings scripts/phe-cues.mjs src/purplehat/overlays/timeline.ts > public/overlays/audio/template-demo.cues.json
 *   python3 scripts/phe_score.py public/overlays/audio/template-demo.cues.json public/overlays/audio/template-demo.wav
 */
export const FPS = 30;
export const BPM = 120;
export const DURATION = 360;
const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

export const TL = {
  // MissionCard over clip A
  missionIn: 0,
  ticks: [B(2), B(3), B(4), B(5)], // 30 45 60 75
  complete: B(6), // 90
  missionOut: B(7) - 1, // 104: cards leave as the ramp builds
  // SpeedRamp A -> B, cut on beat 8
  cut: B(8), // 120
  rampFrames: 20,
  // NumberedCallouts over clip B: pins pop on the beat (drawing starts 2 frames early)
  callouts: [B(9) - 2, B(10) - 2, B(11) - 2, B(12) - 2], // 133 148 163 178
  calloutsOut: B(14) - 2, // 208
  // DotIris out of the counter's blue dot, then the PhE end card
  irisAt: B(14) + 2, // 212
  irisDur: 24,
  sceneSwap: B(14) + 14, // 224: the plate covers the frame here
  endBeats: [B(16), B(16.5), B(17)] as [number, number, number], // 240 248 255 (P, h, E land)
};

/** Sound cues (seconds) for scripts/phe_score.py. */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  const whooshDur = 0.7;
  return {
    name: "overlays-template-demo",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "D",
    chords: [
      { beat: 0, chord: "IVmaj9" },
      { beat: 8, chord: "V6sus" },
      { beat: 12, chord: "VIm9" },
      { beat: 16, chord: "Imaj9" },
    ],
    plucks: { from: 1, to: 15, every: 0.5, v: 0.3 },
    cues: [
      { t: s(TL.missionIn), kind: "land", v: 0.9, pan: 0, note: 0 },
      { t: s(TL.missionIn + 3), kind: "whoosh", dur: 0.25, v: 0.35, pan: -0.2 },
      ...TL.ticks.map((f, i) => ({ t: s(f), kind: "tick", v: 0.8, pan: -0.25 })),
      ...TL.ticks.map((f, i) => ({ t: s(f + 1), kind: "pop", v: 0.7, pan: -0.25, note: [0, 2, 4, 5][i] })),
      { t: s(TL.complete), kind: "land", v: 1, pan: 0, note: 0, bounces: { h1: 20, e: 0.3 } },
      { t: s(TL.complete + 1), kind: "toggle", v: 0.8, pan: 0 },
      { t: s(TL.complete + 16), kind: "pop", v: 0.8, pan: 0.2, note: 7 },
      { t: s(TL.missionOut), kind: "whoosh", dur: 0.3, v: 0.3, pan: 0 },
      { t: s(TL.cut) - whooshDur * 0.62, kind: "whoosh", dur: whooshDur, v: 1, pan: 0 },
      { t: s(TL.cut), kind: "land", v: 0.7, pan: 0, note: 4 },
      ...TL.callouts.map((f, i) => ({ t: s(f + 2), kind: "pop", v: 0.85, pan: i % 2 ? 0.3 : -0.3, note: [0, 2, 4, 7][i] })),
      ...TL.callouts.map((f, i) => ({ t: s(f + 5), kind: "draw", dur: 0.33, v: 0.35, pan: i % 2 ? 0.3 : -0.3 })),
      { t: s(TL.calloutsOut), kind: "whoosh", dur: 0.3, v: 0.3, pan: 0 },
      { t: s(TL.irisAt), kind: "whoosh", dur: 0.4, v: 0.55, pan: -0.3 },
      { t: s(TL.endBeats[0] - 14), kind: "draw", dur: 0.6, v: 0.45, pan: -0.3 },
      { t: s(TL.endBeats[0]), kind: "land", v: 1, pan: -0.35, note: 0, bounces: { h1: 42, e: 0.36 } },
      { t: s(TL.endBeats[1]), kind: "land", v: 1, pan: 0, note: 2, bounces: { h1: 42, e: 0.36 } },
      { t: s(TL.endBeats[2]), kind: "land", v: 1, pan: 0.35, note: 4 },
      { t: s(TL.endBeats[2] + 4), kind: "rise", dur: 0.4, v: 0.45, pan: 0 },
      { t: s(TL.endBeats[2] + 12), kind: "sign", v: 0.8 },
    ],
  };
}
