/**
 * NumberedCallouts: numbered labels pinned to points in the footage. Each callout draws a pin ring on its point, a
 * leader line (45-degree elbow, then level) out to a capsule card with a number disc, label and optional sub-line.
 * A counter (01 / 04) rolls as each one lands. Exits run in reverse (text, card, leader, pin).
 *
 * Cards are placed automatically inside the safe zones (9:16: top 220, bottom 420, sides 90), on the side of the
 * pin with more room, and pushed apart so they never overlap. Positions are design px (1080 x 1920 portrait,
 * 1920 x 1080 landscape) or fractions 0..1 of the frame.
 */
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../../phe/tokens";
import { TextBlock, layoutText, measure, usePheFont } from "../../phe/Type";
import { Stroke, circlePath } from "../../phe/Stroke";
import { Dot } from "../../phe/Dot";
import { prog, springAt } from "../../phe/motion";
import { Footage, OverlaySvg, SfxAt, px, useStage, type Stage } from "./stage";
import { Slab, T, Txt, useUid } from "./parts";

export type CalloutItem = {
  /** number shown on the disc (default: position in the list, 1-based) */
  n?: number;
  /** short label, sentence case */
  label: string;
  /** optional second line */
  sub?: string;
  /** the point in the footage (design px, or 0..1 fraction of the frame) */
  x: number;
  y: number;
  /** frame the callout starts drawing */
  at: number;
  /** frame it exits (default: the component's outAt) */
  until?: number;
  /** force the card to one side of the pin */
  side?: "left" | "right" | "auto";
  /** nudge the card up (-) or down (+) from its automatic position, design px */
  dy?: number;
};

export type NumberedCalloutsProps = {
  /** footage under the callouts: a file in public/ or a URL. Omit for a transparent overlay. */
  clip?: string;
  clipStart?: number;
  clipVolume?: number;
  items: CalloutItem[];
  /** optional heading chip next to the counter, e.g. "Anatomy of a load-in" */
  title?: string;
  /** frame every remaining callout exits; omit to hold */
  outAt?: number;
  /** show the 01 / 04 counter (default true) */
  counter?: boolean;
  sfx?: boolean;
  debug?: boolean;
};

interface Placed {
  i: number;
  item: CalloutItem;
  n: number;
  P: { x: number; y: number };
  side: "left" | "right";
  card: { x: number; y: number; w: number; h: number };
  disc: number;
  labelW: number;
  leader: string;
  until?: number;
}

const PIN_R = 24;
const COUNTER_H = 84;

/** Lay out every callout once (static), so cards keep their places while others come and go. */
export function placeCallouts(items: CalloutItem[], S: Stage, hasHeader: boolean): Placed[] {
  const box = S.box;
  const yMin = hasHeader ? box.y0 + COUNTER_H + 36 : box.y0;
  const placed: Placed[] = items.map((item, i) => {
    const P = { x: px(item.x, S.w), y: px(item.y, S.h) };
    const h = item.sub ? 128 : 100;
    const disc = h - 28;
    const lw = Math.max(measure(item.label, T.item), item.sub ? measure(item.sub, T.sub) : 0);
    const w = Math.min(S.portrait ? 640 : 620, 14 + disc + 24 + lw + 44);
    let side: "left" | "right" = item.side && item.side !== "auto" ? item.side : P.x < S.w / 2 ? "right" : "left";
    const gap = 96;
    const fits = (sd: "left" | "right") => (sd === "right" ? P.x + gap + w <= box.x1 : P.x - gap - w >= box.x0);
    if (!fits(side) && fits(side === "right" ? "left" : "right") && (!item.side || item.side === "auto")) side = side === "right" ? "left" : "right";
    let x = side === "right" ? Math.min(P.x + gap, box.x1 - w) : Math.max(P.x - gap - w, box.x0);
    let dy = item.dy ?? 0;
    // no room beside the pin: hang the card above it (or below, near the top)
    const overlapsPin = side === "right" ? x < P.x + PIN_R + 24 : x + w > P.x - PIN_R - 24;
    if (overlapsPin && item.dy === undefined) dy = P.y - h - 150 > yMin ? -(h / 2 + 150) : h / 2 + 150;
    if (overlapsPin) x = Math.max(box.x0, Math.min(box.x1 - w, side === "right" ? P.x - 60 : P.x + 60 - w));
    const y = P.y - h / 2 + dy;
    return { i, item, n: item.n ?? i + 1, P, side, card: { x, y, w, h }, disc, labelW: lw, leader: "", until: item.until };
  });
  // resolve overlaps: top to bottom, push down; then pull everything back above the bottom safe line
  const order = placed.slice().sort((a, b) => a.card.y - b.card.y);
  order.forEach((a, k) => {
    a.card.y = Math.max(a.card.y, yMin);
    for (let j = 0; j < k; j++) {
      const b = order[j];
      const hOverlap = a.card.x < b.card.x + b.card.w + 16 && b.card.x < a.card.x + a.card.w + 16;
      if (hOverlap && a.card.y < b.card.y + b.card.h + 30) a.card.y = b.card.y + b.card.h + 30;
    }
  });
  for (let k = order.length - 1; k >= 0; k--) {
    const a = order[k];
    const limit = k === order.length - 1 ? box.y1 - a.card.h : Math.min(box.y1 - a.card.h, order[k + 1].card.y - a.card.h - 20);
    if (a.card.y > limit) a.card.y = limit;
  }
  placed.forEach((p) => (p.leader = leaderPath(p)));
  return placed;
}

