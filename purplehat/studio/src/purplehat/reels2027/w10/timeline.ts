/**
 * PhE reels 2027, week 10: "Ramzan nights". 30 fps, 90 bpm (one beat = 20 frames), 17.5 s.
 *
 * Pure data + pure maths, no imports: scripts/phe-cues.mjs reads this file with Node and writes the cue list for
 * scripts/phe_score.py, and Reel.tsx uses the very same numbers, so every sound sits on its picture event.
 *
 *   0.0  close on one Electric Blue lamp: it drops in and lands (bell); the camera pulls back
 *   0.6  its cord draws up, the middle string draws out of it; two more strings follow; unlit lamps drop onto them
 *   2.7  the lamps light in three waves (centre out, left to right, right to left): a vibraphone arpeggio
 *   5.7  a new crescent waxes in the sky
 *   6.3  "Ramzan Mubarak." rises; the blue lamp hops off its cord and lands as the full stop
 *  11.0  the strings part at the centre and run out to the edges, the words drop away
 *  12.9  end card (PhE lockup, tagline, URL); the full stop leaps in as the E dot; held 3 s
 */
export const FPS = 30;
export const BPM = 90;
export const DURATION = 525;
export const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

/** strings: 3 x 9 lamps; lamp i hangs at bezier u = (i + 1) / 10. The blue lamp is the middle string's centre lamp. */
export const STRINGS = 3;
export const LAMPS = 9;
export const BLUE = { s: 1, i: 4 };
export const lampU = (i: number) => (i + 1) / (LAMPS + 1);

/** how each string draws on: from the left end, from its centre outward, from the right end */
export const DRAW = [
  { start: 30, dur: 34, from: "left" as const },
  { start: 24, dur: 30, from: "centre" as const },
  { start: 38, dur: 34, from: "right" as const },
];
/** authored draw ease (cubic out: the pen starts fast, settles at the end; never linear) and its inverse */
export const drawEase = (u: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, u)), 3);
const drawEaseInv = (x: number) => 1 - Math.pow(1 - x, 1 / 3);
/** fraction of the draw at which the pen passes lamp i of string s */
const passAt = (s: number, i: number) => {
  const u = lampU(i);
  const f = DRAW[s].from;
  return f === "left" ? u : f === "right" ? 1 - u : Math.abs(u - 0.5) * 2;
};
/** frame lamp (s, i) starts to drop onto its cord (the pen has just passed its hook) */
export const hangAt = (s: number, i: number) => Math.round(DRAW[s].start + DRAW[s].dur * drawEaseInv(Math.min(0.999, passAt(s, i))));
export const HANG_DUR = 8; // frames from hook to landing at the end of its cord

/** the light waves: centre out on the middle string, left to right on the top, right to left on the bottom */
export const WAVE = [
  { start: B(5.5), step: 3, order: (i: number) => i }, // top string, L -> R
  { start: B(4), step: 4, order: (i: number) => Math.abs(i - 4) - 1 }, // middle string, centre out (blue lamp already lit)
  { start: B(7), step: 3, order: (i: number) => 8 - i }, // bottom string, R -> L
];
export const lightAt = (s: number, i: number) => WAVE[s].start + WAVE[s].order(i) * WAVE[s].step;

export const TL = {
  blueLand: 15, // the first lamp lands (bell)
  blueFall: 3,
  cordUp: 17, // its cord draws up to the hook
  cordDur: 8,
  swayIn: 70, // strings begin to breathe
  moonAt: B(8.5), // 170: the crescent waxes
  moonDur: 30,
  label: B(9.5), // 190
  line1: B(10), // 200
  line2: B(10.5), // 210
  hopOff: B(10.5) + 6, // 216: the blue lamp leaves its cord...
  stopLand: B(11.5), // 230: ...and lands as the full stop of "Mubarak."
  sub: B(11.5) + 6, // 236
  shimmer: B(12.5), // 250: once the full stop has landed, a slow swell runs along the lamps
  reelIn: B(16.5), // 330: the strings part at the centre and run out to the edges; lamps pop out as the pen passes
  reelDur: 30,
  exitAt: B(17), // 340: copy drops away
  stopPulse: B(18), // 360: alone on the page, the full stop breathes once (1 -> 1.25 -> 1) before the logo draws
  stopPulseDur: 14,
  heroDepart: B(20.5) - 22, // 388: the full stop leaps to the E
  beats: [B(19.5), B(20), B(20.5)] as [number, number, number], // 390, 400, 410: P, h, E land
};

/** scale degrees (major, 0 = D) for the light waves: a rising, open vibraphone line */
const WAVE_NOTES = [
  [0, 1, 2, 4, 5, 7, 8, 9, 11], // top: climbs
  [4, 4, 5, 7, 0, 7, 5, 4, 4], // middle: centre out (symmetric pairs sound together)
  [11, 9, 8, 7, 5, 4, 2, 1, 0], // bottom: R -> L, order reversed so it also climbs in time
];

