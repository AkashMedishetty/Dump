/**
 * PheMedium-plotter: "We compose experiences." told by a pen plotter.
 *
 * A fine-liner plots a conference hall on warm paper in real time (pen path, hatching for shade, two line weights),
 * the camera pulls back as the plot speeds up, and the finished drawing turns out to be the PhE mark's negative
 * space. A marker then inks the mark along its master centre lines, a blue pen dabs the three dots on the beat, and
 * the film cuts to the clean signature: primary lockup + the tagline plotted glyph by glyph in DM Sans.
 *
 * Everything is drawn per frame from deterministic data (scene.ts), so any frame renders on its own.
 */
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, FONT_FAMILY } from "../../../phe/tokens";
import { Label, usePheFont } from "../../../phe/Type";
import { GEOMETRY, LOCKUPS, WORDMARK, wordClipTop } from "../../../phe/brand/phe-logo.js";
import { buildScene, planPlot, penAt, itemAt, pointAt, flattenLogoPath, PEN_W, mulberry32, type Plot, type Scene } from "./scene";
import { LAYOUTS, plotOrder, type Format, type FormatLayout } from "./layouts";
import { T, makeClock, seg, inOut, outCubic, clamp01, type Clock } from "./timeline";

export const TAGLINE = ["We compose", "experiences."];
export const URL_TEXT = "purplehatevents.in";

// ------------------------------------------------------------------ data (built once per tab)

interface MarkStroke { id: string; path: Path2D | null; pts: number[]; acc: number[]; len: number }
interface Data {
  L: FormatLayout;
  scene: Scene;
  plot: Plot;
  clock: Clock;
  bbox: Float32Array;
  marks: MarkStroke[];
  dots: Array<{ x: number; y: number; r: number }>;
  centers: { reveal: [number, number]; end: [number, number] };
}
const DATA: Partial<Record<Format, Data>> = {};

export function getData(format: Format): Data {
  const hit = DATA[format];
  if (hit) return hit;
  const L = LAYOUTS[format];
  const scene = buildScene(L.spec);
  const watchGroup = `row-${String(L.spec.watchRow).padStart(2, "0")}`;
  const plot = planPlot(scene, plotOrder(L.spec.watchRow), scene.anchors.watchStart);
  const clock = makeClock(plot, watchGroup);
  const bbox = new Float32Array(plot.items.length * 4);
  plot.items.forEach((it, i) => {
    const p = it.s.p;
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (let q = 0; q < p.length; q += 2) { x0 = Math.min(x0, p[q]); x1 = Math.max(x1, p[q]); y0 = Math.min(y0, p[q + 1]); y1 = Math.max(y1, p[q + 1]); }
    bbox.set([x0, y0, x1, y1], i * 4);
  });
  const m = L.spec.mark;
  const marks: MarkStroke[] = GEOMETRY.strokes.map((s) => {
    const pts = flattenLogoPath(s.d, 0.75)[0].map((v, i) => (i % 2 ? m.y + v * m.k : m.x + v * m.k));
    const acc = [0];
    for (let i = 2; i < pts.length; i += 2) acc.push(acc[acc.length - 1] + Math.hypot(pts[i] - pts[i - 2], pts[i + 1] - pts[i - 1]));
    return { id: s.id, path: typeof Path2D !== "undefined" ? new Path2D(s.d) : null, pts, acc, len: acc[acc.length - 1] };
  });
  const dots = GEOMETRY.dots.map((d) => ({ x: m.x + d.x * m.k, y: m.y + d.y * m.k, r: d.r * m.k }));
  const reveal: [number, number] = [L.frameW / 2 - L.plateAt[0], L.frameH / 2 - L.plateAt[1]];
  const end: [number, number] = [m.x - L.end.markX + L.frameW / 2, m.y - L.end.markY + L.frameH / 2];
  const d: Data = { L, scene, plot, clock, bbox, marks, dots, centers: { reveal, end } };
  DATA[format] = d;
  return d;
}

