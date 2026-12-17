/**
 * The hall, drawn flat in world space (see world.ts): the stage with its screen, lectern and moderator, and rows of
 * delegates seen from behind (each one the brand's people shape: a circle over a capsule). Everything is PhE palette:
 * Warm White ground, violet tints for the crowd, solid Violet for the two people the story is about.
 */
import React from "react";
import { C, FONT_STACK } from "../../../phe/tokens";
import { clamp01, springAt } from "../../../phe/motion";
import {
  COLS, FPS, HANDS, LECTERN, MOD, PLATE, ROWS, SPK, STAGE, T, rowK, seatX, seatY, spkHeadY, spkR, spkX,
} from "./world";

const hash = (a: number, b: number) => {
  let h = (a * 374761393 + b * 668265263) >>> 0;
  h = ((h ^ (h >>> 13)) * 1274126177) >>> 0;
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
};
const HEADS = [C.violet200, C.violet200, C.violet200, "#D6CDEE", C.sand];
const BODIES = [C.violet100, C.violet100, "#DED7F1", C.sand];

/** one seated delegate seen from behind: head over shoulders */
const Person: React.FC<{ x: number; y: number; k: number; head: string; body: string; dy?: number }> = ({ x, y, k, head, body, dy = 0 }) => (
  <g transform={`translate(${x} ${y + dy})`}>
    <rect x={-52 * k} y={24 * k} width={104 * k} height={96 * k} rx={40 * k} fill={body} />
    <circle cx={0} cy={0} r={34 * k} fill={head} />
  </g>
);

/** a raised hand with a question bubble; `p` pops it in (0..1+), `low` lowers it again */
const Hand: React.FC<{ x: number; y: number; k: number; p: number; side: number }> = ({ x, y, k, p, side }) => {
  if (p <= 0.001) return null;
  const sx = x + side * 36 * k, sy = y + 44 * k;
  const hx = x + side * 58 * k, hy = y - (10 + 84 * Math.min(1.15, p)) * k;
  return (
    <g>
      <line x1={sx} y1={sy} x2={hx} y2={hy} stroke={C.violet400} strokeWidth={20 * k} strokeLinecap="round" />
      <g transform={`translate(${hx} ${hy - 30 * k}) scale(${p * k}) rotate(${side * 8})`}>
        <circle cx={0} cy={0} r={38} fill={C.violet} />
        <text x={0} y={17} textAnchor="middle" fontFamily={FONT_STACK} fontWeight={600} fontSize={50} fill={C.warm}>?</text>
      </g>
    </g>
  );
};

export const Stage: React.FC<{ f: number; ask: boolean; modNod: number }> = ({ f, ask, modNod }) => {
  const L = LECTERN;
  return (
    <g>
      {/* side banners and the screen */}
      <rect x={-330} y={230} width={180} height={560} rx={90} fill={C.violet100} />
      <rect x={1230} y={230} width={180} height={560} rx={90} fill={C.violet100} />
      <rect x={-700} y={230} width={180} height={560} rx={90} fill={C.violet100} />
      <rect x={1600} y={230} width={180} height={560} rx={90} fill={C.violet100} />
      <rect x={PLATE.x - 14} y={PLATE.y - 14} width={PLATE.w + 28} height={PLATE.h + 28} rx={22} fill={C.violet200} />
      <rect x={PLATE.x} y={PLATE.y} width={PLATE.w} height={PLATE.h} rx={10} fill={C.white} />
      {ask ? (
        <g>
          <text x={120} y={400} fontFamily={FONT_STACK} fontWeight={500} fontSize={130} letterSpacing="-0.045em" fill={C.violet}>Any</text>
          <text x={120} y={556} fontFamily={FONT_STACK} fontWeight={500} fontSize={130} letterSpacing="-0.045em" fill={C.violet}>questions?</text>
        </g>
      ) : null}
      {/* stage floor + lip */}
      <rect x={-1400} y={STAGE.floorY} width={3900} height={STAGE.lipY - STAGE.floorY} fill={C.sand} />
      <line x1={-1400} x2={2500} y1={STAGE.lipY} y2={STAGE.lipY} stroke={C.violet} strokeWidth={6} />
      {/* moderator behind the lectern */}
      <g transform={`translate(0 ${modNod})`}>
        <rect x={MOD.x - 70} y={MOD.headY + 40} width={140} height={260} rx={64} fill={C.violet400} />
        <circle cx={MOD.x} cy={MOD.headY} r={MOD.r} fill={C.violet} />
      </g>
      {/* gooseneck mic */}
      <path d={`M ${L.x + 30} ${L.y + 6} C ${L.x + 20} ${L.y - 40}, ${L.x + 10} ${L.y - 70}, ${L.x + 36} ${L.y - 104}`} fill="none" stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
      <rect x={L.x + 22} y={L.y - 132} width={30} height={46} rx={15} fill={C.ink} transform={`rotate(30 ${L.x + 37} ${L.y - 109})`} />
      <path d={`M ${L.x} ${L.y} L ${L.x + L.w} ${L.y} L ${L.x + L.w - 14} ${L.y + L.h} L ${L.x + 14} ${L.y + L.h} Z`} fill={C.violet} />
      <rect x={L.x - 8} y={L.y - 8} width={L.w + 16} height={22} rx={8} fill={C.violet} />
      {/* a hint of PhE: one capsule on the lectern front */}
      <rect x={L.x + 40} y={L.y + 100} width={70} height={30} rx={15} fill="none" stroke={C.warm} strokeWidth={5} />
    </g>
  );
};

