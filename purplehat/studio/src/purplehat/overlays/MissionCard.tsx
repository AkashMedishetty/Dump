/**
 * MissionCard: a game-style "mission" title card that sits over footage. PhE's own design system: DM Sans,
 * flat Violet / Night Ink / Warm White slabs, the brand dot as the status light. Not modelled on any game's
 * logo, typeface or artwork.
 *
 *   MISSION 03 chip (blinking status dot)        clock pill (running, tabular)
 *   Title slab (Violet on Warm White)
 *   Objective band (Warm White on Night Ink)
 *   ...footage...
 *   Checklist card: rows tick on their frames, progress bar, count
 *   "MISSION COMPLETE" stamp slams in; the status dot hops into it as the full stop.
 *
 * Works at 9:16 and 16:9 (layout switches on aspect). Times are frames of the composition (or of the
 * <Sequence> it sits in).
 */
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../../phe/tokens";
import { TextBlock, layoutText, measure, usePheFont } from "../../phe/Type";
import { Stroke, circlePath } from "../../phe/Stroke";
import { Dot, hopPose } from "../../phe/Dot";
import { prog, springAt } from "../../phe/motion";
import { Footage, OverlaySvg, SfxAt, useStage } from "./stage";
import { Digits, Slab, balance, T, Txt, digitsWidth, formatClock, parseClock, shake, tickPath, useUid } from "./parts";

export interface MissionItem {
  /** checklist line, sentence case */
  label: string;
  /** frame it ticks */
  at: number;
}

export type MissionCardProps = {
  /** footage under the card: a file in public/ (e.g. "loadin.mp4") or a URL. Omit for a transparent overlay. */
  clip?: string;
  /** seconds into the clip to start from */
  clipStart?: number;
  /** clip audio level 0..1 (default 0: muted) */
  clipVolume?: number;
  /** mission number shown in the chip, e.g. "03" */
  mission: string;
  /** chip word before the number (default "Mission") */
  kicker?: string;
  /** title, sentence case. Wraps automatically; "\n" forces a break. */
  title: string;
  /** one line under the title */
  objective?: string;
  /** label above the objective (default "Objective") */
  objectiveLabel?: string;
  /** checklist rows; each ticks on its frame */
  checklist?: MissionItem[];
  /** running clock: from -> to (HH:MM or HH:MM:SS), counts between inAt and completeAt (or the last tick) */
  timer?: { from: string; to: string; suffix?: string; label?: string };
  /** entrance frame (put it on a beat) */
  inAt?: number;
  /** frame the "mission complete" stamp lands; omit for no stamp */
  completeAt?: number;
  /** stamp text (default "Mission complete") */
  stampText?: string;
  /** exit start frame; omit to hold to the end */
  outAt?: number;
  /** cinematic bars top and bottom */
  letterbox?: boolean;
  /** play the template's own one-shot SFX (slam, ticks, stamp, exit) */
  sfx?: boolean;
  /** show safe zones (Studio only) */
  debug?: boolean;
};

export const missionDefaults: Required<Pick<MissionCardProps, "kicker" | "objectiveLabel" | "stampText" | "inAt" | "letterbox" | "sfx">> = {
  kicker: "Mission",
  objectiveLabel: "Objective",
  stampText: "Mission complete",
  inAt: 0,
  letterbox: true,
  sfx: true,
};

export const MissionCard: React.FC<MissionCardProps> = (props) => {
  const { clip, clipStart = 0, clipVolume = 0 } = props;
  return (
    <AbsoluteFill>
      {clip ? <Footage src={clip} startSec={clipStart} volume={clipVolume} /> : null}
      <MissionOverlay {...props} />
    </AbsoluteFill>
  );
};

