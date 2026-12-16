/** Stand-alone, offline Remotion root for PhE 2027 reel week 13 (render through ./entry.ts). */
import React from "react";
import { Composition } from "remotion";
import { PheReel2027W13, W13_FRAMES, W13_FPS } from "./CorporateEvents";

export const PheReel2027W13Compositions: React.FC = () => (
  <>
    <Composition
      id="PheReel2027W13"
      component={PheReel2027W13}
      durationInFrames={W13_FRAMES}
      fps={W13_FPS}
      width={1080}
      height={1920}
      defaultProps={{ muted: false, debug: false as boolean | "force", cover: false }}
    />
  </>
);
