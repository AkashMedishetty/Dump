/**
 * The nine PhE pattern systems (guidelines p.30-39) as SVG, built from one module u (circle diameter = pill height,
 * gap 0.32 u, stroke u/16 .. u/50). Outline only; at most one filled accent (Electric Blue) shape per pattern.
 *
 * Rules the components enforce:
 *  - `exclude` rects (text, logo, + their clear space) are kept empty: shapes that would touch them are not drawn.
 *    Patterns never sit under text or the logo.
 *  - Shapes crop at the pattern's own edge (clip), never inside.
 *  - Flat colour only.
 *
 * Common props: x, y, w, h (px area), u (module px), color, accent (show the one blue shape), progress (0..1
 * animate-in), t (seconds, for loops), exclude, seed.
 */
import React, { useState } from "react";
import { C } from "./tokens";
import { type Rect } from "./Layout";
import { PillStroke, Stroke } from "./Stroke";
import { EASE, clamp01, lerp } from "./motion";
import { GEOMETRY } from "./brand/phe-logo.js";

export interface PatternProps {
  x?: number;
  y?: number;
  w?: number;
  h?: number;
  u?: number;
  color?: string;
  accent?: boolean;
  accentColor?: string;
  /** animate-in 0..1 (1 = fully built) */
  progress?: number;
  /** seconds, for continuous motion (orbit, lanes) */
  t?: number;
  exclude?: Rect[];
  seed?: number;
}

// ------------------------------------------------------------------ helpers

export function rng(seed = 1) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const hits = (r: Rect, ex: Rect[] | undefined, pad: number) =>
  !!ex?.some((e) => r.x < e.x + e.w + pad && r.x + r.w > e.x - pad && r.y < e.y + e.h + pad && r.y + r.h > e.y - pad);
/** local animate-in progress for an item whose order is o in 0..1 (spread = fraction of the timeline used by the stagger) */
const local = (p: number, o: number, spread = 0.6) => clamp01((p - o * spread) / (1 - spread));
const pop = (v: number) => EASE.overshoot(clamp01(v));

let clipN = 0;
const Clip: React.FC<{ x: number; y: number; w: number; h: number; children: React.ReactNode }> = ({ x, y, w, h, children }) => {
  const [id] = useState(() => `phe-pat-${++clipN}`);
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <rect x={x} y={y} width={w} height={h} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>{children}</g>
    </g>
  );
};
const defaults = (p: PatternProps) => ({
  x: p.x ?? 0, y: p.y ?? 0, w: p.w ?? 1080, h: p.h ?? 1920, u: p.u ?? 96, color: p.color ?? C.violet,
  accent: p.accent ?? true, accentColor: p.accentColor ?? C.blue, progress: p.progress ?? 1, t: p.t ?? 0, ex: p.exclude, seed: p.seed ?? 7,
});

// ------------------------------------------------------------------ P01 Toggle field

