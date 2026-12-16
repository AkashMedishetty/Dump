/** Stand-alone, offline Remotion root for PhE 2027 reel week 12 (render through ./entry.ts). */
import React from "react";
import { Composition } from "remotion";
import { PheReel2027W12, W12_FRAMES, W12_FPS } from "./HoliThreeColours";

export const PheReel2027W12Compositions: React.FC = () => (
  <Composition
    id="PheReel2027W12"
    component={PheReel2027W12}
    durationInFrames={W12_FRAMES}
    fps={W12_FPS}
    width={1080}
    height={1920}
    defaultProps={{ muted: false, debug: false as boolean | "force" }}
  />
);
