import React from "react";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { FONT, K, cl, expoIn, expoOut, lerp, pr, rand } from "./theme";

const WORDS = ["LAUNCH", "TOWN HALL", "OFFSITE", "ANNUAL DAY"];
const FLIPS = [0.5, 0.78, 1.06, 1.34];
const AWARD = { x: 540, top: 700 };
const CANNON = 1.3;
const COLS = [K.violet, K.lilac, K.marigold, K.paper];

const Flap: React.FC<{ t: number }> = ({ t }) => {
  const k = FLIPS.filter((f) => t >= f).length - 1;
  if (k < 0) return null;
  const word = WORDS[k].padEnd(10, " ");
  return (
    <div style={{ position: "absolute", left: 105, top: 340, display: "flex", gap: 6 }}>
      {[...word].map((ch, i) => {
        const p = pr(t, FLIPS[k] + i * 0.012, FLIPS[k] + i * 0.012 + 0.1);
        const sy = p < 1 ? Math.abs(Math.cos(p * Math.PI)) : 1;
        return (
          <div key={i} style={{ width: 81, height: 116, borderRadius: 10, background: "#1C1730", position: "relative", overflow: "hidden", boxShadow: "inset 0 -2px 0 rgba(0,0,0,0.6)" }}>
            <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FONT, fontWeight: 700, fontSize: 70, color: K.paper, transform: `scaleY(${sy})` }}>
              {ch}
            </div>
            <div style={{ position: "absolute", left: 0, right: 0, top: 57, height: 2, background: "rgba(0,0,0,0.55)" }} />
          </div>
        );
      })}
    </div>
  );
};

const Trophy: React.FC = () => (
  <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
    <defs>
      <linearGradient id="phl-w9-gold" x1="440" y1="0" x2="640" y2="0" gradientUnits="userSpaceOnUse">
        <stop offset="0" stopColor="#8a4f0c" />
        <stop offset="0.35" stopColor="#FFE3A3" />
        <stop offset="0.6" stopColor="#F2A33A" />
        <stop offset="1" stopColor="#7a430a" />
      </linearGradient>
    </defs>
    <path d={`M${AWARD.x - 60} ${AWARD.top + 300} L${AWARD.x - 28} ${AWARD.top + 40} Q${AWARD.x} ${AWARD.top - 20} ${AWARD.x + 28} ${AWARD.top + 40} L${AWARD.x + 60} ${AWARD.top + 300} Z`} fill="url(#phl-w9-gold)" />
    <path d={`M${AWARD.x - 12} ${AWARD.top + 60} L${AWARD.x - 30} ${AWARD.top + 280}`} stroke="#FFF6DD" strokeOpacity={0.7} strokeWidth={6} strokeLinecap="round" />
    <rect x={AWARD.x - 110} y={AWARD.top + 300} width={220} height={60} rx={10} fill="#1F1A2C" stroke="#3A3350" strokeWidth={3} />
    <rect x={AWARD.x - 150} y={AWARD.top + 360} width={300} height={36} rx={8} fill="#16121F" />
  </svg>
);

const Scene: React.FC<{ t: number; dot: (t: number) => { x: number; y: number } }> = ({ t, dot }) => {
  const d = dot(t);
  const house = lerp(0.9, 0.55, expoOut(pr(t, CANNON, CANNON + 0.3)));
  const r = lerp(200, 280, expoOut(pr(t, 0.9, 1.2)));
  const sy = Math.max(d.y + 120, AWARD.top + 200);
  const hole = `radial-gradient(ellipse ${r}px ${r * 1.15}px at ${d.x}px ${sy}px, transparent 0, transparent ${r * 0.62}px, black ${r}px)`;
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #1A1433 0%, #0B0816 60%)" }} />
      <Trophy />
      <AbsoluteFill style={{ background: `rgba(5,3,11,${house})`, WebkitMaskImage: hole, maskImage: hole }} />
      <Flap t={t} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "screen", filter: "blur(14px)" }}>
        <defs>
          <linearGradient id="phl-w9-spot" gradientUnits="userSpaceOnUse" x1={540} y1={-100} x2={d.x} y2={sy}>
            <stop offset="0" stopColor="#FFF1D6" stopOpacity={0.5} />
            <stop offset="1" stopColor="#FFF1D6" stopOpacity={0.06} />
          </linearGradient>
        </defs>
        <polygon points={`515,-100 565,-100 ${d.x + r * 0.7},${sy} ${d.x - r * 0.7},${sy}`} fill="url(#phl-w9-spot)" />
      </svg>
      {t >= CANNON &&
        Array.from({ length: 80 }).map((_, i) => {
          const side = i % 2 ? 1 : -1;
          const tau = t - CANNON - rand(i, 3) * 0.06;
          if (tau < 0) return null;
          const ang = side < 0 ? -1.0 - rand(i, 5) * 0.5 : Math.PI + 1.0 + rand(i, 5) * 0.5;
          const v = 1500 + rand(i, 7) * 900;
          const drag = 1 - Math.exp(-tau * 2.2);
          const x = (side < 0 ? 40 : 1040) + (Math.cos(ang) * v * drag) / 2.2;
          const y = 1100 + (Math.sin(ang) * v * drag) / 2.2 + 520 * tau * tau;
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: x,
                top: y,
                width: 14,
                height: 24,
                background: COLS[i % 4],
                transform: `rotate(${rand(i, 9) * 360 + tau * 800}deg) scaleX(${Math.cos(tau * 16 + i)})`,
                opacity: 1 - expoIn(pr(tau, 0.55, 0.75)),
              }}
            />
          );
        })}
      <div style={{ position: "absolute", left: 0, right: 0, top: 1110, height: 2, background: `rgba(244,241,236,${0.12 * cl(t * 3)})` }} />
    </>
  );
};

export const W09: WorldDef = {
  n: 9,
  bg: "#0B0816",
  title: ["Corporate"],
  sub: "Launches · town halls · offsites · annual days",
  color: K.paper,
  subColor: K.lilac,
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: 0.42, x: 250, y: 820, r: 22, hop: 200 },
    { t: 0.7, x: 820, y: 860, r: 22, hop: 220 },
    { t: 1.0, x: AWARD.x, y: AWARD.top - 4, r: 20, hop: 260 },
    { t: 2.0, x: AWARD.x, y: AWARD.top - 4, r: 20 },
  ],
  landings: [0.42, 0.7, 1.0],
  dot: (t, b) => ({ ...b, glow: t >= 1.0 ? 1.1 : 0.4, color: t >= 1.0 ? "#FFF1D6" : undefined }),
  Scene,
};