/** P01 Toggle field: rows of outline toggles; one in seven switched on; one knob is the accent. */
export const ToggleField: React.FC<PatternProps> = (props) => {
  const { x, y, w, h, u, color, accent, accentColor, progress, ex, seed } = defaults(props);
  const R = rng(seed), pw = 1.9 * u, gx = 0.42 * u, gy = 0.42 * u, sw = Math.max(2, u / 16);
  const rows = Math.ceil(h / (u + gy)) + 1, cols = Math.ceil(w / (pw + gx)) + 2;
  const items: React.ReactNode[] = [];
  const cand: number[] = [];
  const cells: Array<{ cx: number; cy: number; on: boolean; o: number }> = [];
  for (let r = 0; r < rows; r++) {
    for (let c = -1; c < cols; c++) {
      const cx = x + c * (pw + gx) + (r % 2 ? (pw + gx) / 2 : 0) + pw / 2, cy = y + r * (u + gy) + u / 2;
      if (hits({ x: cx - pw / 2, y: cy - u / 2, w: pw, h: u }, ex, u * 0.3)) continue;
      const on = R() < 1 / 7;
      if (on && cx > x + pw && cx < x + w - pw && cy > y + u && cy < y + h - u) cand.push(cells.length);
      cells.push({ cx, cy, on, o: clamp01(((cx - x) / w) * 0.6 + ((cy - y) / h) * 0.4) });
    }
  }
  const acc = accent && cand.length ? cand[Math.floor(cand.length / 2)] : -1;
  cells.forEach((c, i) => {
    const p = local(progress, c.o);
    if (p <= 0) return;
    const draw = EASE.draw(clamp01(p / 0.6));
    const sw2 = EASE.travel(clamp01((p - 0.55) / 0.45));
    const kx = c.cx - pw / 2 + u / 2 + (c.on ? sw2 * (pw - u) : 0), kr = u * 0.3;
    items.push(
      <g key={i}>
        <PillStroke cx={c.cx} cy={c.cy} w={pw} h={u} draw={draw} width={sw} color={color} />
        {draw > 0.6 ? (
          i === acc ? <circle cx={kx} cy={c.cy} r={kr * pop((draw - 0.6) / 0.4)} fill={accentColor} /> :
            <circle cx={kx} cy={c.cy} r={Math.max(0, (kr - sw / 2) * pop((draw - 0.6) / 0.4))} fill="none" stroke={color} strokeWidth={sw} />
        ) : null}
      </g>,
    );
  });
  return <Clip x={x} y={y} w={w} h={h}>{items}</Clip>;
};

// ------------------------------------------------------------------ P02 Ripple

/** P02 Ripple: concentric pill outlines around a capsule holding the accent dot. cx/cy default to the area centre. */
export const Ripple: React.FC<PatternProps & { cx?: number; cy?: number; rings?: number }> = (props) => {
  const { x, y, w, h, u, color, accent, accentColor, progress, ex } = defaults(props);
  const cx = props.cx ?? x + w / 2, cy = props.cy ?? y + h / 2;
  const n = props.rings ?? 18, step = u * 0.32, sw = Math.max(1.5, u / 40);
  const w0 = 2.6 * u, h0 = u;
  const items: React.ReactNode[] = [];
  for (let i = 0; i < n; i++) {
    const ww = w0 + 2 * i * step, hh = h0 + 2 * i * step;
    if (hits({ x: cx - ww / 2, y: cy - hh / 2, w: ww, h: hh }, ex, 0) && ex?.some((e) => e.x > cx - ww / 2 && e.x + e.w < cx + ww / 2 && e.y > cy - hh / 2 && e.y + e.h < cy + hh / 2) === false) continue;
    const p = local(progress, i / n, 0.7);
    if (p > 0) items.push(<PillStroke key={i} cx={cx} cy={cy} w={ww} h={hh} draw={EASE.draw(p)} width={sw} color={color} />);
  }
  const d = local(progress, 0, 0.7);
  return (
    <Clip x={x} y={y} w={w} h={h}>
      {items}
      {accent && d > 0 ? <circle cx={cx + w0 / 2 - h0 / 2} cy={cy} r={h0 * 0.4 * pop(d)} fill={accentColor} /> : null}
    </Clip>
  );
};

// ------------------------------------------------------------------ P03 Stroke · gap · dot

