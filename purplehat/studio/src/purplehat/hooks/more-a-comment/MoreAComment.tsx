/**
 * PheHook-more-a-comment: "More of a comment than a question" (17 s, 1080 x 1920, 30 fps, 120 bpm).
 *
 * One idea: every Q&A has the delegate whose question is really a speech. Setup: the stage screen asks "Any
 * questions?", a mic thumps, and a speech bubble snaps up from row 2: "This is less of a question, more of a
 * comment...". It keeps growing while the camera pulls out until it swallows the hall. Payoff: the hall's real
 * questions rise through it, become an upvoted list that re-orders itself, the top question flies to the stage
 * screen ("ding"), and the comment shrinks to a pill: "The best questions rise. The comments wait."
 *
 * Sound: score.py renders the score from timeline.json (the file this reads); render.sh muxes it.
 */
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { EASE, clamp01, dropLandAt, keys, lerp, prog, springAt } from "../../../phe/motion";
import { TextBlock, layoutText, measure, usePheFont, type TypeSpec } from "../../../phe/Type";
import { EndCard, endCardLayout } from "../../../phe/EndCard";
import { Dot } from "../../../phe/Dot";
import { Hall } from "./Hall";
import { List, QCard, slotY } from "./List";
import {
  CARD_H, CARD_W, HERO_Q, LIST, PLATE, PLATE_CARD, SPK_TIP, T, UPV, W, H, camAt, camTransform, listCam, listToScreen, sheetY, slotAt, toScreen,
} from "./world";

export const MORE_A_COMMENT_FRAMES = T.frames;

// ------------------------------------------------------------------ type

const display = (size: number): TypeSpec => ({ size, lh: Math.round(size * 0.98), weight: 500, tracking: -0.045 });
const fit = (lines: string[], maxW: number, max: number) => {
  let s = max;
  while (s > 60 && Math.max(...lines.map((l) => measure(l, display(s)))) > maxW) s -= 2;
  return s;
};

// ------------------------------------------------------------------ the comment

const BASE = 72;
const BX = 80, BW = 920, PAD = 46;
const TAIL = 58;
/** the comment's type grows a step on every grow beat (wrapped at the new size, springing into it) */
const stepAt = (f: number) => T.grow.filter((g) => f >= g - 2).length;
const sizeOf = (k: number) => Math.round(BASE * Math.pow(1.055, k));
const bspec = (size: number): TypeSpec => ({ size, lh: Math.round(size * 1.24), weight: 500, tracking: -0.02 });
function sizeAt(f: number) {
  const k = stepAt(f);
  if (k === 0) return BASE;
  const g = T.grow[k - 1] - 2;
  return lerp(sizeOf(k - 1), sizeOf(k), springAt(f, 30, g, { damping: 9, mass: 0.5, stiffness: 260 }));
}

interface Tok { t: string; ph: number }
/** the transcript typed so far: phrase 0 snaps in whole, the rest type on a fast tick */
function transcript(f: number): { toks: Tok[]; cur: number; typing: boolean } {
  const g = Math.min(f, T.swallow[1]);
  const toks: Tok[] = [];
  let cur = -1, typing = false;
  T.phrases.forEach((p, i) => {
    if (g < p.at) return;
    const n = i === 0 ? p.text.length : Math.min(p.text.length, Math.floor((g - p.at + 1) * T.cps));
    if (n < p.text.length) typing = true;
    cur = i;
    p.text.slice(0, n).split(" ").filter(Boolean).forEach((w) => toks.push({ t: w, ph: i }));
  });
  return { toks, cur, typing };
}
function wrapToks(toks: Tok[], maxW: number, sp: TypeSpec): Tok[][] {
  const lines: Tok[][] = [];
  let line: Tok[] = [];
  let w = 0;
  const space = measure(" ", sp);
  for (const k of toks) {
    const kw = measure(k.t, sp);
    if (line.length && w + space + kw > maxW) {
      lines.push(line);
      line = [k];
      w = kw;
    } else {
      w += (line.length ? space : 0) + kw;
      line.push(k);
    }
  }
  if (line.length) lines.push(line);
  return lines;
}
/** wrapped lines at frame f (wrapped at the step's target size) */
function commentLines(f: number) {
  const target = bspec(sizeOf(stepAt(f)));
  return wrapToks(transcript(f).toks, BW - 2 * PAD - 10, target);
}
/** bubble content height: a spring follower on (lines x line height), simulated from the snap-in */
const hCache = new Map<number, number>();
function bubbleH(f: number) {
  const g = Math.min(f, T.swallow[1]);
  const cached = hCache.get(g);
  if (cached !== undefined) return cached;
  let y = commentLines(T.hook.bubble).length * bspec(BASE).lh, v = 0;
  for (let k = T.hook.bubble + 1; k <= g; k++) {
    const target = commentLines(k).length * bspec(sizeAt(k)).lh;
    for (let s = 0; s < 4; s++) {
      const a = 0.09 * (target - y) - 0.42 * v;
      v += a;
      y += v;
    }
  }
  hCache.set(g, y + 2 * PAD);
  return y + 2 * PAD;
}

