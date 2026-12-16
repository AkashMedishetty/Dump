/**
 * Capsule: the pill (place) + the circle (person) = a toggle switched on (experience).
 * Off: outline pill, outline knob at the left. On: the knob travels right and fills Electric Blue (the
 * composition's one accent dot), as on guidelines p.40 "Travel". Pass `fill` for the solid style of the brand's
 * people-places film, where the track fills Violet behind the knob.
 */
import React from "react";
import { C } from "./tokens";
import { PillStroke, pillShape } from "./Stroke";
import { type DotXf, REST, anticipation, clamp01, contactSquash, lerp, prog, settle } from "./motion";

export interface CapsuleProps {
  cx: number;
  cy: number;
  /** outer width / height in px */
  w?: number;
  h?: number;
  /** ring weight in px */
  ring?: number;
  /** ring draw-on progress 0..1 */
  draw?: number;
  /** knob travel 0 (off, left) .. 1 (on, right); may overshoot slightly */
  on?: number;
  /** track fill 0..1 (solid violet bar that follows the knob). Default 0: outline track (guidelines p.40). */
  fill?: number;
  /** knob fill 0 (outline) .. 1 (solid accent) */
  knobFill?: number;
  /** knob radius (default h * 0.27) */
  knobR?: number;
  /** knob squash/stretch about its centre (x/y offsets in px) */
  knobXf?: Partial<DotXf>;
  /** hide the knob (e.g. while it is away on a match cut) */
  hideKnob?: boolean;
  /** 0..1: ring and fill are reeled in from the left end to the right end (exit after the knob leaves) */
  retract?: number;
  color?: string;
  knobColor?: string;
  /** colour of the knob's outline when off (defaults to `color`) */
  knobOutline?: string;
}

/** knob centre x for travel u */
export const knobX = (cx: number, w: number, h: number, u: number) => lerp(cx - w / 2 + h / 2, cx + w / 2 - h / 2, u);

export const Capsule: React.FC<CapsuleProps> = ({
  cx, cy, w = 380, h = 150, ring = 18, draw = 1, on = 0, fill, knobFill, knobR, knobXf, hideKnob, retract = 0,
  color = C.violet, knobColor = C.blue, knobOutline,
}) => {
  const kr = knobR ?? h * 0.27;
  const f = clamp01(fill ?? 0);
  const kf = clamp01(knobFill ?? on);
  const kx = knobX(cx, w, h, on);
  const q = { ...REST, ...knobXf };
  // track fill: a solid bar from the left end to the knob, the full pill when on
  const barX1 = knobX(cx, w, h, f);
  const left = lerp(cx - w / 2, cx + w / 2 - h, clamp01(retract));
  const fillPath = f > 0 && retract < 1 ? pillShape((left + barX1 + h / 2) / 2, cy, barX1 + h / 2 - left, h) : null;
  const sw = Math.max(2, ring * 0.9);
  return (
    <g>
      {fillPath && draw >= 1 ? <path d={fillPath} fill={color} /> : null}
      {retract < 1 ? <PillStroke cx={cx} cy={cy} w={w} h={h} range={[clamp01(retract), draw]} width={ring} color={color} /> : null}
      {hideKnob ? null : (
        <g transform={`translate(${kx + q.x} ${cy + q.y}) scale(${q.sx} ${q.sy})`}>
          {kf < 1 ? <circle r={kr - sw / 2} fill="none" stroke={knobOutline ?? (f > 0.5 ? C.warm : color)} strokeWidth={sw} /> : null}
          {kf > 0 ? <circle r={Math.max(0, kr * kf)} fill={knobColor} /> : null}
        </g>
      )}
    </g>
  );
};

/**
 * Standard toggle choreography in frames: ring draws on, short anticipation, the knob travels (stretching along
 * the track), squashes against the end, settles. Returns props for <Capsule>.
 */
export function toggleAnim(frame: number, fps: number, t: { drawAt: number; drawDur?: number; onAt: number; onDur?: number }) {
  const drawDur = t.drawDur ?? 12, onDur = t.onDur ?? 10;
  const draw = prog(frame, t.drawAt, drawDur, "draw");
  const on = prog(frame, t.onAt, onDur, "travel");
  const knobFill = prog(frame, t.onAt + onDur * 0.35, onDur * 0.65, "arrive");
  const land = t.onAt + onDur;
  // anticipation (squash before going), stretch along the track mid-travel, squash against the end
  const ant = anticipation(frame, t.onAt, 4, 0.12);
  const mid = frame > t.onAt && frame < land ? Math.sin(Math.PI * ((frame - t.onAt) / onDur)) * 0.1 : 0;
  const hit = 0.22 * contactSquash(frame, land, 4) + 0.22 * settle(frame, land + 4, fps);
  const sx = 1 - ant + mid - hit, sy = 1 + ant * 0.75 - mid * 0.6 + hit * 0.75;
  return { draw, on, knobFill, knobXf: { sx, sy } };
}
