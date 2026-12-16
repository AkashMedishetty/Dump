/**
 * End card: the primary lockup builds (draw + drop, dots landing on the film's beats), the tagline and URL rise
 * into place, then everything holds (dots breathe quietly) for at least END_CARD_MIN_HOLD.
 *
 * Optional match cut: pass `heroFrom` (a dot from the previous scene) and it hops in to become the E's dot on the
 * last beat instead of dropping from above.
 */
import React from "react";
import { C } from "./tokens";
import { SAFE, snap } from "./Layout";
import { Dot } from "./Dot";
import { PheLogo, placeLogo, drawDropPose, DRAW_DROP_STING, type LogoPlace, type DotId } from "./Logo";
import { Label, TextBlock, layoutText, usePheFont } from "./Type";
import { EASE, breathe, clamp01, contactSquash, settle } from "./motion";
import { matchDot, type DotGeom } from "./Transitions";

export const END_CARD_TAGLINE = "Events for a more connected tomorrow.";
/** to confirm with the client before publishing */
export const END_CARD_URL = "purplehatevents.in";
/** minimum hold of the completed end card, seconds */
export const END_CARD_MIN_HOLD_SEC = 2.5;

export interface EndCardProps {
  frame: number;
  fps: number;
  /** frames (absolute) the P, h and E dots land on */
  beats: [number, number, number];
  place?: LogoPlace;
  tagline?: string[];
  url?: string;
  /** a dot from the previous scene that becomes the E dot (match cut) */
  heroFrom?: DotGeom;
  /** frame the hero dot leaves `heroFrom` (default: 18 frames before the E beat) */
  heroDepart?: number;
  /** stroke draw-on speed factor relative to the guidelines' 2.1 s sting (1 = as specified) */
  strokeScale?: number;
}

/** Default layout: primary lockup 600 px wide on the left grid edge, tagline below its clear space, URL at the foot. */
export const endCardLayout = () => {
  const place = placeLogo("primary", { width: 600, left: SAFE.side, top: 560 });
  // tagline cap height sits ~2.3 clear spaces under the lockup; URL sits on the bottom safe line
  const tagBaseline = snap(place.y + place.h + place.clear * 2.3 + 76 * 0.7);
  const urlBaseline = snap(1920 - SAFE.bottom - 56);
  return { place, tagBaseline, urlBaseline };
};

/** Absolute frames of everything in the end card (for cues and for checking the hold). */
export function endCardTimes(beats: [number, number, number], fps: number, strokeScale = 0.6) {
  const s = DRAW_DROP_STING, lead = (s.beats[0] - s.strokes.P[0]) * strokeScale * fps;
  const strokesStart = beats[0] - lead;
  const wordAt = beats[2] + 2;
  const tagAt = beats[2] + 4;
  const urlAt = beats[2] + 8;
  const settled = Math.max(beats[2] + Math.round(0.62 * fps), urlAt + 12);
  return { strokesStart, wordAt, wordDur: 12, tagAt, urlAt, settled, idleAt: beats[2] + Math.round(1.0 * fps) };
}

export const EndCard: React.FC<EndCardProps> = ({ frame, fps, beats, place: placeIn, tagline = ["Events for a more", "connected tomorrow."], url = END_CARD_URL, heroFrom, heroDepart, strokeScale = 0.6 }) => {
  usePheFont();
  const L = endCardLayout();
  const place = placeIn ?? L.place;
  const T = endCardTimes(beats, fps, strokeScale);
  const t = (frame - T.strokesStart) / fps; // seconds into the sting
  const sc = strokeScale;
  const s = DRAW_DROP_STING;
  const strokes = Object.fromEntries(Object.entries(s.strokes).map(([k, [a, b]]) => [k, [(a - s.strokes.P[0]) * sc, (b - s.strokes.P[0]) * sc]])) as typeof s.strokes;
  const b = beats.map((f) => (f - T.strokesStart) / fps) as [number, number, number];
  const dropFrom = (place.dot("P").y + 60) / place.k; // from just above the frame top
  const pose = drawDropPose(t, { drawEase: EASE.pen, strokes, beats: b, word: [(T.wordAt - T.strokesStart) / fps, (T.wordAt + T.wordDur - T.strokesStart) / fps], dropHeight: dropFrom });
  // idle: the dots breathe one after another once everything has landed
  const ids: DotId[] = ["P", "h", "E"];
  ids.forEach((id, i) => {
    const f0 = T.idleAt + i * 8;
    if (frame > f0) {
      const k = breathe(frame - f0, 2.4 * fps, 0.08);
      pose.dots[id] = { ...pose.dots[id], sx: pose.dots[id].sx * k, sy: pose.dots[id].sy * k };
    }
  });
  // hero dot (match cut) -> E
  let hero: React.ReactNode = null;
  const hide: DotId[] = [];
  if (heroFrom) {
    const e = place.dot("E");
    const dep = heroDepart ?? beats[2] - 18;
    if (frame < beats[2]) {
      hide.push("E");
      const m = matchDot(frame, fps, heroFrom, e, dep, beats[2], 140);
      hero = <Dot x={m.x} y={m.y} r={m.r} xf={m.xf} color={C.blue} />;
    } else {
      const q = 0.3 * contactSquash(frame, beats[2], 3) + 0.3 * settle(frame, beats[2] + 3, fps);
      const k = frame > T.idleAt + 16 ? breathe(frame - T.idleAt - 16, 2.4 * fps, 0.08) : 1;
      pose.dots.E = { x: 0, y: 0, sx: (1 + 0.75 * q) * k, sy: (1 - q) * k, o: 1 };
    }
  }
  const tag = layoutText(tagline, "h2", place.x + 0.75 * place.k, L.tagBaseline);
  return (
    <g>
      <PheLogo place={place} pose={pose} hideDots={hide} />
      {hero}
      <TextBlock layout={tag} frame={frame} color={C.violet} reveal={{ start: T.tagAt, stagger: 3, dur: 13, by: "line" }} />
      <Label text={url} x={place.x + 0.75 * place.k} baseline={L.urlBaseline} frame={frame} reveal={{ start: T.urlAt, dur: 12 }} />
    </g>
  );
};

/** true when the end card's completed state is held for at least the minimum (use in a composition's checks) */
export const endCardHoldOK = (beats: [number, number, number], fps: number, endFrame: number) => (endFrame - endCardTimes(beats, fps).settled) / fps >= END_CARD_MIN_HOLD_SEC - 1e-6;
export { clamp01 };