// ------------------------------------------------------------------ pen + tool state per frame

type Tool = "liner" | "marker" | "blue";
interface PenState { x: number; y: number; down: boolean; tool: Tool; visible: boolean }

const markerPoint = (ms: MarkStroke, u: number): [number, number] => {
  const L = ms.len * clamp01(u);
  let i = 1;
  while (i < ms.acc.length - 1 && ms.acc[i] < L) i++;
  const a = ms.acc[i - 1], b = ms.acc[i];
  const t = b > a ? (L - a) / (b - a) : 0;
  return [ms.pts[(i - 1) * 2] + (ms.pts[i * 2] - ms.pts[(i - 1) * 2]) * t, ms.pts[(i - 1) * 2 + 1] + (ms.pts[i * 2 + 1] - ms.pts[(i - 1) * 2 + 1]) * t];
};
/** spiral fill of a dot: point at progress u (0 centre .. 1 rim) */
const spiralPoint = (d: { x: number; y: number; r: number }, u: number): [number, number] => {
  const turns = 4.2;
  const a = u * turns * Math.PI * 2;
  const rr = d.r * Math.sqrt(u) * 0.92;
  return [d.x + rr * Math.cos(a), d.y + rr * Math.sin(a)];
};

function penState(D: Data, f: number, cam: Cam): PenState {
  // the pen arrives and leaves along its own axis (down-right), so it never sweeps across the drawing
  const AX = Math.cos((36 * Math.PI) / 180), AY = Math.sin((36 * Math.PI) / 180);
  const away = (p: [number, number], u: number): [number, number] => [p[0] + AX * 1500 * u, p[1] + AY * 1500 * u];
  if (f < T.plotEnd) {
    const p = penAt(D.plot, D.clock.at(f), D.scene.anchors.watchStart);
    return { ...p, tool: "liner", visible: true };
  }
  const last = penAt(D.plot, D.plot.total, [0, 0]);
  if (f < T.armOut[1]) {
    const u = inOut(seg(f, T.armOut[0], T.armOut[1]));
    const [x, y] = away([last.x, last.y], u);
    return { x, y, down: false, tool: "liner", visible: true };
  }
  const ms = D.marks;
  const mk = T.marker;
  const first = ms[0].pts;
  if (f < T.armIn[0]) return { x: 0, y: 0, down: false, tool: "marker", visible: false };
  if (f < mk.P[0]) {
    const u = inOut(seg(f, T.armIn[0], T.armIn[1]));
    const [x, y] = away([first[0], first[1]], 1 - u);
    return { x, y, down: false, tool: "marker", visible: true };
  }
  // marker strokes and the travel between them
  for (let i = 0; i < ms.length; i++) {
    const [a, b] = mk[ms[i].id];
    if (f <= b) {
      if (f >= a) { const [x, y] = markerPoint(ms[i], strokeEase(seg(f, a, b))); return { x, y, down: true, tool: "marker", visible: true }; }
      // travelling from the end of the previous stroke
      const pb = mk[ms[i - 1].id][1];
      const e = markerPoint(ms[i - 1], 1), s = markerPoint(ms[i], 0);
      const u = inOut(seg(f, pb, a));
      return { x: e[0] + (s[0] - e[0]) * u, y: e[1] + (s[1] - e[1]) * u, down: false, tool: "marker", visible: true };
    }
  }
  // dots (tool swap happens off the paper during the hop)
  const ends = markerPoint(ms[ms.length - 1], 1);
  let from: [number, number] = ends;
  let fromF = mk["E-bowl"][1];
  for (let i = 0; i < 3; i++) {
    const d = D.dots[i];
    const s0 = T.dots[i] - T.dotFill;
    if (f < s0) {
      const u = inOut(seg(f, fromF, s0));
      const to = spiralPoint(d, 0);
      return { x: from[0] + (to[0] - from[0]) * u, y: from[1] + (to[1] - from[1]) * u, down: false, tool: i === 0 && u < 0.5 ? "marker" : "blue", visible: true };
    }
    if (f <= T.dots[i]) {
      const [x, y] = spiralPoint(d, seg(f, s0, T.dots[i]));
      return { x, y, down: true, tool: "blue", visible: true };
    }
    from = spiralPoint(d, 1);
    fromF = T.dots[i];
  }
  if (f < T.armLeave[1]) {
    const u = inOut(seg(f, T.armLeave[0], T.armLeave[1]));
    const [x, y] = away(from, u);
    return { x, y, down: false, tool: "blue", visible: true };
  }
  return { x: 0, y: 0, down: false, tool: "blue", visible: false };
}
/** marker strokes: confident start, gentle arrival */
const strokeEase = (u: number) => 1 - (1 - u) ** 2.2;

