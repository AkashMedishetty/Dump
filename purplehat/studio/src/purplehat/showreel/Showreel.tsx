import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { CueFrame } from "./Chrome";
import { CUES, CUE_LEN, GO_START, PHOTOS, FLASH_LEN, STANDBY_END, TOTAL, cueStart } from "./timing";
import { Standby, PhotoFlash } from "./Standby";
import { Cue01 } from "./Cue01";
import { Cue02 } from "./Cue02";
import { Cue03 } from "./Cue03";
import { Cue04, Cue05, Cue06 } from "./Cues456";
import { Cue07, Cue08 } from "./Cues78";
import { Cue09, Cue10 } from "./Cues910";
import { Go } from "./Go";

export const PURPLEHAT_SHOWREEL_FRAMES = TOTAL;

const BODIES = [Cue01, Cue02, Cue03, Cue04, Cue05, Cue06, Cue07, Cue08, Cue09, Cue10];

// PurpleHat — "Standby… GO." 15 s showreel, 120 BPM, one show called cue by cue.
export const PurpleHatShowreel15: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#08070b" }}>
      {CUES.map((cue, i) => {
        const Body = BODIES[i];
        return (
          <Sequence key={cue.n} from={cueStart(i)} durationInFrames={CUE_LEN} layout="none">
            <CueFrame cue={cue} globalFrame={f}>
              <Body />
            </CueFrame>
          </Sequence>
        );
      })}
      {PHOTOS.map((p) => (
        <Sequence key={p.src} from={p.from} durationInFrames={FLASH_LEN} layout="none">
          <PhotoFlash src={p.src} caption={p.caption} frame={f - p.from} />
        </Sequence>
      ))}
      <Sequence from={GO_START} durationInFrames={TOTAL - GO_START} layout="none">
        <Go globalFrame={f} />
      </Sequence>
      {f < STANDBY_END + 8 && <Standby frame={f} />}
      <Audio src={staticFile("purplehat/showreel/score.wav")} />
    </AbsoluteFill>
  );
};
