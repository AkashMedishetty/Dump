/** Registers PheWeek-05 (Dot Study 01 · Staircase) and its cover still. */
import React from "react";
import { Composition } from "remotion";
import { Staircase } from "./Staircase";
import { DURATION, FPS } from "./timeline";

export const W05Compositions: React.FC = () => (
  <>
    <Composition id="PheWeek-05" component={Staircase} durationInFrames={DURATION} fps={FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
    <Composition id="PheWeek-05-cover" component={Staircase} durationInFrames={1} fps={FPS} width={1080} height={1920} defaultProps={{ muted: true, still: "cover" as const }} />
  </>
);
