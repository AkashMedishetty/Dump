import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Grade, Line, Plate } from "../../r32/Type";
import { Lockup } from "../Lockup";

/** Film 10 — The wall that listens (Experiential technology). A projection-mapped façade at night (Blender); every
 *  visual on it is a real GPU simulation (Taichi): mapping, MPM fluid, reaction-diffusion, a particle swarm, a wave
 *  equation driven by a guest's hand. Problem → map → five systems → outcome → its own ending. 37.5 s + 8 s at 60 fps. */
export const WALL_FPS = 60;
const MAIN = 37.5;
const END = 8;
export const WALL_FRAMES = Math.round((MAIN + END) * WALL_FPS);
const MONO = 'Menlo, "JetBrains Mono", monospace';
const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const smooth = (x: number) => x * x * (3 - 2 * x);

const CH: [string, string, number][] = [
  ["01", "MAPPING", 5.0],
  ["02", "FLUID", 9.0],
  ["03", "GROWTH", 15.0],
  ["04", "SWARM", 21.0],
  ["05", "TOUCH", 27.0],
];

const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const x = portrait ? 0.08 : 0.06;
  const y = portrait ? 0.74 : 0.75;
  const yLow = portrait ? 0.86 : 0.87;
  const chap = CH.filter((c) => t >= c[2]).pop();
  const pad = portrait ? 48 : 60;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Plate src={`series/film10_${portrait ? "portrait" : "landscape"}.mp4`} />
      <Grade />
      <Line caps="A WALL IS JUST A" script="wall" t={t} t0={0.8} t1={4.6} x={x} y={y} />
      <Line caps="UNTIL IT KNOWS ITS" script="shape" t={t} t0={5.3} t1={8.8} x={x} y={y} />
      <Line caps="PROJECTION MAPPING · 168 SURFACES" t={t} t0={5.8} t1={8.8} x={x} y={yLow} />
      <Line caps="IT CAN" script="pour" t={t} t0={9.6} t1={14.6} x={x} y={y} />
      <Line caps="MPM FLUID SIMULATION · 30,000 PARTICLES" t={t} t0={10.0} t1={14.6} x={x} y={yLow} />
      <Line caps="IT CAN" script="grow" t={t} t0={15.6} t1={20.6} x={x} y={y} />
      <Line caps="REACTION-DIFFUSION · GRAY–SCOTT" t={t} t0={16.0} t1={20.6} x={x} y={yLow} />
      <Line caps="IT CAN" script="greet" t={t} t0={21.6} t1={26.6} x={x} y={y} />
      <Line caps="GPU PARTICLE SWARM · 120,000 POINTS" t={t} t0={22.0} t1={26.6} x={x} y={yLow} />
      <Line caps="IT CAN" script="answer you" t={t} t0={27.6} t1={32.6} x={x} y={y} />
      <Line caps="TOUCH SENSOR → LIVE WAVE SIMULATION" t={t} t0={28.0} t1={32.6} x={x} y={yLow} />
      <Line caps="ROOMS THAT" script="respond" t={t} t0={33.4} t1={37.2} x={x} y={y} />
      {/* chapter HUD */}
      <div style={{ position: "absolute", left: pad, right: pad, top: pad, display: "flex", justifyContent: "space-between", fontFamily: MONO, fontSize: portrait ? 18 : 16, letterSpacing: 3, color: "#fff", opacity: 0.85 * pr(t, 0.5, 1.2) }}>
        <span>PURPLEHAT — EXPERIENTIAL TECHNOLOGY</span>
        <span>{chap ? `${chap[0]} ${chap[1]}` : "00 STANDBY"}</span>
      </div>
    </AbsoluteFill>
  );
};

/** film 10's own ending: the projector has cut; the lockup is projected onto the dark */
const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const flick = t < 0.9 ? (Math.floor(t * 20) % 3 === 0 ? 0.25 : 1) : 1;
  return (
    <AbsoluteFill style={{ background: "#07060a" }}>
      <AbsoluteFill style={{ opacity: smooth(pr(t, 0.2, 0.8)) * flick, filter: "drop-shadow(0 0 24px rgba(154,123,255,0.45))" }}>
        <Lockup p={pr(t, 0.4, 3.6)} W={W} H={H} dark tagline="EXPERIENTIAL TECHNOLOGY" />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Wall: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={Math.round(MAIN * fps)}>
        <Main />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/wall_score.wav")} />}
    </AbsoluteFill>
  );
};
