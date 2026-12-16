/**
 * The PhE mark and lockups, rendered from the brand's master geometry (brand/code/phe-logo.js, copied verbatim to
 * ./brand). Nothing is retraced: strokes are the master centre lines at stroke 24 with round caps, dots r 12.75,
 * the wordmark is the master outline. Only uniform scale + translate are ever applied to the mark.
 *
 * Animation = a Pose per frame: each stroke's drawn range along its centre line, each dot's offset and
 * squash/stretch about its ground contact, the wordmark's rise. Presets: drawDrop, dotRun, peoplePlaces, breathe.
 */
import React, { useState } from "react";
import { GEOMETRY, LOCKUPS, WORDMARK, DOT_IDS, STROKE_IDS, drop, ease, seg, clamp01, lerp, hop, bounceContacts, pose as brandPose, restPose, viewBox, wordClipTop, type Pose, type DotId, type StrokeId, type DotPose } from "./brand/phe-logo.js";
import { C } from "./tokens";
import { W as FW, H as FH } from "./Layout";

export type { Pose, DotId, StrokeId, DotPose };
export { GEOMETRY, STROKE_IDS, DOT_IDS };

export type LogoLayout = "mark" | "primary" | "horizontal" | "stacked";
/** Brand colourways only (guidelines p.12): Violet + blue dots (default), all Violet, all Blue, white, black. */
export type LogoVariant = "twotone" | "violet" | "blue" | "white" | "black";
const VARIANT: Record<LogoVariant, { fg: string; dot: string }> = {
  twotone: { fg: C.violet, dot: C.blue },
  violet: { fg: C.violet, dot: C.violet },
  blue: { fg: C.blue, dot: C.blue },
  white: { fg: C.white, dot: C.white },
  black: { fg: "#000000", dot: "#000000" },
};

/** Minimum on-screen widths (guidelines): mark 120 px, stacked/primary 160 px, horizontal 360 px. */
export const MIN_WIDTH: Record<LogoLayout, number> = { mark: 120, primary: 160, stacked: 160, horizontal: 360 };
/** Clear space: two dot diameters = 51 units on every side */
export const CLEAR_UNITS = GEOMETRY.clear;

// ------------------------------------------------------------------ placement

export interface LogoPlace {
  layout: LogoLayout;
  /** px of the viewBox origin */
  x: number;
  y: number;
  /** px per logo unit */
  k: number;
  vb: [number, number, number, number];
  /** size in px */
  w: number;
  h: number;
  /** clear space in px */
  clear: number;
  /** a point in logo units -> px */
  px: (ux: number, uy: number) => { x: number; y: number };
  /** rest centre + radius (px) of a dot */
  dot: (id: DotId) => { x: number; y: number; r: number };
  /** frame edges in logo units (for entrances from off-frame) */
  edges: { left: number; right: number; top: number; bottom: number };
}

/**
 * Place a layout by its left/top or centre, sized by width (px) or k (px per unit). Throws below minimum size.
 */
export function placeLogo(layout: LogoLayout, o: { width?: number; k?: number; left?: number; top?: number; cx?: number; cy?: number; frameW?: number; frameH?: number }): LogoPlace {
  const vb = viewBox(layout, 0) as [number, number, number, number];
  const k = o.k ?? (o.width ?? 600) / vb[2];
  const w = vb[2] * k, h = vb[3] * k;
  if (w < MIN_WIDTH[layout] - 0.5) throw new Error(`PheLogo: ${layout} at ${w.toFixed(0)} px is below the ${MIN_WIDTH[layout]} px minimum`);
  const left = o.left ?? (o.cx !== undefined ? o.cx - w / 2 : 0);
  const top = o.top ?? (o.cy !== undefined ? o.cy - h / 2 : 0);
  const x = left - vb[0] * k, y = top - vb[1] * k;
  const fw = o.frameW ?? FW, fh = o.frameH ?? FH;
  const D = Object.fromEntries(GEOMETRY.dots.map((d) => [d.id, d]));
  return {
    layout, x, y, k, vb, w, h, clear: CLEAR_UNITS * k,
    px: (ux, uy) => ({ x: x + ux * k, y: y + uy * k }),
    dot: (id) => ({ x: x + D[id].x * k, y: y + D[id].y * k, r: D[id].r * k }),
    edges: { left: -x / k, right: (fw - x) / k, top: -y / k, bottom: (fh - y) / k },
  };
}

