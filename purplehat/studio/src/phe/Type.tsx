/**
 * Type for 1080x1920: DM Sans (stand-in for Satoshi) loaded locally, set as SVG text on exact baselines.
 * Headlines Medium + tight tracking, body Regular, labels Medium caps + wide tracking. Sentence case.
 *
 * Kinetic helpers: line / word reveal through masks (text rises from below its own baseline band and is clipped,
 * so nothing fades or blurs), exits upward through the same mask, tracking animation for labels, and a measured
 * full-stop slot so a brand dot can land as the headline's full stop.
 */
import React, { useEffect, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import { C, FONT_FAMILY, FONT_STACK, TYPE, type TypeRole } from "./tokens";
import { type Ease, type EaseName, prog } from "./motion";
import { snap } from "./Layout";

// ------------------------------------------------------------------ font loading

let fontPromise: Promise<void> | null = null;
let fontLoaded = false;

/** Load DM Sans (variable, wght 100-1000) from public/phe/fonts once per page. */
export function loadPheFont(): Promise<void> {
  if (fontPromise) return fontPromise;
  if (typeof window === "undefined" || typeof FontFace === "undefined") return Promise.resolve();
  const face = new FontFace(FONT_FAMILY, `url(${staticFile("phe/fonts/DMSans.ttf")}) format("truetype")`, { weight: "100 1000", style: "normal" });
  fontPromise = face
    .load()
    .then((f) => {
      document.fonts.add(f);
      return document.fonts.ready.then(() => undefined);
    })
    .then(() => {
      fontLoaded = true;
    });
  return fontPromise;
}

/** true once the font is ready. Holds the render (delayRender) until then, and re-renders with real metrics. */
export function usePheFont(): boolean {
  const [ready, setReady] = useState(fontLoaded);
  const [handle] = useState(() => (fontLoaded ? null : delayRender("PhE font (DM Sans)")));
  useEffect(() => {
    if (ready) {
      if (handle !== null) continueRender(handle);
      return;
    }
    let live = true;
    loadPheFont().then(() => live && setReady(true));
    return () => {
      live = false;
    };
  }, [ready, handle]);
  return ready;
}

// ------------------------------------------------------------------ measuring

export interface TypeSpec { size: number; lh: number; weight: number; tracking: number }
export const spec = (role: TypeRole | TypeSpec): TypeSpec => (typeof role === "string" ? TYPE[role] : role);

let ctx: CanvasRenderingContext2D | null = null;
const cache = new Map<string, number>();

/** Advance width in px of `text` set in `role`, including tracking after every glyph (as CSS/SVG letter-spacing). */
export function measure(text: string, role: TypeRole | TypeSpec): number {
  const s = spec(role);
  const key = `${fontLoaded ? 1 : 0}|${s.weight}|${s.size}|${s.tracking}|${text}`;
  const hit = cache.get(key);
  if (hit !== undefined) return hit;
  if (typeof document === "undefined") return text.length * s.size * 0.55;
  ctx ||= document.createElement("canvas").getContext("2d");
  if (!ctx) return text.length * s.size * 0.55;
  ctx.font = `${s.weight} ${s.size}px ${FONT_STACK}`;
  const c = ctx as CanvasRenderingContext2D & { letterSpacing?: string };
  if ("letterSpacing" in c) c.letterSpacing = "0px";
  const w = ctx.measureText(text).width + [...text].length * s.tracking * s.size;
  if (fontLoaded) cache.set(key, w);
  return w;
}

/** Greedy line breaking to a max width (sentence case text; no hyphenation). */
export function wrap(text: string, role: TypeRole | TypeSpec, maxWidth: number): string[] {
  const words = text.split(/\s+/).filter(Boolean);
  const lines: string[] = [];
  let cur = "";
  for (const w of words) {
    const next = cur ? cur + " " + w : w;
    if (cur && measure(next, role) > maxWidth) {
      lines.push(cur);
      cur = w;
    } else cur = next;
  }
  if (cur) lines.push(cur);
  return lines;
}

// ------------------------------------------------------------------ layout

export interface WordBox { text: string; x: number; w: number; line: number; index: number }
export interface TextLayout {
  spec: TypeSpec;
  x: number;
  baselines: number[];
  lines: string[];
  words: WordBox[];
  lineWidths: number[];
  /** the full-stop slot after the last line when `stop: 'dot'`: centre + radius of a dot sitting on the baseline */
  stop: { x: number; y: number; r: number } | null;
  /** ink box of the block */
  box: { x: number; y: number; w: number; h: number };
}

/**
 * Lay out lines from a first baseline (snapped to the 8 px grid). With stop 'dot', a trailing '.' on the last line is
 * removed from the text and returned as a dot slot (the brand's full stop).
 */
export function layoutText(lines: string[], role: TypeRole | TypeSpec, x: number, baseline: number, opts: { stop?: "dot" | "text"; lh?: number } = {}): TextLayout {
  const s = spec(role);
  const lh = opts.lh ?? s.lh;
  const ls = lines.slice();
  let stop: TextLayout["stop"] = null;
  const last = ls.length - 1;
  const wantDot = opts.stop === "dot" && ls[last]?.endsWith(".");
  if (wantDot) ls[last] = ls[last].slice(0, -1);
  const baselines = ls.map((_, i) => snap(baseline + i * lh));
  const words: WordBox[] = [];
  const space = measure(" ", s);
  const lineWidths = ls.map((line, li) => {
    let cx = x;
    line.split(" ").forEach((w) => {
      const ww = measure(w, s);
      words.push({ text: w, x: cx, w: ww, line: li, index: words.length });
      cx += ww + space;
    });
    return measure(line, s);
  });
  if (wantDot) {
    const r = s.size * 0.062;
    // trailing tracking is part of the measured width; pull back by it, then a hair of space like a real period
    const endX = x + lineWidths[last] - s.tracking * s.size;
    stop = { x: endX + s.size * 0.035 + r, y: baselines[last] - r, r };
  }
  const top = baselines[0] - s.size * 0.74;
  const bottom = baselines[baselines.length - 1] + s.size * 0.22;
  const w = Math.max(...lineWidths, stop ? stop.x + stop.r - x : 0);
  return { spec: s, x, baselines, lines: ls, words, lineWidths, stop, box: { x, y: top, w, h: bottom - top } };
}

// ------------------------------------------------------------------ rendering

export interface RevealOpts {
  /** frame the first unit starts */
  start: number;
  /** frames between units */
  stagger?: number;
  /** frames per unit */
  dur?: number;
  ease?: EaseName | Ease;
  /** 'line' | 'word' */
  by?: "line" | "word";
}
export interface ExitOpts { start: number; stagger?: number; dur?: number; ease?: EaseName | Ease; by?: "line" | "word"; dir?: "up" | "down" }

let clipId = 0;
const useId = () => {
  const [id] = useState(() => `phe-clip-${++clipId}`);
  return id;
};

/** One run of text on a baseline, clipped to its own band, offset by `rise` (0 = at rest, 1 = one band below). */
const MaskedRun: React.FC<{ text: string; x: number; y: number; s: TypeSpec; color: string; rise: number; clipW: number; tracking?: number; caps?: boolean }> = ({
  text, x, y, s, color, rise, clipW, tracking, caps,
}) => {
  const id = useId();
  const bandTop = y - s.size * 0.95, bandH = s.size * 1.25;
  if (Math.abs(rise) >= 1) return null;
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <rect x={x - s.size * 0.1} y={bandTop} width={clipW + s.size * 0.4} height={bandH} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>
        <text
          x={x}
          y={y + rise * bandH}
          fill={color}
          fontFamily={FONT_STACK}
          fontWeight={s.weight}
          fontSize={s.size}
          letterSpacing={`${tracking ?? s.tracking}em`}
          style={{ fontKerning: "normal", textTransform: caps ? "uppercase" : undefined, fontFeatureSettings: '"kern" 1' }}
        >
          {text}
        </text>
      </g>
    </g>
  );
};

