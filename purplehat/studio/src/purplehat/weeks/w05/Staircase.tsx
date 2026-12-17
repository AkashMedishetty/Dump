/**
 * PheWeek-05 · Dot Study 01 · "Staircase", in the Score medium (mediums/score: its paper, its Petaluma glyphs,
 * its staff geometry and the coda staff that the PhE mark is written into).
 *
 *  1. A rastrum rules the page. A blue dot falls into frame and hits the first step (D4) on the downbeat; the
 *     contact writes the note. It climbs a D major scale, one step a beat, writing each note as it lands.
 *  2. Two violet dots follow, a beat apart: each contact is a note (a canon at the octave). The carriage return
 *     from the end of system 1 to the start of system 2 is three long hops on three beats.
 *  3. The staircase climbs out of the staff on ledger lines to D6 (forte). Meanwhile the pen writes the PhE mark
 *     into the coda staff below.
 *  4. From the top step the dots fall down the page into the mark's dots, P, h, E, on IV - V - I, each lighting
 *     blue on contact. The page is taken back; "We compose experiences."
 *
 * Ink on Warm White paper. The mark is drawn by PheLogo from the master geometry (uniform scale + translate only);
 * its dots are the film's dots, drawn as the master circles at the master centres.
 */
import React, { useMemo } from "react";
import { AbsoluteFill, Html5Audio, Img, useCurrentFrame } from "remotion";
import { C, FONT_STACK, TYPE } from "../../../phe/tokens";
import { PheLogo, GEOMETRY, type LogoPlace, restPose } from "../../../phe/Logo";
import { Label, TextBlock, layoutText, measure, usePheFont } from "../../../phe/Type";
import { EASE, clamp01, lerp, prog } from "../../../phe/motion";
import { GLYPH, type GlyphName } from "../../mediums/score/glyphs";
import { yOf } from "../../mediums/score/layout";
import paper from "../../mediums/score/paper.jpg";
import { GLYPH5, type Glyph5Name } from "./glyphs";
import { makePage, dotAt, HEAD_W, W, H, type Page } from "./layout";
import { T, TOP, beatF, contactBeat, DOTS } from "./timeline";
import scoreWav from "./score.wav";

const INK = C.violet;
const SPARK = C.blue;
const LABEL_INK = C.ink;

// ------------------------------------------------------------------ helpers

const Glyph: React.FC<{ name: GlyphName | Glyph5Name; x: number; y: number; s: number; color?: string; scale?: number }> = ({ name, x, y, s, color = INK, scale = 1 }) => {
  const k = (s / 250) * scale;
  const d = name in GLYPH5 ? GLYPH5[name as Glyph5Name].d : GLYPH[name as GlyphName].d;
  return <path d={d} transform={`translate(${x} ${y}) scale(${k} ${-k})`} fill={color} />;
};

/** hand-ruled line: one wander shared by the rastrum's five nibs (seeded per system) */
function ruledPath(x0: number, x1: number, y: number, seed: number, nib: number) {
  const pts: string[] = [];
  const n = Math.max(2, Math.ceil((x1 - x0) / 18));
  for (let i = 0; i <= n; i++) {
    const x = x0 + ((x1 - x0) * i) / n;
    const u = (x - x0) / 1000;
    const dy = 1.0 * Math.sin(u * 6.3 + seed * 1.7) + 0.5 * Math.sin(u * 21.0 + seed * 3.1) + 0.16 * Math.sin(u * 61 + nib * 0.9 + seed);
    pts.push(`${i ? "L" : "M"}${x.toFixed(1)} ${(y + dy).toFixed(2)}`);
  }
  return pts.join("");
}
const dash = (a: number, b: number) => (b - a <= 1e-4 ? { strokeDasharray: "0 2", strokeDashoffset: 0 } : { strokeDasharray: `${b - a} 3`, strokeDashoffset: -a });

