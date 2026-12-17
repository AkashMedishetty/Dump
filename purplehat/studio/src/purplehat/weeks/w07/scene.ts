/**
 * PheWeek-07 · "MICE, letter by letter" (Anatomy · Fig. 02) as a halftone editorial collage, on a rostrum table.
 *
 * Every letter is cut with scissors out of the printed matter of its own kind of gathering, ransom-note style:
 *   M  from a halftone print of a real registration desk (OPAI 2025): people meeting.
 *   I  from a boarding pass (Class: Incentive), with a hotel key card.
 *   C  from a halftone print of a real conference stage (MBSE Summit 2025), with a real delegate badge.
 *   E  from an expo floor plan, with a halftone scrap of a real display build (ANMPICON 2025).
 * Hook: the four cut letters slam onto the table on four beats. Then, letter by letter, a fresh sheet is slid over;
 * the source print lies on it intact, the letter is lifted out of it (the hole stays) and labelled. Then the sheets
 * are pulled off again, MICE is back with its four words, the letters are cleared, the PhE mark prints in violet
 * halftone until it is solid, its dots drop on the beat and "We compose experiences." is laid down word by word.
 * Picture changes on twos (stop motion), except the dots' physics. Deterministic per frame.
 */
import TL from "./timeline.json";
import { GEOMETRY, drawCanvas, drop, restPose } from "../../../phe/brand/phe-logo.js";
import { buildStrip, buildTape, paperGround, strHash, type Built } from "../../mediums/collage/paper";
import { COL, FONT, boardingPass, canvas, contentPiece, cutLetter, floorPlan, hash, keyCard, photoPiece } from "./materials";

export const FPS = TL.fps;
export const FRAMES = TL.frames;
export const W = 1080, H = 1920;
export const B = (n: number) => TL.offset + n * TL.beat;

const EM = 660; // letter size, px (cap height 462)
const WEIGHT = 700;

const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const outCubic = (u: number) => 1 - (1 - u) ** 3;
const inCubic = (u: number) => u * u * u;
const outBack = (u: number, s = 1.2) => 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2;
const inOut = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - (-2 * u + 2) ** 3 / 2);
/** stop motion: the picture changes on twos, counted from a landing frame */
const twos = (f: number, land: number) => land + Math.floor((f - land) / 2) * 2;
const rad = (d: number) => (d * Math.PI) / 180;

// ------------------------------------------------------------------ the plan

type Pose = { x: number; y: number; rot: number };
interface SectionSpec {
  ch: "M" | "I" | "C" | "E";
  num: string;
  word: string;
  desc: [string, string];
  sheetBase: string;
  enter: [number, number, number]; // sheet slides in from this offset (px, px, deg)
  exit: [number, number, number];
  piece: Pose; // the source print on the sheet
  cut: [number, number]; // letter centre in the piece's own px
  lifted: Pose; // where the letter is put down after it is lifted out (frame px)
  numPos: Pose;
  wordPos: Pose;
  descPos: [Pose, Pose];
  accent?: { pos: Pose; from: [number, number, number] };
  credit?: { text: string; pos: Pose };
  tape: Pose;
  dot?: { x: number; y: number; r: number; onAccent?: boolean };
}

