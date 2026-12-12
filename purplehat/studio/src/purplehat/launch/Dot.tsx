import React from "react";
import { AbsoluteFill } from "remotion";
import { H, K, W, cl, expoInOut, lerp, quartInOut } from "./theme";

// A dot keyframe: time (s, local), position, radius; `hop` lifts the segment INTO this key into an arc of
// that height; `ease` shapes the segment into this key.
export type Key = { t: number; x: number; y: number; r?: number; hop?: number; ease?: (x: number) => number };
export type DotState = { x: number; y: number; r: number; hidden?: boolean; color?: string; glow?: number };

export const along = (keys: Key[], t: number): DotState => {
  if (t <= keys[0].t) return { x: keys[0].x, y: keys[0].y, r: keys[0].r ?? 18 };
  for (let i = 1; i < keys.length; i++) {
    const a = keys[i - 1];
    const b = keys[i];
    if (t <= b.t) {
      const u = (b.ease ?? quartInOut)(cl((t - a.t) / (b.t - a.t)));
      const lift = b.hop ? Math.sin(Math.PI * u) * b.hop : 0;
      return { x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u) - lift, r: lerp(a.r ?? 18, b.r ?? a.r ?? 18, u) };
    }
  }
  const z = keys[keys.length - 1];
  return { x: z.x, y: z.y, r: z.r ?? 18 };
};

// Squash & stretch from velocity (sampled either side of t), plus a landing squash when a key is hit.
export const Dot: React.FC<{ at: (t: number) => DotState; t: number; landings?: number[]; shadow?: boolean }> = ({
  at,
  t,
  landings = [],
  shadow,
}) => {
  const s = at(t);
  if (s.hidden || s.r <= 0.1) return null;
  const e = 1 / 120;
  const a = at(t - e);
  const b = at(t + e);
  const vx = (b.x - a.x) / (2 * e);
  const vy = (b.y - a.y) / (2 * e);
  const speed = Math.hypot(vx, vy);
  const stretch = Math.min(0.55, speed / 5200);
  const land = landings.reduce((acc, lt) => {
    const d = t - lt;
    return d >= 0 && d < 0.3 ? Math.max(acc, Math.exp(-d / 0.07) * Math.sin(Math.min(Math.PI, d * 22))) : acc;
  }, 0);
  const ang = speed > 30 ? (Math.atan2(vy, vx) * 180) / Math.PI : 0;
  const sx = speed > 30 ? 1 + stretch : 1 + 0.32 * land;
  const sy = speed > 30 ? 1 / (1 + stretch) : 1 - 0.28 * land;
  const oy = speed > 30 ? 0 : s.r * 0.28 * land; // squash sits on the ground
  const c = s.color ?? K.lilac;
  const g = s.glow ?? 0;
  return (
    <div
      style={{
        position: "absolute",
        left: s.x - s.r,
        top: s.y - s.r + oy,
        width: s.r * 2,
        height: s.r * 2,
        borderRadius: "50%",
        background: c,
        transform: `rotate(${ang}deg) scale(${sx}, ${sy})`,
        boxShadow: [
          g > 0 ? `0 0 ${s.r * 2.2 * g}px ${s.r * 0.5 * g}px rgba(212,199,255,${0.55 * g})` : "",
          shadow ? `0 ${s.r * 0.5}px ${s.r * 0.9}px rgba(14,11,26,0.22)` : "",
        ]
          .filter(Boolean)
          .join(", ") || "none",
      }}
    />
  );
};

// The portal: the next world opens out of the dot, ringed in lilac. p: 0 → 1.
export const Portal: React.FC<{ p: number; x: number; y: number; r0: number; children: React.ReactNode }> = ({
  p,
  x,
  y,
  r0,
  children,
}) => {
  if (p <= 0) return null;
  const far = Math.hypot(Math.max(x, W - x), Math.max(y, H - y)) + 40;
  const r = lerp(r0, far, expoInOut(p));
  const clip = `circle(${r}px at ${x}px ${y}px)`;
  const ring = Math.max(0, 1 - p * 1.4);
  return (
    <>
      <AbsoluteFill style={{ clipPath: clip, WebkitClipPath: clip }}>{children}</AbsoluteFill>
      {p < 1 && (
        <div
          style={{
            position: "absolute",
            left: x - r,
            top: y - r,
            width: r * 2,
            height: r * 2,
            borderRadius: "50%",
            boxShadow: `0 0 0 ${10 + 20 * ring}px rgba(212,199,255,${0.9 * ring}), 0 0 60px rgba(212,199,255,${0.35 * ring})`,
          }}
        />
      )}
    </>
  );
};
