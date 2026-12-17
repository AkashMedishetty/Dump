/**
 * World + camera for "More of a comment than a question".
 *
 * World units are px at camera zoom 1. The hall is seen from the back rows: the stage (a screen, a lectern and the
 * moderator) at the top, rows of delegates below, nearer rows lower on screen and a touch larger.
 *
 * screen = (world - cam) * z + (540, 960), then a small roll about the frame centre.
 */
import TL from "./timeline.json";
import { EASE, clamp01, keys, lerp, prog } from "../../../phe/motion";

export const T = TL;
export const FPS = TL.fps;
export const W = 1080, H = 1920;

// ------------------------------------------------------------------ hall geometry (world)

export const PLATE = { x: 40, y: 200, w: 1000, h: 562 };
export const STAGE = { floorY: 830, lipY: 904 };
export const LECTERN = { x: 870, y: 650, w: 150, h: 254 };
export const MOD = { x: 945, headY: 520, r: 44 };
export const ROWS = 20;
export const ROW0 = 1040;
export const PITCH_Y = 140;
export const PITCH_X = 150;
export const seatX = (r: number, c: number) => -1270 + c * PITCH_X + (r % 2) * (PITCH_X / 2);
export const seatY = (r: number) => ROW0 + r * PITCH_Y;
export const rowK = (r: number) => 1 + 0.028 * r;
export const COLS = 25;

/** the delegate with the comment: row 2, standing */
export const SPK = { r: 2, c: 11 };
export const spkX = seatX(SPK.r, SPK.c);
export const spkHeadY = seatY(SPK.r) - 92;
export const spkR = 34 * rowK(SPK.r) * 1.06;
/** where the bubble's tail points (top of the speaker's head) */
export const SPK_TIP = { x: spkX + 6, y: spkHeadY - spkR - 14 };

/** delegates who raise a hand with a question (row, col); they pop on T.hands */
export const HANDS: Array<[number, number]> = [
  [3, 14], [4, 8], [5, 16], [5, 5], [6, 12], [7, 15], [8, 9], [9, 13],
];

/** the question card on the stage screen (world) */
export const PLATE_CARD = { x: 84, y: 372, s: 0.84 };
export const CARD_W = 900, CARD_H = 210;

// ------------------------------------------------------------------ camera

export interface Cam { x: number; y: number; z: number; r: number }

const thump = (f: number, at: number, amp: number) => (f >= at && f < at + 10 ? amp * Math.sin(((f - at) / 10) * Math.PI * 2.5) * Math.exp(-(f - at) / 3) : 0);

export const Z_WIDE = 0.6;
/** hall camera. Before the list: the hook and the long zoom-out. After the list: the stage view. */
export function camAt(f: number): Cam {
  if (f < 200) {
    const [z0, z1] = T.zoom;
    // a slow, steady pull for most of the comment, then a speed ramp into the swallow
    const v = clamp01((f - z0) / (z1 - z0));
    const g = v < 0.12 ? (v * v) / 0.24 : v - 0.06;
    const e = (0.6 * g + 0.4 * Math.pow(v, 5)) / 0.964;
    const lz = lerp(Math.log(1.3), Math.log(Z_WIDE), e);
    const z = Math.exp(lz);
    const u = clamp01((Math.log(1.3) - lz) / (Math.log(1.3) - Math.log(Z_WIDE)));
    const x = lerp(466, 560, EASE.pulse(u));
    const y = lerp(807, 978, EASE.pulse(u));
    const shake = thump(f, T.hook.thump[0], 16) + thump(f, T.hook.thump[1], 9);
    const drift = Math.sin(f / 23) * 3;
    const punch = 1 + 0.05 * Math.exp(-Math.max(0, f - T.hook.thump[0]) / 3) + (f >= T.hook.thump[1] ? 0.03 * Math.exp(-(f - T.hook.thump[1]) / 3) : 0);
    return { x: x + drift / z, y: y - shake / z, z: z * punch, r: lerp(0, -1.2, EASE.pulse(u)) + 0.4 * Math.sin(f / 31) };
  }
  // stage view: wide as the card lands, then a push towards the moderator and the screen
  const a = T.flight[0], d = T.ding;
  // starts tight on the screen, pulls back as the card lands to reveal stage + moderator, then pushes in
  const z = keys(f, [[a - 2, 1.5], [d, 1.0, "arrive"], [d + 42, 1.14, "travel"], [400, 1.16, "arrive"]]);
  const x = keys(f, [[a - 2, 470], [d, 560, "arrive"], [d + 42, 610, "travel"]]);
  const y = keys(f, [[a - 2, 470], [d, 700, "arrive"], [d + 42, 712, "travel"]]);
  const bump = f >= d && f < d + 12 ? 0.018 * Math.sin(((f - d) / 12) * Math.PI) : 0;
  return { x, y, z: z * (1 + bump), r: keys(f, [[a - 2, 1.4], [d + 40, 0, "travel"]]) };
}

