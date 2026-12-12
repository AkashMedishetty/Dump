import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { C, EASE, rand } from "./theme";
import { Title, titleSize } from "./Title";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const LINES = ["Corporate"];
const CONF = [C.violet, C.paper, C.marigold];

const Trophy: React.FC = () => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
    <defs>
      <linearGradient id="phs-gold" x1="400" y1="0" x2="680" y2="0" gradientUnits="userSpaceOnUse">
        <stop offset="0" stopColor="#8a4f0c" />
        <stop offset="0.35" stopColor="#ffd98a" />
        <stop offset="0.6" stopColor="#f0a024" />
        <stop offset="1" stopColor="#7a430a" />
      </linearGradient>
    </defs>
    <path d="M404 862 C330 862 330 772 404 772 M676 862 C750 862 750 772 676 772" stroke="url(#phs-gold)" strokeWidth={16} fill="none" />
    <path d="M400 740 H680 C680 880 620 950 540 960 C460 950 400 880 400 740 Z" fill="url(#phs-gold)" />
    <path d="M428 760 C430 850 462 910 510 935" stroke="#fff6dd" strokeOpacity={0.75} strokeWidth={7} fill="none" strokeLinecap="round" />
    <rect x={522} y={958} width={36} height={86} fill="url(#phs-gold)" />
    <rect x={462} y={1040} width={156} height={34} rx={6} fill="url(#phs-gold)" />
    <rect x={430} y={1074} width={220} height={66} rx={8} fill="#1f1a2c" stroke="#3a3350" strokeWidth={3} />
    <rect x={500} y={1096} width={80} height={20} rx={3} fill="url(#phs-gold)" opacity={0.8} />
  </svg>
);

// CUE 09 — a dark stage; a follow-spot searches, finds the award, the house comes up and
// confetti falls through the hold.
export const Cue09: React.FC = () => {
  const f = useCurrentFrame();
  const size = titleSize(LINES, 250);
  const sx = interpolate(f, [0, 6, 12, 18], [200, 880, 330, 540], { easing: EASE.inOut, ...clamp });
  const sy = interpolate(f, [0, 6, 12, 18], [780, 1110, 1130, 930], { easing: EASE.inOut, ...clamp });
  const r = interpolate(f, [0, 18, 22, 60], [200, 230, 290, 310], { easing: EASE.out, ...clamp });
  const house = interpolate(f, [30, 40], [0.94, 0.62], { easing: EASE.out, ...clamp });
  const hole = `radial-gradient(circle at ${sx}px ${sy}px, transparent 0, transparent ${r * 0.72}px, black ${r}px)`;
  return (
    <>
      <Trophy />
      <AbsoluteFill style={{ background: `rgba(8,7,11,${house})`, WebkitMaskImage: hole, maskImage: hole }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "screen", filter: "blur(12px)" }}>
        <defs>
          <linearGradient id="phs-spot" gradientUnits="userSpaceOnUse" x1={540} y1={-120} x2={sx} y2={sy}>
            <stop offset="0" stopColor="#fff1d6" stopOpacity={0.45} />
            <stop offset="1" stopColor="#fff1d6" stopOpacity={0.08} />
          </linearGradient>
        </defs>
        <polygon points={`520,-120 560,-120 ${sx + r * 0.8},${sy} ${sx - r * 0.8},${sy}`} fill="url(#phs-spot)" />
      </svg>
      <Title lines={LINES} size={size} top={400} color={C.paper} />
      {f >= 30 &&
        Array.from({ length: 70 }).map((_, i) => {
          const t = f - 30 - rand(i, 61) * 6;
          if (t < 0) return null;
          const y = -60 - rand(i, 63) * 260 + t * (9 + rand(i, 65) * 6) + 0.12 * t * t;
          const x = rand(i, 67) * 1080 + Math.sin(t * (0.15 + rand(i, 69) * 0.1) + i) * 30;
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: x,
                top: y,
                width: 14,
                height: 24,
                background: CONF[i % 3],
                transform: `rotate(${rand(i, 71) * 360 + t * 9}deg) scaleX(${Math.cos(t * (0.3 + rand(i, 73) * 0.3))})`,
              }}
            />
          );
        })}
    </>
  );
};
