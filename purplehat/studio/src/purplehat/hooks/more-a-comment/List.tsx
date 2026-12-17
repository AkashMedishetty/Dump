/**
 * The upvoted question list: a generic, clean list (not a chat): a header, four question cards with an upvote button
 * and a rolling count, and the cards re-ordering by votes. Card-local units: 900 x 196.
 */
import React from "react";
import { C, FONT_STACK } from "../../../phe/tokens";
import { clamp01, keys, prog } from "../../../phe/motion";
import { CARD_H, CARD_W, HERO_Q, LIST, QUESTIONS, T, UPV, countAt, slotAt } from "./world";

const Txt: React.FC<{ x: number; y: number; size: number; w?: number; fill?: string; anchor?: "start" | "middle" | "end"; ls?: number; caps?: boolean; children: React.ReactNode }> = ({
  x, y, size, w = 500, fill = C.ink, anchor = "start", ls = 0, caps, children,
}) => (
  <text x={x} y={y} fontFamily={FONT_STACK} fontSize={size} fontWeight={w} fill={fill} textAnchor={anchor} letterSpacing={`${ls}em`} style={{ textTransform: caps ? "uppercase" : undefined }}>
    {children}
  </text>
);

/** the upvote arrow: a chunky chevron */
const Arrow: React.FC<{ color: string; s?: number }> = ({ color, s = 1 }) => (
  <path d="M -16 8 L 0 -10 L 16 8" transform={`scale(${s})`} fill="none" stroke={color} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" />
);

/** frames at which question i gains a vote */
export function voteFrames(i: number): number[] {
  const v: number[] = i === HERO_Q ? [...T.votes] : [];
  for (const [k, f] of T.otherVotes) if (k === i) v.push(f);
  return v.sort((a, b) => a - b);
}

