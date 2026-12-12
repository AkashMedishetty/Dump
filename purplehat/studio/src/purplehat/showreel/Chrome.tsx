import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, EASE, MONO, SAFE } from "./theme";
import type { CueDef } from "./timing";

const pad = (n: number) => String(n).padStart(2, "0");

// Stage-manager readout: cue light + mono label (top-left), show clock (top-right).
export const CueLabel: React.FC<{ text: string; dark?: boolean; lit?: boolean; globalFrame: number }> = ({
  text,
  dark,
  lit = true,
  globalFrame,
}) => {
  const fg = dark ? C.paper : C.ink;
  const s = Math.floor(globalFrame / 30);
  const ff = globalFrame % 30;
  return (
    <>
      <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 24, display: "flex", alignItems: "center", gap: 18 }}>
        <div
          style={{
            width: 20,
            height: 20,
            borderRadius: 10,
            background: lit ? C.violet : "transparent",
            border: `2px solid ${C.violet}`,
            boxShadow: lit ? `0 0 18px ${C.violet}` : "none",
          }}
        />
        <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 25, letterSpacing: "0.14em", color: fg }}>{text}</div>
      </div>
      <div
        style={{
          position: "absolute",
          right: W_RIGHT,
          top: SAFE.top + 26,
          fontFamily: MONO,
          fontSize: 22,
          letterSpacing: "0.12em",
          color: fg,
          opacity: 0.55,
        }}
      >
        {`00:${pad(s)}:${pad(ff)}`}
      </div>
    </>
  );
};
const W_RIGHT = 90;

// One cue: background, entry scale-jump + slow camera push, label, detail line on beat 2.
export const CueFrame: React.FC<{ cue: CueDef; globalFrame: number; children: React.ReactNode }> = ({
  cue,
  globalFrame,
  children,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dark = !!cue.dark;
  const pop = spring({ frame: f, fps, config: { damping: 18, stiffness: 320, mass: 0.5 } });
  const dir = cue.n % 2 === 0 ? 1 : -1; // alternate the jump: in from big, then from small
  const entry = interpolate(pop, [0, 1], [dir > 0 ? 1.14 : 0.9, 1]);
  const push = interpolate(f, [0, 30], [1, 1.035], { easing: EASE.inOut, extrapolateRight: "clamp" });
  const detailIn = interpolate(f, [15, 23], [0, 1], { easing: EASE.out, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fg = dark ? C.paper : C.ink;
  return (
    <AbsoluteFill style={{ background: dark ? C.ink : C.paper, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${entry * push})` }}>{children}</AbsoluteFill>
      <CueLabel text={`CUE ${pad(cue.n)} · ${cue.label}`} dark={dark} globalFrame={globalFrame} />
      <div style={{ position: "absolute", left: SAFE.left, top: 1418, width: SAFE.width }}>
        <div style={{ height: 2, background: fg, opacity: 0.85, width: `${detailIn * 100}%` }} />
        <div
          style={{
            marginTop: 18,
            fontFamily: MONO,
            fontSize: 26,
            letterSpacing: "0.1em",
            textTransform: "uppercase",
            color: fg,
            clipPath: `inset(0 ${100 - detailIn * 100}% 0 0)`,
          }}
        >
          {cue.detail}
        </div>
      </div>
      <Grain dark={dark} />
    </AbsoluteFill>
  );
};

// Paper grain: static fractal noise, multiplied in at low strength.
export const Grain: React.FC<{ dark?: boolean }> = ({ dark }) => (
  <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: dark ? "screen" : "multiply", opacity: dark ? 0.08 : 0.16 }}>
    <svg width="100%" height="100%">
      <filter id="phs-grain">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width="100%" height="100%" filter="url(#phs-grain)" />
    </svg>
  </AbsoluteFill>
);
