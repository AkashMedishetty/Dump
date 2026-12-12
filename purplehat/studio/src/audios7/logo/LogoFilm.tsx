import React from "react";
import { AbsoluteFill, Audio, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

/**
 * The logo film: 3D plates (frames 0–254) with a lens pass driven by one impact envelope,
 * then a hard cut at frame 255 to the flat lock-up and tagline (frames 255–299).
 * Impact frames mirror render/logo/logo_score.py, so every visual hit lands with its sound.
 */
export const LOGO_FRAMES = 300;
export const CUT = 255;
const BRAND_GREEN = "#87BE45";
// Wordmark paths, copied byte-for-byte from site/src/flagship/brand/Logo.tsx (viewBox 0 0 203 100).
const WORDMARK_PATHS = [
  "M0 24 C0 10 5 2 11.5 2 C18 2 23 10 23 24 L23 98 L14 98 L14 26 L9 26 L9 98 L0 98 Z",
  "M29 2 L38 2 L38 80 C38 85 38.9 87 40.5 87 C42.1 87 43 85 43 80 L43 2 L52 2 L52 80 C52 91 47 98 40.5 98 C34 98 29 91 29 80 Z",
  "M58 2 L75 2 C79 2 81 4 81 10 L81 90 C81 96 79 98 75 98 L58 98 Z M67 11 L67 89 L71 89 C71.7 89 72 88 72 85 L72 15 C72 12 71.7 11 71 11 Z",
  "M87 2 L96 2 L96 98 L87 98 Z",
  "M114 2 C120.5 2 125 10 125 26 L125 74 C125 90 120.5 98 114 98 C107.5 98 103 90 103 74 L103 26 C103 10 107.5 2 114 2 Z M114 11 C112.4 11 112 14 112 26 L112 74 C112 86 112.4 89 114 89 C115.6 89 116 86 116 74 L116 26 C116 14 115.6 11 114 11 Z",
  "M154 27 C154 10 149.5 2 142.5 2 C135.5 2 131 10 131 27 C131 39 133.5 45 140 50 C145.5 54.5 149 57 149 67 L149 73 C149 84 147 89 142.5 89 C138 89 136 84 136 73 L136 66 L131 66 L131 73 C131 90 135.5 98 142.5 98 C149.5 98 154 90 154 73 C154 61 151.5 55 145 50 C139.5 45.5 136 43 136 33 L136 27 C136 16 138 11 142.5 11 C147 11 149 16 149 27 L149 34 L154 34 Z",
  "M163 2 L201 2 L201 13 L184 98 L174 98 L190 13 L163 13 Z",
];
const IMPACTS: [number, number][] = [
  [30, 0.35],
  [105, 0.5],
  [165, 0.8],
  [210, 1.0],
];
const WORDS = ["Sound", "Light", "AV", "Production"];
const WORD_FRAMES = [262, 266, 270, 274];

const impactEnv = (f: number) => IMPACTS.reduce((acc, [f0, k]) => (f >= f0 ? acc + k * Math.exp(-(f - f0) / 4.5) : acc), 0);
const hash = (n: number) => {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};

const Plate: React.FC<{ plates: string; frame: number }> = ({ plates, frame }) => {
  const { width, height } = useVideoConfig();
  const env = impactEnv(frame);
  const scale = 1.004 + 0.016 * env;
  const sx = (hash(frame) - 0.5) * 7 * env;
  const sy = (hash(frame + 91) - 0.5) * 5 * env;
  const ca = 0.6 + 3.2 * env;
  const src = staticFile(`${plates}/${String(frame).padStart(4, "0")}.jpg`);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id="a7ca" x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
          <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
          <feOffset in="r" dx={-ca} dy={0} result="r2" />
          <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g" />
          <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b" />
          <feOffset in="b" dx={ca} dy={0} result="b2" />
          <feBlend in="r2" in2="g" mode="screen" result="rg" />
          <feBlend in="rg" in2="b2" mode="screen" />
        </filter>
        <filter id="a7grain">
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={frame} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
      </svg>
      <AbsoluteFill style={{ transform: `translate(${sx}px, ${sy}px) scale(${scale})`, filter: "url(#a7ca)" }}>
        <Img src={src} style={{ width, height, objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ filter: "url(#a7grain)", opacity: 0.055, mixBlendMode: "overlay" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
    </AbsoluteFill>
  );
};

const Lockup: React.FC<{ frame: number }> = ({ frame }) => {
  const { width, height } = useVideoConfig();
  const aspect = width / height;
  const markW = width * (aspect > 1.2 ? 0.44 : aspect < 0.8 ? 0.7 : 0.62);
  const settle = interpolate(frame, [CUT, CUT + 22], [1.018, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const tagSize = Math.round(markW * 0.052);
  return (
    <AbsoluteFill style={{ backgroundColor: "#030303", alignItems: "center", justifyContent: "center" }}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${settle})` }}>
        <svg viewBox="0 0 203 100" width={markW} height={(markW * 100) / 203} fill={BRAND_GREEN} fillRule="evenodd" aria-label="Audios 7">
          {WORDMARK_PATHS.map((d, i) => (
            <path key={i} d={d} />
          ))}
        </svg>
        <div
          style={{
            marginTop: markW * 0.075,
            display: "flex",
            gap: tagSize * 0.75,
            alignItems: "center",
            fontFamily: "'Saira Condensed', 'Avenir Next Condensed', 'Helvetica Neue', Arial, sans-serif",
            fontWeight: 600,
            fontSize: tagSize,
            letterSpacing: "0.26em",
            textTransform: "uppercase",
            color: "#f2f2ee",
          }}
        >
          {WORDS.map((w, i) => {
            const t = interpolate(frame, [WORD_FRAMES[i], WORD_FRAMES[i] + 7], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
            return (
              <React.Fragment key={w}>
                {i > 0 ? <span style={{ color: BRAND_GREEN, opacity: t, letterSpacing: 0 }}>·</span> : null}
                <span style={{ opacity: t, transform: `translateY(${(1 - t) * tagSize * 0.5}px)`, display: "inline-block" }}>{w}</span>
              </React.Fragment>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const LogoFilm: React.FC<{ plates: string; muted: boolean }> = ({ plates, muted }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {frame < CUT ? <Plate plates={plates} frame={frame} /> : <Lockup frame={frame} />}
      {muted ? null : <Audio src={staticFile("score.wav")} />}
    </AbsoluteFill>
  );
};