/** P03 Stroke·gap·dot: rows of round-capped strokes, each followed by a gap and a dot (ticket-stub rhythm). */
export const StrokeGapDot: React.FC<PatternProps & { weight?: number }> = (props) => {
  const { x, y, w, h, u, color, accent, accentColor, progress, ex, seed } = defaults(props);
  const R = rng(seed), wt = props.weight ?? u * 0.22, pitch = wt * 2.1, gap = wt * 1.1;
  const rows = Math.ceil(h / pitch) + 1;
  const items: React.ReactNode[] = [];
  let accentDone = !accent;
  for (let r = 0; r < rows; r++) {
    const cy = y + r * pitch + wt / 2;
    let cx = x - R() * 2 * u;
    let k = 0;
    while (cx < x + w + u) {
      const len = (1.8 + R() * 1.5) * u * 0.9;
      const x0 = cx + wt / 2, x1 = cx + len - wt / 2, dx = cx + len + gap + wt / 2;
      const o = clamp01((r / rows) * 0.5 + ((cx - x) / w) * 0.5);
      const p = local(progress, o, 0.6);
      if (!hits({ x: cx, y: cy - wt / 2, w: len + gap + wt, h: wt }, ex, wt)) {
        if (p > 0) items.push(<Stroke key={`${r}-${k}`} d={`M${x0} ${cy}L${x1} ${cy}`} draw={EASE.draw(clamp01(p / 0.7))} width={wt} color={color} />);
        const isAcc = !accentDone && r === Math.floor(rows / 2) && dx > x + w * 0.4;
        if (isAcc) accentDone = true;
        const dp = clamp01((p - 0.6) / 0.4);
        if (dp > 0) items.push(<circle key={`d${r}-${k}`} cx={dx} cy={cy} r={(wt / 2) * pop(dp)} fill={isAcc ? accentColor : color} />);
      }
      cx = dx + wt / 2 + gap;
      k++;
    }
  }
  return <Clip x={x} y={y} w={w} h={h}>{items}</Clip>;
};

// ------------------------------------------------------------------ P04 Constellation

/** P04 Constellation: people as points, hairline links to nearest neighbours, a few toggles, one accent dot. */
export const Constellation: React.FC<PatternProps & { density?: number }> = (props) => {
  const { x, y, w, h, u, color, accent, accentColor, progress, ex, seed } = defaults(props);
  const R = rng(seed), cell = u * 1.6 / (props.density ?? 1);
  const pts: Array<{ x: number; y: number; o: number; kind: number }> = [];
  for (let gy = 0; gy < h / cell + 1; gy++)
    for (let gx = 0; gx < w / cell + 1; gx++) {
      const px = x + (gx + 0.15 + R() * 0.7) * cell, py = y + (gy + 0.15 + R() * 0.7) * cell;
      const kind = R();
      if (hits({ x: px - u * 0.4, y: py - u * 0.2, w: u * 0.8, h: u * 0.4 }, ex, u * 0.4)) continue;
      pts.push({ x: px, y: py, o: R(), kind });
    }
  const sw = Math.max(1, u / 48), dr = u * 0.07;
  const links: React.ReactNode[] = [];
  const seen = new Set<string>();
  pts.forEach((a, i) => {
    const near = pts.map((b, j) => ({ j, d: (a.x - b.x) ** 2 + (a.y - b.y) ** 2 })).filter((q) => q.j !== i).sort((p, q) => p.d - q.d).slice(0, 3);
    near.forEach(({ j }) => {
      const key = i < j ? `${i}-${j}` : `${j}-${i}`;
      if (seen.has(key)) return;
      seen.add(key);
      const b = pts[j];
      const p = local(progress, Math.max(a.o, b.o), 0.6);
      if (p <= 0) return;
      const e = EASE.draw(p);
      links.push(<line key={key} x1={a.x} y1={a.y} x2={lerp(a.x, b.x, e)} y2={lerp(a.y, b.y, e)} stroke={color} strokeWidth={sw} strokeLinecap="round" />);
    });
  });
  const accIdx = accent ? pts.reduce((best, p, i) => (Math.abs(p.x - (x + w * 0.62)) + Math.abs(p.y - (y + h * 0.45)) < Math.abs(pts[best].x - (x + w * 0.62)) + Math.abs(pts[best].y - (y + h * 0.45)) ? i : best), 0) : -1;
  const nodes = pts.map((p, i) => {
    const q = pop(local(progress, p.o, 0.6) * 1.4);
    if (q <= 0) return null;
    if (i === accIdx) return <circle key={i} cx={p.x} cy={p.y} r={dr * 2.2 * q} fill={accentColor} />;
    if (p.kind > 0.93) {
      const tw = u * 0.62, th = u * 0.28;
      return (
        <g key={i} transform={`translate(${p.x} ${p.y}) scale(${q})`}>
          <rect x={-tw / 2} y={-th / 2} width={tw} height={th} rx={th / 2} fill={C.warm} stroke={color} strokeWidth={sw * 2} />
          <circle cx={tw / 2 - th / 2} cy={0} r={th * 0.28} fill={color} />
        </g>
      );
    }
    return <circle key={i} cx={p.x} cy={p.y} r={dr * (p.kind > 0.6 ? 1.4 : 1) * q} fill={color} />;
  });
  return <Clip x={x} y={y} w={w} h={h}>{links}{nodes}</Clip>;
};

