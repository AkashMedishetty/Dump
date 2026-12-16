/**
 * PheKitTest timeline: 6 s, 30 fps, 150 bpm (one beat = 12 frames). Pure data, no imports, so
 * scripts/phe-cues.mjs can read it with Node and write the cue list for scripts/phe_score.py.
 */
export const FPS = 30;
export const BPM = 150;
export const DURATION = 180;
const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

export const TL = {
  dotLand: B(1), // 12: the blue dot lands on the toggle's off position
  ringAt: B(1) + 1, // 13: the pill draws out of the dot
  ringDur: 14,
  onAt: B(3) - 9, // 27: knob travels, lands on B(3) = 36 (toggle on)
  onDur: 9,
  line1: B(2.5), // 30 headline line 1
  line2: B(3), // 36 headline line 2, on the toggle's landing
  hopOff: B(3.5) - 2, // 40: knob leaves the pill
  stopLand: B(4), // 48: lands as the headline's full stop
  retractAt: B(3.5), // 42: the empty pill reels out after the knob
  exitAt: B(5.5), // 66 headline drops away, its full stop leaps
  heroDepart: B(5.5), // 66
  beats: [B(6), B(6.5), B(7)] as [number, number, number], // 72, 78, 84: P, h, E land
};

/** sound cues (seconds) for phe_score.py */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  return {
    name: "phe-kit-test",
    duration: DURATION / FPS,
    bpm: BPM,
    cues: [
      { t: s(TL.dotLand), kind: "land", v: 0.9, pan: -0.2, bounces: true },
      { t: s(TL.ringAt), kind: "draw", dur: TL.ringDur / FPS, v: 0.45, pan: -0.2 },
      { t: s(TL.onAt), kind: "whoosh", dur: TL.onDur / FPS, v: 0.35, pan: 0 },
      { t: s(TL.onAt + TL.onDur), kind: "toggle", v: 1, pan: 0.1 },
      { t: s(TL.line1), kind: "rise", dur: 0.4, v: 0.3 },
      { t: s(TL.hopOff), kind: "tick", v: 0.4, pan: 0.1 },
      { t: s(TL.stopLand), kind: "pop", v: 1, pan: 0.25, bounces: true },
      { t: s(TL.exitAt), kind: "whoosh", dur: 0.35, v: 0.55, pan: -0.1 },
      { t: s(TL.beats[0] - 12), kind: "draw", dur: 0.55, v: 0.4, pan: -0.3 },
      { t: s(TL.beats[0]), kind: "land", v: 1, pan: -0.35, note: 0, bounces: true },
      { t: s(TL.beats[1]), kind: "land", v: 1, pan: 0, note: 1, bounces: true },
      { t: s(TL.beats[2]), kind: "land", v: 1, pan: 0.35, note: 2, bounces: true },
      { t: s(TL.beats[2] + 2), kind: "rise", dur: 0.4, v: 0.5 },
      { t: s(TL.beats[2] + 8), kind: "tick", v: 0.3, pan: -0.3 },
      { t: s(TL.beats[2] + 4), kind: "sign", v: 0.7 },
    ],
  };
}
