/**
 * TemplateDemo (9:16, 12 s): all three templates strung together over placeholder footage, closing on the PhE
 * end card. MissionCard over clip A -> SpeedRamp into clip B -> NumberedCallouts -> the counter's blue dot opens
 * a DotIris -> EndCard ("We compose experiences."). Soundtrack: public/overlays/audio/template-demo.wav
 * (generated from timeline.ts, -14 LUFS), so the templates' own one-shot SFX are off here.
 */
import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { PheFrame } from "../../phe/Layout";
import { EndCard } from "../../phe/EndCard";
import { DotIris } from "../../phe/Transitions";
import { C } from "../../phe/tokens";
import { prog } from "../../phe/motion";
import { MissionOverlay, missionDemoProps } from "./MissionCard";
import { CalloutsOverlay, calloutsDemoProps } from "./NumberedCallouts";
import { SpeedRamp } from "./SpeedRamp";
import { TL, DURATION, FPS } from "./timeline";

export const TEMPLATE_DEMO_FRAMES = DURATION;
export const TEMPLATE_DEMO_FPS = FPS;

export type TemplateDemoProps = {
  clipA?: string;
  clipB?: string;
  muted?: boolean;
};

export const TemplateDemo: React.FC<TemplateDemoProps> = ({ clipA = "overlays/placeholder.mp4", clipB = "overlays/placeholder-b.mp4", muted = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  // the counter's blue dot (NumberedCallouts places it at side + 36, safe top + 42)
  const dot = { x: 90 + 36, y: 220 + 42 };
  const irisP = prog(frame, TL.irisAt, TL.irisDur, (u) => u);
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      {frame < TL.sceneSwap ? (
        <AbsoluteFill>
          <SpeedRamp clipA={clipA} clipB={clipB} aStart={0.5} bStart={2} cutAt={TL.cut} rampFrames={TL.rampFrames} curve="expo" peakRate={8} direction="up"
            match={{ a: [540, 820], b: [540, 730] }} sfx={false} />
          {frame < TL.cut ? (
            <MissionOverlay {...missionDemoProps} inAt={TL.missionIn} checklist={missionDemoProps.checklist!.map((c, i) => ({ ...c, at: TL.ticks[i] }))}
              completeAt={TL.complete} outAt={TL.missionOut} sfx={false} />
          ) : (
            <CalloutsOverlay {...calloutsDemoProps} items={calloutsDemoProps.items.map((it, i) => ({ ...it, at: TL.callouts[i] }))} outAt={TL.calloutsOut} sfx={false} />
          )}
        </AbsoluteFill>
      ) : (
        <PheFrame ground="warm">
          <EndCard frame={frame} fps={fps} beats={TL.endBeats} />
        </PheFrame>
      )}
      <AbsoluteFill>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <DotIris p={irisP} x={dot.x} y={dot.y} r0={12} color={C.blue} />
        </svg>
      </AbsoluteFill>
      {!muted ? <Audio src={staticFile("overlays/audio/template-demo.wav")} /> : null}
    </AbsoluteFill>
  );
};
