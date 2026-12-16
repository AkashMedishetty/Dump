/**
 * "We compose experiences." as an editorial halftone paper collage. One Canvas 2D renderer, two layouts.
 *
 * Story (120 bpm, one beat = 15 frames): real event photos, screened to one-ink halftone and torn from the page,
 * slide in and lock onto warm paper on the beat (animated on twos, like stop-motion under a rostrum camera);
 * tape, a blue marker loop and hand-cut labels name each real event. Then a blade follows the PhE strokes through
 * the finished collage, every other scrap is lifted away, the cut-out mark floods with violet ink dot by dot until
 * it is solid, its three blue paper dots drop on the beat and the line "We compose experiences." is laid down
 * word by word.
 */
import TL from "./timeline.json";
import { GEOMETRY, drawCanvas, drop, restPose } from "../../../phe/brand/phe-logo.js";
import { buildPiece, buildStrip, buildTape, canvas, hash, paperGround, rng, strHash, type Built } from "./paper";
import type { El, Spec } from "./layout";

export const FPS = TL.fps;
export const FRAMES = TL.frames;
export const B = (n: number) => TL.offset + n * TL.beat;
const FONT = "PheSans, 'DM Sans', Arial, sans-serif";

const COL = { warm: "#F4F1EB", white: "#FFFFFF", violet: "#2A0D6E", blue: "#2563EB", ink: "#1A1033" };

const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const outCubic = (u: number) => 1 - (1 - u) ** 3;
const inCubic = (u: number) => u * u * u;
const outBack = (u: number, s = 1.25) => 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2;
const inOut = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - (-2 * u + 2) ** 3 / 2);

// ------------------------------------------------------------------ assets

export interface Assets {
  spec: Spec;
  ground: HTMLCanvasElement;
  built: Record<string, Built>;
  tag: Built[];
  tagPos: Array<{ x: number; y: number; rot: number }>;
  url: Built;
  urlPos: { x: number; y: number; rot: number };
  place: { x: number; y: number; k: number };
  bbox: { x: number; y: number; w: number; h: number };
  markMask: HTMLCanvasElement; // full mark strokes (no dots), bbox-sized
  snapshot?: HTMLCanvasElement;
}

const STRIP_STYLE: Record<string, { fg: string; bg: string; size: number; tracking: number; caps: boolean }> = {
  violet: { fg: COL.warm, bg: COL.violet, size: 46, tracking: 0.1, caps: true },
  night: { fg: COL.warm, bg: COL.ink, size: 46, tracking: 0.1, caps: true },
  white: { fg: COL.violet, bg: COL.white, size: 46, tracking: 0.1, caps: true },
  sub: { fg: COL.ink, bg: COL.white, size: 25, tracking: 0.2, caps: true },
};

function loadImage(src: string) {
  return new Promise<HTMLImageElement>((res, rej) => {
    const i = new Image();
    i.onload = () => res(i);
    i.onerror = () => rej(new Error(`collage: could not load ${src}`));
    i.src = src;
  });
}

const cache: Record<string, Promise<Assets>> = {};

export function loadAssets(spec: Spec, url: (p: string) => string): Promise<Assets> {
  if (!cache[spec.name]) cache[spec.name] = build(spec, url);
  return cache[spec.name];
}