export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  const out: Array<Record<string, unknown>> = [];
  // the first lamp: lands with a bell
  out.push({ t: s(TL.blueLand), kind: "land", v: 0.8, pan: 0, note: 4, bounces: { h1: 14, e: 0.3 } });
  out.push({ t: s(TL.blueLand), kind: "sign", v: 0.55 });
  out.push({ t: s(TL.cordUp), kind: "draw", dur: TL.cordDur / FPS, v: 0.25, pan: 0 });
  // strings draw on
  DRAW.forEach((d, k) => out.push({ t: s(d.start), kind: "draw", dur: d.dur / FPS, v: 0.32, pan: [-0.4, 0, 0.4][k] }));
  // unlit lamps drop onto their cords: tiny ticks, panned by position
  for (let si = 0; si < STRINGS; si++)
    for (let i = 0; i < LAMPS; i++) {
      if (si === BLUE.s && i === BLUE.i) continue;
      out.push({ t: s(hangAt(si, i) + HANG_DUR), kind: "tick", v: 0.1, pan: +((lampU(i) - 0.5) * 1.4).toFixed(2) });
    }
  // the light waves: pitched pops (a vibraphone arpeggio)
  for (let si = 0; si < STRINGS; si++)
    for (let i = 0; i < LAMPS; i++) {
      if (si === BLUE.s && i === BLUE.i) continue;
      out.push({ t: s(lightAt(si, i)), kind: "pop", v: 0.3, pan: +((lampU(i) - 0.5) * 1.4).toFixed(2), note: WAVE_NOTES[si][i] + 7 });
    }
  // the crescent
  out.push({ t: s(TL.moonAt), kind: "rise", dur: TL.moonDur / FPS, v: 0.3, pan: 0.4, note: 4 });
  out.push({ t: s(TL.moonAt + TL.moonDur - 6), kind: "sign", v: 0.32 });
  // greeting
  out.push({ t: s(TL.line1), kind: "rise", dur: 0.4, v: 0.22, pan: -0.1 });
  out.push({ t: s(TL.line2), kind: "rise", dur: 0.4, v: 0.18, pan: 0 });
  out.push({ t: s(TL.hopOff), kind: "whoosh", dur: (TL.stopLand - TL.hopOff) / FPS, v: 0.28, pan: 0.1 });
  out.push({ t: s(TL.stopLand), kind: "pop", v: 1, pan: 0.25, note: 0 });
  out.push({ t: s(TL.sub), kind: "rise", dur: 0.35, v: 0.14, pan: -0.2 });
  // reel in + exit
  out.push({ t: s(TL.reelIn), kind: "draw", dur: TL.reelDur / FPS, v: 0.3, pan: 0 });
  out.push({ t: s(TL.exitAt), kind: "whoosh", dur: 0.4, v: 0.4, pan: 0 });
  out.push({ t: s(TL.stopPulse), kind: "pop", v: 0.34, pan: 0.15, note: 4 });
  // end card
  out.push({ t: s(TL.beats[0] - 14), kind: "draw", dur: 0.6, v: 0.4, pan: -0.3 });
  out.push({ t: s(TL.beats[0]), kind: "land", v: 1, pan: -0.35, note: 0, bounces: { h1: 42, e: 0.36 } });
  out.push({ t: s(TL.beats[1]), kind: "land", v: 1, pan: 0, note: 2, bounces: { h1: 42, e: 0.36 } });
  out.push({ t: s(TL.beats[2]), kind: "land", v: 1, pan: 0.35, note: 4 });
  out.push({ t: s(TL.beats[2] + 2), kind: "rise", dur: 0.4, v: 0.4, pan: 0 });
  out.push({ t: s(TL.beats[2]), kind: "sign", v: 0.8 });
  out.push({ t: s(TL.beats[2] + 8), kind: "tick", v: 0.3, pan: -0.3 });
  return {
    name: "phe-reel-2027-w10-ramzan-nights",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "D",
    // Dmaj7 -> Bm9 -> Gmaj7 -> Asus (lift into the greeting) -> Dmaj9 as the full stop lands; again for the end card
    chords: [
      { beat: 0, chord: "Imaj7" },
      { beat: 4, chord: "VIm9" },
      { beat: 7, chord: "IVmaj7" },
      { beat: 9.5, chord: "Vsus" },
      { beat: 11.5, chord: "Imaj9" },
      { beat: 15, chord: "VIm9" },
      { beat: 16.5, chord: "IVmaj7" },
      { beat: 18.5, chord: "Vsus" },
      { beat: 20.5, chord: "Imaj9" },
    ],
    plucks: { from: 1, to: 16.5, every: 1, v: 0.2 },
    cues: out,
  };
}
