import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, EASE, SAFE } from "./theme";
import { Title, titleSize } from "./Title";
import { CUES } from "./timing";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// CUE 01 — a pen stroke draws the swash; the type is revealed behind the nib, then
// snaps into a finished print lockup (crop marks, registration mark) on beat 2.
export const Cue01: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = CUES[0];
  const size = titleSize(cue.lines, 250);
  const top = 560;
  const blockH = size * 0.88 * cue.lines.length;
  const pen = interpolate(f, [1, 13], [0, 1], { easing: EASE.inOut, ...clamp });
  const snap = spring({ frame: f - 14, fps, config: { damping: 12, stiffness: 300, mass: 0.5 } });
  const len = 1500;
  // nib position along the swash (approximate by x across the block)
  const nibX = SAFE.left - 20 + pen * (SAFE.width + 40);
  const swashY = top + blockH + 50;
  const reveal = Math.min(1, pen * 1.08);
  const crop = (x: number, y: number, sx: number, sy: number, k: number) => (
    <g key={k} transform={`translate(${x} ${y}) scale(${sx} ${sy})`} opacity={snap}>
      <path d={`M ${-10 - 50 * snap} 0 H -10 M 0 ${-10 - 50 * snap} V -10`} stroke={C.ink} strokeWidth={3} fill="none" />
    </g>
  );
  const x0 = SAFE.left - 26;
  const x1 = SAFE.left + SAFE.width + 26;
  const y0 = top - 30;
  const y1 = swashY + 60;
  return (
    <>
      <Title
        lines={cue.lines}
        color={C.ink}
        top={top}
        size={size}
        style={{
          clipPath: `inset(0 ${(1 - reveal) * 100}% 0 0)`,
          transform: `translateY(${interpolate(snap, [0, 1], [18, 0])}px)`,
        }}
      />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <path
          d={`M ${SAFE.left - 20} ${swashY + 20} C ${SAFE.left + 200} ${swashY - 70}, ${SAFE.left + 520} ${swashY + 90}, ${
            SAFE.left + SAFE.width + 20
          } ${swashY - 10}`}
          stroke={C.ink}
          strokeWidth={interpolate(snap, [0, 1], [14, 9])}
          strokeLinecap="round"
          fill="none"
          strokeDasharray={len}
          strokeDashoffset={len * (1 - pen)}
        />
        {pen > 0 && pen < 1 && <circle cx={nibX} cy={swashY + 10 - Math.sin(pen * Math.PI * 2) * 30} r={12} fill={C.violet} />}
        {crop(x0, y0, 1, 1, 0)}
        {crop(x1, y0, -1, 1, 1)}
        {crop(x0, y1, 1, -1, 2)}
        {crop(x1, y1, -1, -1, 3)}
        <g transform={`translate(${x1 - 40} ${y0 - 70}) scale(${snap})`}>
          <circle r={22} stroke={C.ink} strokeWidth={3} fill="none" />
          <path d="M -34 0 H 34 M 0 -34 V 34" stroke={C.ink} strokeWidth={3} />
        </g>
      </svg>
    </>
  );
};
