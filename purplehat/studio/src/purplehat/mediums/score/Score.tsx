/**
 * PheMedium_score: "We compose experiences." told in the composer's own medium, notation.
 *
 *  1. A five-nib pen (a rastrum) rules the staves on warm manuscript paper; the clefs and 4/4 are written in.
 *  2. An original 4-bar melody is written note by note, each notehead touching the paper on the beat it sounds,
 *     stems flicked, beams laid, a phrase mark following the pen. One note, the top of the phrase, is blue.
 *  3. Coda: the pen writes the final bar, and the final bar is the PhE mark (its strokes fall exactly on the
 *     staff's top and bottom lines). The notation lifts away; every ink note hops down the page into the mark's
 *     three dots (the melody replays, fast, as they land). The staves are pulled away.
 *  4. The blue note runs P -> h -> E on the IV - V - I cadence and lights the dots. "We compose experiences."
 *
 * Ink on Warm White; the logo is drawn from the master geometry (PheLogo), uniform scale + translate only.
 */
import React, { useMemo } from "react";
import { AbsoluteFill, Html5Audio, Img, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK, TYPE } from "../../../phe/tokens";
import { PheLogo, GEOMETRY, type LogoPlace, restPose } from "../../../phe/Logo";
import { Label, TextBlock, layoutText, measure, usePheFont } from "../../../phe/Type";
import { EASE, clamp01, contactSquash, lerp, prog, settle, squash, hopPx } from "../../../phe/motion";
import { GLYPH, type GlyphName } from "./glyphs";
import { makePage, hopSchedule, yOf, type Aspect, type Page, type Sys } from "./layout";
import { T } from "./timeline";
import paper from "./paper.jpg";
import scoreWav from "./score.wav";

const INK = C.violet;
const SPARK = C.blue;
const LABEL_INK = C.ink;
const SHOW_HAIRPIN = false;

// ------------------------------------------------------------------ helpers

/** a glyph placed with its SMuFL origin at (x, y), sized by staff space s */
const Glyph: React.FC<{ name: GlyphName; x: number; y: number; s: number; color?: string; scale?: number }> = ({ name, x, y, s, color = INK, scale = 1 }) => {
  const k = (s / 250) * scale;
  return <path d={GLYPH[name].d} transform={`translate(${x} ${y}) scale(${k} ${-k})`} fill={color} />;
};

/** hand-ruled line: the same gentle wander for all five nibs of a rastrum (seeded per system) */
function ruledPath(x0: number, x1: number, y: number, seed: number, nib: number) {
  const pts: string[] = [];
  const n = Math.max(2, Math.ceil((x1 - x0) / 18));
  for (let i = 0; i <= n; i++) {
    const x = x0 + ((x1 - x0) * i) / n;
    const u = (x - x0) / 1000;
    const dy = 1.1 * Math.sin(u * 7.1 + seed * 1.7) + 0.55 * Math.sin(u * 23.0 + seed * 3.1) + 0.18 * Math.sin(u * 61 + nib * 0.9 + seed);
    pts.push(`${i ? "L" : "M"}${x.toFixed(1)} ${(y + dy).toFixed(2)}`);
  }
  return pts.join("");
}

/** pen-drawn dash for a path with pathLength=1: [a, b] */
const dash = (a: number, b: number) => (b - a <= 1e-4 ? { strokeDasharray: "0 2", strokeDashoffset: 0 } : { strokeDasharray: `${b - a} 3`, strokeDashoffset: -a });

/** piecewise-linear pen position along a phrase */
function trackX(track: { x: number; f: number }[], frame: number) {
  if (frame <= track[0].f) return track[0].x;
  for (let i = 0; i + 1 < track.length; i++) {
    const a = track[i], b = track[i + 1];
    if (frame < b.f) return lerp(a.x, b.x, EASE.travel(clamp01((frame - a.f) / (b.f - a.f))));
  }
  return track[track.length - 1].x;
}

// ------------------------------------------------------------------ camera

/** end framing: the mark + tagline read as one centred group; returns the mark's centre x on screen */
function endMarkCx(page: Page) {
  const e = page.end;
  const markW = page.mark.w * e.scale;
  const tagW = Math.max(...e.tagLines.map((l) => measure(l, e.tagRole)));
  const groupW = Math.max(markW, tagW);
  return e.cx - groupW / 2 + markW / 2;
}