/** rise value for unit i: 1 (hidden below) -> 0 (rest) -> -1 (gone above) */
function riseFor(frame: number, i: number, reveal?: RevealOpts, exit?: ExitOpts) {
  let r = 0;
  if (reveal) r = 1 - prog(frame, reveal.start + i * (reveal.stagger ?? 4), reveal.dur ?? 14, reveal.ease ?? "enter");
  if (exit) {
    const e = prog(frame, exit.start + i * (exit.stagger ?? 3), exit.dur ?? 10, exit.ease ?? "exit");
    if (e > 0) r = (exit.dir === "down" ? 1 : -1) * e;
  }
  return r;
}

export interface HeadlineProps {
  layout: TextLayout;
  frame: number;
  color?: string;
  reveal?: RevealOpts;
  exit?: ExitOpts;
}

/** Headline / any multi-line block from a `layoutText` result, with masked line or word reveals. */
export const TextBlock: React.FC<HeadlineProps> = ({ layout, frame, color = C.violet, reveal, exit }) => {
  usePheFont();
  const s = layout.spec;
  const byWord = (reveal?.by ?? "line") === "word";
  if (byWord) {
    return (
      <g>
        {layout.words.map((w) => (
          <MaskedRun key={w.index} text={w.text} x={w.x} y={layout.baselines[w.line]} s={s} color={color} clipW={w.w} rise={riseFor(frame, w.index, reveal, exit && { ...exit, by: exit.by ?? "word" })} />
        ))}
      </g>
    );
  }
  return (
    <g>
      {layout.lines.map((line, i) => (
        <MaskedRun key={i} text={line} x={layout.x} y={layout.baselines[i]} s={s} color={color} clipW={layout.lineWidths[i]} rise={riseFor(frame, i, reveal, exit)} />
      ))}
    </g>
  );
};

