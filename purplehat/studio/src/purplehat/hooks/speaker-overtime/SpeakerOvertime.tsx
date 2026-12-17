/**
 * PheHook-speaker-overtime: "20 Minutes, They Said" (17.9 s, 1080 x 1920, 30 fps, 100 bpm).
 *
 * One idea: the speaker never stops, and the programme still lands lunch at 1:00 PM.
 *   hook     a huge speaker timer hits 0:00, the ground flicks to the alarm blue, and it ticks to "-0:01"
 *   setup    "Speaker was given 20 minutes." (the 20 gets struck through); the timer keeps running in the corner
 *   build    five cue cards slap onto the pile, each one more desperate, the camera pushing in on every slap;
 *            "LUNCH IS GETTING COLD" (its steam dwindling) while the timer speed-ramps to -8:12
 *   break    hard silence: "...and one final point." A single bass hit.
 *   payoff   whip pan to the split-flap programme board: Q&A trims, the panel and tea swap, LUNCH 1:00 stays put
 *            and gets pinned by the blue dot; "We plan for the speaker who doesn't stop." -> end card
 *
 * The blue dot is the through-line: the pin on LUNCH, the full stop, then the E dot of the PhE mark.
 * Sound: score.wav, made by score.py from timeline.json (the same file this reads).
 */
