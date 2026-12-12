import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { fitText } from "@remotion/layout-utils";
import { F } from "../t8/fonts";
import { C, cl, inCubic, kick, lerp, outExpo, pr, rng } from "../t8/theme";

/** Section 8 — the R4 system: one real photo per beat-bar, duotoned into the violet world, an orbit ring around it,
 *  a pixel sparkle on the accent, and an editorial lockup typing on beside it. 4 scenes × 1.5 s = 6 s. */
const SCENES = [
  { photo: "p09", connector: "MBSE Summit 2025 —", key: "THE STAGE" },
  { photo: "p03", connector: "ANMPICON 2025 —", key: "SIGNAGE" },
  { photo: "p14", connector: "OPAI 2025 —", key: "REGISTRATION" },
  { photo: "p04", connector: "for every delegate,", key: "BADGES" },
];
const LEN = 1.5;

/** violet duotone: lavender highlights, ink-violet shadows */
const Duo: React.FC<{ src: string; w: number; h: number; push: number }> = ({ src, w, h, push }) => (
  <div style={{ width: w, height: h, position: "relative", overflow: "hidden", borderRadius: 18, background: "#e9e4ff", isolation: "isolate" }}>
    <Img src={staticFile(`reel/photos/${src}.jpg`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) contrast(1.15) brightness(1.05)", mixBlendMode: "multiply", transform: `scale(${push})` }} />
    <div style={{ position: "absolute", inset: 0, background: "#3a22b8", mixBlendMode: "lighten" }} />
  </div>
);

const Orbit: React.FC<{ w: number; h: number; t: number; seed: number }> = ({ w, h, t, seed }) => {
  const rx = w * 0.68;
  const ry = h * 0.26;
  const draw = outExpo(pr(t, 0.05, 0.6));
  const ang = (a: number) => [rx * Math.cos(a), ry * Math.sin(a)];
  const a1 = t * 1.6 + seed;
  const a2 = t * 1.6 + seed + Math.PI * 0.9;
  const [x1, y1] = ang(a1);
  const [x2, y2] = ang(a2);
  return (
    <svg width={rx * 2 + 40} height={ry * 2 + 40} viewBox={`${-rx - 20} ${-ry - 20} ${rx * 2 + 40} ${ry * 2 + 40}`} style={{ position: "absolute", left: "50%", top: "50%", transform: `translate(-50%,-50%) rotate(${-8 + seed * 3}deg)`, overflow: "visible" }}>
      <ellipse rx={rx} ry={ry} fill="none" stroke="#fff" strokeOpacity={0.85} strokeWidth={2} strokeDasharray="10 9" strokeDashoffset={-t * 40} style={{ clipPath: `inset(0 ${(1 - draw) * 100}% 0 0)` }} />
      {draw > 0.5 && <circle cx={x1} cy={y1} r={9} fill={C.purple} opacity={Math.sin(a1) > 0 ? 1 : 0} />}
      {draw > 0.5 && <circle cx={x2} cy={y2} r={6} fill={C.cream} opacity={Math.sin(a2) > 0 ? 1 : 0} />}
    </svg>
  );
};

/** the back half of the orbit passes behind the photo; the front-half dots are drawn in Orbit (sin>0) */
const OrbitBack: React.FC<{ w: number; h: number; t: number; seed: number }> = ({ w, h, t, seed }) => {
  const rx = w * 0.68;
  const ry = h * 0.26;
  const a1 = t * 1.6 + seed;
  const a2 = a1 + Math.PI * 0.9;
  return (
    <svg width={rx * 2 + 40} height={ry * 2 + 40} viewBox={`${-rx - 20} ${-ry - 20} ${rx * 2 + 40} ${ry * 2 + 40}`} style={{ position: "absolute", left: "50%", top: "50%", transform: `translate(-50%,-50%) rotate(${-8 + seed * 3}deg)`, overflow: "visible" }}>
      {Math.sin(a1) <= 0 && <circle cx={rx * Math.cos(a1)} cy={ry * Math.sin(a1)} r={7} fill={C.purple} opacity={0.7} />}
      {Math.sin(a2) <= 0 && <circle cx={rx * Math.cos(a2)} cy={ry * Math.sin(a2)} r={5} fill={C.cream} opacity={0.7} />}
    </svg>
  );
};

/** digital glitter: a patch of small white squares flickering for a few frames */
const Sparkle: React.FC<{ w: number; h: number; t: number; seed: number }> = ({ w, h, t, seed }) => {
  if (t < 0.55 || t > 0.66) return null;
  const r = rng(seed * 100 + Math.floor(t * 60));
  const cells = [];
  const cx = w * (0.25 + 0.5 * rng(seed)());
  const cy = h * 0.35;
  for (let i = 0; i < 46; i++) {
    const gx = Math.round((r() - 0.5) * 14);
    const gy = Math.round((r() - 0.5) * 9);
    if (r() < 0.45) continue;
    cells.push(<div key={i} style={{ position: "absolute", left: cx + gx * 16, top: cy + gy * 16, width: 10, height: 10, background: "#fff" }} />);
  }
  return <div style={{ position: "absolute", inset: 0 }}>{cells}</div>;
};

const Typed: React.FC<{ text: string; t: number; at: number; style: React.CSSProperties }> = ({ text, t, at, style }) => {
  const n = Math.max(0, Math.min(text.length, Math.floor((t - at) * 30)));
  return <div style={style}>{text.slice(0, n)}</div>;
};

export const OnGround: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const i = Math.min(SCENES.length - 1, Math.floor(t / LEN));
  const lt = t - i * LEN;
  const s = SCENES[i];
  // photo card size and position
  const pw = portrait ? W * 0.82 : W * 0.4;
  const ph = pw * 0.68;
  const pcx = portrait ? W / 2 : W * 0.66;
  const pcy = portrait ? H * 0.56 : H * 0.52;
  // in: scale out of blur; through: slow push; out: type clears, then the photo drops back into blur
  const inn = outExpo(pr(lt, 0, 0.2));
  const out = inCubic(pr(lt, LEN - 0.14, LEN));
  const scale = lerp(0.55, 1, inn) * lerp(1, 1.05, lt / LEN) * lerp(1, 0.7, out);
  const blur = (1 - inn) * 24 + out * 18;
  const op = cl(inn * 1.5) * (1 - out);
  const keyFs = Math.min(portrait ? 150 : 120, fitText({ text: s.key, withinWidth: portrait ? W - 140 : W * 0.34, fontFamily: F.num, fontWeight: "900" }).fontSize);
  const clear = lt > LEN - 0.2;
  const bob = Math.sin(t * 1.7) * 6;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(70% 60% at 50% ${portrait ? 56 : 52}%, #e4e0fc 0%, #b6a8f6 38%, #6a4fe6 78%, #4a33c9 100%)`, overflow: "hidden" }}>
      {/* the photo, its contact shadow, the orbit */}
      <div style={{ position: "absolute", left: pcx, top: pcy + bob, transform: `translate(-50%,-50%) scale(${scale})`, filter: `blur(${blur}px)`, opacity: op }}>
        <div style={{ position: "relative", width: pw, height: ph }}>
          <OrbitBack w={pw} h={ph} t={lt} seed={i} />
          <div style={{ position: "absolute", left: "8%", right: "8%", bottom: -ph * 0.1, height: ph * 0.12, borderRadius: "50%", background: "rgba(42,24,110,0.45)", filter: "blur(22px)" }} />
          <Duo src={s.photo} w={pw} h={ph} push={lerp(1.04, 1.12, lt / LEN)} />
          <Sparkle w={pw} h={ph} t={lt} seed={i + 1} />
          <Orbit w={pw} h={ph} t={lt} seed={i} />
        </div>
      </div>
      {/* the editorial lockup: tiny italic connector, then the keyword typing on */}
      {!clear && (
        <div style={{ position: "absolute", left: portrait ? 70 : 110, top: portrait ? H * 0.17 : H * 0.34, maxWidth: portrait ? W - 140 : W * 0.4 }}>
          <Typed text={s.connector} t={lt} at={0.08} style={{ fontFamily: F.serif, fontStyle: "italic", fontSize: portrait ? 52 : 46, color: C.ink2, lineHeight: 1 }} />
          <Typed text={s.key} t={lt} at={0.22} style={{ fontFamily: F.num, fontWeight: 900, fontSize: keyFs, lineHeight: 1.02, color: "#2b2466", letterSpacing: -keyFs * 0.02, marginTop: 10 }} />
        </div>
      )}
      {/* pulse rings on the downbeat of each scene */}
      {[0, 1].map((k) => {
        const p = pr(lt, 0.5 + k * 0.08, 1.1 + k * 0.08);
        if (p <= 0 || p >= 1) return null;
        return <div key={k} style={{ position: "absolute", left: pcx, top: pcy, width: pw * (0.6 + p * 0.9), height: pw * (0.6 + p * 0.9), transform: "translate(-50%,-50%)", borderRadius: "50%", border: "2px solid rgba(255,255,255,0.7)", opacity: (1 - p) * 0.8 }} />;
      })}
      {/* grain + vignette, as in R4 */}
      <AbsoluteFill style={{ background: "radial-gradient(90% 80% at 50% 50%, rgba(0,0,0,0) 55%, rgba(20,8,60,0.45) 100%)" }} />
      <AbsoluteFill style={{ justifyContent: "flex-end", padding: portrait ? "0 60px 110px" : "0 80px 60px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: F.mono, fontSize: 20, letterSpacing: 4, color: C.cream, opacity: 0.75 }}>
          <span>EVENTS · ON THE GROUND</span>
          <span>{`0${i + 1}/0${SCENES.length}`}</span>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: C.white, opacity: kick(t, i * LEN, 40) * 0.25 }} />
    </AbsoluteFill>
  );
};
