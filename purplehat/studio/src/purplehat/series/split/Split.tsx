import React from "react";
import { AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Lockup, LK, Petals } from "../Lockup";

/** Film 5 — Annual day, behind the scenes (Corporate events). Two Blender plates of the same hall, the same seconds:
 *  WHAT THEY SEE (front) and WHAT WE RUN (behind the wall). A cue HUD on the divider fires on each GO.
 *  Problem → five cues → outcome → its own ending (the GO light becomes the mark). 37.5 s + 8 s at 60 fps. */
export const SPLIT_FPS = 60;
const MAIN = 37.5;
const END = 8;
export const SPLIT_FRAMES = Math.round((MAIN + END) * SPLIT_FPS);
const AV = '"Avenir Next", Avenir, sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';
const CUES: [number, string][] = [[5, "HOUSE TO HALF"], [9, "OPENING FILM"], [16, "CEO WALK-ON"], [24, "AWARDS · CONFETTI"], [30, "APPLAUSE · HOUSE UP"]];
const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const smooth = (x: number) => x * x * (3 - 2 * x);
const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));

const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const f = portrait ? "portrait" : "landscape";
  const half: React.CSSProperties = portrait ? { position: "absolute", left: 0, width: W, height: H / 2 } : { position: "absolute", top: 0, width: W / 2, height: H };
  const ci = CUES.filter(([c]) => t >= c).length - 1;
  const go = ci >= 0 && t - CUES[ci][0] < 1.5;
  const standby = !go && CUES.some(([c]) => c - t > 0 && c - t < 1.4);
  const lamp = go ? "#2bdc6a" : standby || ci < 0 ? "#ff3b30" : "#3a3440";
  const label = (s: string, a: number, style: React.CSSProperties) => (
    <div style={{ position: "absolute", fontFamily: MONO, fontSize: portrait ? 20 : 18, letterSpacing: 4, color: "#fff", opacity: a, textShadow: "0 1px 10px rgba(0,0,0,0.6)", ...style }}>{s}</div>
  );
  const L = (s: string, t0: number, t1: number, size: number, color = "#fff", w = 700) => {
    const a = expoOut(pr(t, t0, t0 + 0.6)) * (1 - pr(t, t1, t1 + 0.4));
    if (a <= 0) return null;
    return <div style={{ fontFamily: AV, fontWeight: w, fontSize: size, letterSpacing: -size * 0.03, lineHeight: 1.05, color, opacity: a, transform: `translateY(${(1 - a) * 18}px)`, textShadow: "0 2px 18px rgba(0,0,0,0.5)" }}>{s}</div>;
  };
  const big = portrait ? 62 : 58;
  const lab = expoOut(pr(t, 0.3, 1.0));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <div style={{ ...half, ...(portrait ? { top: 0 } : { left: W / 2 }) }}>
        <OffthreadVideo src={staticFile(`series/film5_${f}_front.mp4`)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>
      <div style={{ ...half, ...(portrait ? { top: H / 2 } : { left: 0 }) }}>
        <OffthreadVideo src={staticFile(`series/film5_${f}_back.mp4`)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </div>
      {/* divider */}
      <div style={portrait ? { position: "absolute", left: 0, right: 0, top: H / 2 - 1, height: 2, background: "rgba(255,255,255,0.85)" } : { position: "absolute", top: 0, bottom: 0, left: W / 2 - 1, width: 2, background: "rgba(255,255,255,0.85)" }} />
      {portrait ? (
        <>
          {label("WHAT THEY SEE", lab, { left: 48, top: 48 })}
          {label("WHAT WE RUN", lab, { left: 48, top: H / 2 + 40 })}
        </>
      ) : (
        <>
          {label("WHAT WE RUN", lab, { left: 56, top: 52 })}
          {label("WHAT THEY SEE", lab, { left: W / 2 + 56, top: 52 })}
        </>
      )}
      {/* the cue HUD on the divider */}
      <div style={{ position: "absolute", left: W / 2, top: H / 2, transform: "translate(-50%,-50%)", display: "flex", alignItems: "center", gap: 14, background: "rgba(10,8,14,0.82)", border: "1px solid rgba(255,255,255,0.25)", borderRadius: 999, padding: portrait ? "14px 26px" : "12px 24px", fontFamily: MONO, fontSize: portrait ? 22 : 19, letterSpacing: 3, color: "#fff", whiteSpace: "nowrap" }}>
        <div style={{ width: 18, height: 18, borderRadius: 18, background: lamp, boxShadow: `0 0 18px ${lamp}` }} />
        <span>{ci < 0 ? "PRESHOW · STANDBY" : `CUE ${ci + 1} · ${CUES[ci][1]}`}</span>
        <span style={{ opacity: 0.7 }}>{go ? "GO" : standby ? "STANDBY" : ""}</span>
      </div>
      {/* copy */}
      <div style={{ position: "absolute", left: portrait ? 48 : 56, bottom: portrait ? H / 2 + 120 : 110, maxWidth: portrait ? W - 96 : W / 2 - 100 }}>
        {L("The audience sees one night.", 0.6, 4.6, big)}
        {L("They'll remember the night.", 31.0, 37.2, big)}
      </div>
      <div style={{ position: "absolute", left: portrait ? 48 : W / 2 + 56, bottom: portrait ? 110 : 110, maxWidth: portrait ? W - 96 : W / 2 - 100 }}>
        {L("We run a hundred cues.", 1.4, 4.6, big, LK.lilac)}
        {L("We remember every cue.", 31.8, 37.2, big, LK.lilac)}
      </div>
    </AbsoluteFill>
  );
};

/** film 5's own ending: the GO light grows to the centre, turns violet and opens into the mark */
const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const fs = H > W ? W * 0.105 : W * 0.06;
  const g = smooth(pr(t, 0, 0.9));
  const toViolet = smooth(pr(t, 0.6, 1.3));
  const open = smooth(pr(t, 1.2, 2.0));
  const col = toViolet < 1 ? `rgb(${Math.round(43 + (90 - 43) * toViolet)},${Math.round(220 + (45 - 220) * toViolet)},${Math.round(106 + (230 - 106) * toViolet)})` : LK.violet;
  const d = fs * 2.0;
  const mark =
    open < 1 ? (
      <div style={{ position: "relative", width: d, height: d, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ position: "absolute", width: d * (0.15 + 0.85 * g), height: d * (0.15 + 0.85 * g), borderRadius: d, background: col, boxShadow: `0 0 ${40 * (1 - toViolet)}px ${col}`, opacity: 1 - open }} />
        <div style={{ position: "absolute", opacity: open, transform: `scale(${0.8 + 0.2 * open})` }}>
          <Petals size={d} color={LK.violet} accent={LK.lilac} />
        </div>
      </div>
    ) : (
      <Petals size={d} color={LK.violet} accent={LK.lilac} />
    );
  return (
    <AbsoluteFill style={{ background: LK.paper }}>
      <AbsoluteFill style={{ background: "#0b0910", opacity: 1 - smooth(pr(t, 0.8, 1.6)) }} />
      <Lockup p={pr(t, 1.6, 4.8)} W={W} H={H} tagline="CORPORATE EVENTS" mark={mark} />
    </AbsoluteFill>
  );
};

export const Split: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={Math.round(MAIN * fps)}>
        <Main />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/split_score.wav")} />}
    </AbsoluteFill>
  );
};
