/**
 * Stand-alone Remotion root for the PhE kit. The kit is fully offline (font + audio from public/phe), so rendering
 * through this entry (src/phe/entry.ts) does not evaluate the other projects in src/ or fetch their web fonts.
 * The same compositions are also registered in src/Root.tsx for the Studio.
 */
import React from "react";
import { Composition } from "remotion";
import { PheKitTest, PHE_KIT_TEST_FRAMES, PHE_KIT_TEST_FPS } from "./kit-test/PheKitTest";
import { PheKitSheet } from "./kit-test/PheKitSheet";
import { PheMediumScore } from "../purplehat/mediums/score";
import { PheMediumPaperCut, PheMediumPaperCutWide, PAPER_CUT_FRAMES, PAPER_CUT_FPS } from "../purplehat/mediums/paper-cut/PaperCutFilm";

import { PheMediumOnetake, ONETAKE_FRAMES } from "../purplehat/mediums/onetake/Onetake";
import { PheMediumCrowd, PheMediumCrowdWide, CROWD_FRAMES } from "../purplehat/mediums/crowd";
import { PheMediumPlotter } from "../purplehat/mediums/plotter";
import { IsoCompositions } from "../purplehat/mediums/isometric/IsoRoot";
import { InkWashCompositions } from "../purplehat/mediums/ink-wash/InkWashRoot";
export const PheCompositions: React.FC = () => (
  <>
  <Composition id="PheKitSheet" component={PheKitSheet} durationInFrames={90} fps={30} width={1080} height={1920} />
  <Composition
    id="PheKitTest"
    component={PheKitTest}
    durationInFrames={PHE_KIT_TEST_FRAMES}
    fps={PHE_KIT_TEST_FPS}
    width={1080}
    height={1920}
    defaultProps={{ muted: false, debug: false as boolean | "force" }}
  />
  <PheMediumScore />
  <Composition id="PheMedium-paper-cut" component={PheMediumPaperCut} durationInFrames={PAPER_CUT_FRAMES} fps={PAPER_CUT_FPS} width={1080} height={1920} />
  <Composition id="PheMedium-paper-cut-16x9" component={PheMediumPaperCutWide} durationInFrames={PAPER_CUT_FRAMES} fps={PAPER_CUT_FPS} width={1920} height={1080} />
  <Composition id="PheMedium-onetake" component={PheMediumOnetake} durationInFrames={ONETAKE_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ fmt: "9x16" as const, muted: false, blur: true }} />
  <Composition id="PheMedium-onetake-16x9" component={PheMediumOnetake} durationInFrames={ONETAKE_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ fmt: "16x9" as const, muted: false, blur: true }} />
  <Composition id="PheMedium-crowd" component={PheMediumCrowd} durationInFrames={CROWD_FRAMES} fps={30} width={1080} height={1920} />
  <Composition id="PheMedium-crowd-16x9" component={PheMediumCrowdWide} durationInFrames={CROWD_FRAMES} fps={30} width={1920} height={1080} />
  <PheMediumPlotter />
  <IsoCompositions />
  <InkWashCompositions />
  </>
);