/**
 * One continuous move, uniform scale + translate only (so the logo is never distorted):
 *  open  close on the first staff as the rastrum rules it, easing back to the whole page by the first notes
 *  write the page breathes in by 2.5% while the music is written
 *  coda  after the staves lift, it settles on the mark (end framing)
 */
export function cameraAt(page: Page, frame: number) {
  const { W, H, s } = page;
  const A = page.systems[0];
  const Pc = { x: W / 2, y: H / 2 };
  const OPEN = page.W < page.H ? 1.9 : 1.6;
  // close on the clef, where the pen starts: the lines run out of frame to the right
  const fOpen = { x: A.x0 + 3.2 * s, y: A.top + 2 * s };
  const sOpen = { x: W * (page.W < page.H ? 0.34 : 0.3), y: H * 0.47 };
  const openEnd = 58;
  const writeSc = (f: number) => 1 + 0.025 * EASE.pulse(clamp01((f - openEnd) / (T.camera[0] - openEnd)));
  let sc: number, F: { x: number; y: number }, S: { x: number; y: number };
  if (frame < openEnd) {
    const e = EASE.travel(clamp01((frame + 4) / (openEnd + 4)));
    sc = lerp(OPEN, 1, e);
    F = fOpen;
    S = { x: lerp(sOpen.x, fOpen.x, e), y: lerp(sOpen.y, fOpen.y, e) };
  } else if (frame < T.camera[0]) {
    sc = writeSc(frame);
    F = Pc;
    S = Pc;
  } else {
    const e = prog(frame, T.camera[0], T.camera[1], "travel");
    const sc0 = writeSc(T.camera[0]);
    const mc = { x: page.mark.x + page.mark.w / 2, y: page.mark.y + page.mark.h / 2 };
    const mcS = { x: Pc.x + (mc.x - Pc.x) * sc0, y: Pc.y + (mc.y - Pc.y) * sc0 };
    sc = lerp(sc0, page.end.scale, e);
    F = mc;
    S = { x: lerp(mcS.x, endMarkCx(page), e), y: lerp(mcS.y, page.end.cy, e) };
  }
  return `translate(${S.x - F.x * sc} ${S.y - F.y * sc}) scale(${sc})`;
}

// ------------------------------------------------------------------ the film

export interface ScoreProps {
  aspect?: Aspect;
  muted?: boolean;
  /** "cover": the reel cover, a composed still: the whole score written, its last bar the finished PhE mark */
  still?: "cover";
}