// ------------------------------------------------------------------ camera

interface Cam { cx: number; cy: number; z: number }

function smoothedPen(D: Data, f: number, lo: number, hi: number): [number, number] {
  let sx = 0, sy = 0, n = 0;
  for (let k = -6; k <= 6; k += 2) {
    const ff = Math.min(hi - 1, Math.max(lo, f + k));
    const p = penAt(D.plot, D.clock.at(ff), D.scene.anchors.watchStart);
    sx += p.x; sy += p.y; n++;
  }
  return [sx / n, sy / n];
}

export function camera(D: Data, f: number): Cam {
  const A = D.scene.anchors;
  const [rx, ry] = D.centers.reveal;
  if (f < T.cutB) {
    const u = seg(f, 0, T.cutB);
    const p = smoothedPen(D, f, 0, T.cutB);
    const w = 0.35;
    return { cx: A.watch[0] + (p[0] - A.watch[0]) * w, cy: A.watch[1] + (p[1] - A.watch[1]) * w, z: 6.2 - 1.2 * u };
  }
  if (f < T.cutC) {
    const u = seg(f, T.cutB, T.cutC);
    const p = smoothedPen(D, f, T.cutB, T.cutC);
    const a = A.lectern;
    const w = 0.15 + 0.5 * inOut(u);
    return { cx: a[0] + (p[0] - a[0]) * w, cy: a[1] + (p[1] - a[1]) * w, z: 4.4 - 1.0 * u };
  }
  if (f < T.glide[0]) {
    const a = A.lightA;
    const u = inOut(seg(f, T.pullFrom, T.pullTo));
    const z0 = 3.6;
    const z = Math.exp(Math.log(z0) * (1 - u));
    // keep the anchor's screen position moving smoothly toward the reveal framing
    const k = (z - 1) / (z0 - 1);
    const drift = 6 * seg(f, T.cutC, T.pullFrom);
    return { cx: rx + (a[0] - rx) * k + drift, cy: ry + (a[1] - ry) * k, z };
  }
  const u = inOut(seg(f, T.glide[0], T.glide[1]));
  const [ex, ey] = D.centers.end;
  return { cx: rx + (ex - rx) * u, cy: ry + (ey - ry) * u, z: 1 };
}

// ------------------------------------------------------------------ textures (paper grain, tooth specks)

