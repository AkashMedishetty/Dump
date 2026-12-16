/** Stand-alone render entry for the paper-cut film (only these compositions; same ids as in src/phe/PheRoot.tsx). */
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheMediumPaperCut, PheMediumPaperCutWide, PAPER_CUT_FRAMES, PAPER_CUT_FPS } from "./PaperCutFilm";

const Root: React.FC = () =>
  React.createElement(
    React.Fragment,
    null,
    React.createElement(Composition, { id: "PheMedium-paper-cut", component: PheMediumPaperCut, durationInFrames: PAPER_CUT_FRAMES, fps: PAPER_CUT_FPS, width: 1080, height: 1920 }),
    React.createElement(Composition, { id: "PheMedium-paper-cut-16x9", component: PheMediumPaperCutWide, durationInFrames: PAPER_CUT_FRAMES, fps: PAPER_CUT_FPS, width: 1920, height: 1080 }),
  );
registerRoot(Root);