/** pin -> 45-degree diagonal -> level run into the card's near end */
function leaderPath(p: Placed) {
  const { P, card, side } = p;
  const A = { x: side === "right" ? card.x : card.x + card.w, y: card.y + card.h / 2 };
  // card hung above/below the pin: attach to its nearest edge centre instead
  const beside = side === "right" ? A.x > P.x + PIN_R + 20 : A.x < P.x - PIN_R - 20;
  const end = beside ? A : { x: Math.max(card.x + card.h / 2, Math.min(card.x + card.w - card.h / 2, P.x)), y: P.y < card.y ? card.y : card.y + card.h };
  const dx = end.x - P.x, dy = end.y - P.y;
  const len = Math.hypot(dx, dy) || 1;
  if (!beside || Math.abs(dy) < 6 || Math.abs(dy) > Math.abs(dx) - 50) {
    const s = { x: P.x + (dx / len) * (PIN_R + 6), y: P.y + (dy / len) * (PIN_R + 6) };
    return `M${s.x} ${s.y}L${end.x} ${end.y}`;
  }
  const sx = Math.sign(dx), sy = Math.sign(dy);
  const K = { x: P.x + sx * Math.abs(dy), y: end.y };
  const k = (PIN_R + 6) / Math.SQRT2;
  return `M${P.x + sx * k} ${P.y + sy * k}L${K.x} ${K.y}L${end.x} ${end.y}`;
}

export const NumberedCallouts: React.FC<NumberedCalloutsProps> = (props) => (
  <AbsoluteFill>
    {props.clip ? <Footage src={props.clip} startSec={props.clipStart ?? 0} volume={props.clipVolume ?? 0} /> : null}
    <CalloutsOverlay {...props} />
  </AbsoluteFill>
);