// ------------------------------------------------------------------ P05 Monogram

/** P05 Monogram: the mark tiled in a quiet flat tint (default Violet-100 on Warm White). Dots in the same tint. */
export const Monogram: React.FC<PatternProps & { markW?: number }> = (props) => {
  const { x, y, w, h, progress, ex } = defaults(props);
  const color = props.color ?? C.violet100;
  const mw = props.markW ?? 220, k = mw / GEOMETRY.width, mh = GEOMETRY.height * k, gx = mw * 0.32, gy = mh * 0.62;
  const rows = Math.ceil(h / (mh + gy)) + 1, cols = Math.ceil(w / (mw + gx)) + 2;
  const items: React.ReactNode[] = [];
  for (let r = 0; r < rows; r++)
    for (let c = -1; c < cols; c++) {
      const left = x + c * (mw + gx) + (r % 2 ? -(mw + gx) / 2 : 0), top = y + r * (mh + gy);
      if (hits({ x: left, y: top, w: mw, h: mh }, ex, mh * 0.3)) continue;
      const p = local(progress, clamp01((r / rows) * 0.7 + (c / cols) * 0.3), 0.6);
      if (p <= 0) continue;
      const dr = EASE.draw(clamp01(p / 0.75)), dp = pop((p - 0.7) / 0.3);
      items.push(
        <g key={`${r}-${c}`} transform={`translate(${left} ${top}) scale(${k})`}>
          {GEOMETRY.strokes.map((s) => <Stroke key={s.id} d={s.d} draw={dr} width={GEOMETRY.w} color={color} />)}
          {dp > 0 ? GEOMETRY.dots.map((d) => <circle key={d.id} cx={d.x} cy={d.y} r={d.r * dp} fill={color} />) : null}
        </g>,
      );
    }
  return <Clip x={x} y={y} w={w} h={h}>{items}</Clip>;
};

// ------------------------------------------------------------------ P06 Lanes

/** P06 Lanes: rows of solid pills and circles with the odd outline toggle; lanes slide in and drift (wayfinding, motion bgs). */
export const Lanes: React.FC<PatternProps & { fills?: string[]; speed?: number }> = (props) => {
  const { x, y, w, h, u, color, accent, accentColor, progress, t, ex, seed } = defaults(props);
  const R = rng(seed), fills = props.fills ?? [C.white, C.violet100, C.white, C.sand], gap = 0.32 * u, pitch = u + gap * 1.4;
  const rows = Math.ceil(h / pitch) + 1, sw = Math.max(2, u / 16);
  const out: React.ReactNode[] = [];
  let accDone = !accent;
  for (let r = 0; r < rows; r++) {
    const cy = y + r * pitch + u / 2, dir = r % 2 ? 1 : -1;
    const p = EASE.arrive(local(progress, r / rows, 0.5));
    if (p <= 0) continue;
    const drift = (t * (props.speed ?? 24) * dir) % (u * 8);
    const shift = (1 - p) * w * 0.6 * dir + drift;
    let cx = x - u * 8 + R() * u;
    let k = 0;
    while (cx < x + w + u * 8) {
      const kind = R(), len = kind < 0.35 ? u : (1.8 + R() * 1.5) * u;
      const bx = cx + shift;
      const box = { x: bx, y: cy - u / 2, w: len, h: u };
      if (!hits(box, ex, gap * 2)) {
        if (kind < 0.35) {
          const solid = R() < 0.25;
          out.push(<circle key={`${r}-${k}`} cx={bx + u / 2} cy={cy} r={u / 2} fill={solid ? color : fills[(r + k) % fills.length]} />);
        } else if (kind > 0.85) {
          const isAcc = !accDone && r === Math.floor(rows / 2) && bx > x + w * 0.3 && bx + len < x + w * 0.8;
          if (isAcc) accDone = true;
          out.push(
            <g key={`${r}-${k}`}>
              <rect x={bx + sw / 2} y={cy - u / 2 + sw / 2} width={len - sw} height={u - sw} rx={(u - sw) / 2} fill="none" stroke={color} strokeWidth={sw} />
              <circle cx={bx + len - u / 2} cy={cy} r={u * 0.3} fill={isAcc ? accentColor : color} />
            </g>,
          );
        } else out.push(<rect key={`${r}-${k}`} x={bx} y={cy - u / 2} width={len} height={u} rx={u / 2} fill={fills[(r * 3 + k) % fills.length]} />);
      }
      cx += len + gap;
      k++;
    }
  }
  return <Clip x={x} y={y} w={w} h={h}>{out}</Clip>;
};

