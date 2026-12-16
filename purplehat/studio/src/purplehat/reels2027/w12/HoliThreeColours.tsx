/**
 * PheReel2027W12 "Holi, in three colours" (PhE 2027 reel calendar, week 12, Moments).
 *
 * Holi told through the brand's own palette and nothing else: one Electric Blue dot bursts and floods the frame,
 * closes back into the full stop of "Happy Holi.", splashes the ground white, then the three brand colours are
 * thrown in and burst as flat swatches on the beat (Violet, Electric Blue, Warm White). They hop once, collapse,
 * and the blue dot hops home as the E dot of the logo. Flat colour only; no violet ground; one accent dot.
 * Timings live in ./timeline.ts (shared with the score).
 */
import React from "react";
import { Easing, Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import {
  C,
  PheFrame,
  Dot,
  Stroke,
  circlePath,
  linePath,
  TextBlock,
  Label,
  layoutText,
  usePheFont,
  EndCard,
  endCardTimes,
  coverRadius,
  matchDot,
  REST,
  anticipation,
  clamp01,
  contactSquash,
  dropLandAt,
  hopPx,
  keys,
  lerp,
  prog,
  settle,
  springAt,
  squash,
  type DotXf,
} from "../../../phe";
import { TL } from "./timeline";

export { DURATION as W12_FRAMES, FPS as W12_FPS } from "./timeline";

// ------------------------------------------------------------------ layout (px, 1080 x 1920)

const R = 130; // swatch radius
const DISC_Y = 1092;
/** left to right: Violet, Warm White, Electric Blue (blue sits under the logo's E, where it will end up) */
const DISCS = [
  { x: 220, name: "Violet", hex: "#2A0D6E" },
  { x: 540, name: "Warm White", hex: "#F4F1EB" },
  { x: 860, name: "Electric Blue", hex: "#2563EB" },
];
const V = 0, M = 1, BL = 2;
const NAME_BASE = 1296;
const HEX_BASE = 1344;
const HEAD = { x: 84, baseline: 632 };
const SUB = { x: 88, baseline: 760 };
const START = { x: 540, y: 960, r: 30 }; // the first dot
const DOT_R = 28; // a thrown dot just before it bursts
const RING_W = 14;

/** a punchy burst: leaves fast, lands soft (authored, never linear) */
const BURST = Easing.bezier(0.3, 0.05, 0.1, 1);
/** iris closing into a point: eases off the full frame, then accelerates into the full stop (which squashes on contact) */
const CLOSE = Easing.bezier(0.35, 0, 0.75, 0.5);
/** a swatch shrinking back to a dot */
const SHRINK = Easing.bezier(0.6, 0, 0.2, 1);

/** circle anchored at its ground contact (bottom), so squash sits on the floor */
const Disc: React.FC<{ x: number; y: number; r: number; xf?: Partial<DotXf>; fill: string; ring?: { color: string; draw: number; width: number } }> = ({ x, y, r, xf, fill, ring }) => {
  const q = { ...REST, ...xf };
  if (r <= 0.2) return null;
  return (
    <g transform={`translate(${x + q.x} ${y + r + q.y}) scale(${q.sx} ${q.sy})`}>
      <circle cx={0} cy={-r} r={r} fill={fill} />
      {ring && ring.draw > 0 ? <Stroke d={circlePath(0, -r, r - ring.width / 2, Math.PI / 2)} draw={ring.draw} width={ring.width} color={ring.color} /> : null}
    </g>
  );
};

/** a splash of short round-capped strokes that shoot out from a burst and draw off (centre-line draw) */
const Splash: React.FC<{ frame: number; at: number; x: number; y: number; r: number; angles: number[]; color?: string }> = ({ frame, at, x, y, r, angles: deg, color = C.violet }) => {
  if (frame < at || frame > at + 22) return null;
  const angles = deg.map((a) => (a * Math.PI) / 180);
  const head = prog(frame, at + 1, 11, "arrive");
  const tail = prog(frame, at + 5, 12, "enter");
  return (
    <g>
      {angles.map((a, i) => {
        const r0 = r + 26, r1 = r + 74;
        const d = linePath(x + r0 * Math.cos(a), y + r0 * Math.sin(a), x + r1 * Math.cos(a), y + r1 * Math.sin(a));
        // the stroke thins as its tail catches the head, so it draws off to nothing (no leftover round-cap dots)
        const len = Math.max(0, head - tail);
        if (len < 0.04) return null;
        return <Stroke key={i} d={d} range={[tail, head]} width={12 * Math.min(1, len / 0.35)} color={color} />;
      })}
    </g>
  );
};

/** one hop in place (the swatches' little dance): anticipation, stretch in flight, squash on landing, jelly settle */
function dancePose(frame: number, fps: number, land: number, x: number, y: number): Partial<DotXf> {
  const air = 12, f0 = land - air;
  const ant = anticipation(frame, f0, 4, 0.08);
  if (ant > 0) return squash(ant);
  if (frame > f0 && frame < land) {
    const m = hopPx(frame, f0, land, x, y, x, y, 64, fps);
    return { x: 0, y: m.y - y, sx: m.sx, sy: m.sy };
  }
  const q = 0.1 * contactSquash(frame, land, 3) + 0.12 * settle(frame, land + 3, fps);
  return q ? squash(q) : {};
}

export const PheReel2027W12: React.FC<{ muted?: boolean; debug?: boolean | "force" }> = ({ muted = false, debug = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();

  const head = layoutText(["Happy Holi."], "display", HEAD.x, HEAD.baseline, { stop: "dot" });
  const stop = head.stop ?? { x: 860, y: HEAD.baseline - 9, r: 9 };
  const sub = layoutText(["In three colours."], "h2", SUB.x, SUB.baseline);

  const endMount = Math.floor(endCardTimes(TL.beats, fps).strokesStart);
  const blueHome = { x: DISCS[BL].x, y: DISC_Y, r: 30 };

  // ---------------------------------------------------------------- grounds (flat floods from a dot)
  const ground = frame < TL.whiteWipe + TL.whiteDur ? C.warm : frame < TL.warmWipe + TL.warmDur ? C.white : C.warm;
  const floods: React.ReactNode[] = [];
  if (frame >= TL.whiteWipe && frame < TL.whiteWipe + TL.whiteDur) {
    const r = lerp(stop.r, coverRadius(stop.x, stop.y) + 4, BURST(clamp01((frame - TL.whiteWipe) / TL.whiteDur)));
    floods.push(<circle key="w" cx={stop.x} cy={stop.y} r={r} fill={C.white} />);
  }
  if (frame >= TL.warmWipe && frame < TL.warmWipe + TL.warmDur) {
    const r = lerp(blueHome.r, coverRadius(blueHome.x, blueHome.y) + 4, BURST(clamp01((frame - TL.warmWipe) / TL.warmDur)));
    floods.push(<circle key="m" cx={blueHome.x} cy={blueHome.y} r={r} fill={C.warm} />);
  }

  // ---------------------------------------------------------------- the hero: one Electric Blue object all film
  let hero: React.ReactNode = null;
  if (frame < TL.burst) {
    // falls from above (already in frame on frame 0), lands at centre, squashes in anticipation of the burst
    const fromPx = 520;
    let xf: DotXf = dropLandAt(frame, TL.dotLand, fps, { fromPx, unit: START.r / 12.75, h1: 8, e: 0.25 });
    if (xf.o <= 0) xf = { ...REST, y: -fromPx };
    const ant = anticipation(frame, TL.burst, 4, 0.24);
    if (ant > 0) xf = { ...REST, ...squash(ant) };
    hero = <Dot x={START.x} y={START.y} r={START.r} xf={xf} />;
  } else if (frame < TL.close) {
    // BURST: a flat Electric Blue circle floods the frame from the dot's centre
    const cover = coverRadius(START.x, START.y) + 4;
    const r = lerp(START.r * 0.8, cover, BURST(clamp01((frame - TL.burst) / TL.burstDur)));
    hero = <circle cx={START.x} cy={START.y} r={r} fill={C.blue} />;
  } else if (frame < TL.stopLand) {
    // the blue closes like an iris into the headline's full stop
    const cover = coverRadius(START.x, START.y) + 4;
    const u = CLOSE(clamp01((frame - TL.close) / (TL.stopLand - TL.close)));
    const cx = lerp(START.x, stop.x, u), cy = lerp(START.y, stop.y, u);
    hero = <circle cx={cx} cy={cy} r={lerp(cover, stop.r, u)} fill={C.blue} />;
  } else if (frame < TL.heroHop) {
    // the full stop: lands with a squash; squashes again as it splashes the white ground on the beat
    const q =
      0.35 * contactSquash(frame, TL.stopLand, 3) + 0.3 * settle(frame, TL.stopLand + 3, fps) +
      anticipation(frame, TL.whiteWipe, 4, 0.3) + 0.4 * contactSquash(frame, TL.whiteWipe, 4) + 0.3 * settle(frame, TL.whiteWipe + 4, fps) +
      anticipation(frame, TL.heroHop, 4, 0.25);
    hero = <Dot x={stop.x} y={stop.y} r={stop.r} xf={{ ...REST, ...squash(q) }} />;
  } else if (frame < TL.blue) {
    // hops out of the headline and down to the middle swatch's centre
    const m = matchDot(frame, fps, stop, { x: DISCS[BL].x, y: DISC_Y, r: DOT_R }, TL.heroHop, TL.blue, 60);
    hero = <Dot x={m.x} y={m.y} r={m.r} xf={m.xf} />;
  } else if (frame < endMount) {
    // the Electric Blue swatch: bursts on its beat, dances, then shrinks back to a dot for the end card
    const grow = springAt(frame, fps, TL.blue, "overshoot");
    let r = lerp(DOT_R, R, grow);
    if (frame >= TL.collapse) r = keys(frame, [[TL.collapse + 4, R], [TL.collapse + 8, R * 1.06, "pulse"], [TL.warmWipe, blueHome.r, SHRINK]]);
    const q = frame >= TL.warmWipe ? anticipation(frame, TL.warmWipe + 1, 2, 0.15) + 0.35 * contactSquash(frame, TL.warmWipe, 4) + 0.3 * settle(frame, TL.warmWipe + 4, fps) : 0;
    const xf = frame < TL.collapse ? dancePose(frame, fps, TL.dance[2], DISCS[BL].x, DISC_Y) : squash(q);
    hero = <Disc x={DISCS[BL].x} y={DISC_Y} r={r} fill={C.blue} xf={xf} />;
  }

  // the full stop the blue leaves behind: as the blue jumps out, the period stays, in Violet (the colour came off)
  let period: React.ReactNode = null;
  if (frame >= TL.heroHop + 1 && frame < TL.collapse + 8) {
    const pr = stop.r * springAt(frame, fps, TL.heroHop + 1, "overshoot") * (1 - prog(frame, TL.collapse, 7, "exit"));
    period = <Dot x={stop.x} y={stop.y} r={pr} color={C.violet} anchor="center" />;
  }

  // ---------------------------------------------------------------- violet swatch (thrown in from off-frame left)
  let violet: React.ReactNode = null;
  if (frame >= TL.violetThrow && frame < TL.collapse + 16) {
    const vx = DISCS[V].x;
    if (frame < TL.violet) {
      const m = hopPx(frame, TL.violetThrow, TL.violet, -70, 1380, vx, DISC_Y, 230, fps);
      violet = <Dot x={m.x} y={m.y} r={DOT_R} color={C.violet} anchor="center" xf={{ sx: m.sx, sy: m.sy }} />;
    } else {
      let r = lerp(DOT_R, R, springAt(frame, fps, TL.violet, "overshoot"));
      if (frame >= TL.collapse) r = keys(frame, [[TL.collapse, R], [TL.collapse + 4, R * 1.06, "pulse"], [TL.collapse + 15, 0, "exit"]]);
      const xf = frame < TL.collapse ? dancePose(frame, fps, TL.dance[0], vx, DISC_Y) : {};
      violet = <Disc x={vx} y={DISC_Y} r={r} fill={C.violet} xf={xf} />;
    }
  }

  // ---------------------------------------------------------------- warm white swatch (a ring draws on, the warm bursts inside)
  let warm: React.ReactNode = null;
  if (frame >= TL.ringAt && frame < TL.collapse + 20) {
    const wx = DISCS[M].x;
    const draw = prog(frame, TL.ringAt, 12, "pen");
    let rr = lerp(R * 0.62, R, springAt(frame, fps, TL.warm, "overshoot"));
    let ringDraw = draw;
    if (frame >= TL.collapse + 3) {
      rr = keys(frame, [[TL.collapse + 3, R], [TL.collapse + 7, R * 1.06, "pulse"], [TL.collapse + 19, 0, "exit"]]);
      ringDraw = 1;
    }
    const xf = frame < TL.collapse ? dancePose(frame, fps, TL.dance[1], wx, DISC_Y) : {};
    warm = <Disc x={wx} y={DISC_Y} r={rr} fill={frame >= TL.warm ? C.warm : "none"} xf={xf} ring={{ color: C.violet, draw: ringDraw, width: RING_W }} />;
  }

  // ---------------------------------------------------------------- copy
  const exit = { start: TL.collapse, dur: 12, ease: "drop" as const, dir: "down" as const };
  const labels = DISCS.map((d, i) => (
    <g key={d.name}>
      <TextBlock
        layout={layoutText([d.name], "body", d.x - R, NAME_BASE)}
        frame={frame}
        color={C.ink}
        reveal={{ start: TL.names + i * 7, dur: 14 }}
        exit={{ ...exit, start: TL.collapse + i * 2, dur: 10 }}
      />
      <Label text={d.hex} x={d.x - R} baseline={HEX_BASE} frame={frame} color={C.violet} reveal={{ start: TL.names + 3 + i * 7, dur: 14 }} exit={{ ...exit, start: TL.collapse + 1 + i * 2, dur: 10 }} />
    </g>
  ));

  return (
    <PheFrame ground={ground} debug={debug} html={muted ? null : <Html5Audio src={staticFile("reels2027/w12/score.wav")} />}>
      {floods}
      <TextBlock layout={head} frame={frame} color={C.violet} reveal={{ start: TL.head, dur: 15 }} exit={exit} />
      <TextBlock layout={sub} frame={frame} color={C.violet} reveal={{ start: TL.sub, dur: 14 }} exit={{ ...exit, start: TL.collapse + 3 }} />
      {frame < TL.collapse + 14 ? labels : null}
      <Splash frame={frame} at={TL.violet} x={DISCS[V].x} y={DISC_Y} r={R} angles={[-90, -150, -30, 150, 30]} />
      <Splash frame={frame} at={TL.warm} x={DISCS[M].x} y={DISC_Y} r={R} angles={[-90, -125, -55, 125, 55]} />
      <Splash frame={frame} at={TL.blue} x={DISCS[BL].x} y={DISC_Y} r={R} angles={[-90, -30, 30, -125, 125]} />
      {period}
      {violet}
      {warm}
      {hero}
      {frame >= endMount ? <EndCard frame={frame} fps={fps} beats={TL.beats} heroFrom={blueHome} heroDepart={TL.heroDepart} /> : null}
    </PheFrame>
  );
};
