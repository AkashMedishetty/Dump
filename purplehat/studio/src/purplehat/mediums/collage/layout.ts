/**
 * Where every scrap goes, for 9:16 and a 16:9 recomposition. Rest poses are in frame px (centre + rotation);
 * `from` is the slide-in offset (px, px, degrees) the piece arrives from. Beats come from timeline.json.
 */
import type { Edge, ScreenOpts } from "./paper";

export type Crop = [number, number, number, number];

export interface PhotoL {
  kind: "photo";
  id: string;
  src: string;
  crop: Crop;
  w: number;
  h: number;
  cx: number;
  cy: number;
  rot: number;
  edges: [Edge, Edge, Edge, Edge];
  screen: ScreenOpts;
  shape?: "rect" | "circle" | "pill";
  beat: number;
  from: [number, number, number];
}
export interface StripL {
  kind: "strip";
  id: string;
  text: string;
  style: "violet" | "night" | "white" | "sub";
  /** left edge and vertical centre of the strip, px */
  x: number;
  y: number;
  rot: number;
  beat: number;
  from: [number, number, number];
  size?: number;
}
export interface TapeL {
  kind: "tape";
  id: string;
  w: number;
  h: number;
  cx: number;
  cy: number;
  rot: number;
  beat: number;
}
export type El = PhotoL | StripL | TapeL;

export interface Spec {
  name: "9x16" | "16x9";
  W: number;
  H: number;
  els: El[];
  /** blue marker loop on a photo: centre in the photo's local px, radii, tilt */
  marker: { on: string; u: number; v: number; rx: number; ry: number; tilt: number };
  logo: { width: number; cx: number; top: number };
  /** where the blade cuts the mark out of the collage, relative to the logo's final place (px) */
  cut: { dx: number; dy: number };
  /** tagline strips: "We" / "compose" / "experiences." rest positions (left x, centre y, rot) */
  tag: Array<{ x: number; y: number; rot: number }>;
  tagSize: number;
  url: { x: number; y: number; rot: number };
  /** frame px centre the clear-away pushes pieces away from */
  centre: [number, number];
}

const N = (cell: number, angle = 45): ScreenOpts => ({ cell, angle, ink: "#1A1033", black: 0.08, white: 0.88, gamma: 0.95, local: 0.8 });
const V = (cell: number, angle = 15): ScreenOpts => ({ cell, angle, ink: "#2A0D6E", black: 0.08, white: 0.9, gamma: 0.9, local: 0.8 });

const P = (src: string) => `purplehat/showreel/${src}.jpg`;

export const SPEC_9x16: Spec = {
  name: "9x16",
  W: 1080,
  H: 1920,
  els: [
    { kind: "photo", id: "opai-scan", src: P("opai-scan"), crop: [0, 130, 1400, 720], w: 820, h: 420, cx: 440, cy: 470, rot: -2, edges: ["torn", "cut", "torn", "cut"], screen: V(6), beat: 0, from: [-1000, 80, -9] },
    { kind: "photo", id: "opai-desk", src: P("opai-desk"), crop: [0, 300, 1000, 400], w: 440, h: 176, cx: 820, cy: 708, rot: 3, edges: ["cut", "cut", "cut", "cut"], shape: "pill", screen: N(5), beat: 1, from: [760, -60, 11] },
    { kind: "tape", id: "tape-1", w: 150, h: 44, cx: 118, cy: 290, rot: -36, beat: 2 },
    { kind: "tape", id: "tape-2", w: 120, h: 40, cx: 880, cy: 270, rot: 32, beat: 2.5 },
    { kind: "strip", id: "opai", text: "OPAI 2025", style: "violet", x: 104, y: 690, rot: -3, beat: 3, from: [-620, 0, -4] },
    { kind: "photo", id: "mbse-stage", src: P("mbse-stage"), crop: [40, 300, 1110, 560], w: 860, h: 450, cx: 640, cy: 1030, rot: 1.5, edges: ["torn", "cut", "torn", "cut"], screen: N(6), beat: 4, from: [-980, 120, 7] },
    { kind: "photo", id: "mbse-crew", src: P("mbse-crew"), crop: [150, 400, 1060, 380], w: 500, h: 210, cx: 300, cy: 1250, rot: -3, edges: ["cut", "cut", "cut", "cut"], shape: "pill", screen: V(5), beat: 5, from: [-700, 320, -9] },
    { kind: "photo", id: "mbse-laminates", src: P("mbse-laminates"), crop: [80, 70, 800, 800], w: 260, h: 260, cx: 915, cy: 1290, rot: 8, edges: ["cut", "cut", "cut", "cut"], shape: "circle", screen: N(5), beat: 6, from: [560, 420, 16] },
    { kind: "tape", id: "tape-3", w: 110, h: 38, cx: 916, cy: 1166, rot: 6, beat: 6.5 },
    { kind: "strip", id: "mbse", text: "MBSE Summit 2025", style: "night", x: 300, y: 846, rot: -2, beat: 7, from: [720, 0, 5] },
    { kind: "strip", id: "mbse-sub", text: "INCOSE India · PCCOE Pune", style: "sub", x: 330, y: 906, rot: 1.5, beat: 7.5, from: [720, 0, 4] },
    { kind: "photo", id: "anmpicon-letters", src: P("anmpicon-letters"), crop: [0, 490, 960, 520], w: 720, h: 390, cx: 470, cy: 1690, rot: -2, edges: ["torn", "cut", "cut", "cut"], screen: V(6), beat: 8, from: [120, 760, 9] },
    { kind: "strip", id: "anmpicon", text: "ANMPICON 2025", style: "white", x: 470, y: 1400, rot: -2.5, beat: 9, from: [-700, 0, -5] },
    { kind: "tape", id: "tape-4", w: 130, h: 42, cx: 160, cy: 1508, rot: -40, beat: 9.5 },
    { kind: "strip", id: "anmpicon-sub", text: "AIG Hospital, Hyderabad", style: "sub", x: 500, y: 1460, rot: 1, beat: 10, from: [-700, 0, 3] },
    { kind: "strip", id: "asicon", text: "TG ASICON 2026", style: "violet", x: 548, y: 262, rot: 2.5, beat: 10.5, from: [700, -40, 6] },
  ],
  marker: { on: "opai-scan", u: 52, v: 70, rx: 92, ry: 66, tilt: -10 },
  cut: { dx: -30, dy: -270 },
  logo: { width: 640, cx: 540, top: 610 },
  tag: [
    { x: 0, y: 1120, rot: -1.5 },
    { x: 0, y: 1120, rot: 1.2 },
    { x: 0, y: 1244, rot: -0.8 },
  ],
  tagSize: 92,
  url: { x: 0, y: 1400, rot: 0.8 },
  centre: [540, 1010],
};

