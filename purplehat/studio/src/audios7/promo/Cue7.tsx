// Audios 7 "Cue 7", round 2 — one continuous camera through one real-3D stage (stage3d.ts). Each world opens out
// of the cue light's GO lens through a green fluid swirl. SVG/HTML is kept only for the UI: cue stack, titles, lockup.
import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { C, CueStack, FPS, Finish, GO, useLayout } from "./kit";
import { Lockup, Stage3D, Titles } from "./Stage3D";

export const Cue7: React.FC<{ muted?: boolean; blurSamples?: number }> = ({ muted = false }) => {
  const L = useLayout();
  const f = useCurrentFrame();
  const t = f / FPS;
  return (
    <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
      <Stage3D L={L} />
      <Titles t={t} L={L} />
      {t < GO[7] + 1.0 && <CueStack t={t} L={L} />}
      <Lockup t={t} L={L} />
      <Finish L={L} f={f} />
      {!muted && <Audio src={staticFile("score.wav")} />}
    </AbsoluteFill>
  );
};
