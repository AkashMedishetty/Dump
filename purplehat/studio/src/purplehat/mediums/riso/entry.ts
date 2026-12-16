/** Stand-alone render entry for the riso film (same ids as in src/phe/PheRoot.tsx). */
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheMediumRiso, PheMediumRisoWide, RISO_FRAMES, RISO_FPS } from "./RisoFilm";

const Root: React.FC = () =>
  React.createElement(
    React.Fragment,
    null,
    React.createElement(Composition, { id: "PheMedium-riso", component: PheMediumRiso, durationInFrames: RISO_FRAMES, fps: RISO_FPS, width: 1080, height: 1920 }),
    React.createElement(Composition, { id: "PheMedium-riso-16x9", component: PheMediumRisoWide, durationInFrames: RISO_FRAMES, fps: RISO_FPS, width: 1920, height: 1080 }),
  );
registerRoot(Root);