async function build(spec: Spec, url: (p: string) => string): Promise<Assets> {
  const ground = paperGround(spec.W, spec.H, COL.warm, 1927);
  const built: Record<string, Built> = {};
  for (const e of spec.els) {
    const seed = strHash(spec.name + e.id);
    if (e.kind === "photo") {
      const img = await loadImage(url(e.src));
      built[e.id] = buildPiece(img, e.crop, e.w, e.h, e.edges, e.screen, seed, e.shape);
    } else if (e.kind === "strip") {
      const st = STRIP_STYLE[e.style];
      built[e.id] = buildStrip({ text: e.text, size: e.size ?? st.size, tracking: st.tracking, caps: st.caps, fg: st.fg, bg: st.bg, font: FONT }, seed);
    } else {
      built[e.id] = buildTape(e.w, e.h, seed);
    }
  }
  // tagline: three hand-cut words, "compose" knocked out of violet stock
  const words = ["We", "compose", "experiences."];
  const tag = words.map((w, i) =>
    buildStrip({ text: w, size: spec.tagSize, tracking: -0.02, fg: i === 1 ? COL.warm : COL.violet, bg: i === 1 ? COL.violet : COL.white, font: FONT, padX: spec.tagSize * 0.26, padY: spec.tagSize * 0.3 }, 77 + i),
  );
  const tagPos = spec.tag.map((p) => ({ ...p }));
  const gap = spec.tagSize * 0.16;
  if (spec.name === "9x16") {
    const l1 = tag[0].w + gap + tag[1].w;
    tagPos[0].x = spec.W / 2 - l1 / 2;
    tagPos[1].x = tagPos[0].x + tag[0].w + gap;
    tagPos[2].x = spec.W / 2 - tag[2].w / 2 + 18;
  } else {
    const l = tag[0].w + tag[1].w + tag[2].w + 2 * gap;
    tagPos[0].x = spec.W / 2 - l / 2;
    tagPos[1].x = tagPos[0].x + tag[0].w + gap;
    tagPos[2].x = tagPos[1].x + tag[1].w + gap;
  }
  const urlB = buildStrip({ text: "purplehatevents.in", size: 26, tracking: 0.2, caps: true, fg: COL.ink, bg: COL.white, font: FONT }, 91);
  const urlPos = { ...spec.url, x: spec.W / 2 - urlB.w / 2 };
  // logo placement (primary lockup; the mark is its top part, same origin)
  const k = spec.logo.width / 438.99;
  const place = { x: spec.logo.cx - spec.logo.width / 2, y: spec.logo.top, k };
  const m = 20 * k;
  const bbox = { x: Math.floor(place.x - m), y: Math.floor(place.y - m), w: Math.ceil(GEOMETRY.width * k + 2 * m), h: Math.ceil(GEOMETRY.height * k + 2 * m) };
  const markMask = maskCanvas(bbox, place, 1);
  return { spec, ground, built, tag, tagPos, url: urlB, urlPos, place, bbox, markMask };
}

const STROKES = GEOMETRY.strokes as Array<{ id: string; len: number }>;
const TOTAL_LEN = STROKES.reduce((s, x) => s + x.len, 0);

/** the mark's strokes (no dots), cut along their centre lines up to progress p (0..1), into a bbox-sized canvas */
function maskCanvas(bbox: Assets["bbox"], place: Assets["place"], p: number) {
  const c = canvas(bbox.w, bbox.h), g = c.getContext("2d")!;
  const pose = restPose();
  let acc = 0;
  for (const s of STROKES) {
    const a = acc / TOTAL_LEN, b = (acc + s.len) / TOTAL_LEN;
    acc += s.len;
    const u = clamp01((p - a) / (b - a));
    (pose.strokes as Record<string, [number, number]>)[s.id] = [0, u];
  }
  for (const id of ["P", "h", "E"] as const) pose.dots[id].o = 0;
  drawCanvas(g, { layout: "mark", x: place.x - bbox.x, y: place.y - bbox.y, scale: place.k, color: "#000000", pose });
  return c;
}

/**
 * The white paper core along the blade's path: the same master centre lines stroked a little wider than the mark,
 * cut up to progress p. Only used under the cut-out while it is a scrap of collage; the finished logo is drawCanvas.
 */
function rimCanvas(bbox: Assets["bbox"], place: Assets["place"], p: number, rimPx: number) {
  const c = canvas(bbox.w, bbox.h), g = c.getContext("2d")!;
  g.translate(place.x - bbox.x, place.y - bbox.y);
  g.scale(place.k, place.k);
  g.strokeStyle = "#FFFFFF";
  g.lineCap = "round";
  g.lineJoin = "round";
  g.lineWidth = GEOMETRY.w + (2 * rimPx) / place.k;
  let acc = 0;
  for (const st of GEOMETRY.strokes as Array<{ id: string; d: string; len: number }>) {
    const a = acc / TOTAL_LEN, b = (acc + st.len) / TOTAL_LEN;
    acc += st.len;
    const u = clamp01((p - a) / (b - a));
    if (u <= 0) continue;
    g.setLineDash(u < 1 ? [u * st.len, st.len * 3] : []);
    g.stroke(new Path2D(st.d));
  }
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.setLineDash([]);
  return c;
}

// ------------------------------------------------------------------ motion

interface XF {
  x: number;
  y: number;
  rot: number;
  s: number;
  lift: number; // 0 flat on the paper .. 1 held above it
  on: boolean;
}

