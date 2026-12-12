import React from "react";
import { AbsoluteFill } from "remotion";
import { Dot, along, Key } from "./Dot";
import { Glyph, hookLine, lockup } from "./Lockup";
import { FONT, H, K, W, cl, expoIn, expoOut, pr, pulse, rand } from "./theme";

// Words knocked off, right to left, each on an eighth note: Events · Hat · rple · Pu.
const GROUPS = [
  { from: 9, to: 15, at: 1.0, on: 12 },
  { from: 6, to: 9, at: 1.25, on: 7 },
  { from: 2, to: 6, at: 1.5, on: 3 },
  { from: 0, to: 2, at: 1.75, on: 0 },
];
export const HOOK_LANDINGS = [1.0, 1.25, 1.5, 1.75, 2.15, 2.85];

export const hookKeys = (): Key[] => {
  const L = lockup();
  const HL = hookLine();
  const cx = (i: number) => (L.glyphs[i].x + (L.glyphs[i + 1]?.x ?? L.glyphs[i].x + 0.5 * L.FS)) / 2;
  const top = (r: number) => L.base - L.cap - r;
  return [
    { t: 0, x: L.dotX, y: L.dotY, r: L.dotR },
    { t: 0.5, x: L.dotX, y: L.dotY, r: L.dotR },
    { t: 0.74, x: L.dotX, y: L.dotY, r: L.dotR * 1.9 },
    { t: 1.0, x: cx(12), y: top(15), r: 15, hop: 280 },
    { t: 1.25, x: cx(7), y: top(16), r: 16, hop: 210 },
    { t: 1.5, x: cx(3), y: top(17), r: 17, hop: 210 },
    { t: 1.75, x: cx(0), y: top(18), r: 18, hop: 190 },
    { t: 2.15, x: 540, y: 1250, r: 24, hop: 560 },
    { t: 2.55, x: 540, y: 1250, r: 24 },
    { t: 2.85, x: HL.periodX, y: HL.periodY, r: HL.r, hop: 190 },
  ];
};
export const hookEnd = () => {
  const HL = hookLine();
  return { x: HL.periodX, y: HL.periodY, r: HL.r };
};

export const Hook: React.FC<{ t: number }> = ({ t }) => {
  const L = lockup();
  const HL = hookLine();
  const keys = hookKeys();
  const blink = 1 + 0.7 * pulse(t - 0.25) + 0.7 * pulse(t - 0.5);
  const at = (tt: number) => {
    const s = along(keys, tt);
    return { ...s, r: s.r * (tt < 0.6 ? blink : 1), glow: tt > 0.7 ? 0.6 : 0.3 };
  };
  const infoOut = expoIn(pr(t, 0.95, 1.35));
  const push = 1 + 0.03 * cl(t / 2);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 60% at 50% 46%, #6A3FF0 0%, ${K.violet} 48%, #4A22CF 100%)` }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, transform: `scale(${push})` }}>
        {L.glyphs.map((g, i) => {
          const grp = GROUPS.find((q) => i >= q.from && i < q.to)!;
          const tau = t - (grp.at + Math.abs(i - grp.on) * 0.018);
          if (tau > 1.2) return null;
          const k = tau > 0 ? tau : 0;
          const vy = -(380 + rand(i, 3) * 420);
          const y = vy * k + 0.5 * 5600 * k * k;
          const x = (rand(i, 5) - 0.5) * 620 * k + (i - grp.on) * 90 * k;
          const rot = (rand(i, 7) - 0.5) * 900 * k;
          const squash = tau > -0.04 && tau < 0.05 ? 0.9 : 1;
          return (
            <Glyph
              key={i}
              ch={g.ch}
              x={g.x}
              y={L.base}
              size={L.FS}
              weight={g.weight}
              color={g.color}
              tf={`translate(${x} ${y}) rotate(${rot}) scale(1 ${squash})`}
            />
          );
        })}
        <text
          x={W / 2}
          y={H - 120 + 60 * infoOut}
          textAnchor="middle"
          fontFamily={FONT}
          fontSize={19}
          fontWeight={500}
          fill={K.paper}
          fillOpacity={0.78 * (1 - infoOut)}
          style={{ letterSpacing: "0.07em" }}
        >
          purplehatevents.in · +91 94913 35814
        </text>
        <defs>
          {HL.lines.map((ln, li) => (
            <clipPath key={li} id={`phl-hook-${li}`} clipPathUnits="userSpaceOnUse">
              <rect x={0} y={ln.base - HL.size * 1.05} width={W} height={HL.size * 1.3} />
            </clipPath>
          ))}
        </defs>
        {HL.lines.map((ln, li) => (
          <g key={li} clipPath={`url(#phl-hook-${li})`}>
            {[...ln.text].map((ch, ci) => {
              const s0 = 2.02 + (li * 10 + ci) * 0.026;
              const r = expoOut(pr(t, s0, s0 + 0.8));
              return (
                <Glyph
                  key={ci}
                  ch={ch}
                  x={ln.x + ln.xs[ci]}
                  y={ln.base}
                  size={HL.size}
                  weight={700}
                  color={K.paper}
                  tf={`translate(0 ${(1 - r) * HL.size * 1.35})`}
                />
              );
            })}
          </g>
        ))}
      </svg>
      <Dot at={at} t={t} landings={HOOK_LANDINGS} />
    </AbsoluteFill>
  );
};