/** The overlay alone (transparent). */
export const CalloutsOverlay: React.FC<NumberedCalloutsProps> = ({ items, title, outAt, counter = true, sfx = true, debug }) => {
  usePheFont();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const S = useStage();
  const placed = placeCallouts(items, S, counter || !!title);
  const total = items.length;
  const firstAt = Math.min(...items.map((i) => i.at));
  const clipId = useUid("co-count");

  // ---------------------------------------------------------------- counter
  const started = placed.filter((p) => frame >= p.item.at).sort((a, b) => a.item.at - b.item.at);
  const cur = started[started.length - 1];
  const prev = started[started.length - 2];
  const X = S.safe.side, Y = S.box.y0;
  const cIn = firstAt - 8;
  const exitAll = outAt;
  const lastOut = exitAll ?? Math.max(...placed.map((p) => p.until ?? Infinity));
  const numS = { ...T.num, size: 44 };
  const totalText = `/ ${String(total).padStart(2, "0")}`;
  const numW = measure("00", numS);
  const counterW = 62 + numW + 14 + measure(totalText, T.sub) + 34;
  const pad2 = (n: number) => String(n).padStart(2, "0");
  let counterNode: React.ReactNode = null;
  if (counter) {
    const roll = cur ? prog(frame, cur.item.at, 9, "enter") : 0;
    const base = Y + COUNTER_H / 2 + numS.size * 0.36;
    const outP = Number.isFinite(lastOut) ? prog(frame, lastOut + 6, 8, "exit") : 0;
    counterNode = (
      <g>
        <Slab x={X} y={Y} w={counterW} h={COUNTER_H} r={COUNTER_H / 2} fill={C.warm} frame={frame} inAt={cIn} dur={9} outAt={Number.isFinite(lastOut) ? lastOut + 8 : undefined} drop={6} />
        <Dot x={X + 36} y={Y + COUNTER_H / 2} r={12 * springAt(frame, fps, cIn + 3, "overshoot") * (1 - outP)} color={C.blue} anchor="center" />
        <defs>
          <clipPath id={clipId}><rect x={X + 56} y={Y + 16} width={numW + 16} height={COUNTER_H - 32} /></clipPath>
        </defs>
        <g clipPath={`url(#${clipId})`} transform={`translate(0 ${outP * 60})`}>
          {cur ? <Txt x={X + 62} y={base + (1 - roll) * 72} s={numS} fill={C.violet}>{pad2(cur.n)}</Txt> : <Txt x={X + 62} y={base + (1 - prog(frame, cIn + 4, 9, "enter")) * 72} s={numS} fill={C.violet}>00</Txt>}
          {cur && roll < 1 ? <Txt x={X + 62} y={base - roll * 72} s={numS} fill={C.violet}>{prev ? pad2(prev.n) : "00"}</Txt> : null}
        </g>
        <TextBlock layout={layoutText([totalText], T.sub, X + 62 + numW + 14, base - 2)} frame={frame} color={C.violet400} reveal={{ start: cIn + 6, dur: 10 }}
          exit={Number.isFinite(lastOut) ? { start: lastOut + 6, dur: 8, dir: "down" } : undefined} />
      </g>
    );
  }
  let titleNode: React.ReactNode = null;
  if (title) {
    const tt = title.toUpperCase();
    const tw = measure(tt, T.label) - T.label.tracking * T.label.size + 64;
    const tx = counter ? X + counterW + 14 : X;
    titleNode = (
      <g>
        <Slab x={tx} y={Y} w={tw} h={COUNTER_H} r={COUNTER_H / 2} fill={C.violet} frame={frame} inAt={cIn + 3} dur={10} outAt={Number.isFinite(lastOut) ? lastOut + 6 : undefined} />
        <TextBlock layout={layoutText([tt], T.label, tx + 32, Y + COUNTER_H / 2 + T.label.size * 0.36)} frame={frame} color={C.warm} reveal={{ start: cIn + 7, dur: 10 }}
          exit={Number.isFinite(lastOut) ? { start: lastOut + 2, dur: 8, dir: "down" } : undefined} />
      </g>
    );
  }

  // ---------------------------------------------------------------- callouts
  const nodes = placed.map((p) => {
    const a = p.item.at;
    const e = p.until ?? exitAll;
    if (frame < a) return null;
    const ex = (d: number, dur: number) => (e === undefined ? 0 : prog(frame, e + d, dur, "exit"));
    // in
    const ring = prog(frame, a, 9, "pen");
    const pinPop = springAt(frame, fps, a + 2, "overshoot");
    const lead = prog(frame, a + 5, 10, "pen");
    const cardAt = a + 13;
    // out (reverse order): text 0-8, card 3-12, leader 7-17, pin 12-20
    const leadOut = ex(7, 10);
    const ringOut = ex(12, 8);
    if (e !== undefined && frame > e + 22) return null;
    const pulse = prog(frame, a + 2, 16, "arrive");
    const { card, disc } = p;
    const textX = card.x + 14 + disc + 24;
    const labelBase = p.item.sub ? card.y + card.h / 2 - 6 : card.y + card.h / 2 + T.item.size * 0.36;
    const exitT = e === undefined ? undefined : { start: e, stagger: 1, dur: 6, ease: "exit" as const, dir: "down" as const };
    const discP = springAt(frame, fps, cardAt + (p.side === "right" ? 2 : 7), "overshoot") * (1 - ex(0, 5));
    const lay = layoutText([p.item.label], T.item, textX, labelBase);
    const sub = p.item.sub ? layoutText([p.item.sub], T.sub, textX, labelBase + 42) : null;
    return (
      <g key={p.i}>
        {/* leader: Night Ink casing + Warm White core, reads on light and dark footage */}
        <Stroke d={p.leader} range={[0, lead * (1 - leadOut)]} width={11} color={C.ink} />
        <Stroke d={p.leader} range={[0, lead * (1 - leadOut)]} width={5} color={C.warm} />
        {/* pin */}
        {pulse < 1 ? <circle cx={p.P.x} cy={p.P.y} r={PIN_R + 40 * pulse} fill="none" stroke={C.warm} strokeWidth={6 * (1 - pulse)} /> : null}
        <Stroke d={circlePath(p.P.x, p.P.y, PIN_R)} range={[0, ring * (1 - ringOut)]} width={13} color={C.ink} />
        <Stroke d={circlePath(p.P.x, p.P.y, PIN_R)} range={[0, ring * (1 - ringOut)]} width={6} color={C.warm} />
        <circle cx={p.P.x} cy={p.P.y} r={Math.max(0, 10 * pinPop * (1 - ringOut))} fill={C.violet} stroke={C.warm} strokeWidth={3} />
        {/* card: a capsule holding the number disc */}
        <Slab x={card.x} y={card.y} w={card.w} h={card.h} r={card.h / 2} fill={C.warm} frame={frame} inAt={cardAt} dur={11} outAt={e === undefined ? undefined : e + 2} outDur={8} from={p.side === "right" ? "left" : "right"} drop={7} />
        {discP > 0.01 ? (
          <g>
            <circle cx={card.x + 14 + disc / 2} cy={card.y + card.h / 2} r={(disc / 2) * Math.min(discP, 1.12)} fill={C.violet} />
            <Txt x={card.x + 14 + disc / 2} y={card.y + card.h / 2 + T.num.size * 0.35} s={{ ...T.num, tracking: -0.02 }} fill={C.warm} anchor="middle" opacity={discP > 0.6 ? 1 : 0}>{pad2(p.n)}</Txt>
          </g>
        ) : null}
        <TextBlock layout={lay} frame={frame} color={C.violet} reveal={{ start: cardAt + 4, dur: 12 }} exit={exitT} />
        {sub ? <TextBlock layout={sub} frame={frame} color={C.ink} reveal={{ start: cardAt + 7, dur: 12 }} exit={exitT && { ...exitT, start: exitT.start + 1 }} /> : null}
      </g>
    );
  });

  return (
    <>
      <OverlaySvg debug={debug}>
        {nodes}
        {counterNode}
        {titleNode}
      </OverlaySvg>
      {sfx ? (
        <>
          {items.map((it, i) => <SfxAt key={i} name="pop" at={it.at + 2} volume={0.75} />)}
          {exitAll !== undefined ? <SfxAt name="out" at={exitAll} volume={0.6} /> : null}
        </>
      ) : null}
    </>
  );
};

