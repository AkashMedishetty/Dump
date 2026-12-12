import "../../index.css";
import React from "react";
import { Composition, registerRoot } from "remotion";
import { RIG_FPS, RIG_FRAMES, RigReel } from "./Rig";

/**
 * Standalone entry for the REEL-RIG lane ("The Rig" capability reel). Never registered in src/Root.tsx.
 * Always render through the lock, with this lane's public dir only (the shared public/ is 1.4 GB):
 *
 *   node /Users/akash/CTX/Websites/Audios7/tools/run-locked.mjs render --lock=render --min-mem=2500 --min-disk=3000 \
 *     --wait=3600 --max=3600 -- npx remotion render src/audios7/rig/index.tsx RigReel169 <out.mp4> \
 *     --public-dir=public/audios7/rig --codec=h264 --crf=16 --concurrency=1
 */
const Root: React.FC = () => (
  <>
    <Composition id="RigReel169" component={RigReel} durationInFrames={RIG_FRAMES} fps={RIG_FPS} width={1920} height={1080} defaultProps={{ muted: false }} />
    <Composition id="RigReel916" component={RigReel} durationInFrames={RIG_FRAMES} fps={RIG_FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
  </>
);

registerRoot(Root);