// ------------------------------------------------------------------ P07 Halftone capsule

/** P07 Halftone capsule: a dot screen whose dots swell inside a capsule, with the accent disc. */
export const HalftoneCapsule: React.FC<PatternProps & { pitch?: number; capW?: number; capH?: number; cx?: number; cy?: number }> = (props) => {
  const { x, y, w, h, color, accent, accentColor, progress, ex } = defaults(props);
  const pitch = props.pitch ?? 22, cx = props.cx ?? x + w / 2, cy = props.cy ?? y + h / 2;
  const cw = props.capW ?? w * 0.78, ch = props.capH ?? Math.min(h * 0.4, cw * 0.48);
  const rr = ch / 2, hx = cw / 2 - rr;
  const sdf = (px: number, py: number) => Math.hypot(Math.max(Math.abs(px - cx) - hx, 0), py - cy) - rr;
  const dots: React.ReactNode[] = [];
  const maxD = Math.hypot(w, h) / 2;
  for (let py = y + pitch / 2; py < y + h; py += pitch)
    for (let px = x + pitch / 2; px < x + w; px += pitch) {
      const d = sdf(px, py);
      const s = clamp01(1 - (d + rr * 0.35) / (rr * 1.6));
      const r0 = pitch * 0.42 * s * s;
      if (r0 < 0.9) continue;
      if (hits({ x: px - r0, y: py - r0, w: 2 * r0, h: 2 * r0 }, ex, pitch)) continue;
      const p = local(progress, Math.hypot(px - cx, py - cy) / maxD, 0.6);
      const r = r0 * pop(p);
      if (r > 0.3) dots.push(<circle key={`${px}-${py}`} cx={px} cy={py} r={r} fill={color} />);
    }
  const a = pop(local(progress, 0.15, 0.6));
  return (
    <Clip x={x} y={y} w={w} h={h}>
      {dots}
      {accent && a > 0 ? <circle cx={cx + hx * 0.85} cy={cy} r={rr * 0.95 * a} fill={accentColor} /> : null}
    </Clip>
  );
};

// ------------------------------------------------------------------ P08 Supergraphic

