/**
 * PheReel2027W13 "Corporate Events" (Anatomy · Fig. 03). 22.5 s, 1080x1920, 30 fps, 120 bpm. White ground.
 *
 * A corporate event exploded into its layers like a technical drawing. Four formats stack as the hook; one Electric
 * Blue dot lands as its full stop, then rides a stack of five capsule plates as they drop in. The stack lifts apart
 * and the dot visits each layer in turn, doing the job the callout names: it is the full stop of the story, it lands
 * centre stage, takes the empty seat, switches the arrival capsule on, and becomes the moment the rings ripple out
 * from. The plates drop back into one, the dot lands as the title's full stop and becomes the logo's E dot.
 *
 * Beat sheet + sound cues: ./timeline.ts. Plate geometry + projection: ./figure.ts. Uses the PhE kit read-only.
 * `cover` renders the series cover (still) instead of the film.
 */
import React from "react";
import { Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../../../phe/tokens";
import { PheFrame, SAFE, W, snap } from "../../../phe/Layout";
import { Dot, hopPose } from "../../../phe/Dot";
import { Stroke, linePath } from "../../../phe/Stroke";
import { Label, TextBlock, layoutText, usePheFont, wrap } from "../../../phe/Type";
import { EndCard, endCardTimes } from "../../../phe/EndCard";
import { PheLogo, placeLogo } from "../../../phe/Logo";
import { ToggleField } from "../../../phe/Patterns";
import { EASE, REST, type DotXf, anticipation, breathe, clamp01, contactSquash, dropLandAt, keys, lerp, prog, squash } from "../../../phe/motion";
import { toggleAnim } from "../../../phe/Capsule";
import { CALLOUTS, DURATION, FPS, HOOK_LINES, PLATE_LAND, TL } from "./timeline";
import {
  ARRIVAL, GUEST_QUEUE, KNOB_OFF, KNOB_ON, MOMENT_RINGS, PITCH, PLATE, RIGHT_TIP, SEATS, ROOM_SPOT, SPOTS, SPOT_R, STAGE, STAGE_ROWS, STORY,
  type Proj, type XY, hull, pathOf, projPath, projector, ring, stadium, stadiumHalves,
} from "./figure";

export const W13_FRAMES = DURATION;
export const W13_FPS = FPS;

// ------------------------------------------------------------------ layout (screen px)

const HOOK = { label: 456, line1: 624 };
const RULE_Y = 1176;
const TEXT = { label: 1240, title: 1328, desc: 1400 };
const TITLE = { label: 1224, line1: 1328 };
/** vertical centre of the figure's band (between the top safe line and the caption rule) */
const FIG_MID = 700;
const SW = 10; // glyph stroke
const OUTLINE = 5; // plate outline
const END_MOUNT = Math.min(TL.heroToE, Math.floor(endCardTimes(TL.beats, FPS).strokesStart));

const COPY = [
  { n: "01", title: "The story", desc: "What the room should feel and remember when it leaves.", lines: ["What the room should feel and", "remember when it leaves."] },
  { n: "02", title: "The stage", desc: "Set, screens, light and sound, built around the story." },
  { n: "03", title: "The room", desc: "Seating, flow and timing for every guest." },
  { n: "04", title: "The guests", desc: "Invites, arrivals, badges and the welcome." },
  { n: "05", title: "The moment", desc: "The one beat the whole evening is built to land." },
];

// ------------------------------------------------------------------ helpers

const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mixHex = (a: string, b: string, u: number) => {
  const A = hex(a), B = hex(b);
  return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp01(u)))).join(",")})`;
};

/** base (screen y of plate 01's face centre) that centres a stack of height zTop in the figure band */
const baseFor = (zTop: number) => FIG_MID + (zTop + 115 - 133) / 2;
const Z_BUILD = 4 * PITCH.compact;
const Z_OPEN = 4 * PITCH.overview + PITCH.window;
const Z_OVER = 4 * PITCH.overview;

function baseAt(f: number) {
  return keys(f, [
    [0, baseFor(Z_BUILD)],
    [TL.explode, baseFor(Z_BUILD)],
    [TL.explode + 13, baseFor(Z_OPEN), "arrive"],
    [CALLOUTS[4] + 4, baseFor(Z_OPEN)],
    [CALLOUTS[4] + 22, baseFor(Z_OVER), "travel"],
    [TL.close, baseFor(Z_OVER)],
    [TL.close + 22, 930, "travel"],
  ]);
}
/** the whole figure sinks out after the title */
const sinkAt = (f: number) => 1500 * EASE.exit(clamp01((f - TL.outro - 2) / 16));

/** height (z, px) of plate j's top face above plate 01's */
function plateZ(j: number, f: number) {
  let z = j * PITCH.compact;
  // build: drop in from above the frame, land on the beat, tiny compression on impact
  const L = PLATE_LAND[j];
  if (f < L) z += 1400 * (1 - EASE.drop(clamp01((f - (L - 11)) / 11)));
  z -= 5 * contactSquash(f, L, 5);
  // explode: a short dip (anticipation), then each plate lifts off the one below (top plate leads)
  if (j > 0) {
    const s0 = TL.explode + (4 - j) * 1;
    z -= 7 * Math.sin(Math.PI * clamp01((f - (TL.explode - 5)) / 5)) * (f < TL.explode ? 1 : 0);
    const target = j * PITCH.overview + PITCH.window;
    z = lerp(z, target, prog(f, s0, 13, "overshoot"));
    // callout j: this plate settles down onto its place, closing the window below it
    z += 6 * Math.sin(Math.PI * clamp01((f - (CALLOUTS[j] - TL.settleLead - 5)) / 5)) * (f < CALLOUTS[j] - TL.settleLead ? 1 : 0);
    z -= PITCH.window * prog(f, CALLOUTS[j] - TL.settleLead, TL.settleLead, "overshoot");
    // close: drop back into one, on 16ths, from the bottom up
    const Lc = TL.close + 4 + (j - 1) * TL.closeStep;
    z = lerp(z, j * PITCH.closed, EASE.drop(clamp01((f - (Lc - 8)) / 8)));
    z -= 4 * contactSquash(f, Lc, 4);
  }
  return z;
}

/** emphasis of plate j's glyph: 1 while its callout is live (and from the moment on, the moment), 0 = quiet tint */
function emphAt(j: number, f: number) {
  const on = prog(f, CALLOUTS[j] - 14, 10, "pulse");
  const off = j < 4 ? prog(f, CALLOUTS[j + 1] - 14, 10, "pulse") : 0;
  return on * (1 - off);
}
const glyphColor = (e: number) => mixHex(C.violet200, C.violet, e);

// ------------------------------------------------------------------ plates

const Plate: React.FC<{ P: Proj; z: number; face?: string }> = ({ P, z, face = C.warm }) => {
  const k = P.k;
  const top = stadium(PLATE.A, PLATE.R, 96).map(([u, v]) => P(u, v, z));
  const bot = top.map(([x, y]) => [x, y + PLATE.T * k] as XY);
  const h = hull(top.concat(bot));
  return (
    <g>
      <path d={pathOf(h, true)} fill={C.violet} stroke={C.violet} strokeWidth={OUTLINE * k} strokeLinejoin="round" />
      <path d={pathOf(top, true)} fill={face} stroke={C.violet} strokeWidth={OUTLINE * k} strokeLinejoin="round" />
    </g>
  );
};

/** a round dot standing on the plate face at plan (u, v) */
const FaceDot: React.FC<{ P: Proj; u: number; v: number; z: number; r: number; color: string; s?: number }> = ({ P, u, v, z, r, color, s = 1 }) => {
  if (s <= 0) return null;
  const [x, y] = P(u, v, z);
  return <circle cx={x} cy={y - r * s * 0.55} r={r * s} fill={color} />;
};

// ------------------------------------------------------------------ glyphs

interface GlyphProps { P: Proj; z: number; f: number; e: number; still?: boolean }

const StoryGlyph: React.FC<GlyphProps> = ({ P, z, f, e, still }) => {
  const col = glyphColor(e);
  const k = P.k;
  return (
    <g>
      {STORY.lines.map((l, i) => {
        const d = still ? 1 : prog(f, TL.storyDraw + i * 3, 13, "pen");
        const s = still ? 1 : prog(f, TL.storyDraw + i * 3 + 11, 8, "overshoot");
        return (
          <g key={i}>
            <Stroke d={pathOf([P(l.u0, l.v, z), P(l.u1, l.v, z)])} draw={d} width={SW * k} color={col} />
            {i !== 1 ? <FaceDot P={P} u={l.u1 + STORY.gap} v={l.v} z={z} r={7 * k} color={col} s={s} /> : null}
          </g>
        );
      })}
    </g>
  );
};

const StageGlyph: React.FC<GlyphProps> = ({ P, z, f, e, still }) => {
  const col = glyphColor(e);
  const k = P.k;
  const d0 = still ? 1 : prog(f, TL.stageDraw, 14, "pen");
  const d1 = still ? 1 : prog(f, TL.stageDraw + 4, 14, "pen");
  const d2 = still ? 1 : prog(f, TL.stageDraw + 8, 10, "pen");
  const d3 = still ? 1 : prog(f, CALLOUTS[1] + 2, 12, "pen");
  const [top, bot] = stadiumHalves(STAGE.A, STAGE.R, STAGE.cu, STAGE.cv);
  return (
    <g>
      <Stroke d={pathOf([P(-STAGE.wallU, STAGE.wallV, z), P(STAGE.wallU, STAGE.wallV, z)])} draw={d1} width={SW * k} color={col} />
      {[-1, 1].map((sg) => (
        <Stroke key={sg} d={pathOf([P(sg * STAGE.screenU[0], STAGE.screenV, z), P(sg * STAGE.screenU[1], STAGE.screenV, z)])} draw={d2} width={SW * k} color={col} />
      ))}
      <Stroke d={projPath(P, top, z)} draw={d0} width={SW * 0.8 * k} color={col} />
      <Stroke d={projPath(P, bot, z)} draw={d0} width={SW * 0.8 * k} color={col} />
      {STAGE_ROWS.map((v, i) => {
        const span = 200 - i * 10;
        // stroke · gap · dot: the audience row as a dashed line with a dot at each end
        return (
          <g key={v}>
            <Stroke d={pathOf([P(-span + 34, v, z), P(span - 34, v, z)])} range={[0.5 - 0.5 * d3, 0.5 + 0.5 * d3]} width={SW * 0.8 * k} color={col} />
            <FaceDot P={P} u={-span} v={v} z={z} r={6 * k} color={col} s={still ? 1 : prog(f, CALLOUTS[1] + 10, 8, "overshoot")} />
            <FaceDot P={P} u={span} v={v} z={z} r={6 * k} color={col} s={still ? 1 : prog(f, CALLOUTS[1] + 10, 8, "overshoot")} />
          </g>
        );
      })}
    </g>
  );
};

const RoomGlyph: React.FC<GlyphProps> = ({ P, z, f, e, still }) => {
  const col = glyphColor(e);
  const k = P.k;
  return (
    <g>
      {SEATS.map((s, i) => {
        if (s.u === ROOM_SPOT[0] && s.v === ROOM_SPOT[1]) return null;
        // rows fill from the front (nearest the viewer) to the back, on 16ths; within a row, from the centre out
        const row = 4 - s.row;
        const p = still ? 1 : prog(f, TL.seats + row * TL.seatStep + Math.abs(s.u) / 120, 8, "overshoot");
        return <FaceDot key={i} P={P} u={s.u} v={s.v} z={z} r={7 * k} color={col} s={p} />;
      })}
    </g>
  );
};

const GuestsGlyph: React.FC<GlyphProps> = ({ P, z, f, e, still }) => {
  const col = glyphColor(e);
  const k = P.k;
  const d = still ? 1 : prog(f, CALLOUTS[3] - 10, 14, "pen");
  const [top, bot] = stadiumHalves(ARRIVAL.A, ARRIVAL.R, ARRIVAL.cu, ARRIVAL.cv);
  // after the welcome, the queue steps forward one place (travel ease, staggered from the front)
  return (
    <g>
      <Stroke d={projPath(P, top, z)} draw={d} width={SW * 0.8 * k} color={col} />
      <Stroke d={projPath(P, bot, z)} draw={d} width={SW * 0.8 * k} color={col} />
      {GUEST_QUEUE.map(([u, v], i) => {
        const at = TL.guestsIn + (GUEST_QUEUE.length - 1 - i) * TL.guestStep;
        const s = still ? 1 : prog(f, at + 4, 8, "overshoot");
        const step = still ? 0 : prog(f, TL.toggleOn + 4 + (GUEST_QUEUE.length - 1 - i) * 2, 10, "travel");
        // each guest hops in from one place back
        const hopIn = still ? 1 : prog(f, at, 10, "arrive");
        const uu = u - 50 * (1 - hopIn) + 50 * step;
        const lift = still ? 0 : 26 * Math.sin(Math.PI * clamp01((f - at) / 10)) * (f < at + 10 ? 1 : 0);
        return <FaceDot key={i} P={P} u={uu} v={v} z={z + lift} r={10 * k} color={col} s={s} />;
      })}
    </g>
  );
};

const MomentGlyph: React.FC<GlyphProps> = ({ P, z, f, e, still }) => {
  const col = glyphColor(e);
  const k = P.k;
  return (
    <g>
      {MOMENT_RINGS.map((R, i) => {
        const at = TL.rings[i];
        const d = still ? 1 : prog(f, at, 12, "pen");
        const g = still ? 1 : lerp(0.72, 1, prog(f, at, 16, "arrive"));
        // two halves from the front of the ring to the back, so it draws round symmetrically
        const front = Math.PI / 2 - (28 * Math.PI) / 180;
        const a = ring(R * g, 0, 0, front, 96).slice(0, 49);
        const b = ring(R * g, 0, 0, front, 96).map(([u, v]) => [u, v] as [number, number]);
        const bHalf = b.slice(48).reverse();
        return (
          <g key={i}>
            <Stroke d={projPath(P, a, z)} draw={d} width={SW * 0.7 * k} color={col} />
            <Stroke d={projPath(P, bHalf, z)} draw={d} width={SW * 0.7 * k} color={col} />
          </g>
        );
      })}
    </g>
  );
};

const GLYPHS = [StoryGlyph, StageGlyph, RoomGlyph, GuestsGlyph, MomentGlyph];

/** glyph j is drawn once its callout has begun */
const glyphStart = (j: number) => [TL.storyDraw, TL.stageDraw, CALLOUTS[2] - 14, TL.guestsIn, CALLOUTS[4] - 14][j];

// ------------------------------------------------------------------ the hero dot

type HeroPose = { x: number; y: number; r: number; xf: DotXf; anchor?: "bottom" | "center"; layer: number };

/** hero rest geometry on plate j (live: follows the plate), radius r */
function spot(j: number, f: number, uv: [number, number] = SPOTS[j], r = SPOT_R[j]) {
  const P = projector(baseAt(f));
  const [x, y] = P(uv[0], uv[1], plateZ(j, f));
  return { x, y: y - r, r };
}

function heroPose(f: number, fps: number, stop: { x: number; y: number; r: number }, titleStop: { x: number; y: number; r: number }): HeroPose {
  const ride = (j: number) => spot(j, f, [0, 0], SPOT_R[4]);
  const rideAt = (j: number, ff: number) => spot(j, ff, [0, 0], SPOT_R[4]);
  // the guests' capsule: the hero is its knob
  const knobAt = (ff: number) => {
    const tog = toggleAnim(ff, fps, { drawAt: 0, onAt: TL.toggleOn - 9, onDur: 9 });
    const u = lerp(KNOB_OFF[0], KNOB_ON[0], tog.on);
    const P = projector(baseAt(ff));
    const [x, y] = P(u, 0, plateZ(3, ff));
    return { x, y: y - SPOT_R[3], r: SPOT_R[3], xf: { ...REST, ...tog.knobXf } };
  };
  type Hop = { f0: number; f1: number; a: () => { x: number; y: number; r: number }; b: () => { x: number; y: number; r: number }; live: () => { x: number; y: number; r: number }; apex: number; layer: number };
  const hops: Hop[] = [
    { f0: TL.heroDepart, f1: PLATE_LAND[0] + 2, a: () => stop, b: () => rideAt(0, PLATE_LAND[0] + 8), live: () => ride(0), apex: 150, layer: 9 },
    ...[1, 2, 3, 4].map((j) => ({
      f0: PLATE_LAND[j] - 5, f1: PLATE_LAND[j] + 3, a: () => rideAt(j - 1, PLATE_LAND[j] - 5), b: () => rideAt(j, PLATE_LAND[j] + 8), live: () => ride(j), apex: 46, layer: 9,
    })),
    { f0: TL.diveDepart, f1: CALLOUTS[0], a: () => rideAt(4, TL.diveDepart), b: () => spot(0, CALLOUTS[0]), live: () => spot(0, f), apex: 70, layer: 0 },
    ...[1, 2, 3].map((k) => ({
      f0: CALLOUTS[k] - TL.hopLead, f1: CALLOUTS[k], a: () => spot(k - 1, CALLOUTS[k] - TL.hopLead), b: () => spot(k, CALLOUTS[k]), live: () => (k === 3 ? knobAt(f) : spot(k, f)), apex: 80, layer: k,
    })),
    { f0: CALLOUTS[4] - TL.hopLead, f1: CALLOUTS[4], a: () => knobAt(CALLOUTS[4] - TL.hopLead), b: () => spot(4, CALLOUTS[4]), live: () => spot(4, f), apex: 80, layer: 4 },
    { f0: TL.titleStop - 12, f1: TL.titleStop, a: () => spot(4, TL.titleStop - 12), b: () => titleStop, live: () => titleStop, apex: 150, layer: 9 },
  ];
  // before the first hop: drop onto the hook's full stop
  if (f < hops[0].f0) {
    const xf = dropLandAt(f, TL.stopLand, fps, { fromPx: stop.y + 60, unit: stop.r / 12.75, h1: 16, e: 0.3 });
    const pre = anticipation(f, hops[0].f0, 4, 0.16);
    return { ...stop, xf: pre > 0 ? { ...xf, ...squash(pre) } : xf, layer: 9 };
  }
  let i = 0;
  for (let n = 0; n < hops.length; n++) if (f >= hops[n].f0) i = n;
  const h = hops[i];
  const next = hops[i + 1];
  const pre = next ? anticipation(f, next.f0, 4, 0.16) : 0;
  if (f < h.f1) {
    const m = hopPose(f, fps, h.a(), h.b(), h.f0, h.f1, h.apex);
    return { x: m.x, y: m.y, r: m.r, xf: { ...REST, ...m.xf }, layer: 9 };
  }
  // landed: follow the plate, squash on contact then settle (hopPose gives the landing squash)
  const m = hopPose(f, fps, h.a(), h.b(), h.f0, h.f1, h.apex);
  const live = h.live() as { x: number; y: number; r: number; xf?: DotXf };
  let xf: DotXf = { ...REST, ...m.xf };
  let anchor: "bottom" | "center" | undefined;
  if (live.xf && f >= TL.toggleOn - 13) {
    xf = { ...REST, ...live.xf };
    anchor = "center";
    return { x: live.x, y: live.y + live.r, r: live.r, xf: pre > 0 ? { ...xf, ...squash(pre) } : xf, anchor, layer: h.layer };
  }
  // the moment: the hero pulses on each ring
  if (i === hops.length - 2) {
    let pulse = 0;
    TL.rings.forEach((rf) => (pulse += 0.22 * Math.sin(Math.PI * clamp01((f - rf) / 10)) * (f >= rf && f < rf + 10 ? 1 : 0)));
    if (pulse > 0) xf = { ...xf, sx: xf.sx * (1 + pulse), sy: xf.sy * (1 + pulse) };
  }
  // idle: once settled on a layer, the dot breathes quietly (a live status light), until it leaves
  if (h.layer <= 4 && f > h.f1 + 18) {
    const fade = next ? 1 - clamp01((f - (next.f0 - 14)) / 8) : 1;
    const b = breathe(f - (h.f1 + 18), 40, 0.07 * fade);
    xf = { ...xf, sx: xf.sx * b, sy: xf.sy * b };
  }
  if (pre > 0) xf = { ...xf, ...squash(pre) };
  return { x: live.x, y: live.y, r: live.r, xf, anchor, layer: h.layer };
}

// ------------------------------------------------------------------ the figure

const Figure: React.FC<{ f: number; P: Proj; z: number[]; hero?: React.ReactNode; heroLayer?: number; still?: boolean; emph?: number[] }> = ({ f, P, z, hero, heroLayer = 9, still, emph }) => {
  const items: React.ReactNode[] = [];
  // the explode axis: a dashed centre line through the stack, seen in the gaps between the plates
  const ax = still ? 1 : prog(f, TL.explode, 16, "pen");
  const axGone = still ? 0 : prog(f, TL.close - 2, 12, "draw");
  if (ax > 0 && axGone < 1) {
    const [x0, y0] = P(0, 0, z[0]);
    const [, y1] = P(0, 0, z[4] + 70);
    const len = y0 - y1;
    items.push(
      <line key="axis" x1={x0} x2={x0} y1={y0 - axGone * len} y2={y0 - ax * len} stroke={C.violet200} strokeWidth={3 * P.k} strokeDasharray={`${14 * P.k} ${12 * P.k}`} strokeLinecap="round" />,
    );
  }
  for (let j = 0; j < 5; j++) {
    const visible = still || f >= PLATE_LAND[j] - 11;
    if (visible) {
      items.push(<Plate key={"p" + j} P={P} z={z[j]} />);
      if (still || f >= glyphStart(j)) {
        const G = GLYPHS[j];
        items.push(<G key={"g" + j} P={P} z={z[j]} f={f} e={emph ? emph[j] : emphAt(j, f)} still={still} />);
      }
    }
    if (heroLayer === j) items.push(<g key="hero">{hero}</g>);
  }
  if (heroLayer > 4) items.push(<g key="hero">{hero}</g>);
  return <g>{items}</g>;
};

/** numbered callout tags on the right: a leader from the plate's right tip and the layer number */
const Tags: React.FC<{ f: number; P: Proj; z: number[]; still?: boolean }> = ({ f, P, z, still }) => {
  const out: React.ReactNode[] = [];
  for (let j = 0; j < 5; j++) {
    const at = CALLOUTS[j] - 2;
    if (!still && f < at - 4) continue;
    const [tx, ty] = P(RIGHT_TIP[0], RIGHT_TIP[1], z[j]);
    const e = still ? (j === 4 ? 1 : 0.35) : emphAt(j, f);
    const col = mixHex(C.violet400, C.violet, e);
    const x0 = tx + 20, x1 = W - SAFE.side - 74;
    const d = still ? 1 : prog(f, at - 4, 10, "pen");
    const gone = still ? 0 : prog(f, TL.close - 8, 9, "drop");
    const base = snap(ty + 11);
    out.push(
      <g key={j}>
        {x1 > x0 ? <Stroke d={linePath(x0, ty, x1, ty)} range={[gone, d]} width={3} color={col} /> : null}
        <g transform={`translate(0 ${(ty + 11 - base).toFixed(2)})`}>
          <Label text={COPY[j].n} x={W - SAFE.side} baseline={base} frame={still ? 0 : f} anchor="end" color={col} reveal={still ? undefined : { start: at, dur: 10 }} exit={still ? undefined : { start: TL.close - 8, dur: 9, ease: "drop", dir: "down" }} />
        </g>
      </g>,
    );
  }
  return <g>{out}</g>;
};

const hookLayout = () => layoutText(["Annual day.", "Launch.", "Town hall.", "Offsite."], "display", SAFE.side - 6, HOOK.line1, { stop: "dot" });
const titleLayout = () => layoutText(["Corporate", "Events."], "h1", SAFE.side - 4, TITLE.line1, { stop: "dot" });

// ------------------------------------------------------------------ cover (still)

const Cover: React.FC = () => {
  usePheFont();
  const big = layoutText(["03"], { size: 420, lh: 400, weight: 500, tracking: -0.06 }, SAFE.side - 14, 760);
  const title = layoutText(["Corporate", "Events."], "h1", SAFE.side - 4, 1048);
  const mark = placeLogo("mark", { width: 176, left: SAFE.side, top: 1504 });
  const k = 0.5;
  const P = projector(1236, 790, k);
  const z = [0, 1, 2, 3, 4].map((j) => j * PITCH.overview * 0.95);
  const s = P(0, 0, z[4]);
  const heroR = 17 * k * 1.2;
  return (
    <PheFrame ground="white">
      <ToggleField x={0} y={0} w={W} h={250} u={64} color={C.violet200} accent={false} seed={3} />
      <ToggleField x={0} y={1670} w={W} h={250} u={64} color={C.violet200} accent={false} seed={5} />
      <Label text="Anatomy" x={SAFE.side} baseline={384} frame={0} />
      <Label text="Fig. 03 / 07" x={W - SAFE.side} baseline={384} frame={0} anchor="end" color={C.violet} />
      <TextBlock layout={big} frame={0} color={C.violet} />
      {Array.from({ length: 7 }, (_, i) =>
        i === 2 ? <circle key={i} cx={SAFE.side + 16 + i * 46} cy={864} r={17} fill={C.blue} /> : <circle key={i} cx={SAFE.side + 16 + i * 46} cy={864} r={8} fill="none" stroke={C.violet200} strokeWidth={3} />,
      )}
      <TextBlock layout={title} frame={0} color={C.violet} />
      <Figure f={0} P={P} z={z} still emph={[0, 0, 0, 0, 1]} hero={null} />
      <circle cx={s[0]} cy={s[1] - heroR} r={heroR} fill={C.violet} />
      <PheLogo place={mark} />
      <Label text="New every Friday" x={W - SAFE.side} baseline={1552} frame={0} anchor="end" color={C.violet} />
    </PheFrame>
  );
};

// ------------------------------------------------------------------ the film

export const PheReel2027W13: React.FC<{ muted?: boolean; debug?: boolean | "force"; cover?: boolean }> = ({ muted = false, debug = false, cover = false }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();
  if (cover) return <Cover />;

  const hook = hookLayout();
  const title = titleLayout();
  const stop = hook.stop!;
  const tStop = title.stop!;

  const P = projector(baseAt(f) + sinkAt(f));
  const z = [0, 1, 2, 3, 4].map((j) => plateZ(j, f));
  const showHero = f < END_MOUNT;
  let hero: React.ReactNode = null;
  let heroLayer = 9;
  if (showHero) {
    const h = heroPose(f, fps, stop, tStop);
    // the hero follows the figure as it sinks only while it is on a plate
    hero = <Dot x={h.x} y={h.y} r={h.r} xf={h.xf} anchor={h.anchor} color={C.blue} />;
    heroLayer = h.layer;
  }

  // captions
  const captions = CALLOUTS.map((at, i) => {
    const exitAt = i < 4 ? CALLOUTS[i + 1] - 13 : TL.close - 8;
    if (f < at - 10 || f > exitAt + 16) return null;
    const exit = i < 4 ? { start: exitAt, dur: 8, ease: "exit" as const, dir: "up" as const } : { start: exitAt, dur: 10, ease: "drop" as const, dir: "down" as const };
    const c = COPY[i];
    const head = layoutText([c.title], "h2", SAFE.side - 3, TEXT.title);
    const desc = layoutText("lines" in c && c.lines ? c.lines : wrap(c.desc, "bodyL", 860), "bodyL", SAFE.side, TEXT.desc);
    return (
      <g key={i}>
        <Label text={`${c.n} / 05`} x={SAFE.side} baseline={TEXT.label} frame={f} reveal={{ start: at - 4, dur: 12 }} exit={exit} />
        <TextBlock layout={head} frame={f} color={C.violet} reveal={{ start: at - 2, dur: 14, by: "line" }} exit={{ ...exit, start: exitAt + 1 }} />
        <TextBlock layout={desc} frame={f} color={C.ink} reveal={{ start: at + 1, stagger: 3, dur: 14, by: "line" }} exit={{ ...exit, start: exitAt + 2, stagger: 1 }} />
      </g>
    );
  });
  const ruleD = prog(f, CALLOUTS[0] - 12, 14, "pen");
  const ruleGone = prog(f, TL.close - 6, 12, "draw");

  return (
    <PheFrame ground="white" debug={debug} html={muted ? null : <Html5Audio src={staticFile("reels2027/w13/score.wav")} />}>
      {/* hook */}
      {f < TL.hookExit + 24 ? (
        <g>
          <Label text="Anatomy · Fig. 03" x={SAFE.side} baseline={HOOK.label} frame={f} reveal={{ start: -2, dur: 12 }} exit={{ start: TL.hookExit, dur: 10, ease: "drop", dir: "down" }} />
          {hook.lines.map((_, i) => (
            <TextBlock
              key={i}
              layout={{ ...hook, lines: [hook.lines[i]], baselines: [hook.baselines[i]], lineWidths: [hook.lineWidths[i]] }}
              frame={f}
              color={C.violet}
              reveal={{ start: HOOK_LINES[i], dur: 12, by: "line", ease: "enter" }}
              exit={{ start: TL.hookExit + 1 + i * 2, dur: 10, ease: "drop", dir: "down" }}
            />
          ))}
          <TextBlock
            layout={layoutText(["Every one is built in five layers."], "bodyL", SAFE.side, snap(hook.baselines[3] + 96))}
            frame={f}
            color={C.ink}
            reveal={{ start: TL.gloss, dur: 14 }}
            exit={{ start: TL.hookExit + 8, dur: 10, ease: "drop", dir: "down" }}
          />
        </g>
      ) : null}

      {/* figure */}
      {f < TL.outro + 20 ? (
        <g>
          <Figure f={f} P={P} z={z} hero={showHero && heroLayer <= 4 ? hero : null} heroLayer={heroLayer} />
          <Tags f={f} P={P} z={z} />
        </g>
      ) : null}

      {/* caption band */}
      {ruleD > 0 && ruleGone < 1 ? <Stroke d={linePath(SAFE.side, RULE_Y, W - SAFE.side, RULE_Y)} range={[ruleGone, ruleD]} width={3} color={C.violet} /> : null}
      {f >= CALLOUTS[0] - 10 && f < TL.close + 8 ? (
        <Label text="Fig. 03" x={W - SAFE.side} baseline={TEXT.label} frame={f} anchor="end" color={C.violet400} reveal={{ start: CALLOUTS[0] - 6, dur: 12 }} exit={{ start: TL.close - 8, dur: 10, ease: "drop", dir: "down" }} />
      ) : null}
      {captions}

      {/* title */}
      {f >= TL.titleIn - 4 && f < TL.outro + 20 ? (
        <g>
          <Label text="Fig. 03 / 07" x={SAFE.side} baseline={TITLE.label} frame={f} reveal={{ start: TL.titleIn - 2, dur: 12 }} exit={{ start: TL.outro, dur: 10, ease: "drop", dir: "down" }} />
          <TextBlock layout={title} frame={f} color={C.violet} reveal={{ start: TL.titleIn, stagger: 6, dur: 16, by: "line" }} exit={{ start: TL.outro + 1, stagger: 2, dur: 10, ease: "drop", dir: "down" }} />
        </g>
      ) : null}

      {/* the hero, when it is not standing on a plate */}
      {showHero && heroLayer > 4 ? hero : null}

      {/* end card */}
      {f >= END_MOUNT ? <EndCard frame={f} fps={fps} beats={TL.beats} heroFrom={tStop} heroDepart={TL.heroToE} /> : null}
    </PheFrame>
  );
};
