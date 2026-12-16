/**
 * Beat sheet for PheMedium_crowd. 100 bpm at 30 fps = 18 frames a beat. Self-contained (no imports) so the cue
 * exporter can read it in plain Node.
 */
export const FPS = 30;
export const BPM = 100;
export const FPB = 18;
export const B = (n: number) => Math.round(n * FPB);
export const TOTAL = B(33); // 594 frames, 19.8 s

/** film frame f shows simulation frame f + SIM_OFFSET (the crowd has been walking up to the doors already) */
export const SIM_OFFSET = 44;

export const SIM = {
  v: { spawnFrom: 0, spawnTo: 120, scan: 2, seed: 3, youSpawn: 224, entOpen: B(1.5) + 44 },
  h: { spawnFrom: 0, spawnTo: 136, scan: 2, seed: 5, youSpawn: 286, entOpen: B(1.5) + 44 },
} as const;

export const T = {
  draftStart: 0,
  entranceOpen: B(1.5), // 27: the entrance doors swing open, the crowd pours in
  hallDoorsOpen: B(5), // 90
  youLand: B(20), // 360: you take the last seat, the E dot
  partitions: B(21), // 378: doors open - the hall partitions fold away, the mark reads
  dolly: B(24), // 432: camera pulls back to the end-card framing, the plan lifts off the paper
  dollyDur: B(3),
  strokes: B(24.5), // 441: the master strokes draw over the crowd
  strokesDur: B(1.75),
  dotP: B(26), // 468
  doth: B(26.5), // 477
  dotE: B(27), // 486
  word: B(27) + 4,
  tag: B(27) + 8,
  url: B(27) + 14,
  settled: B(27) + 30, // 516
} as const;

/** the camera finds you in the crowd and walks with you between these frames (eases 44 in, 50 out) */
export const FOLLOW = {
  v: { in: 176, out: 296, s: 2.1, fs: { x: 540, y: 1060 } },
  h: { in: 232, out: 300, s: 1.9, fs: { x: 960, y: 600 } },
} as const;
