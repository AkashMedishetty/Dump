import { Easing } from "remotion";
import { loadFont as loadDisplay } from "@remotion/google-fonts/BricolageGrotesque";
import { loadFont as loadSerif } from "@remotion/google-fonts/InstrumentSerif";
import { loadFont as loadMono } from "@remotion/google-fonts/SpaceMono";

export const DISPLAY = loadDisplay("normal", { weights: ["600", "800"], subsets: ["latin"] }).fontFamily;
export const SERIF = loadSerif("italic", { weights: ["400"], subsets: ["latin"] }).fontFamily;
export const MONO = loadMono("normal", { weights: ["400", "700"], subsets: ["latin"] }).fontFamily;

export const C = {
  paper: "#f3efe6",
  ink: "#17141e",
  violet: "#6d3ff0",
  inkSoft: "#3b3546",
  paperDim: "#d9d2c3",
  marigold: "#f0a024",
  marigoldDeep: "#e26d17",
};

export const W = 1080;
export const H = 1920;
// Reels safe zone: no text above 220 or below 1500, 90 px side margins.
export const SAFE = { top: 220, bottom: 1500, left: 90, right: 990, width: 900 };

// Authored curves — never linear, never library defaults.
export const EASE = {
  out: Easing.bezier(0.16, 1, 0.3, 1), // fast attack, long settle
  inOut: Easing.bezier(0.83, 0, 0.17, 1), // snap in the middle
  in: Easing.bezier(0.7, 0, 0.84, 0),
  punch: Easing.bezier(0.2, 1.4, 0.4, 1), // overshoot
};

export const SNAP = { damping: 14, stiffness: 260, mass: 0.6 };
export const SOFT = { damping: 20, stiffness: 120, mass: 0.9 };

// Rough display-face fit: Bricolage 800 averages ~0.58 em per glyph.
export const fit = (text: string, width = SAFE.width, cap = 300, em = 0.58) =>
  Math.min(cap, Math.floor(width / (text.length * em)));

// Deterministic pseudo-random for layouts (no Math.random in renders).
export const rand = (i: number, salt = 1) => {
  const x = Math.sin(i * 127.1 + salt * 311.7) * 43758.5453;
  return x - Math.floor(x);
};