export const camTransform = (c: Cam) =>
  `rotate(${c.r.toFixed(3)} 540 960) translate(540 960) scale(${c.z.toFixed(4)}) translate(${(-c.x).toFixed(2)} ${(-c.y).toFixed(2)})`;

export function toScreen(c: Cam, x: number, y: number) {
  const sx = (x - c.x) * c.z, sy = (y - c.y) * c.z;
  const a = (c.r * Math.PI) / 180;
  return { x: 540 + sx * Math.cos(a) - sy * Math.sin(a), y: 960 + sx * Math.sin(a) + sy * Math.cos(a) };
}

// ------------------------------------------------------------------ question list (screen space, before the list camera)

export const QUESTIONS = [
  { lines: ["Can we get the slides", "after the session?"], row: "Row 2", base: 14 },
  { lines: ["Is there a hybrid option", "for remote teams?"], row: "Row 11", base: 12 },
  { lines: ["How does this scale to", "Demo Conference 2027?"], row: "Row 7", base: 11 },
  { lines: ["What would you do", "differently next time?"], row: "Row 5", base: 6 },
];
export const HERO_Q = 2;
export const LIST = { x: 90, top: 490, pitch: 236 };
export const UPV = { x: 88, y: 84, r: 46 };

export function countAt(i: number, f: number) {
  let n = QUESTIONS[i].base;
  if (i === HERO_Q) n += T.votes.filter((v) => f >= v).length;
  for (const [k, v] of T.otherVotes) if (k === i && f >= v) n += 1;
  return n;
}
export function rankAt(f: number): number[] {
  const idx = QUESTIONS.map((_, i) => i);
  idx.sort((a, b) => countAt(b, f) - countAt(a, f) || a - b);
  const rank: number[] = [];
  idx.forEach((q, r) => (rank[q] = r));
  return rank;
}
const RANK_EVENTS = (() => {
  const ev: number[] = [];
  let prev = rankAt(200).join();
  for (let f = 201; f < 340; f++) {
    const cur = rankAt(f).join();
    if (cur !== prev) ev.push(f);
    prev = cur;
  }
  return ev;
})();
export const rankEvents = () => RANK_EVENTS;
/** continuous slot (0 = top) of question i: cards slide to their new rank with an overshoot */
export function slotAt(i: number, f: number) {
  let s = rankAt(200)[i];
  let prevRank = s;
  for (const e of RANK_EVENTS) {
    const r = rankAt(e)[i];
    s += (r - prevRank) * prog(f, e + 1, 11, EASE.overshoot);
    prevRank = r;
  }
  return s;
}
/** the list sheet's top edge (screen y) while it swipes up */
export const sheetY = (f: number) => keys(f, [[T.sheet[0], 1980], [T.sheet[1], 0, "enter"]]);
/** the list camera: a slow push with small bumps when the order changes */
export function listCam(f: number) {
  let s = 1 + 0.08 * prog(f, T.sheet[1], 112, "pulse");
  for (const e of RANK_EVENTS) s += f >= e && f < e + 12 ? 0.03 * Math.sin(((f - e) / 12) * Math.PI) : 0;
  const r = lerp(-1.6, 0.4, prog(f, T.sheet[0], 120, "pulse"));
  return { s, r, ox: 540, oy: 1000 };
}
export function listToScreen(f: number, x: number, y: number) {
  const c = listCam(f);
  const a = (c.r * Math.PI) / 180;
  const dx = (x - c.ox) * c.s, dy = (y - c.oy) * c.s;
  return { x: c.ox + dx * Math.cos(a) - dy * Math.sin(a), y: c.oy + dx * Math.sin(a) + dy * Math.cos(a), s: c.s, r: c.r };
}
