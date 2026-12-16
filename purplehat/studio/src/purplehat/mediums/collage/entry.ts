/** Stand-alone render entry for the collage film (only these compositions; same ids as in src/phe/PheRoot.tsx). */
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheMediumCollage, PheMediumCollageWide, COLLAGE_FRAMES, COLLAGE_FPS } from "./CollageFilm";

const Root: React.FC = () =>
  React.createElement(
    React.Fragment,
    null,
    React.createElement(Composition, { id: "PheMedium-collage", component: PheMediumCollage, durationInFrames: COLLAGE_FRAMES, fps: COLLAGE_FPS, width: 1080, height: 1920 }),
    React.createElement(Composition, { id: "PheMedium-collage-16x9", component: PheMediumCollageWide, durationInFrames: COLLAGE_FRAMES, fps: COLLAGE_FPS, width: 1920, height: 1080 }),
  );
registerRoot(Root);
