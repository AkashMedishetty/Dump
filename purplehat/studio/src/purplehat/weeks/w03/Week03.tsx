/**
 * PheWeek-03: "Sankranti: everyone looks up." Layered cardstock, Canvas 2D, deterministic per frame.
 * The render is silent; the score (score.py) is muxed afterwards (see NOTES in videos-2027/weeks/w03).
 */
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { usePheFont } from "../../../phe/Type";
import { FRAMES, FPS, H, W, renderFrame } from "./scene";

export const WEEK03_FRAMES = FRAMES;
export const WEEK03_FPS = FPS;

export const PheWeek03: React.FC = () => {
  const frame = useCurrentFrame();
  const ready = usePheFont();
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const c = ref.current;
    if (!c || !ready) return;
    renderFrame(c.getContext("2d")!, frame);
  }, [frame, ready]);
  return (
    <AbsoluteFill style={{ background: "#F4F1EB" }}>
      <canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} />
    </AbsoluteFill>
  );
};