const HEAD_SCALE = (0.95 * 250) / 328;
const Head: React.FC<{ x: number; y: number; s: number; color?: string; k?: number; half?: boolean }> = ({ x, y, s, color = INK, k = 1, half }) => {
  const g = (s / 250) * HEAD_SCALE * k;
  const d = half ? GLYPH5.noteheadHalf.d : GLYPH.noteheadBlack.d;
  return <path d={d} transform={`translate(${x} ${y}) scale(${g} ${-g}) translate(-167 0)`} fill={color} />;
};

/** where the page is cut away during the lift (x in page px, per system) */
const liftCut = (sy: { x0: number; x1: number }, si: number, frame: number) => lerp(sy.x0 - 20, sy.x1 + 20, prog(frame, T.lift[0] + si * 3, T.lift[1], "exit"));

// ------------------------------------------------------------------ camera

function endMarkCx(page: Page) {
  const e = page.end;
  const markW = page.mark.w * e.scale;
  const tagW = Math.max(...e.tagLines.map((l) => measure(l, "h2")));
  const groupW = Math.max(markW, tagW);
  return W / 2 - groupW / 2 + markW / 2;
}

/** uniform scale + translate only. Open close on the first step, ease back to the page, settle on the mark. */
function cameraAt(page: Page, frame: number) {
  const n0 = page.notes[0];
  const Pc = { x: W / 2, y: H / 2 };
  const OPEN = 1.85;
  const fOpen = { x: n0.x - 1.6 * page.s, y: n0.y - 1.6 * page.s };
  const sOpen = { x: W * 0.5, y: H * 0.56 };
  const openEnd = beatF(4);
  const midSc = (f: number) => 1 + 0.02 * EASE.pulse(clamp01((f - openEnd) / (T.camera[0] - openEnd)));
  let sc: number, F: { x: number; y: number }, S: { x: number; y: number };
  if (frame < openEnd) {
    const e = EASE.travel(clamp01((frame - beatF(1) + 4) / (openEnd - beatF(1) + 4)));
    sc = lerp(OPEN, 1, e);
    F = { x: lerp(fOpen.x, Pc.x, e), y: lerp(fOpen.y, Pc.y, e) };
    S = { x: lerp(sOpen.x, Pc.x, e), y: lerp(sOpen.y, Pc.y, e) };
  } else if (frame < T.camera[0]) {
    sc = midSc(frame);
    F = Pc;
    S = Pc;
  } else {
    const e = prog(frame, T.camera[0], T.camera[1], "travel");
    const sc0 = midSc(T.camera[0]);
    const mc = { x: page.mark.x + page.mark.w / 2, y: page.mark.y + page.mark.h / 2 };
    const mcS = { x: Pc.x + (mc.x - Pc.x) * sc0, y: Pc.y + (mc.y - Pc.y) * sc0 };
    sc = lerp(sc0, page.end.scale, e);
    F = mc;
    S = { x: lerp(mcS.x, endMarkCx(page), e), y: lerp(mcS.y, page.end.cy, e) };
  }
  return { t: `translate(${S.x - F.x * sc} ${S.y - F.y * sc}) scale(${sc})`, sc };
}

// ------------------------------------------------------------------ the film

export interface StaircaseProps {
  muted?: boolean;
  still?: "cover";
}

/** the cover: the finished page just before it is taken back (the staircase written, the mark complete) */
export const COVER_FRAME = T.lift[0] - 4;