/** count that rolls like an odometer: old number up and out, new in from below */
const Rolling: React.FC<{ i: number; f: number; x: number; y: number; size: number; color: string; cid: string }> = ({ i, f, x, y, size, color, cid }) => {
  const vs = voteFrames(i);
  const last = vs.filter((v) => f >= v - 1).pop();
  const n = countAt(i, f + 1);
  const u = last === undefined ? 1 : prog(f, last - 1, 5, "enter");
  const band = size * 1.2;
  return (
    <g>
      <defs>
        <clipPath id={cid}>
          <rect x={x - 70} y={y - size * 0.92} width={140} height={band} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${cid})`}>
        {u < 1 ? <Txt x={x} y={y - band * u} size={size} w={600} fill={color} anchor="middle">{n - 1}</Txt> : null}
        <Txt x={x} y={y + band * (1 - u)} size={size} w={600} fill={color} anchor="middle">{n}</Txt>
      </g>
    </g>
  );
};

export interface CardLook { top: boolean; dim: number; glyph: "q" | "arrow" | "none"; glyphPop: number }

/** one question card, drawn at its own origin (card-local units) */
export const QCard: React.FC<{ i: number; f: number; look: CardLook; cid: string }> = ({ i, f, look, cid }) => {
  const q = QUESTIONS[i];
  const vs = voteFrames(i);
  const lastV = vs.filter((v) => f >= v - 2).pop();
  const press = lastV === undefined ? 0 : f < lastV + 8 ? keys(f, [[lastV - 2, 0], [lastV, 1, "arrive"], [lastV + 8, 0, "pulse"]]) : 0;
  const plus = lastV === undefined ? 0 : prog(f, lastV, 14, "arrive");
  const plusOn = lastV !== undefined && f < lastV + 14;
  const textCol = look.top ? C.blue : C.ink;
  const ring = look.top ? C.blue : C.violet;
  const gp = look.glyphPop;
  return (
    <g opacity={1 - look.dim}>
      <rect x={0} y={0} width={CARD_W} height={CARD_H} rx={34} fill={C.white} />
      {look.top ? <rect x={2} y={2} width={CARD_W - 4} height={CARD_H - 4} rx={32} fill="none" stroke={C.blue} strokeWidth={4} /> : null}
      {/* upvote button */}
      {look.glyph === "none" ? null : <g transform={`translate(${UPV.x} ${UPV.y}) scale(${(1 + 0.12 * press) * gp})`}>
        <circle cx={0} cy={0} r={UPV.r} fill={press > 0.5 ? ring : look.glyph === "q" ? C.violet : C.white} stroke={look.glyph === "q" ? C.violet : ring} strokeWidth={5} />
        {look.glyph === "q" ? (
          <text x={0} y={18} textAnchor="middle" fontFamily={FONT_STACK} fontWeight={600} fontSize={54} fill={C.warm}>?</text>
        ) : (
          <g transform={`translate(0 ${-2 - 6 * press})`}>
            <Arrow color={press > 0.5 ? C.white : ring} />
          </g>
        )}
      </g>}
      <Rolling i={i} f={f} x={UPV.x} y={UPV.y + 102} size={38} color={look.top ? C.blue : C.violet} cid={cid} />
      {plusOn ? (
        <g transform={`translate(${UPV.x + 40} ${UPV.y - 40 - 60 * plus}) scale(${(0.6 + 0.6 * clamp01(plus * 3)) * (1 - clamp01((plus - 0.7) / 0.3))})`}>
          <rect x={-6} y={-36} width={74} height={46} rx={23} fill={ring} />
          <Txt x={31} y={-3} size={30} w={600} fill={C.white} anchor="middle">+1</Txt>
        </g>
      ) : null}
      <Txt x={180} y={82} size={48} fill={textCol} ls={-0.02}>{q.lines[0]}</Txt>
      <Txt x={180} y={140} size={48} fill={textCol} ls={-0.02}>{q.lines[1]}</Txt>
      <Txt x={180} y={188} size={22} fill={look.top ? C.blue : C.violet400} ls={0.16} caps>
        {look.top ? `Top question · ${q.row}` : q.row}
      </Txt>
    </g>
  );
};

/** header of the list */
export const ListHeader: React.FC<{ f: number }> = ({ f }) => {
  const live = 0.5 + 0.5 * Math.sin(f / 3);
  return (
    <g>
      <Txt x={90} y={322} size={26} w={500} fill={C.violet400} ls={0.2} caps>Live Q&amp;A · Hall A</Txt>
      <Txt x={90} y={420} size={84} w={500} fill={C.violet} ls={-0.04}>Top questions</Txt>
      <g transform="translate(990 308)">
        <rect x={-126} y={-28} width={126} height={56} rx={28} fill={C.violet} />
        <circle cx={-96} cy={0} r={8 + 2 * live} fill={C.warm} />
        <Txt x={-50} y={9} size={24} w={600} fill={C.warm} anchor="middle" ls={0.14} caps>Live</Txt>
      </g>
    </g>
  );
};

/** y (list space) of a slot */
export const slotY = (s: number) => LIST.top + s * LIST.pitch;

export const List: React.FC<{ f: number; hideHero?: boolean; dimOthers?: number; sid: string }> = ({ f, hideHero, dimOthers = 0, sid }) => {
  const order = QUESTIONS.map((_, i) => i).sort((a, b) => {
    // the card that is moving up draws on top
    const da = slotAt(a, f) - slotAt(a, f - 1), db = slotAt(b, f) - slotAt(b, f - 1);
    return db - da;
  });
  return (
    <g>
      <ListHeader f={f} />
      {order.map((i) => {
        if (hideHero && i === HERO_Q) return null;
        const s = slotAt(i, f);
        const sc = 1 + 0.05 * Math.min(1, Math.abs(slotAt(i, f) - slotAt(i, f - 1)) * 4);
        const top = i === HERO_Q && f >= T.votes[3] + 2;
        const pop = 1 + 0.25 * Math.sin(Math.PI * clamp01((f - T.rise[1]) / 6)) * (1 - clamp01((f - T.rise[1]) / 6));
        const look: CardLook = { top, dim: i === HERO_Q ? 0 : dimOthers, glyph: f < T.rise[1] ? "none" : "arrow", glyphPop: Math.max(0.6, Math.min(1.25, pop)) };
        return (
          <g key={i} transform={`translate(${LIST.x + CARD_W / 2} ${slotY(s) + CARD_H / 2}) scale(${sc}) translate(${-CARD_W / 2} ${-CARD_H / 2})`}>
            <QCard i={i} f={f} look={look} cid={`${sid}-roll${i}`} />
          </g>
        );
      })}
    </g>
  );
};