/** The overlay alone (transparent), for stacking over your own footage layer. */
export const MissionOverlay: React.FC<MissionCardProps> = (p) => {
  usePheFont();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const S = useStage();
  const q = { ...missionDefaults, ...p };
  const f0 = q.inAt;
  const out = q.outAt;
  const items = q.checklist ?? [];
  const done = items.filter((it) => frame >= it.at).length;
  const lastTick = items.length ? Math.max(...items.map((i) => i.at)) : f0 + 60;
  const complete = q.completeAt;
  const clipA = useUid("mc-clock");

  // ------------------------------------------------------------ layout (design px)
  const X = S.safe.side;
  const bar = q.letterbox ? (S.portrait ? 150 : 104) : 0;
  const top = Math.max(S.safe.top + 16, bar + 32);
  const chipH = 76;
  const maxW = S.portrait ? S.w - 2 * S.safe.side : 860;
  const pad = 40;
  const titleSpec = S.portrait ? T.title : T.titleL;
  const titleLines = q.title.split("\n").flatMap((l) => balance(l, titleSpec, maxW - 2 * pad));
  // the card hugs the title (never narrower than 560)
  const cardW = Math.min(maxW, Math.max(560, Math.max(...titleLines.map((l) => measure(l, titleSpec) - titleSpec.tracking * titleSpec.size)) + 2 * pad + 8));
  const titleTop = top + chipH + 14;
  const title = layoutText(titleLines, titleSpec, X + pad, titleTop + pad + titleSpec.size * 0.72);
  const titleBottom = title.baselines[title.baselines.length - 1] + titleSpec.size * 0.24 + pad;
  const objLines = q.objective ? balance(q.objective, T.body, cardW - 2 * pad) : [];
  const objLabelBase = titleBottom + 30 + T.label.size * 0.72;
  const obj = layoutText(objLines, T.body, X + pad, objLabelBase + 18 + T.body.size * 0.9);
  const objBottom = objLines.length ? obj.baselines[obj.baselines.length - 1] + T.body.size * 0.3 + 30 : titleBottom;

  const rowH = 82, headH = 78, checkW = S.portrait ? 600 : 620;
  const checkH = items.length ? headH + items.length * rowH + 40 : 0;
  const checkBottom = S.h - Math.max(S.safe.bottom, bar + 32);
  const checkX = S.portrait ? X : S.w - S.safe.side - checkW;
  const checkTop = checkBottom - checkH;

  // clock pill (right aligned with the chip)
  const timer = q.timer;
  const t0 = timer ? parseClock(timer.from) : 0, t1 = timer ? parseClock(timer.to) : 0;
  const parts = timer && timer.from.split(":").length === 2 && t1 < 3600 && t0 < 3600 && !timer.suffix ? 2 : 3;
  const tEnd = complete ?? lastTick;
  const clockSec = t0 + (t1 - t0) * prog(frame, f0 + 6, Math.max(1, tEnd - f0 - 6), "travel");
  const clockText = formatClock(clockSec, parts as 2 | 3);
  const dW = timer ? digitsWidth(formatClock(t1, parts as 2 | 3), T.digits) : 0;
  const tLabel = (timer?.label ?? "Clock").toUpperCase();
  const tLabelW = measure(tLabel, T.label) - T.label.tracking * T.label.size;
  const suffix = timer?.suffix?.toUpperCase();
  const sufW = suffix ? measure(suffix, T.label) - T.label.tracking * T.label.size + 14 : 0;
  const clockW = 32 + tLabelW + 22 + dW + sufW + 32;
  const clockX = S.w - S.safe.side - clockW;

  // chip
  const chipText = `${q.kicker} ${p.mission}`.toUpperCase();
  const chipTextW = measure(chipText, T.label) - T.label.tracking * T.label.size;
  const chipW = 76 + chipTextW + 34;
  const dotHome = { x: X + 40, y: top + chipH / 2, r: 12 };

  // stamp: centred in the gap between the cards (portrait) or lower-left (landscape)
  const stampText = q.stampText.toUpperCase();
  const stampS = { ...T.label, size: 50, tracking: 0.12 };
  const stampTW = measure(stampText, stampS) - stampS.tracking * stampS.size;
  const stampW = stampTW + 60 + 32 + 60, stampH = 132;
  const stampCX = S.portrait ? S.w / 2 : X + stampW / 2 + 10;
  const stampCY = S.portrait ? (objBottom + checkTop) / 2 : S.h - Math.max(S.safe.bottom, bar + 32) - stampH / 2 - 10;
  const rot = -4 * (Math.PI / 180);
  const stampDotLocal = { x: -stampW / 2 + 60 + stampTW + 30, y: 14 };
  const stampDot = {
    x: stampCX + stampDotLocal.x * Math.cos(rot) - stampDotLocal.y * Math.sin(rot),
    y: stampCY + stampDotLocal.x * Math.sin(rot) + stampDotLocal.y * Math.cos(rot),
    r: 12,
  };

  // ------------------------------------------------------------ timing
  const o = (d: number) => (out === undefined ? undefined : out + d);
  const textExit = out === undefined ? undefined : { start: out, stagger: 1, dur: 6, ease: "exit" as const, dir: "down" as const };
  const k = shake(frame, complete);

  // status light: blinks like a REC light until the mission completes, then hops into the stamp
  let dot: React.ReactNode = null;
  const dotIn = springAt(frame, fps, f0 + 4, "overshoot");
  const dotOut = out === undefined ? 1 : 1 - prog(frame, out, 6, "exit");
  if (complete === undefined || frame < complete + 2) {
    const blink = ((frame - f0) % 24) < 16 || frame < f0 + 16;
    if (blink && frame >= f0 + 4) dot = <Dot x={dotHome.x} y={dotHome.y} r={dotHome.r * dotIn * dotOut} color={C.blue} anchor="center" />;
  } else {
    const h = hopPose(frame, fps, dotHome, stampDot, complete + 2, complete + 16, 150);
    dot = <Dot x={h.x} y={h.y} r={h.r * dotOut} xf={h.xf} color={C.blue} anchor="center" />;
  }

  // stamp
  let stamp: React.ReactNode = null;
  if (complete !== undefined && frame >= complete) {
    const sIn = prog(frame, complete, 7, "overshoot");
    const scale = 1.55 - 0.55 * sIn;
    const sOut = out === undefined ? 0 : prog(frame, out, 8, "exit");
    const sc = scale * (1 - sOut);
    if (sc > 0.01) {
      const ring = prog(frame, complete + 3, 12, "pen");
      stamp = (
        <g transform={`translate(${stampCX} ${stampCY}) rotate(-4) scale(${sc})`}>
          <rect x={-stampW / 2} y={-stampH / 2 + 10} width={stampW} height={stampH} rx={stampH / 2} fill={C.ink} />
          <rect x={-stampW / 2} y={-stampH / 2} width={stampW} height={stampH} rx={stampH / 2} fill={C.warm} />
          <Stroke d={capsuleCentre(stampW - 28, stampH - 28)} range={[0, ring]} width={6} color={C.violet} />
          <Txt x={-stampW / 2 + 60} y={stampS.size * 0.36} s={stampS} fill={C.violet}>{stampText}</Txt>
        </g>
      );
    }
  }

  // checklist rows
  const rows = items.map((it, i) => {
    const cy = checkTop + headH + i * rowH + rowH / 2;
    const cx = checkX + pad + 22;
    const r = 22;
    const ticked = frame >= it.at;
    const pop = springAt(frame, fps, it.at, "overshoot");
    const tick = prog(frame, it.at + 2, 8, "pen");
    const rowIn = f0 + 14 + i * 2;
    const ringDraw = prog(frame, rowIn, 10, "pen") * (out === undefined ? 1 : 1 - prog(frame, out + 2, 6, "travel"));
    const lay = layoutText([it.label], T.item, cx + r + 26, cy + T.item.size * 0.36);
    return (
      <g key={i}>
        {ringDraw > 0 ? <Stroke d={circlePath(cx, cy, r - 2)} range={[0, ringDraw]} width={4} color={C.violet200} /> : null}
        {ticked && ringDraw > 0 ? (
          <g>
            <circle cx={cx} cy={cy} r={r * Math.min(pop, 1.15) * (ringDraw >= 1 ? 1 : ringDraw)} fill={C.violet} />
            <Stroke d={tickPath(cx, cy, r)} range={[0, tick]} width={5} color={C.warm} />
          </g>
        ) : null}
        <TextBlock layout={lay} frame={frame} color={ticked ? C.violet : C.ink} reveal={{ start: rowIn + 2, dur: 12 }} exit={textExit} />
      </g>
    );
  });
  // progress bar: an eased step to each tick
  const progress = Math.min(1, items.reduce((v, it) => v + prog(frame, it.at, 10, "overshoot") / items.length, 0));
  const countText = `${done}/${items.length}`;

  // letterbox
  const barP = prog(frame, f0, 7, "enter") * (out === undefined ? 1 : 1 - prog(frame, out + 6, 8, "exit"));

  return (
    <>
      <OverlaySvg debug={q.debug}>
        {q.letterbox && barP > 0 ? (
          <g>
            <rect x={0} y={0} width={S.w} height={bar * barP} fill={C.ink} />
            <rect x={0} y={S.h - bar * barP} width={S.w} height={bar * barP} fill={C.ink} />
          </g>
        ) : null}
        <g transform={`translate(${k.x} ${k.y})`}>
          {/* chip */}
          <Slab x={X} y={top} w={chipW} h={chipH} r={chipH / 2} fill={C.warm} frame={frame} inAt={f0 + 1} dur={9} outAt={o(2)} outDur={8} drop={6} />
          <TextBlock layout={layoutText([chipText], T.label, X + 76, top + chipH / 2 + T.label.size * 0.36)} frame={frame} color={C.violet} reveal={{ start: f0 + 5, dur: 10 }} exit={textExit} />
          {/* clock */}
          {timer ? (
            <g>
              <Slab x={clockX} y={top} w={clockW} h={chipH} r={chipH / 2} fill={C.warm} frame={frame} inAt={f0 + 3} dur={9} outAt={o(2)} outDur={8} from="right" drop={6} />
              <TextBlock layout={layoutText([tLabel], T.label, clockX + 32, top + chipH / 2 + T.label.size * 0.36)} frame={frame} color={C.violet400} reveal={{ start: f0 + 8, dur: 10 }} exit={textExit} />
              {frame >= f0 + 9 && (out === undefined || frame < out + 6) ? (
                <g transform={`translate(0 ${out !== undefined ? 60 * prog(frame, out, 6, "exit") : (1 - prog(frame, f0 + 9, 10, "enter")) * 60})`}>
                  <Digits x={clockX + 32 + tLabelW + 22} y={top + chipH / 2 + T.digits.size * 0.36} text={clockText} s={T.digits} fill={C.violet} clipId={clipA} />
                </g>
              ) : null}
              {suffix ? <TextBlock layout={layoutText([suffix], T.label, clockX + 32 + tLabelW + 22 + dW + 14, top + chipH / 2 + T.label.size * 0.36)} frame={frame} color={C.violet400} reveal={{ start: f0 + 10, dur: 10 }} exit={textExit} /> : null}
            </g>
          ) : null}
          {/* title slab + objective band */}
          <Slab x={X} y={titleTop} w={cardW} h={titleBottom - titleTop} fill={C.warm} frame={frame} inAt={f0 + 3} dur={11} outAt={o(2)} outDur={8} drop={objLines.length ? 0 : 8} />
          <TextBlock layout={title} frame={frame} color={C.violet} reveal={{ start: f0 + 6, stagger: 3, dur: 13 }} exit={textExit} />
          {objLines.length ? (
            <g>
              <Slab x={X} y={titleBottom} w={cardW} h={objBottom - titleBottom} fill={C.violet} frame={frame} inAt={f0 + 7} dur={10} outAt={o(2)} outDur={8} from="top" drop={8} />
              <TextBlock layout={layoutText([q.objectiveLabel.toUpperCase()], T.label, X + pad, objLabelBase)} frame={frame} color={C.violet200} reveal={{ start: f0 + 10, dur: 10 }} exit={textExit} />
              <TextBlock layout={obj} frame={frame} color={C.warm} reveal={{ start: f0 + 12, stagger: 3, dur: 12 }} exit={textExit} />
            </g>
          ) : null}
          {/* checklist */}
          {items.length ? (
            <g>
              <Slab x={checkX} y={checkTop} w={checkW} h={checkH} fill={C.warm} frame={frame} inAt={f0 + 9} dur={11} outAt={o(4)} outDur={8} drop={8} />
              <TextBlock layout={layoutText(["CHECKLIST"], T.label, checkX + pad, checkTop + 52)} frame={frame} color={C.violet400} reveal={{ start: f0 + 12, dur: 10 }} exit={textExit} />
              <TextBlock layout={layoutText([countText], { ...T.label, tracking: 0.04 }, checkX + checkW - pad - measure(countText, { ...T.label, tracking: 0.04 }), checkTop + 52)} frame={frame} color={C.violet} reveal={{ start: f0 + 12, dur: 10 }} exit={textExit} />
              {rows}
              <Slab x={checkX} y={checkBottom - 10} w={checkW} h={10} fill={C.violet100} frame={frame} inAt={f0 + 14} dur={10} outAt={o(2)} />
              {progress > 0 ? <Slab x={checkX} y={checkBottom - 10} w={checkW * progress} h={10} fill={C.violet} frame={frame} inAt={f0} dur={1} outAt={o(2)} /> : null}
            </g>
          ) : null}
          {stamp}
        </g>
        {dot}
      </OverlaySvg>
      {q.sfx ? (
        <>
          <SfxAt name="slam" at={f0} volume={0.8} />
          {items.map((it, i) => <SfxAt key={i} name="tick" at={it.at} volume={0.7} />)}
          {complete !== undefined ? <SfxAt name="stamp" at={complete} /> : null}
          {out !== undefined ? <SfxAt name="out" at={out} volume={0.6} /> : null}
        </>
      ) : null}
    </>
  );
};