export const SPEC_16x9: Spec = {
  name: "16x9",
  W: 1920,
  H: 1080,
  els: [
    { kind: "photo", id: "opai-desk", src: P("opai-desk"), crop: [0, 70, 1500, 930], w: 700, h: 434, cx: 380, cy: 300, rot: -2.5, edges: ["torn", "cut", "torn", "cut"], screen: N(8), beat: 0, from: [-980, 60, -9] },
    { kind: "photo", id: "opai-scan", src: P("opai-scan"), crop: [560, 60, 900, 860], w: 420, h: 402, cx: 640, cy: 690, rot: 3.5, edges: ["cut", "torn", "cut", "torn"], screen: V(7), beat: 1, from: [-300, 700, 11] },
    { kind: "tape", id: "tape-1", w: 140, h: 42, cx: 64, cy: 110, rot: -38, beat: 2 },
    { kind: "tape", id: "tape-2", w: 130, h: 40, cx: 660, cy: 488, rot: 6, beat: 2.5 },
    { kind: "strip", id: "opai", text: "OPAI 2025", style: "violet", x: 110, y: 560, rot: -3, beat: 3, from: [-620, 0, -4] },
    { kind: "photo", id: "mbse-stage", src: P("mbse-stage"), crop: [110, 120, 1080, 780], w: 660, h: 449, cx: 1080, cy: 330, rot: 1.8, edges: ["torn", "torn", "cut", "cut"], screen: N(8), beat: 4, from: [0, -700, 7] },
    { kind: "photo", id: "mbse-crew", src: P("mbse-crew"), crop: [0, 140, 1280, 820], w: 560, h: 358, cx: 1130, cy: 760, rot: -3, edges: ["cut", "cut", "torn", "torn"], screen: V(7), beat: 5, from: [300, 640, -9] },
    { kind: "photo", id: "mbse-laminates", src: P("mbse-laminates"), crop: [40, 60, 880, 1160], w: 290, h: 380, cx: 1500, cy: 300, rot: 6, edges: ["cut", "torn", "cut", "torn"], screen: N(7), beat: 6, from: [600, -400, 16] },
    { kind: "tape", id: "tape-3", w: 120, h: 40, cx: 1490, cy: 112, rot: 4, beat: 6.5 },
    { kind: "strip", id: "mbse", text: "MBSE Summit 2025", style: "night", x: 860, y: 560, rot: -2, beat: 7, from: [720, 0, 5] },
    { kind: "strip", id: "mbse-sub", text: "INCOSE India · PCCOE Pune", style: "sub", x: 900, y: 628, rot: 1.5, beat: 7.5, from: [720, 0, 4] },
    { kind: "photo", id: "anmpicon-letters", src: P("anmpicon-letters"), crop: [0, 470, 960, 840], w: 520, h: 453, cx: 1640, cy: 760, rot: 2.5, edges: ["torn", "cut", "cut", "torn"], screen: V(7.5), beat: 8, from: [700, 300, 9] },
    { kind: "strip", id: "anmpicon", text: "ANMPICON 2025", style: "white", x: 1400, y: 560, rot: -2.5, beat: 9, from: [700, 0, -5] },
    { kind: "tape", id: "tape-4", w: 130, h: 42, cx: 1860, cy: 560, rot: 70, beat: 9.5 },
    { kind: "strip", id: "anmpicon-sub", text: "AIG Hospital, Hyderabad", style: "sub", x: 1420, y: 1000, rot: 1, beat: 10, from: [700, 0, 3] },
    { kind: "strip", id: "asicon", text: "TG ASICON 2026", style: "violet", x: 100, y: 960, rot: 2.5, beat: 10.5, from: [-700, 40, 6] },
  ],
  marker: { on: "opai-scan", u: -94, v: 54, rx: 116, ry: 84, tilt: -12 },
  cut: { dx: 0, dy: 120 },
  logo: { width: 560, cx: 960, top: 230 },
  tag: [
    { x: 0, y: 700, rot: -1.5 },
    { x: 0, y: 700, rot: 1.2 },
    { x: 0, y: 700, rot: -0.8 },
  ],
  tagSize: 72,
  url: { x: 0, y: 860, rot: 0.8 },
  centre: [960, 420],
};
