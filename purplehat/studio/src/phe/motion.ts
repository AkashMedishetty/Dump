/**
 * PhE motion presets: authored easing (beziers from guidelines p.41 + springs), beat helpers, stagger helpers,
 * and dot physics (squash/stretch, drop, bounce-land) re-exported from the brand's own logo code so every dot in
 * a film moves with the same gravity as the logo's dots.
 *
 * Nothing here is linear. Times are in frames unless a name says seconds.
 */
import { Easing, interpolate, spring, type SpringConfig } from "remotion";
import { bounceContacts, drop as brandDrop, hop as brandHop } from "./brand/phe-logo.js";

export type Ease = (u: number) => number;

export const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
export const mix = lerp;

/** Bezier presets. The first four are the guidelines' named curves. */
export const EASE = {
  /** ease out, arrive: cubic-bezier(.22,1,.36,1) */
  arrive: Easing.bezier(0.22, 1, 0.36, 1),
  /** ease in, drop / leave: cubic-bezier(.55,0,1,.45) */
  drop: Easing.bezier(0.55, 0, 1, 0.45),
  /** in-out, travel: cubic-bezier(.65,0,.35,1) */
  travel: Easing.bezier(0.65, 0, 0.35, 1),
  /** sine, pulse / breathe: cubic-bezier(.45,0,.55,1) */
  pulse: Easing.bezier(0.45, 0, 0.55, 1),
  /** enter: a slightly softer arrive for type and panels */
  enter: Easing.bezier(0.16, 1, 0.3, 1),
  /** exit: accelerate away, no linear tail */
  exit: Easing.bezier(0.7, 0, 0.84, 0),
  /** overshoot: arrive past the mark and settle back (~8%) */
  overshoot: Easing.bezier(0.34, 1.45, 0.64, 1),
  /** anticipation: dips back (~6%) before going */
  anticipate: Easing.bezier(0.36, -0.28, 0.66, 1),
  /** draw-on for strokes (brand: inOutCubic) */
  draw: Easing.bezier(0.65, 0, 0.35, 1),
  /** pen: confident stroke draw-on that starts with speed, so no round "pen-down" blob lingers on the first frames */
  pen: Easing.bezier(0.25, 0.5, 0.25, 1),
} satisfies Record<string, Ease>;
export type EaseName = keyof typeof EASE;

/** Spring presets (Remotion physics). Use with `springAt`. */
export const SPRING = {
  /** settles with no visible overshoot */
  enter: { damping: 200, mass: 1, stiffness: 120, overshootClamping: false },
  /** a single soft overshoot (~6%) */
  overshoot: { damping: 14, mass: 0.9, stiffness: 160, overshootClamping: false },
  /** quick and tight, for small UI parts like a toggle knob */
  snappy: { damping: 20, mass: 0.6, stiffness: 260, overshootClamping: false },
  /** heavier body for big shapes and wipes */
  heavy: { damping: 26, mass: 1.6, stiffness: 120, overshootClamping: false },
} satisfies Record<string, Partial<SpringConfig>>;
export type SpringName = keyof typeof SPRING;

/**
 * Eased progress 0..1 of `frame` through [start, start + dur]. `ease` is a bezier name or function.
 */
export function prog(frame: number, start: number, dur: number, ease: EaseName | Ease = "arrive"): number {
  const fn = typeof ease === "function" ? ease : EASE[ease];
  if (dur <= 0) return frame >= start ? 1 : 0;
  return fn(clamp01((frame - start) / dur));
}

/** Map eased progress to a value range */
export const tween = (frame: number, start: number, dur: number, from: number, to: number, ease: EaseName | Ease = "arrive") =>
  lerp(from, to, prog(frame, start, dur, ease));

/** Spring value 0..1 (can overshoot) starting at `start` */
export function springAt(frame: number, fps: number, start: number, cfg: SpringName | Partial<SpringConfig> = "enter", durationInFrames?: number) {
  const config = typeof cfg === "string" ? SPRING[cfg] : cfg;
  return spring({ frame: frame - start, fps, config, durationInFrames });
}

/** Keyframes with authored easing per segment: keys = [[frame, value, ease-into-this-key?], ...] */
export function keys(frame: number, k: Array<[number, number, (EaseName | Ease)?]>): number {
  if (frame <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) {
    const [f1, v1, e] = k[i];
    const [f0, v0] = k[i - 1];
    if (frame <= f1) return lerp(v0, v1, prog(frame, f0, f1 - f0, e ?? "travel"));
  }
  return k[k.length - 1][1];
}

// ------------------------------------------------------------------ beats

/** Frames per beat at `bpm` */
export const framesPerBeat = (bpm: number, fps: number) => (60 / bpm) * fps;
/** Frame of beat n (0-based, fractional allowed: 2.5 = the "and" of beat 3), rounded to a whole frame */
export const beatFrame = (n: number, bpm: number, fps: number, offset = 0) => Math.round(offset + n * framesPerBeat(bpm, fps));
/** Beat grid helper: `const B = beatGrid(150, 30); B(4) -> frame 48; B.len -> 12` */
export function beatGrid(bpm: number, fps: number, offset = 0) {
  const fn = (n: number) => beatFrame(n, bpm, fps, offset);
  fn.len = framesPerBeat(bpm, fps);
  fn.bpm = bpm;
  fn.fps = fps;
  fn.sec = (n: number) => fn(n) / fps;
  /** nearest beat index to a frame */
  fn.nearest = (frame: number) => Math.round((frame - offset) / fn.len);
  return fn;
}
export type BeatGrid = ReturnType<typeof beatGrid>;

