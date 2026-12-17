import React from "react";
import { Composition } from "remotion";
import { RunOfShow, RUN_OF_SHOW_FRAMES } from "./RunOfShow";

/** PheHook-run-of-show-vs-reality (appended to src/phe/PheRoot.tsx). Silent: the score is muxed after render. */
export const RunOfShowCompositions: React.FC = () => (
  <Composition id="PheHook-run-of-show-vs-reality" component={RunOfShow} durationInFrames={RUN_OF_SHOW_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ debug: false as boolean | "force" }} />
);