export const ScoreFilm: React.FC<ScoreProps> = ({ aspect = "9x16", muted = false, still }) => {
  const live = useCurrentFrame();
  const cover = still === "cover";
  // the cover freezes each layer at its fullest: notation just before the coda, staves before the lift, the mark finished
  const frame = cover ? T.erase[0] - 2 : live;
  const fStaff = cover ? T.lift[0] - 2 : live;
  const fCoda = cover ? T.end - 1 : live;
  const { fps } = useVideoConfig();
  usePheFont();
  const page = useMemo(() => makePage(aspect), [aspect]);
  const { W, H } = page;

  const camT = cover ? `translate(0 ${aspect === "9x16" ? -64 : 0})` : cameraAt(page, frame);

  return (
    <AbsoluteFill style={{ background: C.warm, fontFamily: FONT_STACK }}>
      <Img src={paper} style={{ position: "absolute", left: 0, top: 0, width: Math.max(W, H), height: Math.max(W, H), objectFit: "cover" }} />
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          {/* ink on cotton paper: edges wander a fraction of a pixel (static fibres, not a boil) */}
          <filter id="ink" x="-5%" y="-5%" width="110%" height="110%" filterUnits="objectBoundingBox">
            <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves={2} seed={7} result="n" />
            <feDisplacementMap in="SourceGraphic" in2="n" scale={2.2} xChannelSelector="R" yChannelSelector="G" />
          </filter>
        </defs>
        <g transform={camT}>
          <g filter="url(#ink)">
            {page.systems.map((sy, si) => (
              <SystemInk key={sy.key} page={page} sy={sy} si={si} frame={fStaff} />
            ))}
            <Notation page={page} frame={frame} />
            <Marks page={page} frame={frame} />
          </g>
          <Coda page={page} frame={fCoda} fps={fps} />
        </g>
        <g transform={cover ? `translate(0 ${aspect === "9x16" ? -64 : 0})` : undefined}>
          <Words page={page} frame={frame} />
        </g>
        {cover ? <CoverLine page={page} /> : null}
      </svg>
      {!muted && !cover ? <Html5Audio src={scoreWav} /> : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ staves, clefs, time signature, barlines

const SystemInk: React.FC<{ page: Page; sy: Sys; si: number; frame: number }> = ({ page, sy, si, frame }) => {
  const s = page.s;
  const [r0, r1] = sy.rule;
  // the pen: fast off the mark, eases into the end of the line
  const p = prog(frame, r0, r1 - r0, EASE.pen);
  // lift: everything left of the sweep is gone
  const lift = prog(frame, T.lift[0] + si * 3, T.lift[1], "exit");
  const cutX = lerp(sy.x0, sy.x1, lift);
  const id = `sys-${sy.key}`;
  const clefF = T.clefs[Math.min(si, T.clefs.length - 1)] + (sy.coda ? 10 : 0);
  // the staves are pulled away like threads (left ends run to the right); the glyphs are taken back by the pen
  const out = (d: number) => prog(frame, T.lift[0] + si * 3 + d, 9, "exit");
  const clefP = prog(frame, clefF, 10, "arrive") * (1 - out(0));
  const clefX = sy.x0 + 0.5 * s;
  const gY = yOf(sy, s, 2); // G line
  const tsX = clefX + (664 / 250) * s + 0.7 * s;
  const tsP = prog(frame, T.timeSig, 8, "arrive") * (1 - out(3));
  if (lift >= 1) return null;
  return (
    <g>
      <defs>
        <clipPath id={`${id}-clef`}>
          <circle cx={clefX + 1.25 * s} cy={gY} r={clefP * 5.2 * s} />
        </clipPath>
        <clipPath id={`${id}-ts`}>
          <rect x={tsX - s} y={sy.top - s} width={5 * s} height={tsP * 6 * s} />
        </clipPath>
      </defs>
      <g>
        {p > 0.002 && [0, 1, 2, 3, 4].map((l) => (
          <path
            key={l}
            d={ruledPath(sy.x0, sy.x1, sy.top + l * s, si * 2.3 + 1, l)}
            pathLength={1}
            {...dash(lift, p)}
            fill="none"
            stroke={INK}
            strokeWidth={s * (0.085 + 0.008 * Math.sin(l * 2.1 + si))}
            strokeLinecap="round"
          />
        ))}
        {sy.clef && clefP > 0.001 ? (
          <g clipPath={`url(#${id}-clef)`}>
            <Glyph name="gClef" x={clefX} y={gY} s={s} />
          </g>
        ) : null}
        {sy.timeSig && tsP > 0.001 ? (
          <g clipPath={`url(#${id}-ts)`}>
            <Glyph name="timeSig4" x={tsX} y={sy.top + s} s={s} scale={0.5} />
            <Glyph name="timeSig4" x={tsX} y={sy.top + 3 * s} s={s} scale={0.5} />
          </g>
        ) : null}
        {page.barlines
          .filter((b) => b.sys === si)
          .map((b, j) => {
            const bp = prog(frame, b.frame, 5, "arrive");
            // a barline goes when the pulled lines reach it
            const gone = clamp01((cutX - b.x + 1.5 * s) / (3 * s));
            if (bp <= 0 || gone >= 1) return null;
            const y0 = sy.top - 0.04 * s, y1 = sy.top + 4 * s + 0.04 * s;
            const g2 = clamp01((cutX - b.x) / (3 * s));
            return (
              <g key={j}>
                <path d={`M${b.x} ${y0}L${b.x + 0.3} ${y1}`} pathLength={1} {...dash(EASE.exit(gone), bp)} stroke={INK} strokeWidth={0.16 * s} strokeLinecap="butt" fill="none" />
                {b.final && g2 < 1 ? (
                  <path d={`M${b.x + 0.55 * s} ${y0}L${b.x + 0.55 * s + 0.3} ${y1}`} pathLength={1} {...dash(EASE.exit(g2), prog(frame, b.frame + 3, 5, "arrive"))} stroke={INK} strokeWidth={0.5 * s} strokeLinecap="butt" fill="none" />
                ) : null}
              </g>
            );
          })}
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ notes, stems, beams, slurs

const HEAD_SCALE = (0.95 * 250) / 328; // Petaluma noteheadBlack -> 0.95 s tall

const Head: React.FC<{ x: number; y: number; s: number; color: string; k?: number; sx?: number; sy?: number }> = ({ x, y, s, color, k = 1, sx = 1, sy = 1 }) => {
  const g = (s / 250) * HEAD_SCALE * k;
  return <path d={GLYPH.noteheadBlack.d} transform={`translate(${x} ${y}) scale(${g * sx} ${-g * sy}) translate(-167 0)`} fill={color} />;
};

const Notation: React.FC<{ page: Page; frame: number }> = ({ page, frame }) => {
  const s = page.s;
  const er = prog(frame, T.erase[0], T.erase[1], "exit"); // stems, beams, slurs lift back into the heads
  const hops = useMemo(() => hopSchedule(page), [page]);
  const hopOf = new Map(hops.map((h) => [h.g.i, h]));
  return (
    <g>
      {/* slurs: the pen follows the phrase */}
      {page.slurs.map((sl, i) => {
        if (frame < sl.from) return null;
        const px = trackX(sl.track, frame);
        const p = clamp01((px - sl.x0 + 0.6 * s) / (sl.x1 - sl.x0)) * (frame >= sl.to ? 1 : 1);
        const done = frame >= sl.to ? 1 : p;
        const a = er; // erase from the start of the phrase
        const id = `slur-${i}`;
        if (done - a <= 0.002) return null;
        return (
          <g key={id}>
            <defs>
              <mask id={id} maskUnits="userSpaceOnUse" x={0} y={0} width={page.W} height={page.H * 2}>
                <path d={sl.c} pathLength={1} {...dash(a, done)} stroke="#fff" strokeWidth={1.4 * s} fill="none" strokeLinecap="butt" />
              </mask>
            </defs>
            <path d={sl.d} fill={INK} mask={`url(#${id})`} />
          </g>
        );
      })}
      {/* beams */}
      {page.beams.map((b, i) => {
        const p = prog(frame, b.frame + 1, 5, "arrive");
        if (p <= 0 || er >= 1) return null;
        const th = 0.5 * s * (b.up ? 1 : -1);
        const x1 = lerp(b.x0, b.x1, p * (1 - er));
        const y1 = lerp(b.y0, b.y1, p * (1 - er));
        const xa = b.x0 + (b.x1 - b.x0) * 0;
        const spark = page.notes[b.a].n.spark || page.notes[b.b].n.spark;
        return <path key={i} d={`M${xa} ${b.y0}L${x1} ${y1}L${x1} ${y1 + th}L${xa} ${b.y0 + th}Z`} fill={spark ? SPARK : INK} />;
      })}
      {/* stems + heads */}
      {page.notes.map((g) => {
        const f = g.frame;
        if (frame < f) return null;
        const col = g.n.spark ? SPARK : INK;
        // pen touch: the head blooms in two frames with a hair of spread, then settles
        const t = frame - f;
        const bloom = t < 1 ? 0.72 : t < 2 ? 1.06 : t < 4 ? 1.015 : 1;
        const stemP = prog(frame, f + 1, 4, "arrive") * (1 - er);
        const stemStart = g.up ? g.y - 0.12 * s : g.y + 0.12 * s;
        const h = hopOf.get(g.i);
        let head: React.ReactNode;
        if (g.n.spark) {
          head = frame < T.run.depart ? <Head x={g.x} y={g.y} s={s} color={col} k={bloom} /> : null; // the Coda takes it from here
        } else if (h && frame >= h.f0) {
          head = null; // in flight: drawn by Coda
        } else {
          head = <Head x={g.x} y={g.y} s={s} color={col} k={bloom} />;
        }
        return (
          <g key={g.i}>
            {stemP > 0.01 ? (
              <path d={`M${g.sx} ${stemStart}L${g.sx} ${g.tip}`} pathLength={1} {...dash(0, stemP)} stroke={col} strokeWidth={0.12 * s} strokeLinecap="round" fill="none" />
            ) : null}
            {head}
          </g>
        );
      })}
    </g>
  );
};

/** dynamics, tempo, hairpin: the composer's small marks */
const Marks: React.FC<{ page: Page; frame: number }> = ({ page, frame }) => {
  const s = page.s;
  const er = prog(frame, T.erase[0] - 6, T.erase[1], "exit");
  if (er >= 1) return null;
  const dynP = prog(frame, T.timeSig + 6, 8, "arrive") * (1 - er);
  const hp = page.hairpin;
  const hpP = hp ? clamp01((frame - hp.f0) / (hp.f1 - hp.f0)) : 0;
  const hpE = hp && SHOW_HAIRPIN ? EASE.travel(hpP) * (1 - er) : 0;
  const tp = prog(frame, T.tempo, 10, "arrive") * (1 - er);
  const tx = page.tempo.x, ty = page.tempo.baseline;
  return (
    <g>
      <defs>
        <clipPath id="dyn-clip">
          <rect x={page.dyn.x - 0.4 * s} y={page.dyn.y - 2 * s} width={dynP * 3.2 * s} height={3 * s} />
        </clipPath>
        <clipPath id="tempo-clip">
          <rect x={tx - 0.5 * s} y={ty - 3 * s} width={tp * 6 * s} height={4 * s} />
        </clipPath>
      </defs>
      {hp && hpE > 0 ? (
        <g stroke={INK} strokeWidth={0.13 * s} strokeLinecap="round" fill="none">
          <path d={`M${hp.x0} ${hp.y}L${lerp(hp.x0, hp.x1, hpE)} ${hp.y - 0.45 * s * hpE}`} />
          <path d={`M${hp.x0} ${hp.y}L${lerp(hp.x0, hp.x1, hpE)} ${hp.y + 0.45 * s * hpE}`} />
        </g>
      ) : null}
      {tp > 0 ? (
        <g clipPath="url(#tempo-clip)">
          {/* quarter = 120 */}
          <Head x={tx + 0.45 * s} y={ty - 0.25 * s} s={s * 0.62} color={INK} />
          <path d={`M${tx + 0.45 * s + 0.29 * s} ${ty - 0.3 * s}L${tx + 0.45 * s + 0.29 * s} ${ty - 1.75 * s}`} stroke={INK} strokeWidth={0.09 * s} strokeLinecap="round" />
          <text x={tx + 1.25 * s} y={ty} fill={INK} fontFamily={FONT_STACK} fontWeight={500} fontSize={0.82 * s} letterSpacing="0.02em">
            = 120
          </text>
        </g>
      ) : null}
    </g>
  );
};

// ------------------------------------------------------------------ coda: the mark, the condense, the spark

const Coda: React.FC<{ page: Page; frame: number; fps: number }> = ({ page, frame, fps }) => {
  const s = page.s;
  const m = page.mark;
  const place: LogoPlace = useMemo(() => {
    const vb: [number, number, number, number] = [0, 0, GEOMETRY.width, GEOMETRY.height];
    const D = Object.fromEntries(GEOMETRY.dots.map((d) => [d.id, d]));
    return {
      layout: "mark", x: m.x, y: m.y, k: m.k, vb, w: m.w, h: m.h, clear: 51 * m.k,
      px: (ux: number, uy: number) => ({ x: m.x + ux * m.k, y: m.y + uy * m.k }),
      dot: (id) => ({ x: m.x + D[id].x * m.k, y: m.y + D[id].y * m.k, r: D[id].r * m.k }),
      edges: { left: 0, right: 0, top: 0, bottom: 0 },
    };
  }, [m]);
  const hops = useMemo(() => hopSchedule(page), [page]);
  const R = GEOMETRY.rd * m.k;

  // the pen writes the mark: the brand's stroke order, at the sting's pace
  const t = (frame - T.markDraw) / fps;
  const pose = restPose();
  const ST: Record<string, [number, number]> = { P: [0.0, 0.5], "h-stem": [0.2, 0.46], "h-arch": [0.38, 0.68], "E-top": [0.46, 0.7], "E-bowl": [0.52, 0.9] };
  for (const [id, [a, b]] of Object.entries(ST)) pose.strokes[id as keyof typeof pose.strokes] = [0, EASE.pen(clamp01((t - a) / (b - a)))];

  // the dots: ink pools that grow as the notes land in them, then the spark lights them
  const ids = ["P", "h", "E"] as const;
  const dotNodes: React.ReactNode[] = [];
  const flights: React.ReactNode[] = [];
  ids.forEach((id) => {
    const mine = hops.filter((h) => h.g.dot === id);
    const landed = mine.filter((h) => frame >= h.f1);
    const d = place.dot(id);
    const lit = frame >= T.run[id];
    if (!landed.length && !lit) return;
    const last = landed.length ? landed[landed.length - 1].f1 : T.run[id];
    const r = R * Math.sqrt(Math.max(landed.length, lit ? mine.length : 0) / Math.max(1, mine.length));
    const touch = lit ? T.run[id] : last;
    const q = 0.32 * contactSquash(frame, touch, 3) + 0.3 * settle(frame, touch + 3, fps);
    const sq = squash(q);
    dotNodes.push(
      <g key={id} transform={`translate(${d.x} ${d.y + r}) scale(${sq.sx} ${sq.sy})`}>
        <circle cx={0} cy={-r} r={r} fill={lit ? SPARK : INK} />
      </g>,
    );
  });
  // notes in flight
  hops.forEach((h) => {
    if (frame < h.f0 || frame >= h.f1) return;
    const d = place.dot(h.g.dot);
    const apex = 40 + 0.06 * Math.abs(d.y - h.g.y);
    const pos = hopPx(frame, h.f0, h.f1, h.g.x, h.g.y, d.x, d.y, apex, fps);
    const u = (frame - h.f0) / (h.f1 - h.f0);
    const k = lerp(1, (2 * R) / (0.95 * s), u * u);
    flights.push(
      <g key={h.g.i} filter="url(#ink)">
        <Head x={pos.x} y={pos.y} s={s} color={INK} k={k} sx={pos.sx} sy={pos.sy} />
      </g>,
    );
  });
  // the spark: from its note, hop to P, h, E
  const sp = page.notes.find((g) => g.n.spark)!;
  let spark: React.ReactNode = null;
  const legs: [number, number, { x: number; y: number }, { x: number; y: number }][] = [
    [T.run.depart, T.run.P, { x: sp.x, y: sp.y }, place.dot("P")],
    [T.run.P, T.run.h, place.dot("P"), place.dot("h")],
    [T.run.h, T.run.E, place.dot("h"), place.dot("E")],
  ];
  for (const [f0, f1, a, b] of legs) {
    if (frame >= f0 && frame < f1) {
      const first = f0 === T.run.depart;
      const apex = first ? 70 : 60 * m.k;
      const pos = hopPx(frame, f0, f1, a.x, a.y, b.x, b.y, apex, fps);
      const u = (frame - f0) / (f1 - f0);
      if (first) {
        const k = lerp(1, (2 * R) / (0.95 * s), EASE.travel(clamp01(u * 1.6)));
        spark = <Head x={pos.x} y={pos.y} s={s} color={SPARK} k={k} sx={pos.sx} sy={pos.sy} />;
      } else {
        spark = (
          <g transform={`translate(${pos.x} ${pos.y + R}) scale(${pos.sx} ${pos.sy})`}>
            <circle cx={0} cy={-R} r={R} fill={SPARK} />
          </g>
        );
      }
    }
  }
  const strokesShown = frame >= T.markDraw;
  return (
    <g>
      {strokesShown ? <PheLogo place={place} pose={pose} hideDots={["P", "h", "E"]} /> : null}
      {dotNodes}
      {flights}
      {spark}
    </g>
  );
};

// ------------------------------------------------------------------ words

const Words: React.FC<{ page: Page; frame: number }> = ({ page, frame }) => {
  usePheFont();
  const L = page.labels;
  const exit = { start: T.erase[0] - 8, dur: 12 };
  const e = page.end;
  const k = page.mark.k * e.scale;
  const left = endMarkCx(page) - (page.mark.w * e.scale) / 2 + 0.75 * k; // the P stem's outer edge
  const markBottom = e.cy + (page.mark.h * e.scale) / 2;
  const tagBaseline = Math.round((markBottom + 51 * k * 1.25 + TYPE[e.tagRole].size * 0.7) / 8) * 8;
  const tag = layoutText(e.tagLines, e.tagRole, left - 2, tagBaseline);
  const url = "purplehatevents.in";
  return (
    <g>
      <Label text="For people + places" x={L.left.x} baseline={L.left.baseline} frame={frame} color={LABEL_INK} reveal={{ start: T.labels, dur: 14 }} exit={exit} />
      <Label text="PurpleHat Events" x={L.right.x} baseline={L.right.baseline} frame={frame} color={LABEL_INK} anchor="end" reveal={{ start: T.labels + 4, dur: 14 }} exit={exit} />
      {frame >= T.tagline ? <TextBlock layout={tag} frame={frame} color={INK} reveal={{ start: T.tagline, stagger: 4, dur: 14, by: "line" }} /> : null}
      {frame >= T.url ? <Label text={url} x={left} baseline={e.urlBaseline} frame={frame} color={LABEL_INK} reveal={{ start: T.url, dur: 14 }} /> : null}
    </g>
  );
};

/** the cover's one line of type, under the coda */
const CoverLine: React.FC<{ page: Page }> = ({ page }) => {
  usePheFont();
  const coda = page.systems[page.systems.length - 1];
  const lay = layoutText(["We compose experiences."], "h3", page.labels.left.x, Math.min(page.H - 420 - 24, coda.top - 64 + 4 * page.s + 150));
  return <TextBlock layout={lay} frame={1} color={INK} />;
};
