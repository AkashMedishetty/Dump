/** Stand-alone render entry for PheWeek-01 (same id as in src/phe/PheRoot.tsx), used by stills.mjs for QA. */
import React from "react";
import { Composition, registerRoot } from "remotion";
import { Week01, WEEK01_FRAMES, WEEK01_FPS } from "./Week01";

const Root: React.FC = () =>
  React.createElement(Composition, { id: "PheWeek-01", component: Week01, durationInFrames: WEEK01_FRAMES, fps: WEEK01_FPS, width: 1080, height: 1920, defaultProps: { muted: false } });
registerRoot(Root);
