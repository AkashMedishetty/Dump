import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont as loadDisplay } from "@remotion/google-fonts/BricolageGrotesque";
import { loadFont as loadMono } from "@remotion/google-fonts/SpaceMono";

/** Audios 7 showreel — shared primitives. Brand green #87BE45 on near-black.
 *  Everything is a pure function of the scene-local time so renders are frame-exact. */
export const GREEN = "#87BE45";
export const INK = "#0a0b09";
export const PAPER = "#eef1e7";

export const cl = (x: number) => Math.max(0, Math.min(1, x));
export const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
export const smooth = (x: number) => x * x * (3 - 2 * x);
/** authored ease — never linear */
export const ease = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

const MONO = loadMono("normal", { weights: ["400", "700"], subsets: ["latin"] }).fontFamily;
const DISP = loadDisplay("normal", { weights: ["600", "800"], subsets: ["latin"] }).fontFamily;

/** Reels safe margins (portrait): nothing critical in top 220 / bottom 420 px. */
export const SAFE = { topFrac: 0.12, bottomFrac: 0.22, sideFrac: 0.08 };

/** A mono cue label, top-left, draws in on a clip. */
export const Cue: React.FC<{ t: number; t0: number; t1: number; text: string }> = ({
  t,
  t0,
  t1,
  text,
}) => {
  const { width: W } = useVideoConfig();
  const on = pr(t, t0, t0 + 0.4) * (1 - pr(t, t1 - 0.3, t1));
  const n = Math.round(text.length * pr(t, t0, t0 + 0.5));
  return (
    <div
      style={{
        position: "absolute",
        top: `${SAFE.topFrac * 100}%`,
        left: `${SAFE.sideFrac * 100}%`,
        fontFamily: MONO,
        fontSize: W * 0.02,
        letterSpacing: 2,
        color: GREEN,
        opacity: on,
        textShadow: `0 0 ${W * 0.01}px rgba(135,190,69,0.5)`,
      }}
    >
      {text.slice(0, n)}
      <span style={{ opacity: n < text.length ? 1 : 0 }}>▋</span>
    </div>
  );
};

/** The big kinetic headline: words rise and settle on the beat. Split by WORD
 *  (word wrapper inline-block, letters inside) so the browser never wraps mid-word. */
export const Head: React.FC<{
  t: number;
  t0: number;
  t1: number;
  text: string;
  accent?: string;
}> = ({ t, t0, t1, text, accent }) => {
  const { width: W, height: H } = useVideoConfig();
  const words = text.split(" ");
  const out = 1 - smooth(pr(t, t1 - 0.4, t1));
  return (
    <div
      style={{
        position: "absolute",
        left: `${SAFE.sideFrac * 100}%`,
        right: `${SAFE.sideFrac * 100}%`,
        bottom: `${SAFE.bottomFrac * 100}%`,
        fontFamily: DISP,
        fontWeight: 800,
        lineHeight: 0.92,
        fontSize: Math.min(W, H) * 0.11,
        color: PAPER,
        letterSpacing: -1,
        textTransform: "uppercase",
        textShadow: "0 2px 30px rgba(0,0,0,0.6)",
      }}
    >
      {words.map((w, i) => {
        const d = t0 + i * 0.09;
        const p = ease(pr(t, d, d + 0.45));
        const isAcc = accent && w.toUpperCase() === accent.toUpperCase();
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              marginRight: W * 0.018,
              transform: `translateY(${(1 - p) * H * 0.06}px)`,
              opacity: p * out,
              color: isAcc ? GREEN : undefined,
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

/** A small support line under the headline (departments, numbers). */
export const Sub: React.FC<{ t: number; t0: number; t1: number; text: string }> = ({
  t,
  t0,
  t1,
  text,
}) => {
  const { width: W, height: H } = useVideoConfig();
  const p = ease(pr(t, t0, t0 + 0.5)) * (1 - smooth(pr(t, t1 - 0.3, t1)));
  return (
    <div
      style={{
        position: "absolute",
        left: `${SAFE.sideFrac * 100}%`,
        right: `${SAFE.sideFrac * 100}%`,
        bottom: `${SAFE.bottomFrac * 100 - 7}%`,
        fontFamily: MONO,
        fontSize: Math.min(W, H) * 0.022,
        letterSpacing: 3,
        color: GREEN,
        opacity: p,
        textTransform: "uppercase",
      }}
    >
      {text}
    </div>
  );
};

/** Grade + lens: vignette, grain (per-frame PCG-ish hash), faint green cast, barrel edges.
 *  Grain is a deterministic function of frame so it never flickers unpredictably. */
export const Grade: React.FC<{ impact?: number }> = ({ impact = 0 }) => {
  const frame = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const grains = React.useMemo(() => {
    // static grain field, scrolled by frame for life without per-pixel cost
    const seed = (frame * 2654435761) >>> 0;
    const r = (n: number) => (((seed ^ (n * 40503)) >>> 0) % 1000) / 1000;
    return Array.from({ length: 70 }, (_, i) => ({
      x: r(i * 3) * 100,
      y: r(i * 3 + 1) * 100,
      o: 0.04 + r(i * 3 + 2) * 0.06,
    }));
  }, [frame]);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(130% 130% at 50% 45%, rgba(0,0,0,0) 52%, rgba(0,0,0,0.6) 100%)`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, rgba(135,190,69,0.05), rgba(0,0,0,0) 30%)`,
          mixBlendMode: "screen",
        }}
      />
      {impact > 0 && (
        <AbsoluteFill
          style={{ background: GREEN, opacity: impact * 0.18, mixBlendMode: "screen" }}
        />
      )}
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: 0.5 }}>
        {grains.map((g, i) => (
          <rect
            key={i}
            x={`${g.x}%`}
            y={`${g.y}%`}
            width={1.5}
            height={1.5}
            fill="#fff"
            opacity={g.o}
          />
        ))}
      </svg>
    </AbsoluteFill>
  );
};

/** A green light-beam sweep used as a craft transition between clips. */
export const BeamWipe: React.FC<{ t: number; t0: number; dur: number }> = ({
  t,
  t0,
  dur,
}) => {
  const p = pr(t, t0, t0 + dur);
  if (p <= 0 || p >= 1) return null;
  const x = interpolate(ease(p), [0, 1], [-30, 130]);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          top: "-20%",
          left: `${x}%`,
          width: "40%",
          height: "140%",
          transform: "skewX(-12deg)",
          background: `linear-gradient(90deg, rgba(135,190,69,0) 0%, rgba(135,190,69,0.55) 50%, rgba(255,255,255,0.8) 52%, rgba(135,190,69,0) 100%)`,
          filter: `blur(${2}px)`,
          mixBlendMode: "screen",
        }}
      />
    </AbsoluteFill>
  );
};