let GRAIN: { grain: HTMLCanvasElement; specks: HTMLCanvasElement } | null = null;
function textures() {
  if (GRAIN) return GRAIN;
  const N = 512;
  const rnd = mulberry32(911);
  const soft = document.createElement("canvas");
  soft.width = soft.height = 64;
  const sc = soft.getContext("2d")!;
  const sd = sc.createImageData(64, 64);
  for (let i = 0; i < 64 * 64; i++) { const v = rnd() * 255; sd.data.set([v, v, v, 255], i * 4); }
  sc.putImageData(sd, 0, 0);
  const big = document.createElement("canvas");
  big.width = big.height = N;
  const bc = big.getContext("2d")!;
  bc.imageSmoothingEnabled = true;
  bc.drawImage(soft, 0, 0, N, N);
  const bdat = bc.getImageData(0, 0, N, N).data;
  const grain = document.createElement("canvas");
  grain.width = grain.height = N;
  const gc = grain.getContext("2d")!;
  const gd = gc.createImageData(N, N);
  for (let i = 0; i < N * N; i++) {
    const s = bdat[i * 4] / 255, fine = rnd();
    const a = 0.018 * s + 0.06 * fine * fine;
    gd.data.set([96, 74, 52, Math.round(a * 255)], i * 4);
  }
  gc.putImageData(gd, 0, 0);
  // a few long paper fibres
  gc.lineCap = "round";
  for (let k = 0; k < 70; k++) {
    let x = rnd() * N, y = rnd() * N, a = rnd() * Math.PI * 2;
    gc.strokeStyle = `rgba(120,96,70,${0.05 + 0.05 * rnd()})`;
    gc.lineWidth = 0.4 + rnd() * 0.5;
    gc.beginPath();
    gc.moveTo(x, y);
    for (let s = 0; s < 14; s++) { a += (rnd() - 0.5) * 0.5; x += Math.cos(a) * 3; y += Math.sin(a) * 3; gc.lineTo(x, y); }
    gc.stroke();
  }
  const specks = document.createElement("canvas");
  specks.width = specks.height = N;
  const pc = specks.getContext("2d")!;
  const pd = pc.createImageData(N, N);
  for (let i = 0; i < N * N; i++) {
    const r = rnd();
    if (r < 0.03) pd.data.set([244, 241, 235, Math.round(255 * (0.35 + 0.5 * rnd()))], i * 4);
  }
  pc.putImageData(pd, 0, 0);
  GRAIN = { grain, specks };
  return GRAIN;
}

// ------------------------------------------------------------------ drawing

/** the fine-liners: Night Ink, like an etching; the brand inks (Violet marker, Blue pen) are kept for the mark */
const INK = C.ink;
const BRAND = C.violet;

function drawInk(ctx: CanvasRenderingContext2D, D: Data, f: number, cam: Cam, view: [number, number, number, number]) {
  const c = D.clock.at(f);
  const items = D.plot.items;
  const idx = Math.min(items.length - 1, itemAt(D.plot, c));
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.strokeStyle = INK;
  ctx.fillStyle = INK;
  const bb = D.bbox;
  const [vx0, vy0, vx1, vy1] = view;
  for (const pen of [1, 0] as const) {
    ctx.lineWidth = PEN_W[pen];
    ctx.beginPath();
    let n = 0;
    for (let i = 0; i <= idx; i++) {
      const it = items[i];
      if (it.s.pen !== pen) continue;
      if (bb[i * 4] > vx1 || bb[i * 4 + 2] < vx0 || bb[i * 4 + 1] > vy1 || bb[i * 4 + 3] < vy0) continue;
      const p = it.s.p;
      if (c >= it.t1) {
        ctx.moveTo(p[0], p[1]);
        for (let q = 2; q < p.length; q += 2) ctx.lineTo(p[q], p[q + 1]);
      } else {
        // the stroke being drawn right now, from where the pen landed
        const l = Math.max(0, c - it.t0);
        const [ex, ey] = pointAt(it, l);
        const acc = it.s.acc;
        if (!it.rev) {
          ctx.moveTo(p[0], p[1]);
          for (let q = 1; q < acc.length && acc[q] < l; q++) ctx.lineTo(p[q * 2], p[q * 2 + 1]);
        } else {
          const last = acc.length - 1, Lr = it.s.len - l;
          ctx.moveTo(p[last * 2], p[last * 2 + 1]);
          for (let q = last - 1; q >= 0 && acc[q] > Lr; q--) ctx.lineTo(p[q * 2], p[q * 2 + 1]);
        }
        ctx.lineTo(ex, ey);
      }
      if (++n % 1500 === 0) { ctx.stroke(); ctx.beginPath(); }
    }
    ctx.stroke();
  }
  // pen-down blots: the fine-liner pauses a beat when it lands, a touch more ink sinks in (visible close up)
  if (cam.z > 1.8) {
    ctx.globalAlpha = 0.55 * clamp01((cam.z - 1.8) / 1.2);
    ctx.beginPath();
    for (let i = 0; i <= idx; i++) {
      if (bb[i * 4] > vx1 || bb[i * 4 + 2] < vx0 || bb[i * 4 + 1] > vy1 || bb[i * 4 + 3] < vy0) continue;
      const it = items[i];
      const p = it.s.p;
      const x = it.rev ? p[p.length - 2] : p[0], y = it.rev ? p[p.length - 1] : p[1];
      const r = PEN_W[it.s.pen] * 0.68;
      ctx.moveTo(x + r, y);
      ctx.arc(x, y, r, 0, Math.PI * 2);
    }
    ctx.fill();
    ctx.globalAlpha = 1;
  }
}

