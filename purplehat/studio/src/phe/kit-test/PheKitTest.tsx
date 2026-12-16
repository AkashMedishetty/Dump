/**
 * PheKitTest: 6 s, 1080x1920, 30 fps, 150 bpm. One Electric Blue dot carries the whole piece:
 *
 *   drops in and lands (beat 1) -> the pill draws around it -> it travels and switches the toggle on (beat 2.5)
 *   -> it hops out and lands as the headline's full stop (beat 3.5) -> it leaps to become the logo's E dot as
 *   the mark draws on and the P and h dots land on beats 6 and 6.5 (E on 7) -> tagline + URL rise, 3 s hold.
 *
 * Warm White ground throughout, flat colour, no violet grounds. All timings live in ./timeline.ts (shared with
 * the sound script).
 */
import React from "react";
import { Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { PheFrame, SAFE, snap } from "../Layout";
import { C } from "../tokens";
import { Capsule, knobX, toggleAnim } from "../Capsule";
import { Dot } from "../Dot";
import { Label, TextBlock, layoutText, usePheFont } from "../Type";
import { EndCard, endCardTimes } from "../EndCard";
import { matchDot } from "../Transitions";
import { REST, anticipation, dropLandAt, prog } from "../motion";
import { TL } from "./timeline";

export { DURATION as PHE_KIT_TEST_FRAMES, FPS as PHE_KIT_TEST_FPS } from "./timeline";

/** the toggle: 360 x 144 on the left grid edge */
const CAP = { cx: SAFE.side + 180, cy: 760, w: 360, h: 144, ring: 16 };
const KR = CAP.h * 0.27;
const KNOB_OFF = { x: knobX(CAP.cx, CAP.w, CAP.h, 0), y: CAP.cy, r: KR };
const KNOB_ON = { x: knobX(CAP.cx, CAP.w, CAP.h, 1), y: CAP.cy, r: KR };
/** headline: display (152/160), first baseline one module below the toggle */
/** label: one line above the toggle */
const LABEL_BASELINE = snap(CAP.cy - CAP.h / 2 - 48);
/** the end card mounts a little before the hero departs (its strokes start drawing first) and owns the dot from then */
const END_MOUNT = Math.min(TL.heroDepart, Math.floor(endCardTimes(TL.beats, 30).strokesStart));
const HEAD = { lines: ["Ideas take", "shape here."], x: SAFE.side - 6, baseline: snap(CAP.cy + CAP.h / 2 + 96 + 152 * 0.7) };

export const PheKitTest: React.FC<{ muted?: boolean; debug?: boolean | "force" }> = ({ muted = false, debug = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();

  const head = layoutText(HEAD.lines, "display", HEAD.x, HEAD.baseline, { stop: "dot" });
  const stop = head.stop ?? { x: 900, y: HEAD.baseline + 160, r: 9 };

  // ---- the toggle
  const tog = toggleAnim(frame, fps, { drawAt: TL.ringAt, drawDur: TL.ringDur, onAt: TL.onAt, onDur: TL.onDur });
  const retract = prog(frame, TL.retractAt, 11, "drop"); // ease-in: the tail leaves fast, no pen-up blob
  const showCapsule = frame >= TL.ringAt && retract < 1;

  // ---- the hero dot, one object across every scene
  let hero: React.ReactNode = null;
  let knobInCapsule = false;
  if (frame < TL.onAt) {
    // falls from above the frame onto the toggle's off position; one small rebound, then settles
    // it hangs at the top of the frame (so frame 0 is not empty), then falls with the brand's gravity
    const fromPx = KNOB_OFF.y - 90;
    const xf = dropLandAt(frame, TL.dotLand, fps, { fromPx, unit: KR / 12.75, h1: 16, e: 0.3 });
    hero = <Dot x={KNOB_OFF.x} y={KNOB_OFF.y} r={KR} xf={xf.o <= 0 ? { ...xf, y: -fromPx, o: 1, sx: 1, sy: 1 } : xf} />;
  } else if (frame < TL.hopOff) {
    knobInCapsule = true; // the capsule draws the knob while it travels (stretch along the track, squash at the end)
  } else if (frame < END_MOUNT) {
    // hop out of the toggle and land as the headline's full stop; anticipation is handled by the capsule's squash
    const m = matchDot(frame, fps, KNOB_ON, stop, TL.hopOff, TL.stopLand, 90);
    hero = <Dot x={m.x} y={m.y} r={m.r} xf={m.xf} />;
  }
  // anticipation: a quick squash against the end of the track before the hop
  const ant = anticipation(frame, TL.hopOff, 4, 0.16);
  const knobXf = { ...tog.knobXf, ...(ant > 0 ? { sx: 1 + ant, sy: 1 - ant * 0.75 } : {}) };

  // ---- copy
  // the words drop away (brand "drop" ease) while their full stop leaps up into the logo
  const exit = { start: TL.exitAt, stagger: TL.heroDepart - TL.exitAt, dur: 10, by: "line" as const, ease: "drop" as const, dir: "down" as const };

  return (
    <PheFrame ground="warm" debug={debug} html={muted ? null : <Html5Audio src={staticFile("phe/audio/kit-test.wav")} />}>
      {showCapsule ? (
        <Capsule
          cx={CAP.cx}
          cy={CAP.cy}
          w={CAP.w}
          h={CAP.h}
          ring={CAP.ring}
          draw={tog.draw}
          on={knobInCapsule ? tog.on : 0}
          knobFill={1}
          knobR={KR}
          knobXf={knobInCapsule ? knobXf : REST}
          hideKnob={!knobInCapsule}
          retract={retract}
        />
      ) : null}
      <Label
        text="People + places"
        x={SAFE.side}
        baseline={LABEL_BASELINE}
        frame={frame}
        color={C.violet}
        reveal={{ start: TL.ringAt + 2, dur: 14 }}
        exit={{ start: TL.retractAt, dur: 10, ease: "drop", dir: "down" }}
      />
      <TextBlock layout={head} frame={frame} color={C.violet} reveal={{ start: TL.line1, stagger: TL.line2 - TL.line1, dur: 15, by: "line" }} exit={exit} />
      {hero}
      {frame >= END_MOUNT ? (
        <EndCard frame={frame} fps={fps} beats={TL.beats} heroFrom={{ x: stop.x, y: stop.y, r: stop.r }} heroDepart={TL.heroDepart} />
      ) : null}
    </PheFrame>
  );
};

