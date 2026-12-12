import React from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { BeamWipe, cl, Cue, ease, Grade, GREEN, Head, pr, Sub } from "./Type";
import { LogoSting } from "./LogoSting";

/** Audios 7 showreel — "One day, one rig". 24 s @ 30 fps = 720 frames.
 *  A single show day at Plot No 7 told as one craft story, cut on the beat (120 BPM,
 *  15 frames/beat). Footage is the client's own One-Night film; transitions come from
 *  the craft (truss-line wipe, LED-pixel dissolve, light-beam sweep). Pure function of
 *  time -> frame-exact, deterministic. */
export const A7_FPS = 30;
export const A7_FRAMES = 720;
const STING_START = 19.0;

/** A footage plate: beat-locked slow push + scale, a short cross-black at each end,
 *  so every clip reads as a deliberate cut, never a drift. */
const Plate: React.FC<{
  src: string;
  t: number;
  t0: number;
  t1: number;
  scaleFrom?: number;
  focusX?: number;
}> = ({ src, t, t0, t1, scaleFrom = 1.12, focusX = 50 }) => {
  const local = t - t0;
  const dur = t1 - t0;
  const inFade = pr(t, t0, t0 + 0.25);
  const outFade = 1 - pr(t, t1 - 0.25, t1);
  const scale = scaleFrom + ease(cl(local / dur)) * 0.1;
  return (
    <AbsoluteFill style={{ background: "#000", opacity: inFade * outFade }}>
      <AbsoluteFill
        style={{ transform: `scale(${scale})`, transformOrigin: `${focusX}% 50%` }}
      >
        <OffthreadVideo
          src={staticFile(src)}
          muted
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(10,11,9,0.15) 0%, rgba(10,11,9,0) 25%, rgba(10,11,9,0) 58%, rgba(10,11,9,0.6) 100%)",
        }}
      />
    </AbsoluteFill>
  );
};