// ---------------------------------------------------------------- demo

/** Map a point on the 1080 x 1920 placeholder clip to design px when that clip is cover-fitted into 16:9. */
const coverTo169 = (x: number, y: number) => ({ x: (x - 540) * (1920 / 1080) + 960, y: (y - 960) * (1920 / 1080) + 540 });

export const calloutsDemoProps: NumberedCalloutsProps = {
  clip: "overlays/placeholder-b.mp4",
  title: "Anatomy of a load-in",
  items: [
    { label: "LED wall", sub: "6 x 3 m, 2.6 mm pitch", x: 540, y: 700, at: 10 },
    { label: "Wash lights", sub: "12 fixtures on DMX", x: 850, y: 462, at: 28 },
    { label: "Stage riser", sub: "Built and skirted by 4 AM", x: 300, y: 950, at: 46 },
    { label: "Banquet rounds", sub: "28 tables, 10 covers each", x: 800, y: 1385, at: 64 },
  ],
  outAt: 120,
  sfx: true,
};
export const calloutsDemoProps169: NumberedCalloutsProps = {
  ...calloutsDemoProps,
  items: [
    { label: "LED wall", sub: "6 x 3 m, 2.6 mm pitch", ...coverTo169(720, 780), at: 10, side: "left" },
    { label: "Show cue", sub: "Blue bar fires the walk-in", ...coverTo169(535, 850), at: 28, side: "right" },
    { label: "Stage riser", sub: "Built and skirted by 4 AM", ...coverTo169(260, 955), at: 46 },
    { label: "Guest floor", sub: "Two lanes, no crossing", ...coverTo169(760, 1110), at: 64 },
  ],
};
export const CALLOUTS_DEMO_FRAMES = 150;
