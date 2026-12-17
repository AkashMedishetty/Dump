/** Stand-alone dev root for this hook (the same composition is appended to src/phe/PheRoot.tsx). */
import React from "react";
import { Composition } from "remotion";
import { WalkieDecoder, WD_FRAMES } from "./WalkieDecoder";

export const WalkieDecoderCompositions: React.FC = () => (
  <Composition id="PheHook-walkie-decoder" component={WalkieDecoder} durationInFrames={WD_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: false, debug: false as boolean | "force" }} />
);
