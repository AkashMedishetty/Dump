/**
 * PheReel2027W04: "Doors" (PhE reels 2027, week 4, Show Call · 01). 1080 x 1920, 30 fps, 20 s, 120 bpm.
 *
 * The last ten seconds before doors, called the way a stage manager calls them, in real time: the show clock runs
 * 19:29:50 -> 19:30:00. One Electric Blue dot is the cue light. It blinks beside STANDBY, hops into Q1's toggle,
 * and on every second downbeat it switches a cue on (GO), then hops down to stand by on the next one, leaving a
 * violet knob behind. At 19:30:00 every toggle is on; the cue sheet opens down the middle like a pair of doors and
 * the cue light lands as the full stop of "Doors." Then "You will never hear the call." and the logo.
 *
 * Warm White ground throughout, flat colour, Violet type and strokes, one accent dot (plus the logo's own three).
 * Timing lives in ./timeline.ts (shared with the score). `cover` renders the grid cover (reel-cover template p.58).
 */
import React from "react";
import { Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import {
  C,
  Capsule,
  Dot,
  EASE,
  EndCard,
  FONT_STACK,
  Label,
  PheFrame,
  PheLogo,
  REST,
  SAFE,
  Stroke,
  TextBlock,
  ToggleField,
  anticipation,
  colX,
  contactSquash,
  endCardTimes,
  hopPose,
  keys,
  knobX,
  layoutText,
  lerp,
  linePath,
  measure,
  placeLogo,
  prog,
  restPose,
  settle,
  squash,
  toggleAnim,
  usePheFont,
  type TypeSpec,
} from "../../../phe";
import { CUES, TL } from "./timeline";

export { DURATION as PHE_REEL_2027_W04_FRAMES, FPS as PHE_REEL_2027_W04_FPS } from "./timeline";

const LEFT = SAFE.side; // 90
const RIGHT = 1080 - SAFE.side; // 990
const HEADER_BASE = 300;

// ------------------------------------------------------------------ the show clock (tabular, digit by digit)

/** the clock is set once at this size and scaled as a whole (so it never reflows) */
const CLOCK_SPEC: TypeSpec = { size: 216, lh: 216, weight: 500, tracking: -0.02 };
const CLOCK_HOOK = { x: LEFT, base: 904, k: 1 };
const CLOCK_LIST = { x: LEFT, base: 456, k: 136 / 216 };

/** the cue sheet: a rule under the clock, then five rows */
const RULE0 = 528;
const ROW_H = 168;
const CONTENT_X = colX(1); // 244: dept + cue text column
const CAP_W = 124;
const CAP_H = 64;
const CAP_RING = 6;
const KR = 19; // knob radius = the cue light's radius
const ROW_SPEC: TypeSpec = { size: 56, lh: 64, weight: 500, tracking: -0.012 };

const row = (i: number) => {
  const top = RULE0 + i * ROW_H;
  const textBase = top + 128;
  const cy = textBase - 20;
  const cx = RIGHT - CAP_W / 2;
  return {
    top,
    labelBase: top + 56,
    textBase,
    cap: { cx, cy },
    off: { x: knobX(cx, CAP_W, CAP_H, 0), y: cy, r: KR },
    on: { x: knobX(cx, CAP_W, CAP_H, 1), y: cy, r: KR },
  };
};

/** hook: the cue light beside STANDBY */
const STANDBY_BASE = 1008;
const BULLET = { x: LEFT + KR, y: STANDBY_BASE - 11, r: KR };

/** "Doors." */
const DOORS_SPEC: TypeSpec = { size: 264, lh: 264, weight: 500, tracking: -0.04 };
const DOORS_BASE = 872;
const LINE_BASE = 1008;

type G = { x: number; y: number; r: number };

const fmt = (sec: number) => {
  const h = Math.floor(sec / 3600) % 24, m = Math.floor(sec / 60) % 60, s = sec % 60;
  const p = (n: number) => String(n).padStart(2, "0");
  return `${p(h)}:${p(m)}:${p(s)}`;
};
/** the clock reading at a frame: real time from 19:29:50, holds at 19:30:00 */
const clockAt = (frame: number) => TL.clockStart + Math.min(10, Math.max(0, Math.floor(frame / 30)));

let clipN = 0;
const useClip = (p: string) => React.useState(() => `w04-${p}-${++clipN}`)[0];

/** One character cell of the clock: rolls up (odometer) from `from` to `to` with progress p, clipped to its band. */
const RollCell: React.FC<{ cx: number; from: string; to: string; p: number; s: TypeSpec }> = ({ cx, from, to, p, s }) => {
  const id = useClip("cell");
  const D = s.size; // a full em: the outgoing figure clears the band before the incoming one shows
  const txt = (ch: string, y: number) => (
    <text x={cx} y={y} textAnchor="middle" fill={C.violet} fontFamily={FONT_STACK} fontWeight={s.weight} fontSize={s.size} style={{ fontFeatureSettings: '"tnum" 1' }}>
      {ch}
    </text>
  );
  if (p <= 0 || from === to) return txt(from === to || p <= 0 ? from : to, 0);
  if (p >= 1) return txt(to, 0);
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <rect x={cx - s.size * 0.5} y={-s.size * 0.8} width={s.size} height={s.size * 0.86} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>
        {txt(from, -p * D)}
        {txt(to, (1 - p) * D)}
      </g>
    </g>
  );
};

