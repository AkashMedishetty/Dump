import React from "react";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { K, backOut, cl, expoInOut, expoOut, lerp, pr, rand, sineInOut } from "./theme";

const F = { l: 160, r: 920, t: 470, b: 1060 };
const PROJ = { x: 540, y: 330 };
const ARCHES = [
  { x: 230, w: 170, top: 700 },
  { x: 455, w: 170, top: 620 },
  { x: 680, w: 170, top: 700 },
];
const arch = (a: { x: number; w: number; top: number }) =>
  `M${a.x} ${F.b} V${a.top + a.w / 2} A${a.w / 2} ${a.w / 2} 0 0 1 ${a.x + a.w} ${a.top + a.w / 2} V${F.b} Z`;
const FACADE = `M${F.l} ${F.b} V${F.t + 60} H${F.r} V${F.b} Z M${F.l - 20} ${F.t + 60} H${F.r + 20} V${F.t + 20} H${F.l - 20} Z M300 ${F.t + 20} L540 ${F.t - 70} L780 ${F.t + 20} Z`;
const COLS = 12;
const ROWS = 11;
const TW = (F.r - F.l) / COLS;
const TH = (F.b - F.t + 70) / ROWS;

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const beam = expoOut(pr(t, 0.3, 0.55));
  const scan = expoInOut(pr(t, 0.48, 0.8));
  const fillA = (k: number) => expoOut(pr(t, 0.78 + k * 0.08, 1.05 + k * 0.08));
  const wave = pr(t, 1.02, 1.4);
  const apart = sineInOut(pr(t, 1.35, 1.62)) * (1 - expoInOut(pr(t, 1.62, 1.82)));
  const hue = (t * 120) % 360;
  return (
    <>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 50% at 50% 30%, #241B52 0%, #120E2A 60%)" }} />
      {/* stars of dust in the beam */}
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "screen", filter: "blur(14px)", opacity: beam * 0.9 }}>
        <defs>
          <linearGradient id="phl-w4-beam" x1={PROJ.x} y1={PROJ.y} x2={PROJ.x} y2={F.b} gradientUnits="userSpaceOnUse">
            <stop offset="0" stopColor="#FFFFFF" stopOpacity="0.7" />
            <stop offset="1" stopColor={K.lilac} stopOpacity="0.12" />
          </linearGradient>
        </defs>
        <polygon points={`${PROJ.x - 10},${PROJ.y} ${PROJ.x + 10},${PROJ.y} ${F.r + 60},${F.b} ${F.l - 60},${F.b}`} fill="url(#phl-w4-beam)" />
      </svg>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <clipPath id="phl-w4-facade">
            <path d={FACADE} />
          </clipPath>
          <linearGradient id="phl-w4-arch" x1="0" y1="600" x2="0" y2="1060" gradientUnits="userSpaceOnUse">
            <stop offset="0" stopColor="#FF6AD5" />
            <stop offset="0.5" stopColor="#8C6BFF" />
            <stop offset="1" stopColor={K.violet} />
          </linearGradient>
        </defs>
        {/* the unlit architecture */}
        <path d={FACADE} fill="#1B1540" stroke="rgba(244,241,236,0.18)" strokeWidth={2} />
        {ARCHES.map((a, k) => (
          <path key={k} d={arch(a)} fill="#0C0920" stroke="rgba(244,241,236,0.18)" strokeWidth={2} />
        ))}
        {/* mapping: the scan reveals the wireframe */}
        <g clipPath="url(#phl-w4-facade)">
          <rect x={F.l - 40} y={F.t - 80} width={F.r - F.l + 80} height={(F.b - F.t + 120) * scan} fill="rgba(212,199,255,0.12)" />
          {Array.from({ length: 14 }).map((_, k) => (
            <line key={k} x1={F.l} x2={F.r} y1={F.t + k * 45} y2={F.t + k * 45} stroke={K.lilac} strokeOpacity={0.35 * scan} strokeWidth={1.5} />
          ))}
          <rect x={F.l - 40} y={F.t - 80 + (F.b - F.t + 120) * scan - 6} width={F.r - F.l + 80} height={6} fill="#FFFFFF" opacity={scan > 0 && scan < 1 ? 0.9 : 0} />
          {/* pixel wave, then the facade breaks into tiles and snaps back */}
          {Array.from({ length: COLS * ROWS }).map((_, k) => {
            const c = k % COLS;
            const r = Math.floor(k / COLS);
            const x = F.l + c * TW;
            const y = F.t - 70 + r * TH;
            const d = (c + r) / (COLS + ROWS);
            const lit = cl(1 - Math.abs(wave * 1.4 - d - 0.2) * 5);
            const push = apart * (0.4 + rand(k, 11)) * 1;
            const dx = (x + TW / 2 - 540) * 0.35 * push;
            const dy = (y + TH / 2 - 760) * 0.35 * push;
            const on = Math.max(lit, apart * 0.9);
            if (on < 0.02) return null;
            return (
              <rect
                key={k}
                x={x + 3 + dx}
                y={y + 3 + dy}
                width={TW - 6}
                height={TH - 6}
                rx={4}
                fill={`hsl(${(hue + d * 160) % 360}, 90%, ${60 + 20 * lit}%)`}
                opacity={on * 0.85}
                transform={`rotate(${(rand(k, 13) - 0.5) * 40 * push} ${x + TW / 2} ${y + TH / 2})`}
              />
            );
          })}
        </g>
        {ARCHES.map((a, k) => (
          <g key={`f${k}`} opacity={fillA(k) * (1 - apart)}>
            <clipPath id={`phl-w4-a${k}`}>
              <rect x={a.x} y={lerp(F.b, a.top - 20, fillA(k))} width={a.w} height={F.b} />
            </clipPath>
            <path d={arch(a)} fill="url(#phl-w4-arch)" clipPath={`url(#phl-w4-a${k})`} />
          </g>
        ))}
        <path d={FACADE} fill="none" stroke={K.lilac} strokeOpacity={0.2 + 0.8 * scan} strokeWidth={3} />
      </svg>
      {/* the audience, rim-lit by the show */}
      {Array.from({ length: 16 }).map((_, i) => {
        const x = 90 + i * 60 + rand(i, 3) * 20;
        const r = 24 + rand(i, 5) * 8;
        const up = backOut(pr(t, 0.2 + rand(i, 7) * 0.3, 0.6 + rand(i, 7) * 0.3), 1.4);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x - r,
              top: 1090 - r * 2.2 + (1 - up) * 120,
              width: r * 2,
              height: r * 2.4,
              borderRadius: `${r}px ${r}px 6px 6px`,
              background: "#07050F",
              boxShadow: `0 -3px 0 rgba(212,199,255,${0.5 * beam})`,
            }}
          />
        );
      })}
    </>
  );
};

export const W04: WorldDef = {
  n: 4,
  bg: "#120E2A",
  title: ["Experiential", "tech"],
  sub: "Projection mapping · installs · RFID · NFC",
  color: K.paper,
  subColor: K.lilac,
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: 0.3, x: PROJ.x, y: PROJ.y, r: 26, hop: 60 },
    { t: 2.0, x: PROJ.x, y: PROJ.y, r: 26 },
  ],
  landings: [0.3],
  dot: (t, b) => ({ ...b, color: t > 0.3 ? "#FFFFFF" : undefined, glow: t > 0.3 ? 1.4 : 0.3 }),
  Scene,
};