function drawMarker(ctx: CanvasRenderingContext2D, D: Data, f: number) {
  const m = D.L.spec.mark;
  // flat, opaque marker: overlapping strokes (the h stem and arch) must read as the master's one united outline
  const prevOp = ctx.globalCompositeOperation;
  ctx.globalCompositeOperation = "source-over";
  ctx.save();
  ctx.translate(m.x, m.y);
  ctx.scale(m.k, m.k);
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.lineWidth = GEOMETRY.w;
  ctx.strokeStyle = BRAND;
  for (const ms of D.marks) {
    const [a, b] = T.marker[ms.id];
    if (f < a) continue;
    const u = f >= b ? 1 : strokeEase(seg(f, a, b));
    if (u <= 0.001 || !ms.path) continue;
    const len = GEOMETRY.strokes.find((s) => s.id === ms.id)!.len;
    if (u < 1) { ctx.setLineDash([len * u, len * 4]); ctx.lineDashOffset = 0; } else ctx.setLineDash([]);
    ctx.stroke(ms.path);
  }
  ctx.setLineDash([]);
  ctx.restore();
  // dots: a blue pen spirals out from the centre; once complete it is the exact master disc
  D.dots.forEach((d, i) => {
    const s0 = T.dots[i] - T.dotFill;
    if (f < s0) return;
    ctx.fillStyle = C.blue;
    ctx.strokeStyle = C.blue;
    if (f >= T.dots[i]) {
      // once the card has settled the dots breathe one after another, growing from the baseline (brand idle)
      const idle = f - (T.url + 14 + i * 8);
      const k = idle > 0 ? 1 + 0.07 * Math.sin((Math.PI * 2 * idle) / 72) ** 2 : 1;
      ctx.beginPath();
      ctx.arc(d.x, d.y + d.r * (1 - k), d.r * k, 0, Math.PI * 2);
      ctx.fill();
      return;
    }
    const u = seg(f, s0, T.dots[i]);
    ctx.save();
    ctx.beginPath();
    ctx.arc(d.x, d.y, d.r, 0, Math.PI * 2);
    ctx.clip();
    ctx.lineWidth = d.r * 0.42;
    ctx.lineCap = "round";
    ctx.beginPath();
    const n = Math.max(2, Math.ceil(u * 90));
    for (let k = 0; k <= n; k++) { const [x, y] = spiralPoint(d, (u * k) / n); if (k) ctx.lineTo(x, y); else ctx.moveTo(x, y); }
    ctx.stroke();
    ctx.restore();
  });
  ctx.globalCompositeOperation = prevOp;
}

