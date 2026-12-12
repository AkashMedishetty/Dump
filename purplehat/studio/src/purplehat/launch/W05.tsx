import React from "react";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { K, backOut, cl, expoOut, lerp, pr, rand } from "./theme";

const TRUSS = 372;
const FIX = [190, 365, 540, 715, 890];
const HOPS = [0.58, 0.72, 0.86, 1.0, 1.14];
const ORDER = [2, 0, 1, 3, 4]; // centre first, then left to right
const LED = { x: 150, y: 520, cols: 5, rows: 3, w: 150, h: 108, gap: 6 };
const FLOOR = 900;

const Wall: React.FC<{ t: number }> = ({ t }) => (
  <>
    {Array.from({ length: LED.cols * LED.rows }).map((_, k) => {
      const c = k % LED.cols;
      const r = Math.floor(k / LED.cols);
      const d = Math.hypot(c - 2, r - 1);
      const on = pr(t, 0.2 + d * 0.09, 0.3 + d * 0.09);
      const flash = on > 0 && on < 1 ? 1 - on : 0;
      const x = LED.x + c * (LED.w + LED.gap);
      const y = LED.y + r * (LED.h + LED.gap);
      const sweep = (t * 260) % 1400;
      return (
        <div
          key={k}
          style={{
            position: "absolute",
            left: x,
            top: y,
            width: LED.w,
            height: LED.h,
            borderRadius: 4,
            overflow: "hidden",
            background: on > 0 ? "#1d1244" : "#0B0816",
            boxShadow: on >= 1 ? "0 0 30px rgba(123,85,255,0.35)" : "none",
          }}
        >
          {on > 0 && (
            <div
              style={{
                position: "absolute",
                left: -(x - LED.x),
                top: -(y - LED.y),
                width: 5 * (LED.w + LED.gap),
                height: 3 * (LED.h + LED.gap),
                background: `linear-gradient(115deg, #3C1CB0 0%, ${K.violet} ${20 + (sweep / 1400) * 20}%, #FF6AD5 ${50 + (sweep / 1400) * 10}%, ${K.lilac} 75%, #3C1CB0 100%)`,
                opacity: cl(on * 1.4),
              }}
            />
          )}
          <div style={{ position: "absolute", inset: 0, background: "#fff", opacity: flash * 0.9 }} />
          <div style={{ position: "absolute", inset: 0, backgroundImage: "radial-gradient(rgba(0,0,0,0.35) 1.2px, transparent 1.4px)", backgroundSize: "6px 6px" }} />
        </div>
      );
    })}
  </>
);

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const drop = backOut(pr(t, 0.02, 0.42), 1.5);
  const ty = lerp(-420, 0, drop);
  const sweep = t > 1.2 ? Math.sin((t - 1.2) * 4.2) : 0;
  const beams = FIX.map((x, i) => {
    const on = t >= HOPS[ORDER.indexOf(i)];
    const aim = Math.atan2(540 - x, 1150 - TRUSS) * 0.55;
    const a = aim + sweep * 0.32 * (i % 2 ? 1 : -1);
    return { x, on, a, flash: on ? Math.exp(-(t - HOPS[ORDER.indexOf(i)]) / 0.08) : 0 };
  });
  return (
    <>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 50% at 50% 40%, #1A1238 0%, #0B0816 70%)" }} />
      <Wall t={t} />
      {/* reflection of the wall in the glossy floor */}
      <div style={{ position: "absolute", left: 0, top: FLOOR, width: 1080, height: 300, overflow: "hidden", opacity: 0.35 }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: `translateY(${FLOOR}px) scaleY(-1)`, filter: "blur(6px)" }}>
          <Wall t={t} />
        </div>
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(to bottom, rgba(11,8,22,0.2), #0B0816 80%)" }} />
      </div>
      <div style={{ position: "absolute", left: 0, top: FLOOR, width: 1080, height: 2, background: "rgba(244,241,236,0.18)" }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "screen", filter: "blur(8px)" }}>
        {beams.map((b, i) => {
          if (!b.on) return null;
          const L = 1300;
          const s = 0.1;
          const y0 = TRUSS + 70 + ty;
          const p = (d: number) => `${b.x + L * Math.sin(b.a + d)},${y0 + L * Math.cos(b.a + d)}`;
          return (
            <g key={i}>
              <linearGradient id={`phl-w5-b${i}`} gradientUnits="userSpaceOnUse" x1={b.x} y1={y0} x2={b.x + L * Math.sin(b.a)} y2={y0 + L * Math.cos(b.a)}>
                <stop offset="0" stopColor={i % 2 ? "#B9A2FF" : "#FFF1D6"} stopOpacity={0.8} />
                <stop offset="0.7" stopColor={i % 2 ? "#B9A2FF" : "#FFF1D6"} stopOpacity={0} />
              </linearGradient>
              <polygon points={`${b.x},${y0} ${p(-s)} ${p(s)}`} fill={`url(#phl-w5-b${i})`} opacity={0.75 + 0.25 * b.flash} />
            </g>
          );
        })}
      </svg>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(0 ${ty})`} stroke="rgba(244,241,236,0.6)" strokeWidth={3} fill="none">
          <path d={`M180 0 V${TRUSS} M900 0 V${TRUSS}`} strokeOpacity={0.35} />
          <path d={`M-40 ${TRUSS} H1120 M-40 ${TRUSS + 40} H1120`} />
          <path d={Array.from({ length: 30 }, (_, k) => `${k ? "L" : "M"}${-40 + k * 40} ${TRUSS + (k % 2 ? 40 : 0)}`).join(" ")} />
          {beams.map((b, i) => (
            <g key={i} transform={`translate(${b.x} ${TRUSS + 40})`}>
              <path d="M-22 0 V26 H22 V0" />
              <g transform={`translate(0 42) rotate(${(-b.a * 180) / Math.PI})`}>
                <rect x={-20} y={-22} width={40} height={46} rx={9} fill="#16112B" />
                <circle cy={16} r={11} fill={b.on ? (i % 2 ? "#B9A2FF" : "#FFF1D6") : "#2a2440"} stroke="none" />
              </g>
            </g>
          ))}
        </g>
      </svg>
      {/* haze */}
      {Array.from({ length: 5 }).map((_, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: -200 + ((i * 260 + t * 40 * (i % 2 ? 1 : -1)) % 1400),
            top: 600 + rand(i, 3) * 400,
            width: 700,
            height: 300,
            borderRadius: "50%",
            background: "radial-gradient(ellipse, rgba(185,162,255,0.08), transparent 70%)",
            opacity: expoOut(pr(t, 0.6, 1.2)),
          }}
        />
      ))}
    </>
  );
};

export const W05: WorldDef = {
  n: 5,
  bg: "#0B0816",
  title: ["Production"],
  titleSize: 120,
  sub: "Stage · AV · LED walls · lighting · rigging",
  color: K.paper,
  subColor: K.lilac,
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: 0.42, x: 540, y: TRUSS - 24, r: 22 },
    ...HOPS.map((ht, k) => ({ t: ht, x: FIX[ORDER[k]], y: TRUSS - 22, r: 20, hop: 90 })),
    { t: 1.5, x: 890, y: TRUSS - 22, r: 20 },
    { t: 1.86, x: 540, y: 980, r: 24, hop: 180 },
    { t: 2.0, x: 540, y: 980, r: 24 },
  ],
  landings: [...HOPS, 1.86],
  Scene,
};