interface BubbleGeo { x: number; y: number; w: number; h: number; r: number; tip: { x: number; y: number }; tail: number; textBottom: number; pop: number; sw: number }
function bubbleGeo(f: number): BubbleGeo {
  const cam = camAt(Math.min(f, 199));
  const tip = toScreen(cam, SPK_TIP.x, SPK_TIP.y);
  const h = bubbleH(f);
  const bottom = tip.y - TAIL;
  const sw = prog(f, T.swallow[0], T.swallow[1] - T.swallow[0], "drop");
  const x0 = BX, x1 = BX + BW, y0 = bottom - h, y1 = bottom;
  const x = lerp(x0, -80, sw), xr = lerp(x1, W + 80, sw), y = lerp(y0, Math.min(y0, -160), sw), yb = lerp(y1, H + 160, sw);
  let pop = 0;
  for (const g of T.grow) if (f >= g - 2 && f < g + 8) pop += 0.02 * Math.sin((Math.PI * (f - g + 2)) / 10);
  return { x, y, w: xr - x, h: yb - y, r: lerp(56, 0, sw), tip, tail: 1 - sw, textBottom: lerp(y1 - PAD - 0.24 * sizeAt(f), 1250, sw), pop, sw };
}

const BubbleShape: React.FC<{ g: BubbleGeo; fill?: string }> = ({ g, fill = C.white }) => {
  const tb = g.y + g.h;
  const tx = Math.max(g.x + 90, Math.min(g.x + g.w - 120, g.tip.x));
  return (
    <g>
      <rect x={g.x} y={g.y} width={g.w} height={g.h} rx={g.r} fill={fill} />
      {g.tail > 0.01 ? (
        <path
          d={`M ${tx - 46} ${tb - 2} L ${tx + 34} ${tb - 2} Q ${tx + 10} ${tb + TAIL * 0.4} ${g.tip.x} ${tb + (g.tip.y - tb) * g.tail} Q ${tx - 20} ${tb + TAIL * 0.35} ${tx - 46} ${tb - 2} Z`}
          fill={fill}
        />
      ) : null}
    </g>
  );
};