/**
 * The pen, seen from above: it leans away toward the top right, held by the machine out of frame. Needle tip, cone,
 * cap ring in its ink colour, Night Ink barrel. Its flat shadow starts at the tip when the pen is down (the pen
 * touches the paper) and separates when it lifts.
 */
function drawPen(ctx: CanvasRenderingContext2D, ps: PenState, cam: Cam) {
  if (!ps.visible) return;
  const ang = (36 * Math.PI) / 180;
  const ux = Math.cos(ang), uy = Math.sin(ang), vx = -uy, vy = ux;
  const kind = ps.tool;
  // profile: [u along the axis, half width]
  const prof: Array<[number, number]> =
    kind === "marker"
      ? [[0, 19.5], [6, 21], [26, 22], [30, 24], [60, 24], [62, 25.5], [2400, 25.5]]
      : kind === "blue"
        ? [[0, 3.2], [5, 3.6], [12, 5], [13, 6], [22, 6], [23, 6.6], [2400, 6.6]]
        : [[0, 0.55], [3.2, 0.6], [3.4, 1.4], [10, 4.4], [10.5, 5.6], [17, 5.6], [17.5, 6.2], [2400, 6.2]];
  const lift = ps.down ? 0 : 1;
  const outline = (shadow: boolean) => {
    const pts: number[] = [];
    const push = (u: number, w: number) => {
      let x = ps.x + ux * u + vx * w, y = ps.y + uy * u + vy * w;
      if (shadow) { const h = u * 0.55 + 7 * lift; x += h * 0.5; y -= h * 0.12; }
      pts.push(x, y);
    };
    for (const [u, w] of prof) push(u, w);
    for (let i = prof.length - 1; i >= 0; i--) push(prof[i][0], -prof[i][1]);
    return pts;
  };
  const poly = (pts: number[]) => { ctx.beginPath(); ctx.moveTo(pts[0], pts[1]); for (let i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]); ctx.closePath(); };
  ctx.save();
  // round nib for the marker / brush pen
  const nibR = kind === "marker" ? 19.5 : kind === "blue" ? 3.2 : 0;
  ctx.globalCompositeOperation = "multiply";
  ctx.fillStyle = "rgba(26,16,51,0.14)";
  poly(outline(true));
  ctx.fill();
  ctx.globalCompositeOperation = "source-over";
  const band = (u0: number, u1: number, color: string) => {
    const pts: number[] = [];
    const w = (u: number) => { let lo = prof[0]; for (const p of prof) { if (p[0] <= u) lo = p; } return lo[1]; };
    for (const u of [u0, u1]) pts.push(ps.x + ux * u + vx * w(u), ps.y + uy * u + vy * w(u));
    for (const u of [u1, u0]) pts.push(ps.x + ux * u - vx * w(u), ps.y + uy * u - vy * w(u));
    ctx.fillStyle = color;
    poly(pts);
    ctx.fill();
  };
  const cap = kind === "blue" ? C.blue : C.violet;
  if (kind === "liner") {
    band(0, 3.3, "#9C978F");
    band(3.3, 10.4, C.sand);
    band(10.4, 17.4, cap);
    band(17.4, 2400, C.ink);
  } else {
    band(0, kind === "marker" ? 28 : 12.5, cap);
    band(kind === "marker" ? 28 : 12.5, kind === "marker" ? 61 : 22.5, C.sand);
    band(kind === "marker" ? 61 : 22.5, 2400, C.ink);
    ctx.fillStyle = cap;
    ctx.beginPath();
    ctx.arc(ps.x, ps.y, nibR, 0, Math.PI * 2);
    ctx.fill();
  }
  // hairline edge + a single highlight line down the barrel (printed, not glowing)
  ctx.strokeStyle = C.ink;
  ctx.lineWidth = 1.1 / cam.z;
  poly(outline(false));
  ctx.stroke();
  const bw = prof[prof.length - 1][1];
  ctx.strokeStyle = "rgba(244,241,235,0.28)";
  ctx.lineWidth = Math.max(0.6, bw * 0.16);
  ctx.beginPath();
  const u0 = kind === "liner" ? 20 : kind === "marker" ? 66 : 26;
  ctx.moveTo(ps.x + ux * u0 + vx * bw * 0.45, ps.y + uy * u0 + vy * bw * 0.45);
  ctx.lineTo(ps.x + ux * 2400 + vx * bw * 0.45, ps.y + uy * 2400 + vy * bw * 0.45);
  ctx.stroke();
  ctx.restore();
}

