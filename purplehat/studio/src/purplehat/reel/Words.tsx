import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { fitText } from "@remotion/layout-utils";
import { F } from "../t8/fonts";
import { C, cl, kick, lerp, outBack, outExpo, pr, rng } from "../t8/theme";

/** Section 2 — four words, one per beat, each one doing what it says. 2 s at 120 BPM. */
const B = 0.5;

const useFit = (text: string, frac: number, family: string, weight: string) => {
  const { width: W, height: H } = useVideoConfig();
  const within = (H > W ? W : W * 0.82) * frac;
  return Math.min(fitText({ text, withinWidth: within, fontFamily: family, fontWeight: weight }).fontSize, H * 0.32);
};

const Dot: React.FC<{ size: number; t: number; color?: string }> = ({ size, t, color = C.purple }) => {
  const s = outBack(pr(t, 0.12, 0.3), 2.2);
  return <span style={{ display: "inline-block", width: size, height: size, borderRadius: size, background: color, marginLeft: size * 0.18, transform: `scale(${s})` }} />;
};

/** EVENTS — a follow-spot finds the word on a dark stage; the floor catches its reflection. */
const Events: React.FC<{ t: number }> = ({ t }) => {
  const { width: W, height: H } = useVideoConfig();
  const fs = useFit("EVENTS", 0.86, F.num, "900");
  const sx = lerp(-0.2, 0.5, outExpo(pr(t, 0, 0.3))) * W; // spot sweeps in and lands slightly right of centre
  const spot = `radial-gradient(${fs * 3.4}px ${fs * 1.9}px at ${sx}px 50%, rgba(255,255,255,1) 0%, rgba(255,255,255,0.95) 45%, rgba(255,255,255,0.06) 80%)`;
  return (
    <AbsoluteFill style={{ background: "#0d0919" }}>
      {/* the cone through haze */}
      <AbsoluteFill style={{ background: `conic-gradient(from ${180 - 12}deg at ${sx}px -10%, rgba(255,236,214,0) 0deg, rgba(255,236,214,0.16) 10deg, rgba(255,236,214,0.16) 14deg, rgba(255,236,214,0) 24deg)` }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: F.num, fontWeight: 900, fontSize: fs, lineHeight: 1, letterSpacing: -fs * 0.02, color: "#fff7ec", WebkitMaskImage: spot, maskImage: spot, display: "flex", alignItems: "baseline" }}>
          EVENTS<Dot size={fs * 0.2} t={t} />
        </div>
        {/* floor reflection */}
        <div style={{ position: "absolute", top: H / 2 + fs * 0.52, fontFamily: F.num, fontWeight: 900, fontSize: fs, lineHeight: 1, letterSpacing: -fs * 0.02, color: "#fff7ec", transform: "scaleY(-1)", opacity: 0.07 * outExpo(pr(t, 0.1, 0.4)), filter: "blur(5px)", WebkitMaskImage: "linear-gradient(to top, #000, transparent 60%)", maskImage: "linear-gradient(to top, #000, transparent 60%)" }}>EVENTS</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** MOTION — the word arrives at speed and leaves its own trail. */
const Motion: React.FC<{ t: number }> = ({ t }) => {
  const { width: W } = useVideoConfig();
  const fs = useFit("MOTION", 0.86, F.num, "900");
  const pos = (tt: number) => lerp(W * 1.1, 0, outExpo(pr(tt, 0, 0.28))) + lerp(0, -W * 0.06, pr(tt, 0.28, 0.5));
  const x = pos(t);
  const v = Math.abs(pos(t) - pos(t - 1 / 60));
  const skew = -Math.min(18, v * 0.12);
  const echoes = [6, 5, 4, 3, 2, 1];
  return (
    <AbsoluteFill style={{ background: C.purple, alignItems: "center", justifyContent: "center" }}>
      {echoes.map((e) => (
        <div key={e} style={{ position: "absolute", fontFamily: F.num, fontWeight: 900, fontSize: fs, lineHeight: 1, letterSpacing: -fs * 0.02, color: C.lavender, opacity: 0.11 * (7 - e), transform: `translateX(${pos(t - e * 0.022)}px) skewX(${skew}deg)` }}>MOTION</div>
      ))}
      <div style={{ fontFamily: F.num, fontWeight: 900, fontSize: fs, lineHeight: 1, letterSpacing: -fs * 0.02, color: C.cream, transform: `translateX(${x}px) skewX(${skew}deg)`, display: "flex", alignItems: "baseline" }}>
        MOTION<Dot size={fs * 0.2} t={t} color={C.ink} />
      </div>
    </AbsoluteFill>
  );
};

/** CONTENT — the letters are windows onto the content itself. */
const Content: React.FC<{ t: number }> = ({ t }) => {
  const { fps, width: W, height: H } = useVideoConfig();
  const portrait = H > W;
  const fs = useFit("CONTENT", 0.9, F.num, "900");
  const clip = t < 0.25 ? (portrait ? "Orations-Portrait" : "Orations-Landscape") : "reveal-wall";
  const scale = lerp(1.25, 1, outExpo(pr(t, 0, 0.4)));
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <AbsoluteFill style={{ transform: `scale(${scale})` }}>
        <OffthreadVideo src={staticFile(`reel/content/${clip}.mp4`)} muted startFrom={Math.round(fps * 2)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "saturate(1.3) brightness(1.25)" }} />
      </AbsoluteFill>
      {/* white type on ink, multiplied: the footage shows only through the letters */}
      <AbsoluteFill style={{ background: "#000", mixBlendMode: "multiply", alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: F.num, fontWeight: 900, fontSize: fs, lineHeight: 1, letterSpacing: -fs * 0.02, color: "#fff", transform: `scale(${lerp(0.94, 1, outExpo(pr(t, 0, 0.3)))})` }}>CONTENT</div>
      </AbsoluteFill>
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: F.num, fontWeight: 900, fontSize: fs, lineHeight: 1, letterSpacing: -fs * 0.02, color: "transparent", display: "flex", alignItems: "baseline", WebkitTextStroke: `1.5px rgba(215,207,255,0.35)` }}>
          CONTENT<Dot size={fs * 0.2} t={t} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** CODE — characters resolve out of noise behind a caret, in mono. */
