/** Stand-alone render entry for PheWeek-09 (same id as in src/phe/PheRoot.tsx), used by stills.mjs for QA. */
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheWeek09, WEEK09_FRAMES, WEEK09_FPS } from "./Week09";

const Root: React.FC = () =>
  React.createElement(Composition, { id: "PheWeek-09", component: PheWeek09, durationInFrames: WEEK09_FRAMES, fps: WEEK09_FPS, width: 1080, height: 1920, defaultProps: { muted: false } });
registerRoot(Root);
