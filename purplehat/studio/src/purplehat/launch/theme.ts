// PurpleHat launch film — tokens. Palette, type and easing are lifted from the approved mark reveal
// (TEMP-SCRAP/purplehat-intro/v6/scene.html) so the film and the logo are one system.
import { useCurrentFrame } from "remotion";

export const FPS = 60;
export const W = 1080;
export const H = 1920;

export const K = {
  violet: "#5A2DE6",
  deep: "#4520C9",
  paper: "#F4F1EC",
  white: "#FFFFFF",
  lilac: "#D4C7FF",
  ink: "#0E0B1A",
  inkSoft: "#231D38",
  marigold: "#F2A33A",
  saffron: "#E3771F",
};
export const FONT = '"Avenir Next", Avenir, "Helvetica Neue", Helvetica, Arial, sans-serif';

// 120 BPM at 60 fps: beat = 30 frames, bar = 120. Hook 0–180 (the drop lands at 3.0 s) · ten service worlds,
// one bar each, each opening out of the dot on 180 + 120k · montage 1380–1530 (ten eighth-note cuts) · home
// (the v6 mark reveal, retimed) 1530–1800. ENTER = frames a world stays mounted under the next one's portal.
export const TL = { SVC0: 180, BAR: 120, ENTER: 30, MONTAGE: 1380, REVEAL: 1530, TOTAL: 1800 };
export const svcCut = (i: number) => TL.SVC0 + i * TL.BAR;
export const T0 = TL.ENTER / FPS; // a service scene's downbeat, in its own seconds

export const useT = () => useCurrentFrame() / FPS;

export const cl = (x: number) => Math.max(0, Math.min(1, x));
export const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
export const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
export const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
export const expoIn = (x: number) => (x <= 0 ? 0 : Math.pow(2, 10 * x - 10));
export const expoInOut = (x: number) =>
  x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? Math.pow(2, 20 * x - 10) / 2 : 1 - Math.pow(2, -20 * x + 10) / 2;
export const quartInOut = (x: number) => (x < 0.5 ? 8 * x ** 4 : 1 - (-2 * x + 2) ** 4 / 2);
export const sineInOut = (x: number) => -(Math.cos(Math.PI * x) - 1) / 2;
export const backOut = (x: number, s = 1.6) => (x >= 1 ? 1 : 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2);
export const pulse = (t: number) => (t < 0 ? 0 : Math.exp(-t / 0.09) * (1 - Math.exp(-t / 0.015)));

export const rand = (i: number, salt = 1) => {
  const x = Math.sin(i * 127.1 + salt * 311.7) * 43758.5453;
  return x - Math.floor(x);
};

export const mixHex = (c1: string, c2: string, k: number) => {
  const p = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
  const a = p(c1);
  const b = p(c2);
  return `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], cl(k)))).join(",")})`;
};

export const SHADOW = "0 40px 80px rgba(14,11,26,0.28), 0 8px 24px rgba(14,11,26,0.16)";