import React from "react";
import { AbsoluteFill, Html5Audio, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { EASE, clamp01, contactSquash, dropLandAt, keys, lerp, prog, settle, breathe } from "../../../phe/motion";
import { measure, layoutText, TextBlock, usePheFont, type TypeSpec } from "../../../phe/Type";
import { EndCard, endCardLayout } from "../../../phe/EndCard";
import { Dot } from "../../../phe/Dot";
import { matchDot, type DotGeom } from "../../../phe/Transitions";
import { Board, BOARD, TILE, pinGeom } from "./Board";
import { CARDS, Card, Hand, PILE, slapPose } from "./Cards";
import TL from "./timeline.json";
import scoreWav from "./score.wav";

export const SPEAKER_OVERTIME_FRAMES = TL.frames;
const W = 1080, H = 1920;
const HK = TL.hook, SU = TL.setup, BD = TL.board, PO = TL.payoff;

// ------------------------------------------------------------------ the clock

/** seconds over time (negative = still time left) */
function overSec(f: number) {
  if (f < HK.zero) return -1;
  if (f < HK.minus) return 0;
  return keys(f, [
    [HK.minus, 1],
    [SU.line, 2],
    [TL.cards[0], 47, "travel"],
    [TL.cards[1], 90, "travel"],
    [TL.cards[2], 165, "travel"],
    [TL.cards[3], 250, "travel"],
    [TL.cards[4], 330, "travel"],
    [TL.ramp[0], 345, "arrive"],
    [TL.ramp[1] - 5, 486, "drop"],
    [TL.ramp[1], 492, "arrive"],
    [TL.bass - 1, 492],
    [TL.bass, 493],
  ]);
}
function fmtClock(s: number) {
  const neg = s > 0;
  const a = Math.floor(Math.abs(s));
  return `${neg ? "-" : ""}${Math.floor(a / 60)}:${String(a % 60).padStart(2, "0")}`;
}

/** fixed-width cells so the digits never jump (tabular by construction) */
function cells(text: string, size: number) {
  const dw = Math.max(...[..."0123456789"].map((d) => measure(d, { size, lh: size, weight: 500, tracking: 0 })));
  const ws = [...text].map((ch) => (ch === ":" ? size * 0.34 : ch === "-" ? size * 0.5 : dw));
  const total = ws.reduce((a, b) => a + b, 0);
  let x = -total / 2;
  return { total, xs: ws.map((w) => { const c = x + w / 2; x += w; return c; }) };
}
const Digits: React.FC<{ text: string; size: number; color: string; xs?: number[]; weight?: number }> = ({ text, size, color, xs, weight = 500 }) => {
  const c = xs ?? cells(text, size).xs;
  return (
    <g>
      {[...text].map((ch, i) => (
        <text key={i} x={c[i]} y={0} textAnchor="middle" fill={color} fontFamily={FONT_STACK} fontWeight={weight} fontSize={size}>
          {ch === "-" ? "\u2212" : ch}
        </text>
      ))}
    </g>
  );
};

// ------------------------------------------------------------------ small helpers

const blurDef = (id: string, sx: number, sy: number) =>
  sx > 0.3 || sy > 0.3 ? (
    <filter id={id} x={-3000} y={-3000} width={9000} height={9000} filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB">
      <feGaussianBlur stdDeviation={`${sx.toFixed(2)} ${sy.toFixed(2)}`} />
    </filter>
  ) : null;
const useBlur = (id: string, sx: number, sy: number) => (sx > 0.3 || sy > 0.3 ? `url(#${id})` : undefined);

const shakeAt = (f: number, hits: number[], amp: (i: number) => number, rate = 2.6, decay = 3) =>
  hits.reduce((s, h, i) => s + (f >= h && f < h + 14 ? amp(i) * Math.sin((f - h) * rate) * Math.exp(-(f - h) / decay) : 0), 0);

const display = (size: number, weight = 500): TypeSpec => ({ size, lh: Math.round(size * 0.98), weight, tracking: -0.04 });
const fit = (lines: string[], maxW: number, max: number, weight = 500) => {
  let s = max;
  while (s > 60 && Math.max(...lines.map((l) => measure(l, display(s, weight)))) > maxW) s -= 2;
  return s;
};

// ------------------------------------------------------------------ geometry

const BIG = { cx: 540, cy: 930 };
const CHIP = { x: 664, y: 240, w: 326, h: 118, size: 74 };
const chipC = { x: CHIP.x + CHIP.w / 2, y: CHIP.y + CHIP.h / 2 };

function bigSize() {
  let s = 520;
  while (s > 120 && cells("-0:01", s).total > 900) s -= 4;
  return s;
}

/** payoff lines + the full-stop slot where the blue dot lands */
function payoffLayout() {
  const lines = ["We plan for the", "speaker who", "doesn't stop"];
  const S = fit(lines.map((l, i) => (i === 2 ? l + "." : l)), 880, 160);
  const spec = display(S);
  const lh = Math.round(S * 1.0);
  const b1 = Math.round(900 - ((lines.length - 1) * lh) / 2 + 0.36 * S);
  const lay = layoutText(lines, spec, 90, b1, { lh });
  const r = Math.round(S * 0.085);
  const end = 90 + lay.lineWidths[2] - spec.tracking * S;
  const stop: DotGeom = { x: end + S * 0.05 + r, y: lay.baselines[2] - r, r };
  return { S, spec, lay, lh, stop };
}

// ------------------------------------------------------------------ composition

export const PheHookSpeakerOvertime: React.FC<{ muted?: boolean; blur?: boolean }> = ({ muted = false, blur = true }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ready = usePheFont();
  if (!ready) return <AbsoluteFill style={{ background: C.warm }} />;
  const sid = "so";

  // ================================================================ hook (0 - 36)
  const S = bigSize();
  const blueOn = (f === HK.flicker[0] || f === HK.flicker[1] || f >= HK.blue) && f < HK.shrink[1];
  const shrink = prog(f, HK.shrink[0], HK.shrink[1] - HK.shrink[0], "travel");
  const hookZ = keys(f, [[0, 1.55], [6, 0.985, "drop"], [10, 1, "arrive"]]) + 0.08 * Math.exp(-Math.max(0, f - HK.minus) / 3) * (f >= HK.minus ? 1 : 0);
  const hookShake = shakeAt(f, [HK.zero, HK.minus], (i) => (i ? 16 : 6));
  const clockText = fmtClock(f < HK.zero ? -1 : overSec(f));
  // big digits layout: 4 chars ("0:00") centred, then the minus shoves in and the digits slide right
  const c4 = cells("0:00", S).xs, c5 = cells("-0:00", S).xs;
  const slide = prog(f, HK.minus - 3, 4, "arrive");
  const digitXs = (f < HK.minus - 3 ? c4 : c4.map((x, i) => lerp(x, c5[i + 1], slide)));
  const minusX = keys(f, [[HK.minus - 4, -900], [HK.minus, c5[0], "drop"], [HK.minus + 2, c5[0] - 14, "arrive"], [HK.minus + 6, c5[0], "pulse"]]);
  const minusBlur = f >= HK.minus - 4 && f < HK.minus ? 40 : 0;
  const fg = blueOn ? C.warm : C.violet;
  // the blue ground collapses into the corner chip
  const gr = {
    x: lerp(0, CHIP.x, shrink),
    y: lerp(0, CHIP.y, shrink),
    w: lerp(W, CHIP.w, shrink),
    h: lerp(H, CHIP.h, shrink),
    r: lerp(0, CHIP.h / 2, shrink),
  };
  const bigK = lerp(1, CHIP.size / S, shrink);
  const bigC = { x: lerp(BIG.cx, chipC.x, shrink), y: lerp(BIG.cy, chipC.y, shrink) };

  // ================================================================ chip (36 - 300)
  const rampSpeed = Math.abs(overSec(f) - overSec(f - 1));
  const chipBlur = blur && f >= TL.ramp[0] && f < TL.ramp[1] ? Math.min(16, rampSpeed * 1.1) : 0;
  const chipK = keys(f, [[TL.ramp[0], 1], [TL.ramp[1] - 4, 1.3, "travel"], [TL.ramp[1], 2.0, "drop"], [TL.ramp[1] + 8, 1.6, "arrive"], [TL.silence - 1, 1.6], [TL.silence, 1.25]]) + 0.22 * (f >= TL.bass ? Math.exp(-(f - TL.bass) / 4) : 0);
  const chipA = { x: CHIP.x + CHIP.w, y: CHIP.y };
  const chipRoll = chipBlur ? Math.sin(f * 2.1) * 6 : 0;

  // ================================================================ setup (36 - 90)
  const headS = fit(["Speaker was given"], 880, 112);
  const head = layoutText(["Speaker was given"], display(headS), 90, 600);
  const T20 = 640;
  const w20 = measure("20", display(T20, 500));
  const base20 = 1190;
  const twentyS = keys(f, [[SU.twenty - 4, 1.9], [SU.twenty, 0.95, "drop"], [SU.twenty + 3, 1.02, "arrive"], [SU.twenty + 8, 1, "pulse"]]);
  const minutesLay = layoutText(["minutes."], display(176), 98, base20 + 196);
  const strikeP = prog(f, SU.strike, 7, "pen");
  const setupOut = keys(f, [[SU.out[0], 0], [SU.out[1], -1500, "drop"]]);
  const setupVel = Math.abs(setupOut - keys(f - 1, [[SU.out[0], 0], [SU.out[1], -1500, "drop"]]));
  const setupShake = shakeAt(f, [SU.twenty, SU.strike], (i) => (i ? 6 : 18));

  // ================================================================ cards (84 - 270)
  const cardHits = TL.cards;
  let camZ = 1;
  cardHits.forEach((h, i) => (camZ += [0, 0.05, 0.05, 0.06, 0.07][i] * prog(f, h, 8, "arrive") + (f >= h ? 0.035 * Math.exp(-(f - h) / 3) : 0)));
  const rampZ = keys(f, [[TL.ramp[0], 1], [TL.ramp[1] - 3, 1.16, "drop"], [TL.ramp[1], 1.18, "arrive"]]);
  camZ *= rampZ;
  const cardShake = shakeAt(f, cardHits, (i) => 8 + 5 * i) + shakeAt(f, [TL.ramp[1]], () => 22);
  const focus = { x: PILE.x, y: PILE.y + 60 * prog(f, TL.ramp[0], TL.ramp[1] - TL.ramp[0], "travel") };
  const camT = `translate(${540} ${960 + cardShake}) scale(${camZ}) translate(${-focus.x} ${-focus.y})`;
  const rampBlur = blur && f >= TL.ramp[0] && f < TL.ramp[1] ? clamp01((f - TL.ramp[0]) / (TL.ramp[1] - TL.ramp[0])) ** 2 * 5 : 0;

  // ================================================================ silence + whip (270 - 306)
  const pan = keys(f, [[TL.whip[0], 0], [TL.whip[1] - 1, -1420, EASE.travel], [TL.whip[1] + 3, -1400, "arrive"]]);
  const panV = Math.abs(pan - keys(f - 1, [[TL.whip[0], 0], [TL.whip[1] - 1, -1420, EASE.travel], [TL.whip[1] + 3, -1400, "arrive"]]));
  const panBlur = blur ? Math.min(70, panV * 0.32) : 0;
  const capZ = 1 + 0.035 * prog(f, TL.silence, TL.whip[0] - TL.silence, "pulse") + 0.04 * (f >= TL.bass ? Math.exp(-(f - TL.bass) / 5) : 0);

  // ================================================================ board (295 - 380)
  const lunchY = BOARD.rowTop(3) + TILE.h / 2;
  const bz = 1 + 0.06 * prog(f, BD.push[0], BD.push[1] - BD.push[0], "travel");
  const boardOut = keys(f, [[PO.lines[0] - 6, 0], [PO.lines[0] + 2, -2100, "drop"]]);
  const boardOutV = Math.abs(boardOut - keys(f - 1, [[PO.lines[0] - 6, 0], [PO.lines[0] + 2, -2100, "drop"]]));
  const boardT = (fr: number) => {
    const z = 1 + 0.06 * prog(fr, BD.push[0], BD.push[1] - BD.push[0], "travel");
    const fy = lerp(960, lunchY, prog(fr, BD.push[0], BD.push[1] - BD.push[0], "travel"));
    return { z, fy };
  };
  const bt = boardT(f);
  const boardCam = `translate(${pan + 1400} ${boardOut}) translate(540 960) scale(${bz}) translate(-540 ${-bt.fy})`;
  // the pin: drops onto the ring on its beat, then stays in screen space while the board leaves
  const pin = pinGeom();
  const toBoardScreen = (fr: number, x: number, y: number) => {
    const b = boardT(fr);
    return { x: 540 + (x - 540) * b.z, y: 960 + (y - b.fy) * b.z };
  };
  const detach = PO.lines[0] - 6;
  const pinD = toBoardScreen(detach, pin.x, pin.y);
  const pinScreenGeom: DotGeom = { x: pinD.x, y: pinD.y, r: pin.r * boardT(detach).z };

  // ================================================================ payoff (378 - 432)
  const po = payoffLayout();

  // ================================================================ draw
  const end = endHead();
  return (
    <AbsoluteFill style={{ background: C.warm }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
        <defs>
          {blurDef(`${sid}-minus`, minusBlur, 0)}
          {blurDef(`${sid}-chip`, 0, chipBlur)}
          {blurDef(`${sid}-setup`, 0, blur ? Math.min(40, setupVel * 0.12) : 0)}
          {blurDef(`${sid}-ramp`, rampBlur * 0.5, rampBlur)}
          {blurDef(`${sid}-pan`, panBlur, 0)}
          {blurDef(`${sid}-bout`, 0, blur ? Math.min(50, boardOutV * 0.12) : 0)}
        </defs>

        {/* ---------------- hook: the huge timer */}
        {f < HK.shrink[1] ? (
          <g>
            {blueOn || shrink > 0 ? (blueOn ? <rect x={gr.x} y={gr.y} width={gr.w} height={gr.h} rx={gr.r} fill={C.blue} /> : null) : null}
            <g transform={`translate(${bigC.x} ${bigC.y + hookShake * (1 - shrink)}) scale(${hookZ * bigK}) translate(${-BIG.cx} ${-BIG.cy})`}>
              {shrink < 0.4 ? (
                <g opacity={1 - shrink / 0.4}>
                  <text x={540} y={BIG.cy - 0.36 * S - 86} textAnchor="middle" fill={fg} fontFamily={FONT_STACK} fontWeight={500} fontSize={34} letterSpacing="0.2em">
                    TIME LEFT
                  </text>
                  {/* run-down bar: empty */}
                  <rect x={540 - 330} y={BIG.cy + 0.36 * S + 70} width={660} height={14} rx={7} fill={blueOn ? "#4F84F0" : C.violet100} />
                  <text x={540} y={BIG.cy + 0.36 * S + 162} textAnchor="middle" fill={fg} fontFamily={FONT_STACK} fontWeight={500} fontSize={28} letterSpacing="0.2em">
                    KEYNOTE · DEMO CONFERENCE 2027
                  </text>
                </g>
              ) : null}
              <g transform={`translate(${BIG.cx} ${BIG.cy + 0.36 * S})`}>
                <Digits text={clockText.replace("-", "")} size={S} color={fg} xs={digitXs} />
                {f >= HK.minus - 4 ? (
                  <g filter={useBlur(`${sid}-minus`, minusBlur, 0)}>
                    <text x={minusX} y={0} textAnchor="middle" fill={fg} fontFamily={FONT_STACK} fontWeight={500} fontSize={S}>
                      {"\u2212"}
                    </text>
                  </g>
                ) : null}
              </g>
            </g>
          </g>
        ) : null}

        {/* ---------------- setup type */}
        {f >= SU.line - 2 && f < SU.out[1] ? (
          <g transform={`translate(0 ${setupOut + setupShake})`} filter={useBlur(`${sid}-setup`, 0, blur ? Math.min(40, setupVel * 0.12) : 0)}>
            <TextBlock layout={head} frame={f} color={C.violet} reveal={{ start: SU.line, stagger: 3, dur: 9, by: "word" }} />
            {f >= SU.twenty - 4 ? (
              <g transform={`translate(${90 + w20 / 2} ${base20 - T20 * 0.36}) scale(${twentyS}) translate(${-(90 + w20 / 2)} ${-(base20 - T20 * 0.36)})`}>
                <text x={78} y={base20} fill={C.violet} fontFamily={FONT_STACK} fontWeight={500} fontSize={T20} letterSpacing="-0.04em">
                  20
                </text>
              </g>
            ) : null}
            <TextBlock layout={minutesLay} frame={f} color={C.violet} reveal={{ start: SU.minutes, stagger: 2, dur: 8, by: "line" }} />
            {strikeP > 0 ? (
              <path d={`M 60 ${base20 - T20 * 0.3} L ${100 + w20} ${base20 - T20 * 0.42}`} fill="none" stroke={C.blue} strokeWidth={34} strokeLinecap="round" strokeDasharray={`${(w20 + 60) * strikeP} 4000`} />
            ) : null}
          </g>
        ) : null}

        {/* ---------------- cue cards */}
        {f >= TL.cards[0] - 7 && f < TL.silence ? (
          <g filter={useBlur(`${sid}-ramp`, rampBlur * 0.5, rampBlur)}>
            <g transform={camT}>
              {CARDS.map((d, i) => {
                const at = cardHits[i];
                if (f < at - 6) return null;
                const p = slapPose(f, at, i);
                const vb = blur ? Math.min(36, p.vy * 0.1) : 0;
                const id = `${sid}-card${i}`;
                return (
                  <g key={i}>
                    <defs>{blurDef(id, 0, vb)}</defs>
                    <g filter={useBlur(id, 0, vb)} transform={`translate(${PILE.x + d.dx} ${PILE.y + d.dy + p.y}) rotate(${d.rot + p.r}) scale(${p.s})`}>
                      <Card d={d} i={i} f={f} at={at} />
                      {i === CARDS.length - 1 || f < cardHits[i + 1] ? <Hand d={d} drop={i < CARDS.length - 1 ? keys(f, [[cardHits[i + 1] - 6, 0], [cardHits[i + 1], 900, "drop"]]) : keys(f, [[TL.ramp[1] - 14, 0], [TL.ramp[1] - 2, 1100, "drop"]])} /> : null}
                    </g>
                  </g>
                );
              })}
            </g>
          </g>
        ) : null}

        {/* ---------------- silence: the caption */}
        {f >= TL.silence && f < TL.whip[1] + 2 ? (
          <g transform={`translate(${pan} 0)`} filter={useBlur(`${sid}-pan`, panBlur, 0)}>
            <g transform={`translate(540 900) scale(${capZ}) translate(-540 -900)`}>
              <Caption f={f} />
            </g>
          </g>
        ) : null}

        {/* ---------------- the corner chip (screen space; leaves with the whip) */}
        {f >= HK.shrink[1] && f < TL.whip[1] + 2 ? (
          <g transform={`translate(${pan} 0)`} filter={useBlur(`${sid}-pan`, panBlur, 0)}>
            <g transform={`translate(${chipA.x} ${chipA.y}) scale(${chipK}) translate(${-chipA.x} ${-chipA.y})`}>
              <rect x={CHIP.x} y={CHIP.y} width={CHIP.w} height={CHIP.h} rx={CHIP.h / 2} fill={C.blue} />
              <g filter={useBlur(`${sid}-chip`, 0, chipBlur)}>
                <g transform={`translate(${chipC.x} ${chipC.y + CHIP.size * 0.36 + chipRoll})`}>
                  <Digits text={fmtClock(overSec(f))} size={CHIP.size} color={C.warm} />
                </g>
              </g>
            </g>
            <text x={chipA.x - CHIP.w * chipK - 22} y={chipA.y + (CHIP.h * chipK) / 2 + 9} textAnchor="end" fill={C.violet400} fontFamily={FONT_STACK} fontWeight={500} fontSize={24} letterSpacing="0.2em">
              TIME LEFT
            </text>
          </g>
        ) : null}

        {/* ---------------- the programme board */}
        {f >= TL.whip[0] && f < PO.lines[0] + 3 ? (
          <g filter={useBlur(`${sid}-bout`, 0, blur ? Math.min(50, boardOutV * 0.12) : 0)}>
            <g filter={useBlur(`${sid}-pan`, panBlur, 0)}>
              <g transform={boardCam}>
                <text x={90} y={380} fill={C.violet400} fontFamily={FONT_STACK} fontWeight={500} fontSize={28} letterSpacing="0.2em">
                  PROGRAMME · HALL A
                </text>
                <text x={88} y={436} fill={C.violet} fontFamily={FONT_STACK} fontWeight={500} fontSize={52} letterSpacing="-0.02em">
                  Demo Conference 2027
                </text>
                <Board f={f} sid={sid} />
                <BoardNote f={f} />
                {f >= BD.pin - 12 && f < detach ? <PinDot f={f} fps={fps} /> : null}
              </g>
            </g>
          </g>
        ) : null}

        {/* ---------------- payoff type */}
        {f >= PO.lines[0] - 3 && f < TL.end.dots[0] ? <Payoff f={f} po={po} sid={sid} /> : null}

        {/* the hero dot: pin -> full stop (EndCard takes it from heroDepart) */}
        {f >= detach && f < TL.end.heroDepart ? (() => {
          let g: DotGeom & { xf?: ReturnType<typeof matchDot>["xf"] };
          if (f < PO.hop[0]) g = pinScreenGeom;
          else if (f < PO.hop[1]) g = matchDot(f, fps, pinScreenGeom, po.stop, PO.hop[0], PO.hop[1], 220);
          else {
            const q = 0.32 * contactSquash(f, PO.hop[1], 3) + 0.3 * settle(f, PO.hop[1] + 3, fps);
            const k = f > PO.hop[1] + 12 ? breathe(f - PO.hop[1] - 12, fps, 0.08) : 1;
            g = { ...po.stop, xf: { x: 0, y: 0, sx: (1 + 0.75 * q) * k, sy: (1 - q) * k, o: 1 } };
          }
          return <Dot x={g.x} y={g.y} r={g.r} xf={g.xf} color={C.blue} />;
        })() : null}

        {/* ---------------- end card */}
        {f >= TL.end.heroDepart ? (
          <g>
            <TextBlock layout={end} frame={f} color={C.violet} reveal={{ start: TL.end.dots[0] - 6, stagger: 3, dur: 9, by: "line" }} />
            <EndCard frame={f} fps={fps} beats={TL.end.dots as [number, number, number]} heroFrom={po.stop} heroDepart={TL.end.heroDepart} />
          </g>
        ) : null}
      </svg>
      {muted ? null : <Html5Audio src={scoreWav} />}
    </AbsoluteFill>
  );
};

function endHead() {
  const L = endCardLayout();
  return layoutText(["Conferences", "& PCO"], "h1", L.place.x + 0.75 * L.place.k, 336);
}

// ------------------------------------------------------------------ pieces

const CAPTION = ["\u2026and", "one", "final", "point."];
const Caption: React.FC<{ f: number }> = ({ f }) => {
  const size = 150;
  const sp = display(size, 400);
  const space = measure(" ", sp);
  // two lines: "...and one" / "final point."
  const lines = [[0, 1], [2, 3]];
  const base0 = 900;
  return (
    <g>
      <text x={90} y={base0 - 190} fill={C.violet400} fontFamily={FONT_STACK} fontWeight={500} fontSize={28} letterSpacing="0.2em">
        SPEAKER, MINUTE 28
      </text>
      {lines.map((ws, li) => {
        let x = 90;
        return ws.map((wi) => {
          const word = CAPTION[wi];
          const w = measure(word, sp);
          const el =
            f >= TL.caption[wi] ? (
              <text key={wi} x={x} y={base0 + li * 164} fill={C.violet} fontFamily={FONT_STACK} fontWeight={400} fontSize={size} letterSpacing="-0.04em">
                {word}
              </text>
            ) : null;
          x += w + space;
          return el;
        });
      })}
    </g>
  );
};

const BoardNote: React.FC<{ f: number }> = ({ f }) => {
  const a = f < BD.pin ? "Keynote ran 8:12 over." : "Lunch: still 1:00 PM.";
  const pop = f >= BD.pin ? keys(f, [[BD.pin, 0.9], [BD.pin + 6, 1, "overshoot"]]) : 1;
  const y = BOARD.panel.y + BOARD.panel.h + 92;
  return (
    <g transform={`translate(90 ${y}) scale(${pop}) translate(-90 ${-y})`}>
      <text x={90} y={y} fill={C.violet} fontFamily={FONT_STACK} fontWeight={500} fontSize={56} letterSpacing="-0.02em">
        {a}
      </text>
    </g>
  );
};

const PinDot: React.FC<{ f: number; fps: number }> = ({ f, fps }) => {
  const p = pinGeom();
  const xf = dropLandAt(f, BD.pin, fps, { fromPx: 360, unit: p.r / 12.75 });
  return <Dot x={p.x} y={p.y} r={p.r} xf={xf} color={C.blue} />;
};

const Payoff: React.FC<{ f: number; po: ReturnType<typeof payoffLayout>; sid: string }> = ({ f, po, sid }) => {
  const punch = PO.lines.reduce((z, h) => z + 0.04 * Math.exp(-Math.max(0, f - h) / 4) * (f >= h ? 1 : 0), 0);
  const shake = PO.lines.reduce((y, h) => y + (f >= h && f < h + 8 ? 6 * Math.sin((f - h) * 2.3) * Math.exp(-(f - h) / 2.5) : 0), 0);
  const band = po.S * 1.2;
  return (
    <g transform={`translate(540 ${900 + shake}) scale(${1 + punch}) translate(-540 -900)`}>
      {po.lay.lines.map((line, i) => {
        const hit = PO.lines[i];
        if (f < hit - 3) return null;
        const y = po.lay.baselines[i];
        const dy = keys(f, [[hit - 3, band], [hit, 0, "drop"], [hit + 2, -8, "arrive"], [hit + 6, 0, "pulse"]]);
        const ex = prog(f, PO.out + i * 2, 8, "exit");
        if (ex >= 1) return null;
        return (
          <g key={i}>
            <defs>
              <clipPath id={`${sid}-po${i}`}>
                <rect x={-W} y={y - po.S * 0.98} width={3 * W} height={band} />
              </clipPath>
            </defs>
            <g clipPath={`url(#${sid}-po${i})`}>
              <text x={90} y={y + dy - ex * band} fill={C.violet} fontFamily={FONT_STACK} fontWeight={500} fontSize={po.S} letterSpacing={`${po.spec.tracking}em`}>
                {line}
              </text>
            </g>
          </g>
        );
      })}
    </g>
  );
};
