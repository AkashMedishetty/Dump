import React from "react";
import { Composition } from "remotion";
import { Cue7 } from "./Cue7";
import { FPS, FRAMES } from "./kit";

/** Audios 7 "Cue 7" promo. Render with public dir = public/audios7/promo (it holds only score.wav). */
export const PromoRoot: React.FC = () => (
  <>
    <Composition id="Audios7Cue7" component={Cue7} durationInFrames={FRAMES} fps={FPS} width={1080} height={1920} defaultProps={{ muted: false, blurSamples: 0 }} />
    <Composition id="Audios7Cue7Wide" component={Cue7} durationInFrames={FRAMES} fps={FPS} width={1920} height={1080} defaultProps={{ muted: false, blurSamples: 0 }} />
  </>
);
