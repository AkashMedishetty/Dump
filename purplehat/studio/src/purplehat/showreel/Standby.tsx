import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile } from "remotion";
import { C, EASE, MONO, SAFE } from "./theme";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const LIGHT = { x: 432, y: 960 };

// 0–30 STANDBY: black, a cue light blinks on with the beep (frame 3), paper floods out of it at 30.
// Rendered on top of the cues; the flood is a growing hole in this layer.
// `roll` (30 s cut): the evening's cue list types on under STANDBY, one line per 3 frames from 26.
export const Standby: React.FC<{ frame: number; floodAt?: number; roll?: string[] }> = ({ frame: f, floodAt = 29, roll }) => {
  const on = f >= 3 && !(f >= 11 && f < 15);
  const warm = interpolate(f, [3, 6], [0, 1], { easing: EASE.out, ...clamp });
  const r = interpolate(f, [floodAt, floodAt + 8], [0, 2300], { easing: EASE.in, ...clamp });
  const rollEl = roll?.map((line, i) => {
    const at = 26 + i * 3;
    const p = interpolate(f, [at, at + 3], [0, 1], { easing: EASE.out, ...clamp });
    return (
      <div
        key={line}
        style={{
          position: "absolute",
          left: LIGHT.x + 44,
          top: LIGHT.y + 64 + i * 42,
          fontFamily: MONO,
          fontWeight: 700,
          fontSize: 24,
          letterSpacing: "0.14em",
          color: f < at + 4 ? C.paper : "rgba(243,239,230,0.5)",
          clipPath: `inset(0 ${100 - p * 100}% 0 0)`,
        }}
      >
        {line}
      </div>
    );
  });
  const mask = `radial-gradient(circle at ${LIGHT.x}px ${LIGHT.y}px, transparent ${r}px, black ${r + 1}px)`;
  const textIn = interpolate(f, [5, 12], [0, 1], { easing: EASE.out, ...clamp });
  return (
    <AbsoluteFill style={{ background: "#08070b", WebkitMaskImage: mask, maskImage: mask }}>
      <div
        style={{
          position: "absolute",
          left: LIGHT.x - 17,
          top: LIGHT.y - 17,
          width: 34,
          height: 34,
          borderRadius: 17,
          background: on ? C.violet : "#1f1a2c",
          boxShadow: on ? `0 0 ${40 * warm}px ${14 * warm}px rgba(109,63,240,0.55)` : "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: LIGHT.x + 44,
          top: LIGHT.y - 20,
          fontFamily: MONO,
          fontWeight: 700,
          fontSize: 34,
          letterSpacing: "0.3em",
          color: C.paper,
          clipPath: `inset(0 ${100 - textIn * 100}% 0 0)`,
        }}
      >
        STANDBY
      </div>
      {rollEl}
    </AbsoluteFill>
  );
};

// Proof: a real photo from PurpleHat's floor, 5 frames, with its caption.
export const PhotoFlash: React.FC<{ src: string; caption: string; frame: number }> = ({ src, caption, frame }) => {
  const s = interpolate(frame, [0, 5], [1.12, 1.02], { easing: EASE.out, ...clamp });
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <Img
        src={staticFile(src)}
        style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${s})`, filter: "contrast(1.08) saturate(0.9)" }}
      />
      <div
        style={{
          position: "absolute",
          left: SAFE.left,
          top: 1418,
          padding: "12px 18px",
          background: C.ink,
          color: C.paper,
          fontFamily: MONO,
          fontWeight: 700,
          fontSize: 26,
          letterSpacing: "0.14em",
        }}
      >
        {caption}
      </div>
    </AbsoluteFill>
  );
};