const SECTIONS: SectionSpec[] = [
  {
    ch: "M", num: "01", word: "Meetings", desc: ["Boardrooms, offsites,", "partner meets."], sheetBase: "#EFEBE3",
    enter: [1240, 40, 4], exit: [1300, -60, 6],
    piece: { x: 540, y: 566, rot: -1.5 }, cut: [452, 300],
    lifted: { x: 650, y: 1004, rot: 3.5 },
    numPos: { x: 104, y: 1262, rot: -2 }, wordPos: { x: 150, y: 1326, rot: -1.5 },
    descPos: [{ x: 160, y: 1412, rot: 1 }, { x: 178, y: 1462, rot: -0.6 }],
    credit: { text: "OPAI 2025", pos: { x: 742, y: 300, rot: 3 } },
    tape: { x: 150, y: 290, rot: -38 },
    dot: { x: 0, y: 0, r: 15 },
  },
  {
    ch: "I", num: "02", word: "Incentives", desc: ["Reward trips, planned", "door to door."], sheetBase: "#F4F1EB",
    enter: [-60, 2100, -3], exit: [80, 2200, -5],
    piece: { x: 724, y: 690, rot: 3 }, cut: [180, 470],
    lifted: { x: 330, y: 690, rot: -5 },
    numPos: { x: 104, y: 1262, rot: 2 }, wordPos: { x: 150, y: 1326, rot: 1.2 },
    descPos: [{ x: 160, y: 1412, rot: -1 }, { x: 172, y: 1462, rot: 0.8 }],
    accent: { pos: { x: 800, y: 1236, rot: 7 }, from: [700, 260, 14] },
    tape: { x: 742, y: 262, rot: 8 },
  },
  {
    ch: "C", num: "03", word: "Conferences", desc: ["Delegates, stage and AV,", "run as one show."], sheetBase: "#EFEBE3",
    enter: [-1240, -40, -4], exit: [-1300, 60, -6],
    piece: { x: 556, y: 590, rot: 1.2 }, cut: [392, 352],
    lifted: { x: 336, y: 1000, rot: -4 },
    numPos: { x: 104, y: 1262, rot: -1.5 }, wordPos: { x: 150, y: 1326, rot: -1 },
    descPos: [{ x: 160, y: 1412, rot: 0.8 }, { x: 178, y: 1462, rot: -0.8 }],
    accent: { pos: { x: 790, y: 1064, rot: 4 }, from: [600, 300, 16] },
    credit: { text: "MBSE Summit 2025 · PCCOE Pune", pos: { x: 470, y: 268, rot: -1.5 } },
    tape: { x: 952, y: 940, rot: 42 },
  },
  {
    ch: "E", num: "04", word: "Exhibitions", desc: ["Expo floors people", "actually want to visit."], sheetBase: "#F4F1EB",
    enter: [60, 2100, 3], exit: [-80, 2200, 5],
    piece: { x: 540, y: 596, rot: -1 }, cut: [450, 350],
    lifted: { x: 772, y: 1010, rot: 3 },
    numPos: { x: 104, y: 1262, rot: 1.5 }, wordPos: { x: 150, y: 1326, rot: 1 },
    descPos: [{ x: 160, y: 1412, rot: -0.8 }, { x: 168, y: 1462, rot: 0.6 }],
    accent: { pos: { x: 316, y: 1076, rot: -4 }, from: [-640, 300, -12] },
    credit: { text: "ANMPICON 2025", pos: { x: 150, y: 1186, rot: -2 } },
    tape: { x: 168, y: 300, rot: -40 },
    dot: { x: 0, y: 0, r: 15 },
  },
];

/** hook grid: the four letters, centres + tilt (frame px) */
const GRID: Pose[] = [
  { x: 470, y: 530, rot: -2.5 },
  { x: 818, y: 520, rot: 3.5 },
  { x: 366, y: 1056, rot: 1.8 },
  { x: 786, y: 1062, rot: -2.2 },
];
const FIG: Pose = { x: 110, y: 1372, rot: -1 };
const LABELS: Pose[] = [
  { x: 196, y: 760, rot: -3 },
  { x: 646, y: 680, rot: 4 },
  { x: 150, y: 1290, rot: 1.5 },
  { x: 600, y: 1306, rot: -2 },
];

// ------------------------------------------------------------------ assets

interface Sec {
  spec: SectionSpec;
  sheet: HTMLCanvasElement;
  piece: Built;
  holed: Built;
  letter: HTMLCanvasElement;
  num: Built;
  word: Built;
  desc: Built[];
  accent?: Built;
  credit?: Built;
  tape: Built;
  dot?: HTMLCanvasElement;
}
export interface Assets {
  base: HTMLCanvasElement;
  secs: Sec[];
  fig: Built;
  labels: Built[];
  tag: Built[];
  tagPos: Pose[];
  url: Built;
  urlPos: Pose;
  place: { x: number; y: number; k: number };
  bbox: { x: number; y: number; w: number; h: number };
  markMask: HTMLCanvasElement;
}

function loadImage(src: string) {
  return new Promise<HTMLImageElement>((res, rej) => {
    const i = new Image();
    i.onload = () => res(i);
    i.onerror = () => rej(new Error(`w07: could not load ${src}`));
    i.src = src;
  });
}