// ------------------------------------------------------------------ poses (t in seconds)

type DrawDropTiming = { strokes: Record<StrokeId, [number, number]>; beats: [number, number, number]; word: [number, number] };
/** The brand preset (5 s, 150 bpm): brand/code/phe-logo.js PRESETS['draw-drop'] */
export const DRAW_DROP_BRAND: DrawDropTiming = {
  strokes: { P: [0.3, 1.05], "h-stem": [0.8, 1.2], "h-arch": [1.1, 1.58], "E-top": [1.32, 1.72], "E-bowl": [1.55, 2.25] },
  beats: [2.55, 2.95, 3.35],
  word: [3.75, 4.35],
};
/** The guidelines' logo sting (p.41, ~2.1 s): strokes 0-0.7 s, dots ~0.6 / 0.8 / 1.0 s, wordmark ~1.3 s */
export const DRAW_DROP_STING: DrawDropTiming = {
  strokes: { P: [0.0, 0.5], "h-stem": [0.2, 0.46], "h-arch": [0.38, 0.68], "E-top": [0.46, 0.7], "E-bowl": [0.52, 0.9] },
  beats: [0.8, 1.0, 1.2],
  word: [1.3, 1.75],
};

/**
 * Draw + drop: strokes draw on along their centre lines, the three dots drop in and bounce-land one per beat,
 * then the wordmark rises. Timing is a parameter so the dots can land on a film's beat grid.
 */
export function drawDropPose(
  t: number,
  o: Partial<DrawDropTiming> & { dropHeight?: number; fadeIn?: boolean; drawEase?: (u: number) => number } = {},
): Pose {
  const T = { ...DRAW_DROP_BRAND, ...o };
  const de = o.drawEase ?? ease.inOutCubic;
  const p = restPose();
  for (const id of STROKE_IDS) {
    const [a, b] = T.strokes[id];
    p.strokes[id] = [0, de(seg(t, a, b))];
  }
  DOT_IDS.forEach((id, i) => {
    p.dots[id] = drop(t - T.beats[i], { H: o.dropHeight ?? 340, fadeIn: o.fadeIn ?? false });
  });
  const u = seg(t, T.word[0], T.word[1]);
  p.word = { y: 46 * (1 - ease.outCubic(u)), o: u > 0 ? 1 : 0 };
  return p;
}
/** Shift a timing so dot i lands on given seconds (keeps stroke/word offsets relative to the first dot). */
export function timingOnBeats(base: DrawDropTiming, landSec: [number, number, number]): DrawDropTiming {
  const d = landSec[0] - base.beats[0];
  const strokes = Object.fromEntries(Object.entries(base.strokes).map(([k, [a, b]]) => [k, [a + d, b + d]])) as DrawDropTiming["strokes"];
  return { strokes, beats: landSec, word: [base.word[0] + (landSec[2] - base.beats[2]), base.word[1] + (landSec[2] - base.beats[2])] };
}

/** Dot run (brand preset, 5 s): one dot bounces in; each touch-down leaves a dot and sprouts that letter. */
export const dotRunPose = (t: number, speed = 1): Pose => brandPose("dot-run", t * speed, { fadeIn: false });
/** Idle: the dots breathe one after another (seamless 4 s loop, grows from the baseline). */
export const breathePose = (t: number, amplitude = 0.1): Pose => brandPose("breathe", t, { amplitude });
/** Bounce timings (s after first impact) of a drop, for sound cues */
export const dropContacts = () => bounceContacts().map((c) => c.t);

