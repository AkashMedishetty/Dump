import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Grade, Line, Plate } from "../../r32/Type";
import { Lockup, LK } from "../Lockup";

/** Film 7 — From click to check-in (Websites, apps & software). One continuous Blender move through the desk world
 *  (R13), R32's type. Problem → platform → register → check in → badge → live → outcome → its own ending. */
export const BADGE_FPS = 60;
const MAIN = 37.5;
const END = 8;
export const BADGE_FRAMES = Math.round((MAIN + END) * BADGE_FPS);
const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const smooth = (x: number) => x * x * (3 - 2 * x);

const Words: React.FC<{ t: number; portrait: boolean }> = ({ t, portrait }) => {
  const x = portrait ? 0.1 : 0.08;
  const y = portrait ? 0.7 : 0.72;
  const yLow = portrait ? 0.86 : 0.87;
  return (
    <>
      <Line caps="REGISTRATION ON" script="paper" t={t} t0={0.6} t1={3.4} x={x} y={y} />
      <Line caps="QUEUES AT THE" script="door" t={t} t0={3.8} t1={6.6} x={x} y={y} />
      <Line caps="ONE" script="platform" t={t} t0={8.2} t1={11.6} x={x} y={y} />
      <Line caps="TGASICON 2026 · CONFERENCE WEBSITE" t={t} t0={8.6} t1={11.6} x={x} y={yLow} />
      <Line caps="REGISTER IN A" script="minute" t={t} t0={12.6} t1={15.4} x={x} y={y} />
      <Line caps="CHECK IN BY" script="QR" t={t} t0={16.2} t1={18.6} x={x} y={y} />
      <Line caps="PRINTED AT THE" script="desk" t={t} t0={19.2} t1={22.6} x={x} y={y} />
      <Line caps="BADGE PRINTING · ON-SITE" t={t} t0={19.6} t1={22.6} x={x} y={yLow} />
      <Line caps="EVERY CHECK-IN" script="live" t={t} t0={25.4} t1={29.2} x={x} y={y} />
      <Line caps="ORGANISER DASHBOARD · DEMO DATA" t={t} t0={25.8} t1={29.2} x={x} y={yLow} />
      <Line caps="FROM CLICK TO CHECK-IN," script="one system" t={t} t0={32.2} t1={37.2} x={x} y={y} />
      <Line caps="WEBSITES · APPS · CUSTOM SOFTWARE" t={t} t0={32.8} t1={37.2} x={x} y={yLow} />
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
      <Plate src={`series/film7_${portrait ? "portrait" : "landscape"}.mp4`} />
      <Grade />
      <Words t={t} portrait={portrait} />
    </AbsoluteFill>
  );
};

/** film 7's own ending: the confirmed tick returns, enlarges, and its circle becomes the full stop of the lockup */
const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const s = Math.min(W, H);
  const tick = smooth(pr(t, 0.2, 0.9));
  const shrink = smooth(pr(t, 1.5, 2.3));
  const fade = 1 - pr(t, 2.1, 2.5);
  return (
    <AbsoluteFill style={{ background: LK.paper, opacity: smooth(pr(t, 0, 0.4)) }}>
      {fade > 0 && (
        <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: fade }}>
          <g transform={`translate(${W / 2} ${H / 2}) scale(${1 - shrink * 0.85})`}>
            <circle r={s * 0.12} fill={LK.violet} />
            <path d={`M ${-s * 0.05} 0 L ${-s * 0.012} ${s * 0.04} L ${s * 0.058} ${-s * 0.045}`} fill="none" stroke="#fff" strokeWidth={s * 0.018} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={s * 0.2} strokeDashoffset={s * 0.2 * (1 - tick)} />
          </g>
        </svg>
      )}
      <Lockup p={pr(t, 2.0, 5.2)} W={W} H={H} tagline="WEBSITES, APPS & SOFTWARE" />
    </AbsoluteFill>
  );
};

export const Badge: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={Math.round(MAIN * fps)}>
        <Main />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/badge_score.wav")} />}
    </AbsoluteFill>
  );
};
