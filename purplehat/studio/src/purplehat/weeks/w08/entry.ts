// Stand-alone root for PheWeek-08 only (fast QA stills). The composition is also registered in src/phe/PheRoot.tsx.
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheWeek08, WEEK08_FRAMES, WEEK08_FPS } from "./index";

const Root: React.FC = () => React.createElement(Composition, { id: "PheWeek-08", component: PheWeek08, durationInFrames: WEEK08_FRAMES, fps: WEEK08_FPS, width: 1080, height: 1920 });
registerRoot(Root);
