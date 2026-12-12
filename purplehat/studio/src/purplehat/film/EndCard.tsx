import React from "react";
import { AbsoluteFill } from "remotion";
import { Home } from "../launch/Home";
import { H, K, W, expoInOut, expoOut, pr } from "../launch/theme";

// The v6 lockup (Home), then the mark itself blooms back above the wordmark and holds: the film ends on the logo.
const A = 100;
const GAP = 14;
const CY = H / 2 - 330;

/** A tile with rounded corners [tl, tr, br, bl] (same maths as the v6 scene). */
const tilePath = (x: number, y: number, s: number, r: number[]) => {
  const [tl, tr, br, bl] = r;
  return `M ${x + tl} ${y} L ${x + s - tr} ${y} A ${tr} ${tr} 0 0 1 ${x + s} ${y + tr} L ${x + s} ${y + s - br} A ${br} ${br} 0 0 1 ${x + s - br} ${y + s} L ${x + bl} ${y + s} A ${bl} ${bl} 0 0 1 ${x} ${y + s - bl} L ${x} ${y + tl} A ${tl} ${tl} 0 0 1 ${x + tl} ${y} Z`;
};
// four petals: each tile rounded fully on its outer and inner corners; tile 1 is the lilac accent
const TILES = [
  { sx: -1, sy: -1, r: [A, 0, A, 0] },
  { sx: 1, sy: -1, r: [0, A, 0, A] },
  { sx: 1, sy: 1, r: [A, 0, A, 0] },
  { sx: -1, sy: 1, r: [0, A, 0, A] },
];

export const EndCard: React.FC<{ t: number }> = ({ t }) => {
  const breathe = 1 + 0.012 * Math.sin(Math.max(0, t - 4.2) * 1.6);
  return (
    <AbsoluteFill>
      <Home t={t} />
      <AbsoluteFill style={{ pointerEvents: "none" }}>
        <svg width={W} height={H}>
          <g transform={`translate(${W / 2} ${CY})`}>
            {TILES.map((tile, i) => {
              const p = expoOut(pr(t, 3.3 + i * 0.07, 4.2 + i * 0.07));
              const rot = 45 * expoInOut(pr(t, 3.3, 4.3));
              const gap = GAP * (0.4 + 0.6 * p);
              const x = tile.sx < 0 ? -A - gap / 2 : gap / 2;
              const y = tile.sy < 0 ? -A - gap / 2 : gap / 2;
              return (
                <g key={i} transform={`rotate(${rot}) scale(${p * breathe})`} opacity={Math.min(1, p * 1.4)}>
                  <path d={tilePath(x, y, A, tile.r)} fill={i === 1 ? K.lilac : K.paper} />
                </g>
              );
            })}
          </g>
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
