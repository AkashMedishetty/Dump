import React from "react";
import { AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont as loadScript } from "@remotion/google-fonts/MrsSaintDelafield";

/** R32's type and grade, shared by every shot of the PurpleHat film:
 *  tiny white tracking caps (brand Avenir Next) + one handwritten script word, never more than ~4 % of the frame;
 *  grain + a soft vignette over the Blender plates. */
const { fontFamily: SCRIPT } = loadScript();
const CAPS = '"Avenir Next", Avenir, "Helvetica Neue", sans-serif';

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const outExpo = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));

/** caps type on letter by letter, the script word writes on (a left-to-right reveal), then both fade */
export const Line: React.FC<{ caps: string; script?: string; t: number; t0: number; t1: number; x: number; y: number; align?: "left" | "center" }> = ({ caps, script, t, t0, t1, x, y, align = "left" }) => {
  const { width: W, height: H } = useVideoConfig();
  if (t < t0 || t > t1 + 0.4) return null;
  const portrait = H > W;
  const n = Math.floor(pr(t, t0, t0 + caps.length * 0.035) * caps.length);
  const write = outExpo(pr(t, t0 + caps.length * 0.03, t0 + caps.length * 0.03 + 0.7));
  const fade = 1 - pr(t, t1, t1 + 0.4);
  const capsSize = portrait ? 26 : 22;
  return (
    <div style={{ position: "absolute", left: x * W, top: y * H, transform: align === "center" ? "translateX(-50%)" : undefined, opacity: fade, display: "flex", alignItems: "baseline", gap: capsSize * 0.5, whiteSpace: "pre", textShadow: "0 1px 12px rgba(20,8,40,0.55)" }}>
      <span style={{ fontFamily: CAPS, fontWeight: 600, fontSize: capsSize, letterSpacing: capsSize * 0.32, color: "#fbf8ff" }}>{caps.slice(0, n)}</span>
      {script && (
        <span style={{ fontFamily: SCRIPT, fontSize: capsSize * 3.1, lineHeight: 0.6, color: "#fff", clipPath: `inset(-60% ${(1 - write) * 130 - 30}% -60% -20%)`, paddingRight: capsSize * 0.8, transform: `translateY(${capsSize * 0.35}px)` }}>{script}</span>
      )}
    </div>
  );
};

export const Grade: React.FC = () => {
  const frame = useCurrentFrame();
  const seed = frame % 6;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(120% 90% at 50% 50%, rgba(0,0,0,0) 50%, rgba(12,4,26,0.5) 100%)" }} />
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.28 }}>
        <filter id={`grain${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#grain${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** a Blender plate (30 fps) inside the 60 fps film */
export const Plate: React.FC<{ src: string }> = ({ src }) => (
  <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
);
