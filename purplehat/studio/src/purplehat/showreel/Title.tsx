import React from "react";
import { DISPLAY, SAFE, fit } from "./theme";

type LetterStyle = (line: number, ch: number, idx: number) => React.CSSProperties;

// Huge display title, one span per glyph so each cue can drive letters individually.
export const Title: React.FC<{
  lines: string[];
  color: string;
  top: number;
  cap?: number;
  size?: number;
  lineHeight?: number;
  letter?: LetterStyle;
  style?: React.CSSProperties;
}> = ({ lines, color, top, cap = 300, size, lineHeight = 0.88, letter, style }) => {
  const s = size ?? Math.min(...lines.map((l) => fit(l, SAFE.width, cap)));
  let idx = 0;
  return (
    <div
      style={{
        position: "absolute",
        left: SAFE.left,
        top,
        width: SAFE.width,
        fontFamily: DISPLAY,
        fontWeight: 800,
        fontSize: s,
        lineHeight,
        letterSpacing: "-0.045em",
        color,
        ...style,
      }}
    >
      {lines.map((l, li) => (
        <div key={li} style={{ whiteSpace: "pre" }}>
          {[...l].map((ch, ci) => {
            const st = letter ? letter(li, ci, idx) : undefined;
            idx++;
            return (
              <span key={ci} style={{ display: "inline-block", ...st }}>
                {ch === " " ? "\u00a0" : ch}
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

export const titleSize = (lines: string[], cap = 300) => Math.min(...lines.map((l) => fit(l, SAFE.width, cap)));
