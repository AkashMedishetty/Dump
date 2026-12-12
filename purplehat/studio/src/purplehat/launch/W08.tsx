import React from "react";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { FONT, K, SHADOW, backOut, expoOut, lerp, pr, quartInOut } from "./theme";

const G = { x: 540, y: 720, r: 300 };
const N = 700;
const PTS = Array.from({ length: N }, (_, i) => {
  const y = 1 - (2 * (i + 0.5)) / N;
  const r = Math.sqrt(1 - y * y);
  const a = i * Math.PI * (3 - Math.sqrt(5));
  return [Math.cos(a) * r, y, Math.sin(a) * r] as const;
});
const HYD = { x: G.x - 40, y: G.y - 60 };
const PNQ = { x: G.x - 150, y: G.y - 20 };
const FLY = { a: 0.5, b: 1.3 };
// The flight: out from HYD, one sweeping orbit around the globe, down into PNQ.
const orbit = (u: number) => {
  const ang = lerp(-0.4, Math.PI * 2 - 0.1, u);
  const rx = lerp(120, 420, Math.sin(Math.PI * Math.min(1, u * 1.1)));
  const ry = rx * 0.42;
  const x = G.x + Math.cos(ang) * rx - 80 * u;
  const y = G.y - 30 + Math.sin(ang) * ry;
  return { x: lerp(x, PNQ.x, Math.max(0, u - 0.85) / 0.15), y: lerp(y, PNQ.y, Math.max(0, u - 0.85) / 0.15) };
};

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const rot = t * 0.9 + 0.5;
  const tilt = 0.38;
  const grow = expoOut(pr(t, 0.02, 0.5));
  const u = quartInOut(pr(t, FLY.a, FLY.b));
  const trail = Array.from({ length: 40 }, (_, k) => orbit(Math.max(0, u - k * 0.012)));
  const pass = backOut(pr(t, 1.25, 1.62), 1.3);
  const pin = backOut(pr(t, 1.28, 1.5), 2.4);
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 38%, #7B55FF 0%, ${K.violet} 45%, #3C1CB0 100%)` }} />
      <div style={{ position: "absolute", left: G.x - G.r * 1.25, top: G.y - G.r * 1.25, width: G.r * 2.5, height: G.r * 2.5, borderRadius: "50%", background: "radial-gradient(circle, rgba(212,199,255,0.28), transparent 62%)" }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(${G.x} ${G.y}) scale(${grow})`}>
          <circle r={G.r} fill="rgba(20,8,70,0.25)" />
          {PTS.map(([x0, y0, z0], k) => {
            const x1 = x0 * Math.cos(rot) + z0 * Math.sin(rot);
            const z1 = -x0 * Math.sin(rot) + z0 * Math.cos(rot);
            const y2 = y0 * Math.cos(tilt) - z1 * Math.sin(tilt);
            const z2 = y0 * Math.sin(tilt) + z1 * Math.cos(tilt);
            const front = z2 > 0;
            return <circle key={k} cx={x1 * G.r} cy={y2 * G.r} r={front ? 2.2 + 2.2 * z2 : 1.6} fill={K.paper} opacity={front ? 0.35 + 0.65 * z2 : 0.12} />;
          })}
        </g>
        {/* the flight's trail */}
        {u > 0 &&
          trail.slice(1).map((p, k) => <circle key={k} cx={p.x} cy={p.y} r={Math.max(1, 7 - k * 0.16)} fill={K.lilac} opacity={(1 - k / 40) * 0.9} />)}
        <g opacity={expoOut(pr(t, 0.3, 0.5))}>
          <circle cx={HYD.x} cy={HYD.y} r={9} fill={K.paper} />
          <text x={HYD.x + 18} y={HYD.y + 8} fontFamily={FONT} fontWeight={700} fontSize={26} fill={K.paper}>HYD</text>
        </g>
        <g transform={`translate(${PNQ.x} ${PNQ.y}) scale(${pin})`}>
          <circle r={34 * (1 - pr(t, 1.3, 1.8))} fill="none" stroke={K.lilac} strokeWidth={3} opacity={1 - pr(t, 1.3, 1.8)} />
          <circle r={9} fill={K.lilac} />
          <text x={-18} y={8} textAnchor="end" fontFamily={FONT} fontWeight={700} fontSize={26} fill={K.paper}>PNQ</text>
        </g>
      </svg>
      <div
        style={{
          position: "absolute",
          left: 180,
          top: 930,
          width: 720,
          height: 170,
          borderRadius: 26,
          background: K.paper,
          boxShadow: SHADOW,
          transform: `translateY(${(1 - pass) * 500}px) rotate(${(1 - pass) * 8 - 2}deg)`,
          display: "flex",
          alignItems: "center",
          overflow: "hidden",
        }}
      >
        <div style={{ paddingLeft: 36, flex: 1 }}>
          <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 52, color: K.ink, letterSpacing: "0.02em" }}>
            HYD <span style={{ color: K.violet }}>→</span> PNQ
          </div>
          <div style={{ fontFamily: FONT, fontWeight: 600, fontSize: 20, letterSpacing: "0.12em", color: "#7A7390", marginTop: 6 }}>MBSE SUMMIT 2025 · GROUP TRAVEL</div>
        </div>
        <div style={{ width: 2, alignSelf: "stretch", margin: "18px 0", backgroundImage: `linear-gradient(${K.ink} 50%, transparent 50%)`, backgroundSize: "2px 12px", opacity: 0.35 }} />
        <div style={{ width: 150, height: "100%", display: "flex", gap: 3, alignItems: "center", justifyContent: "center" }}>
          {Array.from({ length: 22 }).map((_, k) => (
            <div key={k} style={{ width: k % 3 ? 2 : 4, height: 96, background: K.ink }} />
          ))}
        </div>
      </div>
    </>
  );
};

export const W08: WorldDef = {
  n: 8,
  bg: K.violet,
  title: ["MICE"],
  titleSize: 128,
  sub: "Meetings · incentives · conferences · exhibitions",
  color: K.paper,
  subColor: K.lilac,
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: FLY.a, x: orbit(0).x, y: orbit(0).y, r: 16, hop: 160 },
    { t: FLY.b, x: PNQ.x, y: PNQ.y, r: 14 },
    { t: 1.85, x: 780, y: 1015, r: 22, hop: 240 },
    { t: 2.0, x: 780, y: 1015, r: 22 },
  ],
  landings: [FLY.a, FLY.b, 1.85],
  dot: (t, b) => {
    if (t < FLY.a || t > FLY.b) return b;
    const p = orbit(quartInOut(pr(t, FLY.a, FLY.b)));
    return { ...b, x: p.x, y: p.y, r: 16, glow: 0.8 };
  },
  Scene,
};
