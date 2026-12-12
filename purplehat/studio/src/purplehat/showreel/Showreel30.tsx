import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { CUES } from "./timing";
import { FLASH30, PHOTOS30, ROLL, ROWS, T30, cueStart30 } from "./timing30";
import { CueFrame30 } from "./Sheet";
import { PhotoFlash, Standby } from "./Standby";
import { Cue01 } from "./Cue01";
import { Cue02 } from "./Cue02";
import { Cue03 } from "./Cue03";
import { Cue04, Cue05, Cue06 } from "./Cues456";
import { Cue07, Cue08 } from "./Cues78";
import { Cue09, Cue10 } from "./Cues910";
import { Montage } from "./Montage";
import { Go } from "./Go";

export const PURPLEHAT_SHOWREEL30_FRAMES = T30.TOTAL;

const Cue02High: React.FC = () => <Cue02 buttonTop={1060} />;
const BODIES = [Cue01, Cue02High, Cue03, Cue04, Cue05, Cue06, Cue07, Cue08, Cue09, Cue10];

// PurpleHat — "Standby… GO." 30 s cut: one bar per service, each cue called with its sheet.
export const PurpleHatShowreel30: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#08070b" }}>
      {CUES.map((cue, i) => {
        const Body = BODIES[i];
        return (
          <Sequence key={cue.n} from={cueStart30(i)} durationInFrames={T30.CUE_LEN} layout="none">
            <CueFrame30 cue={cue} rows={ROWS[i]} globalFrame={f}>
              <Body />
            </CueFrame30>
          </Sequence>
        );
      })}
      {PHOTOS30.map((p) => (
        <Sequence key={p.src} from={p.from} durationInFrames={FLASH30} layout="none">
          <PhotoFlash src={p.src} caption={p.caption} frame={f - p.from} />
        </Sequence>
      ))}
      <Sequence from={T30.MONTAGE} durationInFrames={T30.GO - T30.MONTAGE} layout="none">
        <Montage globalFrame={f} />
      </Sequence>
      <Sequence from={T30.GO} durationInFrames={T30.TOTAL - T30.GO} layout="none">
        <Go globalFrame={f} />
      </Sequence>
      {f < T30.STANDBY_END + 8 && <Standby frame={f} floodAt={T30.STANDBY_END - 1} roll={ROLL} />}
      {!muted && <Audio src={staticFile("purplehat/showreel/score30.wav")} />}
    </AbsoluteFill>
  );
};
