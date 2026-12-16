/**
 * On-brand transitions, flat colour only. Each shape-based transition comes in two forms:
 *  - Reveal: the incoming scene (children, with its own ground) is revealed through the shape (clip path).
 *  - Plate: a flat colour plate built from the same shapes covers the frame (p 0 -> 0.5) then uncovers (0.5 -> 1).
 *    Plates are Warm White, white or (briefly) Electric Blue. Never Violet: a violet plate is a violet background.
 *
 * Shapes: pills (lanes of capsules), iris (a dot grows), strokes (round-capped bands sweep across).
 * Match cuts: matchDot / matchRect carry a dot or a pill from one scene's geometry to the next.
 */
import React, { useState } from "react";
import { C } from "./tokens";
import { W, H } from "./Layout";
import { EASE, clamp01, lerp, type DotXf, REST } from "./motion";
import { hopPose } from "./Dot";

let n = 0;
const useClipId = () => useState(() => `phe-tr-${++n}`)[0];

type Dir = "left" | "right";

/** pill lanes covering the frame for local progress p (0 = none, 1 = fully covered) */
function pillRects(p: number, rows: number, dir: Dir, stagger: number) {
  const hh = H / rows, r = hh / 2, out: Array<{ x: number; y: number; w: number; h: number }> = [];
  for (let i = 0; i < rows; i++) {
    const o = (dir === "right" ? i : rows - 1 - i) / Math.max(1, rows - 1);
    const q = EASE.travel(clamp01((p - o * stagger) / (1 - stagger)));
    if (q <= 0) continue;
    const len = q * (W + 2 * r);
    out.push({ x: dir === "right" ? -r : W + r - len, y: i * hh - 0.5, w: len, h: hh + 1 });
  }
  return out;
}

/** Pill wipe reveal: lanes of capsules grow across the frame and reveal `children`. p 0..1 */
export const PillReveal: React.FC<{ p: number; rows?: number; dir?: Dir; stagger?: number; children: React.ReactNode }> = ({ p, rows = 6, dir = "right", stagger = 0.35, children }) => {
  const id = useClipId();
  if (p <= 0) return null;
  if (p >= 1) return <g>{children}</g>;
  return (
    <g>
      <defs>
        <clipPath id={id}>{pillRects(p, rows, dir, stagger).map((r, i) => <rect key={i} x={r.x} y={r.y} width={r.w} height={r.h} rx={r.h / 2} />)}</clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>{children}</g>
    </g>
  );
};

/** Pill wipe plate: flat colour lanes cover (p 0->0.5) then leave the other way (0.5->1). Swap scenes at p >= 0.5. */
export const PillWipe: React.FC<{ p: number; color?: string; rows?: number; dir?: Dir; stagger?: number }> = ({ p, color = C.white, rows = 6, dir = "right", stagger = 0.35 }) => {
  if (p <= 0 || p >= 1) return null;
  const inP = clamp01(p * 2), outP = clamp01(p * 2 - 1);
  const rects = pillRects(inP, rows, dir, stagger).map((r) => ({ ...r }));
  if (outP > 0) {
    // trailing edge follows: shorten each lane from the start side
    const trail = pillRects(outP, rows, dir, stagger);
    rects.forEach((r, i) => {
      const t = trail.find((q) => Math.abs(q.y - r.y) < 1);
      if (!t) return;
      if (dir === "right") { r.x += t.w; r.w -= t.w; } else r.w -= t.w;
    });
  }
  return <g>{rects.filter((r) => r.w > 0).map((r, i) => <rect key={i} x={r.x} y={r.y} width={r.w} height={r.h} rx={r.h / 2} fill={color} />)}</g>;
};

/** radius that covers the frame from (x, y) */
export const coverRadius = (x: number, y: number) => Math.max(Math.hypot(x, y), Math.hypot(W - x, y), Math.hypot(x, H - y), Math.hypot(W - x, H - y));

/** Dot iris reveal: the incoming scene opens from a dot at (x, y). r0 = starting dot radius. */
export const IrisReveal: React.FC<{ p: number; x: number; y: number; r0?: number; children: React.ReactNode }> = ({ p, x, y, r0 = 0, children }) => {
  const id = useClipId();
  if (p <= 0 && r0 <= 0) return null;
  if (p >= 1) return <g>{children}</g>;
  const r = lerp(r0, coverRadius(x, y) + 2, EASE.drop(clamp01(p)) * 0.35 + EASE.travel(clamp01(p)) * 0.65);
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <circle cx={x} cy={y} r={r} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>{children}</g>
    </g>
  );
};

