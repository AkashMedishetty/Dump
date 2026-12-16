/**
 * PheMedium_paper_cut: the PhE film in layered cardstock (Canvas 2D, deterministic per frame).
 * Sound is composed separately (score.py) and muxed after the render, so the Remotion render is silent.
 */
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { usePheFont } from "../../../phe/Type";
import TL from "./timeline.json";
import { renderFrame, SPEC_16x9, SPEC_9x16 } from "./scene";

export const PAPER_CUT_FRAMES = TL.frames;
export const PAPER_CUT_FPS = TL.fps;

const Film: React.FC<{ wide: boolean }> = ({ wide }) => {
  const frame = useCurrentFrame();
  const ready = usePheFont();
  const ref = useRef<HTMLCanvasElement>(null);
  const spec = wide ? SPEC_16x9 : SPEC_9x16;
  useLayoutEffect(() => {
    const c = ref.current;
    if (!c || !ready) return;
    const ctx = c.getContext("2d")!;
    renderFrame(ctx, spec, frame);
  }, [frame, ready, spec]);
  return (
    <AbsoluteFill style={{ background: "#F4F1EB" }}>
      <canvas ref={ref} width={spec.W} height={spec.H} style={{ width: "100%", height: "100%" }} />
    </AbsoluteFill>
  );
};

export const PheMediumPaperCut: React.FC = () => <Film wide={false} />;
export const PheMediumPaperCutWide: React.FC = () => <Film wide />;