/** the resting logo */
export { restPose };

// ------------------------------------------------------------------ render

let uid = 0;

export interface PheLogoProps {
  place: LogoPlace;
  pose?: Pose;
  variant?: LogoVariant;
  /** dots rendered by the caller instead (match cuts) */
  hideDots?: DotId[];
  /** clip the wordmark to its band so it rises from behind a line (default true) */
  wordClip?: boolean;
}

const dotTransform = (d: { x: number; y: number; r: number }, q: DotPose) =>
  `translate(${d.x + q.x} ${d.y + d.r + q.y}) scale(${q.sx} ${q.sy})`;

/** The PhE mark / lockup in an SVG. */
export const PheLogo: React.FC<PheLogoProps> = ({ place, pose, variant = "twotone", hideDots, wordClip = true }) => {
  const [id] = useState(() => `phe-word-${++uid}`);
  const ps = pose ?? restPose();
  const col = VARIANT[variant];
  const lock = LOCKUPS[place.layout];
  const hasMark = place.layout === "mark" || lock?.mark;
  const words = lock?.words ?? [];
  const w = ps.word ?? { y: 0, o: 1 };
  const clipTop = words.length ? wordClipTop(place.layout) : 0;
  return (
    <g transform={`translate(${place.x} ${place.y}) scale(${place.k})`}>
      {hasMark ? (
        <g fill="none" stroke={col.fg} strokeWidth={GEOMETRY.w} strokeLinecap="round" strokeLinejoin="round">
          {GEOMETRY.strokes.map((st) => {
            const [a, b] = ps.strokes[st.id];
            if (b - a <= 1e-4) return null;
            const partial = a > 1e-4 || b < 1 - 1e-4;
            return <path key={st.id} d={st.d} {...(partial ? { pathLength: 1, strokeDasharray: `${b - a} 3`, strokeDashoffset: -a } : {})} />;
          })}
        </g>
      ) : null}
      {hasMark ? (
        <g fill={col.dot}>
          {GEOMETRY.dots.map((d) => {
            const q = ps.dots[d.id];
            if (!q || q.o <= 0 || hideDots?.includes(d.id)) return null;
            return (
              <g key={d.id} transform={dotTransform(d, q)} opacity={q.o < 1 ? q.o : undefined}>
                <circle cx={0} cy={-d.r} r={d.r} />
              </g>
            );
          })}
        </g>
      ) : null}
      {words.length && w.o > 0 ? (
        <g>
          {wordClip ? (
            <defs>
              <clipPath id={id}>
                <rect x={place.vb[0] - 1000} y={clipTop} width={place.vb[2] + 2000} height={10000} />
              </clipPath>
            </defs>
          ) : null}
          <g fill={col.fg} clipPath={wordClip ? `url(#${id})` : undefined}>
            {words.map((wd, i) => (
              <path key={i} transform={`translate(${wd.x} ${wd.y + w.y}) scale(${wd.k})`} d={WORDMARK.texts[wd.text].d} />
            ))}
          </g>
        </g>
      ) : null}
    </g>
  );
};

// ------------------------------------------------------------------ people + places (port of brand/animation/people-places.html)

/**
 * (C) People + places = experiences, 6 s. A pill (people) slides in, a circle (places) arrives, hops into the
 * pill and switches it on; the switched-on toggle morphs into the E's top bar, its knob becomes the E's dot; the
 * rest of the mark draws on, the P and h dots land on the beat, the knob drops last, the wordmark rises.
 * Renders the primary lockup. Coordinates are logo units, exactly as the brand HTML.
 */
