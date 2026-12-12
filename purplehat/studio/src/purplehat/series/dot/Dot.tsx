import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Grade, Line, Plate } from "../../r32/Type";
import { Lockup } from "../Lockup";

/** Film 12 — It starts with a dot. Space-colonisation growth (Runions et al.) from one violet dot, toward attractors
 *  inside the PurpleHat mark; blooms open at the tips; the pull-back reveals the mark. 37.5 s + 8 s at 60 fps. */
export const DOT_FPS = 60;
const MAIN = 37.5;
const END = 8;
export const DOT_FRAMES = Math.round((MAIN + END) * DOT_FPS);
const MONO = 'Menlo, "JetBrains Mono", monospace';
const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const smooth = (x: number) => x * x * (3 - 2 * x);
const BRANCHES = ["DESIGN", "WEB & APPS", "STAGE", "CONTENT", "CONFERENCES", "TRAVEL", "TECHNOLOGY", "ACTIVATIONS"];

const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const x = portrait ? 0.08 : 0.06;
  const y = portrait ? 0.76 : 0.76;
  const yLow = portrait ? 0.87 : 0.87;
  const pad = portrait ? 48 : 60;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Plate src={`series/film12_${portrait ? "portrait" : "landscape"}.mp4`} />
      <Grade />
      <Line caps="IT STARTS WITH A" script="dot" t={t} t0={0.8} t1={4.8} x={x} y={y} />
      <Line caps="A BRIEF. AN" script="idea" t={t} t0={5.4} t1={9.6} x={x} y={y} />
      <Line caps="THEN IT" script="branches" t={t} t0={10.4} t1={17.6} x={x} y={y} />
      {BRANCHES.map((b, i) => (
        <Line key={b} caps={b} t={t} t0={11.0 + i * 0.8} t1={11.0 + i * 0.8 + 0.7} x={x} y={yLow} />
      ))}
      <Line caps="EVERY BRANCH," script="one team" t={t} t0={19.0} t1={26.4} x={x} y={y} />
      <Line caps="AND THEN IT" script="blooms" t={t} t0={28.6} t1={33.4} x={x} y={y} />
      <Line caps="WE COMPOSE" script="experiences" t={t} t0={34.0} t1={37.3} x={x} y={y} />
      <Line caps="SPACE-COLONISATION GROWTH · 6,554 NODES · BLENDER" t={t} t0={20.0} t1={26.0} x={x} y={yLow} />
      <div style={{ position: "absolute", left: pad, right: pad, top: pad, display: "flex", justifyContent: "space-between", fontFamily: MONO, fontSize: portrait ? 18 : 16, letterSpacing: 3, color: "#fff", opacity: 0.85 * pr(t, 0.4, 1.0) }}>
        <span>PURPLEHAT EVENTS</span>
        <span>{`GROWTH ${String(Math.round(cl((t - 5) / 25) * 100)).padStart(3, "0")}%`}</span>
      </div>
    </AbsoluteFill>
  );
};

const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ background: "#16131c", opacity: smooth(pr(t, 0, 0.6)) }}>
      <Lockup p={pr(t, 0.3, 3.5)} W={W} H={H} dark tagline="IT STARTS WITH A DOT" />
    </AbsoluteFill>
  );
};

export const Dot: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={Math.round(MAIN * fps)}>
        <Main />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/dot_score.wav")} />}
    </AbsoluteFill>
  );
};
