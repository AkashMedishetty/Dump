import React from "react";
import { Composition } from "remotion";
import { PheMediumIsometric, PheMediumIsometric16x9, ISO_FRAMES } from "./PheMediumIsometric";

/** Stand-alone dev root for this medium (the same compositions are appended to src/phe/PheRoot.tsx). */
export const IsoCompositions: React.FC = () => (
  <>
    <Composition id="PheMedium-isometric" component={PheMediumIsometric} durationInFrames={ISO_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ aspect: "9x16" as const, muted: true }} />
    <Composition id="PheMedium-isometric-16x9" component={PheMediumIsometric16x9} durationInFrames={ISO_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ muted: true }} />
  </>
);