/** stop-motion: picture changes on twos, counted from the element's own landing frame */
const twos = (f: number, land: number) => land + Math.floor((f - land) / 2) * 2;

function restOf(e: El) {
  if (e.kind === "strip") return { x: e.x, y: e.y, rot: e.rot };
  return { x: e.cx, y: e.cy, rot: e.rot };
}

const ARRIVE = 8; // frames of slide before a piece locks down

/** collage-phase transform of an element at frame f */
function arrive(e: El, f: number, boil: boolean): XF {
  const land = Math.round(B(e.beat));
  const r = restOf(e);
  const seed = strHash(e.id);
  const bx = boil ? (hash(Math.floor(f / 2), seed) - 0.5) * 1.0 : 0;
  const by = boil ? (hash(Math.floor(f / 2), seed + 1) - 0.5) * 1.0 : 0;
  const br = boil ? (hash(Math.floor(f / 2), seed + 2) - 0.5) * 0.12 : 0;
  if (f < land - ARRIVE) return { ...r, s: 1, lift: 1, on: false };
  if (e.kind === "tape") {
    // tape is slapped down: drops in scale, no slide
    const fq = twos(f, land);
    const u = clamp01((fq - (land - 4)) / 4);
    return { x: r.x + bx, y: r.y + by, rot: r.rot + (1 - u) * 6 + br, s: 1 + (1 - outCubic(u)) * 0.35, lift: 1 - u, on: f >= land - 4 };
  }
  const from = e.from;
  const fq = Math.min(land, twos(f, land));
  const u = clamp01((fq - (land - ARRIVE)) / ARRIVE);
  const pu = outBack(u, 0.9);
  return {
    x: r.x + from[0] * (1 - pu) + bx,
    y: r.y + from[1] * (1 - pu) + by,
    rot: r.rot + from[2] * (1 - outCubic(u)) + br,
    s: 1 + 0.035 * (1 - outCubic(u)),
    lift: 1 - outCubic(u),
    on: true,
  };
}

/** the clear-away: pieces are lifted and slid off the page, top-most first */
function leave(e: El, idx: number, n: number, f: number, spec: Spec, base: XF): XF {
  const [c0, c1] = TL.clear;
  const start = B(c0) + Math.round(((n - 1 - idx) / Math.max(1, n - 1)) * (B(c1) - B(c0) - 8));
  if (f < start) return base;
  const fq = twos(f, start);
  const u = clamp01((fq - start) / 10);
  const r = restOf(e);
  let dx = r.x - spec.centre[0], dy = r.y - spec.centre[1];
  if (e.kind === "strip") dx += 400; // strips are left-anchored: their centre is further right
  const L = Math.hypot(dx, dy) || 1;
  const dist = 1500 * inCubic(u);
  const h = hash(idx, 5) - 0.5;
  return { ...base, x: base.x + (dx / L) * dist, y: base.y + (dy / L) * dist, rot: base.rot + h * 22 * inCubic(u), s: base.s * (1 + 0.04 * outCubic(clamp01(u * 3))), lift: Math.max(base.lift, outCubic(clamp01(u * 3))), on: u < 1 };
}

// ------------------------------------------------------------------ drawing

function shadow(g: CanvasRenderingContext2D, lift: number) {
  g.shadowColor = `rgba(26,16,51,${(0.2 + 0.08 * lift).toFixed(3)})`;
  g.shadowBlur = 2 + lift * 12;
  g.shadowOffsetX = 1.5 + lift * 9;
  g.shadowOffsetY = 2.5 + lift * 15;
}
function noShadow(g: CanvasRenderingContext2D) {
  g.shadowColor = "rgba(0,0,0,0)";
  g.shadowBlur = 0;
  g.shadowOffsetX = 0;
  g.shadowOffsetY = 0;
}

function drawBuilt(g: CanvasRenderingContext2D, b: Built, xf: XF, anchor: "centre" | "left") {
  g.save();
  g.translate(xf.x, xf.y);
  g.rotate((xf.rot * Math.PI) / 180);
  g.scale(xf.s, xf.s);
  shadow(g, xf.lift);
  const ox = anchor === "centre" ? -b.w / 2 : 0;
  g.drawImage(b.c, ox - b.pad, -b.h / 2 - b.pad);
  g.restore();
}

