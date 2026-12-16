/**
 * 9:16 reel layout: frame, grid, safe zones, baseline grid and a debug overlay (off in renders).
 *
 * Every kit component draws SVG into one full-frame <svg> (viewBox 0 0 1080 1920), so positions are exact pixels,
 * text sits on true baselines, and transitions can clip whole scenes.
 */
import React from "react";
import { AbsoluteFill, getRemotionEnvironment } from "remotion";
import { C, FONT_STACK, GROUND, type Ground } from "./tokens";

export const W = 1080;
export const H = 1920;
/** No text in the top 220 px or bottom 420 px; 90 px side margins (Instagram / TikTok UI). */
export const SAFE = { top: 220, bottom: 420, side: 90 } as const;
export const SAFE_RECT = { x: SAFE.side, y: SAFE.top, w: W - 2 * SAFE.side, h: H - SAFE.top - SAFE.bottom } as const;
/** 6 columns inside the side margins */
export const GRID = { cols: 6, gutter: 24, margin: SAFE.side, baseline: 8 } as const;
export const COL_W = (W - 2 * GRID.margin - (GRID.cols - 1) * GRID.gutter) / GRID.cols;

/** x of the left edge of column c (0-based) */
export const colX = (c: number) => GRID.margin + c * (COL_W + GRID.gutter);
/** width spanning n columns */
export const span = (n: number) => n * COL_W + (n - 1) * GRID.gutter;
/** snap a y to the 8 px baseline grid */
export const snap = (y: number, step: number = GRID.baseline) => Math.round(y / step) * step;
/** horizontal centre */
export const CX = W / 2;

export interface Rect { x: number; y: number; w: number; h: number }
export const inset = (r: Rect, d: number): Rect => ({ x: r.x - d, y: r.y - d, w: r.w + 2 * d, h: r.h + 2 * d });

/**
 * The stage: flat ground + one full-frame SVG. Children are SVG elements (kit components return <g>).
 * `html` children render above the SVG (rarely needed).
 */
export const PheFrame: React.FC<{
  ground?: Ground | string;
  /** grid + safe-zone overlay. `true` shows it in the Studio only (never in renders); "force" also in renders (QA stills). */
  debug?: boolean | "force";
  children?: React.ReactNode;
  html?: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ ground = "warm", debug = false, children, html, style }) => {
  const bg = (GROUND as Record<string, string>)[ground] ?? ground;
  const showDebug = debug === "force" || (debug === true && !getRemotionEnvironment().isRendering);
  return (
    <AbsoluteFill style={{ background: bg, fontFamily: FONT_STACK, ...style }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
        {children}
        {showDebug ? <DebugOverlay /> : null}
      </svg>
      {html}
    </AbsoluteFill>
  );
};

/** Flat full-frame fill (use for colour holds and as a transition plate) */
export const Fill: React.FC<{ color: string; opacity?: number }> = ({ color, opacity = 1 }) =>
  opacity <= 0 ? null : <rect x={0} y={0} width={W} height={H} fill={color} opacity={opacity} />;

/** Safe zones, columns and baseline grid. Only for layout work: never pass debug in a render. */
export const DebugOverlay: React.FC = () => {
  const lines: React.ReactNode[] = [];
  for (let y = 0; y <= H; y += GRID.baseline * 4) lines.push(<line key={"b" + y} x1={0} x2={W} y1={y} y2={y} stroke="#00B3FF" strokeOpacity={0.12} strokeWidth={1} />);
  return (
    <g pointerEvents="none">
      {lines}
      {Array.from({ length: GRID.cols }, (_, c) => (
        <rect key={"c" + c} x={colX(c)} y={0} width={COL_W} height={H} fill="#FF2D87" fillOpacity={0.05} />
      ))}
      <rect x={0} y={0} width={W} height={SAFE.top} fill="#FF3B30" fillOpacity={0.12} />
      <rect x={0} y={H - SAFE.bottom} width={W} height={SAFE.bottom} fill="#FF3B30" fillOpacity={0.12} />
      <rect x={SAFE_RECT.x} y={SAFE_RECT.y} width={SAFE_RECT.w} height={SAFE_RECT.h} fill="none" stroke="#FF3B30" strokeWidth={2} strokeDasharray="10 8" />
      <line x1={CX} x2={CX} y1={0} y2={H} stroke="#00B3FF" strokeOpacity={0.4} strokeWidth={1} />
    </g>
  );
};

export { C };
