/**
 * PheWeek-08 "Logbook: four badges": the canvas renderer (2D canvas, deterministic per frame). See film.ts.
 *
 * Look (shared with mediums/plotter): Night Ink fine-liner and Violet pen multiplied onto paper, a pen-down blot when
 * the pen lands (visible close up), paper grain and fibres attached to the paper so they zoom with it, tooth specks
 * lifting the ink, the pen seen from above with a flat shadow that meets the tip when it is down. New here: die-cut
 * white cards (pill slot punched through) with flat offset shadows that lift while a card is in the air.
 * No gradients, glows, blur or bloom.
 */
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C } from "../../../phe/tokens";
import { Label } from "../../../phe/Type";
import { GEOMETRY, LOCKUPS, WORDMARK, wordClipTop } from "../../../phe/brand/phe-logo.js";
import { itemAt, pointAt, mulberry32 } from "../../mediums/plotter/scene";
import { URL_TEXT } from "../../mediums/plotter/PlotterFilm";
import {
  getFilm, camera, cardPose, penState, spiralPoint, strokeEase, seg, outCubic, clamp01,
  CARD, STACK_C, INK, LINE_W, T, AXIS, DURATION, FPS,
  type Film, type Pass, type Pose, type PenState, type Cam,
} from "./film";

const W = 1080, H = 1920;

// ------------------------------------------------------------------ paper textures (world space)

let TEX: { grain: HTMLCanvasElement; specks: HTMLCanvasElement } | null = null;
function textures() {
  if (TEX) return TEX;
  const N = 512;
  const rnd = mulberry32(80808);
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
    gd.data.set([96, 74, 52, Math.round((0.018 * s + 0.06 * fine * fine) * 255)], i * 4);
  }
  gc.putImageData(gd, 0, 0);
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
  for (let i = 0; i < N * N; i++) if (rnd() < 0.03) pd.data.set([250, 248, 244, Math.round(255 * (0.35 + 0.5 * rnd()))], i * 4);
  pc.putImageData(pd, 0, 0);
  TEX = { grain, specks };
  return TEX;
}

// ------------------------------------------------------------------ ink