export const Staircase: React.FC<StaircaseProps> = ({ muted = false, still }) => {
  const live = useCurrentFrame();
  const cover = still === "cover";
  const frame = cover ? COVER_FRAME : live;
  usePheFont();
  const page = useMemo(() => makePage(), []);
  const cam = cover ? { t: "translate(0 0)", sc: 1 } : cameraAt(page, frame);
  return (
    <AbsoluteFill style={{ background: C.warm, fontFamily: FONT_STACK }}>
      <Img src={paper} style={{ position: "absolute", left: 0, top: 0, width: H, height: H, objectFit: "cover" }} />
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          {/* ink on cotton paper: edges wander a fraction of a pixel (static fibres, not a boil) */}
          <filter id="ink5" x="-5%" y="-5%" width="110%" height="110%" filterUnits="objectBoundingBox">
            <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves={2} seed={11} result="n" />
            <feDisplacementMap in="SourceGraphic" in2="n" scale={2.2} xChannelSelector="R" yChannelSelector="G" />
          </filter>
        </defs>
        <g transform={cam.t}>
          <g filter="url(#ink5)">
            {page.systems.map((sy, si) => (
              <SystemInk key={sy.key} page={page} si={si} frame={frame} />
            ))}
            <Notes page={page} frame={frame} />
            <Marks page={page} frame={frame} />
          </g>
          <TitleBlock page={page} frame={frame} />
          <Mark page={page} frame={frame} />
          <Dots page={page} frame={cover ? T.end - 1 : frame} />
        </g>
        {!cover ? <EndWords page={page} frame={frame} /> : null}
      </svg>
      {!muted && !cover ? <Html5Audio src={scoreWav} /> : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ staves, clefs, key, time, barlines, ledgers

const SystemInk: React.FC<{ page: Page; si: number; frame: number }> = ({ page, si, frame }) => {
  const s = page.s;
  const sy = page.systems[si];
  const [r0, r1] = sy.rule;
  const p = prog(frame, r0, r1 - r0, EASE.pen);
  const lift = prog(frame, T.lift[0] + si * 3, T.lift[1], "exit");
  if (lift >= 1) return null;
  const cut = liftCut(sy, si, frame);
  const hd = page.head[si];
  const id = `w5-${sy.key}`;
  const gone = (x: number) => clamp01((cut - x) / (2 * s));
  const clefP = prog(frame, T.clefs[si], 9, "arrive") * (1 - gone(hd.clefX + s));
  const gY = yOf(sy, s, 2);
  const keyP = sy.coda ? 0 : prog(frame, T.keys[si], 7, "arrive") * (1 - gone(hd.keyX + s));
  const tsP = sy.timeSig ? prog(frame, T.timeSig, 7, "arrive") * (1 - gone(hd.tsX + s)) : 0;
  const sharpK = 0.86;
  return (
    <g>
      <defs>
        <clipPath id={`${id}-clef`}>
          <circle cx={hd.clefX + 1.25 * s} cy={gY} r={clefP * 5.2 * s} />
        </clipPath>
        <clipPath id={`${id}-key`}>
          <circle cx={hd.keyX + 1.2 * s} cy={sy.top + 1.5 * s} r={keyP * 3.4 * s} />
        </clipPath>
        <clipPath id={`${id}-ts`}>
          <circle cx={hd.tsX + 0.65 * s} cy={sy.top + 2 * s} r={tsP * 2.6 * s} />
        </clipPath>
      </defs>
      {p > 0.002 &&
        [0, 1, 2, 3, 4].map((l) => (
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
      {clefP > 0.001 ? (
        <g clipPath={`url(#${id}-clef)`}>
          <Glyph name="gClef" x={hd.clefX} y={gY} s={s} />
        </g>
      ) : null}
      {keyP > 0.001 ? (
        <g clipPath={`url(#${id}-key)`}>
          {/* D major: F# (top line), C# (third space) */}
          <Glyph name="accidentalSharp" x={hd.keyX} y={yOf(sy, s, 8)} s={s} scale={sharpK} />
          <Glyph name="accidentalSharp" x={hd.keyX + (412 / 250) * sharpK * s - 0.1 * s} y={yOf(sy, s, 5)} s={s} scale={sharpK} />
        </g>
      ) : null}
      {tsP > 0.001 ? (
        <g clipPath={`url(#${id}-ts)`}>
          <Glyph name="timeSig4" x={hd.tsX} y={sy.top + s} s={s} scale={0.5} />
          <Glyph name="timeSig4" x={hd.tsX} y={sy.top + 3 * s} s={s} scale={0.5} />
        </g>
      ) : null}
      {page.barlines
        .filter((b) => b.sys === si)
        .map((b, j) => {
          const bp = prog(frame, b.frame, 5, "arrive");
          const g = gone(b.x);
          if (bp <= 0 || g >= 1) return null;
          const y0 = sy.top - 0.04 * s, y1 = sy.top + 4 * s + 0.04 * s;
          return (
            <g key={j}>
              <path d={`M${b.x} ${y0}L${b.x + 0.3} ${y1}`} pathLength={1} {...dash(EASE.exit(g), bp)} stroke={INK} strokeWidth={0.16 * s} fill="none" />
              {b.final ? (
                <path d={`M${b.x + 0.55 * s} ${y0}L${b.x + 0.55 * s + 0.3} ${y1}`} pathLength={1} {...dash(EASE.exit(g), prog(frame, b.frame + 3, 5, "arrive"))} stroke={INK} strokeWidth={0.5 * s} fill="none" />
              ) : null}
            </g>
          );
        })}
    </g>
  );
};

// ------------------------------------------------------------------ the staircase: notes written by the blue dot

const Notes: React.FC<{ page: Page; frame: number }> = ({ page, frame }) => {
  const s = page.s;
  return (
    <g>
      {page.notes.map((g) => {
        const f = g.frame;
        if (frame < f) return null;
        const sy = page.systems[g.sys];
        const cut = liftCut(sy, g.sys, frame);
        const out = clamp01((cut - g.x + 0.6 * s) / (1.2 * s));
        if (out >= 1) return null;
        // the pen touch: the head blooms in two frames, then settles; a follower's contact presses it
        const t = frame - f;
        let k = t < 1 ? 0.7 : t < 2 ? 1.07 : t < 4 ? 1.015 : 1;
        for (const i of [1, 2]) {
          const dt = frame - beatF(contactBeat(i, g.n.k));
          if (dt >= 0 && dt < 3) k *= 1 - 0.05 * Math.sin((Math.PI * (dt + 0.5)) / 3);
        }
        k *= 1 - EASE.exit(out);
        const ledP = prog(frame, f - 1, 4, "arrive");
        const lw = HEAD_W + 0.36 * s;
        return (
          <g key={g.n.k}>
            {g.ledgers.map((ly, j) => (
              <path key={j} d={`M${g.x - lw / 2} ${ly}L${g.x + lw / 2} ${ly + 0.4}`} pathLength={1} {...dash(EASE.exit(out), ledP)} stroke={INK} strokeWidth={0.13 * s} strokeLinecap="round" fill="none" />
            ))}
            {k > 0.02 ? <Head x={g.x} y={g.y} s={s} k={k} half={g.n.k === TOP} /> : null}
          </g>
        );
      })}
    </g>
  );
};

/** the tempo mark */
const Marks: React.FC<{ page: Page; frame: number }> = ({ page, frame }) => {
  const s = page.s;
  const er = prog(frame, T.lift[0] - 4, 10, "exit");
  if (er >= 1) return null;
  const tp = prog(frame, T.title + 6, 10, "arrive") * (1 - er);
  const tx = page.tempo.x, ty = page.tempo.baseline;
  return (
    <g>
      <defs>
        <clipPath id="w5-tempo">
          <rect x={tx - 0.5 * s} y={ty - 3 * s} width={tp * 6 * s} height={4 * s} />
        </clipPath>
      </defs>
      {tp > 0 ? (
        <g clipPath="url(#w5-tempo)">
          <Head x={tx + 0.45 * s} y={ty - 0.25 * s} s={s * 0.62} />
          <path d={`M${tx + 0.45 * s + 0.29 * s} ${ty - 0.3 * s}L${tx + 0.45 * s + 0.29 * s} ${ty - 1.75 * s}`} stroke={INK} strokeWidth={0.09 * s} strokeLinecap="round" />
          <text x={tx + 1.25 * s} y={ty} fill={INK} fontFamily={FONT_STACK} fontWeight={500} fontSize={0.82 * s} letterSpacing="0.02em">
            = 90
          </text>
        </g>
      ) : null}
    </g>
  );
};

// ------------------------------------------------------------------ title (on the page, like a score's head)

const TitleBlock: React.FC<{ page: Page; frame: number }> = ({ page, frame }) => {
  usePheFont();
  const exit = { start: T.lift[0] - 6, dur: 12, stagger: 3 };
  const lab = "DOT STUDY 01";
  const lw = measure(lab, TYPE.label) - TYPE.label.tracking * TYPE.label.size;
  const tw = measure("Staircase", "h1") - TYPE.h1.tracking * TYPE.h1.size;
  const title = layoutText(["Staircase"], "h1", W / 2 - tw / 2, 384);
  return (
    <g>
      <Label text={lab} x={W / 2 - lw / 2} baseline={280} frame={frame} color={LABEL_INK} reveal={{ start: T.title, dur: 14 }} exit={exit} />
      <TextBlock layout={title} frame={frame} color={INK} reveal={{ start: T.title + 4, dur: 16 }} exit={{ ...exit, start: exit.start + 2 }} />
      <Label text="PurpleHat Events" x={W - 90} baseline={page.tempo.baseline} anchor="end" frame={frame} color={LABEL_INK} reveal={{ start: T.title + 10, dur: 14 }} exit={exit} />
    </g>
  );
};

// ------------------------------------------------------------------ the mark, written into the coda staff

const Mark: React.FC<{ page: Page; frame: number }> = ({ page, frame }) => {
  const m = page.mark;
  const place: LogoPlace = useMemo(() => {
    const D = Object.fromEntries(GEOMETRY.dots.map((d) => [d.id, d]));
    return {
      layout: "mark", x: m.x, y: m.y, k: m.k, vb: [0, 0, GEOMETRY.width, GEOMETRY.height], w: m.w, h: m.h, clear: 51 * m.k,
      px: (ux: number, uy: number) => ({ x: m.x + ux * m.k, y: m.y + uy * m.k }),
      dot: (id) => ({ x: m.x + D[id].x * m.k, y: m.y + D[id].y * m.k, r: D[id].r * m.k }),
      edges: { left: 0, right: 0, top: 0, bottom: 0 },
    };
  }, [m]);
  if (frame < T.markDraw) return null;
  // the brand's stroke order, written by the pen over ~1.6 s
  const t = (frame - T.markDraw) / 30;
  const pose = restPose();
  const ST: Record<string, [number, number]> = { P: [0.0, 0.62], "h-stem": [0.42, 0.78], "h-arch": [0.7, 1.08], "E-top": [0.9, 1.18], "E-bowl": [1.08, 1.6] };
  for (const [id, [a, b]] of Object.entries(ST)) pose.strokes[id as keyof typeof pose.strokes] = [0, EASE.pen(clamp01((t - a) / (b - a)))];
  return <PheLogo place={place} pose={pose} hideDots={["P", "h", "E"]} />;
};

// ------------------------------------------------------------------ the three dots

const Dots: React.FC<{ page: Page; frame: number }> = ({ page, frame }) => {
  const R = page.R;
  // draw back to front so the blue dot leads on top
  return (
    <g>
      {[...DOTS].reverse().map((i) => {
        const d = dotAt(page, i, frame);
        if (!d) return null;
        return (
          <g key={i} transform={`translate(${d.x} ${d.y}) scale(${d.sx} ${d.sy})`}>
            <circle cx={0} cy={-R} r={R} fill={d.lit ? SPARK : INK} />
          </g>
        );
      })}
    </g>
  );
};

// ------------------------------------------------------------------ end words (screen space)

const EndWords: React.FC<{ page: Page; frame: number }> = ({ page, frame }) => {
  usePheFont();
  if (frame < T.tagline) return null;
  const e = page.end;
  const k = page.mark.k * e.scale;
  const left = endMarkCx(page) - (page.mark.w * e.scale) / 2 + 0.75 * k;
  const markBottom = e.cy + (page.mark.h * e.scale) / 2;
  const tagBaseline = Math.round((markBottom + 51 * k * 1.25 + TYPE.h2.size * 0.7) / 8) * 8;
  const tag = layoutText(e.tagLines, "h2", left - 2, tagBaseline);
  return (
    <g>
      <TextBlock layout={tag} frame={frame} color={INK} reveal={{ start: T.tagline, stagger: 4, dur: 14, by: "line" }} />
      {frame >= T.url ? <Label text="purplehatevents.in" x={left} baseline={H - 420 - 56} frame={frame} color={LABEL_INK} reveal={{ start: T.url, dur: 14 }} /> : null}
    </g>
  );
};
