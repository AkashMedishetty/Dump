/**
 * Stand-alone Remotion root for the PhE kit. The kit is fully offline (font + audio from public/phe), so rendering
 * through this entry (src/phe/entry.ts) does not evaluate the other projects in src/ or fetch their web fonts.
 * The same compositions are also registered in src/Root.tsx for the Studio.
 */
import React from "react";
import { Composition } from "remotion";
import { PheKitTest, PHE_KIT_TEST_FRAMES, PHE_KIT_TEST_FPS } from "./kit-test/PheKitTest";

export const PheCompositions: React.FC = () => (
  <Composition
    id="PheKitTest"
    component={PheKitTest}
    durationInFrames={PHE_KIT_TEST_FRAMES}
    fps={PHE_KIT_TEST_FPS}
    width={1080}
    height={1920}
    defaultProps={{ muted: false, debug: false as boolean | "force" }}
  />
);
