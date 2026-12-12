import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, EASE, MONO, SAFE } from "./theme";
import { CueLabel, Grain } from "./Chrome";
import type { CueDef } from "./timing";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const pad = (n: number) => String(n).padStart(2, "0");
export const SHEET_TOP = 1262;

// The cue sheet: a rule draws on beat 2, then four lines are called one per eighth note.
// Each line's dot flares violet as it is called, then holds lit.
export const CueSheet: React.FC<{ n: number; rows: string[]; dark?: boolean; f: number }> = ({ n, rows, dark, f }) => {
  const fg = dark ? C.paper : C.ink;
  const rule = interpolate(f, [12, 21], [0, 1], { easing: EASE.out, ...clamp });
  return (
    <div style={{ position: "absolute", left: SAFE.left, top: SHEET_TOP, width: 820 }}>
      <div style={{ height: 2, background: fg, opacity: 0.85, width: `${rule * 100}%` }} />
      {rows.map((r, i) => {
        const at = 16 + i * 7.5;
        const p = interpolate(f, [at, at + 5], [0, 1], { easing: EASE.out, ...clamp });
        const called = f >= at + 1;
        const flare = interpolate(f, [at + 1, at + 9], [1, 0], clamp);
        return (
          <div
            key={r}
            style={{
              display: "flex",
              alignItems: "center",
              height: 50,
              marginTop: i === 0 ? 14 : 0,
              fontFamily: MONO,
              fontSize: 28,
              letterSpacing: "0.1em",
              color: fg,
              clipPath: `inset(0 ${100 - p * 100}% 0 0)`,
            }}
          >
            <span style={{ width: 100, opacity: 0.5 }}>{`${n}.${i + 1}`}</span>
            <span style={{ flex: 1, fontWeight: 700 }}>{r}</span>
            <span
              style={{
                width: 16,
                height: 16,
                borderRadius: 8,
                background: called ? C.violet : "transparent",
                border: `2px solid ${called ? C.violet : fg}`,
                boxShadow: `0 0 ${22 * flare}px ${6 * flare}px rgba(109,63,240,${0.8 * flare})`,
              }}
            />
          </div>
        );
      })}
    </div>
  );
};

// One 60-frame cue: entry scale-jump, a slow push across the bar, label, cue sheet, grain.
export const CueFrame30: React.FC<{ cue: CueDef; rows: string[]; globalFrame: number; children: React.ReactNode }> = ({
  cue,
  rows,
  globalFrame,
  children,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dark = !!cue.dark;
  const pop = spring({ frame: f, fps, config: { damping: 18, stiffness: 320, mass: 0.5 } });
  const entry = interpolate(pop, [0, 1], [cue.n % 2 === 0 ? 1.14 : 0.9, 1]);
  const push = interpolate(f, [0, 60], [1, 1.05], { easing: EASE.inOut, ...clamp });
  return (
    <AbsoluteFill style={{ background: dark ? C.ink : C.paper, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${entry * push})` }}>{children}</AbsoluteFill>
      <CueLabel text={`CUE ${pad(cue.n)} · ${cue.label}`} dark={dark} globalFrame={globalFrame} />
      <CueSheet n={cue.n} rows={rows} dark={dark} f={f} />
      <Grain dark={dark} />
    </AbsoluteFill>
  );
};
