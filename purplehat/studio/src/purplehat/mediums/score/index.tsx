/** Registers the Score medium's compositions (9:16 film and its 16:9 recomposition). */
import React from "react";
import { Composition } from "remotion";
import { ScoreFilm } from "./Score";
import { DURATION, FPS } from "./timeline";

export const PheMediumScore: React.FC = () => (
  <>
    <Composition id="PheMedium-score" component={ScoreFilm} durationInFrames={DURATION} fps={FPS} width={1080} height={1920} defaultProps={{ aspect: "9x16" as const, muted: false }} />
    <Composition id="PheMedium-score-16x9" component={ScoreFilm} durationInFrames={DURATION} fps={FPS} width={1920} height={1080} defaultProps={{ aspect: "16x9" as const, muted: false }} />
    <Composition id="PheMedium-score-cover" component={ScoreFilm} durationInFrames={1} fps={FPS} width={1080} height={1920} defaultProps={{ aspect: "9x16" as const, muted: true, still: "cover" as const }} />
  </>
);
