/**
 * PheWeek-07 · "MICE, letter by letter" (Anatomy · Fig. 02): a halftone editorial collage, rendered on one
 * Canvas 2D per frame (scene.ts). Sound: score.wav (score.py, numpy) plays here; `muted` drops it (QA stills).
 */
import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Html5Audio, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { loadPheFont } from "../../../phe/Type";
import { FPS, FRAMES, H, W, loadAssets, renderFrame, type Assets } from "./scene";
import scoreWav from "./score.wav";

export const WEEK07_FRAMES = FRAMES;
export const WEEK07_FPS = FPS;

export const PheWeek07: React.FC<{ muted?: boolean }> = ({ muted = false }) => {
  const frame = useCurrentFrame();
  const ref = useRef<HTMLCanvasElement>(null);
  const [assets, setAssets] = useState<Assets | null>(null);
  const [handle] = useState(() => delayRender("w07: font, photos, cut letters"));
  useEffect(() => {
    let live = true;
    loadPheFont()
      .then(() => loadAssets(staticFile))
      .then((a) => {
        if (live) setAssets(a);
      });
    return () => {
      live = false;
    };
  }, []);
  useLayoutEffect(() => {
    const c = ref.current;
    if (!c || !assets) return;
    renderFrame(c.getContext("2d")!, assets, frame);
    continueRender(handle);
  }, [frame, assets, handle]);
  return (
    <AbsoluteFill style={{ background: "#F4F1EB" }}>
      <canvas ref={ref} width={W} height={H} style={{ width: "100%", height: "100%" }} />
      {muted ? null : <Html5Audio src={scoreWav} />}
    </AbsoluteFill>
  );
};
