import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Grade, Line, Plate } from "../../r32/Type";
import { Lockup } from "../Lockup";

/** Film 11 — One mark, any material. 70,818 particles in the shape of the PurpleHat mark, simulated with Taichi's
 *  3D MLS-MPM as jelly, clay, snow and liquid, rendered in Blender. 37.5 s + 8 s at 60 fps. */
export const MATERIAL_FPS = 60;
const MAIN = 37.5;
const END = 8;
export const MATERIAL_FRAMES = Math.round((MAIN + END) * MATERIAL_FPS);
const MONO = 'Menlo, "JetBrains Mono", monospace';
const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const smooth = (x: number) => x * x * (3 - 2 * x);
const SECT: [string, string, number][] = [["01", "JELLY", 5.5], ["02", "CLAY", 13.5], ["03", "SNOW", 21.5], ["04", "LIQUID", 29.5]];

const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const x = portrait ? 0.08 : 0.06;
  const y = portrait ? 0.74 : 0.74;
  const yLow = portrait ? 0.86 : 0.86;
  const pad = portrait ? 48 : 60;
  const s = SECT.filter((c) => t >= c[2]).pop();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Plate src={`series/film11_${portrait ? "portrait" : "landscape"}.mp4`} />
      <Grade />
      <Line caps="MOST MARKS ONLY LIVE ON A" script="screen" t={t} t0={0.6} t1={3.0} x={x} y={y} />
      <Line caps="OURS TAKE ANY" script="form" t={t} t0={3.2} t1={5.4} x={x} y={y} />
      <Line caps="AS" script="jelly" t={t} t0={7.0} t1={13.2} x={x} y={y} />
      <Line caps="AS" script="clay" t={t} t0={15.0} t1={21.2} x={x} y={y} />
      <Line caps="AS" script="snow" t={t} t0={23.0} t1={29.2} x={x} y={y} />
      <Line caps="AS" script="liquid" t={t} t0={31.0} t1={35.4} x={x} y={y} />
      <Line caps="ONE MARK, ANY" script="material" t={t} t0={35.6} t1={37.3} x={x} y={y} />
      <Line caps="3D MPM SIMULATION · 70,818 PARTICLES · TAICHI" t={t} t0={7.4} t1={12.8} x={x} y={yLow} />
      <div style={{ position: "absolute", left: pad, right: pad, top: pad, display: "flex", justifyContent: "space-between", fontFamily: MONO, fontSize: portrait ? 18 : 16, letterSpacing: 3, color: "#fff", opacity: 0.85 * pr(t, 0.4, 1.0) }}>
        <span>PURPLEHAT — DESIGN & BRANDING</span>
        <span>{s ? `${s[0]} ${s[1]}` : "00 THE MARK"}</span>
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
      <Lockup p={pr(t, 0.3, 3.5)} W={W} H={H} dark tagline="ONE MARK, ANY MATERIAL" />
    </AbsoluteFill>
  );
};

export const Material: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={Math.round(MAIN * fps)}>
        <Main />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/material_score.wav")} />}
    </AbsoluteFill>
  );
};
