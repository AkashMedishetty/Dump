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
import { Week01, WEEK01_FRAMES, WEEK01_FPS } from "../purplehat/weeks/w01/Week01";
import { W02Compositions } from "../purplehat/weeks/w02/Root";
import { OverlayCompositions } from "../purplehat/overlays/Root";
import { RunOfShowCompositions } from "../purplehat/hooks/run-of-show-vs-reality/Root";
import { WalkieDecoder, WD_FRAMES } from "../purplehat/hooks/walkie-decoder";
import { PheWeek03, WEEK03_FRAMES, WEEK03_FPS } from "../purplehat/weeks/w03/Week03";
import { PheHookDelegateHi, DELEGATE_HI_FRAMES } from "../purplehat/hooks/delegate-hi/DelegateHi";
import { PheWeek06, WEEK06_FRAMES, WEEK06_FPS } from "../purplehat/weeks/w06/Week06";
import { PheWeek04, DOORS_FRAMES } from "../purplehat/weeks/w04";
import { W05Compositions } from "../purplehat/weeks/w05";
import { PheHookSpeakerOvertime, SPEAKER_OVERTIME_FRAMES } from "../purplehat/hooks/speaker-overtime";
import { PheWeek07, WEEK07_FRAMES, WEEK07_FPS } from "../purplehat/weeks/w07/Week07";
import { MoreACommentCompositions } from "../purplehat/hooks/more-a-comment/Root";
import { PheWeek08, WEEK08_FRAMES, WEEK08_FPS } from "../purplehat/weeks/w08";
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
  <Composition id="PheWeek-01" component={Week01} durationInFrames={WEEK01_FRAMES} fps={WEEK01_FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
  <W02Compositions />
  <OverlayCompositions />
  <RunOfShowCompositions />
  <Composition id="PheHook-walkie-decoder" component={WalkieDecoder} durationInFrames={WD_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: false, debug: false as boolean | "force" }} />
  <Composition id="PheWeek-03" component={PheWeek03} durationInFrames={WEEK03_FRAMES} fps={WEEK03_FPS} width={1080} height={1920} />
  <Composition id="PheHook-delegate-hi" component={PheHookDelegateHi} durationInFrames={DELEGATE_HI_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: false, blur: true }} />
  <Composition id="PheWeek-06" component={PheWeek06} durationInFrames={WEEK06_FRAMES} fps={WEEK06_FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
  <Composition id="PheWeek-04" component={PheWeek04} durationInFrames={DOORS_FRAMES} fps={30} width={1080} height={1920} />
  <W05Compositions />
  <Composition id="PheHook-speaker-overtime" component={PheHookSpeakerOvertime} durationInFrames={SPEAKER_OVERTIME_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ muted: false, blur: true }} />
  <Composition id="PheWeek-07" component={PheWeek07} durationInFrames={WEEK07_FRAMES} fps={WEEK07_FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
  <MoreACommentCompositions />
  <Composition id="PheWeek-08" component={PheWeek08} durationInFrames={WEEK08_FRAMES} fps={WEEK08_FPS} width={1080} height={1920} />
  </>
);