/** cell geometry of "19:29:50" at CLOCK_SPEC, local x from 0 (left of the first figure) */
function clockCells() {
  const s = CLOCK_SPEC;
  let fig = 0;
  for (let d = 0; d <= 9; d++) fig = Math.max(fig, measure(String(d), { ...s, tracking: 0 }));
  fig = fig * 0.93 + s.tracking * s.size; // tabular, but set close (a clock face, not a spreadsheet)
  const col = measure(":", { ...s, tracking: 0 }) * 0.72;
  const xs: number[] = [];
  let x = 0;
  for (let i = 0; i < 8; i++) {
    const w = i === 2 || i === 5 ? col : fig;
    xs.push(x + w / 2);
    x += w;
  }
  return { xs, width: x, fig };
}

const Clock: React.FC<{ frame: number; x: number; base: number; k: number }> = ({ frame, x, base, k }) => {
  const { xs } = clockCells();
  const now = fmt(clockAt(frame));
  // a second turns over on every 30th frame: the changed figures roll, right to left, landing on the beat
  const tick = Math.round(frame / 30) * 30;
  const before = fmt(clockAt(tick - 1));
  const after = fmt(clockAt(tick));
  const rolling = frame >= tick - 8 && frame < tick + 16 && before !== after;
  // the leading 1 sits centred in a wide tabular cell: pull its ink onto the margin optically
  const ox = -(xs[0] - CLOCK_SPEC.size * 0.13);
  return (
    <g transform={`translate(${x + ox * k} ${base}) scale(${k})`}>
      {xs.map((cx, i) => {
        if (!rolling) return <RollCell key={i} cx={cx} from={now[i]} to={now[i]} p={1} s={CLOCK_SPEC} />;
        const stag = (7 - i) * 1; // the seconds land on the tick, the tens and minutes follow a frame apart
        const p = prog(frame, tick - 8 + stag, 8, "enter");
        return <RollCell key={i} cx={cx} from={before[i]} to={after[i]} p={p} s={CLOCK_SPEC} />;
      })}
    </g>
  );
};

// ------------------------------------------------------------------ helpers

/** cue-light pulse: 1 -> 1.25 -> 1 (guidelines p.40), sine */
const pulse = (frame: number, at: number, dur = 10, amp = 0.25) => {
  const u = (frame - at) / dur;
  return u >= 0 && u <= 1 ? 1 + amp * Math.sin(Math.PI * EASE.pulse(u)) : 1;
};

/** when each cue's standby starts (the dot lands in its toggle) */
const landAt = (i: number) => (i === 0 ? TL.landQ1 : TL.go[i - 1] + TL.hopOff + TL.hopDur);

/** the doors: each half's outward shift in px (a breath inward, then the swing) */
const doorShift = (frame: number) =>
  keys(frame, [
    [TL.split, 0],
    [TL.split + TL.splitDur, 640, EASE.travel],
  ]);

// ------------------------------------------------------------------ the composition