/** the lockup's wordmark (master outlines), rising through its clip band like the kit's draw-drop */
function drawWordmark(ctx: CanvasRenderingContext2D, D: Data, f: number) {
  const m = D.L.spec.mark;
  const lock = LOCKUPS.primary;
  const u = seg(f, T.word[0], T.word[1]);
  if (u <= 0) return;
  const dy = 46 * (1 - outCubic(u));
  ctx.save();
  ctx.translate(m.x, m.y);
  ctx.scale(m.k, m.k);
  ctx.beginPath();
  ctx.rect(-1000, wordClipTop("primary"), 3000, 10000);
  ctx.clip();
  ctx.fillStyle = BRAND;
  for (const wd of lock.words) {
    ctx.save();
    ctx.translate(wd.x, wd.y + dy);
    ctx.scale(wd.k, wd.k);
    ctx.fill(new Path2D((WORDMARK.texts as Record<string, { d: string }>)[wd.text].d));
    ctx.restore();
  }
  ctx.restore();
}

function drawTagline(ctx: CanvasRenderingContext2D, D: Data, f: number, off: HTMLCanvasElement) {
  const E = D.L.end;
  const size = E.tagSize;
  const font = `500 ${size}px ${FONT_FAMILY}`;
  const oc = off.getContext("2d")!;
  oc.setTransform(1, 0, 0, 1, 0, 0);
  oc.clearRect(0, 0, off.width, off.height);
  const ls = `${(-0.03 * size).toFixed(2)}px`;
  oc.font = font;
  (oc as unknown as { letterSpacing: string }).letterSpacing = ls;
  // glyph boxes, in plotting order
  const glyphs: Array<{ x0: number; x1: number; base: number }> = [];
  TAGLINE.forEach((line, li) => {
    const base = E.tagBaselines[li];
    for (let i = 0; i < line.length; i++) {
      if (line[i] === " ") continue;
      const x0 = E.tagX + oc.measureText(line.slice(0, i)).width;
      const x1 = E.tagX + oc.measureText(line.slice(0, i + 1)).width;
      glyphs.push({ x0: x0 - 2, x1: x1 + 2, base });
    }
  });
  const n = glyphs.length;
  const [a, b] = T.tag;
  const per = (b - a) / n;
  oc.strokeStyle = BRAND;
  oc.lineWidth = 1.6;
  oc.lineCap = "round";
  oc.beginPath();
  const asc = size * 0.78, desc = size * 0.26, gap = 2.15;
  let anyDrawn = false;
  glyphs.forEach((g, i) => {
    const u = clamp01((f - (a + i * per)) / per);
    if (u <= 0) return;
    anyDrawn = true;
    const y0 = g.base - asc, y1 = g.base + desc;
    const yEnd = y0 + (y1 - y0) * u;
    for (let y = y0; y <= yEnd; y += gap) { oc.moveTo(g.x0, y); oc.lineTo(g.x1, y); }
  });
  if (!anyDrawn) return;
  // the glyphs are the mask, the hatch is the ink: one source-in stroke keeps only the lines inside the letters
  oc.fillStyle = "#000";
  TAGLINE.forEach((line, li) => oc.fillText(line, E.tagX, E.tagBaselines[li]));
  oc.globalCompositeOperation = "source-in";
  oc.stroke();
  oc.globalCompositeOperation = "source-over";
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalCompositeOperation = "multiply";
  ctx.drawImage(off, 0, 0);
  ctx.restore();
}

