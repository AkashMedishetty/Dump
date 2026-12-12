import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, DISPLAY, EASE, MONO, SERIF } from "./theme";
import { CueLabel, Grain } from "./Chrome";
import { LIGHT } from "./Standby";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// The PurpleHat mark, paths as in src/components/shell/Logo.tsx (projector aperture + beam).
const Mark: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 32 32" fill="none">
    <defs>
      <linearGradient id="phs-beam" x1="0" y1="32" x2="32" y2="0" gradientUnits="userSpaceOnUse">
        <stop stopColor="#5b3df5" />
        <stop offset="0.5" stopColor="#a78bfa" />
        <stop offset="1" stopColor="#d84ad1" />
      </linearGradient>
    </defs>
    <circle cx="16" cy="6" r="3" fill="url(#phs-beam)" />
    <path d="M16 8 L29 28 L3 28 Z" fill="url(#phs-beam)" opacity="0.9" />
    <rect x="3" y="24" width="26" height="2" rx="1" fill={C.paper} opacity="0.55" />
  </svg>
);

// 330–450 GO: violet beat, lockup holds 3 s, then eases back to the black opening.
export const Go: React.FC<{ globalFrame: number }> = ({ globalFrame }) => {
  const g = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = (d: number) => spring({ frame: g - d, fps, config: { damping: 16, stiffness: 180, mass: 0.7 } });
  const go = spring({ frame: g, fps, config: { damping: 11, stiffness: 260, mass: 0.6 } });
  const violet = g < 15;
  const out = interpolate(g, [104, 118], [0, 1], { easing: EASE.in, ...clamp });
  const lightOn = g < 116;
  const rise = (d: number) => ({
    opacity: sp(d),
    transform: `translateY(${interpolate(sp(d), [0, 1], [60, 0])}px)`,
  });
  return (
    <AbsoluteFill style={{ background: violet ? C.violet : C.paper }}>
      {violet ? (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
          <div
            style={{
              fontFamily: DISPLAY,
              fontWeight: 800,
              fontSize: 640,
              letterSpacing: "-0.06em",
              lineHeight: 1,
              color: C.paper,
              transform: `scale(${interpolate(go, [0, 1], [1.6, 1])})`,
            }}
          >
            GO
          </div>
        </AbsoluteFill>
      ) : (
        <AbsoluteFill style={{ alignItems: "center" }}>
          <div style={{ position: "absolute", top: 470, ...rise(15), transform: `${rise(15).transform} scale(${0.6 + 0.4 * sp(15)})` }}>
            <Mark size={190} />
          </div>
          <div
            style={{
              position: "absolute",
              top: 700,
              fontFamily: DISPLAY,
              fontWeight: 800,
              fontSize: 196,
              letterSpacing: "-0.05em",
              color: C.ink,
              ...rise(18),
            }}
          >
            Purple<span style={{ color: C.violet }}>Hat</span>
          </div>
          <div style={{ position: "absolute", top: 1000, fontFamily: SERIF, fontStyle: "italic", fontSize: 86, color: C.ink, ...rise(23) }}>
            We compose experiences.
          </div>
          <div
            style={{
              position: "absolute",
              top: 1330,
              fontFamily: MONO,
              fontWeight: 700,
              fontSize: 34,
              letterSpacing: "0.18em",
              color: C.ink,
              padding: "16px 26px",
              border: `3px solid ${C.ink}`,
              ...rise(28),
            }}
          >
            PURPLEHATEVENTS.IN
          </div>
        </AbsoluteFill>
      )}
      <CueLabel text="GO" dark={violet} globalFrame={globalFrame} />
      <Grain dark={violet} />
      <AbsoluteFill style={{ background: "#08070b", opacity: out }} />
      {out > 0 && (
        <div
          style={{
            position: "absolute",
            left: LIGHT.x - 17,
            top: LIGHT.y - 17,
            width: 34,
            height: 34,
            borderRadius: 17,
            background: lightOn ? C.violet : "#1f1a2c",
            opacity: out,
            boxShadow: lightOn ? "0 0 40px 14px rgba(109,63,240,0.5)" : "none",
          }}
        />
      )}
    </AbsoluteFill>
  );
};
