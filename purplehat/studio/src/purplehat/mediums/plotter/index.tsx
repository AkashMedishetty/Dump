/** Registers the plotter medium films: PheMedium-plotter (9:16 reel) and PheMedium-plotter-16x9 (landscape recomposition). */
import React from "react";
import { Composition } from "remotion";
import { PlotterFilm, PLOTTER_FRAMES, PLOTTER_FPS } from "./PlotterFilm";

export const PheMediumPlotter: React.FC = () => (
  <>
    <Composition id="PheMedium-plotter" component={PlotterFilm} durationInFrames={PLOTTER_FRAMES} fps={PLOTTER_FPS} width={1080} height={1920} defaultProps={{ format: "9x16" as const }} />
    <Composition id="PheMedium-plotter-16x9" component={PlotterFilm} durationInFrames={PLOTTER_FRAMES} fps={PLOTTER_FPS} width={1920} height={1080} defaultProps={{ format: "16x9" as const }} />
  </>
);
