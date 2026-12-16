/**
 * Stand-alone Remotion root for the 2027 reels (week 1). Offline: local font + audio only, so render through
 * ./entry.ts rather than src/index.ts (other projects in src/ fetch web fonts). Also registered in src/Root.tsx.
 */
import React from "react";
import { Composition } from "remotion";
import { PheReel2027W01, PHE_REEL_2027_W01_FRAMES, PHE_REEL_2027_W01_FPS } from "./PheReel2027W01";

export const PheReel2027W01Composition: React.FC = () => (
  <Composition
    id="PheReel2027W01"
    component={PheReel2027W01}
    durationInFrames={PHE_REEL_2027_W01_FRAMES}
    fps={PHE_REEL_2027_W01_FPS}
    width={1080}
    height={1920}
    defaultProps={{ muted: false, debug: false as boolean | "force", cover: false }}
  />
);