export const PheReel2027W04: React.FC<{ muted?: boolean; debug?: boolean | "force"; cover?: boolean }> = ({ muted = false, debug = false, cover = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();
  if (cover) return <Cover debug={debug} />;

  const T = endCardTimes(TL.beats, fps);
  const END_MOUNT = Math.min(TL.heroDepart, Math.floor(T.strokesStart));
  const doors = layoutText(["Doors."], DOORS_SPEC, LEFT - 0.045 * DOORS_SPEC.size, DOORS_BASE, { stop: "dot" });
  const stop: G = doors.stop ?? { x: 800, y: DOORS_BASE - 16, r: 16 };
  const line = layoutText(["You will never", "hear the call."], "h2", LEFT - 2, LINE_BASE);
  const rows = CUES.map((_, i) => row(i));

  // ------------------------------------------------------------ the cue light (one object, every scene)
  let hero: React.ReactNode = null;
  if (frame < TL.hopIn) {
    const k = TL.blinks.reduce((acc, f) => acc * pulse(frame, f), 1);
    const a = anticipation(frame, TL.hopIn, 5, 0.2);
    hero = <Dot x={BULLET.x} y={BULLET.y} r={BULLET.r} xf={{ sx: k * (1 + 0.75 * a), sy: k * (1 - a) }} />;
  } else if (frame < TL.landQ1) {
    const h = hopPose(frame, fps, BULLET, rows[0].off, TL.hopIn, TL.landQ1, 110);
    hero = <Dot x={h.x} y={h.y} r={h.r} xf={h.xf} />;
  } else if (frame < TL.split) {
    // which cue owns the dot right now
    let i = 0;
    for (let j = 0; j < 5; j++) if (frame >= landAt(j)) i = j;
    const R = rows[i];
    const g = TL.go[i];
    const depart = g + TL.hopOff;
    if (i < 4 && frame >= depart) {
      // hop down to the next cue's toggle (stand by)
      const h = hopPose(frame, fps, R.on, rows[i + 1].off, depart, depart + TL.hopDur, 22);
      hero = <Dot x={h.x} y={h.y} r={h.r} xf={h.xf} />;
    } else if (frame < g - TL.travel) {
      // standing by: lands (squash + jelly), blinks on the beat before the call, gathers itself to go
      const land = landAt(i);
      const q = 0.3 * contactSquash(frame, land, 4) + 0.28 * settle(frame, land + 4, fps);
      const k = i > 0 ? pulse(frame, g - 20) : 1;
      const a = anticipation(frame, g - TL.travel, 4, 0.14);
      hero = <Dot x={R.off.x} y={R.off.y} r={KR} anchor="center" xf={{ sx: (1 + 0.75 * q - a) * k, sy: (1 - q + a * 0.75) * k }} />;
    } else {
      // GO: the knob travels and switches the toggle on, squashes against the end, settles, then gathers to hop
      const tog = toggleAnim(frame, fps, { drawAt: -100, onAt: g - TL.travel, onDur: TL.travel });
      const x = lerp(R.off.x, R.on.x, tog.on);
      const a = i < 4 ? anticipation(frame, depart, 4, 0.2) : 0;
      // after doors (Q5), the knobs pulse up the column: Q5 first
      const k = i === 4 ? pulse(frame, TL.ripple, 10, 0.2) : 1;
      const xf = tog.knobXf;
      const sx = ((xf.sx ?? 1) + 0.75 * a) * k, sy = ((xf.sy ?? 1) - a) * k;
      hero = <Dot x={x} y={R.off.y} r={KR} anchor="center" xf={{ sx, sy }} />;
    }
  } else if (frame < END_MOUNT) {
    if (frame < TL.stopLand) {
      const h = hopPose(frame, fps, rows[4].on, stop, TL.split, TL.stopLand, 240);
      hero = <Dot x={h.x} y={h.y} r={h.r} xf={h.xf} />;
    } else {
      const q = 0.32 * contactSquash(frame, TL.stopLand, 4) + 0.3 * settle(frame, TL.stopLand + 4, fps);
      const k = TL.breaths.reduce((acc, f) => acc * pulse(frame, f, 14, 0.18), 1);
      const s = squash(q);
      hero = <Dot x={stop.x} y={stop.y} r={stop.r} xf={{ ...REST, sx: s.sx * k, sy: s.sy * k }} />;
    }
  }

  // ------------------------------------------------------------ the sheet (drawn twice when the doors open)
  const clockU = prog(frame, TL.build, TL.buildDur, "travel");
  const clock = (
    <Clock
      frame={frame}
      x={lerp(CLOCK_HOOK.x, CLOCK_LIST.x, clockU)}
      base={lerp(CLOCK_HOOK.base, CLOCK_LIST.base, clockU)}
      k={lerp(CLOCK_HOOK.k, CLOCK_LIST.k, clockU)}
    />
  );

  const header = (
    <g>
      <Label text="Show call · 01" x={LEFT} baseline={HEADER_BASE} frame={frame} />
      <Label text="Doors 19:30" x={RIGHT} anchor="end" baseline={HEADER_BASE} frame={frame} />
    </g>
  );

  const standby = frame < TL.standbyOut + 12 ? (
    <Label text="Standby" x={BULLET.x + KR + 22} baseline={STANDBY_BASE} frame={frame} exit={{ start: TL.standbyOut, dur: 8, dir: "up" }} />
  ) : null;

  const b0 = TL.build + 2; // the sheet builds bottom-up, following the clock as it rises out of the way
  const rules = [0, 1, 2, 3, 4, 5].map((j) => {
    const y = RULE0 + j * ROW_H;
    const d = prog(frame, b0 + (5 - j) * 2.6, 14, "draw");
    return <Stroke key={j} d={linePath(LEFT, y, RIGHT, y)} draw={d} width={2} color={j === 0 ? C.violet : C.violet200} cap="butt" />;
  });

  const sheetRows = CUES.map((c, i) => {
    const R = rows[i];
    const r0 = b0 + 3 + (4 - i) * 2.6; // row reveal, bottom-up
    const q = layoutText([c.q], ROW_SPEC, LEFT - 2, R.textBase);
    const t = layoutText([c.text], ROW_SPEC, CONTENT_X - 2, R.textBase);
    const g = TL.go[i];
    const sbIn = landAt(i) + 1; // the landing calls the standby
    // knob: outline at off until the cue light lands; hidden while the light is in it; violet and on once it leaves
    const occupied = frame >= landAt(i) && frame < (i < 4 ? g + TL.hopOff : TL.split);
    const done = frame >= (i < 4 ? g + TL.hopOff : TL.split);
    // the done knobs pulse up the column at doors (Q4 first, Q1 last)
    // the violet knob pops in only once the cue light has cleared it (no blue-on-violet overlap)
    const pop = i < 4 ? prog(frame, g + TL.hopOff + 4, 9, "overshoot") : 1;
    const rk = (done ? pulse(frame, TL.ripple + (5 - i) * 2.5, 10, 0.2) : 1) * pop;
    return (
      <g key={i}>
        <Label text={c.dept} x={CONTENT_X} baseline={R.labelBase} frame={frame} reveal={{ start: r0 + 2, dur: 12 }} />
        <TextBlock layout={q} frame={frame} reveal={{ start: r0, dur: 14 }} />
        <TextBlock layout={t} frame={frame} reveal={{ start: r0 + 1, dur: 14 }} />
        {frame < g + 2 ? (
          <Label text="Standby" x={RIGHT} anchor="end" baseline={R.labelBase} frame={frame} reveal={{ start: sbIn, dur: 10 }} exit={{ start: g - 7, dur: 5, dir: "up" }} />
        ) : null}
        {frame >= g - 2 ? <Label text="Go" x={RIGHT} anchor="end" baseline={R.labelBase} frame={frame} reveal={{ start: g - 2, dur: 8, ease: "overshoot" }} trackFrom={0.6} /> : null}
        <Capsule
          cx={R.cap.cx}
          cy={R.cap.cy}
          w={CAP_W}
          h={CAP_H}
          ring={CAP_RING}
          draw={prog(frame, r0 - 2, 12, "draw")}
          on={done ? 1 : 0}
          knobR={KR}
          knobFill={done ? 1 : 0}
          knobColor={C.violet}
          knobXf={{ sx: rk, sy: rk }}
          hideKnob={occupied || prog(frame, r0 - 2, 12, "draw") < 0.7}
        />
      </g>
    );
  });

  const sheet = (
    <g>
      {header}
      {clock}
      {frame >= b0 ? rules : null}
      {frame >= b0 ? sheetRows : null}
    </g>
  );

  // the doors: the sheet splits down the middle and both halves swing out
  const d = doorShift(frame);
  const leftId = "w04-door-l", rightId = "w04-door-r";
  const sheetLayer =
    frame < TL.split ? (
      sheet
    ) : frame < TL.split + TL.splitDur ? (
      <g>
        <defs>
          <clipPath id={leftId}>
            <rect x={-700} y={0} width={1240} height={1920} />
          </clipPath>
          <clipPath id={rightId}>
            <rect x={540} y={0} width={1240} height={1920} />
          </clipPath>
        </defs>
        <g transform={`translate(${-d} 0)`}>
          <g clipPath={`url(#${leftId})`}>{sheet}</g>
        </g>
        <g transform={`translate(${d} 0)`}>
          <g clipPath={`url(#${rightId})`}>{sheet}</g>
        </g>
      </g>
    ) : null;

  // ------------------------------------------------------------ "Doors." and the line
  const doorsWord =
    frame >= TL.split + 2 && frame < TL.exitAt + 20 ? (
      <TextBlock layout={doors} frame={frame} reveal={{ start: TL.split + 7, dur: 14, ease: "enter" }} exit={{ start: TL.exitAt + 4, dur: 10, ease: "drop", dir: "down" }} />
    ) : null;
  const lineBlock =
    frame >= TL.line1 && frame < TL.exitAt + 20 ? (
      <TextBlock
        layout={line}
        frame={frame}
        reveal={{ start: TL.line1, stagger: TL.line2 - TL.line1, dur: 15, by: "line" }}
        exit={{ start: TL.exitAt, stagger: 3, dur: 10, ease: "drop", dir: "down", by: "line" }}
      />
    ) : null;

  return (
    <PheFrame ground="warm" debug={debug} html={muted ? null : <Html5Audio src={staticFile("phe/reels2027/w04.wav")} />}>
      {sheetLayer}
      {standby}
      {doorsWord}
      {lineBlock}
      {hero}
      {frame >= END_MOUNT ? <EndCard frame={frame} fps={fps} beats={TL.beats} heroFrom={stop} heroDepart={TL.heroDepart} /> : null}
    </PheFrame>
  );
};

// ------------------------------------------------------------------ grid cover (guidelines p.58, reel-cover template)

const Cover: React.FC<{ debug?: boolean | "force" }> = ({ debug }) => {
  usePheFont();
  const big: TypeSpec = { size: 400, lh: 400, weight: 500, tracking: -0.04 };
  const num = layoutText(["04"], big, LEFT - 0.03 * big.size, 744);
  // tracker: 52 Fridays in two rows of 26; past weeks filled, this week in the accent, the rest outlined
  const rows = 2, perRow = 26, trR = 6, curR = 11, week = 4;
  const tx0 = LEFT + curR, tx1 = RIGHT - trR, ty0 = 846, tdy = 40;
  const tracker: React.ReactNode[] = [];
  for (let i = 0; i < rows * perRow; i++) {
    const r = Math.floor(i / perRow), c = i % perRow;
    const x = lerp(tx0, tx1, c / (perRow - 1)), y = ty0 + r * tdy;
    tracker.push(
      i === week - 1 ? (
        <circle key={i} cx={x} cy={y} r={curR} fill={C.blue} />
      ) : i < week - 1 ? (
        <circle key={i} cx={x} cy={y} r={trR} fill={C.violet} />
      ) : (
        <circle key={i} cx={x} cy={y} r={trR - 1.25} fill="none" stroke={C.violet} strokeWidth={2.5} />
      ),
    );
  }
  const title = layoutText(["Ten seconds", "before doors."], "h1", LEFT - 4, 1030);
  // the figure: five toggles, all on (the cue sheet at 19:30:00)
  const fig: React.ReactNode[] = [];
  for (let i = 0; i < 5; i++) {
    const cy = 1226 + i * 56, cx = RIGHT - 50;
    fig.push(<Capsule key={i} cx={cx} cy={cy} w={100} h={40} ring={4.5} on={1} knobFill={1} knobR={12} knobColor={C.violet} />);
    fig.push(<Stroke key={"r" + i} d={linePath(LEFT + 520, cy, RIGHT - 124, cy)} width={2} color={C.violet200} cap="butt" />);
  }
  const mark = placeLogo("mark", { width: 176, left: LEFT, top: 1500 });
  const markBox = { x: 0, y: 1440, w: 1080, h: 200 };
  const foot: TypeSpec = { size: 32, lh: 40, weight: 400, tracking: 0 };
  const ft = "New every Friday";
  return (
    <PheFrame ground="warm" debug={debug}>
      <ToggleField x={0} y={0} w={1080} h={246} u={66} accent={false} seed={14} exclude={[]} color={C.violet200} />
      <ToggleField x={0} y={1700} w={1080} h={220} u={66} accent={false} seed={8} exclude={[markBox]} color={C.violet200} />
      <Label text="Show call · 01" x={LEFT} baseline={368} frame={0} />
      <Label text="Week 04 of 52" x={RIGHT} anchor="end" baseline={368} frame={0} />
      <TextBlock layout={num} frame={0} />
      {tracker}
      <TextBlock layout={title} frame={0} />
      {fig}
      <PheLogo place={mark} pose={restPose()} />
      <text x={RIGHT - measure(ft, foot)} y={1562} fill={C.ink} fontFamily={FONT_STACK} fontSize={foot.size} fontWeight={foot.weight}>
        {ft}
      </text>
    </PheFrame>
  );
};

