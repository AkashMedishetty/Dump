import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, EASE } from "./theme";
import { Title, titleSize } from "./Title";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const TRUSS_Y = 400;
const LENS_Y = TRUSS_Y + 96;
const FLOOR = 1080;
const AIM = { x: 540, y: 960 };
const HEADS = [170, 355, 540, 725, 910];
const COLS = ["#fff1d6", "#8f6bff", "#fff1d6", "#8f6bff", "#fff1d6"];
const L = 1500;
const SPREAD = 0.1;
const LINES = ["Production"];

// CUE 05 — a truss drops in, five moving heads snap on one per sixteenth, converge on the
// word standing on the stage floor, then cross-sweep through the hold. Floor reflection.
export const Cue05: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const drop = spring({ frame: f, fps, config: { damping: 9, stiffness: 170, mass: 0.8 } });
  const ty = interpolate(drop, [0, 1], [-300, 0]);
  const conv = interpolate(f, [12, 28], [0, 1], { easing: EASE.inOut, ...clamp });
  const swing = f > 30 ? Math.sin(((f - 30) / 30) * Math.PI) : 0;
  const lit = interpolate(f, [14, 28], [0.12, 1], clamp);
  const size = titleSize(LINES, 250);
  const top = FLOOR - 0.72 * size;
  const beams = HEADS.map((x, i) => {
    const aim = Math.atan2(AIM.x - x, AIM.y - LENS_Y);
    const start = i === 2 ? 0.42 : -aim * 1.5;
    const a = start + (aim - start) * conv + swing * 0.3 * (i % 2 ? 1 : -1);
    const onAt = 12 + i * 3.75;
    const on = f >= onAt ? interpolate(f, [onAt, onAt + 4], [1.5, 1], clamp) : 0;
    const y = LENS_Y + ty;
    const pt = (d: number) => `${x + L * Math.sin(a + d)},${y + L * Math.cos(a + d)}`;
    const hit = x + Math.tan(a) * (FLOOR - y);
    return { x, y, a, on, pts: `${x},${y} ${pt(-SPREAD)} ${pt(SPREAD)}`, hit, col: COLS[i], i };
  });
  const titleStyle = { color: `rgba(243,239,230,${lit})` };
  return (
    <>
      <AbsoluteFill
        style={{ background: `radial-gradient(ellipse 70% 38% at 50% 52%, rgba(109,63,240,${0.2 * lit}), transparent 70%)` }}
      />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, mixBlendMode: "screen", filter: "blur(7px)" }}>
        <defs>
          {beams.map((b) => (
            <linearGradient
              key={b.i}
              id={`phs-b${b.i}`}
              gradientUnits="userSpaceOnUse"
              x1={b.x}
              y1={b.y}
              x2={b.x + L * Math.sin(b.a)}
              y2={b.y + L * Math.cos(b.a)}
            >
              <stop offset="0" stopColor={b.col} stopOpacity={0.75} />
              <stop offset="0.75" stopColor={b.col} stopOpacity={0} />
            </linearGradient>
          ))}
          <radialGradient id="phs-pool">
            <stop offset="0" stopColor="#fff1d6" stopOpacity="0.55" />
            <stop offset="1" stopColor="#fff1d6" stopOpacity="0" />
          </radialGradient>
        </defs>
        {beams.map((b) => (
          <polygon key={b.i} points={b.pts} fill={`url(#phs-b${b.i})`} opacity={Math.min(1, b.on) * (b.on > 1 ? 1 : 0.85)} />
        ))}
        {beams.map((b) => (
          <ellipse key={b.i} cx={b.hit} cy={FLOOR + 6} rx={130} ry={24} fill="url(#phs-pool)" opacity={b.on ? 0.7 : 0} />
        ))}
      </svg>
      <Title
        lines={LINES}
        size={size}
        top={top}
        color={titleStyle.color}
        style={{ textShadow: `0 0 ${46 * lit}px rgba(143,107,255,${0.55 * lit})` }}
      />
      <Title
        lines={LINES}
        size={size}
        top={top}
        color={titleStyle.color}
        style={{
          transform: "scaleY(-1)",
          transformOrigin: `50% ${FLOOR - top}px`,
          opacity: 0.16,
          WebkitMaskImage: "linear-gradient(to top, black 0%, transparent 75%)",
          maskImage: "linear-gradient(to top, black 0%, transparent 75%)",
        }}
      />
      <div style={{ position: "absolute", left: 0, top: FLOOR, width: 1080, height: 2, background: C.paper, opacity: 0.2 }} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(0 ${ty})`} stroke={C.paper} strokeOpacity={0.55} strokeWidth={3} fill="none">
          <path d={`M180 0 V${TRUSS_Y} M900 0 V${TRUSS_Y}`} strokeOpacity={0.3} />
          <path d={`M-40 ${TRUSS_Y} H1120 M-40 ${TRUSS_Y + 44} H1120`} />
          <path d={Array.from({ length: 27 }, (_, k) => `${k ? "L" : "M"}${-40 + k * 44} ${TRUSS_Y + (k % 2 ? 44 : 0)}`).join(" ")} />
          {beams.map((b) => (
            <g key={b.i} transform={`translate(${b.x} ${TRUSS_Y + 44})`}>
              <path d="M-26 0 V34 H26 V0" />
              <g transform={`translate(0 52) rotate(${(-b.a * 180) / Math.PI})`}>
                <rect x={-22} y={-26} width={44} height={52} rx={10} fill={C.ink} />
                <circle cy={20} r={13} fill={b.on ? b.col : "#2a2433"} stroke="none" />
              </g>
            </g>
          ))}
        </g>
      </svg>
    </>
  );
};
