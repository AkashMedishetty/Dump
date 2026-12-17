/**
 * PheWeek-06 scene state: the floor's tiles (reveal, light, ripple, pulse, clear), the walkers and the one camera.
 * Every value is a pure function of the frame.
 */
import { EASE, clamp01, lerp } from "../../../phe/motion";
import { bez } from "../../mediums/onetake/geom";
import { buildWalker, centroid, type Step, type Walker } from "./walk";
import { DOTS, FLOOR, FLOOR_C, T, VISITORS, bf } from "./timeline";

export const W = 1080, H = 1920;

let _w: Walker[] | null = null;
export const walkers = () => (_w ??= VISITORS.map((d, i) => settleFeet(buildWalker(d, i, bf))));
/** feet that never step again: people who leave lift them a beat later; people who stay hand their light to the dot */
function settleFeet(w: Walker): Walker {
  const n = w.steps.length;
  const end = w.def.dot ? T.land[["P", "h", "E"].indexOf(w.def.dot)] : null;
  for (const s of w.steps.slice(n - 2)) if (!isFinite(s.lift)) s.lift = end ?? s.f + 15;
  return w;
}
export const allSteps = (): Step[] => walkers().flatMap((w) => w.steps);

// ------------------------------------------------------------------ tiles

export interface Tile { i: number; c: number; r: number; x: number; y: number; cx: number; cy: number; steps: Step[]; reveal: number; clear: number }
export const FLOOR_W = FLOOR.cols * FLOOR.pitch, FLOOR_H = FLOOR.rows * FLOOR.pitch;
export const inFloor = (x: number, y: number) => x > FLOOR.x && x < FLOOR.x + FLOOR_W && y > FLOOR.y && y < FLOOR.y + FLOOR_H;
export const tileOf = (x: number, y: number) => (inFloor(x, y) ? Math.floor((y - FLOOR.y) / FLOOR.pitch) * FLOOR.cols + Math.floor((x - FLOOR.x) / FLOOR.pitch) : -1);

/** how fast the floor wakes outward from a footstep (world units per frame) */
const REVEAL_R = 150, REVEAL_V = 16, WAKE_V = 34, CLEAR_V = 42;

let _t: Tile[] | null = null;
export function tiles(): Tile[] {
  if (_t) return _t;
  const out: Tile[] = [];
  for (let r = 0; r < FLOOR.rows; r++)
    for (let c = 0; c < FLOOR.cols; c++) {
      const x = FLOOR.x + c * FLOOR.pitch + (FLOOR.pitch - FLOOR.tile) / 2, y = FLOOR.y + r * FLOOR.pitch + (FLOOR.pitch - FLOOR.tile) / 2;
      out.push({ i: out.length, c, r, x, y, cx: x + FLOOR.tile / 2, cy: y + FLOOR.tile / 2, steps: [], reveal: Infinity, clear: Infinity });
    }
  const steps = allSteps();
  for (const s of steps) {
    const i = tileOf(s.x, s.y);
    if (i >= 0) out[i].steps.push(s);
    if (s.f < T.wake && inFloor(s.x, s.y))
      for (const t of out) {
        const d = Math.hypot(t.cx - s.x, t.cy - s.y);
        if (d < REVEAL_R) t.reveal = Math.min(t.reveal, s.f + d / REVEAL_V);
      }
  }
  // the whole floor wakes on the beat, outward from the first visitor
  const v1 = centroid(walkers()[0], T.wake)!;
  for (const t of out) t.reveal = Math.min(t.reveal, T.wake + Math.hypot(t.cx - v1.x, t.cy - v1.y) / WAKE_V);
  // and clears outward from the three people who stayed
  for (const t of out) {
    const d = Math.min(...Object.values(DOTS).map(([x, y]) => Math.hypot(t.cx - x, t.cy - y)));
    t.clear = T.clear + d / CLEAR_V;
  }
  _t = out;
  return out;
}

export const MEET = { x: 570, y: 1018 };

export interface TileState { show: number; lit: number; bright: number; press: number }
export function tileState(t: Tile, f: number): TileState {
  // appear: pop up out of the paper
  const ur = (f - t.reveal) / 9;
  let show = ur <= 0 ? 0 : EASE.overshoot(clamp01(ur));
  // clear: a small lift, then drop back into the paper
  const uc = (f - t.clear) / 11;
  if (uc > 0) show *= uc < 0.25 ? 1 + 0.06 * EASE.arrive(uc / 0.25) : 1.06 * (1 - EASE.drop(clamp01((uc - 0.25) / 0.75)));
  let lit = 0, press = 0, bright = 0;
  for (const s of t.steps) {
    if (f < s.f) continue;
    const lift = Math.min(s.lift, T.clear + 4);
    // full light on contact, settling to a held glow while the foot stays down
    const held = 1 - 0.32 * EASE.pulse(clamp01((f - s.f - 5) / 10));
    const on = f < lift ? clamp01((f - s.f + 1) / 2) * held : held * Math.exp(-(f - lift) / 7);
    lit = Math.max(lit, on);
    const dp = f - s.f;
    if (dp < 8) press = Math.max(press, Math.sin((Math.PI * dp) / 8) * (dp < 3 ? 1 : 0.8));
  }
  // ripples: every step sends a ring across the neighbouring tiles
  for (const s of allSteps()) {
    const dt = f - s.f;
    if (dt <= 0 || dt > 34 || !inFloor(s.x, s.y)) continue;
    const rr = dt * 8.5, d = Math.hypot(t.cx - s.x, t.cy - s.y);
    const w = 1 - Math.abs(d - rr) / 60;
    if (w > 0) bright += w * (1 - dt / 34) * 0.55;
  }
  // the meeting: every tile pulses once, outward from the two people
  {
    const dt = f - T.pulse;
    if (dt > 0 && dt < 40) {
      const d = Math.hypot(t.cx - MEET.x, t.cy - MEET.y);
      const w = 1 - Math.abs(d - dt * 30) / 110;
      if (w > 0) {
        bright += w;
        press = Math.max(press, -0.6 * w);
      }
    }
  }
  return { show, lit, bright: Math.min(1, bright), press };
}

