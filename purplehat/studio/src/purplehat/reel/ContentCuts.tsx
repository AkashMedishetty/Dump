import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { F } from "../t8/fonts";
import { C, cl, kick, outExpo, pr } from "../t8/theme";

/** One clip per beat (0.5 s at 120 BPM). */
type Clip = { src: string; label: string; wide?: boolean };
const PORTRAIT: Clip[] = [
  { src: "Orations-Portrait", label: "ORATION FILM" },
  { src: "standby-wall", label: "LED WALL · STANDBY", wide: true },
  { src: "SaveDate-Portrait", label: "SAVE THE DATE" },
  { src: "content-speaker-grid-screen", label: "SPEAKER SCREEN", wide: true },
  { src: "LiveSurgery-Portrait", label: "LIVE SURGERY FILM" },
  { src: "dir-diptych-theme-wall", label: "LED WALL · THEME", wide: true },
  { src: "Celebrate-Portrait", label: "SOCIAL FILM" },
  { src: "custom-thanks-screen", label: "THANK-YOU SCREEN", wide: true },
];
const LANDSCAPE: Clip[] = PORTRAIT.map((c) => ({ ...c, src: c.src.replace("-Portrait", "-Landscape"), wide: c.wide }));

/** Section 5 — the content itself, cut on the beat: films full-frame, screens on a framed LED panel. 4 s. */
export const ContentCuts: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const clips = portrait ? PORTRAIT : LANDSCAPE;
  const per = 0.5; // one clip per beat
  const i = Math.min(clips.length - 1, Math.floor(t / per));
  const lt = t - i * per;
  const c = clips[i];
  const punch = 1 + 0.05 * kick(t, i * per, 8) + 0.03 * lt;
  const flash = kick(t, i * per, 30);
  const sw = portrait ? W * 0.9 : W * 0.78;
  // portrait crops the screens taller (4:3) so a 32:9 wall doesn't become a sliver
  const shh = portrait ? sw * 0.75 : (sw * 1080) / (c.src.endsWith("wall") ? 3840 : 1920);
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      {c.wide ? (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
          {/* a framed LED panel with the screen glowing onto the dark */}
          <div style={{ width: sw, height: shh, transform: `scale(${punch})`, boxShadow: `0 0 120px rgba(94,68,232,0.45), 0 0 0 10px #0b0818, 0 0 0 12px rgba(215,207,255,0.15)`, borderRadius: 4, overflow: "hidden" }}>
            <OffthreadVideo src={staticFile(`reel/content/${c.src}.mp4`)} muted startFrom={Math.round(fps * 1.2)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </div>
        </AbsoluteFill>
      ) : (
        <AbsoluteFill style={{ transform: `scale(${punch})` }}>
          <OffthreadVideo src={staticFile(`reel/content/${c.src}.mp4`)} muted startFrom={Math.round(fps * 1.0)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{ background: C.white, opacity: flash * 0.35 }} />
      <AbsoluteFill style={{ justifyContent: "flex-end", padding: portrait ? "0 60px 110px" : "0 80px 70px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
          <div>
            <div style={{ fontFamily: F.mono, fontSize: 22, letterSpacing: 5, color: C.lavender, fontWeight: 700 }}>CONTENT · TGASICON 2026</div>
            <div style={{ fontFamily: F.num, fontWeight: 800, fontSize: portrait ? 64 : 56, color: C.cream, marginTop: 8, transform: `translateY(${(1 - outExpo(cl(lt / 0.2))) * 30}px)` }}>{c.label}</div>
          </div>
          <div style={{ fontFamily: F.mono, fontSize: 22, color: C.cream, opacity: 0.6 }}>{`${String(i + 1).padStart(2, "0")}/${String(clips.length).padStart(2, "0")}`}</div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: C.ink, opacity: 1 - outExpo(pr(t, 0, 0.12)) }} />
    </AbsoluteFill>
  );
};
