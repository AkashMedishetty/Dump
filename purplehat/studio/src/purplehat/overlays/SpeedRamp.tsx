/**
 * SpeedRamp: speed-ramps footage A into footage B. A plays at 1x, accelerates to `peakRate` as the cut approaches,
 * cuts to B at peak speed, and B decelerates back to 1x. Every output frame shows an exact source time (frame
 * remap via <Freeze> + <OffthreadVideo>), so the curve is frame-accurate.
 *
 * During the fast part:
 *   - temporal motion blur: up to 8 source frames inside the shutter are averaged (real blur from the footage);
 *   - directional blur along `direction` (a one-axis Gaussian on the footage only; brand graphics stay sharp);
 *   - a camera push: zoom in on A, B lands zoomed and settles; with `match` the push pivots on a point in A that
 *     lines up with a point in B, so the cut reads as one move (no flash frame, no blank frame).
 * A whoosh (generated, see sound/make_sfx.py) peaks on the cut.
 */
import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame, useVideoConfig } from "remotion";
import { Footage, SfxAt, stageFor } from "./stage";
import { clamp01 } from "../../phe/motion";
import { useUid } from "./parts";

export type RampCurve = "expo" | "smooth" | "snap" | [number, number, number, number];

export type SpeedRampProps = {
  /** outgoing clip (file in public/ or URL) */
  clipA: string;
  /** incoming clip */
  clipB: string;
  /** seconds into A at frame 0 */
  aStart?: number;
  /** seconds into B at the cut */
  bStart?: number;
  /** frame of the cut (first frame of B) */
  cutAt: number;
  /** total ramp length in frames: half speeds A up before the cut, half slows B down after (default 16) */
  rampFrames?: number;
  /** speed curve: "expo" (slow build, hard peak), "smooth" (S-curve), "snap" (late and violent), or a cubic bezier */
  curve?: RampCurve;
  /** top speed at the cut, x realtime (default 8) */
  peakRate?: number;
  /** which way the image travels during the push, and the blur axis (default "up") */
  direction?: "up" | "down" | "left" | "right";
  /** camera push strength 0..1 (default 1) */
  push?: number;
  /** motion blur strength 0..1 (default 1; 0 = off) */
  blur?: number;
  /** optional match cut: a point in A and a point in B (design px, or 0..1) that line up across the cut */
  match?: { a: [number, number]; b: [number, number] };
  /** play the whoosh (default true) */
  sfx?: boolean;
  sfxVolume?: number;
};

const curveFn = (c: RampCurve): ((u: number) => number) => {
  if (Array.isArray(c)) return Easing.bezier(c[0], c[1], c[2], c[3]);
  if (c === "smooth") return (u) => u * u * (3 - 2 * u);
  if (c === "snap") return (u) => u ** 5;
  return (u) => u ** 3; // expo-ish
};

/** Speed ramp maths, exported for timelines and tests. Rates are x realtime; times are composition frames. */
export function rampModel(p: Pick<SpeedRampProps, "cutAt" | "rampFrames" | "curve" | "peakRate">) {
  const half = Math.max(1, (p.rampFrames ?? 16) / 2);
  const peak = p.peakRate ?? 8;
  const ease = curveFn(p.curve ?? "expo");
  const cut = p.cutAt;
  /** build 0..1 (0 = realtime, 1 = peak) */
  const build = (f: number) => (f < cut ? ease(clamp01((f - (cut - half)) / half)) : ease(clamp01(1 - (f - cut) / half)));
  const rate = (f: number) => 1 + (peak - 1) * build(f);
  /** extra source frames gained between f0 and f1 (integral of rate - 1) */
  const extra = (f0: number, f1: number) => {
    if (f1 <= f0) return 0;
    const n = Math.max(4, Math.ceil((f1 - f0) * 6));
    const h = (f1 - f0) / n;
    let s = 0;
    for (let i = 0; i < n; i++) s += (rate(f0 + (i + 0.5) * h) - 1) * h;
    return s;
  };
  /** source frame of A at output frame f (relative to aStart) */
  const srcA = (f: number) => f + extra(cut - half, Math.min(f, cut));
  /** source frame of B at output frame f (relative to bStart at the cut) */
  const srcB = (f: number) => f - cut + extra(cut, f);
  return { half, peak, cut, build, rate, srcA, srcB };
}

