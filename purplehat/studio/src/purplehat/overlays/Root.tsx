/**
 * Overlay template pack: compositions. Registered from src/phe/PheRoot.tsx (render through src/phe/entry.ts).
 */
import React from "react";
import { Composition } from "remotion";
import { PlaceholderA, PlaceholderB, PLACEHOLDER_SEC } from "./Placeholder";
import { NumberedCallouts, calloutsDemoProps, calloutsDemoProps169, CALLOUTS_DEMO_FRAMES } from "./NumberedCallouts";
import { SpeedRamp, speedRampDemoProps, SPEED_RAMP_DEMO_FRAMES } from "./SpeedRamp";
import { TemplateDemo, TEMPLATE_DEMO_FRAMES, TEMPLATE_DEMO_FPS } from "./TemplateDemo";
import { MissionCard, missionDemoProps, MISSION_DEMO_FRAMES } from "./MissionCard";

export const OverlayCompositions: React.FC = () => (
  <>
    <Composition id="Overlays-placeholder-a" component={PlaceholderA} durationInFrames={PLACEHOLDER_SEC * 60} fps={60} width={1080} height={1920} />
    <Composition id="Overlays-placeholder-b" component={PlaceholderB} durationInFrames={PLACEHOLDER_SEC * 60} fps={60} width={1080} height={1920} />
    <Composition id="Overlays-mission-card" component={MissionCard} durationInFrames={MISSION_DEMO_FRAMES} fps={30} width={1080} height={1920} defaultProps={missionDemoProps} />
    <Composition id="Overlays-mission-card-16x9" component={MissionCard} durationInFrames={MISSION_DEMO_FRAMES} fps={30} width={1920} height={1080} defaultProps={missionDemoProps} />
    <Composition id="Overlays-callouts" component={NumberedCallouts} durationInFrames={CALLOUTS_DEMO_FRAMES} fps={30} width={1080} height={1920} defaultProps={calloutsDemoProps} />
    <Composition id="Overlays-callouts-16x9" component={NumberedCallouts} durationInFrames={CALLOUTS_DEMO_FRAMES} fps={30} width={1920} height={1080} defaultProps={calloutsDemoProps169} />
    <Composition id="Overlays-speed-ramp" component={SpeedRamp} durationInFrames={SPEED_RAMP_DEMO_FRAMES} fps={30} width={1080} height={1920} defaultProps={speedRampDemoProps} />
    <Composition id="Overlays-speed-ramp-16x9" component={SpeedRamp} durationInFrames={SPEED_RAMP_DEMO_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ ...speedRampDemoProps, direction: "left" as const, match: undefined }} />
    <Composition id="Overlays-template-demo" component={TemplateDemo} durationInFrames={TEMPLATE_DEMO_FRAMES} fps={TEMPLATE_DEMO_FPS} width={1080} height={1920} defaultProps={{ muted: false }} />
  </>
);
