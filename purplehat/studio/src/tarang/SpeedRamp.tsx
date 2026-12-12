import React from "react";
import { AbsoluteFill, Easing, OffthreadVideo, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { PickRampPoint } from "./Timeline";

/**
 * One cut of footage, at a keyframed speed, cover-filled on its focus point.
 *
 * ## The ramp
 *
 * `playbackRate` is a function of the frame, so the cut goes fast, arrives at
 * the moment in real time and leaves fast again - which is the whole motion
 * language of the treatment ("speed ramps: fast in -> real-time on the moment ->
 * fast out"). The rate between keyframes is eased, never linear, because a
 * linear rate change reads as a machine, not as a hand.
 *
 * One consequence of Remotion's model is worth writing down, because it is what
 * makes the ramp read as slow-motion on the beat rather than merely run fast:
 * the source time at frame `f` is `in + (f / fps) * rate(f)`, so where the ramp
 * comes down to 1.0 the source *stops advancing faster than real time* and the
 * shot settles onto the moment - and where the rate climbs again it pulls away
 * from it. A ramp that fell harder than `1 / (f / fps)` would ask for the source
 * to run backwards and would stutter, which is why every ramp in `picks.json`
 * eases *to* 1.0 and back out rather than through it. `worst_s` in the picks is
 * the guard proving the source window is long enough even if the whole cut
 * played at its fastest rate, so this component does not have to clamp.
 *
 * ## The frame
 *
 * Portrait sources in a 16:9 master are not letterboxed: the shot is
 * cover-filled and anchored on `focus`, then pushed `punch` past cover. That is
 * how the client's orange-shirt volunteers get cropped out of a cut that has no
 * second angle - the focus point was chosen for it, and `focus_why` in the picks
 * records the inference. See `punchFor` for what each master does with it.
 */

/** The rate at a point in the cut, 0-1 across its length. */
export const rateAt = (ramp: PickRampPoint[], progress: number): number => {
  if (ramp.length === 0) return 1;
  if (ramp.length === 1) return ramp[0].rate;
  return interpolate(
    progress,
    ramp.map((p) => p.at),
    ramp.map((p) => p.rate),
    {
      easing: Easing.inOut(Easing.cubic),
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    },
  );
};

/**
 * How hard each master punches in.
 *
 * The punch is chosen for the 9:16 master, where a portrait source fills the
 * frame exactly: a 2x punch there is the only way to crop a volunteer out of a
 * frame that has no room to re-frame. In 16:9 the cover-fill is already showing
 * only 32% of the source height, so the same 2x would leave a 16%-height sliver
 * of a person's face. The landscape master therefore takes a bounded version of
 * the same intent - some extra push, never a keyhole.
 */
export const punchFor = (punch: number, portrait: boolean): number =>
  portrait ? punch : Math.min(punch, 1.35);

export interface SpeedRampProps {
  src: string;
  /** Where the cut starts, in source seconds. */
  in_s: number;
  /** The cut's length on the timeline, in frames. */
  durationInFrames: number;
  ramp: PickRampPoint[];
  focus: { x: number; y: number };
  /** How far past cover-fill to push in. 1 is exactly cover. */
  punch?: number;
  /** Extra movement across the cut, if the shot wants a push of its own. */
  zoom?: [number, number];
  /** The shared footage grade. Every cut gets the same one. */
  filter?: string;
  /** The payoff hall: the same grade, ~25% darker, for the white type. */
  dark?: boolean;
}

export const SpeedRamp: React.FC<SpeedRampProps> = ({
  src,
  in_s,
  durationInFrames,
  ramp,
  focus,
  punch = 1,
  zoom = [1, 1],
  filter,
  dark = false,
}) => {
  // Local, not absolute: this is mounted inside the cut's own <Sequence>, so the
  // ramp runs on the cut's clock rather than the reel's.
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const progress = frame / Math.max(1, durationInFrames - 1);
  const rate = Math.max(0.05, rateAt(ramp, progress));
  const scale = punch * interpolate(progress, [0, 1], zoom);
  const origin = `${focus.x * 100}% ${focus.y * 100}%`;

  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: "#000" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          transform: `scale(${scale})`,
          transformOrigin: origin,
        }}
      >
        <OffthreadVideo
          src={src}
          muted
          trimBefore={Math.max(0, Math.round(in_s * fps))}
          playbackRate={rate}
          style={{
            width: "100%",
            height: "100%",
            // Cover, anchored on the focus point. This pair of lines is the crop
            // that keeps orange shirts out of a portrait frame shown as 16:9.
            objectFit: "cover",
            objectPosition: origin,
            filter: dark ? `${filter} brightness(0.75)` : filter,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