/** centre line of a capsule w x h centred at 0,0, starting at the left end, clockwise */
function capsuleCentre(w: number, h: number) {
  const r = h / 2, x0 = -w / 2 + r, x1 = w / 2 - r;
  return `M${-w / 2} 0A${r} ${r} 0 0 1 ${x0} ${-r}L${x1} ${-r}A${r} ${r} 0 0 1 ${x1} ${r}L${x0} ${r}A${r} ${r} 0 0 1 ${-w / 2} 0`;
}

// ------------------------------------------------------------ demo

/** Demo props: the brief's example mission over placeholder footage (frames at 30 fps, 120 bpm = 15 frames/beat). */
export const missionDemoProps: MissionCardProps = {
  clip: "overlays/placeholder.mp4",
  mission: "03",
  title: "Load-in before 6 AM",
  objective: "Rig, power and dress the hall before the doors open.",
  checklist: [
    { label: "Truss flown", at: 30 },
    { label: "LED wall live", at: 45 },
    { label: "Sound checked", at: 60 },
    { label: "Stage dressed", at: 75 },
  ],
  timer: { from: "04:52:00", to: "05:47:00", suffix: "AM", label: "Clock" },
  inAt: 0,
  completeAt: 90,
  outAt: 150,
  letterbox: true,
  sfx: true,
};
export const MISSION_DEMO_FRAMES = 180;