export function drawFrame(ctx: CanvasRenderingContext2D, D: Data, f: number, off: HTMLCanvasElement | null) {
  const { frameW: W, frameH: H } = D.L;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalCompositeOperation = "source-over";
  ctx.globalAlpha = 1;
  ctx.fillStyle = C.warm;
  ctx.fillRect(0, 0, W, H);
  const cam = f >= T.cut ? { cx: D.centers.end[0], cy: D.centers.end[1], z: 1 } : camera(D, f);
  const tx = W / 2 - cam.cx * cam.z, ty = H / 2 - cam.cy * cam.z;
  ctx.setTransform(cam.z, 0, 0, cam.z, tx, ty);
  const view: [number, number, number, number] = [cam.cx - W / 2 / cam.z - 4, cam.cy - H / 2 / cam.z - 4, cam.cx + W / 2 / cam.z + 4, cam.cy + H / 2 / cam.z + 4];
  ctx.globalCompositeOperation = "multiply";
  if (f < T.cut) {
    ctx.globalAlpha = 0.93;
    drawInk(ctx, D, f, cam, view);
    ctx.globalAlpha = 1;
  }
  drawMarker(ctx, D, f);
  if (f >= T.cut) drawWordmark(ctx, D, f);
  ctx.globalCompositeOperation = "source-over";
  if (f >= T.cut && off) drawTagline(ctx, D, f, off);
  // paper: grain multiplied in, tooth specks lift the ink (attached to the paper, so they zoom with it)
  const tex = textures();
  ctx.setTransform(cam.z, 0, 0, cam.z, tx, ty);
  const pg = ctx.createPattern(tex.grain, "repeat")!;
  pg.setTransform(new DOMMatrix().scaleSelf(0.55, 0.55));
  ctx.globalCompositeOperation = "multiply";
  ctx.fillStyle = pg;
  ctx.fillRect(view[0], view[1], view[2] - view[0], view[3] - view[1]);
  ctx.globalCompositeOperation = "source-over";
  const pk = ctx.createPattern(tex.specks, "repeat")!;
  pk.setTransform(new DOMMatrix().scaleSelf(0.45, 0.45));
  ctx.fillStyle = pk;
  ctx.fillRect(view[0], view[1], view[2] - view[0], view[3] - view[1]);
  // the machine
  if (f < T.cut) drawPen(ctx, penState(D, f, cam), cam);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}

// ------------------------------------------------------------------ the composition

export const PlotterFilm: React.FC<{ format?: Format }> = ({ format = "9x16" }) => {
  const frame = useCurrentFrame();
  const ref = useRef<HTMLCanvasElement>(null);
  const offRef = useRef<HTMLCanvasElement | null>(null);
  const fontReady = usePheFont();
  const D = getData(format);
  const { frameW: W, frameH: H } = D.L;
  useLayoutEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    const ctx = cv.getContext("2d")!;
    if (!offRef.current) { offRef.current = document.createElement("canvas"); offRef.current.width = W; offRef.current.height = H; }
    drawFrame(ctx, D, frame, fontReady ? offRef.current : null);
  }, [frame, D, W, H, fontReady]);
  const E = D.L.end;
  return (
    <AbsoluteFill style={{ background: C.warm }}>
      <canvas ref={ref} width={W} height={H} style={{ position: "absolute", inset: 0, width: W, height: H }} />
      {frame >= T.cut ? (
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
          <Label text={URL_TEXT} x={E.urlX} baseline={E.urlBaseline} frame={frame} reveal={{ start: T.url, dur: 12 }} />
        </svg>
      ) : null}
    </AbsoluteFill>
  );
};

export const PLOTTER_FRAMES = T.end;
export const PLOTTER_FPS = 30;
export { clamp01 };
