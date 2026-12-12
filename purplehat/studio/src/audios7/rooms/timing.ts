/**
 * Beat map for "Five rooms, one crew". One tempo for the whole reel:
 * 120 BPM at 30 fps = 15 frames per beat, 60 frames per bar.
 * score.py uses the same boundaries in seconds (frame / 30).
 */
export const FPS = 30;
export const BEAT = 15;
export const BAR = 60;

export const T = {
  intro: 0, // 0.0 s  black, truss line, title
  conf: 90, // 3.0 s  Conferences & Seminars: calm, precise
  corp: 270, // 9.0 s  Corporate: sharp launch, cuts on the beat
  live: 450, // 15.0 s Live Events: loud, punches every beat
  social: 630, // 21.0 s Social Events: warm, half-time
  act: 810, // 27.0 s Brand Activations: playful, syncopated
  crew: 990, // 33.0 s five rooms collapse into one crew (client film)
  logo: 1170, // 39.0 s Audios 7 wordmark resolve
  end: 1320, // 44.0 s
} as const;

/** Length of each craft transition into the next room. */
export const XF = 18;

export const GREEN = "#87BE45";