/** a hand-drawn marker loop (1.15 turns, slightly wobbly), drawn on along its length by progress p */
function marker(g: CanvasRenderingContext2D, A: Assets, xf: XF, p: number) {
  if (p <= 0) return;
  const m = A.spec.marker;
  g.save();
  g.translate(xf.x, xf.y);
  g.rotate((xf.rot * Math.PI) / 180);
  g.scale(xf.s, xf.s);
  g.translate(m.u, m.v);
  g.rotate((m.tilt * Math.PI) / 180);
  const N = 120, turns = 1.12, a0 = -2.2;
  const pts: Array<[number, number, number]> = [];
  for (let i = 0; i <= N; i++) {
    const u = i / N;
    const a = a0 + u * turns * Math.PI * 2;
    const rr = 1 + 0.04 * Math.sin(u * 7.0 + 1) + 0.12 * (u - 0.4);
    pts.push([Math.cos(a) * m.rx * rr, Math.sin(a) * m.ry * rr, u]);
  }
  g.globalCompositeOperation = "multiply";
  g.strokeStyle = COL.blue;
  g.lineCap = "round";
  g.lineJoin = "round";
  const end = Math.floor(p * N);
  // felt marker: width swells mid-stroke, slightly lighter where the nib runs dry
  for (let i = 1; i <= end; i++) {
    const [x0, y0] = pts[i - 1], [x1, y1, u] = pts[i];
    g.lineWidth = 8 + 4 * Math.sin(Math.PI * u);
    g.globalAlpha = 0.86 - 0.18 * u;
    g.beginPath();
    g.moveTo(x0, y0);
    g.lineTo(x1, y1);
    g.stroke();
  }
  g.restore();
}

function drawCollage(g: CanvasRenderingContext2D, A: Assets, f: number, opts: { leaving: boolean; boil: boolean }) {
  const els = A.spec.els;
  const n = els.length;
  els.forEach((e, idx) => {
    let xf = arrive(e, f, opts.boil);
    if (opts.leaving) xf = leave(e, idx, n, f, A.spec, xf);
    if (!xf.on) return;
    drawBuilt(g, A.built[e.id], xf, e.kind === "strip" ? "left" : "centre");
    if (e.id === A.spec.marker.on) {
      const [m0, m1] = TL.marker;
      const fq = twos(f, Math.round(B(m0)));
      marker(g, A, xf, clamp01((fq - B(m0)) / (B(m1) - B(m0))));
    }
  });
}

function snapshot(A: Assets) {
  if (A.snapshot) return A.snapshot;
  const c = canvas(A.spec.W, A.spec.H), g = c.getContext("2d")!;
  g.drawImage(A.ground, 0, 0);
  drawCollage(g, A, B(TL.cut[0]), { leaving: false, boil: false });
  A.snapshot = c;
  return c;
}

/** the cut-out mark: the collage inside the strokes cut so far, optionally flooded with violet halftone */
function markPiece(A: Assets, cutP: number, flood: number) {
  const { bbox } = A;
  const c = canvas(bbox.w, bbox.h), g = c.getContext("2d")!;
  g.drawImage(snapshot(A), -(bbox.x + A.spec.cut.dx), -(bbox.y + A.spec.cut.dy));
  if (flood > 0) {
    // ink spreads along the mark left to right: violet dots grow until the cells close up
    const cell = 7 * (A.place.k / 1.458);
    const ang = (15 * Math.PI) / 180, ca = Math.cos(ang), sa = Math.sin(ang);
    const n = Math.ceil(Math.hypot(bbox.w, bbox.h) / cell) + 2;
    g.fillStyle = COL.violet;
    g.beginPath();
    for (let j = -n; j <= n; j++)
      for (let i = -n; i <= n; i++) {
        const x = bbox.w / 2 + (i * ca - j * sa) * cell, y = bbox.h / 2 + (i * sa + j * ca) * cell;
        if (x < -cell || y < -cell || x > bbox.w + cell || y > bbox.h + cell) continue;
        const xn = x / bbox.w;
        const local = clamp01((flood * 1.6 - xn * 0.6 - hash(i * 7919 + j, 3) * 0.25) * 1.6);
        if (local <= 0) continue;
        const r = cell * 0.76 * outCubic(local);
        g.moveTo(x + r, y);
        g.arc(x, y, r, 0, Math.PI * 2);
      }
    g.fill();
  }
  g.globalCompositeOperation = "destination-in";
  g.drawImage(cutP >= 1 ? A.markMask : maskCanvas(bbox, A.place, cutP), 0, 0);
  // the cut edge: a hair of white paper core round the scrap, pressed away as the ink floods in
  const rim = 3.2 * (1 - outCubic(flood));
  if (rim < 0.2) return c;
  const out = rimCanvas(bbox, A.place, cutP, rim), og = out.getContext("2d")!;
  og.drawImage(c, 0, 0);
  return out;
}