const N = (cell: number, angle = 45) => ({ cell, angle, ink: COL.ink, black: 0.06, white: 0.86, gamma: 0.85, local: 0.9 });
const V = (cell: number, angle = 15) => ({ cell, angle, ink: COL.violet, black: 0.06, white: 0.88, gamma: 0.8, local: 0.9 });

/** a die-cut dot sticker in Electric Blue (the one accent per composition) */
function sticker(r: number, seed: number) {
  const pad = 6, c = canvas(2 * r + 2 * pad, 2 * r + 2 * pad), g = c.getContext("2d")!;
  g.fillStyle = COL.blue;
  g.beginPath();
  g.arc(r + pad, r + pad, r, 0, Math.PI * 2);
  g.fill();
  // printed flat, with the odd fibre showing through
  g.globalCompositeOperation = "destination-out";
  for (let i = 0; i < 18; i++) {
    const a = hash(i, seed) * Math.PI * 2, d = Math.sqrt(hash(i, seed + 1)) * r * 0.9;
    g.globalAlpha = 0.25;
    g.beginPath();
    g.arc(r + pad + Math.cos(a) * d, r + pad + Math.sin(a) * d, 0.6, 0, Math.PI * 2);
    g.fill();
  }
  return c;
}

const strip = (text: string, kind: "word" | "num" | "desc" | "credit" | "label" | "fig", seed: number) => {
  switch (kind) {
    case "word":
      return buildStrip({ text, size: 84, tracking: -0.025, fg: COL.violet, bg: COL.white, font: FONT, padX: 24, padY: 22 }, seed);
    case "num":
      return buildStrip({ text, size: 30, tracking: 0.2, caps: true, fg: COL.warm, bg: COL.violet, font: FONT, weight: 600 }, seed);
    case "desc":
      return buildStrip({ text, size: 32, tracking: -0.005, fg: COL.ink, bg: COL.white, font: FONT, weight: 400, padX: 14, padY: 12 }, seed);
    case "credit":
      return buildStrip({ text, size: 22, tracking: 0.2, caps: true, fg: COL.ink, bg: COL.white, font: FONT, weight: 600 }, seed);
    case "label":
      return buildStrip({ text, size: 40, tracking: -0.01, fg: COL.warm, bg: COL.violet, font: FONT, padX: 16, padY: 14 }, seed);
    case "fig":
      return buildStrip({ text, size: 26, tracking: 0.2, caps: true, fg: COL.ink, bg: COL.white, font: FONT, weight: 600 }, seed);
  }
};

let cache: Promise<Assets> | null = null;
export function loadAssets(url: (p: string) => string) {
  if (!cache) cache = build(url);
  return cache;
}