const Comment: React.FC<{ f: number; sid: string }> = ({ f, sid }) => {
  if (f < T.hook.bubble) return null;
  const g = bubbleGeo(f);
  const snap = springAt(f, 30, T.hook.bubble - 1, { damping: 10, mass: 0.55, stiffness: 260 });
  const s = (f < T.hook.bubble + 20 ? snap : 1) * (1 + g.pop);
  const { cur, typing } = transcript(f);
  const lines = commentLines(f);
  const sp = bspec(sizeAt(f));
  const dim = f >= T.meanwhile[0];
  const tx = BX + PAD + (g.x - BX) * 0;
  const caretOn = !dim && typing && Math.floor(f / 3) % 2 === 0;
  const last = lines[lines.length - 1] ?? [];
  const lastW = measure(last.map((k) => k.t).join(" "), sp);
  return (
    <g transform={`translate(${g.tip.x} ${g.tip.y}) scale(${s}) translate(${-g.tip.x} ${-g.tip.y})`}>
      <defs>
        <clipPath id={`${sid}-bclip`}>
          <rect x={g.x} y={g.y} width={g.w} height={g.h} rx={g.r} />
        </clipPath>
      </defs>
      <BubbleShape g={g} />
      <g clipPath={`url(#${sid}-bclip)`}>
        {lines.map((ln, i) => {
          const y = g.textBottom - (lines.length - 1 - i) * sp.lh;
          if (y < -100 || y > H + 100) return null;
          return (
            <text key={i} x={tx} y={y} fontFamily={FONT_STACK} fontSize={sp.size} fontWeight={sp.weight} letterSpacing={`${sp.tracking}em`}>
              {ln.map((k, j) => (
                <tspan key={j} fill={dim ? "#F1EEF8" : k.ph === cur ? C.violet : C.violet200}>
                  {(j ? " " : "") + k.t}
                </tspan>
              ))}
            </text>
          );
        })}
        {caretOn ? <rect x={tx + lastW + 6} y={g.textBottom - sp.size * 0.78} width={7} height={sp.size * 0.9} fill={C.violet} /> : null}
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ HUD: the Q&A clock

const QA_SECONDS = 300;
const Clock: React.FC<{ f: number }> = ({ f }) => {
  const a = 34, b = 168;
  if (f < a - 3 || f >= T.swallow[1]) return null;
  const v = clamp01((f - a) / (b - a));
  const left = Math.max(0, Math.round(QA_SECONDS * (1 - Math.pow(v, 1.5))));
  const txt = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")} left`;
  const s = springAt(f, 30, a - 3, { damping: 11, mass: 0.6, stiffness: 240 });
  const spin = (QA_SECONDS - left) * 6 * 4; // the minute hand spins with the time that has gone
  const flash = left === 0 && Math.floor(f / 3) % 2 === 0;
  const w = 380, h = 84;
  return (
    <g transform={`translate(90 ${236 + h / 2}) scale(${s}) translate(0 ${-h / 2})`}>
      <rect x={0} y={0} width={w} height={h} rx={h / 2} fill={flash ? C.blue : C.violet} />
      <g transform={`translate(${h / 2} ${h / 2})`}>
        <circle cx={0} cy={0} r={22} fill="none" stroke={C.warm} strokeWidth={4.5} />
        <line x1={0} y1={0} x2={0} y2={-15} stroke={C.warm} strokeWidth={4.5} strokeLinecap="round" transform={`rotate(${spin})`} />
        <line x1={0} y1={0} x2={10} y2={0} stroke={C.warm} strokeWidth={4.5} strokeLinecap="round" transform={`rotate(${spin / 12})`} />
      </g>
      <text x={h - 4} y={h / 2 + 11} fontFamily={FONT_STACK} fontSize={32} fontWeight={500} fill={C.warm}>
        <tspan fontWeight={600} letterSpacing="0.12em">Q&amp;A</tspan>
        <tspan dx={14}>{txt}</tspan>
      </text>
    </g>
  );
};

// ------------------------------------------------------------------ "Meanwhile"

function meanwhileLayout() {
  const lines = ["Meanwhile,", "the hall had", "an actual", "question."];
  const S = fit(lines, 900, 156);
  const spec = display(S);
  const b1 = Math.round(470 + 0.0 * S);
  return { S, lay: layoutText(lines, spec, 90, b1, { lh: spec.lh }) };
}

/** the "?" circles that rise through the comment and dock as the list's upvote buttons */
const RISE_FROM = [
  { x: 330, y: 2080 },
  { x: 800, y: 2160 },
  { x: 560, y: 2240 },
  { x: 900, y: 2320 },
];
const Risers: React.FC<{ f: number }> = ({ f }) => {
  if (f < T.rise[0] || f >= T.rise[1]) return null;
  const sy = sheetY(f);
  return (
    <g>
      {RISE_FROM.map((p, i) => {
        const a = T.rise[0] + i * 2;
        const u = prog(f, a, T.rise[1] - a, "travel");
        const d = listToScreen(f, LIST.x + UPV.x, slotY(slotAt(i, f)) + UPV.y);
        const x = lerp(p.x, d.x, u) + Math.sin(f / 3 + i) * 26 * (1 - u);
        const y = lerp(p.y, d.y + sy, u);
        const s = lerp(1.5, d.s, u);
        return (
          <g key={i} transform={`translate(${x} ${y}) scale(${s})`}>
            <circle cx={0} cy={0} r={UPV.r} fill={C.violet} />
            <text x={0} y={18} textAnchor="middle" fontFamily={FONT_STACK} fontWeight={600} fontSize={54} fill={C.warm}>?</text>
          </g>
        );
      })}
    </g>
  );
};

// ------------------------------------------------------------------ the stage: the hero card + the comment pill

/** screen pose of the hero card: in the list, in flight, then on the stage screen */
function heroPose(f: number) {
  const [a, b] = T.flight;
  const ls = listToScreen(Math.min(f, a), LIST.x + CARD_W / 2, slotY(slotAt(HERO_Q, Math.min(f, a))) + CARD_H / 2);
  const A = { x: ls.x, y: ls.y, s: ls.s, r: ls.r };
  const cam = camAt(Math.max(f, a));
  const pc = toScreen(cam, PLATE_CARD.x + (CARD_W * PLATE_CARD.s) / 2, PLATE_CARD.y + (CARD_H * PLATE_CARD.s) / 2);
  const B = { x: pc.x, y: pc.y, s: PLATE_CARD.s * cam.z, r: cam.r };
  const u = EASE.travel(clamp01((f - a) / (b - a)));
  const arc = -Math.sin(Math.PI * u) * 160;
  return { x: lerp(A.x, B.x, u), y: lerp(A.y, B.y, u) + arc, s: Math.exp(lerp(Math.log(A.s), Math.log(B.s), u)), r: lerp(A.r, B.r, u), u };
}

const PILL_TEXT = "Comment · for the coffee break";
const PILL_SPEC: TypeSpec = { size: 36, lh: 44, weight: 500, tracking: 0 };
const STAGE_TEXT = "...and another thing...";
const SB_SPEC: TypeSpec = { size: 50, lh: 64, weight: 500, tracking: -0.02 };

const StageComment: React.FC<{ f: number; sid: string }> = ({ f, sid }) => {
  const cam = camAt(f);
  const tip = toScreen(cam, SPK_TIP.x, SPK_TIP.y);
  const [s0, s1] = T.shrink;
  const u = prog(f, s0, s1 - s0, EASE.anticipate);
  const tw = measure(STAGE_TEXT, SB_SPEC);
  const big = { w: tw + 2 * 44, h: SB_SPEC.lh + 2 * 34, r: 46 };
  const pw = measure(PILL_TEXT, PILL_SPEC);
  const pill = { w: pw + 64 + 44, h: 80, r: 40 };
  const w = lerp(big.w, pill.w, u), h = lerp(big.h, pill.h, u), r = lerp(big.r, pill.r, u);
  const gap = lerp(52, 26, u);
  const cx = Math.max(90 + w / 2, Math.min(990 - w / 2, tip.x + lerp(150, 120, u)));
  const x = cx - w / 2, y = tip.y - gap - h;
  const n = Math.min(STAGE_TEXT.length, Math.floor(Math.max(0, f - T.flight[0] + 6) * 1.2));
  const swap = u > 0.5;
  const settle = f >= s1 ? 1 + 0.06 * Math.sin(((f - s1) / 8) * Math.PI) * Math.exp(-(f - s1) / 6) : 1;
  const g: BubbleGeo = { x, y, w, h, r, tip, tail: 1, textBottom: 0, pop: 0, sw: 0 };
  return (
    <g transform={`translate(${cx} ${y + h}) scale(${settle}) translate(${-cx} ${-(y + h)})`}>
      <defs>
        <clipPath id={`${sid}-pclip`}>
          <rect x={x} y={y} width={w} height={h} rx={r} />
        </clipPath>
      </defs>
      <BubbleShape g={{ ...g, tip: { x: lerp(tip.x, Math.max(x + 40, Math.min(x + w - 40, tip.x)), 0), y: tip.y } }} fill={swap ? C.white : C.white} />
      <g clipPath={`url(#${sid}-pclip)`}>
        {!swap ? (
          <text x={x + 44} y={y + h / 2 + SB_SPEC.size * 0.34} fontFamily={FONT_STACK} fontSize={SB_SPEC.size} fontWeight={500} letterSpacing="-0.02em" fill={C.violet200}>
            {STAGE_TEXT.slice(0, n)}
          </text>
        ) : (
          <g transform={`translate(0 ${(1 - prog(f, s0 + (s1 - s0) / 2, 6, "enter")) * 40})`}>
            {/* a small speech-bubble glyph + the label */}
            <g transform={`translate(${x + 44} ${y + h / 2})`}>
              <rect x={-14} y={-13} width={30} height={22} rx={7} fill={C.violet400} />
              <path d="M -8 8 L -10 16 L 0 9 Z" fill={C.violet400} />
            </g>
            <text x={x + 76} y={y + h / 2 + 12} fontFamily={FONT_STACK} fontSize={PILL_SPEC.size} fontWeight={500} fill={C.violet400}>
              {PILL_TEXT}
            </text>
          </g>
        )}
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ payoff type

function tagLayout() {
  const L1 = ["The best", "questions", "rise."];
  const L2 = ["The comments", "wait."];
  const S = fit([...L1, ...L2], 900, 150);
  const spec = display(S);
  const a = layoutText(L1, spec, 90, 470, { lh: spec.lh });
  const b = layoutText(L2, spec, 90, a.baselines[2] + Math.round(spec.lh * 1.32), { lh: spec.lh, stop: "dot" });
  return { S, spec, a, b };
}

// ------------------------------------------------------------------ helpers

const VBlur: React.FC<{ id: string; std: number }> = ({ id, std }) => (
  <filter id={id} x={-200} y={-3000} width={W + 400} height={H + 6000} filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB">
    <feGaussianBlur stdDeviation={`0 ${std.toFixed(2)}`} />
  </filter>
);

// ------------------------------------------------------------------ the composition

export const PheHookMoreAComment: React.FC<{ blur?: boolean }> = ({ blur = true }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ready = usePheFont();
  if (!ready) return <AbsoluteFill style={{ background: C.warm }} />;
  const sid = "mac";

  // ---- phase A: the hall + the comment (0 .. 180)
  const hallA = f < T.meanwhile[0];
  const camA = camAt(Math.min(f, 199));

  // ---- phase B: meanwhile (180 .. 218)
  const mw = meanwhileLayout();
  const mwOn = f >= T.meanwhile[0] && f < T.sheet[1] + 2;
  const mwPunch = f >= T.meanwhile[0] ? 1 + 0.08 * Math.exp(-(f - T.meanwhile[0]) / 3) : 1;
  const mwShake = T.meanwhile.reduce((y, h) => y + (f >= h && f < h + 7 ? 6 * Math.sin((f - h) * 2.4) * Math.exp(-(f - h) / 2.4) : 0), 0);

  // ---- phase C: the list (204 .. 344)
  const sy = sheetY(f);
  const [fa] = T.flight;
  const drop = keys(f, [[fa - 2, 0], [fa + 12, 2200, "drop"]]);
  const listOn = f >= T.sheet[0] && drop < 2190;
  const lc = listCam(Math.min(f, fa));
  const sheetVel = Math.abs(sheetY(f) - sheetY(f - 1));
  const dropVel = Math.abs(drop - keys(f - 1, [[fa - 2, 0], [fa + 12, 2200, "drop"]]));
  const sheetBlur = blur ? Math.min(28, (sheetVel + dropVel) * 0.12) : 0;

  // ---- phase D: the stage (326 .. 400)
  const stageOn = f >= fa - 2 && f < 402;
  const camD = camAt(Math.max(f, fa - 2));
  const out = T.out;
  const hallDown = keys(f, [[out[0] + 2, 0], [out[1] + 2, 2100, "exit"]]);
  const cardUp = keys(f, [[out[0], 0], [out[1], -1700, "exit"]]);
  const outBlur = blur ? Math.min(30, Math.abs(hallDown - keys(f - 1, [[out[0] + 2, 0], [out[1] + 2, 2100, "exit"]])) * 0.1) : 0;
  const hero = heroPose(f);
  const ding = T.ding;
  const ringU = clamp01((f - ding) / 16);
  const modNod = f >= ding && f < ding + 14 ? 14 * Math.sin(((f - ding) / 14) * Math.PI) : 0;

  // ---- phase E: payoff type + end card
  const tg = tagLayout();
  const tagOn = f >= T.tag[0] - 2 && f < T.end.head + 8;
  const riseUp = keys(f, [[T.tag[0] + 6, 70], [T.tag[0] + 22, 0, "overshoot"]]);
  const stop = tg.b.stop!;
  const L = endCardLayout();
  const endHead = layoutText(["Live Q&A", "and polls"], "h1", L.place.x + 0.75 * L.place.k, 336);

  return (
    <AbsoluteFill style={{ background: C.warm }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
        <defs>
          {sheetBlur > 0.5 ? <VBlur id={`${sid}-sb`} std={sheetBlur} /> : null}
          {outBlur > 0.5 ? <VBlur id={`${sid}-ob`} std={outBlur} /> : null}
        </defs>

        {/* ---------------- A: the hall under the camera, and the comment that swallows it */}
        {hallA ? (
          <g transform={camTransform(camA)}>
            <Hall f={f} ask handsOn spkTalk={f >= T.hook.bubble ? 1 : 0} />
          </g>
        ) : null}
        {f < T.sheet[1] + 1 ? <Comment f={f} sid={sid} /> : null}
        <Clock f={f} />

        {/* ---------------- B: meanwhile */}
        {mwOn ? (
          <g transform={`translate(90 ${mw.lay.baselines[0] + mwShake}) scale(${mwPunch}) translate(-90 ${-mw.lay.baselines[0]})`}>
            <TextBlock layout={{ ...mw.lay, lines: [mw.lay.lines[0]], baselines: [mw.lay.baselines[0]], lineWidths: [mw.lay.lineWidths[0]] }} frame={f} color={C.violet} />
            <TextBlock
              layout={{ ...mw.lay, lines: mw.lay.lines.slice(1), baselines: mw.lay.baselines.slice(1), lineWidths: mw.lay.lineWidths.slice(1) }}
              frame={f}
              color={C.violet}
              reveal={{ start: T.meanwhile[1] - 4, stagger: 4, dur: 7, by: "line" }}
            />
          </g>
        ) : null}

        {/* ---------------- D: the stage, revealed as the list drops away */}
        {stageOn ? (
          <g filter={outBlur > 0.5 ? `url(#${sid}-ob)` : undefined}>
            <g transform={`translate(0 ${hallDown})`}>
              <g transform={camTransform(camD)}>
                <Hall f={f} ask={false} handsOn={false} bob={1} modNod={modNod} spkTalk={f < T.shrink[1] ? 1 : 0} />
                {/* the stage screen's label */}
                <g>
                  <text x={PLATE.x + 44} y={PLATE.y + 100} fontFamily={FONT_STACK} fontSize={30} fontWeight={500} letterSpacing="0.2em" fill={C.violet400}
                    opacity={f >= ding ? 1 : 0}>
                    NOW ANSWERING
                  </text>
                </g>
              </g>
              <StageComment f={f} sid={sid} />
            </g>
          </g>
        ) : null}

        {/* ---------------- C: the list sheet swipes up over the comment */}
        {listOn ? (
          <g transform={`translate(0 ${sy + drop})`} filter={sheetBlur > 0.5 ? `url(#${sid}-sb)` : undefined}>
            <rect x={-20} y={0} width={W + 40} height={H + 2400} rx={72} fill={C.warm} />
            <g transform={`rotate(${lc.r} ${lc.ox} ${lc.oy}) translate(${lc.ox} ${lc.oy}) scale(${lc.s}) translate(${-lc.ox} ${-lc.oy})`}>
              <List f={Math.min(f, fa)} hideHero={f >= fa} sid={sid} />
            </g>
          </g>
        ) : null}
        <Risers f={f} />

        {/* the hero card in flight and on the stage screen */}
        {f >= fa && f < out[1] + 2 ? (
          <g transform={`translate(0 ${cardUp})`} filter={outBlur > 0.5 ? `url(#${sid}-ob)` : undefined}>
            {ringU > 0 && ringU < 1 ? (
              <rect
                x={hero.x - (CARD_W / 2) * hero.s - 40 * EASE.arrive(ringU)}
                y={hero.y - (CARD_H / 2) * hero.s - 40 * EASE.arrive(ringU)}
                width={CARD_W * hero.s + 80 * EASE.arrive(ringU)}
                height={CARD_H * hero.s + 80 * EASE.arrive(ringU)}
                rx={34 * hero.s + 40 * EASE.arrive(ringU)}
                fill="none"
                stroke={C.blue}
                strokeWidth={8 * (1 - ringU)}
              />
            ) : null}
            <g transform={`translate(${hero.x} ${hero.y}) rotate(${hero.r}) scale(${hero.s}) translate(${-CARD_W / 2} ${-CARD_H / 2})`}>
              <QCard i={HERO_Q} f={Math.min(f, fa)} look={{ top: true, dim: 0, glyph: "arrow", glyphPop: 1 }} cid={`${sid}-hroll`} />
            </g>
          </g>
        ) : null}

        {/* ---------------- E: payoff type */}
        {tagOn ? (
          <g>
            <TextBlock layout={{ ...tg.a, lines: tg.a.lines.slice(0, 2), baselines: tg.a.baselines.slice(0, 2), lineWidths: tg.a.lineWidths.slice(0, 2) }} frame={f} color={C.violet}
              reveal={{ start: T.tag[0], stagger: 3, dur: 9, by: "line" }} exit={{ start: T.typeOut, stagger: 2, dur: 8 }} />
            <g transform={`translate(0 ${riseUp})`}>
              <TextBlock layout={{ ...tg.a, lines: [tg.a.lines[2]], baselines: [tg.a.baselines[2]], lineWidths: [tg.a.lineWidths[2]] }} frame={f} color={C.violet}
                reveal={{ start: T.tag[0] + 6, dur: 10, by: "line", ease: "overshoot" }} exit={{ start: T.typeOut + 4, dur: 8 }} />
            </g>
            <TextBlock layout={tg.b} frame={f} color={C.violet} reveal={{ start: T.tag[1] - 3, stagger: 4, dur: 8, by: "line" }} exit={{ start: T.typeOut + 6, stagger: 2, dur: 8 }} />
            {f >= T.wait - 12 && f < T.end.heroDepart ? (
              <Dot x={stop.x} y={stop.y} r={stop.r} xf={dropLandAt(f, T.wait, fps, { fromPx: 360, unit: stop.r / 12.75 })} color={C.blue} />
            ) : null}
          </g>
        ) : null}

        {/* ---------------- end card */}
        {f >= T.end.head - 8 ? (
          <g>
            <TextBlock layout={endHead} frame={f} color={C.violet} reveal={{ start: T.end.head - 6, stagger: 3, dur: 9, by: "line" }} />
            <EndCard frame={f} fps={fps} beats={T.end.dots as [number, number, number]} heroFrom={stop} heroDepart={T.end.heroDepart} />
          </g>
        ) : null}
      </svg>
    </AbsoluteFill>
  );
};