function drawLogo(g: CanvasRenderingContext2D, A: Assets, f: number) {
  const pose = restPose();
  const ids = ["P", "h", "E"] as const;
  ids.forEach((id, i) => {
    const land = B(TL.dots[i]);
    const tl = (f - land) / FPS;
    const dotY = A.place.y + 147 * A.place.k;
    const H = (dotY + 80) / A.place.k;
    const tf = Math.sqrt((2 * H) / 4200);
    if (tl < -tf) pose.dots[id].o = 0;
    else pose.dots[id] = drop(tl, { H, fadeIn: false });
  });
  const w0 = B(TL.word);
  const wu = clamp01((f - w0) / 12);
  pose.word = { y: (1 - outCubic(wu)) * 60, o: f >= w0 ? 1 : 0 };
  drawCanvas(g, { layout: "primary", x: A.place.x, y: A.place.y, scale: A.place.k, variant: "twotone", pose });
}

/** one tagline word strip: slides in from below-left and locks on its beat */
function tagWord(g: CanvasRenderingContext2D, b: Built, pos: { x: number; y: number; rot: number }, land: number, f: number, from: [number, number, number]) {
  if (f < land - ARRIVE) return;
  const fq = Math.min(land, twos(f, land));
  const u = clamp01((fq - (land - ARRIVE)) / ARRIVE);
  const pu = outBack(u, 0.9);
  drawBuilt(g, b, { x: pos.x + from[0] * (1 - pu), y: pos.y + from[1] * (1 - pu), rot: pos.rot + from[2] * (1 - outCubic(u)), s: 1 + 0.035 * (1 - outCubic(u)), lift: 1 - outCubic(u), on: true }, "left");
}

export function renderFrame(g: CanvasRenderingContext2D, A: Assets, f: number) {
  const { spec } = A;
  noShadow(g);
  g.globalCompositeOperation = "source-over";
  g.globalAlpha = 1;
  g.drawImage(A.ground, 0, 0);
  const cut0 = B(TL.cut[0]), cut1 = B(TL.cut[1]);
  if (f < cut0) {
    drawCollage(g, A, f, { leaving: false, boil: true });
    return;
  }
  const fl0 = B(TL.flood[0]), fl1 = B(TL.flood[1]);
  const leaving = f < B(TL.settle) + 2;
  if (leaving) drawCollage(g, A, f, { leaving: true, boil: false });
  if (f < fl1) {
    // the cut-out mark: lifted while the blade runs and the scraps are cleared, pressed flat as the ink floods in
    const cutP = inOut(clamp01((twos(f, cut0) - cut0) / (cut1 - cut0)));
    const flood = clamp01((f - fl0) / (fl1 - fl0));
    const set = B(TL.settle);
    const lift = f < set - 6 ? Math.min(1, cutP * 3) * 0.55 : 0.55 * (1 - outCubic(clamp01((f - (set - 6)) / 14)));
    const piece = markPiece(A, cutP, flood);
    g.save();
    // the cut-out travels from where it was cut to the end card's place while the scraps are cleared
    const m0 = B(TL.clear[0] + 0.5), m1 = B(TL.settle);
    const mv = inOut(clamp01((twos(f, m0) - m0) / (m1 - m0)));
    g.translate(A.bbox.x + A.spec.cut.dx * (1 - mv) - 3 * lift, A.bbox.y + A.spec.cut.dy * (1 - mv) - 5 * lift);
    shadow(g, lift);
    if (lift < 0.02) noShadow(g);
    g.drawImage(piece, 0, 0);
    g.restore();
    return;
  }
  drawLogo(g, A, f);
  const tagFrom: Array<[number, number, number]> = [
    [-260, 120, -6],
    [260, 120, 6],
    [0, 260, -4],
  ];
  A.tag.forEach((b, i) => tagWord(g, b, A.tagPos[i], B(TL.tag[i]), f, tagFrom[i]));
  tagWord(g, A.url, A.urlPos, B(TL.url), f, [0, 200, 3]);
  void spec;
  void rng;
}