async function build(url: (p: string) => string): Promise<Assets> {
  const P = (n: string) => loadImage(url(`purplehat/showreel/${n}.jpg`));
  const [desk, stage, badges, anm] = await Promise.all([P("opai-desk"), P("mbse-stage"), P("mbse-laminates"), P("anmpicon-letters")]);
  const base = paperGround(W + 60, H + 60, "#F4F1EB", 707);
  const secs: Sec[] = [];
  for (let k = 0; k < 4; k++) {
    const s = SECTIONS[k];
    const seed = strHash("w07" + s.ch);
    let piece: Built;
    let accent: Built | undefined;
    if (s.ch === "M") piece = photoPiece(desk, [300, 140, 1020, 760], 940, 700, ["torn", "cut", "torn", "cut"], V(7), seed);
    else if (s.ch === "I") {
      // the pass stands on end: rotate the landscape print a quarter turn
      const land = boardingPass(seed);
      const port = canvas(land.height, land.width), pg = port.getContext("2d")!;
      pg.translate(port.width, 0);
      pg.rotate(Math.PI / 2);
      pg.drawImage(land, 0, 0);
      piece = contentPiece(port, ["cut", "cut", "torn", "cut"], seed, 0.6);
      accent = contentPiece(keyCard(seed + 2), ["cut", "cut", "cut", "cut"], seed + 3);
    } else if (s.ch === "C") {
      piece = photoPiece(badges, [100, 330, 860, 742], 800, 690, ["torn", "cut", "cut", "torn"], N(6), seed);
      accent = photoPiece(stage, [150, 610, 1060, 260], 480, 150, ["torn", "cut", "torn", "cut"], V(4.5), seed + 3);
    } else {
      piece = contentPiece(floorPlan(900, 700, seed, [140, 640]), ["torn", "cut", "cut", "torn"], seed, 0.8);
      accent = photoPiece(anm, [0, 640, 960, 420], 420, 184, ["torn", "cut", "torn", "cut"], V(5), seed + 3);
    }
    const cut = cutLetter(piece, s.ch, EM, WEIGHT, s.cut[0], s.cut[1], seed + 17);
    secs.push({
      spec: s,
      sheet: paperGround(W + 80, H + 80, s.sheetBase, 900 + k),
      piece,
      holed: cut.holed,
      letter: cut.letter,
      num: strip(s.num, "num", seed + 30),
      word: strip(s.word, "word", seed + 31),
      desc: s.desc.map((d, i) => strip(d, "desc", seed + 32 + i)),
      accent,
      credit: s.credit ? strip(s.credit.text, "credit", seed + 40) : undefined,
      tape: buildTape(150, 44, seed + 50),
      dot: s.dot ? sticker(s.dot.r, seed + 60) : undefined,
    });
  }
  const fig = strip("MICE · Fig. 02 / 07", "fig", 4001);
  const labels = SECTIONS.map((s, i) => strip(s.word, "label", 4100 + i));
  // tagline: three hand-cut words, as in the collage medium's end card
  const words = ["We", "compose", "experiences."];
  const tsz = 92;
  const tag = words.map((w, i) =>
    buildStrip({ text: w, size: tsz, tracking: -0.02, fg: i === 1 ? COL.warm : COL.violet, bg: i === 1 ? COL.violet : COL.white, font: FONT, padX: tsz * 0.26, padY: tsz * 0.3 }, 77 + i),
  );
  const gap = tsz * 0.16;
  const l1 = tag[0].w + gap + tag[1].w;
  const tagPos: Pose[] = [
    { x: W / 2 - l1 / 2, y: 1150, rot: -1.5 },
    { x: W / 2 - l1 / 2 + tag[0].w + gap, y: 1150, rot: 1.2 },
    { x: W / 2 - tag[2].w / 2 + 18, y: 1274, rot: -0.8 },
  ];
  const urlB = buildStrip({ text: "purplehatevents.in", size: 26, tracking: 0.2, caps: true, fg: COL.ink, bg: COL.white, font: FONT }, 91);
  const urlPos = { x: W / 2 - urlB.w / 2, y: 1410, rot: 0.8 };
  const lw = 620, k = lw / 438.99;
  const place = { x: W / 2 - lw / 2, y: 600, k };
  const m = 20 * k;
  const bbox = { x: Math.floor(place.x - m), y: Math.floor(place.y - m), w: Math.ceil(GEOMETRY.width * k + 2 * m), h: Math.ceil(GEOMETRY.height * k + 2 * m) };
  const markMask = canvas(bbox.w, bbox.h);
  {
    const pose = restPose();
    for (const id of ["P", "h", "E"] as const) pose.dots[id].o = 0;
    drawCanvas(markMask.getContext("2d")!, { layout: "mark", x: place.x - bbox.x, y: place.y - bbox.y, scale: k, color: "#000000", pose });
  }
  return { base, secs, fig, labels, tag, tagPos, url: urlB, urlPos, place, bbox, markMask };
}

// ------------------------------------------------------------------ motion

interface XF {
  x: number;
  y: number;
  rot: number;
  s: number;
  lift: number;
}

