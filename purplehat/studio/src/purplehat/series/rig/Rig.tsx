import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Grade, Line, Plate } from "../../r32/Type";
import { Lockup, LK } from "../Lockup";

/** Film 1 — The room, built (Production & set design). One continuous Blender move: empty hall → the plan drawn in
 *  light → stage, truss and LED wall built → rigged → standby → GO → the wall plays the PurpleHat lockup (its own
 *  ending, inside the room), held as the film closes. 37.5 s + 8 s at 60 fps. */
export const RIG_FPS = 60;
const MAIN = 37.5;
const END = 8;
export const RIG_FRAMES = Math.round((MAIN + END) * RIG_FPS);
const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const smooth = (x: number) => x * x * (3 - 2 * x);

const Words: React.FC<{ t: number; portrait: boolean }> = ({ t, portrait }) => {
  const x = portrait ? 0.1 : 0.08;
  const y = portrait ? 0.72 : 0.74;
  const yLow = portrait ? 0.86 : 0.87;
  return (
    <>
      <Line caps="EVERY VENUE STARTS" script="empty" t={t} t0={0.8} t1={4.4} x={x} y={y} />
      <Line caps="IT STARTS AS A" script="drawing" t={t} t0={5.4} t1={10.4} x={x} y={y} />
      <Line caps="STAGE · TRUSS · LED · LIGHT · POWER" t={t} t0={6.0} t1={10.4} x={x} y={yLow} />
      <Line caps="BUILT PIECE BY" script="piece" t={t} t0={11.2} t1={16.4} x={x} y={y} />
      <Line caps="FABRICATION · RIGGING · 175 LED CABINETS" t={t} t0={11.8} t1={16.4} x={x} y={yLow} />
      <Line caps="RIGGED, FOCUSED," script="patched" t={t} t0={17.0} t1={19.8} x={x} y={y} />
      <Line caps="STANDBY…" t={t} t0={20.3} t1={21.9} x={x} y={y} />
      <Line caps="AND" script="GO" t={t} t0={22.2} t1={26.6} x={x} y={y} />
      <Line caps="CONTENT · LIGHTING · SHOW CALLING" t={t} t0={22.8} t1={26.6} x={x} y={yLow} />
      <Line caps="THE ROOM YOUR AUDIENCE" script="walks into" t={t} t0={28.0} t1={32.6} x={x} y={y} />
    </>
  );
};

const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Plate src={`series/film1_${portrait ? "portrait" : "landscape"}.mp4`} />
      <Grade />
      <Words t={t} portrait={portrait} />
    </AbsoluteFill>
  );
};

/** the wall's lockup, held: the room dims away around it, leaving the lockup on violet */
const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ background: LK.violet, opacity: smooth(pr(t, 0, 0.8)) }}>
      <Lockup p={1} W={W} H={H} dark tagline="PRODUCTION & SET DESIGN" />
    </AbsoluteFill>
  );
};

export const Rig: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={Math.round(MAIN * fps)}>
        <Main />
      </Sequence>
      <Sequence from={Math.round((MAIN - 1) * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/rig_score.wav")} />}
    </AbsoluteFill>
  );
};
