import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, EASE, MONO, SAFE, rand } from "./theme";
import { Title, titleSize } from "./Title";
import { CUES } from "./timing";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const COL = SAFE.width / 12;

// CUE 02 — the words assemble from UI blocks snapping onto a 12-col grid; a cursor taps.
export const Cue02: React.FC<{ buttonTop?: number }> = ({ buttonTop = 1180 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = CUES[1];
  const size = titleSize(cue.lines, 250);
  const top = 520;
  const gridIn = interpolate(f, [0, 6], [0, 1], { easing: EASE.out, ...clamp });
  const blocksOut = interpolate(f, [14, 19], [1, 0], { easing: EASE.out, ...clamp });
  // cursor: glides in on beat 1's tail, taps on frame 20
  const cur = interpolate(f, [12, 19], [0, 1], { easing: EASE.inOut, ...clamp });
  const cx = interpolate(cur, [0, 1], [1040, 360]);
  const cy = interpolate(cur, [0, 1], [1500, buttonTop + 56]);
  const tap = f >= 20;
  const press = interpolate(f, [19, 20, 23], [1, 0.9, 1], clamp);
  const ring = interpolate(f, [20, 29], [0, 1], { easing: EASE.out, ...clamp });
  return (
    <>
      <AbsoluteFill>
        {Array.from({ length: 13 }).map((_, i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              left: SAFE.left + i * COL,
              top: 420,
              width: 1,
              height: 900 * gridIn,
              background: C.ink,
              opacity: 0.1,
            }}
          />
        ))}
      </AbsoluteFill>
      <Title
        lines={cue.lines}
        color={C.ink}
        top={top}
        size={size}
        letter={(_l, _c, i) => {
          const p = spring({ frame: f - 1 - i * 0.9, fps, config: { damping: 15, stiffness: 340, mass: 0.5 } });
          const dx = Math.round((rand(i, 3) - 0.5) * 8) * COL;
          const dy = Math.round((rand(i, 5) - 0.5) * 8) * COL;
          return {
            transform: `translate(${dx * (1 - p)}px, ${dy * (1 - p)}px)`,
            outline: `3px solid rgba(23,20,30,${0.9 * blocksOut})`,
            outlineOffset: -4,
            borderRadius: 10,
            background: `rgba(109,63,240,${0.07 * blocksOut})`,
          };
        }}
      />
      {/* the app's one button */}
      <div
        style={{
          position: "absolute",
          left: SAFE.left,
          top: buttonTop,
          height: 104,
          padding: "0 44px",
          borderRadius: 52,
          display: "flex",
          alignItems: "center",
          gap: 20,
          fontFamily: MONO,
          fontWeight: 700,
          fontSize: 30,
          letterSpacing: "0.12em",
          border: `3px solid ${C.ink}`,
          background: tap ? C.ink : "transparent",
          color: tap ? C.paper : C.ink,
          transform: `scale(${press})`,
          transformOrigin: "left center",
          opacity: interpolate(f, [4, 9], [0, 1], clamp),
        }}
      >
        {tap ? "LIVE" : "LAUNCH"}
        <span style={{ width: 16, height: 16, borderRadius: 8, background: tap ? C.violet : C.ink }} />
      </div>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        {ring > 0 && ring < 1 && (
          <circle cx={cx} cy={cy} r={20 + ring * 90} fill="none" stroke={C.violet} strokeWidth={4 * (1 - ring)} />
        )}
        <g transform={`translate(${cx} ${cy}) scale(${tap ? press : 1})`} opacity={cur > 0 ? 1 : 0}>
          <path d="M0 0 L0 64 L16 49 L28 76 L40 70 L28 44 L50 44 Z" fill={C.ink} stroke={C.paper} strokeWidth={4} />
        </g>
      </svg>
    </>
  );
};
