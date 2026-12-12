import React from "react";
import { AbsoluteFill } from "remotion";
import { FONT, H, W, expoIn, expoInOut, expoOut, lerp, pr } from "./theme";

export type Rect = { x: number; y: number; w: number; h: number; r: number };

// Container transform: the new scene opens out of a shape in the scene before it, on the beat.
export const Enter: React.FC<{ t: number; from?: Rect; dur?: number; bg: string; children: React.ReactNode }> = ({
  t,
  from,
  dur = 0.4,
  bg,
  children,
}) => {
  const p = from ? expoInOut(pr(t, 0, dur)) : 1;
  const f = from ?? { x: 0, y: 0, w: W, h: H, r: 0 };
  const x = lerp(f.x, 0, p);
  const y = lerp(f.y, 0, p);
  const w = lerp(f.w, W, p);
  const h = lerp(f.h, H, p);
  const r = lerp(f.r, 0, p);
  const clip = `inset(${y}px ${W - x - w}px ${H - y - h}px ${x}px round ${r}px)`;
  const settle = from ? lerp(1.06, 1, expoOut(pr(t, 0, dur + 0.35))) : 1;
  return (
    <AbsoluteFill style={{ clipPath: clip, WebkitClipPath: clip, background: bg }}>
      <AbsoluteFill style={{ transform: `scale(${settle})` }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export type Line = { text: string; size: number; weight?: number; color: string; ls?: number };

// Glyphs rise out of a mask, one after another — the same motion as the wordmark in the reveal.
export const Rise: React.FC<{
  t: number;
  lines: Line[];
  y: number;
  start: number;
  stagger?: number;
  dur?: number;
  gap?: number;
  exit?: number;
  x?: number;
  width?: number;
  align?: "center" | "flex-start";
}> = ({ t, lines, y, start, stagger = 0.022, dur = 0.8, gap = 0.92, exit, x = 0, width = W, align = "center" }) => {
  let top = y;
  let k = 0;
  return (
    <>
      {lines.map((ln, li) => {
        const h = ln.size * 1.24;
        const at = top;
        top += h * gap;
        return (
          <div
            key={li}
            style={{
              position: "absolute",
              left: x,
              width,
              top: at,
              height: h,
              overflow: "hidden",
              display: "flex",
              justifyContent: align,
              alignItems: "flex-end",
              fontFamily: FONT,
              fontWeight: ln.weight ?? 700,
              fontSize: ln.size,
              lineHeight: 1.24,
              letterSpacing: `${ln.ls ?? -0.02}em`,
              color: ln.color,
              whiteSpace: "pre",
            }}
          >
            {[...ln.text].map((g, gi) => {
              const i = k++;
              const s0 = start + i * stagger;
              const p = expoOut(pr(t, s0, s0 + dur));
              const e = exit === undefined ? 0 : expoIn(pr(t, exit + i * 0.008, exit + i * 0.008 + 0.38));
              return (
                <span key={gi} style={{ display: "inline-block", transform: `translateY(${(1 - p) * h - e * h}px)` }}>
                  {g === " " ? "\u00a0" : g}
                </span>
              );
            })}
          </div>
        );
      })}
    </>
  );
};

// A service's name and one line of scope, under the picture, on the downbeat.
export const SvcTitle: React.FC<{ t: number; lines: string[]; sub: string; color: string; subColor: string; at?: number; size?: number }> = ({
  t,
  lines,
  sub,
  color,
  subColor,
  at = 0.44,
  size = 112,
}) => {
  const top = 1150;
  const step = size * 1.24 * 0.92;
  return (
    <>
      <Rise t={t} y={top} start={at} lines={lines.map((text) => ({ text, size, color }))} />
      <Rise
        t={t}
        y={top + step * lines.length + 26}
        start={at + 0.28}
        stagger={0.008}
        dur={0.7}
        lines={[{ text: sub, size: 34, weight: 500, color: subColor, ls: 0.01 }]}
      />
    </>
  );
};
