/** Registers the brushstroke medium: the 9:16 film, its 16:9 recomposition and a cover still. */
import React from "react";
import { Composition } from "remotion";
import { BrushstrokeFilm, BRUSH_FRAMES } from "./BrushstrokeFilm";
import { FPS } from "./timeline";

export const PheMediumBrushstroke: React.FC = () => (
  <>
    <Composition id="PheMedium-brushstroke" component={BrushstrokeFilm} durationInFrames={BRUSH_FRAMES} fps={FPS} width={1080} height={1920} defaultProps={{ orient: "v" as const, muted: false }} />
    <Composition id="PheMedium-brushstroke-16x9" component={BrushstrokeFilm} durationInFrames={BRUSH_FRAMES} fps={FPS} width={1920} height={1080} defaultProps={{ orient: "h" as const, muted: false }} />
    <Composition id="PheMedium-brushstroke-cover" component={BrushstrokeFilm} durationInFrames={1} fps={FPS} width={1080} height={1920} defaultProps={{ orient: "v" as const, muted: true, still: "cover" as const }} />
  </>
);