// ------------------------------------------------------------------ stagger

/** Start frame for item i of a stagger. `from`: 'start' | 'end' | 'center' */
export function stagger(i: number, n: number, step: number, from: "start" | "end" | "center" = "start") {
  if (from === "end") return (n - 1 - i) * step;
  if (from === "center") return Math.abs(i - (n - 1) / 2) * step;
  return i * step;
}
/** Eased progress for item i of a staggered group */
export const staggerProg = (frame: number, start: number, i: number, step: number, dur: number, ease: EaseName | Ease = "arrive") =>
  prog(frame, start + i * step, dur, ease);

// ------------------------------------------------------------------ dots: squash, stretch, drop, bounce, land

export interface DotXf {
  /** offset in px (y negative = up) */ x: number;
  y: number;
  /** scale about the ground contact point */ sx: number;
  sy: number;
  /** opacity 0..1 (only for appearance; dots are never translucent at rest) */ o: number;
}
export const REST: DotXf = { x: 0, y: 0, sx: 1, sy: 1, o: 1 };

/** Volume-preserving squash (s > 0) / stretch (s < 0): sx = 1 + 0.75 s, sy = 1 - s (brand ratio) */
export const squash = (s: number) => ({ sx: 1 + 0.75 * s, sy: 1 - s });
/** Stretch from vertical speed (px/s) while flying */
export const stretchFromVelocity = (vy: number, k = 1 / 4500, max = 0.2) => {
  const s = Math.min(max, Math.abs(vy) * k);
  return { sx: 1 - s * 0.45, sy: 1 + s };
};

/**
 * Drop + bounce-land, the brand's physics (gravity 4200 logo units/s^2). `tSec` is seconds relative to the first
 * touch-down (negative = still falling). `unit` = px per logo unit so a dot falls the same at any size.
 * Max two rebounds, then a damped jelly settle.
 */
export function dropLand(tSec: number, opts: { unit?: number; fromPx?: number; h1?: number; e?: number; squash?: number; fadeIn?: boolean } = {}): DotXf {
  const unit = opts.unit ?? 1;
  const H = (opts.fromPx ?? 320 * unit) / unit;
  const d = brandDrop(tSec, { H, h1: opts.h1 ?? 42, e: opts.e ?? 0.36, squash: opts.squash ?? 0.3, fadeIn: opts.fadeIn ?? false });
  return { x: d.x * unit, y: d.y * unit, sx: d.sx, sy: d.sy, o: d.o };
}
/** frame-based convenience: land on `landFrame` */
export const dropLandAt = (frame: number, landFrame: number, fps: number, opts: Parameters<typeof dropLand>[1] = {}) =>
  dropLand((frame - landFrame) / fps, opts);

/** Times (s after the first impact) of every ground contact, for sound cues. */
export const bounceTimes = (h1 = 42, e = 0.36) => bounceContacts({ h1, e }).map((c) => c.t);

/** Ballistic hop (y down) from p0 to p1 with apex `apex` px above the higher end; returns position + stretch. */
export function hopPx(frame: number, f0: number, f1: number, x0: number, y0: number, x1: number, y1: number, apex: number, fps: number) {
  const m = brandHop(frame, f0, f1, x0, y0, x1, y1, apex);
  const vyPxPerSec = m.vy * fps; // brandHop's vy is per time unit given (frames here)
  return { x: m.x, y: m.y, vy: vyPxPerSec, ...stretchFromVelocity(vyPxPerSec, 1 / 9000, 0.22) };
}

/** Squash on contact for `hold` frames (0..1..0 sine) */
export const contactSquash = (frame: number, contactFrame: number, hold = 3) => {
  const dt = frame - contactFrame;
  return dt >= 0 && dt < hold ? Math.sin((Math.PI * dt) / hold) : 0;
};
/** Damped jelly settle after a landing (negative = stretched), frames */
export const settle = (frame: number, startFrame: number, fps: number) => {
  const dt = (frame - startFrame) / fps;
  return dt >= 0 && dt < 0.6 ? -0.32 * Math.sin((2 * Math.PI * dt) / 0.2) * Math.exp(-dt / 0.11) : 0;
};

/** Anticipation: a quick squash (0..amount..0) in the `dur` frames before `goFrame` */
export const anticipation = (frame: number, goFrame: number, dur = 4, amount = 0.15) => {
  const u = clamp01((frame - (goFrame - dur)) / dur);
  return frame < goFrame && frame >= goFrame - dur ? amount * Math.sin(Math.PI * u) : 0;
};

/** Breathe 1 -> 1+amp -> 1 (sine), seamless loop of `period` frames */
export const breathe = (frame: number, period: number, amp = 0.14, phase = 0) => 1 + amp * Math.sin(Math.PI * ((((frame / period - phase) % 1) + 1) % 1)) ** 2;

export { interpolate };
