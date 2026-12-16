/**
 * The dot: the brand's animation hero. Always a perfect, solid circle at rest; it squashes and stretches
 * only in motion (scale is about its ground contact, so it squashes onto the baseline).
 */
import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "./tokens";
import { type DotXf, REST, dropLandAt, hopPx, contactSquash, settle, squash } from "./motion";

export interface DotProps {
  /** rest centre in px */
  x: number;
  y: number;
  r: number;
  color?: string;
  /** offsets + squash/stretch from motion helpers */
  xf?: Partial<DotXf>;
  /** 'bottom' (default): scale about the contact point under the dot. 'center': scale about the centre. */
  anchor?: "bottom" | "center";
}

export const Dot: React.FC<DotProps> = ({ x, y, r, color = C.blue, xf, anchor = "bottom" }) => {
  const q = { ...REST, ...xf };
  if (q.o <= 0 || r <= 0) return null;
  const oy = anchor === "center" ? y : y + r;
  return (
    <g transform={`translate(${x + q.x} ${oy + q.y}) scale(${q.sx} ${q.sy})`} opacity={q.o < 1 ? q.o : undefined}>
      <circle cx={0} cy={anchor === "center" ? 0 : -r} r={r} fill={color} />
    </g>
  );
};

/** A dot that drops from above and bounce-lands on `land` (frame). Max two rebounds, then settles. */
export const DropDot: React.FC<Omit<DotProps, "xf"> & { land: number; fromPx?: number; unit?: number }> = ({ land, fromPx, unit, ...p }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const xf = dropLandAt(frame, land, fps, { fromPx: fromPx ?? 900, unit: unit ?? p.r / 12.75 });
  return <Dot {...p} xf={xf} />;
};

/**
 * Pose of a dot hopping from A to B between frames f0..f1 (ballistic arc, stretch in flight, squash on landing,
 * jelly settle after). Radius can morph from rA to rB (for match cuts between scales).
 */
export function hopPose(frame: number, fps: number, a: { x: number; y: number; r: number }, b: { x: number; y: number; r: number }, f0: number, f1: number, apex = 160) {
  if (frame <= f0) return { x: a.x, y: a.y, r: a.r, xf: REST };
  if (frame >= f1) {
    const q = 0.3 * contactSquash(frame, f1, 3) + 0.3 * settle(frame, f1 + 3, fps);
    return { x: b.x, y: b.y, r: b.r, xf: { ...REST, ...squash(q) } };
  }
  const m = hopPx(frame, f0, f1, a.x, a.y, b.x, b.y, apex, fps);
  const u = (frame - f0) / (f1 - f0);
  const r = a.r + (b.r - a.r) * (u * u * (3 - 2 * u));
  return { x: m.x, y: m.y, r, xf: { ...REST, sx: m.sx, sy: m.sy } };
}
