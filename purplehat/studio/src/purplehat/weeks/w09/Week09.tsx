/**
 * PheWeek-09 · Dot Study 02 · "Orbit", in folded paper: rendered on one Canvas 2D per frame (scene.ts).
 * Sound: score.wav (score.py, numpy) plays here; `muted` drops it (QA stills).
 */
import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Html5Audio, continueRender, delayRender, useCurrentFrame } from "remotion";
import { loadPheFont } from "../../../phe/Type";
import { FPS, FRAMES, H, W, renderFrame } from "./scene";
import scoreWav from "./score.wav";

export const WEEK09_FRAMES = FRAMES;
export const WEEK09_FPS = FPS;

export const PheWeek09: React.FC<{ muted?: boolean }> = ({ muted = false }) => {
  const frame = useCurrentFrame();
  const ref = useRef<HTMLCanvasElement>(null);
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("w09: font"));
  useEffect(() => {
    let live = true;
    loadPheFont().then(() => {
      if (live) setReady(true);
    });
    return () => {
      live = false;
    };
  }, []);
  useLayoutEffect(() => {
    const c = ref.current;
    if (!c || !ready) return;
    renderFrame(c.getContext("2d")!, frame);
    continueRender(handle);
  }, [frame, ready, handle]);
  return (
    <AbsoluteFill style={{ background: "#F4F1EB" }}>
      <canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} />
      {muted ? null : <Html5Audio src={scoreWav} />}
    </AbsoluteFill>
  );
};