/** P08 Supergraphic: the mark at architectural scale, cropped by the frame edge; strokes draw on, dots land. */
export const Supergraphic: React.FC<PatternProps & { markH?: number; left?: number; top?: number; dotColor?: string }> = (props) => {
  const { x, y, w, h, color, progress } = defaults(props);
  const mh = props.markH ?? h * 0.75, k = mh / GEOMETRY.height;
  const left = props.left ?? x - GEOMETRY.width * k * 0.12, top = props.top ?? y + (h - mh) / 2;
  const dotColor = props.dotColor ?? C.blue;
  const order = ["P", "h-stem", "h-arch", "E-top", "E-bowl"];
  return (
    <Clip x={x} y={y} w={w} h={h}>
      <g transform={`translate(${left} ${top}) scale(${k})`}>
        {GEOMETRY.strokes.map((s) => {
          const i = order.indexOf(s.id);
          return <Stroke key={s.id} d={s.d} draw={EASE.draw(local(progress, i / 5, 0.5))} width={GEOMETRY.w} color={color} />;
        })}
        {GEOMETRY.dots.map((d, i) => {
          const q = pop(local(progress, 0.75 + i * 0.08, 0.95));
          return q > 0 ? <circle key={d.id} cx={d.x} cy={d.y} r={d.r * q} fill={dotColor} /> : null;
        })}
      </g>
    </Clip>
  );
};

// ------------------------------------------------------------------ P09 Orbit

/** P09 Orbit: concentric hairline orbits with travelling dots around a central toggle (opening screens, countdowns). */
export const Orbit: React.FC<PatternProps & { cx?: number; cy?: number; rings?: number }> = (props) => {
  const { x, y, w, h, u, color, accent, accentColor, progress, t, ex, seed } = defaults(props);
  const R = rng(seed), cx = props.cx ?? x + w / 2, cy = props.cy ?? y + h / 2, n = props.rings ?? 9;
  const r0 = u * 1.6, step = u * 0.95, sw = Math.max(1.2, u / 48);
  const out: React.ReactNode[] = [];
  for (let i = 0; i < n; i++) {
    const r = r0 + i * step;
    const p = local(progress, i / n, 0.6);
    if (p <= 0) continue;
    const a0 = -Math.PI / 2, sweep = EASE.draw(p) * Math.PI * 2;
    if (sweep >= Math.PI * 2 - 1e-3) out.push(<circle key={`o${i}`} cx={cx} cy={cy} r={r} fill="none" stroke={color} strokeWidth={sw} />);
    else {
      const x1 = cx + r * Math.cos(a0 + sweep), y1 = cy + r * Math.sin(a0 + sweep);
      out.push(<path key={`o${i}`} d={`M${cx} ${cy - r}A${r} ${r} 0 ${sweep > Math.PI ? 1 : 0} 1 ${x1} ${y1}`} fill="none" stroke={color} strokeWidth={sw} />);
    }
    const m = 1 + Math.floor(R() * 3);
    for (let j = 0; j < m; j++) {
      const speed = (0.12 + R() * 0.2) * (i % 2 ? 1 : -1) * (6 / (i + 3));
      const ang = R() * Math.PI * 2 + t * speed;
      const px = cx + r * Math.cos(ang), py = cy + r * Math.sin(ang);
      const dr = u * (0.06 + R() * 0.06);
      if (hits({ x: px - dr, y: py - dr, w: 2 * dr, h: 2 * dr }, ex, u * 0.2)) continue;
      const q = pop((p - 0.5) / 0.5);
      if (q > 0) out.push(<circle key={`d${i}-${j}`} cx={px} cy={py} r={dr * q} fill={color} />);
    }
  }
  const c = local(progress, 0, 0.6), tw = u * 1.5, th = u * 0.62;
  const on = EASE.travel(clamp01((progress - 0.55) / 0.45));
  return (
    <Clip x={x} y={y} w={w} h={h}>
      {out}
      {c > 0 ? (
        <g transform={`translate(${cx} ${cy}) scale(${pop(c)})`}>
          <rect x={-tw / 2} y={-th / 2} width={tw} height={th} rx={th / 2} fill={C.white} stroke={color} strokeWidth={sw * 2} />
          <circle cx={lerp(-tw / 2 + th / 2, tw / 2 - th / 2, on)} cy={0} r={th * 0.34} fill={accent ? accentColor : color} />
        </g>
      ) : null}
    </Clip>
  );
};

export const PATTERNS = { ToggleField, Ripple, StrokeGapDot, Constellation, Monogram, Lanes, HalftoneCapsule, Supergraphic, Orbit } as const;
export type PatternName = keyof typeof PATTERNS;
