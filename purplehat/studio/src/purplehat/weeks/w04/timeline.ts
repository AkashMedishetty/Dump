/**
 * Beat sheet for PheWeek-04 "Doors" (Show Call 01). 120 bpm at 30 fps = 15 frames a beat.
 * Self-contained (no imports) so the cue exporter can read it in plain Node.
 *
 * The countdown runs in real time: the show clock reads 19:29:52 on frame 0 and 19:30:00 on the Doors GO (8 s).
 * Cues are called every 3 beats against the clock's 2-beat tick (a quiet 3-against-2).
 */
export const FPS = 30;
export const BPM = 120;
export const FPB = 15;
export const B = (n: number) => Math.round(n * FPB);
export const TOTAL = B(40); // 600 frames, 20.0 s

/** show clock: seconds past 19:29:00 at frame 0 */
export const CLOCK0 = 52;

/** film frame f shows simulation frame f + SIM_OFFSET (the crowd has gathered at the doors already) */
export const SIM_OFFSET = 200;
export const SIM = { spawnFrom: 0, spawnTo: 150, scan: 0, seed: 7, youSpawn: 20 } as const;

export interface Cue { q: string; dept: string; text: string; go: number; standby: number }
const STBY = 21; // standby is called ~0.7 s ahead of each GO
const mk = (q: string, dept: string, text: string, goBeat: number): Cue => ({ q, dept, text, go: B(goBeat), standby: B(goBeat) - STBY });
export const CUES: Cue[] = [
  mk("Q1", "Lighting", "House to half", 4),
  mk("Q2", "Sound", "Walk-in music out", 7),
  mk("Q3", "Video", "LED wall: opener", 10),
  mk("Q4", "Stage", "Presenter mic live", 13),
  mk("Q5", "Front of house", "Doors", 16),
];

export const T = {
  draft: 0, // the plan is already drawn; nothing builds in front of the hook
  doors: B(16), // 240: 19:30:00, the doors swing
  headerOut: B(25.5), // 383: clock and cue rows exit
  line: B(26.7), // 401: "You will never / hear the call."
  lineOut: B(30.4), // 456: gone before the mark starts drawing
  lift: B(30.5), // 457: the drawing lifts off the paper, the house goes dark
  heroDepart: B(31.4),
  end: [B(32.5), B(33), B(33.5)] as [number, number, number], // 480 / 487 / 495: P, h, E land
} as const;
