/**
 * The programme board: a split-flap departures board, but for a conference afternoon. Every tile that changes flips
 * through a few glyphs (a clack per flip, scheduled by flipSchedule, which score.py mirrors from timeline.json).
 * The LUNCH row never flips: it shivers while the rows around it reshuffle, then gets ringed and pinned.
 */
import React from "react";
import { C, FONT_STACK } from "../../../phe/tokens";
import { clamp01, keys, prog } from "../../../phe/motion";
import TL from "./timeline.json";

const B = TL.board;
export const ROWS = B.before.length;
const strip = (s: string) => s.replace(/\|/g, "");
export const COLS = strip(B.before[0]).length; // 13
const GROUPS = B.before[0].split("|").map((g) => g.length); // [5, 5, 3]

// ------------------------------------------------------------------ geometry (screen px, board at rest)

export const TILE = { w: 60, h: 96, gap: 6, groupGap: 26, char: 68 };
const totalW = COLS * TILE.w + (COLS - GROUPS.length) * TILE.gap + (GROUPS.length - 1) * TILE.groupGap;
export const BOARD = {
  x0: Math.round(540 - totalW / 2),
  rowTop: (r: number) => 668 + r * 128,
  panel: { x: 54, y: 470, w: 972, h: 742, r: 44 },
};
export const tileX = (c: number) => {
  let x = BOARD.x0, k = 0;
  for (let g = 0; g < GROUPS.length; g++) {
    for (let i = 0; i < GROUPS[g]; i++, k++) {
      if (k === c) return x;
      x += TILE.w + (i < GROUPS[g] - 1 ? TILE.gap : 0);
    }
    x += TILE.groupGap;
  }
  return x;
};
export const groupStart = (g: number) => GROUPS.slice(0, g).reduce((a, b) => a + b, 0);

// ------------------------------------------------------------------ flip schedule

const ALPH = "ABCDEFGHKLMNPRSTUVW0123456789";
export interface TileFlips { seq: string[]; at: number[] }
export function flipSchedule(): TileFlips[][] {
  return B.before.map((row, r) => {
    const a = strip(row), b = strip(B.after[r]);
    return [...a].map((ch, c) => {
      if (ch === b[c]) return { seq: [ch], at: [] };
      const cycles = 3 + ((r * 7 + c * 3) % 4);
      const start = B.rowStart[r] + c * B.stagger;
      const seq = [ch];
      for (let k = 1; k < cycles; k++) seq.push(ALPH[(r * 31 + c * 17 + k * 13) % ALPH.length]);
      seq.push(b[c]);
      return { seq, at: Array.from({ length: cycles }, (_, k) => start + k * B.step) };
    });
  });
}
const SCHED = flipSchedule();

// ------------------------------------------------------------------ one tile

const FLIP_DUR = 3;
const TILE_FILL = C.ink;
const FLAP_FILL = "#24164A"; // a flat step lighter than the tile, so the falling flap reads (no gradient)

const Glyph: React.FC<{ ch: string; x: number; y: number; color: string }> = ({ ch, x, y, color }) =>
  ch.trim() ? (
    <text x={x + TILE.w / 2} y={y + TILE.h / 2 + TILE.char * 0.35} textAnchor="middle" fill={color} fontFamily={FONT_STACK} fontWeight={500} fontSize={TILE.char} letterSpacing="-0.01em">
      {ch}
    </text>
  ) : null;