/** a piece slid in by hand: from an offset, overshoots a hair, locks down on `land` (on twos) */
function slideIn(f: number, land: number, rest: Pose, from: [number, number, number], dur = 8): XF | null {
  if (f < land - dur) return null;
  const fq = Math.min(land, twos(f, land));
  const u = clamp01((fq - (land - dur)) / dur);
  const pu = outBack(u, 0.9);
  return { x: rest.x + from[0] * (1 - pu), y: rest.y + from[1] * (1 - pu), rot: rest.rot + from[2] * (1 - outCubic(u)), s: 1 + 0.035 * (1 - outCubic(u)), lift: 1 - outCubic(u) };
}
/** slammed down: dropped from above the table, big shadow to none, on twos */
function slam(f: number, land: number, rest: Pose, dur = 6): XF | null {
  if (f < land - dur) return null;
  const fq = Math.min(land, twos(f, land));
  const u = clamp01((fq - (land - dur)) / dur);
  const d = inCubic(u);
  const sk = (hash(land, 3) - 0.5) * 2;
  return { x: rest.x + sk * 30 * (1 - d), y: rest.y - 40 * (1 - d), rot: rest.rot + sk * 7 * (1 - d), s: 1 + 0.22 * (1 - d), lift: 1 - d };
}
/** the stop-motion boil: a piece never sits perfectly still between moves */
function boil(xf: XF, f: number, seed: number, amt = 1): XF {
  const q = Math.floor(f / 2);
  return { ...xf, x: xf.x + (hash(q, seed) - 0.5) * amt, y: xf.y + (hash(q, seed + 1) - 0.5) * amt, rot: xf.rot + (hash(q, seed + 2) - 0.5) * 0.1 * amt };
}

function shadow(g: CanvasRenderingContext2D, lift: number) {
  g.shadowColor = `rgba(26,16,51,${(0.2 + 0.08 * lift).toFixed(3)})`;
  g.shadowBlur = 2 + lift * 14;
  g.shadowOffsetX = 1.5 + lift * 10;
  g.shadowOffsetY = 2.5 + lift * 16;
}
function noShadow(g: CanvasRenderingContext2D) {
  g.shadowColor = "rgba(0,0,0,0)";
  g.shadowBlur = 0;
  g.shadowOffsetX = 0;
  g.shadowOffsetY = 0;
}

/** draw a built piece (centre anchor) or strip (left anchor, y = vertical centre) */
function put(g: CanvasRenderingContext2D, b: Built | HTMLCanvasElement, xf: XF, anchor: "centre" | "left" = "centre") {
  g.save();
  g.translate(xf.x, xf.y);
  g.rotate(rad(xf.rot));
  g.scale(xf.s, xf.s);
  shadow(g, xf.lift);
  if (b instanceof HTMLCanvasElement) g.drawImage(b, -b.width / 2, -b.height / 2);
  else g.drawImage(b.c, (anchor === "centre" ? -b.w / 2 : 0) - b.pad, -b.h / 2 - b.pad);
  g.restore();
}

// ------------------------------------------------------------------ sections

const SLIDE = 8; // frames a sheet takes to slide in

/** where the letter sits while still part of its print (frame px) */
function inPiece(s: SectionSpec, b: Built): Pose {
  const lx = s.cut[0] - b.w / 2, ly = s.cut[1] - b.h / 2, r = rad(s.piece.rot);
  return { x: s.piece.x + lx * Math.cos(r) - ly * Math.sin(r), y: s.piece.y + lx * Math.sin(r) + ly * Math.cos(r), rot: s.piece.rot };
}

