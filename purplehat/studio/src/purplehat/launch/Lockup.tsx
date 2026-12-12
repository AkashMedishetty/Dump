import React from "react";
import { measureText } from "@remotion/layout-utils";
import { FONT, H, K, W } from "./theme";

const m = (text: string, weight: number, ls: number, size: number) =>
  text.length === 0
    ? 0
    : measureText({ text, fontFamily: FONT, fontSize: size, fontWeight: String(weight), letterSpacing: `${ls}em` }).width;

// Same maths as purplehat-intro/v6/scene.html (vertical): the lockup spans 84% of the width.
const compute = () => {
  const m100 = m("PurpleHat", 700, -0.02, 100) + 24 + m("Events", 400, -0.01, 100) + 21.1;
  const FS = (100 * 0.84 * W) / m100;
  const wP = m("PurpleHat", 700, -0.02, FS);
  const wE = m("Events", 400, -0.01, FS);
  const cap = 0.708 * FS;
  const lockW = wP + 0.24 * FS + wE + 0.211 * FS;
  const xP = (W - lockW) / 2;
  const xE = xP + wP + 0.24 * FS;
  const base = H / 2 + cap / 2;
  const dotR = 0.068 * FS;
  const xs = (text: string, weight: number, ls: number) => [...text].map((_, k) => m(text.slice(0, k), weight, ls, FS));
  return {
    FS,
    cap,
    xP,
    xE,
    base,
    dotR,
    dotX: xE + wE + 0.075 * FS + dotR,
    dotY: base - dotR,
    lineY: base + 0.3 * FS,
    glyphs: [
      ...[..."PurpleHat"].map((ch, k) => ({ ch, x: xP + xs("PurpleHat", 700, -0.02)[k], weight: 700, color: K.paper })),
      ...[..."Events"].map((ch, k) => ({ ch, x: xE + xs("Events", 400, -0.01)[k], weight: 400, color: K.lilac })),
    ],
  };
};
let cache: ReturnType<typeof compute> | null = null;
export const lockup = () => cache ?? (cache = compute());

// The hook's line: "Let's make / a scene" with the dot as its full stop.
const computeHook = () => {
  const size = 132;
  const l1 = "Let's make";
  const l2 = "a scene";
  const w1 = m(l1, 700, -0.03, size);
  const w2 = m(l2, 700, -0.03, size);
  const r = 0.068 * size;
  const unit2 = w2 + 0.075 * size + r * 2;
  const x1 = (W - w1) / 2;
  const x2 = (W - unit2) / 2;
  const b1 = 1010;
  const b2 = b1 + size * 1.02;
  const xs = (text: string) => [...text].map((_, k) => m(text.slice(0, k), 700, -0.03, size));
  return {
    size,
    r,
    lines: [
      { text: l1, x: x1, base: b1, xs: xs(l1) },
      { text: l2, x: x2, base: b2, xs: xs(l2) },
    ],
    periodX: x2 + w2 + 0.075 * size + r,
    periodY: b2 - r,
  };
};
let hookCache: ReturnType<typeof computeHook> | null = null;
export const hookLine = () => hookCache ?? (hookCache = computeHook());

// Per-glyph SVG text so every letter can be driven on its own (rise, tumble).
export const Glyph: React.FC<{ ch: string; x: number; y: number; size: number; weight: number; color: string; tf?: string; opacity?: number }> = ({
  ch,
  x,
  y,
  size,
  weight,
  color,
  tf,
  opacity = 1,
}) => (
  <text
    x={x}
    y={y}
    fontFamily={FONT}
    fontSize={size}
    fontWeight={weight}
    fill={color}
    opacity={opacity}
    transform={tf}
    style={{ transformBox: "fill-box", transformOrigin: "center" }}
  >
    {ch}
  </text>
);