export const PEOPLE_PLACES_DURATION = 6.0;
const PP = (() => {
  const S = Object.fromEntries(GEOMETRY.strokes.map((s) => [s.id, s]));
  const D = Object.fromEntries(GEOMETRY.dots.map((d) => [d.id, d]));
  const PH = 128, PW = 300, RING = 24, KR = 30;
  const PC = { x: 185, y: 112 };
  const KL = PC.x - PW / 2 + PH / 2, KRx = PC.x + PW / 2 - PH / 2;
  const CIRC = { x: 405, y: PC.y };
  const nums = (S["E-top"].d.match(/[\d.]+/g) ?? []).map(Number);
  const ET = { x0: nums[0], y: nums[1], x1: nums[2] };
  const T = {
    pillIn: [0.1, 0.85], circIn: [0.2, 0.95], hop: [1.0, 1.45], toggle: [1.7, 2.15], morph: [2.45, 3.0],
    strokes: { P: [2.9, 3.45], "h-stem": [3.05, 3.4], "h-arch": [3.31, 3.72], "E-bowl": [3.25, 3.8] } as Record<string, [number, number]>,
    beats: { P: 3.95, h: 4.25, E: 4.55 }, word: [4.8, 5.35],
  } as const;
  const EDH = D.E.y - ET.y;
  return { S, D, PH, PW, RING, KR, PC, KL, KRx, CIRC, ET, T, EDH, EDtf: Math.sqrt((2 * EDH) / 4200) };
})();

/** sound / sync cues of people-places (seconds) */
export function peoplePlacesCues() {
  const { T } = PP;
  const c: Array<{ t: number; kind: string; v: number; dur?: number; pan?: number; id?: string }> = [
    { t: T.pillIn[0], kind: "whoosh", dur: 0.75, v: 0.7, pan: -0.5 }, { t: T.circIn[0], kind: "whoosh", dur: 0.75, v: 0.6, pan: 0.5 },
    { t: T.circIn[1] - 0.05, kind: "tick", v: 0.5 }, { t: T.hop[0], kind: "tick", v: 0.35 }, { t: T.hop[1], kind: "pop", v: 1 },
    { t: T.toggle[0], kind: "whoosh", dur: 0.45, v: 0.35 }, { t: T.toggle[1], kind: "toggle", v: 1 }, { t: T.morph[0], kind: "whoosh", dur: 0.55, v: 0.8 },
    { t: T.word[0], kind: "rise", dur: 0.55, v: 0.6 },
  ];
  for (const [id, [a, b]] of Object.entries(T.strokes)) c.push({ t: a, kind: "whoosh", id, dur: b - a, v: 0.35 });
  (["P", "h", "E"] as const).forEach((id) => c.push({ t: T.beats[id], kind: "land", id, v: 1 }));
  return c.sort((a, b) => a.t - b.t);
}

