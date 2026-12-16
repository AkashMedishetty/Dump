/** Stand-alone Remotion root for week 10, so renders stay offline (render through ./entry.ts). Also registered in src/Root.tsx. */
import React from "react";
import { Composition } from "remotion";
import { PheReel2027W10, PHE_REEL_W10_FRAMES, PHE_REEL_W10_FPS } from "./Reel";

export const PheReel2027W10Compositions: React.FC = () => (
  <Composition
    id="PheReel2027W10"
    component={PheReel2027W10}
    durationInFrames={PHE_REEL_W10_FRAMES}
    fps={PHE_REEL_W10_FPS}
    width={1080}
    height={1920}
    defaultProps={{ muted: false, debug: false as boolean | "force" }}
  />
);
