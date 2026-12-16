/**
 * PheMedium-collage: the PhE film as an editorial halftone paper collage (Canvas 2D, deterministic per frame).
 * Sound is composed separately (score.py) and muxed after the render, so the Remotion render is silent.
 */
import React, { useLayoutEffect, useRef, useState, useEffect } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { loadPheFont } from "../../../phe/Type";
import { FRAMES, FPS, loadAssets, renderFrame, type Assets } from "./scene";
import { SPEC_16x9, SPEC_9x16 } from "./layout";

export const COLLAGE_FRAMES = FRAMES;
export const COLLAGE_FPS = FPS;

const Film: React.FC<{ wide: boolean }> = ({ wide }) => {
  const frame = useCurrentFrame();
  const spec = wide ? SPEC_16x9 : SPEC_9x16;
  const ref = useRef<HTMLCanvasElement>(null);
  const [assets, setAssets] = useState<Assets | null>(null);
  const [handle] = useState(() => delayRender("collage: font, photos, halftone screens"));
  useEffect(() => {
    let live = true;
    loadPheFont()
      .then(() => loadAssets(spec, staticFile))
      .then((a) => {
        if (live) setAssets(a);
      });
    return () => {
      live = false;
    };
  }, [spec]);
  useLayoutEffect(() => {
    const c = ref.current;
    if (!c || !assets) return;
    renderFrame(c.getContext("2d")!, assets, frame);
    continueRender(handle);
  }, [frame, assets, handle]);
  return (
    <AbsoluteFill style={{ background: "#F4F1EB" }}>
      <canvas ref={ref} width={spec.W} height={spec.H} style={{ width: "100%", height: "100%" }} />
    </AbsoluteFill>
  );
};

export const PheMediumCollage: React.FC = () => <Film wide={false} />;
export const PheMediumCollageWide: React.FC = () => <Film wide />;
