import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { cl, ease, GREEN, pr, smooth } from "./Type";

/** The AUDIOS7 wordmark, copied verbatim from the site brand (Logo.tsx WORDMARK_PATHS,
 *  viewBox 0 0 203 100). Do not invent a logo. */
const WORDMARK_PATHS = [
  "M0 24 C0 10 5 2 11.5 2 C18 2 23 10 23 24 L23 98 L14 98 L14 26 L9 26 L9 98 L0 98 Z",
  "M29 2 L38 2 L38 80 C38 85 38.9 87 40.5 87 C42.1 87 43 85 43 80 L43 2 L52 2 L52 80 C52 91 47 98 40.5 98 C34 98 29 91 29 80 Z",
  "M58 2 L75 2 C79 2 81 4 81 10 L81 90 C81 96 79 98 75 98 L58 98 Z M67 11 L67 89 L71 89 C71.7 89 72 88 72 85 L72 15 C72 12 71.7 11 71 11 Z",
  "M87 2 L96 2 L96 98 L87 98 Z",
  "M114 2 C120.5 2 125 10 125 26 L125 74 C125 90 120.5 98 114 98 C107.5 98 103 90 103 74 L103 26 C103 10 107.5 2 114 2 Z M114 11 C112.4 11 112 14 112 26 L112 74 C112 86 112.4 89 114 89 C115.6 89 116 86 116 74 L116 26 C116 14 115.6 11 114 11 Z",
  "M154 27 C154 10 149.5 2 142.5 2 C135.5 2 131 10 131 27 C131 39 133.5 45 140 50 C145.5 54.5 149 57 149 67 L149 73 C149 84 147 89 142.5 89 C138 89 136 84 136 73 L136 66 L131 66 L131 73 C131 90 135.5 98 142.5 98 C149.5 98 154 90 154 73 C154 61 151.5 55 145 50 C139.5 45.5 136 43 136 33 L136 27 C136 16 138 11 142.5 11 C147 11 149 16 149 27 L149 34 L154 34 Z",
  "M163 2 L201 2 L201 13 L184 98 L174 98 L190 13 L163 13 Z",
];
const VB_W = 203;
const VB_H = 100;

/** Deterministic LED grid clipped to the wordmark. Each cell lights on a staggered
 *  schedule driven by `fill` (0..1), so the mark "fills with pixels". */
const LedGrid: React.FC<{ fill: number; cell: number; svgW: number; svgH: number }> = ({
  fill,
  cell,
  svgW,
  svgH,
}) => {
  const cols = Math.ceil(VB_W / cell);
  const rows = Math.ceil(VB_H / cell);
  const cells: React.ReactNode[] = [];
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      // stagger from left to right with a little vertical shimmer
      const order = (c + r * 0.25) / (cols + 1);
      const local = cl((fill - order) / 0.18);
      if (local <= 0) continue;
      const lit = ease(local);
      cells.push(
        <rect
          key={`${r}-${c}`}
          x={c * cell + cell * 0.12}
          y={r * cell + cell * 0.12}
          width={cell * 0.76}
          height={cell * 0.76}
          rx={cell * 0.14}
          fill={GREEN}
          opacity={0.35 + 0.65 * lit}
        />,
      );
    }
  }
  return (
    <svg
      width={svgW}
      height={svgH}
      viewBox={`0 0 ${VB_W} ${VB_H}`}
      style={{ position: "absolute" }}
    >
      <defs>
        <clipPath id="wm-clip">
          {WORDMARK_PATHS.map((d, i) => (
            <path key={i} d={d} fillRule="evenodd" />
          ))}
        </clipPath>
      </defs>
      <g clipPath="url(#wm-clip)">{cells}</g>
    </svg>
  );
};

/**
 * Logo sting, scene-local time `t` in seconds from the sting start (~5 s long):
 *  0.0-1.1  the wordmark is DRAWN as truss lines (stroke dashoffset reveal, green).
 *  0.9-3.0  LED pixels fill the mark left-to-right.
 *  2.2-     a soft green bloom + the tagline rises; holds; loop-safe ease toward black.
 */
