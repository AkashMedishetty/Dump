import "../../index.css";
import React from "react";
import { Composition, registerRoot } from "remotion";
import { Audios7Showreel, A7_FRAMES, A7_FPS } from "./Showreel";
import { Audios7Reel45, A7_45_FRAMES, FPS as A7_45_FPS } from "./Reel45";

/**
 * Standalone entry point for the Audios 7 "One day, one rig" story reel.
 *
 * This lane owns ONLY this reel and must not touch the shared src/Root.tsx or any
 * shared registry — other lanes build the 10 s logo animation and the capability
 * reels in the same project. Render with this entry explicitly:
 *
 *   npx remotion render src/audios7/day/index.ts Audios7Day916 <out.mp4>
 *
 * Two shapes: portrait 1080x1920 master (Instagram) and a 1920x1080 landscape cut
 * of the same film. muted=true gives the silent version for licensed-audio reels.
 */
const Root: React.FC = () => (
  <>
    <Composition
      id="Audios7Day916"
      component={Audios7Showreel}
      durationInFrames={A7_FRAMES}
      fps={A7_FPS}
      width={1080}
      height={1920}
      defaultProps={{ muted: false }}
    />
    <Composition
      id="Audios7Day169"
      component={Audios7Showreel}
      durationInFrames={A7_FRAMES}
      fps={A7_FPS}
      width={1920}
      height={1080}
      defaultProps={{ muted: false }}
    />
    {/* 45 s master. Asset paths are relative to public/audios7/day: render with --public-dir=public/audios7/day */}
    <Composition id="Audios7Day45-916" component={Audios7Reel45} durationInFrames={A7_45_FRAMES} fps={A7_45_FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
    <Composition id="Audios7Day45-169" component={Audios7Reel45} durationInFrames={A7_45_FRAMES} fps={A7_45_FPS} width={1920} height={1080} defaultProps={{ muted: false }} />
  </>
);

registerRoot(Root);