/** Dot iris plate: a flat dot grows to cover the frame (0->0.5), then the plate opens as a ring (0.5->1). */
export const DotIris: React.FC<{ p: number; x: number; y: number; color?: string; r0?: number }> = ({ p, x, y, color = C.blue, r0 = 0 }) => {
  const id = useClipId();
  if (p <= 0 || p >= 1) return null;
  const R = coverRadius(x, y) + 2;
  const grow = lerp(r0, R, EASE.travel(clamp01(p * 2)));
  const hole = p > 0.5 ? R * EASE.travel(clamp01(p * 2 - 1)) : 0;
  if (hole <= 0) return <circle cx={x} cy={y} r={grow} fill={color} />;
  return (
    <g>
      <defs>
        <mask id={id} maskUnits="userSpaceOnUse" x={0} y={0} width={W} height={H}>
          <rect x={0} y={0} width={W} height={H} fill="#fff" />
          <circle cx={x} cy={y} r={hole} fill="#000" />
        </mask>
      </defs>
      <rect x={0} y={0} width={W} height={H} fill={color} mask={`url(#${id})`} />
    </g>
  );
};

/** stroke bands (round-capped, angled) for progress p, as rotated rects */
function strokeBands(p: number, bands: number, angle: number, stagger: number) {
  const diag = Math.hypot(W, H), bw = diag / bands, out: Array<{ x: number; y: number; w: number; h: number; rot: string }> = [];
  for (let i = 0; i < bands; i++) {
    const q = EASE.travel(clamp01((p - (i / Math.max(1, bands - 1)) * stagger) / (1 - stagger)));
    if (q <= 0) continue;
    const len = q * (diag + bw);
    // bands laid out perpendicular to the sweep, centred on the frame
    const y = -diag / 2 + i * bw;
    out.push({ x: -diag / 2 - bw / 2, y, w: len, h: bw + 1, rot: `translate(${W / 2} ${H / 2}) rotate(${angle})` });
  }
  return out;
}

/** Stroke sweep reveal: round-capped bands draw across (like the logo's strokes) and reveal `children`. */
export const StrokeReveal: React.FC<{ p: number; bands?: number; angle?: number; stagger?: number; children: React.ReactNode }> = ({ p, bands = 5, angle = -24, stagger = 0.4, children }) => {
  const id = useClipId();
  if (p <= 0) return null;
  if (p >= 1) return <g>{children}</g>;
  return (
    <g>
      <defs>
        <clipPath id={id}>
          {strokeBands(p, bands, angle, stagger).map((b, i) => <rect key={i} x={b.x} y={b.y} width={b.w} height={b.h} rx={b.h / 2} transform={b.rot} />)}
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>{children}</g>
    </g>
  );
};

/** Stroke sweep plate: flat bands sweep in (0->0.5) and out (0.5->1). */
export const StrokeSweep: React.FC<{ p: number; color?: string; bands?: number; angle?: number; stagger?: number }> = ({ p, color = C.white, bands = 5, angle = -24, stagger = 0.4 }) => {
  if (p <= 0 || p >= 1) return null;
  const a = strokeBands(clamp01(p * 2), bands, angle, stagger);
  const b = p > 0.5 ? strokeBands(clamp01(p * 2 - 1), bands, angle, stagger) : [];
  return (
    <g>
      {a.map((r, i) => {
        const cut = b[i]?.w ?? 0;
        const w = r.w - cut;
        return w > 0 ? <rect key={i} x={r.x + cut} y={r.y} width={w} height={r.h} rx={r.h / 2} transform={r.rot} fill={color} /> : null;
      })}
    </g>
  );
};

// ------------------------------------------------------------------ match cuts

export interface DotGeom { x: number; y: number; r: number }
/**
 * Match-cut a dot between two scenes: from geometry A (e.g. a toggle knob) to geometry B (e.g. a headline full stop
 * or the logo's E dot). Ballistic hop with stretch in flight, squash + settle on landing, radius morph.
 */
export function matchDot(frame: number, fps: number, a: DotGeom, b: DotGeom, f0: number, f1: number, apex = 160): DotGeom & { xf: DotXf } {
  const h = hopPose(frame, fps, a, b, f0, f1, apex);
  return { x: h.x, y: h.y, r: h.r, xf: { ...REST, ...h.xf } };
}
/** Match-cut a rect / pill (x, y, w, h, radius) between two layouts with a travel ease. */
export function matchRect(frame: number, a: { x: number; y: number; w: number; h: number }, b: { x: number; y: number; w: number; h: number }, f0: number, f1: number) {
  const u = EASE.travel(clamp01((frame - f0) / (f1 - f0)));
  return { x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), w: lerp(a.w, b.w, u), h: lerp(a.h, b.h, u), u };
}
/** Scene switch helper for plates: which side of the cut is visible at local progress p */
export const swapped = (p: number) => p >= 0.5;