// ------------------------------------------------------------------ camera

export interface Cam { x: number; y: number; z: number }
const logLerp = (a: number, b: number, u: number) => a * Math.pow(b / a, u);
const mixCam = (a: Cam, b: Cam, u: number): Cam => ({ x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), z: logLerp(a.z, b.z, u) });

/** the floor fills the upper frame and leaves the callout band (y 1266 to 1500) on clean paper */
export const OVERVIEW: Cam = { x: 540, y: 1087, z: 0.8 };
const SENSE: Cam = { x: 540, y: 1072, z: 0.77 };
const THINK: Cam = { x: 556, y: 1066, z: 0.79 };
const ANSWER: Cam = { x: 540, y: 1049, z: 0.84 };
const MEETC: Cam = { x: 572, y: 986, z: 1.5 };
export const FINAL: Cam = { x: 540, y: 960, z: 1 };

function followV1(f: number): Cam {
  const w = walkers()[0];
  let sx = 0, sy = 0, n = 0;
  for (let k = -10; k <= 10; k += 2) {
    const c = centroid(w, Math.max(w.f0, f + k))!;
    sx += c.x;
    sy += c.y;
    n++;
  }
  const z = logLerp(3.7, 2.5, bez(0.4, 0, 0.6, 1)(clamp01(f / T.pull[0])));
  // the walker sits low in frame (the hook reads above); the camera follows x loosely
  return { x: lerp(sx / n, 600, 0.35), y: sy / n - (1170 - H / 2) / z, z };
}

function baseCam(f: number): Cam {
  if (f < T.pull[0]) return followV1(f);
  if (f < T.pull[1] + 1) return mixCam(followV1(f), OVERVIEW, bez(0.55, 0, 0.2, 1)(clamp01((f - T.pull[0]) / (T.pull[1] - T.pull[0]))));
  const seg = (a: Cam, b: Cam, f0: number, f1: number, e = EASE.travel) => mixCam(a, b, e(clamp01((f - f0) / (f1 - f0))));
  if (f < T.sense) return OVERVIEW;
  if (f < T.think) return seg(OVERVIEW, SENSE, T.sense, T.think, EASE.pulse);
  if (f < T.answer) return seg(SENSE, THINK, T.think, T.answer, EASE.pulse);
  if (f < T.meetPush[0]) return seg(THINK, ANSWER, T.answer, T.meetPush[0], EASE.pulse);
  if (f < T.toFinal[0]) return seg(ANSWER, MEETC, T.meetPush[0], T.meetPush[1], bez(0.6, 0, 0.25, 1));
  return seg(MEETC, FINAL, T.toFinal[0], T.toFinal[1], bez(0.5, 0, 0.2, 1));
}

/** hand-held float: alive while the camera travels or waits, dead still at the end */
function floatEnv(f: number) {
  return 1 - clamp01((f - (T.toFinal[1] - 20)) / 20);
}
const n1 = (f: number, s: number) => Math.sin(f * 0.067 + s) * 0.55 + Math.sin(f * 0.131 + 2.1 * s) * 0.3 + Math.sin(f * 0.029 + 0.7 * s) * 0.15;

export function camAt(f: number) {
  const c = baseCam(f);
  const e = floatEnv(f);
  return { ...c, ox: e * 4 * n1(f, 0.3), oy: e * 3.2 * n1(f, 1.9), roll: e * 0.18 * n1(f, 4.1) };
}
export function camTransform(f: number, depth = 1) {
  const c = camAt(f);
  return `translate(${(W / 2 + c.ox * depth).toFixed(3)} ${(H / 2 + c.oy * depth).toFixed(3)}) rotate(${c.roll.toFixed(4)}) scale(${(c.z * depth).toFixed(5)}) translate(${(-c.x).toFixed(3)} ${(-c.y).toFixed(3)})`;
}
/** world point on a plane `depth` times nearer the lens -> screen */
export function toScreen(f: number, x: number, y: number, depth = 1) {
  const c = camAt(f);
  const a = (c.roll * Math.PI) / 180, z = c.z * depth;
  const dx = (x - c.x) * z, dy = (y - c.y) * z;
  return { x: W / 2 + c.ox * depth + dx * Math.cos(a) - dy * Math.sin(a), y: H / 2 + c.oy * depth + dx * Math.sin(a) + dy * Math.cos(a) };
}

export { FLOOR, FLOOR_C };
