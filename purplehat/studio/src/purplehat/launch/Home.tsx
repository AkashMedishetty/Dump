import React from "react";
import { AbsoluteFill } from "remotion";
import { Glyph, lockup } from "./Lockup";
import { FONT, H, K, W, cl, expoInOut, expoOut, lerp, mixHex, pr, pulse, quartInOut, sineInOut } from "./theme";

// Port of TEMP-SCRAP/purplehat-intro/v6/scene.html (vertical). v6 time runs from 1.2 (tiles already split)
// at 1.25x, and the mark scales in out of the dot. The lilac petal is lilac from the start: it IS the dot.
const TV0 = 1.2;
const SPEED = 1.25;
const A = 190;
const GAP = 12;
const MX = W / 2;
const MY = H / 2;
const TILES = [
  { sx: -1, sy: -1, outer: 0, inner: 2 },
  { sx: 1, sy: -1, outer: 1, inner: 3 },
  { sx: 1, sy: 1, outer: 2, inner: 0 },
  { sx: -1, sy: 1, outer: 3, inner: 1 },
];
const ACCENT = 1;
const TA = 3.95;
const TB = 4.85;

const tilePath = (x: number, y: number, s: number, r: number[]) => {
  const [tl, tr, br, bl] = r.map((v) => Math.max(0, Math.min(s, v)));
  return `M ${x + tl} ${y} L ${x + s - tr} ${y} A ${tr} ${tr} 0 0 1 ${x + s} ${y + tr} L ${x + s} ${y + s - br} A ${br} ${br} 0 0 1 ${x + s - br} ${y + s} L ${x + bl} ${y + s} A ${bl} ${bl} 0 0 1 ${x} ${y + s - bl} L ${x} ${y + tl} A ${tl} ${tl} 0 0 1 ${x + tl} ${y} Z`;
};
const circle = (cx: number, cy: number, r: number) => `M ${cx - r} ${cy} A ${r} ${r} 0 1 1 ${cx + r} ${cy} A ${r} ${r} 0 1 1 ${cx - r} ${cy} Z`;

export const Home: React.FC<{ t: number }> = ({ t: lt }) => {
  const L = lockup();
  const t = TV0 + lt * SPEED;
  const startX = L.xP - 0.35 * L.FS;
  const endX = L.dotX;
  const travel = (s: number) => lerp(startX, endX, quartInOut(pr(s, TA, TB)));
  const appear = expoOut(pr(lt, 0, 0.45));
  const gap = GAP * expoInOut(pr(t, 0.8, 1.4));
  const rot = 45 * expoInOut(pr(t, 1.85, 2.65));
  const breathe = 1 + 0.025 * sineInOut(pr(t, 2.65, 3.1)) - 0.025 * sineInOut(pr(t, 3.1, 3.3));
  const petal = [A / 2 + GAP / 2, -A / 2 - GAP / 2];
  const ang = Math.PI / 4;
  const pcx = MX + petal[0] * Math.cos(ang) - petal[1] * Math.sin(ang);
  const pcy = MY + petal[0] * Math.sin(ang) + petal[1] * Math.cos(ang);
  const m1 = expoInOut(pr(t, 3.2, 3.75));
  const m2 = expoInOut(pr(t, 3.6, 4.05));
  let dx = lerp(lerp(pcx, MX, m1), startX, m2);
  let dy = lerp(lerp(pcy, MY, m1), L.lineY, m2);
  let dr = lerp(A * 0.5, L.dotR, m1);
  if (t >= TA) {
    dx = travel(t);
    dy = L.lineY;
  }
  const hop = expoInOut(pr(t, TB, TB + 0.35));
  if (t >= TB) {
    dx = endX;
    dy = lerp(L.lineY, L.dotY, hop) - 26 * Math.sin(Math.PI * hop);
  }
  dr *= 1 + 0.45 * pulse(t - (TB + 0.35));
  const retract = expoInOut(pr(t, TB + 0.25, TB + 0.95));
  const lx0 = lerp(startX, endX, retract);
  const lx1 = t < TB ? dx : endX;
  const samples = Array.from({ length: 300 }, (_, i) => TA + ((TB - TA) * i) / 299);
  const info = expoOut(pr(lt, 3.1, 3.8));
  return (
    <AbsoluteFill style={{ background: K.violet }}>
      <svg width={W} height={H}>
        <defs>
          <clipPath id="phl-home-w" clipPathUnits="userSpaceOnUse">
            <rect x={0} y={L.base - L.FS * 1.2} width={W} height={L.lineY - (L.base - L.FS * 1.2)} />
          </clipPath>
        </defs>
        <g transform={`translate(${MX} ${MY}) rotate(${rot - 45 * (1 - appear)}) scale(${appear * breathe})`}>
          {TILES.map((tile, i) => {
            const r = [0, 0, 0, 0];
            r[tile.outer] = A * expoInOut(pr(t, 1.2 + i * 0.05, 1.8 + i * 0.05));
            r[tile.inner] = A * expoInOut(pr(t, 1.9 + i * 0.04, 2.6 + i * 0.04));
            const ov = 1.5 * (1 - cl(gap / 2));
            const x = tile.sx < 0 ? -A - gap / 2 + ov : gap / 2 - ov;
            const y = tile.sy < 0 ? -A - gap / 2 + ov : gap / 2 - ov;
            if (i === ACCENT) {
              const round = expoInOut(pr(t, 2.95, 3.3));
              return t < 3.3 ? <path key={i} d={tilePath(x, y, A, r.map((v) => lerp(v, A / 2, round)))} fill={K.lilac} /> : null;
            }
            const s = 1 - expoInOut(pr(t, 3.05 + i * 0.04, 3.55 + i * 0.04));
            return s > 0.001 ? <path key={i} d={tilePath(x * s, y * s, A * s, r.map((v) => v * s))} fill={mixHex(K.paper, K.paper, 0)} /> : null;
          })}
        </g>
        {t >= TA && retract < 1 && <rect x={lx0} y={L.lineY - 1} width={Math.max(0, lx1 - lx0)} height={2} fill={K.paper} />}
        <g clipPath="url(#phl-home-w)">
          {L.glyphs.map((g, i) => {
            const hit = samples.find((s) => travel(s) >= g.x + L.FS * 0.1);
            const st = (hit ?? TB) - 0.04;
            const r = expoOut(pr(t, st, st + 0.9));
            return <Glyph key={i} ch={g.ch} x={g.x} y={L.base} size={L.FS} weight={g.weight} color={g.color} tf={`translate(0 ${(1 - r) * L.FS * 1.35})`} />;
          })}
        </g>
        {t >= 3.3 && <path d={circle(dx, dy, Math.max(0, dr))} fill={K.lilac} />}
        <text x={W / 2} y={H - 120 + 32 * (1 - info)} textAnchor="middle" fontFamily={FONT} fontSize={19} fontWeight={500} fill={K.paper} fillOpacity={0.78 * info} style={{ letterSpacing: "0.07em" }}>
          purplehatevents.in · +91 94913 35814
        </text>
      </svg>
    </AbsoluteFill>
  );
};
