/**
 * PheWeek-06 "The floor that answers": beat sheet. 30 fps, 120 bpm (one beat = 15 frames), beat 0 = frame 8.
 * Pure data, no imports (cues.mts builds the steps with walk.ts for the score).
 *
 * One take, no cuts. Nothing replaces anything: footsteps wake the floor, the floor turns out to be a sensed room,
 * the sensed people become tracked points, two points meet, and three of them become the PhE dots.
 */

export const FPS = 30;
export const BPM = 120;
export const FPB = 15;
export const O = 8;
export const bf = (b: number) => Math.round(O + FPB * b);
export const TOTAL = 576;

/** the floor: 12 x 12 tiles on a 90-unit pitch (world units = px of the final frame) */
export const FLOOR = { x: 0, y: 300, cols: 12, rows: 12, pitch: 90, tile: 82, r: 7 };
export const FLOOR_C = { x: FLOOR.x + (FLOOR.cols * FLOOR.pitch) / 2, y: FLOOR.y + (FLOOR.rows * FLOOR.pitch) / 2 };

/** logo dots of placeLogo("primary", { width: 600, left: 90, top: 560 }) (from the master geometry) */
export const DOTS = { P: [107.43, 748.87], h: [467.56, 761.04], E: [672.57, 761.04] } as const;

export const T = {
  hook: bf(0.75),
  hookOut: bf(4.5),
  pull: [bf(3.5), bf(9)] as [number, number],
  wake: bf(9),
  kicker: bf(9.5),
  sense: bf(10),
  sensorDraw: [bf(10), bf(11.5)] as [number, number],
  rings: bf(11.5),
  think: bf(14),
  answer: bf(18),
  textOut: bf(21.5),
  sensorOut: bf(21.5),
  meetPush: [bf(21.5), bf(23.5)] as [number, number],
  meetLine: bf(23),
  pulse: bf(23.5),
  lineOut: bf(24.5),
  toFinal: [bf(24), bf(27.5)] as [number, number],
  land: [bf(26.5), bf(27), bf(27.5)] as [number, number, number],
  clear: bf(28),
  draw: [bf(28.5), bf(30.5)] as [number, number],
  word: bf(30.5),
  tag: bf(31),
  url: bf(32),
  end: TOTAL,
};

export type P2 = [number, number];
export interface VisitorDefT { id: string; dot?: "P" | "h" | "E"; legs: Array<{ pts: P2[]; b0: number; b1: number; stop?: boolean }> }
export const VISITORS: VisitorDefT[] = [
  {
    id: "v1",
    dot: "P",
    legs: [
      {
        b0: 0,
        b1: 26,
        stop: true,
        pts: [[700, 1335], [655, 1190], [560, 1040], [420, 930], [300, 780], [290, 600], [420, 470], [610, 470], [680, 640], [560, 820], [380, 1060], [200, 1080], [112, 920], [107.43, 748.87]],
      },
    ],
  },
  {
    id: "v2",
    dot: "h",
    legs: [
      { b0: 2.5, b1: 22.5, stop: true, pts: [[1045, 1255], [905, 1150], [775, 985], [700, 790], [560, 660], [390, 640], [250, 790], [270, 960], [400, 1035], [522, 1018]] },
      { b0: 23.5, b1: 26.5, stop: true, pts: [[522, 1018], [484, 890], [467.56, 761.04]] },
    ],
  },
  {
    id: "v3",
    dot: "E",
    legs: [
      { b0: 3, b1: 22, stop: true, pts: [[700, 318], [600, 430], [560, 560], [690, 640], [880, 600], [1000, 740], [960, 960], [820, 1060], [700, 1030], [618, 1018]] },
      { b0: 24, b1: 27, stop: true, pts: [[618, 1018], [662, 890], [672.57, 761.04]] },
    ],
  },
  {
    id: "v4",
    legs: [{ b0: 4.5, b1: 20.5, pts: [[55, 1345], [220, 1250], [430, 1190], [650, 1230], [860, 1190], [985, 1040], [1070, 860], [1190, 770]] }],
  },
  {
    id: "v5",
    legs: [{ b0: 5, b1: 21, pts: [[1010, 330], [870, 420], [760, 600], [610, 790], [430, 760], [250, 600], [120, 440], [-90, 340]] }],
  },
];

