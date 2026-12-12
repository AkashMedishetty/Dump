import React from "react";
import { AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Grade, Line, Plate } from "./Type";

/** The PurpleHat film: the R32 desk world (Blender, 37.5 s) + the v6 mark (8.5 s). 46 s. */
export const FILM_FPS = 60;
export const PLATE_S = 37.5;
export const V6_S = 8.5;
export const FILM_FRAMES = Math.round((PLATE_S + V6_S) * FILM_FPS);

// shot starts (s): s1 0 · s2 3 · s3 6 · s4 9 · s5 12.5 · s6 17 · s7 21 · s8 27 · s9 30.5 · s10 34
const SITES5 = ["NEUROTRAUMA 2026", "OSSAPCON 2026", "TASM 2026", "IHC 2026 INDIA", "ISCSGCON 2026", "TASCON 2026"];

const Words: React.FC<{ t: number; portrait: boolean }> = ({ t, portrait }) => {
  const x = portrait ? 0.1 : 0.08;
  const y = portrait ? 0.7 : 0.72;
  const yLow = portrait ? 0.86 : 0.87;
  return (
    <>
      <Line caps="EVERY BIG ROOM STARTS" script="small" t={t} t0={0.5} t1={2.6} x={x} y={y} />
      <Line caps="TGASICON 2026 · WEBSITE" t={t} t0={4.0} t1={5.6} x={x} y={yLow} />
      <Line caps="A PLAN TO THE" script="minute" t={t} t0={6.4} t1={8.6} x={x} y={y} />
      <Line caps="A NAME FOR" script="everyone" t={t} t0={9.6} t1={12.1} x={x} y={y} />
      {SITES5.map((s, i) => (
        <Line key={s} caps={s} t={t} t0={12.5 + i * 0.75 + 0.05} t1={12.5 + i * 0.75 + 0.33} x={x} y={yLow} />
      ))}
      <Line caps="EVERY ROOM" script="remembered" t={t} t0={17.7} t1={20.5} x={x} y={y} />
      <Line caps="OPAI 2025 · MBSE SUMMIT 2025 · ANMPICON 2025" t={t} t0={18.6} t1={20.5} x={x} y={yLow} />
      <Line caps="THEN THE ROOM GETS" script="big" t={t} t0={23.2} t1={26.3} x={x} y={y} />
      <Line caps="TGASICON 2026 · STAGE CONTENT" t={t} t0={23.8} t1={26.3} x={x} y={yLow} />
      <Line caps="THE DAY" script="passes" t={t} t0={27.6} t1={30.1} x={x} y={y} />
      <Line caps="THE WORK" script="stays" t={t} t0={31.3} t1={33.8} x={x} y={y} />
      <Line caps="WE COMPOSE" script="experiences" t={t} t0={34.5} t1={37.2} x={x} y={y} />
    </>
  );
};

export const Film: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const f = portrait ? "portrait" : "landscape";
  // a breath of black between the stage and the void (the wall has already gone dark)
  const dip = t > 26.6 && t < 27.25 ? 1 - Math.abs((t - 26.95) / 0.3) : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={Math.round(PLATE_S * fps)}>
        <Plate src={`r32/film_${f}.mp4`} />
        <Grade />
        <AbsoluteFill style={{ background: "#000", opacity: Math.max(0, Math.min(1, dip)) }} />
        <Words t={t} portrait={portrait} />
      </Sequence>
      <Sequence from={Math.round(PLATE_S * fps)}>
        <OffthreadVideo src={staticFile(`r32/v6_${f}.mp4`)} muted style={{ width: "100%", height: "100%" }} />
      </Sequence>
      {!muted && <Audio src={staticFile("r32/film_score.wav")} />}
    </AbsoluteFill>
  );
};