function drawSection(g: CanvasRenderingContext2D, A: Assets, k: number, f: number) {
  const S = A.secs[k], s = S.spec, t0 = TL.sections[k], R = TL.rel;
  const at = (r: number) => Math.round(B(t0 + r));
  const sd = 300 + k * 40;
  const lift0 = at(R.lift), land = at(R.land);
  // the source print: intact until the scissors go in, then with the hole
  put(g, f < lift0 ? S.piece : S.holed, boil({ ...s.piece, s: 1, lift: 0 }, f, sd, 0.6));
  if (S.credit && s.credit && s.ch === "M") {
    const xf = slideIn(f, at(R.credit), s.credit.pos, [300, -120, 8], 7);
    if (xf) put(g, S.credit, boil(xf, f, sd + 9, 0.6), "left");
  }
  if (S.accent && s.accent && s.ch === "C") {
    const xf = slideIn(f, at(R.accent), s.accent.pos, s.accent.from);
    if (xf) put(g, S.accent, boil(xf, f, sd + 1, 0.8));
  }
  // the letter: lifted out of the print (snip, lift, carry, put down), on twos
  if (f >= lift0) {
    const from = inPiece(s, S.piece);
    const fq = Math.min(land, twos(f, lift0));
    const u = clamp01((fq - lift0) / (land - lift0));
    const mv = inOut(clamp01((u - 0.2) / 0.8));
    const up = u < 0.25 ? outCubic(u / 0.25) : 1 - 0.75 * outCubic(clamp01((u - 0.25) / 0.75));
    const settle = f >= land ? 0.25 * (1 - outCubic(clamp01((f - land) / 10))) : 0.25;
    const xf: XF = {
      x: from.x + (s.lifted.x - from.x) * mv,
      y: from.y + (s.lifted.y - from.y) * mv - 10 * (f < land ? up : 0),
      rot: from.rot + (s.lifted.rot - from.rot) * outBack(mv, 0.6),
      s: 1 + 0.05 * (f < land ? up : 0),
      lift: f < land ? up : settle,
    };
    put(g, S.letter, boil(xf, f, sd + 2, 0.9));
  }
  if (S.accent && s.accent && s.ch !== "C") {
    const xf = slideIn(f, at(R.accent), s.accent.pos, s.accent.from);
    if (xf) put(g, S.accent, boil(xf, f, sd + 1, 0.8));
  }
  // labels
  const nx = slideIn(f, at(R.num), s.numPos, [-420, 0, -4], 6);
  if (nx) put(g, S.num, boil(nx, f, sd + 3, 0.6), "left");
  const wx = slideIn(f, at(R.word), s.wordPos, [-760, 30, -5]);
  if (wx) put(g, S.word, boil(wx, f, sd + 4, 0.6), "left");
  S.desc.forEach((d, i) => {
    const dx = slideIn(f, at(R.desc[i]), s.descPos[i], [-700, 0, -3], 7);
    if (dx) put(g, d, boil(dx, f, sd + 5 + i, 0.5), "left");
  });
  if (S.credit && s.credit && s.ch !== "M") {
    const xf = slideIn(f, at(R.credit), s.credit.pos, [500, 0, 5], 7);
    if (xf) put(g, S.credit, boil(xf, f, sd + 9, 0.6), "left");
  }
  // the one blue: a dot sticker pressed on (M: the full stop; I: the trip's end; E: you are here)
  if (S.dot && s.dot) {
    const d = dotPos(A, k);
    const land2 = at(R.tape) + (s.ch === "M" ? -6 : 0);
    if (f >= land2 - 4) {
      const u = clamp01((twos(f, land2) - (land2 - 4)) / 4);
      put(g, S.dot, { x: d.x, y: d.y - 18 * (1 - u), rot: 0, s: 1 + 0.5 * (1 - inCubic(u)), lift: 1 - u });
    }
  }
  // tape slapped on
  const tl = at(R.tape);
  if (f >= tl - 4) {
    const u = clamp01((twos(f, tl) - (tl - 4)) / 4);
    put(g, S.tape, { x: s.tape.x, y: s.tape.y, rot: s.tape.rot + (1 - u) * 6, s: 1 + (1 - outCubic(u)) * 0.35, lift: 1 - u });
  }
}

/** where each section's blue dot sticker goes */
function dotPos(A: Assets, k: number) {
  const S = A.secs[k], s = S.spec;
  if (s.ch === "M") {
    // the full stop after "Meetings": on the strip's baseline, just past its right end
    const r = rad(s.wordPos.rot);
    const dx = S.word.w + 18, dy = 30;
    return { x: s.wordPos.x + dx * Math.cos(r) - dy * Math.sin(r), y: s.wordPos.y + dx * Math.sin(r) + dy * Math.cos(r) };
  }
  // E: "you are here" on the floor plan, in piece px (140, 640) relative to the piece's centre
  const b = S.piece, lx = 140 - b.w / 2, ly = 640 - b.h / 2 - 3, r = rad(s.piece.rot);
  return { x: s.piece.x + lx * Math.cos(r) - ly * Math.sin(r), y: s.piece.y + lx * Math.sin(r) + ly * Math.cos(r) };
}

// ------------------------------------------------------------------ sheets