const Tile: React.FC<{ r: number; c: number; f: number; sid: string; jitter: number }> = ({ r, c, f, sid, jitter }) => {
  const x = tileX(c), y = BOARD.rowTop(r);
  const sc = SCHED[r][c];
  // which flip are we in?
  let k = 0;
  while (k < sc.at.length && f >= sc.at[k]) k++;
  // k flips have started; the newest started at sc.at[k-1]
  const cur = sc.seq[k];
  const prev = sc.seq[Math.max(0, k - 1)];
  const inFlip = k > 0 && f < sc.at[k - 1] + FLIP_DUR;
  const u = inFlip ? clamp01((f - sc.at[k - 1]) / FLIP_DUR) : 1;
  const mid = y + TILE.h / 2;
  const top = `${sid}-t${r}-${c}`, bot = `${sid}-b${r}-${c}`;
  const jx = jitter ? Math.sin(f * 2.9 + c * 1.7) * 2.2 * jitter : 0;
  const jr = jitter ? Math.sin(f * 3.7 + c) * 1.4 * jitter : 0;
  const ink = C.warm;
  return (
    <g transform={jitter ? `translate(${jx} 0) rotate(${jr} ${x + TILE.w / 2} ${mid})` : undefined}>
      <defs>
        <clipPath id={top}>
          <rect x={x} y={y} width={TILE.w} height={TILE.h / 2 - 1.5} />
        </clipPath>
        <clipPath id={bot}>
          <rect x={x} y={mid + 1.5} width={TILE.w} height={TILE.h / 2 - 1.5} />
        </clipPath>
      </defs>
      {/* static halves: top already shows the new glyph, bottom still shows the old one until the flap covers it */}
      <g clipPath={`url(#${top})`}>
        <rect x={x} y={y} width={TILE.w} height={TILE.h} rx={8} fill={TILE_FILL} />
        <Glyph ch={inFlip ? cur : cur} x={x} y={y} color={ink} />
      </g>
      <g clipPath={`url(#${bot})`}>
        <rect x={x} y={y} width={TILE.w} height={TILE.h} rx={8} fill={TILE_FILL} />
        <Glyph ch={inFlip && u < 0.5 ? prev : cur} x={x} y={y} color={ink} />
      </g>
      {inFlip ? (
        u < 0.5 ? (
          // the old top half folds down onto the hinge
          <g transform={`translate(0 ${mid}) scale(1 ${Math.max(0.02, 1 - 2 * u)}) translate(0 ${-mid})`}>
            <g clipPath={`url(#${top})`}>
              <rect x={x} y={y} width={TILE.w} height={TILE.h} rx={8} fill={FLAP_FILL} />
              <Glyph ch={prev} x={x} y={y} color={ink} />
            </g>
          </g>
        ) : (
          // the new bottom half unfolds from the hinge
          <g transform={`translate(0 ${mid}) scale(1 ${Math.max(0.02, 2 * u - 1)}) translate(0 ${-mid})`}>
            <g clipPath={`url(#${bot})`}>
              <rect x={x} y={y} width={TILE.w} height={TILE.h} rx={8} fill={FLAP_FILL} />
              <Glyph ch={cur} x={x} y={y} color={ink} />
            </g>
          </g>
        )
      ) : null}
      {/* hinge line */}
      <rect x={x} y={mid - 1.5} width={TILE.w} height={3} fill={C.violet} />
    </g>
  );
};

// ------------------------------------------------------------------ the board

const HEAD = ["TIME", "SESSION", "MIN"];

export const Board: React.FC<{ f: number; sid: string }> = ({ f, sid }) => {
  const P = BOARD.panel;
  const jit = f >= B.jitter[0] && f < B.jitter[1] ? Math.sin((Math.PI * (f - B.jitter[0])) / (B.jitter[1] - B.jitter[0])) : 0;
  // the ring around the LUNCH row (a pill drawn along its centre line)
  const ringP = prog(f, B.ring[0], B.ring[1] - B.ring[0], "pen");
  const ry = BOARD.rowTop(3) - 14, rh = TILE.h + 28;
  const rx = BOARD.x0 - 18, rw = tileX(COLS - 1) + TILE.w + 18 - rx;
  const per = 2 * (rw - rh) + Math.PI * rh;
  const ringPath = `M ${rx + rh / 2} ${ry} L ${rx + rw - rh / 2} ${ry} A ${rh / 2} ${rh / 2} 0 0 1 ${rx + rw - rh / 2} ${ry + rh} L ${rx + rh / 2} ${ry + rh} A ${rh / 2} ${rh / 2} 0 0 1 ${rx + rh / 2} ${ry}`;
  // the LUNCH row lifts a touch once it is ringed (it is the one thing that did not move)
  const lift = keys(f, [[B.ring[0], 0], [B.ring[0] + 6, 1, "arrive"]]);
  return (
    <g>
      <rect x={P.x} y={P.y} width={P.w} height={P.h} rx={P.r} fill={C.violet} />
      {/* column heads */}
      {HEAD.map((h, g) => (
        <text key={h} x={tileX(groupStart(g))} y={BOARD.rowTop(0) - 34} fill={C.violet200} fontFamily={FONT_STACK} fontWeight={500} fontSize={24} letterSpacing="0.2em">
          {h}
        </text>
      ))}
      {Array.from({ length: ROWS }, (_, r) => (
        <g key={r} transform={r === 3 && lift ? `translate(540 ${BOARD.rowTop(3) + TILE.h / 2}) scale(${1 + 0.025 * lift}) translate(-540 ${-(BOARD.rowTop(3) + TILE.h / 2)})` : undefined}>
          {Array.from({ length: COLS }, (_, c) => (
            <Tile key={c} r={r} c={c} f={f} sid={sid} jitter={r === 3 ? jit : 0} />
          ))}
        </g>
      ))}
      {ringP > 0 ? (
        <path d={ringPath} fill="none" stroke={C.warm} strokeWidth={6} strokeLinecap="round" strokeDasharray={`${per * ringP} ${per}`} />
      ) : null}
    </g>
  );
};

/** where the pin dot sits: in the LUNCH row's empty first tile */
export const pinGeom = () => ({ x: tileX(0) + TILE.w / 2, y: BOARD.rowTop(3) + TILE.h / 2, r: 21 });

/** clack cue frames (for checks; score.py computes the same from timeline.json) */
export const clackFrames = () => SCHED.flat().flatMap((t) => t.at);
