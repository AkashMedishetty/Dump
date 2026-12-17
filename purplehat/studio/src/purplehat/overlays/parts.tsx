/**
 * Small drawing parts shared by the overlay templates: slabs that wipe on and retract, tabular digits, clock
 * parsing, impact shake. Flat colour only (PhE rules): no gradients, glows or blur in the graphics.
 */
import React from "react";
import { C, FONT_STACK } from "../../phe/tokens";
import { measure, wrap, type TypeSpec } from "../../phe/Type";
import { prog, type EaseName } from "../../phe/motion";

/** Type specs used by the templates (DM Sans, px at the 1080 design width). */
export const T = {
  title: { size: 124, lh: 124, weight: 500, tracking: -0.04 },
  titleL: { size: 88, lh: 92, weight: 500, tracking: -0.03 },
  item: { size: 42, lh: 52, weight: 500, tracking: -0.01 },
  body: { size: 34, lh: 46, weight: 400, tracking: 0 },
  sub: { size: 30, lh: 40, weight: 400, tracking: 0 },
  label: { size: 26, lh: 34, weight: 500, tracking: 0.18 },
  digits: { size: 44, lh: 52, weight: 500, tracking: 0 },
  num: { size: 40, lh: 48, weight: 500, tracking: -0.01 },
} satisfies Record<string, TypeSpec>;

/**
 * A flat rectangle (optionally rounded) that wipes on from one edge over [inAt, inAt+dur] and retracts toward the
 * same edge over [outAt, outAt+dur]. `from`: which edge it grows from.
 */
export const Slab: React.FC<{
  x: number; y: number; w: number; h: number; r?: number; fill: string; frame: number;
  inAt: number; dur?: number; outAt?: number; outDur?: number; from?: "left" | "right" | "top" | "bottom";
  stroke?: string; strokeWidth?: number;
  /** hard, flat offset block under the slab (Night Ink), so light slabs separate from light footage */
  drop?: number;
  /** retract easing (default "travel": leaves promptly, no lingering empty slab) */
  outEase?: EaseName;
}> = ({ x, y, w, h, r = 0, fill, frame, inAt, dur = 10, outAt, outDur = 10, from = "left", stroke, strokeWidth, drop = 0, outEase = "travel" }) => {
  let p = prog(frame, inAt, dur, "enter");
  if (outAt !== undefined) p *= 1 - prog(frame, outAt, outDur, outEase);
  if (p <= 0.001) return null;
  const horiz = from === "left" || from === "right";
  const ww = horiz ? w * p : w, hh = horiz ? h : h * p;
  const xx = from === "right" ? x + w - ww : x, yy = from === "bottom" ? y + h - hh : y;
  const rr = Math.min(r, ww / 2, hh / 2);
  const body = <rect x={xx} y={yy} width={ww} height={hh} rx={rr} fill={fill} stroke={stroke} strokeWidth={strokeWidth} />;
  if (!drop) return body;
  return (
    <g>
      <rect x={xx} y={yy + drop} width={ww} height={hh} rx={rr} fill={C.ink} />
      {body}
    </g>
  );
};

/** Balanced wrap: the same number of lines as a greedy wrap at maxW, but as even as possible (no orphans). */
export function balance(text: string, s: TypeSpec, maxW: number): string[] {
  const base = wrap(text, s, maxW);
  if (base.length < 2) return base;
  let lo = 0, hi = maxW;
  for (let k = 0; k < 18; k++) {
    const mid = (lo + hi) / 2;
    if (wrap(text, s, mid).length <= base.length && Math.max(...wrap(text, s, mid).map((l) => measure(l, s))) <= mid + 0.5) hi = mid;
    else lo = mid;
  }
  return wrap(text, s, hi);
}

/** Plain SVG text in DM Sans. */
export const Txt: React.FC<{ x: number; y: number; s: TypeSpec; fill: string; children: string; anchor?: "start" | "middle" | "end"; caps?: boolean; opacity?: number }> = ({
  x, y, s, fill, children, anchor = "start", caps, opacity,
}) => (
  <text x={x} y={y} fill={fill} fontFamily={FONT_STACK} fontWeight={s.weight} fontSize={s.size} letterSpacing={`${s.tracking}em`} textAnchor={anchor} opacity={opacity}
    style={{ fontKerning: "normal", textTransform: caps ? "uppercase" : undefined }}>
    {children}
  </text>
);

/** Width of one tabular digit slot for a spec (widest of 0-9). */
export const digitW = (s: TypeSpec) => Math.max(..."0123456789".split("").map((d) => measure(d, { ...s, tracking: 0 })));

/**
 * Digits in fixed-width slots (so a running clock never jitters), colons narrower. Returns the drawn width.
 * Each digit can roll: when `roll` is given, a changed digit rises through its slot (mask) over the frame.
 */
export const Digits: React.FC<{ x: number; y: number; text: string; s: TypeSpec; fill: string; clipId: string }> = ({ x, y, text, s, fill, clipId }) => {
  const dw = digitW(s);
  const cw = measure(":", { ...s, tracking: 0 }) + 4;
  let cx = x;
  const glyphs = [...text].map((ch, i) => {
    const w = /\d/.test(ch) ? dw : cw;
    const g = <Txt key={i} x={cx + w / 2} y={y} s={s} fill={fill} anchor="middle">{ch}</Txt>;
    cx += w;
    return g;
  });
  return (
    <g>
      <defs>
        <clipPath id={clipId}>
          <rect x={x - 4} y={y - s.size * 0.9} width={cx - x + 8} height={s.size * 1.15} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${clipId})`}>{glyphs}</g>
    </g>
  );
};
export const digitsWidth = (text: string, s: TypeSpec) => {
  const dw = digitW(s), cw = measure(":", { ...s, tracking: 0 }) + 4;
  return [...text].reduce((a, ch) => a + (/\d/.test(ch) ? dw : cw), 0);
};

/** "05:41" / "05:41:07" / "41" -> seconds */
export const parseClock = (s: string) => s.split(":").map(Number).reduce((a, v) => a * 60 + v, 0);
/** seconds -> "HH:MM:SS" (or "MM:SS" when `parts` is 2) */
export const formatClock = (sec: number, parts: 2 | 3 = 3) => {
  const v = Math.max(0, Math.floor(sec));
  const h = Math.floor(v / 3600), m = Math.floor((v % 3600) / 60), s = v % 60;
  const p = (n: number) => String(n).padStart(2, "0");
  return parts === 3 ? `${p(h)}:${p(m)}:${p(s)}` : `${p(Math.floor(v / 60))}:${p(s)}`;
};

/** Impact shake in px: a short damped kick after `at` (0 elsewhere). */
export const shake = (frame: number, at: number | undefined, amp = 9) => {
  if (at === undefined) return { x: 0, y: 0 };
  const d = frame - at;
  if (d < 0 || d > 6) return { x: 0, y: 0 };
  const k = [0, 1, -0.7, 0.45, -0.25, 0.1, 0][d];
  return { x: k * amp * 0.5, y: k * amp };
};

let idn = 0;
export const useUid = (p: string) => {
  const [id] = React.useState(() => `${p}-${++idn}`);
  return id;
};

/** Tick mark (centre-line path) inside a circle of radius r centred at (cx, cy). */
export const tickPath = (cx: number, cy: number, r: number) =>
  `M${cx - r * 0.42} ${cy + r * 0.02}L${cx - r * 0.12} ${cy + r * 0.32}L${cx + r * 0.46} ${cy - r * 0.3}`;

export { C };
