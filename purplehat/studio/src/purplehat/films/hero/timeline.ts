/**
 * PhE hero logo film: beat sheet. 15 s, 30 fps, 120 bpm (one beat = 15 frames, an eighth = 7.5).
 * Pure data, no imports, so scripts/phe-cues.mjs can read it with Node and write the cue list for scripts/phe_score.py.
 *
 *   ACT 1  one dot      b1    a single Electric Blue dot drops and bounce-lands; a capsule draws round it
 *                      b3    the toggle switches on (anticipation, travel, squash against the end)
 *   ACT 2  the room     b4    the camera pulls right out; a field of capsules, people (rings) and stroke-gap-dot
 *                            lanes builds outward from the toggle on the eighths; toggles in the field switch on
 *   ACT 3  gather       b10   the field reels away inward as the camera pushes back in; the capsule lets the dot go
 *                      b12.5 the dot swells into one large Electric Blue disc (bounded, never a blue ground), breathes,
 *                            and gathers back down to the E dot with an undershoot and settle
 *   ACT 4  the mark     b16   P dot lands on the floor line, b17 the h dot, b18 the E dot hops (it was the hero dot);
 *                            the letters draw on along their centre lines; the camera sweeps back to the lockup
 *   ACT 5  sign-off     b22   wordmark rises, then the tagline and the URL; b25 the dots breathe P, h, E. Clean hold.
 */
export const FPS = 30;
export const BPM = 120;
export const DURATION = 450;
/** frame of beat n */
export const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

/** the brand's landing physics (logo units) */
export const DROP = { h1: 42, e: 0.36 };

export const TL = {
  // act 1
  heroLand: B(1),
  ripple1: [B(1), 20] as [number, number],
  capDraw: [B(1) + 3, 20] as [number, number],
  toggle: B(3),
  toggleDur: 10,
  // act 2
  pull: [B(4) - 4, 28] as [number, number],
  fieldIn: B(4),
  chorus: B(6),
  // act 3
  fieldOut: B(10) - 4,
  push: [B(10), 36] as [number, number],
  capRetract: [B(11) + 6, 14] as [number, number],
  iris: B(12.5),
  irisGrow: 12,
  irisHold: 5,
  irisOpen: 18,
  // act 4
  floor: [B(15) + 2, 20] as [number, number],
  lands: [B(16), B(17), B(18)] as [number, number, number],
  hop: [B(17.5), B(18)] as [number, number],
  strokes: {
    P: [B(18) + 2, 24],
    "h-stem": [B(18.5), 16],
    "h-arch": [B(18.5) + 6, 18],
    "E-top": [B(19) + 4, 15],
    "E-bowl": [B(19) + 6, 22],
  } as Record<string, [number, number]>,
  floorOut: [B(20) + 2, 18] as [number, number],
  satOut: B(20) + 6,
  // act 5
  word: [B(22), 16] as [number, number],
  tag: B(22) + 12,
  url: B(23) + 9,
  breath: B(25),
};