/** A still flash used as proof punctuation on beats. */
const Flash: React.FC<{ src: string; t: number; at: number; hold?: number }> = ({
  src,
  t,
  at,
  hold = 0.2,
}) => {
  if (t < at || t >= at + hold) return null;
  const p = pr(t, at, at + hold);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${1.04 + p * 0.03})`,
          filter: "contrast(1.08) saturate(0.9)",
        }}
      />
      <AbsoluteFill style={{ background: GREEN, opacity: 0.1, mixBlendMode: "screen" }} />
    </AbsoluteFill>
  );
};

/** 0-2 s cold open: the stage drawn as truss lines at Plot No 7, 06:00. */
const ColdOpen: React.FC<{ t: number }> = ({ t }) => {
  const { width: W, height: H } = useVideoConfig();
  const blink = t > 0.5 ? Math.max(0, Math.sin(t * 16)) * Math.exp(-(t - 0.5) * 1.6) : 0;
  const draw = ease(pr(t, 0.6, 1.9));
  const cx = W / 2;
  const topY = H * 0.36;
  const botY = H * 0.64;
  const span = Math.min(W, H) * 0.56;
  const Lx = cx - span / 2;
  const Rx = cx + span / 2;
  const seg = (x1: number, y1: number, x2: number, y2: number, o: number, key: string) => {
    const p = cl((draw - o) / 0.25);
    return (
      <line
        key={key}
        x1={x1}
        y1={y1}
        x2={x1 + (x2 - x1) * ease(p)}
        y2={y1 + (y2 - y1) * ease(p)}
        stroke={GREEN}
        strokeWidth={2}
        opacity={0.85 * cl(p * 2)}
        strokeLinecap="round"
      />
    );
  };
  const braces: React.ReactNode[] = [];
  for (let i = 0; i < 8; i++) {
    const x1 = Lx + (span * i) / 8;
    const x2 = Lx + (span * (i + 1)) / 8;
    braces.push(seg(x1, topY, x2, botY, 0.3 + i * 0.05, `a${i}`));
    braces.push(seg(x1, botY, x2, topY, 0.35 + i * 0.05, `b${i}`));
  }
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <div
        style={{
          position: "absolute",
          top: "24%",
          left: "50%",
          width: 10,
          height: 10,
          borderRadius: 10,
          transform: "translateX(-50%)",
          background: GREEN,
          opacity: blink,
          boxShadow: `0 0 ${W * 0.06}px ${W * 0.02}px rgba(135,190,69,${blink * 0.7})`,
        }}
      />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {seg(Lx, topY, Rx, topY, 0.0, "top")}
        {seg(Lx, botY, Rx, botY, 0.1, "bot")}
        {seg(Lx, topY, Lx, botY, 0.0, "l")}
        {seg(Rx, topY, Rx, botY, 0.05, "r")}
        {braces}
      </svg>
      <Cue t={t} t0={0.5} t1={2.0} text="06:00 · PLOT NO 7, MOULA ALI" />
    </AbsoluteFill>
  );
};

const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const beats = [6, 8, 14, 16, 19];
  const impact = beats.reduce(
    (a, b) => Math.max(a, Math.max(0, 1 - Math.abs(t - b) / 0.18)),
    0,
  );

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {t < 2.1 && <ColdOpen t={t} />}

      {t >= 1.9 && t < 5.1 && (
        <>
          <Plate src="audios7/day/workshop-1920.mp4" t={t} t0={2.0} t1={5.0} focusX={55} />
          <Flash src="audios7/day/stills/welding.webp" t={t} at={3.0} hold={0.16} />
          <Flash src="audios7/day/stills/workshop-saw.webp" t={t} at={4.0} hold={0.16} />
          <Cue t={t} t0={2.1} t1={5.0} text="WORKSHOP · FABRICATION" />
          <Head t={t} t0={2.3} t1={5.0} text="Built in our own workshop" accent="workshop" />
          <Sub t={t} t0={2.6} t1={5.0} text="Woodwork · Welding · Printing · 2,500 SQ YD" />
        </>
      )}

      {t >= 4.9 && t < 8.1 && (
        <>
          <Plate src="audios7/day/trucks-1920.mp4" t={t} t0={5.0} t1={8.0} focusX={45} />
          <Flash src="audios7/day/stills/truck-loading.webp" t={t} at={6.0} hold={0.16} />
          <Flash src="audios7/day/stills/carrying-panel.webp" t={t} at={7.0} hold={0.14} />
          <Cue t={t} t0={5.1} t1={8.0} text="LOAD-IN · OUR OWN TRUCKS" />
          <Head t={t} t0={5.3} t1={8.0} text="On our own trucks" accent="own" />
          <Sub t={t} t0={5.6} t1={8.0} text="80+ CREW · OWN TRANSPORT" />
        </>
      )}

      {t >= 7.9 && t < 11.6 && (
        <>
          <Plate src="audios7/day/rigging-1920.mp4" t={t} t0={8.0} t1={11.5} focusX={50} />
          <Flash src="audios7/day/stills/rigging-truss.webp" t={t} at={9.3} hold={0.16} />
          <Flash src="audios7/day/stills/moving-lights.webp" t={t} at={10.5} hold={0.16} />
          <Cue t={t} t0={8.1} t1={11.5} text="RIG · TRUSS · FOCUS" />
          <Head t={t} t0={8.3} t1={11.5} text="A thousand fixtures, owned" accent="owned" />
          <Sub t={t} t0={8.6} t1={11.5} text="1,000+ FIXTURES · DESIGN + PROGRAMMING" />
        </>
      )}

      {t >= 11.4 && t < 14.1 && (
        <>
          <Plate src="audios7/day/stage-1920.mp4" t={t} t0={11.5} t1={14.0} focusX={50} scaleFrom={1.08} />
          <Flash src="audios7/day/stills/stage-lit.webp" t={t} at={12.6} hold={0.18} />
          <Cue t={t} t0={11.6} t1={14.0} text="LINE CHECK… STANDBY" />
          <Head t={t} t0={11.8} t1={14.0} text="Line check. Standby." accent="standby." />
        </>
      )}

      {t >= 13.9 && t < 16.1 && (
        <>
          <Flash src="audios7/day/stills/empty-hall.webp" t={t} at={14.0} hold={0.9} />
          <Plate src="audios7/day/house-1920.mp4" t={t} t0={14.9} t1={16.0} focusX={50} scaleFrom={1.1} />
          <Cue t={t} t0={14.1} t1={16.0} text="20:00 · DOORS" />
          <Head t={t} t0={14.3} t1={16.0} text="Doors" accent="doors" />
        </>
      )}

      {t >= 15.9 && t < 19.1 && (
        <>
          <Plate src="audios7/day/house-1920.mp4" t={t} t0={16.0} t1={19.0} focusX={50} scaleFrom={1.14} />
          <Flash src="audios7/day/stills/full-house.webp" t={t} at={17.0} hold={0.16} />
          <Flash src="audios7/day/stills/stage-lit.webp" t={t} at={18.0} hold={0.14} />
          <Cue t={t} t0={16.1} t1={19.0} text="SHOWTIME · FULL HOUSE" />
          <Head t={t} t0={16.3} t1={19.0} text="Why settle for less?" accent="less?" />
          <Sub t={t} t0={16.6} t1={19.0} text="SOUND · LIGHT · AV · PRODUCTION" />
        </>
      )}

      <BeamWipe t={t} t0={4.85} dur={0.3} />
      <BeamWipe t={t} t0={7.85} dur={0.3} />
      <BeamWipe t={t} t0={11.4} dur={0.3} />
      <BeamWipe t={t} t0={15.85} dur={0.3} />
      <BeamWipe t={t} t0={18.85} dur={0.35} />

      {t >= STING_START && <LogoSting t={t - STING_START} dur={24 - STING_START} />}

      {t < STING_START && <Grade impact={impact} />}
    </AbsoluteFill>
  );
};

export const Audios7Showreel: React.FC<{ muted?: boolean }> = ({ muted }) => {
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={A7_FRAMES}>
        <Main />
      </Sequence>
      {!muted && <Audio src={staticFile("audios7/day/showreel_score.wav")} />}
    </AbsoluteFill>
  );
};
