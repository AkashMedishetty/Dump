import React from "react";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { K, cl, expoOut, pr, rand, sineInOut } from "./theme";

const GOLD = "#E8C27A";
const MANDAP = [
  "M200 1040 H880 M170 1080 H910 V1100 H170 Z",
  "M250 690 V1040 M290 690 V1040 M790 690 V1040 M830 690 V1040",
  "M225 650 H855 V690 H225 Z",
  "M320 650 C320 540 440 505 540 495 C640 505 760 540 760 650 M540 495 V455 M540 440 m-12 0 a12 12 0 1 0 24 0 a12 12 0 1 0 -24 0",
  "M290 690 Q390 780 540 790 Q690 780 790 690",
];
const strand = (sag: number, n: number, y0: number) =>
  Array.from({ length: n }, (_, k) => {
    const u = k / (n - 1);
    return { x: 300 + u * 480, y: y0 + sag * 4 * u * (1 - u), u };
  });
const TORANS = [strand(80, 23, 712), strand(130, 23, 712)];
const STRING = { a: 0.55, b: 1.25 };
const DIYAS = [230, 380, 700, 850];

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const draw = (k: number) => cl(pr(t, 0.05 + k * 0.08, 0.6 + k * 0.08));
  const s = sineInOut(pr(t, STRING.a, STRING.b));
  const warm = expoOut(pr(t, 1.1, 1.6));
  return (
    <>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 55% at 50% 42%, #4A1A45 0%, #2A0F2E 55%, #16071A 100%)" }} />
      <div style={{ position: "absolute", left: 140, top: 420, width: 800, height: 760, borderRadius: "50%", background: `radial-gradient(ellipse, rgba(242,163,58,${0.28 * warm}), transparent 65%)` }} />
      {/* fairy lights in two catenaries across the top */}
      {[0, 1].map((row) =>
        Array.from({ length: 26 }).map((_, k) => {
          const u = k / 25;
          const x = 60 + u * 960;
          const y = 360 + row * 50 + Math.sin(u * Math.PI) * 60;
          const tw = 0.5 + 0.5 * Math.sin(t * 7 + k * 1.7 + row * 2);
          const on = cl(pr(t, 0.1 + u * 0.4, 0.2 + u * 0.4));
          return <div key={`${row}-${k}`} style={{ position: "absolute", left: x - 5, top: y - 5, width: 10, height: 10, borderRadius: 5, background: "#FFE3A3", opacity: on * (0.45 + 0.55 * tw), boxShadow: `0 0 ${10 + 10 * tw}px #F2A33A` }} />;
        }),
      )}
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        {MANDAP.map((d, k) => (
          <path key={k} d={d} pathLength={1} stroke={GOLD} strokeWidth={4} fill="none" strokeDasharray={1} strokeDashoffset={1 - draw(k)} strokeLinecap="round" style={{ filter: "drop-shadow(0 0 6px rgba(232,194,122,0.5))" }} />
        ))}
        {TORANS.map((pts, si) =>
          pts.map((p, k) => {
            const on = cl((s - p.u) * 12);
            return <circle key={`${si}-${k}`} cx={p.x} cy={p.y} r={12 * on} fill={(k + si) % 2 ? K.saffron : K.marigold} />;
          }),
        )}
      </svg>
      {DIYAS.map((x, i) => {
        const fl = 1 + 0.12 * Math.sin(t * 23 + i * 3) + 0.08 * Math.sin(t * 37 + i);
        const on = expoOut(pr(t, 0.9 + i * 0.07, 1.2 + i * 0.07));
        return (
          <div key={i} style={{ position: "absolute", left: x - 26, top: 1004, opacity: on }}>
            <div style={{ position: "absolute", left: 16, top: -30 * fl, width: 20, height: 34 * fl, borderRadius: "50% 50% 50% 50% / 70% 70% 30% 30%", background: "radial-gradient(ellipse at 50% 70%, #FFF6D0, #F2A33A 60%, rgba(227,119,31,0))", boxShadow: "0 0 30px rgba(242,163,58,0.8)" }} />
            <div style={{ width: 52, height: 22, borderRadius: "0 0 26px 26px", background: "#B5561C" }} />
          </div>
        );
      })}
      {Array.from({ length: 70 }).map((_, i) => {
        const z = 0.4 + rand(i, 3) * 0.9;
        const tt = t + rand(i, 5) * 2.2;
        const y = -80 + ((tt * 420 * z) % 2000);
        const x = rand(i, 7) * 1080 + Math.sin(tt * 1.4 + i) * 40 * z;
        const c = i % 4 === 0 ? "#E0457B" : i % 2 ? K.marigold : K.saffron;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: 14 * z,
              height: 20 * z,
              borderRadius: "50% 50% 50% 50% / 60% 60% 40% 40%",
              background: c,
              filter: z < 0.7 || z > 1.15 ? `blur(${Math.abs(z - 0.9) * 5}px)` : "none",
              transform: `rotate(${rand(i, 9) * 360 + tt * 120}deg) scaleX(${0.4 + 0.6 * Math.abs(Math.cos(tt * 3 + i))})`,
              opacity: cl(t * 4) * 0.95,
            }}
          />
        );
      })}
    </>
  );
};

export const W10: WorldDef = {
  n: 10,
  bg: "#2A0F2E",
  title: ["Weddings"],
  titleSize: 120,
  sub: "Décor · florals · mandaps · the whole day",
  color: "#FFF4E2",
  subColor: GOLD,
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: STRING.a, x: 300, y: 712, r: 16, hop: 200 },
    { t: STRING.b, x: 780, y: 712, r: 16 },
    { t: 1.7, x: 540, y: 880, r: 24, hop: 200 },
    { t: 2.0, x: 540, y: 880, r: 24 },
  ],
  landings: [STRING.a, 1.7],
  dot: (t, b) => {
    if (t < STRING.a || t > STRING.b) return { ...b, color: t > STRING.b ? K.marigold : undefined };
    const u = sineInOut(pr(t, STRING.a, STRING.b));
    const sag = 130 * 4 * u * (1 - u);
    return { ...b, x: 300 + u * 480, y: 712 + sag - 16, r: 16, color: K.marigold, glow: 0.6 };
  },
  Scene,
};
