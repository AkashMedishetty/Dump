import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, EASE, MONO } from "./theme";
import { Title } from "./Title";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const P0 = { x: 150, y: 1040 };
const P1 = { x: 540, y: 690 };
const P2 = { x: 930, y: 1040 };
const bez = (u: number) => ({
  x: (1 - u) ** 2 * P0.x + 2 * (1 - u) * u * P1.x + u * u * P2.x,
  y: (1 - u) ** 2 * P0.y + 2 * (1 - u) * u * P1.y + u * u * P2.y,
});
const ROUTE = `M${P0.x} ${P0.y} Q${P1.x} ${P1.y} ${P2.x} ${P2.y}`;
const LEN = (() => {
  let l = 0;
  for (let k = 1; k <= 60; k++) {
    const a = bez((k - 1) / 60);
    const b = bez(k / 60);
    l += Math.hypot(b.x - a.x, b.y - a.y);
  }
  return l;
})();
const PLANE = "M26 0 L6 -4 L-6 -22 L-13 -22 L-5 -4 L-18 -4 L-24 -12 L-29 -12 L-25 0 L-29 12 L-24 12 L-18 4 L-5 4 L-13 22 L-6 22 L6 4 Z";

// CUE 08 — MICE lands letter by letter; as each line of the sheet is called (Meetings,
// Incentives, Conferences, Exhibitions) its initial flashes violet. A group flight draws
// HYD → PNQ, the route PurpleHat flew for MBSE Summit 2025 in Pune.
export const Cue08: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const u = interpolate(f, [6, 40], [0, 1], { easing: EASE.inOut, ...clamp });
  const p = bez(u);
  const d = { x: 2 * (1 - u) * (P1.x - P0.x) + 2 * u * (P2.x - P1.x), y: 2 * (1 - u) * (P1.y - P0.y) + 2 * u * (P2.y - P1.y) };
  const ang = (Math.atan2(d.y, d.x) * 180) / Math.PI;
  const ping = interpolate(f, [40, 54], [0, 1], { easing: EASE.out, ...clamp });
  const route = interpolate(f, [2, 8], [0, 1], clamp);
  const code = { fontFamily: MONO, fontWeight: 700, fontSize: 46, letterSpacing: "0.12em", fill: C.ink } as const;
  const city = { fontFamily: MONO, fontSize: 20, letterSpacing: "0.16em", fill: C.inkSoft } as const;
  return (
    <>
      <Title
        lines={["MICE"]}
        size={360}
        top={382}
        color={C.ink}
        letter={(_l, i) => {
          const s = spring({ frame: f - i * 2, fps, config: { damping: 12, stiffness: 260, mass: 0.6 } });
          const at = 16 + i * 7.5;
          return {
            transform: `translateY(${interpolate(s, [0, 1], [-240, 0])}px)`,
            opacity: Math.min(1, s * 2),
            color: f >= at + 1 && f < at + 8 ? C.violet : C.ink,
          };
        }}
      />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <path d={ROUTE} stroke={C.ink} strokeOpacity={0.28 * route} strokeWidth={3} strokeDasharray="10 12" fill="none" />
        <path d={ROUTE} stroke={C.ink} strokeWidth={4} fill="none" strokeDasharray={LEN} strokeDashoffset={LEN * (1 - u)} />
        {[P0, P2].map((q, k) => (
          <circle key={k} cx={q.x} cy={q.y} r={11} fill={k === 1 && u < 1 ? C.paper : C.ink} stroke={C.ink} strokeWidth={4} opacity={route} />
        ))}
        {ping > 0 && ping < 1 && <circle cx={P2.x} cy={P2.y} r={12 + 70 * ping} stroke={C.violet} strokeWidth={5 * (1 - ping)} fill="none" />}
        {u > 0 && u < 1 && <path d={PLANE} transform={`translate(${p.x} ${p.y}) rotate(${ang}) scale(1.7)`} fill={C.violet} />}
        <g opacity={route}>
          <text x={P0.x - 22} y={P0.y + 72} style={code}>HYD</text>
          <text x={P0.x - 22} y={P0.y + 104} style={city}>HYDERABAD</text>
          <text x={P2.x + 22} y={P2.y + 72} textAnchor="end" style={code}>PNQ</text>
          <text x={P2.x + 22} y={P2.y + 104} textAnchor="end" style={city}>PUNE</text>
        </g>
      </svg>
    </>
  );
};
