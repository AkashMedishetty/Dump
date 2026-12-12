import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { F } from "../t8/fonts";
import { S8 } from "../t8/S8";
import { S7 } from "../t8/S7";
import { S6 } from "../t8/S6";
import { S5 } from "../t8/S5";
import { S4 } from "../t8/S4";
import { S3 } from "../t8/S3";
import { S2 } from "../t8/S2";
import { S1 } from "../t8/S10";
import { BEAT, C, cl, kick, lerp, outExpo, pr } from "../t8/theme";

/** Section 3 — motion range: eight 1.5 s samples, one technique each, counting 8 → 1 on the beat.
 *  The samples are 1080×1920 worlds (128 BPM); here they are time-scaled so their beats land on ours (120 BPM). */
const SAMPLES: { C: React.FC<{ t: number }>; tech: string; off: number }[] = [
  { C: S8, tech: "LINE · THE DOT DRAWS", off: 0.15 },
  { C: S7, tech: "VOXEL · LED CABINETS", off: 0.3 },
  { C: S6, tech: "PRINT · LANYARD + QR", off: 0.35 },
  { C: S5, tech: "DATA · SEATS SELL OUT", off: 0.35 },
  { C: S4, tech: "LIGHT · BEAMS IN HAZE", off: 0.35 },
  { C: S3, tech: "CROWD · RISO PEOPLE", off: 0.35 },
  { C: S2, tech: "SATIN · RIBBON + CONFETTI", off: 0.3 },
  { C: S1, tech: "CODE · DOT TO CURSOR", off: 0.3 },
];
const LEN = 1.5;
const RB = 0.5; // our beat
const sceneT = (lt: number, off: number) => off + lt * (BEAT / RB); // one of our beats = one of theirs

/** one 1080×1920 sample scaled into a plate */
const Plate: React.FC<{ idx: number; lt: number; h: number; dim?: number }> = ({ idx, lt, h, dim = 0 }) => {
  const s = SAMPLES[idx];
  const k = h / 1920;
  const Scene = s.C;
  return (
    <div style={{ width: 1080 * k, height: h, overflow: "hidden", position: "relative", borderRadius: 10, boxShadow: "0 40px 80px rgba(0,0,0,0.45), 0 0 0 1px rgba(215,207,255,0.18)" }}>
      <div style={{ width: 1080, height: 1920, transform: `scale(${k})`, transformOrigin: "0 0", position: "absolute" }}>
        <Scene t={sceneT(Math.max(0, lt), s.off)} />
      </div>
      {dim > 0 && <div style={{ position: "absolute", inset: 0, background: C.ink, opacity: dim }} />}
    </div>
  );
};

export const MotionRange: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const i = Math.min(SAMPLES.length - 1, Math.floor(t / LEN));
  const lt = t - i * LEN;
  const hit = kick(t, i * LEN, 26);
  const label = (
    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", fontFamily: F.mono, letterSpacing: 4, color: portrait ? C.ink : C.cream }}>
      <div>
        <div style={{ fontSize: 20, opacity: 0.6 }}>MOTION RANGE</div>
        <div style={{ fontSize: 26, fontWeight: 700, marginTop: 6, color: C.purple, transform: `translateY(${(1 - outExpo(cl(lt / 0.2))) * 16}px)` }}>{SAMPLES[i].tech}</div>
      </div>
      <div style={{ display: "flex", gap: 8 }}>
        {SAMPLES.map((_, k) => (
          <div key={k} style={{ width: 22, height: 4, background: k <= i ? C.purple : portrait ? "rgba(23,17,43,0.2)" : "rgba(246,244,239,0.25)" }} />
        ))}
      </div>
    </div>
  );
  if (portrait) {
    // full-frame worlds, hard cuts on the bar; a punch on each cut
    const Scene = SAMPLES[i].C;
    return (
      <AbsoluteFill style={{ background: C.ink }}>
        <AbsoluteFill style={{ transform: `scale(${1 + 0.04 * hit})` }}>
          <Scene t={sceneT(lt, SAMPLES[i].off)} />
        </AbsoluteFill>
        <AbsoluteFill style={{ justifyContent: "flex-end", padding: "0 60px 110px" }}>
          <div style={{ background: "rgba(246,244,239,0.92)", padding: "16px 20px" }}>{label}</div>
        </AbsoluteFill>
        <AbsoluteFill style={{ background: C.white, opacity: hit * 0.3 }} />
      </AbsoluteFill>
    );
  }
  // landscape: a filmstrip of plates; the strip slides one plate per bar, all plates keep playing
  const ph = H * 0.8;
  const pw = ph * (1080 / 1920);
  const gap = 60;
  const slide = i - 1 + outExpo(pr(lt, 0, 0.35)); // position of the strip, in plates
  return (
    <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
      {SAMPLES.map((_, k) => {
        const d = k - slide; // 0 = centre
        if (Math.abs(d) > 2.2) return null;
        const x = W / 2 + d * (pw + gap) - pw / 2;
        const sc = lerp(1, 0.86, cl(Math.abs(d)));
        return (
          <div key={k} style={{ position: "absolute", left: x, top: H * 0.07, transform: `scale(${sc})`, transformOrigin: "50% 50%" }}>
            <Plate idx={k} lt={t - k * LEN} h={ph} dim={cl(Math.abs(d)) * 0.55} />
          </div>
        );
      })}
      <AbsoluteFill style={{ justifyContent: "flex-end", padding: "0 80px 44px" }}>{label}</AbsoluteFill>
      <AbsoluteFill style={{ background: C.white, opacity: hit * 0.12 }} />
    </AbsoluteFill>
  );
};
