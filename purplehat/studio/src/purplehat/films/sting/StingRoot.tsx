/**
 * PhE logo sting compositions. Registered in src/Root.tsx (Studio) and in ./entry.ts (stand-alone, offline render:
 * the main root also loads projects that fetch web fonts).
 */
import React from "react";
import { Composition } from "remotion";
import { PheSting16x9, PheSting9x16, STING_DURATION, STING_FPS } from "./PheSting";

export const PheStingCompositions: React.FC = () => (
  <>
    <Composition id="PheSting16x9" component={PheSting16x9} durationInFrames={STING_DURATION} fps={STING_FPS} width={1920} height={1080} defaultProps={{ muted: false }} />
    <Composition id="PheSting9x16" component={PheSting9x16} durationInFrames={STING_DURATION} fps={STING_FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
  </>
);
