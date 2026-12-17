/**
 * The session chair's cue cards. Five cards slap onto the pile one per hit, each bigger, heavier and more tilted
 * than the last: polite tint -> violet -> filled violet -> scrawl -> "LUNCH IS GETTING COLD" with a bowl whose steam
 * dwindles as the speaker carries on.
 */
import React from "react";
import { C, FONT_STACK } from "../../../phe/tokens";
import { clamp01, keys, prog } from "../../../phe/motion";
import { measure } from "../../../phe/Type";
import TL from "./timeline.json";

export interface CardDef {
  lines: string[];
  sub?: string;
  w: number;
  h: number;
  rot: number;
  dx: number;
  dy: number;
  fill: string;
  ink: string;
  weight: number;
  size: number;
  cue: string;
  scrawl?: boolean;
  steam?: boolean;
  /** text block vertical offset inside the card */
  ty?: number;
}

/** world centre of the pile */
export const PILE = { x: 540, y: 960 };

export const CARDS: CardDef[] = [
  { lines: ["2 MIN"], sub: "whenever you're ready", w: 700, h: 450, rot: -3, dx: -10, dy: 10, fill: C.white, ink: C.violet400, weight: 500, size: 200, cue: "CUE 01" },
  { lines: ["WRAP UP"], w: 800, h: 470, rot: 4, dx: 14, dy: -24, fill: C.white, ink: C.violet, weight: 700, size: 176, cue: "CUE 02" },
  { lines: ["PLEASE"], w: 840, h: 520, rot: -5.5, dx: -12, dy: 16, fill: C.violet, ink: C.warm, weight: 800, size: 210, cue: "CUE 03" },
  { lines: ["WE ARE", "BEGGING"], w: 800, h: 660, rot: 6, dx: -6, dy: -6, fill: C.white, ink: C.violet, weight: 900, size: 170, cue: "CUE 04", scrawl: true },
  { lines: ["LUNCH IS", "GETTING", "COLD"], w: 800, h: 1000, rot: -2.5, dx: 0, dy: 30, fill: C.violet, ink: C.warm, weight: 1000, size: 156, cue: "CUE 05", steam: true, ty: 150 },
];

/** fits the card's longest line into the card width */
export function cardSize(d: CardDef) {
  let s = d.size;
  const sp = (z: number) => ({ size: z, lh: z, weight: d.weight, tracking: -0.03 });
  while (s > 60 && Math.max(...d.lines.map((l) => measure(l, sp(s)))) > d.w - 110) s -= 2;
  return s;
}

/** per-card slap pose at frame f: offset, rotation and scale about the card centre */
export function slapPose(f: number, at: number, i: number) {
  const fromY = 1500, fromR = i % 2 ? 16 : -16;
  const y = keys(f, [[at - 6, fromY], [at, -24, "drop"], [at + 3, 10, "arrive"], [at + 8, 0, "pulse"]]);
  const r = keys(f, [[at - 6, fromR], [at, -fromR * 0.08, "drop"], [at + 6, 0, "arrive"]]);
  const s = keys(f, [[at - 6, 1.12], [at, 0.97, "drop"], [at + 3, 1.015, "arrive"], [at + 8, 1, "pulse"]]);
  const vy = Math.abs(y - keys(f - 1, [[at - 6, fromY], [at, -24, "drop"], [at + 3, 10, "arrive"], [at + 8, 0, "pulse"]]));
  return { y, r, s, vy };
}

const Steam: React.FC<{ cx: number; top: number; f: number; at: number; color: string }> = ({ cx, top, f, at, color }) => {
  // three wisps, each a wavy centre line drawn upward and scrolling; their length shrinks as the food cools
  const cool = clamp01((f - at - 16) / (TL.ramp[1] - 8 - at - 16));
  const wisps = [-58, 0, 58];
  return (
    <g>
      {wisps.map((ox, i) => {
        const grow = prog(f, at + 2 + i * 3, 12, "arrive");
        const len = (150 - 20 * Math.abs(i - 1)) * grow * (1 - cool) ** 1.3;
        if (len < 4) return null;
        const ph = (f - at) * 0.22 + i * 1.9;
        const pts: string[] = [];
        for (let k = 0; k <= 24; k++) {
          const u = k / 24;
          const yy = top - u * len;
          const xx = cx + ox + Math.sin(ph + u * 6.5) * 16 * (0.4 + u);
          pts.push(`${k ? "L" : "M"} ${xx.toFixed(1)} ${yy.toFixed(1)}`);
        }
        return <path key={i} d={pts.join(" ")} fill="none" stroke={color} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" />;
      })}
    </g>
  );
};

const SKIN = { skin: "#B97F58", dark: "#9E6847", nail: "#E5C2A6" };
/** the session chair's thumb, gripping the bottom edge of the card (card-local coords) */
export const Hand: React.FC<{ d: CardDef; drop: number }> = ({ d, drop }) => (
  <g transform={`translate(${-d.w / 2 + 112} ${d.h / 2 + 14 + drop}) rotate(18)`}>
    <path d="M -74 -10 C -74 -78 -40 -112 0 -112 C 40 -112 74 -78 74 -10 L 96 700 L -96 700 Z" fill={SKIN.skin} />
    <path d="M -50 -34 C -50 -78 -28 -96 0 -96 C 28 -96 50 -78 50 -34 L 48 56 C 30 66 -30 66 -48 56 Z" fill={SKIN.nail} />
    <path d="M -46 60 C -20 70 20 70 46 60" fill="none" stroke={SKIN.dark} strokeWidth={5} strokeLinecap="round" />
    <path d="M -60 210 C -30 222 30 222 60 210" fill="none" stroke={SKIN.dark} strokeWidth={5} strokeLinecap="round" />
  </g>
);