const Code: React.FC<{ t: number }> = ({ t }) => {
  const fs = useFit("<CODE/>_", 0.8, F.mono, "800");
  const word = "CODE";
  const glyphs = "{}[]<>/=;:$#01ABCDEFX*&";
  const r = rng(Math.floor(t * 30));
  const chars = word.split("").map((ch, i) => {
    const lock = 0.06 + i * 0.05;
    return t > lock ? ch : glyphs[Math.floor(r() * glyphs.length)];
  });
  const caret = Math.floor(t * 8) % 2 === 0;
  const open = outExpo(pr(t, 0, 0.18));
  return (
    <AbsoluteFill style={{ background: C.cream, alignItems: "center", justifyContent: "center" }}>
      <div style={{ fontFamily: F.mono, fontWeight: 800, fontSize: fs, lineHeight: 1, color: C.ink, display: "flex", alignItems: "center", whiteSpace: "pre" }}>
        <span style={{ color: C.purple, transform: `translateX(${(1 - open) * fs * 0.6}px)`, display: "inline-block" }}>{"<"}</span>
        {chars.join("")}
        <span style={{ color: C.purple, transform: `translateX(${-(1 - open) * fs * 0.6}px)`, display: "inline-block" }}>{"/>"}</span>
        <span style={{ display: "inline-block", width: fs * 0.08, height: fs * 0.9, background: C.purple, marginLeft: fs * 0.08, opacity: caret ? 1 : 0 }} />
      </div>
    </AbsoluteFill>
  );
};

export const Words: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, height: H, width: W } = useVideoConfig();
  const t = frame / fps;
  const i = Math.min(3, Math.floor(t / B));
  const lt = t - i * B;
  const Scene = [Events, Motion, Content, Code][i];
  const flash = kick(t, i * B, 40);
  const portrait = H > W;
  return (
    <AbsoluteFill>
      <Scene t={lt} />
      <AbsoluteFill style={{ background: C.white, opacity: flash * 0.25, mixBlendMode: "screen" }} />
      {/* tiny HUD: what this studio is, counting the four disciplines */}
      <AbsoluteFill style={{ justifyContent: "flex-end", padding: portrait ? "0 60px 110px" : "0 80px 60px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: F.mono, fontSize: 20, letterSpacing: 4, color: i === 3 ? C.ink : C.cream, opacity: 0.6 }}>
          <span>PURPLEHAT · WHAT WE DO</span>
          <span>{`0${i + 1}/04`}</span>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: C.white, opacity: cl(1 - t / 0.05) }} />
    </AbsoluteFill>
  );
};
