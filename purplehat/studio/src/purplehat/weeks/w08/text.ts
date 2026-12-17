/**
 * Week 8: type as plotter paths. DM Sans outlines (baked by tools/glyphs.py, with GPOS kerning and the kit's
 * tracking) are laid out in paper units, then turned into what a pen plotter actually draws: each glyph's contour
 * (one closed polyline per ring) and a hatch fill (even-odd scanlines at any angle). Pure TS, no DOM.
 */
import GLYPHS from "./glyphs.json";
import type { Stroke, Pen } from "../../mediums/plotter/scene";

export type Style = "title" | "body" | "label";
interface GlyphSrc { ch: string; x: number; bb: number[]; c: number[][] }
interface RunSrc { w: number; glyphs: GlyphSrc[] }
const SRC = GLYPHS as unknown as Record<Style, Record<string, RunSrc>>;

export interface Glyph { ch: string; polys: number[][]; bb: [number, number, number, number] }
export interface TextRun { text: string; glyphs: Glyph[]; x: number; base: number; size: number; w: number }

/** lay a baked string out at `size` px (paper units) with its baseline at `base` */
export function layout(style: Style, text: string, size: number, x: number, base: number, align: "left" | "center" | "right" = "left"): TextRun {
  const src = SRC[style][text];
  if (!src) throw new Error(`w08 glyphs.json has no ${style} "${text}" (re-run tools/glyphs.py)`);
  const k = size / 1000;
  const w = src.w * k;
  const x0 = align === "left" ? x : align === "center" ? x - w / 2 : x - w;
  const glyphs = src.glyphs
    .filter((g) => g.c.length)
    .map((g) => ({
      ch: g.ch,
      polys: g.c.map((c) => c.map((v, i) => (i % 2 ? base + v * k : x0 + v * k))),
      bb: [x0 + g.bb[0] * k, base + g.bb[1] * k, x0 + g.bb[2] * k, base + g.bb[3] * k] as [number, number, number, number],
    }));
  return { text, glyphs, x: x0, base, size, w };
}

/** width of a baked string at `size` */
export const textWidth = (style: Style, text: string, size: number) => (SRC[style][text]?.w ?? 0) * (size / 1000);

/**
 * Even-odd hatch of a set of rings: scanlines `spacing` apart at `angle` (radians). Returns segments x0 y0 x1 y1.
 * Rows alternate direction so a greedy plot order zig-zags like a real fill.
 */
export function hatch(polys: number[][], angle: number, spacing: number, phase = 0.5): number[][] {
  const ca = Math.cos(angle), sa = Math.sin(angle);
  // rotate into (u, v): scanlines are v = const
  const rings = polys.map((p) => {
    const r = new Float64Array(p.length);
    for (let i = 0; i < p.length; i += 2) { r[i] = p[i] * ca + p[i + 1] * sa; r[i + 1] = -p[i] * sa + p[i + 1] * ca; }
    return r;
  });
  let v0 = Infinity, v1 = -Infinity;
  for (const r of rings) for (let i = 1; i < r.length; i += 2) { v0 = Math.min(v0, r[i]); v1 = Math.max(v1, r[i]); }
  const out: number[][] = [];
  const start = Math.ceil(v0 / spacing - phase) + phase;
  let row = 0;
  for (let s = start; s * spacing < v1; s += 1, row++) {
    const v = s * spacing;
    const xs: number[] = [];
    for (const r of rings) {
      const n = r.length / 2;
      for (let i = 0; i < n; i++) {
        const j = (i + 1) % n;
        const ua = r[i * 2], va = r[i * 2 + 1], ub = r[j * 2], vb = r[j * 2 + 1];
        if ((va <= v && v < vb) || (vb <= v && v < va)) xs.push(ua + ((v - va) * (ub - ua)) / (vb - va));
      }
    }
    xs.sort((a, b) => a - b);
    const segs: number[][] = [];
    for (let i = 0; i + 1 < xs.length; i += 2) {
      if (xs[i + 1] - xs[i] < 0.6) continue;
      const a = xs[i] + 0.15, b = xs[i + 1] - 0.15;
      const p0 = [a * ca - v * sa, a * sa + v * ca], p1 = [b * ca - v * sa, b * sa + v * ca];
      segs.push(row % 2 ? [p1[0], p1[1], p0[0], p0[1]] : [p0[0], p0[1], p1[0], p1[1]]);
    }
    if (row % 2) segs.reverse();
    out.push(...segs);
  }
  return out;
}

export function mkStroke(pts: number[], pen: Pen, g: string, o = 0): Stroke {
  const n = pts.length / 2;
  const acc = new Float32Array(n);
  for (let i = 1; i < n; i++) acc[i] = acc[i - 1] + Math.hypot(pts[i * 2] - pts[i * 2 - 2], pts[i * 2 + 1] - pts[i * 2 - 1]);
  return { p: new Float32Array(pts), pen, g, len: acc[n - 1], acc, o };
}

export interface TextPaths { strokes: Stroke[]; glyphGroups: string[] }

/**
 * A text run as plotter strokes, glyph by glyph: contour first (`<prefix>-NN-a`), then its hatch (`<prefix>-NN-b`).
 * `idx0` continues the glyph numbering across lines.
 */
export function textStrokes(run: TextRun, prefix: string, opts: { spacing: number; angle?: number; pen?: Pen; outline?: boolean; idx0?: number }): TextPaths {
  const strokes: Stroke[] = [];
  const glyphGroups: string[] = [];
  const pen = opts.pen ?? 1;
  run.glyphs.forEach((g, i) => {
    const id = `${prefix}-${String((opts.idx0 ?? 0) + i).padStart(2, "0")}`;
    glyphGroups.push(id);
    if (opts.outline !== false) for (const p of g.polys) strokes.push(mkStroke(p, pen, `${id}-a`));
    for (const s of hatch(g.polys, opts.angle ?? 0, opts.spacing)) strokes.push(mkStroke(s, pen, `${id}-b`));
  });
  return { strokes, glyphGroups };
}

/** rounded rectangle ring (closed polyline), radius clamped to half the short side */
export function roundRect(x: number, y: number, w: number, h: number, r: number, step = 2): number[] {
  r = Math.min(r, w / 2, h / 2);
  const out: number[] = [];
  const arc = (cx: number, cy: number, a0: number) => {
    const n = Math.max(4, Math.ceil((r * Math.PI) / 2 / step));
    for (let k = 0; k <= n; k++) { const a = a0 + ((Math.PI / 2) * k) / n; out.push(cx + r * Math.cos(a), cy + r * Math.sin(a)); }
  };
  arc(x + w - r, y + r, -Math.PI / 2);
  arc(x + w - r, y + h - r, 0);
  arc(x + r, y + h - r, Math.PI / 2);
  arc(x + r, y + r, Math.PI);
  out.push(out[0], out[1]);
  return out;
}