/** rows of delegates; the speaker stands in row 2 with a handheld mic */
export const Crowd: React.FC<{ f: number; handsOn: boolean; bob: number; spkTalk: number; minRow?: number; maxRow?: number }> = ({ f, handsOn, bob, spkTalk, minRow = 0, maxRow = ROWS }) => {
  const out: React.ReactNode[] = [];
  const handSet = new Map(HANDS.map(([r, c], i) => [`${r}_${c}`, i]));
  for (let r = minRow; r < Math.min(ROWS, maxRow); r++) {
    const k = rowK(r), y = seatY(r);
    for (let c = 0; c < COLS; c++) {
      if (r === SPK.r && c === SPK.c) continue;
      const x = seatX(r, c) + (hash(r, c) - 0.5) * 18;
      const h = hash(c, r + 7);
      const ph = hash(r + 3, c + 11);
      const nod = bob * Math.sin(Math.PI * clamp01((f - T.ding - ph * 8) / 8)) * 10 * k;
      out.push(<Person key={`${r}_${c}`} x={x} y={y} k={k} head={HEADS[Math.floor(h * HEADS.length)]} body={BODIES[Math.floor(ph * BODIES.length)]} dy={-nod} />);
      const hi = handSet.get(`${r}_${c}`);
      if (hi !== undefined && handsOn) {
        const at = T.hands[hi];
        const p = springAt(f, FPS, at - 3, { damping: 10, mass: 0.6, stiffness: 220 });
        out.push(<Hand key={`h${r}_${c}`} x={x} y={y} k={k} p={p} side={hi % 2 ? 1 : -1} />);
      }
    }
    if (r === SPK.r) out.push(<Speaker key="spk" f={f} talk={spkTalk} />);
  }
  return <g>{out}</g>;
};

/** the delegate with the comment: standing, mic up, a little sway while talking */
export const Speaker: React.FC<{ f: number; talk: number }> = ({ f, talk }) => {
  const k = rowK(SPK.r) * 1.06;
  const sway = talk * Math.sin(f / 4.5) * 4;
  const x = spkX, y = spkHeadY;
  return (
    <g transform={`rotate(${sway * 0.6} ${x} ${y + 200})`}>
      <rect x={x - 58 * k} y={y + 30 * k} width={116 * k} height={210 * k} rx={50 * k} fill={C.violet400} />
      {/* arm + mic */}
      <line x1={x + 40 * k} y1={y + 70 * k} x2={x + 66 * k} y2={y + 8 * k} stroke={C.violet400} strokeWidth={26 * k} strokeLinecap="round" />
      <rect x={x + 52 * k} y={y - 40 * k} width={22 * k} height={58 * k} rx={11 * k} fill={C.ink} transform={`rotate(-18 ${x + 63 * k} ${y - 11 * k})`} />
      <circle cx={x} cy={y} r={spkR} fill={C.violet} />
    </g>
  );
};

/** the full hall at frame f (world space) */
export const Hall: React.FC<{ f: number; ask: boolean; handsOn: boolean; bob?: number; modNod?: number; spkTalk?: number }> = ({ f, ask, handsOn, bob = 0, modNod = 0, spkTalk = 1 }) => (
  <g>
    <rect x={-3000} y={-3000} width={8000} height={9000} fill={C.warm} />
    <Stage f={f} ask={ask} modNod={modNod} />
    <Crowd f={f} handsOn={handsOn} bob={bob} spkTalk={spkTalk} />
  </g>
);

