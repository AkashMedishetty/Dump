// Stand-alone root for this medium only (QA stills without bundling the other films). The compositions are also
// registered in src/phe/PheRoot.tsx.
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheMediumCrowd, PheMediumCrowdWide, CROWD_FRAMES } from "./index";

const Root: React.FC = () =>
  React.createElement(React.Fragment, null,
    React.createElement(Composition, { id: "PheMedium-crowd", component: PheMediumCrowd, durationInFrames: CROWD_FRAMES, fps: 30, width: 1080, height: 1920 }),
    React.createElement(Composition, { id: "PheMedium-crowd-16x9", component: PheMediumCrowdWide, durationInFrames: CROWD_FRAMES, fps: 30, width: 1920, height: 1080 }));
registerRoot(Root);
