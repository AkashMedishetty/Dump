import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, DISPLAY, EASE, rand } from "./theme";
import { Title, titleSize } from "./Title";
import { CUES } from "./timing";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const CROWD = "PURPLEHATGOSTANDBY";

// CUE 03 — a crowd of letters bursts outward; the word's own letters re-form out of it.
export const Cue03: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cue = CUES[2];
  const size = titleSize(cue.lines, 250);
  const top = 600;
  const burst = interpolate(f, [0, 9], [0, 1], { easing: EASE.out, ...clamp });
  const cx = 540;
  const cy = 820;
  return (
    <>
      {/* the crowd */}
      {Array.from({ length: 90 }).map((_, i) => {
        const a = rand(i, 11) * Math.PI * 2;
        const d = 60 + rand(i, 13) * 1100;
        const s = 26 + rand(i, 17) * 90;
        const x = cx + Math.cos(a) * d * burst;
        const y = cy + Math.sin(a) * d * burst * 1.4;
        const fade = interpolate(f, [4, 14], [1, 0], clamp);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              fontFamily: DISPLAY,
              fontWeight: 800,
              fontSize: s,
              lineHeight: 1,
              color: i % 23 === 0 ? C.violet : C.ink,
              opacity: fade * (0.4 + rand(i, 19) * 0.6),
              transform: `translate(-50%,-50%) rotate(${(rand(i, 21) - 0.5) * 120 * burst}deg)`,
            }}
          >
            {CROWD[i % CROWD.length]}
          </div>
        );
      })}
      <Title
        lines={cue.lines}
        color={C.ink}
        top={top}
        size={size}
        letter={(_l, _c, i) => {
          const back = spring({ frame: f - 5 - (i % 5), fps, config: { damping: 13, stiffness: 200, mass: 0.7 } });
          const a = rand(i, 31) * Math.PI * 2;
          const d = 300 + rand(i, 33) * 500;
          const out = burst * (1 - back);
          return {
            transform: `translate(${Math.cos(a) * d * out}px, ${Math.sin(a) * d * out}px) rotate(${
              (rand(i, 35) - 0.5) * 90 * out
            }deg) scale(${1 - 0.5 * out})`,
          };
        }}
      />
      {/* a crowd barrier line settles under the word on beat 2 */}
      <div
        style={{
          position: "absolute",
          left: 90,
          top: top + size * 0.88 * 2 + 50,
          height: 10,
          width: 900 * interpolate(f, [15, 22], [0, 1], { easing: EASE.out, ...clamp }),
          background: `repeating-linear-gradient(90deg, ${C.ink} 0 40px, transparent 40px 60px)`,
        }}
      />
      {/* ...and the crowd is drawn in: people walk in from both sides and gather at it */}
      {Array.from({ length: 46 }).map((_, i) => {
        const row = i % 4;
        const tx = 120 + ((i * 197) % 840) + rand(i, 91) * 30;
        const ty = top + size * 0.88 * 2 + 96 + row * 62 + rand(i, 93) * 16;
        const from = tx < 540 ? -90 : 1170;
        const g = interpolate(f, [20 + rand(i, 95) * 12, 44 + rand(i, 97) * 10], [0, 1], { easing: EASE.out, ...clamp });
        const r = 13 + (3 - row) * 1.6;
        const bob = g > 0 && g < 1 ? Math.abs(Math.sin(f * 0.9 + i)) * -6 : 0;
        const col = i % 9 === 4 ? C.violet : C.ink;
        return (
          <div key={`p${i}`} style={{ position: "absolute", left: from + (tx - from) * g - r, top: ty + bob, opacity: g > 0 ? 1 : 0 }}>
            <div style={{ width: r * 2, height: r * 2, borderRadius: r, background: col }} />
            <div style={{ width: r * 2.6, height: r * 1.7, marginLeft: -r * 0.3, marginTop: 3, borderRadius: `${r}px ${r}px 4px 4px`, background: col }} />
          </div>
        );
      })}
    </>
  );
};
