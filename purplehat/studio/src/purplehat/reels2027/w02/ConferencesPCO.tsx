/**
 * PheReel2027W02 "Conferences & PCO" (Anatomy · Fig. 01). 23 s, 1080x1920, 30 fps, 120 bpm. White ground.
 *
 * One Electric Blue dot carries the reel. It lands as the full stop of the hook, hops into an agenda slot and the
 * plan of a plenary hall draws itself out of it. The camera then dives into five parts of the plan; at each one the
 * dot does the job the callout names (switches its session on, walks to the lectern, takes a seat, gets its badge,
 * travels the delegate journey). The camera pulls back to the numbered plate, the dot lands as the title's full
 * stop, the plate undraws and the dot becomes the logo's E dot.
 *
 * Beat sheet and sound cues: ./timeline.ts. Figure geometry and camera framings: ./figure.ts.
 * `cover` renders the series cover (still) instead of the film.
 */
import React from "react";
import { Easing, Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../../../phe/tokens";
import { PheFrame, SAFE, W, snap } from "../../../phe/Layout";
import { Dot, hopPose } from "../../../phe/Dot";
import { PillStroke, Stroke, circlePath, linePath } from "../../../phe/Stroke";
import { Label, TextBlock, layoutText, usePheFont, wrap } from "../../../phe/Type";
import { EndCard, endCardTimes } from "../../../phe/EndCard";
import { PheLogo, placeLogo } from "../../../phe/Logo";
import { ToggleField } from "../../../phe/Patterns";
import { matchDot } from "../../../phe/Transitions";
import { EASE, REST, type DotXf, anticipation, clamp01, contactSquash, dropLandAt, lerp, prog, settle, squash, toggleAnim } from "../../../phe";
import { BEAT, CALLOUTS, DURATION, FPS, TL } from "./timeline";
import {
  BADGE, CALLOUT_COPY, CAM_CALLOUT, CAM_FIT, CAM_PLATE, DESK, DESK_FRONT, FOH, HERO_R, JOURNEY_MARKS, LANES, LECTERN, PILL_H,
  SCREENS, SCREEN_MID, SEAT, SEAT_COLS, SEAT_R, SEAT_ROWS, SLOT, SLOT_OFF, SLOT_ON, SPEAKERS, STAGE, STOPS, STOP_R, SW, SW2,
  TAG_ANCHORS, WALLS, WING, type Cam, type Group, camT, camX, camY,
} from "./figure";

export const W02_FRAMES = DURATION;
export const W02_FPS = FPS;

// ------------------------------------------------------------------ layout constants (screen px)

/** the caption band opens under this rule */
const RULE_Y = 1164;
const RULE_FROM = 1470;
const TEXT = { label: 1248, title: 1336, desc: 1408 };
const HOOK = { label: 680, line1: 840 };
const TITLE = { label: 1248, line1: 1360 };
/** collapse: a small swell back (anticipation), then it accelerates into the dot */
const SUCK = Easing.bezier(0.42, -0.32, 0.86, 0.38);
const END_MOUNT = Math.min(TL.heroToE, Math.floor(endCardTimes(TL.beats, FPS).strokesStart));

// ------------------------------------------------------------------ helpers

const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mixHex = (a: string, b: string, u: number) => {
  const A = hex(a), B = hex(b);
  return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp01(u)))).join(",")})`;
};
const ink = (emph: number) => mixHex(C.violet200, C.violet, emph);

/** the five camera moves: [start, end, target] */
const MOVES: Array<[number, number, Cam]> = [
  ...CALLOUTS.map((f, i) => [f - 14, f, CAM_CALLOUT[i]] as [number, number, Cam]),
  [TL.pullBack - 14, TL.pullBack, CAM_PLATE],
];
const lerpCam = (a: Cam, b: Cam, u: number): Cam => ({
  cx: lerp(a.cx, b.cx, u), cy: lerp(a.cy, b.cy, u), vx: lerp(a.vx, b.vx, u), vy: lerp(a.vy, b.vy, u), s: a.s * Math.pow(b.s / a.s, u),
});
/** a held framing drifts in very slightly (sine in-out, so every move starts and ends at rest) */
const drift = (c: Cam, f: number, from: number, to: number, amt: number): Cam => ({ ...c, s: c.s * (1 + amt * EASE.pulse(clamp01((f - from) / Math.max(1, to - from)))) });

function camAt(f: number): Cam {
  let base = CAM_FIT, baseEnd = TL.slotLand;
  for (let i = 0; i < MOVES.length; i++) {
    const [a, b, cam] = MOVES[i];
    const held = drift(base, a, baseEnd, a, i === 0 ? 0.015 : 0.02);
    if (f < a) return drift(base, f, baseEnd, a, i === 0 ? 0.015 : 0.02);
    if (f < b) return lerpCam(held, cam, EASE.travel((f - a) / (b - a)));
    base = cam;
    baseEnd = b;
  }
  return drift(base, f, baseEnd, TL.outro, 0.012);
}

/** emphasis (0 = tint, 1 = Violet) of a figure group: all on while building, one group per callout, all on the plate */
function emphAt(g: Group, f: number) {
  const state = (k: number) => (k < 0 || k >= 5 ? 1 : CALLOUT_COPY[k].group === g ? 1 : 0);
  const marks = [...CALLOUTS.map((c) => c - 10), TL.pullBack - 10];
  let k = -1;
  for (let i = 0; i < marks.length; i++) if (f >= marks[i]) k = i;
  if (k < 0) return 1;
  const from = state(k - 1 < 0 ? -1 : k - 1), to = state(k);
  return lerp(from, to, prog(f, marks[k], 12, "pulse"));
}

/** hook headline layout (display) with the full-stop slot */
const hookLayout = () => layoutText(["What a PCO", "actually does."], "display", SAFE.side - 6, HOOK.line1, { stop: "dot" });
const titleLayout = () => layoutText(["Conferences", "& PCO."], "h1", SAFE.side - 4, TITLE.line1, { stop: "dot" });

// ------------------------------------------------------------------ the hero dot (figure units)

type HeroPose = { x: number; y: number; r: number; xf: DotXf; anchor?: "bottom" | "center" };

function heroFig(f: number, fps: number, hookStopFig: { x: number; y: number; r: number }): HeroPose {
  const P = (p: { x: number; y: number }) => ({ x: p.x, y: p.y, r: HERO_R });
  const hops: Array<[number, number, { x: number; y: number; r: number }, { x: number; y: number; r: number }, number]> = [
    [TL.heroDepart, TL.slotLand, hookStopFig, P(SLOT_OFF), 90],
    [CALLOUTS[1] - 12, CALLOUTS[1], P(SLOT_ON), P(WING), 70],
    [CALLOUTS[2] - 12, CALLOUTS[2], P(LECTERN), P(SEAT), 60],
    [CALLOUTS[3] - 12, CALLOUTS[3], P(SEAT), P(DESK_FRONT), 60],
    [CALLOUTS[4] - 12, CALLOUTS[4], P(DESK_FRONT), P(STOPS[0]), 60],
    [TL.stops[1] - 10, TL.stops[1], P(STOPS[0]), P(STOPS[1]), 40],
    [TL.stops[2] - 10, TL.stops[2], P(STOPS[1]), P(STOPS[2]), 40],
  ];
  // toggle: the knob travels through the slot (anticipation, stretch along the track, squash at the end)
  const onAt = TL.toggleOn - 9;
  if (f >= onAt - 4 && f < CALLOUTS[1] - 12) {
    const tog = toggleAnim(f, fps, { drawAt: 0, onAt, onDur: 9 });
    const pre = anticipation(f, CALLOUTS[1] - 12, 4, 0.16);
    const xf = { ...REST, ...tog.knobXf, ...(pre > 0 ? { sx: 1 + pre, sy: 1 - pre * 0.75 } : {}) };
    return { x: lerp(SLOT_OFF.x, SLOT_ON.x, tog.on), y: SLOT_ON.y, r: HERO_R, xf, anchor: "center" };
  }
  // walk: from the wing to the lectern, on the beat
  const wk0 = TL.lectern - 11;
  if (f >= wk0 && f < CALLOUTS[2] - 12) {
    const u = prog(f, wk0, 11, "travel");
    const mid = f < TL.lectern ? Math.sin(Math.PI * clamp01((f - wk0) / 11)) * 0.14 : 0;
    const q = 0.26 * contactSquash(f, TL.lectern, 3) + 0.26 * settle(f, TL.lectern + 3, fps);
    const pre = anticipation(f, CALLOUTS[2] - 12, 4, 0.16) + anticipation(f, wk0, 3, 0.1);
    return { x: lerp(WING.x, LECTERN.x, u), y: WING.y, r: HERO_R, xf: { ...REST, sx: 1 + mid + 0.75 * q + pre, sy: 1 - mid * 0.6 - q - pre * 0.75 }, anchor: "center" };
  }
  let cur = hops[0];
  for (const h of hops) if (f >= h[0]) cur = h;
  const [f0, f1, a, b, apex] = cur;
  if (f < f0) return { ...a, xf: REST };
  const h = hopPose(f, fps, a, b, f0, f1, apex);
  // anticipation before the next hop
  const next = hops.find((q) => q[0] > f);
  const pre = next ? anticipation(f, next[0], 4, 0.16) : 0;
  const xf = pre > 0 ? { ...h.xf, ...squash(pre) } : h.xf;
  return { x: h.x, y: h.y, r: h.r, xf: { ...REST, ...xf } };
}

// ------------------------------------------------------------------ the figure

const FigureArt: React.FC<{ f: number; fps: number; cam: Cam }> = ({ f }) => {
  // the plate leaves by collapsing into the hero (see the film); nothing undraws piece by piece
  const out = (fy: number) => (fy < -1e9 ? 1 : 0);
  const cb = ink(emphAt("board", f)), cs = ink(emphAt("stage", f)), ch = ink(emphAt("hall", f)), cd = ink(emphAt("desk", f)), cj = ink(emphAt("journey", f));
  const items: React.ReactNode[] = [];

  // agenda board: the hero's slot first, the other pills spread out from it
  const all = LANES.flatMap((l, li) => l.pills.map(([x, w], pi) => ({ x, w, y: l.y, li, pi })));
  const sx0 = SLOT.x + SLOT.w / 2;
  const order = all.filter((p) => !(p.li === SLOT.lane && p.pi === SLOT.pill)).sort((p, q) => Math.hypot(p.x + p.w / 2 - sx0, (p.y - SLOT.cy) * 3) - Math.hypot(q.x + q.w / 2 - sx0, (q.y - SLOT.cy) * 3));
  all.forEach((p, i) => {
    const isSlot = p.li === SLOT.lane && p.pi === SLOT.pill;
    const start = isSlot ? TL.slotDraw : TL.board + order.indexOf(p) * 1.6;
    const d = prog(f, start, isSlot ? 13 : 12, "pen");
    const u = out(p.y);
    if (d <= 0 || u >= 1) return;
    items.push(<PillStroke key={"b" + i} cx={p.x + p.w / 2} cy={p.y} w={p.w} h={PILL_H} range={[u, d]} width={SW} color={cb} />);
  });

  // hall walls: from both doors up to the top centre; the wall between the doors from its centre out
  const dw = prog(f, TL.hall, 22, "draw"), dm = prog(f, TL.hall + 8, 14, "draw");
  const uw = out(570), um = out(900);
  [WALLS.left, WALLS.right].forEach((d, i) => items.push(<Stroke key={"w" + i} d={d} range={[uw, dw]} width={SW} color={ch} />));
  [WALLS.midL, WALLS.midR].forEach((d, i) => items.push(<Stroke key={"m" + i} d={d} range={[um, dm]} width={SW} color={ch} />));

  // stage + lectern (the lectern ring draws round the hero when it arrives)
  const us = out(STAGE.cy);
  items.push(<PillStroke key="stage" cx={STAGE.cx} cy={STAGE.cy} w={STAGE.w} h={STAGE.h} range={[us, prog(f, TL.stage, 14, "pen")]} width={SW} color={cs} />);
  const dl = prog(f, TL.lectern + 1, 12, "draw");
  if (dl > 0) items.push(<Stroke key="lect" d={circlePath(LECTERN.x, LECTERN.y, LECTERN.r, Math.PI)} range={[us, dl]} width={SW2} color={cs} />);

  // screens + speakers
  SCREENS.forEach(([x0, y0, x1, y1], i) => {
    const inner = i === 0 ? linePath(x1, y1, x0, y0) : linePath(x0, y0, x1, y1);
    items.push(<Stroke key={"s" + i} d={inner} range={[out(y0), prog(f, TL.screens + i * 2, 10, "pen")]} width={SW} color={ch} />);
  });
  SPEAKERS.forEach((s, i) => {
    items.push(<Stroke key={"sp" + i} d={circlePath(s.x, s.y, s.r, -Math.PI / 2)} range={[out(s.y), prog(f, TL.screens + 4 + i * 2, 10, "draw")]} width={SW2} color={ch} />);
  });

  // seats: nine rows pop on 16ths, each row from the centre aisle outwards
  SEAT_ROWS.forEach((y, ri) => {
    const u = out(y);
    SEAT_COLS.forEach((x, ci) => {
      const p = prog(f, TL.rows + ri * (BEAT / 4) + (Math.abs(x - 450) / 36) * 0.3, 8, "overshoot");
      const k = p * (1 - EASE.anticipate(u));
      if (k <= 0.01) return;
      if (x === SEAT.x && y === SEAT.y && f >= CALLOUTS[2] && f < CALLOUTS[3] - 10) return; // the hero sits here
      items.push(<circle key={`seat${ri}-${ci}`} cx={x} cy={y} r={SEAT_R * k} fill={ch} />);
    });
  });

  // sightlines from the hero's seat to both screens (drawn on B18, reeled back in before the next callout)
  SCREEN_MID.forEach((m, i) => {
    const dx = m.x - SEAT.x, dy = m.y - SEAT.y, L = Math.hypot(dx, dy);
    const x0 = SEAT.x + (dx / L) * (HERO_R + 12), y0 = SEAT.y + (dy / L) * (HERO_R + 12);
    const x1 = m.x - (dx / L) * 14, y1 = m.y - (dy / L) * 14;
    const d = prog(f, TL.sightlines - 2 + i * 3, 12, "pen");
    const r = prog(f, CALLOUTS[3] - 16 + i * 2, 9, "drop");
    if (d > 0 && r < 1) items.push(<Stroke key={"sl" + i} d={linePath(x0, y0, x1, y1)} range={[r, d]} width={SW2} color={ch} />);
  });

  // FOH desk, registration desk, badge
  items.push(<PillStroke key="foh" cx={FOH.cx} cy={FOH.cy} w={FOH.w} h={FOH.h} range={[out(FOH.cy), prog(f, TL.desks, 12, "pen")]} width={SW} color={ch} />);
  items.push(<PillStroke key="desk" cx={DESK.cx} cy={DESK.cy} w={DESK.w} h={DESK.h} range={[out(DESK.cy), prog(f, TL.desks + 3, 14, "pen")]} width={SW} color={cd} />);
  const db = prog(f, TL.badge, 12, "draw");
  if (db > 0)
    items.push(
      <g key="badge" transform={`rotate(90 ${BADGE.cx} ${BADGE.cy})`}>
        <PillStroke cx={BADGE.cx} cy={BADGE.cy} w={BADGE.h} h={BADGE.w} range={[out(BADGE.cy), db]} width={SW2} color={cd} />
      </g>,
    );

  // delegate journey: three stops on a stroke·gap·dot line
  STOPS.forEach((s, i) => {
    items.push(<Stroke key={"st" + i} d={circlePath(s.x, s.y, STOP_R, Math.PI)} range={[out(s.y), prog(f, TL.journey + i * 3, 12, "draw")]} width={SW} color={cj} />);
  });
  JOURNEY_MARKS.forEach((m, i) => {
    const p = prog(f, TL.journey + 2 + (m.x0 - 60) / 60, 6, "arrive");
    const u = out(m.y);
    if (p <= 0 || u >= 1) return;
    if (m.kind === "dash") items.push(<Stroke key={"j" + i} d={linePath(m.x0, m.y, m.x1, m.y)} range={[u, p]} width={SW2} color={cj} />);
    else items.push(<circle key={"j" + i} cx={m.x0} cy={m.y} r={(SW2 / 2 + 0.5) * p * (1 - u)} fill={cj} />);
  });

  return <g>{items}</g>;
};

// ------------------------------------------------------------------ cover (still)

const Cover: React.FC = () => {
  usePheFont();
  const big = layoutText(["01"], { size: 420, lh: 400, weight: 500, tracking: -0.06 }, SAFE.side - 14, 760);
  const title = layoutText(["Conferences", "& PCO."], "h1", SAFE.side - 4, 1048);
  const mark = placeLogo("mark", { width: 176, left: SAFE.side, top: 1504 });
  const cam: Cam = { cx: 450, cy: 615, s: 0.33, vx: 990 - 450 * 0.33, vy: 1262 };
  return (
    <PheFrame ground="white">
      <ToggleField x={0} y={0} w={W} h={250} u={64} color={C.violet200} accent={false} seed={3} />
      <ToggleField x={0} y={1670} w={W} h={250} u={64} color={C.violet200} accent={false} seed={5} />
      <Label text="Anatomy" x={SAFE.side} baseline={384} frame={0} />
      <Label text="Fig. 01 / 07" x={W - SAFE.side} baseline={384} frame={0} anchor="end" color={C.violet} />
      <TextBlock layout={big} frame={0} color={C.violet} />
      {Array.from({ length: 7 }, (_, i) =>
        i === 0 ? <circle key={i} cx={SAFE.side + 16 + i * 46} cy={864} r={17} fill={C.blue} /> : <circle key={i} cx={SAFE.side + 16 + i * 46} cy={864} r={8} fill="none" stroke={C.violet200} strokeWidth={3} />,
      )}
      <TextBlock layout={title} frame={0} color={C.violet} />
      <g transform={camT(cam)}>
        <FigureArt f={TL.pullBack + 30} fps={FPS} cam={cam} />
      </g>
      <PheLogo place={mark} />
      <Label text="New every Friday" x={W - SAFE.side} baseline={1552} frame={0} anchor="end" color={C.violet} />
    </PheFrame>
  );
};

// ------------------------------------------------------------------ the film

export const PheReel2027W02: React.FC<{ muted?: boolean; debug?: boolean | "force"; cover?: boolean }> = ({ muted = false, debug = false, cover = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();
  if (cover) return <Cover />;
  const f = frame;

  const hook = hookLayout();
  const hookStop = hook.stop ?? { x: 900, y: 951, r: 9.4 };
  const title = titleLayout();
  const titleStop = title.stop ?? { x: 400, y: 1400, r: 6.4 };
  const cam = camAt(f);

  // ---- the rule that opens the caption band (rises from under the figure on the first dive)
  const ruleRise = prog(f, TL.plateIn, 14, "travel");
  const ruleY = lerp(RULE_FROM, RULE_Y, ruleRise);
  const ruleDraw = prog(f, TL.plateIn, 12, "pen");
  const ruleOut = 0;
  // outro: the whole plate (figure, numbers, rule) collapses into the title's full stop, with a little anticipation
  const collapse = 1 - prog(f, TL.outro, 12, SUCK);
  const collapseT = `translate(${titleStop.x} ${titleStop.y}) scale(${Math.max(collapse, 0)}) translate(${-titleStop.x} ${-titleStop.y})`;
  const clipBottom = f < TL.plateIn ? 1920 : ruleY - 24;

  // ---- hero
  let hero: React.ReactNode = null;
  let heroInFig: React.ReactNode = null;
  const camHook = CAM_FIT;
  const hookStopFig = { x: camHook.cx + (hookStop.x - camHook.vx) / camHook.s, y: camHook.cy + (hookStop.y - camHook.vy) / camHook.s, r: hookStop.r / camHook.s };
  const titleDepart = TL.titleStop - 14;
  if (f < TL.heroDepart) {
    const fromPx = hookStop.y + 60;
    const xf = dropLandAt(f, TL.stopLand, fps, { fromPx, unit: hookStop.r / 12.75, h1: 16, e: 0.3 });
    const pre = anticipation(f, TL.heroDepart, 4, 0.16);
    hero = <Dot x={hookStop.x} y={hookStop.y} r={hookStop.r} xf={pre > 0 ? { ...xf, ...squash(pre) } : xf} />;
  } else if (f < titleDepart) {
    const h = heroFig(f, fps, hookStopFig);
    heroInFig = <Dot x={h.x} y={h.y} r={h.r} xf={h.xf} anchor={h.anchor} />;
  } else if (f < END_MOUNT) {
    const from = { x: camX(CAM_PLATE, STOPS[2].x), y: camY(CAM_PLATE, STOPS[2].y), r: HERO_R * CAM_PLATE.s };
    const m = matchDot(f, fps, from, titleStop, titleDepart, TL.titleStop, 130);
    // it swallows the plate: a quick swell as the collapse lands
    const g = 0.5 * contactSquash(f, TL.outro + 9, 7); // peaks on B35, as the collapse lands
    hero = <Dot x={m.x} y={m.y} r={m.r} xf={g > 0 ? { ...m.xf, sx: m.xf.sx * (1 + g), sy: m.xf.sy * (1 + g) } : m.xf} />;
  }

  // ---- callout copy
  const callouts = CALLOUT_COPY.map((c, i) => {
    const at = CALLOUTS[i];
    const exitAt = i < 4 ? CALLOUTS[i + 1] - 16 : TL.pullBack - 16;
    if (f < at - 8 || f > exitAt + 16) return null;
    const head = layoutText([c.title], "h2", SAFE.side - 3, TEXT.title);
    const desc = layoutText(wrap(c.desc, "bodyL", 860), "bodyL", SAFE.side, TEXT.desc);
    const exit = { start: exitAt, stagger: 1, dur: 8, ease: "exit" as const, dir: "up" as const };
    return (
      <g key={i}>
        <Label text={`${c.n} / 05`} x={SAFE.side} baseline={TEXT.label} frame={f} reveal={{ start: at - 6, dur: 12 }} exit={exit} />
        <TextBlock layout={head} frame={f} color={C.violet} reveal={{ start: at - 4, dur: 14, by: "line" }} exit={{ ...exit, start: exitAt + 1 }} />
        <TextBlock layout={desc} frame={f} color={C.ink} reveal={{ start: at, stagger: 3, dur: 14, by: "line" }} exit={{ ...exit, start: exitAt + 2 }} />
      </g>
    );
  });

  // ---- plate: tags (numbers on the right margin with leaders back to each part)
  const tags =
    f >= TL.tags - 2
      ? TAG_ANCHORS.map((a, i) => {
          const st = TL.tags + i * (BEAT / 4);
          const base = snap(camY(CAM_PLATE, a.y) + 10.5);
          const y = base - 10.5;
          const x0 = camX(CAM_PLATE, a.x) + 12;
          const x1 = W - SAFE.side - 62;
          const d = prog(f, st, 9, "pen");
          const u = 0;
          return (
            <g key={i}>
              {d > 0 && u < 1 ? <Stroke d={linePath(x0, y, x1, y)} range={[u, d]} width={3} color={C.violet} /> : null}
              <circle cx={x0 - 6} cy={y} r={5 * prog(f, st, 7, "overshoot") * (1 - u)} fill={C.violet} />
              <Label text={`0${i + 1}`} x={W - SAFE.side} baseline={base} frame={f} anchor="end" reveal={{ start: st + 3, dur: 10 }} />
            </g>
          );
        })
      : null;

  const titleExit = { start: TL.outro - 4, stagger: 3, dur: 10, ease: "drop" as const, dir: "down" as const, by: "line" as const };

  return (
    <PheFrame ground="white" debug={debug} html={muted ? null : <Html5Audio src={staticFile("phe/reels2027/w02.wav")} />}>
      {/* hook */}
      {f < TL.hookExit + 20 ? (
        <g>
          <Label text="Anatomy · Fig. 01" x={SAFE.side} baseline={HOOK.label} frame={f} reveal={{ start: TL.hookIn - 4, dur: 12 }} exit={{ start: TL.hookExit, dur: 10, ease: "drop", dir: "down" }} />
          <TextBlock layout={hook} frame={f} color={C.violet} reveal={{ start: TL.hookIn, stagger: 6, dur: 16, by: "line" }} exit={{ start: TL.hookExit + 1, stagger: 2, dur: 10, ease: "drop", dir: "down" }} />
          <TextBlock
            layout={layoutText(["Professional Conference Organiser"], "bodyL", SAFE.side, snap(hook.baselines[1] + 88))}
            frame={f}
            color={C.ink}
            reveal={{ start: TL.gloss, dur: 14 }}
            exit={{ start: TL.hookExit + 5, dur: 10, ease: "drop", dir: "down" }}
          />
        </g>
      ) : null}

      <g transform={f >= TL.outro ? collapseT : undefined}>
      {/* the figure, framed by the camera, clipped above the rule */}
      {f >= TL.slotLand - 2 && f < TL.outro + 13 ? (
        <g>
          <defs>
            <clipPath id="w02-window">
              <rect x={0} y={0} width={W} height={clipBottom} />
            </clipPath>
          </defs>
          <g clipPath="url(#w02-window)">
            <g transform={camT(cam)}>
              <FigureArt f={f} fps={fps} cam={cam} />
              {heroInFig}
            </g>
          </g>
        </g>
      ) : null}
      {f >= TL.heroDepart && f < TL.slotLand - 2 ? <g transform={camT(cam)}>{heroInFig}</g> : null}

      {/* rule + caption band */}
      {f >= TL.plateIn && ruleOut < 1 && f < TL.outro + 13 ? <Stroke d={linePath(SAFE.side, ruleY, W - SAFE.side, ruleY)} range={[ruleOut, ruleDraw]} width={3} color={C.violet} /> : null}
      {f < TL.outro + 13 ? tags : null}
      </g>
      {callouts}
      {f >= TL.titleIn - 4 && f < TL.outro + 30 ? (
        <g>
          <Label text="Fig. 01 / 07" x={SAFE.side} baseline={TITLE.label} frame={f} reveal={{ start: TL.titleIn - 2, dur: 12 }} exit={{ start: TL.outro - 6, dur: 10, ease: "drop", dir: "down" }} />
          <TextBlock layout={title} frame={f} color={C.violet} reveal={{ start: TL.titleIn, stagger: 6, dur: 16, by: "line" }} exit={titleExit} />
        </g>
      ) : null}

      {hero}
      {f >= END_MOUNT ? <EndCard frame={f} fps={fps} beats={TL.beats} heroFrom={titleStop} heroDepart={TL.heroToE} /> : null}
    </PheFrame>
  );
};
