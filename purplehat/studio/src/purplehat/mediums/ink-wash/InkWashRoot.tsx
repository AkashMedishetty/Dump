/** The ink-wash compositions (9:16 hanging scroll, 16:9 handscroll), for src/phe/PheRoot.tsx and entry.ts. */
import React from "react";
import { Composition } from "remotion";
import { PheMedium_ink_wash, PheMedium_ink_wash_16x9, INK_WASH_FRAMES, INK_WASH_FPS } from "./InkWashFilm";

export const InkWashCompositions: React.FC = () => (
  <>
    <Composition id="PheMedium-ink-wash" component={PheMedium_ink_wash} durationInFrames={INK_WASH_FRAMES} fps={INK_WASH_FPS} width={1080} height={1920} />
    <Composition id="PheMedium-ink-wash-16x9" component={PheMedium_ink_wash_16x9} durationInFrames={INK_WASH_FRAMES} fps={INK_WASH_FPS} width={1920} height={1080} />
  </>
);