/** sound cues (seconds) for scripts/phe_score.py. Original score in D: IV float, I lift, vi tension, V sus, I home. */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  const out: Array<Record<string, unknown>> = [];
  // act 1
  out.push({ t: s(TL.heroLand - 9), kind: "whoosh", dur: 0.3, v: 0.25, pan: 0 });
  out.push({ t: s(TL.heroLand), kind: "land", v: 1, pan: -0.1, note: 4, bounces: DROP });
  out.push({ t: s(TL.capDraw[0]), kind: "draw", dur: TL.capDraw[1] / FPS, v: 0.6, pan: -0.1 });
  out.push({ t: s(TL.toggle - 4), kind: "tick", v: 0.45, pan: -0.15 });
  out.push({ t: s(TL.toggle + TL.toggleDur), kind: "toggle", v: 1, pan: 0.15 });
  // act 2: the pull and the field
  out.push({ t: s(TL.pull[0]), kind: "whoosh", dur: 0.9, v: 0.75, pan: 0 });
  out.push({ t: s(TL.fieldIn + 6), kind: "rise", dur: 1.0, v: 0.35, pan: 0, note: 4 });
  for (let i = 0; i < 8; i++) out.push({ t: s(TL.fieldIn + 4 + i * 7.5), kind: "tick", v: 0.18 + 0.03 * (i % 3), pan: ((i % 4) - 1.5) * 0.4 });
  for (let i = 0; i < 6; i++) out.push({ t: s(TL.chorus + i * 7.5 + 8), kind: "toggle", v: 0.42, pan: [-0.6, 0.5, -0.3, 0.7, -0.7, 0.3][i] });
  // act 3
  out.push({ t: s(TL.fieldOut), kind: "whoosh", dur: 1.1, v: 0.6, pan: 0 });
  out.push({ t: s(TL.capRetract[0]), kind: "draw", dur: TL.capRetract[1] / FPS, v: 0.45, pan: 0.1 });
  out.push({ t: s(TL.iris - 4), kind: "tick", v: 0.5, pan: 0.1 });
  out.push({ t: s(TL.iris), kind: "whoosh", dur: 0.45, v: 0.8, pan: 0 });
  out.push({ t: s(TL.iris + TL.irisGrow), kind: "pop", v: 0.7, pan: 0, note: 0 });
  out.push({ t: s(TL.iris + TL.irisGrow + TL.irisHold), kind: "whoosh", dur: 0.6, v: 0.55, pan: 0 });
  // act 4
  out.push({ t: s(TL.floor[0]), kind: "draw", dur: TL.floor[1] / FPS, v: 0.35, pan: 0 });
  const pans = [-0.45, 0, 0.45];
  const notes = [0, 2, 4];
  TL.lands.forEach((f, i) => {
    if (i < 2) out.push({ t: s(f), kind: "land", v: 1, pan: pans[i], note: notes[i], bounces: DROP });
  });
  out.push({ t: s(TL.hop[0] - 3), kind: "tick", v: 0.4, pan: pans[2] });
  out.push({ t: s(TL.lands[2]), kind: "pop", v: 1, pan: pans[2], note: 4 });
  for (const [id, [a, d]] of Object.entries(TL.strokes)) {
    const pan = id === "P" ? -0.4 : id.startsWith("h") ? 0 : 0.4;
    out.push({ t: s(a), kind: "draw", dur: d / FPS, v: 0.5, pan });
  }
  out.push({ t: s(TL.floorOut[0]), kind: "whoosh", dur: 0.5, v: 0.3, pan: 0 });
  out.push({ t: s(TL.strokes["E-bowl"][0] + TL.strokes["E-bowl"][1]), kind: "sign", v: 0.55, pan: 0.2 });
  // act 5
  out.push({ t: s(TL.word[0]), kind: "rise", dur: 0.5, v: 0.4, pan: 0, note: 4 });
  out.push({ t: s(TL.tag), kind: "rise", dur: 0.5, v: 0.25, pan: 0, note: 2 });
  out.push({ t: s(TL.breath - 8), kind: "pop", v: 0.3, pan: -0.45, note: 2 });
  out.push({ t: s(TL.breath - 4), kind: "pop", v: 0.35, pan: 0, note: 4 });
  out.push({ t: s(TL.breath), kind: "pop", v: 0.55, pan: 0.45, note: 7 });
  return {
    name: "phe-hero",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "D",
    chords: [
      { beat: 0, chord: "IVmaj9" },
      { beat: 4, chord: "Iadd9" },
      { beat: 8, chord: "IVmaj7" },
      { beat: 10, chord: "VIm9" },
      { beat: 13, chord: "V6sus" },
      { beat: 16, chord: "IVmaj9" },
      { beat: 18, chord: "Imaj9" },
      { beat: 22, chord: "IVmaj9" },
      { beat: 25, chord: "Imaj9" },
    ],
    plucks: { from: 4, to: 26, every: 1, v: 0.16 },
    cues: out.sort((a, b) => (a.t as number) - (b.t as number)),
  };
}
