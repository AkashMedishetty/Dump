/** Stand-alone render entry for week 3 only (same id as in src/phe/PheRoot.tsx). */
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheWeek03, WEEK03_FRAMES, WEEK03_FPS } from "./Week03";

const Root: React.FC = () =>
  React.createElement(Composition, { id: "PheWeek-03", component: PheWeek03, durationInFrames: WEEK03_FRAMES, fps: WEEK03_FPS, width: 1080, height: 1920 });
registerRoot(Root);
