/** Stand-alone render entry for week 6 only (same id as in src/phe/PheRoot.tsx). */
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheWeek06, WEEK06_FRAMES, WEEK06_FPS } from "./Week06";

const Root: React.FC = () =>
  React.createElement(Composition, { id: "PheWeek-06", component: PheWeek06, durationInFrames: WEEK06_FRAMES, fps: WEEK06_FPS, width: 1080, height: 1920, defaultProps: { muted: false } });
registerRoot(Root);