/** a bowl: flat half-disc with a rim, food mound */
const Bowl: React.FC<{ cx: number; y: number; color: string; bg: string }> = ({ cx, y, color, bg }) => (
  <g>
    <path d={`M ${cx - 118} ${y} A 118 104 0 0 0 ${cx + 118} ${y} Z`} fill={color} />
    <rect x={cx - 132} y={y - 12} width={264} height={20} rx={10} fill={color} />
    <rect x={cx - 50} y={y + 92} width={100} height={18} rx={9} fill={color} />
    <path d={`M ${cx - 92} ${y + 34} Q ${cx} ${y + 60} ${cx + 92} ${y + 34}`} fill="none" stroke={bg} strokeWidth={8} strokeLinecap="round" />
  </g>
);

export const Card: React.FC<{ d: CardDef; i: number; f: number; at: number }> = ({ d, i, f, at }) => {
  const size = cardSize(d);
  const lh = Math.round(size * 0.98);
  const blockH = (d.lines.length - 1) * lh + 0.72 * size;
  const ty = d.ty ?? 0;
  const firstBase = -blockH / 2 + 0.72 * size + ty + (d.sub ? -26 : 0);
  const shake = d.scrawl ? 1 : 0;
  return (
    <g>
      {/* flat offset shadow (a solid shape, no blur) */}
      <rect x={-d.w / 2 + 14} y={-d.h / 2 + 18} width={d.w} height={d.h} rx={22} fill={C.sand} />
      <rect x={-d.w / 2} y={-d.h / 2} width={d.w} height={d.h} rx={22} fill={d.fill} />
      {d.fill === C.white ? <rect x={-d.w / 2} y={-d.h / 2} width={d.w} height={d.h} rx={22} fill="none" stroke={C.violet100} strokeWidth={4} /> : null}
      {/* cue number, top left */}
      <text x={-d.w / 2 + 44} y={-d.h / 2 + 66} fill={d.fill === C.violet ? C.violet200 : C.violet400} fontFamily={FONT_STACK} fontWeight={500} fontSize={26} letterSpacing="0.2em">
        {d.cue}
      </text>
      {d.steam ? (
        <>
          <Bowl cx={0} y={-d.h / 2 + 300} color={d.ink} bg={d.fill} />
          <Steam cx={0} top={-d.h / 2 + 270} f={f} at={at} color={d.ink} />
        </>
      ) : null}
      {d.lines.map((l, k) => {
        const base = firstBase + k * lh;
        if (!d.scrawl)
          return (
            <text key={k} x={0} y={base} textAnchor="middle" fill={d.ink} fontFamily={FONT_STACK} fontWeight={d.weight} fontSize={size} letterSpacing="-0.03em">
              {l}
            </text>
          );
        // scrawl: every letter set on its own, slightly off-angle and trembling
        const sp = { size, lh: size, weight: d.weight, tracking: -0.03 };
        const tw = measure(l, sp);
        let x = -tw / 2;
        return (
          <g key={k}>
            {[...l].map((ch, j) => {
              const cw = measure(ch, sp);
              const seed = Math.sin((k + 1) * 12.9898 + j * 78.233) * 43758.5453;
              const rnd = seed - Math.floor(seed);
              const rot = (rnd - 0.5) * 9 + shake * Math.sin(f * 1.9 + j) * 1.6;
              const dy = (rnd - 0.5) * 14 + shake * Math.sin(f * 2.3 + j * 2) * 2.5;
              const el = (
                <text key={j} x={x + cw / 2} y={base + dy} textAnchor="middle" transform={`rotate(${rot.toFixed(2)} ${x + cw / 2} ${base - size * 0.35})`} fill={d.ink} fontFamily={FONT_STACK} fontWeight={d.weight} fontSize={size}>
                  {ch}
                </text>
              );
              x += cw;
              return el;
            })}
          </g>
        );
      })}
      {d.scrawl ? (
        // two hurried underlines
        <g>
          {[0, 1].map((k) => {
            const p = prog(f, at + 2 + k * 3, 6, "pen");
            const y0 = firstBase + lh + 46 + k * 26;
            const x0 = -300 + k * 40, x1 = 300 - k * 20;
            const len = x1 - x0;
            return p > 0 ? <path key={k} d={`M ${x0} ${y0} Q 0 ${y0 + (k ? -14 : 12)} ${x1} ${y0 - 8}`} fill="none" stroke={C.violet} strokeWidth={12} strokeLinecap="round" strokeDasharray={`${len * 1.05 * p} ${len * 2}`} /> : null;
          })}
        </g>
      ) : null}
      {d.sub ? (
        <text x={0} y={firstBase + 96} textAnchor="middle" fill={d.ink} fontFamily={FONT_STACK} fontWeight={400} fontSize={38}>
          {d.sub}
        </text>
      ) : null}
      {i === 0 ? null : null}
    </g>
  );
};
