import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { C, EASE, SAFE, rand } from "./theme";
import { Title, titleSize } from "./Title";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const LINES = ["Experi-", "ential", "tech"];
const TOP = 400;
const RIP = { x: 700, y: 760, at: 38 };

// Horizontal mask band in frame coordinates (the title box starts at SAFE.left).
const band = (c: number, h: number, soft = 90, deg = 90) => {
  const l = c - SAFE.left;
  return `linear-gradient(${deg}deg, transparent ${l - h - soft}px, black ${l - h}px, black ${l + h}px, transparent ${l + h + soft}px)`;
};

// CUE 04 — a projector pans across unlit letterforms; each letter lifts as the light crosses
// it, the projection opens over the whole word, mapped content runs through the letters, then
// a touch sends a ripple through them.
export const Cue04: React.FC = () => {
  const f = useCurrentFrame();
  const size = titleSize(LINES, 250);
  const sweep = interpolate(f, [0, 18], [-260, 1320], { easing: EASE.inOut, ...clamp });
  const open = interpolate(f, [18, 28], [0, 1], { easing: EASE.out, ...clamp });
  const hw = 140 + open * 1500;
  const lit = band(sweep, hw);
  const sheen = band(interpolate(f, [30, 48], [-300, 1400], { easing: EASE.inOut, ...clamp }), 46, 70, 100);
  const rip = interpolate(f, [RIP.at, RIP.at + 18], [0, 560], { easing: EASE.out, ...clamp });
  const ripA = f >= RIP.at ? interpolate(f, [RIP.at, RIP.at + 18], [1, 0], clamp) : 0;
  const beamA = interpolate(f, [0, 3, 26, 40], [0, 1, 1, 0.3], clamp);
  const letter = (li: number, ci: number): React.CSSProperties => {
    const lx = SAFE.left + (ci + 0.5) * size * 0.56;
    const ly = TOP + (li + 0.5) * size * 0.88;
    const pass = Math.exp(-(((lx - sweep) / 130) ** 2)) * (1 - open);
    const d = Math.hypot(lx - RIP.x, ly - RIP.y) || 1;
    const push = 24 * ripA * Math.exp(-(((d - rip) / 70) ** 2));
    const dx = ((lx - RIP.x) / d) * push;
    const dy = ((ly - RIP.y) / d) * push - 30 * pass;
    return { transform: `translate(${dx}px, ${dy}px) scale(${1 + 0.06 * pass})` };
  };
  return (
    <>
      <Title
        lines={LINES}
        size={size}
        top={TOP}
        color="transparent"
        letter={letter}
        style={{ WebkitTextStroke: "2px rgba(243,239,230,0.32)" }}
      />
      <Title lines={LINES} size={size} top={TOP} color={C.paper} letter={letter} style={{ WebkitMaskImage: lit, maskImage: lit }} />
      <Title lines={LINES} size={size} top={TOP} color={C.violet} letter={letter} style={{ WebkitMaskImage: sheen, maskImage: sheen }} />
      <svg
        width={1080}
        height={1920}
        style={{ position: "absolute", inset: 0, mixBlendMode: "screen", filter: "blur(10px)", opacity: beamA }}
      >
        <defs>
          <linearGradient id="phs-proj" x1="540" y1="-260" x2="540" y2="1040" gradientUnits="userSpaceOnUse">
            <stop offset="0" stopColor="#ffffff" stopOpacity="0.5" />
            <stop offset="1" stopColor="#b69cff" stopOpacity="0.1" />
          </linearGradient>
        </defs>
        <polygon points={`540,-260 ${sweep + hw},1040 ${sweep - hw},1040`} fill="url(#phs-proj)" />
      </svg>
      {Array.from({ length: 40 }).map((_, i) => {
        const mx = rand(i, 41) * 1080;
        const my = 300 + rand(i, 43) * 760 - f * (0.4 + rand(i, 45) * 0.8);
        const s = 3 + rand(i, 47) * 3;
        const inBeam = Math.exp(-(((mx - sweep) / hw) ** 2));
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: mx,
              top: my,
              width: s,
              height: s,
              borderRadius: s,
              background: C.paper,
              opacity: 0.6 * inBeam * beamA,
            }}
          />
        );
      })}
      {ripA > 0 && (
        <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          <circle cx={RIP.x} cy={RIP.y} r={rip} stroke={C.violet} strokeWidth={4} fill="none" opacity={ripA} />
          <circle cx={RIP.x} cy={RIP.y} r={14 * ripA} fill={C.violet} opacity={ripA} />
        </svg>
      )}
    </>
  );
};
