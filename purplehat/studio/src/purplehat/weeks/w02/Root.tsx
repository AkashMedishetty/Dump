import React from "react";
import { Composition } from "remotion";
import { PheWeek02, W02_FRAMES } from "./PheWeek02";

/** Stand-alone dev root for week 2 (the same composition is appended to src/phe/PheRoot.tsx). */
export const W02Compositions: React.FC = () => (
  <Composition id="PheWeek-02" component={PheWeek02} durationInFrames={W02_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: true }} />
);
