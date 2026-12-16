/** Stand-alone render entry for the ink-wash film (same ids as in src/phe/PheRoot.tsx). */
import React from "react";
import { Composition, registerRoot } from "remotion";
import { PheMedium_ink_wash, PheMedium_ink_wash_16x9, INK_WASH_FRAMES, INK_WASH_FPS } from "./InkWashFilm";

const Root: React.FC = () =>
  React.createElement(
    React.Fragment,
    null,
    React.createElement(Composition, { id: "PheMedium-ink-wash", component: PheMedium_ink_wash, durationInFrames: INK_WASH_FRAMES, fps: INK_WASH_FPS, width: 1080, height: 1920 }),
    React.createElement(Composition, { id: "PheMedium-ink-wash-16x9", component: PheMedium_ink_wash_16x9, durationInFrames: INK_WASH_FRAMES, fps: INK_WASH_FPS, width: 1920, height: 1080 }),
  );
registerRoot(Root);