function sheetXF(k: number, f: number): { dx: number; dy: number; rot: number; moving: boolean } | null {
  const s = SECTIONS[k];
  const t1 = Math.round(B(TL.sections[k])), t0 = t1 - SLIDE;
  if (f < t0) return null;
  const e0 = Math.round(B(TL.collapse[3 - k])), e1 = e0 + SLIDE;
  if (f >= e1) return null;
  if (f >= e0) {
    const u = clamp01((twos(f, e0) - e0) / SLIDE);
    const p = inCubic(u);
    return { dx: s.exit[0] * p, dy: s.exit[1] * p, rot: s.exit[2] * p, moving: true };
  }
  const u = clamp01((Math.min(t1, twos(f, t1)) - t0) / SLIDE);
  const p = 1 - outCubic(u);
  return { dx: s.enter[0] * p, dy: s.enter[1] * p, rot: s.enter[2] * p, moving: u < 1 };
}

function drawSheet(g: CanvasRenderingContext2D, A: Assets, k: number, f: number, xf: { dx: number; dy: number; rot: number; moving: boolean }) {
  g.save();
  g.translate(W / 2 + xf.dx, H / 2 + xf.dy);
  g.rotate(rad(xf.rot));
  g.translate(-W / 2, -H / 2);
  if (xf.moving) {
    g.shadowColor = "rgba(26,16,51,0.28)";
    g.shadowBlur = 26;
    g.shadowOffsetX = 8;
    g.shadowOffsetY = 14;
  }
  g.drawImage(A.secs[k].sheet, -40, -40);
  noShadow(g);
  drawSection(g, A, k, f);
  g.restore();
}

// ------------------------------------------------------------------ hook grid, collapse labels, clear

function clearXF(i: number, n: number, f: number, base: XF, rest: Pose): XF | null {
  const [c0, c1] = TL.clear;
  const start = Math.round(B(c0) + (i / Math.max(1, n - 1)) * (B(c1) - B(c0)));
  if (f < start) return base;
  const u = clamp01((twos(f, start) - start) / 10);
  if (u >= 1) return null;
  const dx = rest.x - 540, dy = rest.y - 960, L = Math.hypot(dx, dy) || 1;
  const dist = 1700 * inCubic(u);
  return { ...base, x: base.x + (dx / L) * dist, y: base.y + (dy / L) * dist, rot: base.rot + (hash(i, 9) - 0.5) * 30 * inCubic(u), s: base.s * (1 + 0.05 * outCubic(clamp01(u * 3))), lift: Math.max(base.lift, outCubic(clamp01(u * 3))) };
}

function drawHook(g: CanvasRenderingContext2D, A: Assets, f: number) {
  const items: Array<{ b: Built | HTMLCanvasElement; xf: XF; anchor: "centre" | "left"; rest: Pose }> = [];
  A.secs.forEach((S, i) => {
    const xf = slam(f, Math.round(B(TL.hook.letters[i])), GRID[i]);
    if (xf) items.push({ b: S.letter, xf: boil(xf, f, 500 + i, 0.9), anchor: "centre", rest: GRID[i] });
  });
  const fx = slideIn(f, Math.round(B(TL.hook.fig)), FIG, [-500, 0, -4], 7);
  if (fx) items.push({ b: A.fig, xf: boil(fx, f, 520, 0.5), anchor: "left", rest: FIG });
  A.labels.forEach((b, i) => {
    const xf = slideIn(f, Math.round(B(TL.labels[i])), LABELS[i], [i % 2 ? 520 : -520, 0, i % 2 ? 6 : -6], 6);
    if (xf) items.push({ b, xf: boil(xf, f, 540 + i, 0.5), anchor: "left", rest: { ...LABELS[i], x: LABELS[i].x + 160 } });
  });
  // the clear-away: top-most first
  const n = items.length;
  for (let i = n - 1, j = 0; i >= 0; i--, j++) {
    const it = items[i];
    const xf = clearXF(j, n, f, it.xf, it.rest);
    if (!xf) items.splice(i, 1);
    else it.xf = xf;
  }
  for (const it of items) put(g, it.b, it.xf, it.anchor);
}

// ------------------------------------------------------------------ end card