export const SpeedRamp: React.FC<SpeedRampProps> = (p) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const S = stageFor(width, height);
  const k = S.scale; // design px -> output px
  const fid = useUid("ramp-blur");
  const M = rampModel(p);
  const dir = p.direction ?? "up";
  const push = p.push ?? 1;
  const blur = p.blur ?? 1;
  const isA = frame < M.cut;
  const b = M.build(frame);
  const r = M.rate(frame);

  // camera push: zoom (and travel along `direction`, kept inside the zoom's overscan so no edge ever shows)
  const zoom = 1 + 0.22 * push * b;
  const axis = dir === "up" || dir === "down" ? "y" : "x";
  const sign = dir === "up" || dir === "left" ? -1 : 1;
  const span = axis === "y" ? height : width;
  const travel = ((zoom - 1) / 2) * span * 0.85 * (isA ? 1 : -1) * sign;
  const m = p.match;
  const pt = (v: [number, number]) => ({ x: (v[0] <= 1 ? v[0] * S.w : v[0]) * k, y: (v[1] <= 1 ? v[1] * S.h : v[1]) * k });
  let transform: string;
  let origin: string;
  if (m) {
    const a = pt(m.a), bb = pt(m.b);
    if (isA) {
      origin = `${a.x}px ${a.y}px`;
      transform = `scale(${zoom})`;
    } else {
      // B: point b sits on a at the cut, then glides home as the ramp releases
      origin = `${bb.x}px ${bb.y}px`;
      transform = `translate(${(a.x - bb.x) * b}px ${(a.y - bb.y) * b}px) scale(${zoom})`;
    }
  } else {
    origin = "50% 50%";
    transform = `translate(${axis === "x" ? travel : 0}px ${axis === "y" ? travel : 0}px) scale(${zoom})`;
  }

  // motion blur: temporal samples across a 180-degree shutter + a smear along the axis
  const n = blur > 0 && r > 1.6 ? Math.min(8, Math.max(2, Math.ceil(r * 0.75))) : 1;
  const shutter = 0.5 * r; // source frames covered by the shutter
  const smear = blur * 0.08 * span * ((r - 1) / Math.max(1, M.peak - 1));
  const sigma = blur * 0.017 * span * ((r - 1) / Math.max(1, M.peak - 1));
  const src = isA ? (p.aStart ?? 0) * fps + M.srcA(frame) : (p.bStart ?? 0) * fps + M.srcB(frame);
  const clip = isA ? p.clipA : p.clipB;
  const layers = Array.from({ length: n }, (_, i) => {
    const u = n === 1 ? 0 : i / (n - 1); // 0 = shutter open (oldest) .. 1 = now
    const t = (src - shutter * (1 - u)) / fps;
    const off = n === 1 ? 0 : (u - 0.5) * smear * -sign * (isA ? 1 : -1);
    return (
      <Footage key={i} src={clip} atSec={Math.max(0, t)}
        style={{ opacity: 1 / (i + 1), transform: axis === "y" ? `translateY(${off}px)` : `translateX(${off}px)` }} />
    );
  });

  const dur = M.half * 2 / fps;
  const whoosh = dur < 0.5 ? "whoosh-short" : dur < 0.85 ? "whoosh" : "whoosh-long";
  const wd = whoosh === "whoosh-short" ? 0.45 : whoosh === "whoosh" ? 0.7 : 1.0;
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      {sigma > 0.5 ? (
        <svg width={0} height={0} style={{ position: "absolute" }}>
          <filter id={fid} x="-5%" y="-5%" width="110%" height="110%" colorInterpolationFilters="sRGB">
            <feGaussianBlur stdDeviation={axis === "y" ? `0 ${sigma}` : `${sigma} 0`} edgeMode="duplicate" />
          </filter>
        </svg>
      ) : null}
      <AbsoluteFill style={{ transform, transformOrigin: origin, filter: sigma > 0.5 ? `url(#${fid})` : undefined }}>{layers}</AbsoluteFill>
      {(p.sfx ?? true) ? <SfxAt name={whoosh} at={M.cut - wd * 0.62 * fps} volume={p.sfxVolume ?? 0.9} /> : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------ demo

export const speedRampDemoProps: SpeedRampProps = {
  clipA: "overlays/placeholder.mp4",
  clipB: "overlays/placeholder-b.mp4",
  aStart: 1,
  bStart: 2,
  cutAt: 45,
  rampFrames: 20,
  curve: "expo",
  peakRate: 8,
  direction: "up",
  match: { a: [540, 820], b: [540, 730] },
  sfx: true,
};
export const SPEED_RAMP_DEMO_FRAMES = 90;
