/**
 * Stand-alone Remotion root for the 2027 reels (week 4, "Doors"). Offline: local font + audio only, so render through
 * ./entry.ts rather than src/index.ts (other projects in src/ fetch web fonts). Also registered in src/Root.tsx.
 */
import React from "react";
import { Composition } from "remotion";
import { PheReel2027W04, PHE_REEL_2027_W04_FRAMES, PHE_REEL_2027_W04_FPS } from "./PheReel2027W04";

export const PheReel2027W04Composition: React.FC = () => (
  <Composition
    id="PheReel2027W04"
    component={PheReel2027W04}
    durationInFrames={PHE_REEL_2027_W04_FRAMES}
    fps={PHE_REEL_2027_W04_FPS}
    width={1080}
    height={1920}
    defaultProps={{ muted: false, debug: false as boolean | "force", cover: false }}
  />
);