/** Convenience: a headline (display / h1 / h2) from lines of text. */
export const Headline: React.FC<{
  lines: string[];
  x: number;
  baseline: number;
  role?: TypeRole;
  frame: number;
  color?: string;
  reveal?: RevealOpts;
  exit?: ExitOpts;
  stop?: "dot" | "text";
}> = ({ lines, x, baseline, role = "display", frame, color, reveal, exit, stop }) => {
  usePheFont();
  const layout = layoutText(lines, role, x, baseline, { stop });
  return <TextBlock layout={layout} frame={frame} color={color} reveal={reveal} exit={exit} />;
};

/** Body copy, wrapped to a width, revealed by line. */
export const Body: React.FC<{ text: string; x: number; baseline: number; width: number; role?: TypeRole; frame: number; color?: string; reveal?: RevealOpts; exit?: ExitOpts }> = ({
  text, x, baseline, width, role = "body", frame, color = C.ink, reveal, exit,
}) => {
  usePheFont();
  const layout = layoutText(wrap(text, role, width), role, x, baseline);
  return <TextBlock layout={layout} frame={frame} color={color} reveal={reveal} exit={exit} />;
};

/**
 * Label: Medium caps, wide tracking. Reveal rises through a mask while tracking settles from wider to the
 * label's tracking (a quiet, typographic arrival).
 */
export const Label: React.FC<{ text: string; x: number; baseline: number; frame: number; color?: string; reveal?: RevealOpts; exit?: ExitOpts; trackFrom?: number; anchor?: "start" | "end" }> = ({
  text, x, baseline, frame, color = C.violet, reveal, exit, trackFrom = 0.42, anchor = "start",
}) => {
  usePheFont();
  const s = TYPE.label;
  const caps = text.toUpperCase();
  const t = reveal ? prog(frame, reveal.start, (reveal.dur ?? 14) + 8, "enter") : 1;
  const tracking = trackFrom + (s.tracking - trackFrom) * t;
  const w = measure(caps, { ...s, tracking });
  const x0 = anchor === "end" ? x - (w - tracking * s.size) : x;
  return <MaskedRun text={caps} x={x0} y={snap(baseline)} s={s} color={color} clipW={w} tracking={tracking} rise={riseFor(frame, 0, reveal, exit)} />;
};
