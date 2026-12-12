import React, { useEffect, useState } from "react";
import { AbsoluteFill, OffthreadVideo, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { F, fontsReady } from "../t8/fonts";
import { C, cl, outExpo, pr } from "../t8/theme";
import { Words } from "./Words";
import { MotionRange } from "./MotionRange";
import { ContentCuts } from "./ContentCuts";
import { SiteWall } from "./SiteWall";
import { OnGround } from "./OnGround";
import { PhotoGrid } from "./PhotoGrid";
import { Outro } from "./Outro";

export const REEL_FPS = 60;
export const REEL_FRAMES = 52 * REEL_FPS;

/** film grain + a soft vignette over the Blender shots, so they sit in one grade */
const Grade: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(110% 85% at 50% 45%, rgba(0,0,0,0) 55%, rgba(10,4,24,0.42) 100%)" }} />
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.22 }}>
        <filter id={`g${frame % 8}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={frame % 8} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${frame % 8})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** a Blender shot with its caption: section in mono, one bold line, a tiny mono line (the R32 type) */
const Shot: React.FC<{ src: string; section: string; lines: { at: number; title: string; sub: string }[]; dark?: boolean }> = ({ src, section, lines }) => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const cur = [...lines].reverse().find((l) => t >= l.at) ?? null;
  const lt = cur ? t - cur.at : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      <Grade />
      {cur && (
        <AbsoluteFill style={{ justifyContent: "flex-end", padding: portrait ? "0 64px 120px" : "0 84px 70px" }}>
          <div style={{ fontFamily: F.mono, fontSize: 20, letterSpacing: 5, color: C.lavender, fontWeight: 700, opacity: cl(lt / 0.15) }}>{section}</div>
          <div style={{ overflow: "hidden", marginTop: 8 }}>
            <div style={{ fontFamily: F.num, fontWeight: 800, fontSize: portrait ? 58 : 52, color: C.cream, lineHeight: 1.05, transform: `translateY(${(1 - outExpo(pr(lt, 0, 0.35))) * 110}%)` }}>{cur.title}</div>
          </div>
          <div style={{ fontFamily: F.mono, fontSize: 18, letterSpacing: 3, color: C.cream, opacity: 0.65 * cl((lt - 0.15) / 0.2), marginTop: 10 }}>{cur.sub}</div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

const S = (sec: number) => Math.round(sec * REEL_FPS);

/** The PurpleHat showreel — 52 s at 120 BPM, one composition for both formats (sections read the frame size). */
export const Reel: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { width: W, height: H } = useVideoConfig();
  const f = H > W ? "portrait" : "landscape";
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    fontsReady().then(() => continueRender(handle));
  }, [handle]);
  const seq = (from: number, to: number, el: React.ReactNode) => (
    <Sequence from={S(from)} durationInFrames={S(to) - S(from)}>
      {el}
    </Sequence>
  );
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      {seq(0, 2, <Shot src={`reel/shots/hook_${f}.mp4`} section="" lines={[{ at: 1.3, title: "", sub: "PURPLEHAT EVENTS — SHOWREEL 2024–26" }]} />)}
      {seq(2, 4, <Words />)}
      {seq(4, 16, <MotionRange />)}
      {seq(16, 22, <Shot src={`reel/shots/hall_${f}.mp4`} section="CONTENT FOR EVENTS" lines={[{ at: 0.4, title: "Made for the big wall.", sub: "TGASICON 2026 · STAGE KIT · STANDBY · REVEAL · THEME" }]} />)}
      {seq(22, 26, <ContentCuts />)}
      {seq(26, 32, <Shot src={`reel/shots/desk_${f}.mp4`} section="WEBSITES" lines={[
        { at: 0.3, title: "Neurotrauma 2026", sub: "CONFERENCE WEBSITE · DESKTOP + MOBILE" },
        { at: 2.0, title: "TGASICON 2026", sub: "CONFERENCE WEBSITE · DESKTOP + MOBILE" },
        { at: 4.0, title: "OSSAPCON 2026", sub: "CONFERENCE WEBSITE · DESKTOP + MOBILE" },
      ]} />)}
      {seq(32, 38, <SiteWall />)}
      {seq(38, 44, <OnGround />)}
      {seq(44, 48, <PhotoGrid />)}
      {seq(48, 52, <Outro />)}
      {!muted && <Audio src={staticFile("reel_score.wav")} />}
    </AbsoluteFill>
  );
};
