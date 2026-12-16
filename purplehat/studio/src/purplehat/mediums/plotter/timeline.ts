/**
 * Plotter film timeline: 30 fps, 90 bpm (one beat = 20 frames), 18 s. Cuts and landings sit on the beat grid.
 *
 *   0  shot A   macro, real time: the pen lands and draws one person in the audience (head, rim light, shoulders)
 *  80  shot B   (beat 4) the lectern, the speaker, the LED wall's tile grid
 * 140  shot C   (beat 7) the rig: fixture, beams, truss; then one continuous pull-back while the plot speeds up
 * 296           the last line (the plate edge) closes the drawing: the PhE mark is the paper that was never touched
 * 324           a marker inks the mark along its master centre lines, in the brand's stroke order
 * 360/370/380   a blue pen dabs the three dots (beat 18, its "and", beat 19)
 * 400  cut     (beat 20) clean sheet: the lockup, "We compose experiences." plotted glyph by glyph, the URL
 * 540           end (hold >= 2.5 s after the end card settles)
 */
import { GEOMETRY } from "../../../phe/brand/phe-logo.js";
import type { Plot } from "./scene";

export const FPS = 30;
export const BEAT = 20;
export const DURATION = 540;

export const T = {
  penDown: 8,
  cutB: 80,
  cutC: 140,
  pullFrom: 156,
  pullTo: 292,
  plateLine: [280, 296] as [number, number],
  plotEnd: 296,
  /** the arm parks: lifts and leaves the frame */
  armOut: [297, 310] as [number, number],
  /** the marker arm comes in */
  armIn: [310, 322] as [number, number],
  /** camera glides from the reveal to the end-card framing */
  glide: [318, 378] as [number, number],
  marker: {
    P: [322, 332],
    "h-stem": [334, 338],
    "h-arch": [339, 345],
    "E-top": [347, 350],
    "E-bowl": [351, 358],
  } as Record<string, [number, number]>,
  /** frames each dot is complete (beat 18, its "and", beat 19); the spiral fills in the `dotFill` frames before */
  dots: [360, 370, 380] as [number, number, number],
  dotFill: 6,
  /** the arm leaves after the last dot */
  armLeave: [381, 394] as [number, number],
  cut: 400,
  word: [402, 416] as [number, number],
  tag: [408, 450] as [number, number],
  url: 454,
  end: DURATION,
};

export const STROKE_ORDER = GEOMETRY.strokes.map((s) => s.id);

// ------------------------------------------------------------------ easing

export const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
export const seg = (f: number, a: number, b: number) => clamp01((f - a) / (b - a));
export const inOut = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - (-2 * u + 2) ** 3 / 2);
export const outCubic = (u: number) => 1 - (1 - u) ** 3;
export const inOutSine = (u: number) => -(Math.cos(Math.PI * u) - 1) / 2;
/** smooth "travel" curve: slow out of the hold, long settle (no linear tails) */
export const travel = (u: number) => {
  const a = inOut(u);
  return a;
};

// ------------------------------------------------------------------ the plot clock: film frame -> plot units

export interface Clock {
  at: (f: number) => number;
  /** which shot a frame belongs to */
  shot: (f: number) => "A" | "B" | "C" | "done";
}

export function makeClock(plot: Plot, watchGroup: string): Clock {
  const gs = plot.groupStart, ge = plot.groupEnd;
  const aEnd = Math.min(ge[watchGroup], 3600);
  const b0 = gs["stage-props"], b1 = gs["stage-led"] + 0.5 * (ge["stage-led"] - gs["stage-led"]);
  const c0 = gs["lightA"], cPlate = gs["plate"], cEnd = plot.total;
  const aExp = 3.6;
  const at = (f: number) => {
    if (f < T.penDown) return -30 + (f / T.penDown) * 30; // arriving, pen up
    if (f < T.cutB) {
      const u = (f - T.penDown) / (T.cutB - T.penDown);
      return aEnd * u ** 1.75;
    }
    if (f < T.cutC) {
      const u = (f - T.cutB) / (T.cutC - T.cutB);
      return b0 + (b1 - b0) * (0.55 * u + 0.45 * u * u);
    }
    if (f < T.plateLine[0]) {
      const u = (f - T.cutC) / (T.plateLine[0] - T.cutC);
      return c0 + (cPlate - c0) * ((Math.exp(aExp * u) - 1) / (Math.exp(aExp) - 1));
    }
    if (f < T.plateLine[1]) {
      const u = (f - T.plateLine[0]) / (T.plateLine[1] - T.plateLine[0]);
      return cPlate + (cEnd - cPlate) * inOutSine(u);
    }
    return cEnd + 1;
  };
  const shot = (f: number) => (f < T.cutB ? "A" : f < T.cutC ? "B" : f < T.plotEnd ? "C" : "done") as "A" | "B" | "C" | "done";
  return { at, shot };
}
