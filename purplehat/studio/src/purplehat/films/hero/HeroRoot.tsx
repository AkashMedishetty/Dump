/**
 * PhE hero logo film compositions. Registered in src/Root.tsx (Studio) and in ./entry.ts (stand-alone, offline
 * render: the main root also loads projects that fetch web fonts).
 */
import React from "react";
import { Composition } from "remotion";
import { PheHero16x9, PheHero9x16, HERO_DURATION, HERO_FPS } from "./Hero";

export const PheHeroCompositions: React.FC = () => (
  <>
    <Composition id="PheHero16x9" component={PheHero16x9} durationInFrames={HERO_DURATION} fps={HERO_FPS} width={1920} height={1080} defaultProps={{ muted: false }} />
    <Composition id="PheHero9x16" component={PheHero9x16} durationInFrames={HERO_DURATION} fps={HERO_FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
  </>
);
