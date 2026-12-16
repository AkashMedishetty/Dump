/**
 * Beat sheet for the brushstroke film. 90 bpm at 30 fps: one beat = 20 frames, an eighth = 10.
 * The painting's stroke onsets (tools/paint.py WINDOWS) are pulled onto the eighths, so the brush swishes in the
 * score land with the strokes.
 */
export const FPS = 30;
export const BPM = 90;
export const BEAT = 20;
export const b = (n: number) => Math.round(n * BEAT);

export const T = {
  /** painting: strokes from frame 1 to ~202 (layers 0..4, see tools/paint.py WINDOWS) */
  paintEnd: 204,
  /** the event label rises once the painting is resolved */
  labelIn: b(10.5),
  labelOut: b(13.5),
  /** the strokes lift and start to flow */
  flow: b(14),
  /** strokes are called to the mark (staggered along the pen order) */
  regroup: b(15.5),
  regroupDur: 36,
  /** the master mark inks over the painted one */
  pen: b(19.5),
  /** P, h, E dots land */
  dots: [b(20), b(20.5), b(21)] as [number, number, number],
  /** wordmark, tagline, url */
  word: b(21) + 2,
  tag: b(21) + 4,
  url: b(21) + 10,
};

/** end: the end card holds >= 2.5 s after it settles (~frame 446) */
export const TOTAL = b(26.2);
