/**
 * PhE logo sting: beat sheet. 6 s, 30 fps, 150 bpm (one beat = 12 frames, an eighth = 6). Pure data, no imports,
 * so scripts/phe-cues.mjs can read it with Node and write the cue list for scripts/phe_score.py.
 *
 * The dots are the hero: each one drops onto the baseline on a beat, squashes, rebounds twice and settles; on the
 * "and" after it, it squashes (anticipation) and its letter grows out of it, one continuous pen stroke along the
 * master centre lines. Landings and sprouts interlock, one event per eighth note:
 *
 *   b2    P dot lands            b3.5  P sprouts (stem up, round the bowl)
 *   b3    h dot lands            b4.5  h sprouts (arch back over to the stem, stem grows both ways)
 *   b4    E dot lands            b5.5  E sprouts (bottom bar, bowl, middle bar, then the top bar)
 *   b7    the wordmark rises from behind its line (as the E's top bar lands)
 *   b8    the tagline rises
 *   b8.5  the E dot signs off with one breath; clean hold from ~4 s to the end
 */
export const FPS = 30;
export const BPM = 150;
export const DURATION = 180;
const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

/** rebound of the landings, logo units (brand default 42; 30 keeps it lively but settles inside 1.5 beats) */
export const DROP = { h1: 30, e: 0.36 };

export const TL = {
  /** P, h, E land */
  beats: [B(2), B(3), B(4)] as [number, number, number],
  /** each letter grows out of its dot: [start, duration] */
  sprout: {
    P: [B(3.5), 20],
    h: [B(4.5), 20],
    E: [B(5.5), 22],
  } as Record<"P" | "h" | "E", [number, number]>,
  /** wordmark rise */
  word: [B(7), B(7) + 18] as [number, number],
  /** tagline rise (by line) */
  tag: B(8),
  tagStagger: 4,
  tagDur: 18,
  /** E dot sign-off breath */
  pulse: B(8.5),
};

/**
 * Sound cues (seconds) for scripts/phe_score.py. Original score in F: IV float -> V lift -> I as the mark completes.
 */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  const pans = { P: -0.4, h: 0, E: 0.4 } as const;
  const notes = [0, 2, 4];
  const out: Array<Record<string, unknown>> = [];
  (["P", "h", "E"] as const).forEach((id, i) => {
    out.push({ t: s(TL.beats[i]), kind: "land", v: 1, pan: pans[id], note: notes[i], bounces: DROP });
    const [a, d] = TL.sprout[id];
    out.push({ t: s(a - 1), kind: "tick", v: 0.4, pan: pans[id] });
    out.push({ t: s(a), kind: "draw", dur: d / FPS, v: 0.55, pan: pans[id] });
  });
  out.push({ t: s(TL.sprout.E[0] + TL.sprout.E[1]), kind: "sign", v: 0.5 });
  out.push({ t: s(TL.word[0]), kind: "rise", dur: 0.45, v: 0.4, pan: 0 });
  out.push({ t: s(TL.tag), kind: "rise", dur: 0.5, v: 0.28, pan: 0 });
  out.push({ t: s(TL.pulse + 4), kind: "pop", v: 0.6, pan: 0.4, note: 7 });
  return {
    name: "phe-sting",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "F",
    chords: [
      { beat: 0, chord: "IVmaj9" },
      { beat: 3, chord: "V6sus" },
      { beat: 6, chord: "Imaj9" },
    ],
    plucks: { from: 2, to: 10, every: 1, v: 0.2 },
    cues: out.sort((a, b) => (a.t as number) - (b.t as number)),
  };
}
