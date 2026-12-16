/**
 * "Standby… GO" showreel compositions. Registered in src/Root.tsx (Studio) and in ./entry.ts (stand-alone, offline
 * render: the main root also loads projects that fetch web fonts).
 */
import React from "react";
import { Composition } from "remotion";
import { PheShowreel16x9, PheShowreel9x16, SHOWREEL_DURATION, SHOWREEL_FPS } from "./Showreel";

export const PheShowreelCompositions: React.FC = () => (
  <>
    <Composition id="PheShowreel16x9" component={PheShowreel16x9} durationInFrames={SHOWREEL_DURATION} fps={SHOWREEL_FPS} width={1920} height={1080} defaultProps={{ muted: false }} />
    <Composition id="PheShowreel9x16" component={PheShowreel9x16} durationInFrames={SHOWREEL_DURATION} fps={SHOWREEL_FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
  </>
);
