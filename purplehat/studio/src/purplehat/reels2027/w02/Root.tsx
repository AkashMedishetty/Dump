/** Stand-alone, offline Remotion root for PhE 2027 reel week 2 (render through ./entry.ts). */
import React from "react";
import { Composition } from "remotion";
import { PheReel2027W02, W02_FRAMES, W02_FPS } from "./ConferencesPCO";

export const PheReel2027W02Compositions: React.FC = () => (
  <Composition
    id="PheReel2027W02"
    component={PheReel2027W02}
    durationInFrames={W02_FRAMES}
    fps={W02_FPS}
    width={1080}
    height={1920}
    defaultProps={{ muted: false, debug: false as boolean | "force", cover: false }}
  />
);