export const PeoplePlaces: React.FC<{ place: LogoPlace; t: number; variant?: LogoVariant }> = ({ place, t, variant = "twotone" }) => {
  const { S, D, PH, PW, RING, KR, PC, KL, KRx, CIRC, ET, T, EDH, EDtf } = PP;
  const col = VARIANT[variant];
  const L = place.edges;
  const dropHeight = Math.max(340, 150 - L.top + 40);
  // logo after the morph
  const p = restPose();
  for (const id of STROKE_IDS) p.strokes[id] = [0, 0];
  for (const [id, [a, b]] of Object.entries(T.strokes)) p.strokes[id as StrokeId] = [0, ease.inOutCubic(seg(t, a, b))];
  p.strokes["E-top"] = t >= T.morph[1] ? [0, 1] : [0, 0];
  p.dots.P = drop(t - T.beats.P, { H: dropHeight, fadeIn: false });
  p.dots.h = drop(t - T.beats.h, { H: dropHeight, fadeIn: false });
  p.dots.E = t >= T.beats.E - EDtf ? drop(t - T.beats.E, { H: EDH, fadeIn: false, h1: 30 }) : { x: 0, y: 0, sx: 1, sy: 1, o: 0 };
  const u = seg(t, T.word[0], T.word[1]);
  p.word = { y: 46 * (1 - ease.outCubic(u)), o: u > 0 ? 1 : 0 };

  const m = ease.inOutCubic(seg(t, T.morph[0], T.morph[1]));
  const bar = (x0: number, x1: number, y: number, w: number, key: string) => (
    <path key={key} d={`M${x0} ${y}L${Math.max(x1, x0 + 1e-3)} ${y}`} stroke={col.fg} strokeWidth={w} strokeLinecap="round" fill="none" />
  );
  const ring = (cx: number, cy: number, w: number, h: number, th: number) => {
    const r = (h - th) / 2, x0 = cx - w / 2 + h / 2, x1 = cx + w / 2 - h / 2;
    return <path d={`M${x0} ${cy - r}L${x1} ${cy - r}A${r} ${r} 0 0 1 ${x1} ${cy + r}L${x0} ${cy + r}A${r} ${r} 0 0 1 ${x0} ${cy - r}Z`} stroke={col.fg} strokeWidth={th} fill="none" />;
  };
  const concept: React.ReactNode[] = [];
  if (t < T.morph[1]) {
    const px = t < T.pillIn[1] ? lerp(L.left - PW, PC.x, ease.outCubic(seg(t, T.pillIn[0], T.pillIn[1]))) : PC.x;
    if (t < T.morph[0]) {
      concept.push(<g key="ring">{ring(px, PC.y, PW, PH, RING)}</g>);
      const k = ease.inOutCubic(seg(t, T.toggle[0], T.toggle[1]));
      if (k > 0) concept.push(bar(KL, lerp(KL, KRx, k), PC.y, PH, "fill"));
    } else {
      const cx = lerp(PC.x, (ET.x0 + ET.x1) / 2, m), cy = lerp(PC.y, ET.y, m);
      const half = lerp((PW - PH) / 2, (ET.x1 - ET.x0) / 2, m), w = lerp(PH, GEOMETRY.w, m);
      concept.push(bar(cx - half, cx + half, cy, w, "morph"));
    }
  }
  if (t < T.beats.E - EDtf) {
    let x: number, y: number, r = KR, sx = 1, sy = 1;
    if (t < T.hop[0]) {
      const a = seg(t, T.circIn[0], T.circIn[1]);
      x = lerp(L.right + KR, CIRC.x, ease.outCubic(a));
      y = CIRC.y;
      const sq = 0.18 * Math.sin(Math.PI * seg(t, T.circIn[1] - 0.12, T.circIn[1] + 0.05));
      sx = 1 + sq; sy = 1 - sq;
      const pre = Math.sin(Math.PI * seg(t, T.hop[0] - 0.12, T.hop[0])) * 0.15;
      sx += pre; sy -= pre;
    } else if (t < T.hop[1]) {
      const h = hop(t, T.hop[0], T.hop[1], CIRC.x, CIRC.y, KL, PC.y, 150);
      x = h.x; y = h.y;
      const st = Math.min(0.18, Math.abs(h.vy) / 5000);
      sx = 1 - st * 0.5; sy = 1 + st;
    } else if (t < T.morph[0]) {
      x = lerp(KL, KRx, ease.inOutCubic(seg(t, T.toggle[0], T.toggle[1])));
      y = PC.y;
      const sq = 0.25 * Math.sin(Math.PI * seg(t, T.hop[1], T.hop[1] + 0.12)) - 0.08 * Math.sin(Math.PI * seg(t, T.hop[1] + 0.12, T.hop[1] + 0.3));
      sx = 1 + sq * 0.75; sy = 1 - sq;
    } else {
      x = lerp(KRx, ET.x1, m); y = lerp(PC.y, ET.y, m); r = lerp(KR, GEOMETRY.rd, m);
    }
    concept.push(
      <g key="knob" transform={`translate(${x} ${y + r}) scale(${sx} ${sy})`}>
        <circle cx={0} cy={-r} r={r} fill={col.dot} />
      </g>,
    );
  }
  void S; void D; void clamp01;
  return (
    <g>
      <PheLogo place={place} pose={p} variant={variant} />
      <g transform={`translate(${place.x} ${place.y}) scale(${place.k})`}>{concept}</g>
    </g>
  );
};
