import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Grade, Line, Plate } from "./Type";

/** Proof: storyboard shots 1–2 (6 s). */
export const Proof01: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const f = H > W ? "portrait" : "landscape";
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Plate src={`r32/s01_${f}.mp4`} />
      <Grade />
      <Line caps="DOORS OPEN AT" script="eight" t={t} t0={0.5} t1={2.6} x={H > W ? 0.1 : 0.08} y={H > W ? 0.62 : 0.66} />
      <Line caps="TGASICON 2026 · REGISTRATION" t={t} t0={4.3} t1={5.6} x={H > W ? 0.1 : 0.08} y={H > W ? 0.86 : 0.86} />
    </AbsoluteFill>
  );
};
