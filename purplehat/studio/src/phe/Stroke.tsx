/**
 * Centre-line strokes: one constant width, round caps, drawn along the path (never wiped or faded on).
 */
import React from "react";
import { C } from "./tokens";

export type Range = [number, number];

export interface StrokeProps {
  /** SVG path data of the centre line */
  d: string;
  /** drawn range [start, end] of the path length (0..1). `draw` is shorthand for [0, draw]. */
  range?: Range;
  draw?: number;
  width?: number;
  color?: string;
  cap?: "round" | "butt" | "square";
  join?: "round" | "miter" | "bevel";
  transform?: string;
  opacity?: number;
}

const EPS = 1e-4;

/** A stroke drawn along its centre line. Partial ranges use pathLength=1 dashes, so caps stay round at the pen. */
export const Stroke: React.FC<StrokeProps> = ({ d, range, draw, width = 24, color = C.violet, cap = "round", join = "round", transform, opacity }) => {
  const [a, b] = range ?? [0, draw ?? 1];
  if (b - a <= EPS) return null;
  const partial = a > EPS || b < 1 - EPS;
  return (
    <path
      d={d}
      fill="none"
      stroke={color}
      strokeWidth={width}
      strokeLinecap={cap}
      strokeLinejoin={join}
      transform={transform}
      opacity={opacity}
      {...(partial ? { pathLength: 1, strokeDasharray: `${Math.max(b - a, EPS)} 3`, strokeDashoffset: -a } : {})}
    />
  );
};

// ------------------------------------------------------------------ centre-line path builders

export const linePath = (x0: number, y0: number, x1: number, y1: number) => `M${x0} ${y0}L${x1} ${y1}`;

/** Circle centre line starting at angle a0 (radians, 0 = right, clockwise in screen space) */
export function circlePath(cx: number, cy: number, r: number, a0 = -Math.PI / 2) {
  const x0 = cx + r * Math.cos(a0), y0 = cy + r * Math.sin(a0);
  const x1 = cx + r * Math.cos(a0 + Math.PI), y1 = cy + r * Math.sin(a0 + Math.PI);
  return `M${x0} ${y0}A${r} ${r} 0 1 1 ${x1} ${y1}A${r} ${r} 0 1 1 ${x0} ${y0}`;
}

/**
 * Pill (capsule) centre line as two halves that start together at the left end and meet at the right end:
 * draw both with the same range for a symmetric draw-on. w, h are the centre-line box (outer box minus stroke).
 */
export function pillHalves(cx: number, cy: number, w: number, h: number): [string, string] {
  const r = h / 2, x0 = cx - w / 2 + r, x1 = cx + w / 2 - r;
  const top = `M${x0 - r} ${cy}A${r} ${r} 0 0 1 ${x0} ${cy - r}L${x1} ${cy - r}A${r} ${r} 0 0 1 ${x1 + r} ${cy}`;
  const bot = `M${x0 - r} ${cy}A${r} ${r} 0 0 0 ${x0} ${cy + r}L${x1} ${cy + r}A${r} ${r} 0 0 0 ${x1 + r} ${cy}`;
  return [top, bot];
}

/** Closed pill outline path (for fills and clips). Outer box w x h. */
export function pillShape(cx: number, cy: number, w: number, h: number) {
  const r = Math.min(h, w) / 2, x0 = cx - w / 2 + r, x1 = cx + w / 2 - r;
  return `M${x0} ${cy - r}L${x1} ${cy - r}A${r} ${r} 0 0 1 ${x1} ${cy + r}L${x0} ${cy + r}A${r} ${r} 0 0 1 ${x0} ${cy - r}Z`;
}

/** A symmetric pill draw-on (two halves from the left end to the right end). */
export const PillStroke: React.FC<{ cx: number; cy: number; w: number; h: number; draw?: number; range?: Range; width?: number; color?: string }> = ({
  cx, cy, w, h, draw = 1, range, width = 16, color = C.violet,
}) => {
  const [top, bot] = pillHalves(cx, cy, w - width, h - width);
  const r = range ?? [0, draw];
  if (r[1] - r[0] >= 1 - EPS) return <path d={pillShape(cx, cy, w - width, h - width)} fill="none" stroke={color} strokeWidth={width} />;
  return (
    <g>
      <Stroke d={top} range={r} width={width} color={color} />
      <Stroke d={bot} range={r} width={width} color={color} />
    </g>
  );
};
