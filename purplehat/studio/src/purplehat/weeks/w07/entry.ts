/** Stand-alone render entry for PheWeek-07 (same id as in src/phe/PheRoot.tsx), used by stills.mjs for QA. */
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheWeek07, WEEK07_FRAMES, WEEK07_FPS } from "./Week07";

const Root: React.FC = () =>
  React.createElement(Composition, { id: "PheWeek-07", component: PheWeek07, durationInFrames: WEEK07_FRAMES, fps: WEEK07_FPS, width: 1080, height: 1920, defaultProps: { muted: false } });
registerRoot(Root);
