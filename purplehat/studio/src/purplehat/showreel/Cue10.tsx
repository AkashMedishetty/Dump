import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { C, EASE, rand } from "./theme";
import { Title, titleSize } from "./Title";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const LINES = ["Weddings"];
const Y = 40; // the whole mandap sits this far below the drawing's origin
const SCALLOPS = Array.from({ length: 10 }, (_, k) => `M${280 + k * 52} ${760 + Y} a26 26 0 0 0 52 0`).join(" ");
const MANDAP = [
  `M200 ${1150 + Y} H880 M170 ${1180 + Y} H910 M170 ${1180 + Y} V${1212 + Y} H910 V${1180 + Y} M200 ${1150 + Y} V${1180 + Y} M880 ${1150 + Y} V${1180 + Y}`,
  `M250 ${760 + Y} V${1150 + Y} M290 ${760 + Y} V${1150 + Y} M790 ${760 + Y} V${1150 + Y} M830 ${760 + Y} V${1150 + Y}`,
  `M230 ${720 + Y} H850 V${760 + Y} H230 Z`,
  `M330 ${720 + Y} C330 ${640 + Y} 450 ${618 + Y} 540 ${610 + Y} C630 ${618 + Y} 750 ${640 + Y} 750 ${720 + Y} M540 ${610 + Y} V${582 + Y}`,
  SCALLOPS,
];
// Torans: two strands of marigolds hung between the pillars.
const strand = (sag: number, n: number) =>
  Array.from({ length: n }, (_, k) => {
    const u = k / (n - 1);
    return { x: 290 + u * 500, y: 800 + Y + sag * 4 * u * (1 - u) };
  });
const TORANS = [strand(70, 21), strand(120, 21)];

// CUE 10 — the mandap draws itself, marigold torans are strung on in sixteenths, petals fall
// through the whole bar, and a warm reception light rises behind it.
export const Cue10: React.FC = () => {
  const f = useCurrentFrame();
  const size = titleSize(LINES, 186);
  const draw = interpolate(f, [0, 20], [0, 1], { easing: EASE.inOut, ...clamp });
  const warm = interpolate(f, [26, 44], [0, 1], { easing: EASE.out, ...clamp });
  return (
    <>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 55% 30% at 50% 50%, rgba(240,160,36,${0.2 * warm}), transparent 72%)`,
        }}
      />
      <Title lines={LINES} size={size} top={380} color={C.ink} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        {MANDAP.map((d, k) => (
          <path
            key={k}
            d={d}
            pathLength={1}
            stroke={C.ink}
            strokeWidth={4}
            fill="none"
            strokeDasharray={1}
            strokeDashoffset={1 - interpolate(draw, [k * 0.12, k * 0.12 + 0.52], [0, 1], clamp)}
          />
        ))}
        {TORANS.map((pts, s) =>
          pts.map((p, k) => {
            const at = 14 + s * 4 + k * 0.5;
            const on = interpolate(f, [at, at + 3], [0, 1], clamp);
            return (
              <circle key={`${s}-${k}`} cx={p.x} cy={p.y} r={11 * on} fill={(k + s) % 2 ? C.marigoldDeep : C.marigold} />
            );
          }),
        )}
      </svg>
      {Array.from({ length: 60 }).map((_, i) => {
        const t = f + rand(i, 81) * 90 - 20;
        if (t < 0) return null;
        const y = -60 + t * (13 + rand(i, 83) * 9);
        const x = rand(i, 85) * 1080 + Math.sin(t * 0.12 + i) * 36;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: 16,
              height: 24,
              borderRadius: "50% 50% 50% 50% / 60% 60% 40% 40%",
              background: i % 3 ? C.marigold : C.marigoldDeep,
              transform: `rotate(${rand(i, 87) * 360 + t * 7}deg) scaleX(${0.4 + 0.6 * Math.abs(Math.cos(t * 0.2 + i))})`,
              opacity: 0.95,
            }}
          />
        );
      })}
    </>
  );
};
