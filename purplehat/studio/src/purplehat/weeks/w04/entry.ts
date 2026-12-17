// Stand-alone root for PheWeek-04 only (fast QA stills). The composition is also registered in src/phe/PheRoot.tsx.
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheWeek04, DOORS_FRAMES } from "./index";

const Root: React.FC = () => React.createElement(Composition, { id: "PheWeek-04", component: PheWeek04, durationInFrames: DOORS_FRAMES, fps: 30, width: 1080, height: 1920 });
registerRoot(Root);
