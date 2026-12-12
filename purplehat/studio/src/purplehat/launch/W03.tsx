import React from "react";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { FONT, K, backOut, cl, expoIn, expoInOut, expoOut, lerp, pr, rand } from "./theme";

const BURST = 0.95;
const CROWD = Array.from({ length: 38 }, (_, i) => {
  const row = i % 3;
  const x = 150 + ((i * 0.618 * 780) % 780);
  const y = 1000 + row * 46 + rand(i, 3) * 14;
  return { x, y, r: 17 - row * 2.2, c: [K.lilac, K.paper, "#9C84FF"][i % 3], d: rand(i, 5) * 0.14 };
});
const CONF = [K.violet, K.lilac, K.marigold, K.paper];

const Scene: React.FC<{ t: number; dot: (t: number) => { x: number; y: number } }> = ({ t, dot }) => {
  const wall = backOut(pr(t, 0.12, 0.5), 1.2);
  const wings = expoOut(pr(t, 0.28, 0.66));
  const counter = backOut(pr(t, 0.38, 0.72), 1.3);
  const sign = backOut(pr(t, 0.52, 0.86), 1.8);
  const flick = t < 0.82 ? 0 : t < 0.86 ? 1 : t < 0.9 ? 0.2 : t < 0.95 ? 1 : t < 0.97 ? 0.4 : 1;
  const b = dot(BURST);
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 40% at 50% 62%, rgba(242,163,58,${0.22 * wall}), transparent 70%)` }} />
      <div style={{ position: "absolute", inset: 0, perspective: 1300, perspectiveOrigin: "540px 500px" }}>
        {/* back wall hinges up from the floor, wings swing open, the counter stands up — a pop-up spread */}
        <div
          style={{
            position: "absolute",
            left: 290,
            top: 440,
            width: 500,
            height: 420,
            borderRadius: 18,
            background: `linear-gradient(160deg, #7B55FF, ${K.violet} 55%, #3C1CB0)`,
            transformOrigin: "50% 100%",
            transform: `rotateX(${(1 - wall) * 88}deg)`,
            boxShadow: "0 40px 80px rgba(0,0,0,0.45)",
          }}
        >
          {Array.from({ length: 6 }).map((_, k) => (
            <div key={k} style={{ position: "absolute", left: 40 + k * 76, top: 150, width: 40, height: 40, borderRadius: 20, background: K.paper, opacity: 0.12 + 0.1 * (k % 2) }} />
          ))}
        </div>
        {[-1, 1].map((s) => (
          <div
            key={s}
            style={{
              position: "absolute",
              left: s < 0 ? 290 - 190 : 790,
              top: 470,
              width: 190,
              height: 390,
              borderRadius: 16,
              background: s < 0 ? "#B8A6FF" : K.lilac,
              transformOrigin: s < 0 ? "100% 50%" : "0% 50%",
              transform: `rotateY(${s * lerp(90, 32, wings)}deg)`,
              opacity: cl(wings * 4),
            }}
          />
        ))}
        <div
          style={{
            position: "absolute",
            left: 320,
            top: 800,
            width: 440,
            height: 130,
            borderRadius: 16,
            background: K.paper,
            transformOrigin: "50% 100%",
            transform: `rotateX(${(1 - counter) * 90}deg)`,
            boxShadow: "0 30px 60px rgba(0,0,0,0.5)",
          }}
        >
          <div style={{ position: "absolute", left: 0, right: 0, top: 18, height: 8, background: K.violet, boxShadow: `0 0 ${24 * flick}px ${K.lilac}` }} />
        </div>
        <div
          style={{
            position: "absolute",
            left: 390,
            top: lerp(-220, 350, sign),
            opacity: t < 0.52 ? 0 : 1,
            width: 300,
            height: 90,
            borderRadius: 45,
            background: K.ink,
            border: "3px solid #3a3350",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: FONT,
            fontWeight: 700,
            fontSize: 44,
            letterSpacing: "0.18em",
            color: flick > 0.5 ? "#F3EEFF" : "#4a4262",
            textShadow: flick > 0.5 ? `0 0 12px ${K.lilac}, 0 0 34px #9C84FF, 0 0 70px ${K.violet}` : "none",
          }}
        >
          OPEN
        </div>
      </div>
      {/* the dot bursts into the crowd */}
      {CROWD.map((p, i) => {
        const g = expoOut(pr(t, BURST + p.d, BURST + p.d + 0.42));
        if (g <= 0) return null;
        const x = lerp(b.x, p.x, g);
        const y = lerp(b.y, p.y, g) - Math.sin(Math.PI * g) * 180;
        const cheer = t > 1.35 ? Math.abs(Math.sin((t - 1.35) * 9 + i)) * -10 : 0;
        return (
          <div key={i} style={{ position: "absolute", left: x - p.r, top: y - p.r + cheer }}>
            <div style={{ width: p.r * 2, height: p.r * 2, borderRadius: p.r, background: p.c }} />
            <div style={{ width: p.r * 2.8, height: p.r * 2.2 * g, marginLeft: -p.r * 0.4, marginTop: 4, borderRadius: `${p.r}px ${p.r}px 4px 4px`, background: p.c, opacity: 0.85 }} />
          </div>
        );
      })}
      {/* phone flashes in the crowd */}
      {Array.from({ length: 9 }).map((_, i) => {
        const at = 1.2 + rand(i, 31) * 0.55;
        const a = Math.exp(-Math.max(0, t - at) / 0.05) * (t >= at ? 1 : 0);
        if (a < 0.02) return null;
        const x = 180 + rand(i, 33) * 720;
        const y = 960 + rand(i, 35) * 90;
        return <div key={i} style={{ position: "absolute", left: x - 30, top: y - 30, width: 60, height: 60, borderRadius: 30, background: `radial-gradient(circle, #ffffff ${a * 40}%, transparent 70%)`, opacity: a }} />;
      })}
      {t > 1.2 &&
        Array.from({ length: 54 }).map((_, i) => {
          const tau = t - 1.2 - rand(i, 41) * 0.08;
          if (tau < 0) return null;
          const ang = -Math.PI / 2 + (rand(i, 43) - 0.5) * 2.2;
          const v = 900 + rand(i, 45) * 900;
          const x = 540 + Math.cos(ang) * v * tau;
          const y = 420 + Math.sin(ang) * v * tau + 0.5 * 2600 * tau * tau;
          return (
            <div
              key={i}
              style={{
                position: "absolute",
                left: x,
                top: y,
                width: 14,
                height: 22,
                background: CONF[i % 4],
                transform: `rotate(${rand(i, 47) * 360 + tau * 700}deg) scaleX(${Math.cos(tau * 14 + i)})`,
                opacity: 1 - expoIn(pr(tau, 0.6, 0.9)),
              }}
            />
          );
        })}
      <AbsoluteFill style={{ background: `rgba(14,11,26,${0.5 * (1 - expoInOut(pr(t, 0, 0.5)))})`, pointerEvents: "none" }} />
    </>
  );
};

export const W03: WorldDef = {
  n: 3,
  bg: K.ink,
  title: ["Brand", "activations"],
  sub: "Pop-ups · launches · crowds, drawn in",
  color: K.paper,
  subColor: K.lilac,
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: 0.62, x: 540, y: 760, r: 26, hop: 220 },
    { t: BURST - 0.1, x: 540, y: 790, r: 34 },
    { t: BURST, x: 540, y: 740, r: 12, hop: 40 },
    { t: 1.6, x: 540, y: 740, r: 0.01 },
    { t: 1.7, x: 540, y: 395, r: 20 },
    { t: 2.0, x: 540, y: 395, r: 22 },
  ],
  landings: [0.62, 1.7],
  dot: (t, b) => (t >= BURST && t < 1.6 ? { ...b, hidden: true } : b),
  Scene,
};