export const LogoSting: React.FC<{ t: number; dur: number }> = ({ t, dur }) => {
  const { width: W, height: H } = useVideoConfig();
  const svgW = Math.min(W * 0.82, 980);
  const svgH = (svgW * VB_H) / VB_W;
  const cell = 3.2; // viewBox units per LED

  const draw = ease(pr(t, 0.0, 1.2)); // truss-line stroke reveal
  const fill = pr(t, 0.9, 3.0); // LED fill progress
  const bloom = smooth(pr(t, 2.1, 2.8)) * (1 - smooth(pr(t, dur - 0.6, dur)));
  const tagP = ease(pr(t, 2.4, 3.1)) * (1 - smooth(pr(t, dur - 0.5, dur)));
  const vignFade = 1 - smooth(pr(t, dur - 0.5, dur)); // loop-safe: everything eases to black

  // approximate per-glyph path length for the dash reveal
  const DASH = 260;
  return (
    <AbsoluteFill
      style={{
        background: "#000",
        alignItems: "center",
        justifyContent: "center",
        opacity: vignFade,
      }}
    >
      {/* green ground glow once the pixels are lit */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(60% 40% at 50% 46%, rgba(135,190,69,${0.22 * bloom}) 0%, rgba(0,0,0,0) 70%)`,
        }}
      />
      <div style={{ position: "relative", width: svgW, height: svgH }}>
        {/* 1 — the wordmark drawn as truss lines */}
        <svg
          width={svgW}
          height={svgH}
          viewBox={`0 0 ${VB_W} ${VB_H}`}
          style={{ position: "absolute" }}
        >
          {WORDMARK_PATHS.map((d, i) => (
            <path
              key={i}
              d={d}
              fill="none"
              stroke={GREEN}
              strokeWidth={0.9}
              strokeDasharray={DASH}
              strokeDashoffset={DASH * (1 - draw)}
              opacity={0.9 * (1 - fill * 0.7)}
            />
          ))}
        </svg>
        {/* 2 — LED pixels fill the mark */}
        <LedGrid fill={fill} cell={cell} svgW={svgW} svgH={svgH} />
        {/* 3 — the solid lit mark fades up to seal it */}
        <svg
          width={svgW}
          height={svgH}
          viewBox={`0 0 ${VB_W} ${VB_H}`}
          style={{
            position: "absolute",
            opacity: bloom * 0.85,
            filter: `drop-shadow(0 0 ${svgW * 0.02}px rgba(135,190,69,0.6))`,
          }}
        >
          {WORDMARK_PATHS.map((d, i) => (
            <path key={i} d={d} fill={GREEN} fillRule="evenodd" />
          ))}
        </svg>
      </div>
      {/* tagline */}
      <div
        style={{
          position: "absolute",
          top: `calc(50% + ${svgH * 0.72}px)`,
          fontFamily: "'Space Mono', ui-monospace, Menlo, monospace",
          fontSize: Math.min(W, H) * 0.026,
          letterSpacing: Math.min(W, H) * 0.006,
          color: "#eef1e7",
          opacity: tagP,
          transform: `translateY(${(1 - tagP) * 20}px)`,
          textTransform: "uppercase",
          whiteSpace: "nowrap",
        }}
      >
        Sound · Light · AV · Production
      </div>
      <div
        style={{
          position: "absolute",
          top: `calc(50% + ${svgH * 1.15}px)`,
          fontFamily: "'Space Mono', ui-monospace, Menlo, monospace",
          fontSize: Math.min(W, H) * 0.017,
          letterSpacing: 2,
          color: GREEN,
          opacity: tagP * 0.8,
        }}
      >
        HYDERABAD · SINCE 2011
      </div>
    </AbsoluteFill>
  );
};
