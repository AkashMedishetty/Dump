import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import type { DotState } from "./Dot";
import { Portal } from "./Dot";
import { Hook, hookEnd } from "./Hook";
import { WorldView, lastKey, type WorldDef } from "./World";
import { Progress } from "./Progress";
import { WORLDS } from "./worlds";
import { Montage, montageStart } from "./Montage";
import { Home } from "./Home";
import { FPS, K, TL, pr, svcCut } from "./theme";

export const PURPLEHAT_LAUNCH_FRAMES = TL.TOTAL;

// Each world opens out of wherever the previous one left the dot.
const chain = (worlds: WorldDef[]): DotState[] => {
  let s: DotState = hookEnd();
  return worlds.map((w) => {
    const st = s;
    s = lastKey(w, st);
    return st;
  });
};

// PurpleHat — "Full stop." One continuous shot: the dot leaves the logo, runs the show, and comes home.
export const PurpleHatLaunch30: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const f = useCurrentFrame();
  const S = chain(WORLDS);
  const end = lastKey(WORLDS[WORLDS.length - 1], S[S.length - 1]);
  return (
    <AbsoluteFill style={{ background: K.violet }}>
      {f < TL.SVC0 + TL.ENTER && <Hook t={f / FPS} />}
      {WORLDS.map((w, i) => {
        const from = svcCut(i);
        if (f < from || f >= from + TL.BAR + TL.ENTER) return null;
        return <WorldView key={w.n} def={w} t={(f - from) / FPS} start={S[i]} />;
      })}
      {f >= TL.MONTAGE && f < TL.REVEAL + TL.ENTER && <Montage t={(f - TL.MONTAGE) / FPS} start={montageStart(end)} />}
      {f >= TL.REVEAL && (
        <Portal p={pr((f - TL.REVEAL) / FPS, 0, 0.3)} x={540} y={960} r0={20}>
          <Home t={(f - TL.REVEAL) / FPS} />
        </Portal>
      )}
      <Progress f={f} />
      {!muted && <Audio src={staticFile("purplehat/launch/score.wav")} />}
    </AbsoluteFill>
  );
};