/** completed strokes of a pass plus the one being drawn, in the pass's own coordinates */
function drawPassInk(ctx: CanvasRenderingContext2D, pass: Pass, f: number, z: number, filter?: (g: string) => boolean) {
  const c = pass.clock(f);
  if (c < 0) return;
  const items = pass.plot.items;
  const idx = Math.min(items.length - 1, itemAt(pass.plot, c));
  if (idx < 0) return;
  ctx.strokeStyle = INK[pass.tool];
  ctx.fillStyle = INK[pass.tool];
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  for (const rule of [false, true]) {
    ctx.lineWidth = rule ? LINE_W.rule : pass.w;
    ctx.beginPath();
    let n = 0;
    for (let i = 0; i <= idx; i++) {
      const it = items[i];
      if ((it.s.g === "d-rule") !== rule) continue;
      if (filter && !filter(it.s.g)) continue;
      const p = it.s.p;
      if (c >= it.t1) {
        ctx.moveTo(p[0], p[1]);
        for (let q = 2; q < p.length; q += 2) ctx.lineTo(p[q], p[q + 1]);
      } else {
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
  // pen-down blots: where the pen lands a touch more ink sinks in (only visible close up)
  if (z > 1.8) {
    ctx.globalAlpha = 0.5 * clamp01((z - 1.8) / 1.2);
    ctx.beginPath();
    for (let i = 0; i <= idx; i++) {
      const it = items[i];
      const p = it.s.p;
      const x = it.rev ? p[p.length - 2] : p[0], y = it.rev ? p[p.length - 1] : p[1];
      const r = pass.w * 0.66;
      ctx.moveTo(x + r, y);
      ctx.arc(x, y, r, 0, Math.PI * 2);
    }
    ctx.fill();
    ctx.globalAlpha = 1;
  }
}

// ------------------------------------------------------------------ cards

function cardPath(ctx: CanvasRenderingContext2D, withSlot: boolean) {
  const { w, h, r, slot } = CARD;
  ctx.beginPath();
  ctx.moveTo(r, 0);
  ctx.arcTo(w, 0, w, h, r);
  ctx.arcTo(w, h, 0, h, r);
  ctx.arcTo(0, h, 0, 0, r);
  ctx.arcTo(0, 0, w, 0, r);
  ctx.closePath();
  if (withSlot) {
    const sr = slot.h / 2;
    ctx.moveTo(slot.cx - slot.w / 2 + sr, slot.cy - sr);
    ctx.arc(slot.cx - slot.w / 2 + sr, slot.cy, sr, -Math.PI / 2, Math.PI / 2, true);
    ctx.lineTo(slot.cx + slot.w / 2 - sr, slot.cy + sr);
    ctx.arc(slot.cx + slot.w / 2 - sr, slot.cy, sr, Math.PI / 2, -Math.PI / 2, true);
    ctx.closePath();
  }
}

function cardTransform(ctx: CanvasRenderingContext2D, p: Pose) {
  ctx.translate(STACK_C[0] + p.x, STACK_C[1] + p.y);
  ctx.rotate((p.rot * Math.PI) / 180);
  ctx.translate(-CARD.w / 2, -CARD.h / 2);
}

function drawCard(ctx: CanvasRenderingContext2D, F: Film, i: number, p: Pose, f: number, cam: Cam) {
  // flat shadow, offset grows while the card is off the paper
  const off = 4 + 30 * p.lift;
  ctx.save();
  ctx.translate(off * 0.55, off);
  cardTransform(ctx, p);
  ctx.globalCompositeOperation = "multiply";
  ctx.fillStyle = `rgba(26,16,51,${0.1 - 0.03 * p.lift})`;
  cardPath(ctx, true);
  ctx.fill("evenodd");
  ctx.restore();
  ctx.save();
  cardTransform(ctx, p);
  ctx.fillStyle = C.white;
  cardPath(ctx, true);
  ctx.fill("evenodd");
  // die-cut edge: a hairline of the paper's own shade
  ctx.globalCompositeOperation = "multiply";
  ctx.strokeStyle = "rgba(26,16,51,0.16)";
  ctx.lineWidth = 0.9 / cam.z + 0.3;
  cardPath(ctx, true);
  ctx.stroke();
  ctx.globalAlpha = 0.93;
  for (const pass of F.badges[i].passes) drawPassInk(ctx, pass, f, cam.z);
  ctx.globalAlpha = 1;
  ctx.restore();
}

// ------------------------------------------------------------------ the signature

function drawMark(ctx: CanvasRenderingContext2D, F: Film, f: number) {
  const M = F.mark;
  ctx.save();
  ctx.translate(M.x, M.y);
  ctx.scale(M.k, M.k);
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.lineWidth = GEOMETRY.w;
  ctx.strokeStyle = C.violet;
  for (const s of GEOMETRY.strokes) {
    const [a, b] = T.marker[s.id];
    if (f < a) continue;
    const u = f >= b ? 1 : strokeEase(seg(f, a, b));
    if (u <= 0.001) continue;
    if (u < 1) ctx.setLineDash([s.len * u, s.len * 4]);
    else ctx.setLineDash([]);
    ctx.stroke(new Path2D(s.d));
  }
  ctx.setLineDash([]);
  ctx.restore();
  M.dots.forEach((d, i) => {
    const s0 = T.dots[i] - T.dotFill;
    if (f < s0) return;
    ctx.fillStyle = C.blue;
    ctx.strokeStyle = C.blue;
    if (f >= T.dots[i]) {
      const idle = f - (T.url + 14 + i * 8);
      const k = idle > 0 ? 1 + 0.07 * Math.sin((Math.PI * 2 * idle) / 72) ** 2 : 1;
      ctx.beginPath();
      ctx.arc(d.x, d.y + d.r * (1 - k), d.r * k, 0, Math.PI * 2);
      ctx.fill();
      return;
    }
    spiralDab(ctx, d, seg(f, s0, T.dots[i]));
  });
}

function spiralDab(ctx: CanvasRenderingContext2D, d: { x: number; y: number; r: number }, u: number) {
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
}

function drawWordmark(ctx: CanvasRenderingContext2D, F: Film, f: number) {
  const u = seg(f, T.word[0], T.word[1]);
  if (u <= 0) return;
  const M = F.mark;
  const dy = 46 * (1 - outCubic(u));
  ctx.save();
  ctx.translate(M.x, M.y);
  ctx.scale(M.k, M.k);
  ctx.beginPath();
  ctx.rect(-1000, wordClipTop("primary"), 3000, 10000);
  ctx.clip();
  ctx.fillStyle = C.violet;
  for (const wd of LOCKUPS.primary.words) {
    ctx.save();
    ctx.translate(wd.x, wd.y + dy);
    ctx.scale(wd.k, wd.k);
    ctx.fill(new Path2D((WORDMARK.texts as Record<string, { d: string }>)[wd.text].d));
    ctx.restore();
  }
  ctx.restore();
}

/** the tagline, hatch-filled glyph by glyph (top to bottom), as the plotter medium's end card */
function drawTagline(ctx: CanvasRenderingContext2D, F: Film, f: number, z: number) {
  const E = F.end;
  const per = (T.tag[1] - T.tag[0]) / E.glyphT.length;
  ctx.strokeStyle = C.violet;
  ctx.lineWidth = 1.6 / z;
  ctx.lineCap = "round";
  ctx.beginPath();
  // glyph extents (top / bottom) per group, to reveal rows in order
  for (const s of E.tagStrokes) {
    const gi = +s.g.slice(2);
    const u = clamp01((f - E.glyphT[gi]) / per);
    if (u <= 0) continue;
    const run = gi < E.tag[0].glyphs.length ? E.tag[0] : E.tag[1];
    const g = run.glyphs[gi < E.tag[0].glyphs.length ? gi : gi - E.tag[0].glyphs.length];
    const yEnd = g.bb[1] + (g.bb[3] - g.bb[1]) * u;
    if (s.p[1] > yEnd) continue;
    ctx.moveTo(s.p[0], s.p[1]);
    ctx.lineTo(s.p[2], s.p[3]);
  }
  ctx.stroke();
}

// ------------------------------------------------------------------ the pen

function drawPen(ctx: CanvasRenderingContext2D, ps: PenState, z: number) {
  if (!ps.visible) return;
  const ux = Math.cos(AXIS), uy = Math.sin(AXIS), vx = -uy, vy = ux;
  const kind = ps.tool;
  const k = ps.scale;
  const prof: Array<[number, number]> =
    kind === "marker"
      ? [[0, 19.5], [6, 21], [26, 22], [30, 24], [60, 24], [62, 25.5], [2400, 25.5]]
      : kind === "liner"
        ? [[0, 0.55], [3.2, 0.6], [3.4, 1.4], [10, 4.4], [10.5, 5.6], [17, 5.6], [17.5, 6.2], [2400, 6.2]]
        : [[0, 3.2], [5, 3.6], [12, 5], [13, 6], [22, 6], [23, 6.6], [2400, 6.6]];
  const lift = ps.down ? 0 : 1;
  const outline = (shadow: boolean) => {
    const pts: number[] = [];
    const push = (u: number, w: number) => {
      let x = ps.x + (ux * u + vx * w) * k, y = ps.y + (uy * u + vy * w) * k;
      if (shadow) { const h = (u * 0.55 + 7 * lift) * k; x += h * 0.5; y -= h * 0.12; }
      pts.push(x, y);
    };
    for (const [u, w] of prof) push(u, w);
    for (let i = prof.length - 1; i >= 0; i--) push(prof[i][0], -prof[i][1]);
    return pts;
  };
  const poly = (pts: number[]) => { ctx.beginPath(); ctx.moveTo(pts[0], pts[1]); for (let i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]); ctx.closePath(); };
  ctx.save();
  ctx.globalCompositeOperation = "multiply";
  ctx.fillStyle = "rgba(26,16,51,0.14)";
  poly(outline(true));
  ctx.fill();
  ctx.globalCompositeOperation = "source-over";
  const wAt = (u: number) => { let lo = prof[0]; for (const p of prof) if (p[0] <= u) lo = p; return lo[1]; };
  const band = (u0: number, u1: number, color: string) => {
    const pts: number[] = [];
    for (const u of [u0, u1]) pts.push(ps.x + (ux * u + vx * wAt(u)) * k, ps.y + (uy * u + vy * wAt(u)) * k);
    for (const u of [u1, u0]) pts.push(ps.x + (ux * u - vx * wAt(u)) * k, ps.y + (uy * u - vy * wAt(u)) * k);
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
    const m = kind === "marker";
    band(0, m ? 28 : 12.5, cap);
    band(m ? 28 : 12.5, m ? 61 : 22.5, C.sand);
    band(m ? 61 : 22.5, 2400, C.ink);
    ctx.fillStyle = cap;
    ctx.beginPath();
    ctx.arc(ps.x, ps.y, (m ? 19.5 : 3.2) * k, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.strokeStyle = C.ink;
  ctx.lineWidth = 1.1 / z;
  poly(outline(false));
  ctx.stroke();
  const bw = prof[prof.length - 1][1];
  ctx.strokeStyle = "rgba(244,241,235,0.28)";
  ctx.lineWidth = Math.max(0.6 / z, bw * 0.16 * k);
  ctx.beginPath();
  const u0 = kind === "liner" ? 20 : kind === "marker" ? 66 : 26;
  ctx.moveTo(ps.x + (ux * u0 + vx * bw * 0.45) * k, ps.y + (uy * u0 + vy * bw * 0.45) * k);
  ctx.lineTo(ps.x + (ux * 2400 + vx * bw * 0.45) * k, ps.y + (uy * 2400 + vy * bw * 0.45) * k);
  ctx.stroke();
  ctx.restore();
}

// ------------------------------------------------------------------ the frame

export function drawFrame(ctx: CanvasRenderingContext2D, F: Film, f: number) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalCompositeOperation = "source-over";
  ctx.globalAlpha = 1;
  ctx.fillStyle = C.warm;
  ctx.fillRect(0, 0, W, H);
  const cam = camera(F, f);
  const tx = W / 2 - cam.cx * cam.z, ty = H / 2 - cam.cy * cam.z;
  ctx.setTransform(cam.z, 0, 0, cam.z, tx, ty);
  const view = [cam.cx - W / 2 / cam.z - 4, cam.cy - H / 2 / cam.z - 4, cam.cx + W / 2 / cam.z + 4, cam.cy + H / 2 / cam.z + 4];

  // on the sheet itself: the line, its blue full stop, the signature
  ctx.globalCompositeOperation = "multiply";
  ctx.globalAlpha = 0.95;
  if (f >= T.line.l1[0]) drawPassInk(ctx, F.line.pass, f, 1);
  ctx.globalAlpha = 1;
  const D = F.line.dot;
  if (f >= T.line.dot[0]) {
    ctx.fillStyle = C.blue;
    ctx.strokeStyle = C.blue;
    if (f >= T.line.dot[1]) { ctx.beginPath(); ctx.arc(D.x, D.y, D.r, 0, Math.PI * 2); ctx.fill(); }
    else spiralDab(ctx, D, seg(f, T.line.dot[0], T.line.dot[1]));
  }
  if (f >= T.marker.P[0]) drawMark(ctx, F, f);
  if (f >= T.word[0]) drawWordmark(ctx, F, f);
  if (f >= T.tag[0]) drawTagline(ctx, F, f, cam.z);
  ctx.globalCompositeOperation = "source-over";

  // the cards, bottom of the stack first
  for (let i = 0; i < F.badges.length; i++) {
    const p = cardPose(i, f);
    if (p) drawCard(ctx, F, i, p, f, cam);
  }

  // paper grain over everything (attached to the paper), then tooth specks
  const tex = textures();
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

  drawPen(ctx, penState(F, f), cam.z);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}

/** picture only: the score (score.py) is muxed after render, see NOTES.md */
export const Week08: React.FC = () => {
  const frame = useCurrentFrame();
  const ref = useRef<HTMLCanvasElement>(null);
  const F = getFilm();
  useLayoutEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    drawFrame(cv.getContext("2d")!, F, frame);
  }, [frame, F]);
  return (
    <AbsoluteFill style={{ background: C.warm }}>
      <canvas ref={ref} width={W} height={H} style={{ position: "absolute", inset: 0, width: W, height: H }} />
      {frame >= T.url - 2 ? (
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
          <Label text={URL_TEXT} x={F.end.urlX} baseline={F.end.urlBaseline} frame={frame} reveal={{ start: T.url, dur: 12 }} />
        </svg>
      ) : null}
    </AbsoluteFill>
  );
};

export const WEEK08_FRAMES = DURATION;
export const WEEK08_FPS = FPS;