function drawMark(g: CanvasRenderingContext2D, A: Assets, f: number) {
  const fl0 = B(TL.flood[0]), fl1 = B(TL.flood[1]);
  if (f < fl0) return;
  const { bbox } = A;
  if (f < fl1) {
    // printed as a violet halftone that gains until the cells close up and the mark is solid ink
    const p = clamp01((twos(f, fl0) - fl0) / (fl1 - fl0));
    const c = canvas(bbox.w, bbox.h), cg = c.getContext("2d")!;
    const cell = 9, ang = rad(15), ca = Math.cos(ang), sa = Math.sin(ang);
    const n = Math.ceil(Math.hypot(bbox.w, bbox.h) / cell) + 2;
    cg.fillStyle = COL.violet;
    cg.beginPath();
    for (let j = -n; j <= n; j++)
      for (let i = -n; i <= n; i++) {
        const x = bbox.w / 2 + (i * ca - j * sa) * cell, y = bbox.h / 2 + (i * sa + j * ca) * cell;
        if (x < -cell || y < -cell || x > bbox.w + cell || y > bbox.h + cell) continue;
        const xn = x / bbox.w;
        const local = clamp01((p * 1.7 - xn * 0.7 - hash(i * 7919 + j, 3) * 0.22) * 1.7);
        if (local <= 0) continue;
        const r = cell * 0.78 * outCubic(local);
        cg.moveTo(x + r, y);
        cg.arc(x, y, r, 0, Math.PI * 2);
      }
    cg.fill();
    cg.globalCompositeOperation = "destination-in";
    cg.drawImage(A.markMask, 0, 0);
    g.drawImage(c, bbox.x, bbox.y);
    return;
  }
  const pose = restPose();
  const ids = ["P", "h", "E"] as const;
  ids.forEach((id, i) => {
    const landF = B(TL.dots[i]);
    const tl = (f - landF) / FPS;
    const dotY = A.place.y + 147 * A.place.k;
    const Hh = (dotY + 80) / A.place.k;
    const tf = Math.sqrt((2 * Hh) / 4200);
    if (tl < -tf) pose.dots[id].o = 0;
    else pose.dots[id] = drop(tl, { H: Hh, fadeIn: false });
  });
  const w0 = B(TL.word);
  const wu = clamp01((f - w0) / 12);
  pose.word = { y: (1 - outCubic(wu)) * 60, o: f >= w0 ? 1 : 0 };
  drawCanvas(g, { layout: "primary", x: A.place.x, y: A.place.y, scale: A.place.k, variant: "twotone", pose });
}

// ------------------------------------------------------------------ frame

/** the table jolts a hair when a letter is slammed down or a sheet lands */
function jolt(f: number) {
  const hits = [...TL.hook.letters.map((b) => Math.round(B(b)))];
  let x = 0, y = 0;
  for (const h of hits) {
    const d = f - h;
    if (d >= 0 && d < 4) {
      const a = (4 - d) / 4;
      x += (hash(h, 11) - 0.5) * 7 * a;
      y += 4 * a * (d % 2 ? -0.5 : 1);
    }
  }
  return { x, y };
}

export function renderFrame(g: CanvasRenderingContext2D, A: Assets, f: number) {
  noShadow(g);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalAlpha = 1;
  g.globalCompositeOperation = "source-over";
  const j = jolt(f);
  g.translate(j.x, j.y);
  g.drawImage(A.base, -30, -30);
  // which sheets are on the table; skip whatever a settled sheet covers completely
  const xfs = [0, 1, 2, 3].map((k) => sheetXF(k, f));
  let from = -1;
  for (let k = 3; k >= 0; k--)
    if (xfs[k] && !xfs[k]!.moving) {
      from = k;
      break;
    }
  if (from < 0) {
    drawHook(g, A, f);
    drawMark(g, A, f);
    if (f >= B(TL.tag[0]) - 10) {
      const tagFrom: Array<[number, number, number]> = [
        [-260, 120, -6],
        [260, 120, 6],
        [0, 260, -4],
      ];
      A.tag.forEach((b, i) => {
        const xf = slideIn(f, Math.round(B(TL.tag[i])), A.tagPos[i], tagFrom[i]);
        if (xf) put(g, b, xf, "left");
      });
    }
    const ux = slideIn(f, Math.round(B(TL.url)), A.urlPos, [0, 200, 3]);
    if (ux) put(g, A.url, ux, "left");
  }
  for (let k = Math.max(0, from); k < 4; k++) if (xfs[k]) drawSheet(g, A, k, f, xfs[k]!);
  g.setTransform(1, 0, 0, 1, 0, 0);
}
