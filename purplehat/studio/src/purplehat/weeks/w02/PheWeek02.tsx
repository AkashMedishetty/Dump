/**
 * PheWeek-02 — "Conferences & PCO" (PhE 2027 Instagram calendar, week 2 · Anatomy · Fig. 01 / 07).
 * Medium: hairline isometric machine (kernel and line hierarchy from mediums/isometric).
 *
 * The question's full stop is the delegate. It falls out of the sentence into a machine with two inputs (the
 * content line: abstracts -> review -> programme; the people line: arrival -> badge -> gate) that meet in the
 * plenary hall. Five numbered callouts read the figure; the machine folds away and the delegate hops into the
 * PhE mark: "We compose experiences."
 *
 * Sound is muxed after render (score.py -> ffmpeg), so the composition itself is silent.
 */
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { EASE, prog, clamp01 } from "../../../phe/motion";
import { Label, TextBlock, layoutText, wrap, usePheFont } from "../../../phe/Type";
import { Dot } from "../../../phe/Dot";
import { EndCard } from "../../../phe/EndCard";
import { dropLandAt } from "../../../phe/motion";
import { hopPose } from "../../../phe/Dot";
import { dClosed, dOpen, part, type V2 } from "../../mediums/isometric/iso";
import { buildScene, PAD, RG, type Drawable, type Line, type Style } from "./scene";
import { T, DURATION } from "./timeline";

export const W02_FRAMES = DURATION;

const mixHex = (a: string, b: string, t: number) => {
  const p = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const A = p(a), Bc = p(b);
  return "#" + A.map((v, i) => Math.round(v * t + Bc[i] * (1 - t)).toString(16).padStart(2, "0")).join("");
};
const PAPER = C.white;
const INK = C.violet;
const DIM = mixHex(INK, PAPER, 0.48);
const GUIDE = mixHex(INK, PAPER, 0.3);

// the isometric medium's line hierarchy (same weights and dashes as PheMedium-isometric)
const STYLE: Record<Style, { stroke: string; w: number; dash?: string }> = {
  sil: { stroke: INK, w: 2.0 },
  dim: { stroke: DIM, w: 1.3 },
  guide: { stroke: GUIDE, w: 1.2, dash: "14 5 2 5" },
  hi: { stroke: C.blue, w: 2.3 },
  dash: { stroke: DIM, w: 1.4, dash: "6 7" },
  beam: { stroke: DIM, w: 1.2, dash: "3 6" },
  route: { stroke: C.blue, w: 2.0, dash: "7 7" },
};

const LineEl: React.FC<{ l: Line }> = ({ l }) => {
  const [a, b] = l.p ?? [0, 1];
  if (b <= a + 1e-4) return null;
  const st = STYLE[l.st];
  const pts: V2[] = l.closed ? [...l.pts, l.pts[0]] : l.pts;
  const seg = a <= 0 && b >= 1 ? pts : part(pts, a, b);
  if (seg.length < 2) return null;
  const d = l.closed && a <= 0 && b >= 1 ? dClosed(l.pts) : dOpen(seg);
  return <path d={d} fill="none" stroke={st.stroke} strokeWidth={st.w} strokeDasharray={st.dash} strokeLinecap="round" strokeLinejoin="round" />;
};

const DrawableEl: React.FC<{ d: Drawable }> = ({ d }) => (
  <g>
    {d.fill ? <path d={dClosed(d.fill)} fill={PAPER} stroke="none" /> : null}
    {d.lines.map((l, i) => <LineEl key={i} l={l} />)}
    {d.disc ? (
      <g transform={`translate(${d.disc.x} ${d.disc.y + d.disc.r}) scale(${d.disc.sx} ${d.disc.sy})`} opacity={d.disc.o !== undefined && d.disc.o < 1 ? d.disc.o : undefined}>
        {d.disc.ring ? (
          <circle cx={0} cy={-d.disc.r} r={Math.max(0.1, d.disc.r - 0.9)} fill={PAPER} stroke={INK} strokeWidth={1.8} />
        ) : (
          <circle cx={0} cy={-d.disc.r} r={d.disc.r} fill={C.blue} />
        )}
      </g>
    ) : null}
  </g>
);

/* ---------------------------------------------------------------- callouts */

const CALLOUTS = [
  { n: 1, at: T.c1, title: "Programme & abstracts", desc: "Calls for papers, reviews, the agenda: every session in its slot." },
  { n: 2, at: T.c2, title: "Registration & badging", desc: "Every delegate checked in, badged and through the gate without a queue." },
  { n: 3, at: T.c3, title: "Hall, stage & AV", desc: "Sightlines, screens, sound: a room where every seat works." },
  { n: 4, at: T.c4, title: "Speakers & sessions", desc: "Ready room, slides and the walk to the lectern, on cue." },
  { n: 5, at: T.c5, title: "Delegate journey", desc: "Stays, meals and the way in: the conference around the hall." },
];
const CX = 90;
const RULE_Y = 1248;
const NUM_BASE = 1296;
const TITLE_BASE = 1368;
const DESC_BASE = 1424;

const Callout: React.FC<{ frame: number; c: (typeof CALLOUTS)[number]; until: number; anchor: V2 | undefined }> = ({ frame, c, until, anchor }) => {
  if (frame < c.at - 2 || frame > until + 12) return null;
  const draw = prog(frame, c.at, 14, EASE.pen);
  const gone = prog(frame, until - 2, 10, "exit");
  const title = layoutText([c.title], "h3", CX, TITLE_BASE);
  const desc = layoutText(wrap(c.desc, "body", 900), "body", CX, DESC_BASE);
  let leader: React.ReactNode = null;
  if (anchor) {
    const [ax, ay] = anchor;
    const pts: V2[] = [[ax, ay + 9], [ax, RULE_Y], [CX, RULE_Y]];
    const seg = part(pts, gone, draw);
    leader = (
      <g>
        {seg.length > 1 ? <path d={dOpen(seg)} fill="none" stroke={INK} strokeWidth={1.4} strokeLinecap="round" strokeLinejoin="round" /> : null}
        {draw > 0.02 && gone < 0.98 ? <circle cx={ax} cy={ay} r={6.5 * Math.min(1, draw * 3) * (1 - gone)} fill={PAPER} stroke={INK} strokeWidth={1.6} /> : null}
      </g>
    );
  }
  return (
    <g>
      {leader}
      <Label text={String(c.n).padStart(2, "0")} x={CX} baseline={NUM_BASE} frame={frame} reveal={{ start: c.at + 4, dur: 12 }} exit={{ start: until - 4, dur: 9 }} color={C.blue} />
      <TextBlock layout={title} frame={frame} color={INK} reveal={{ start: c.at + 6, dur: 14 }} exit={{ start: until - 3, dur: 9 }} />
      <TextBlock layout={desc} frame={frame} color={C.ink} reveal={{ start: c.at + 9, stagger: 3, dur: 14 }} exit={{ start: until - 2, stagger: 2, dur: 9 }} />
    </g>
  );
};

/* ---------------------------------------------------------------- film */

export const PheWeek02: React.FC<{ muted?: boolean }> = () => {
  usePheFont();
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const sc = useMemo(() => buildScene(frame), [frame]);

  // the hook: the full stop is the delegate
  const hook = layoutText(["What a PCO", "actually", "does."], "display", CX, 560, { stop: "dot" });
  const stop = hook.stop!;
  const padScene = useMemo(() => buildScene(T.pad), []);
  const padGeom = useMemo(() => {
    const c = padScene.guest!;
    return { x: c.x, y: c.y, r: c.r };
  }, [padScene]);
  void PAD; void RG;
  let hookDot: React.ReactNode = null;
  if (frame < T.fall) {
    const xf = dropLandAt(frame, T.stop, fps, { fromPx: 900, unit: stop.r / 12.75 });
    hookDot = <Dot x={stop.x} y={stop.y} r={stop.r} xf={xf} />;
  } else if (frame < T.pad) {
    const h = hopPose(frame, fps, stop, padGeom, T.fall, T.pad, 60);
    hookDot = <Dot x={h.x} y={h.y} r={h.r} xf={h.xf} />;
  }

  const endOn = frame >= T.beats[0] - 20;
  const heroFrom = useMemo(() => {
    const s = buildScene(T.heroDepart).guest!;
    return { x: s.x, y: s.y, r: s.r };
  }, []);
  const hideGuest = frame >= T.heroDepart;

  const labelsOut = T.fold;
  // the figure field: while the read-out and the callouts are up, the drawing keeps out of their bands
  const fieldTop = frame < T.readout ? 0 : 336;
  const fieldBot = frame < T.c1 - 2 || frame >= T.fold + 4 ? height : 1226;
  return (
    <AbsoluteFill style={{ background: PAPER, fontFamily: FONT_STACK }}>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <filter id="w02-grain" x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={7} stitchTiles="stitch" />
            <feColorMatrix type="matrix" values="0 0 0 0 0.42  0 0 0 0 0.36  0 0 0 0 0.34  0 0 0 0.6 -0.22" />
          </filter>
          <clipPath id="w02-field">
            <rect x={0} y={fieldTop} width={width} height={fieldBot - fieldTop} />
          </clipPath>
        </defs>
        <g clipPath="url(#w02-field)">
          {sc.ground.map((d, i) => <DrawableEl key={`g${i}`} d={d} />)}
          {sc.items.map((d, i) => (d.disc && !d.disc.ring && hideGuest ? null : <DrawableEl key={`i${i}`} d={d} />))}
          {sc.over.map((d, i) => <DrawableEl key={`o${i}`} d={d} />)}
        </g>

        {/* the question */}
        <TextBlock layout={hook} frame={frame} color={INK} reveal={{ start: T.hookIn, stagger: 4, dur: 15, by: "line" }} exit={{ start: T.hookOut, stagger: 2, dur: 10, dir: "up" }} />
        {hookDot}

        {/* figure read-out: the same two labels on every Anatomy film */}
        <Label text="Fig. 01 / 07" x={CX} baseline={300} frame={frame} reveal={{ start: T.readout, dur: 12 }} exit={{ start: labelsOut, dur: 9 }} />
        <Label text="Conferences & PCO" x={990} anchor="end" baseline={300} frame={frame} reveal={{ start: T.readout + 3, dur: 12 }} exit={{ start: labelsOut + 1, dur: 9 }} />

        {CALLOUTS.map((c, i) => (
          <Callout key={c.n} frame={frame} c={c} until={(CALLOUTS[i + 1]?.at ?? labelsOut) - 4} anchor={sc.anchors[c.n]} />
        ))}

        {endOn ? <EndCard frame={frame} fps={fps} beats={T.beats} heroFrom={heroFrom} heroDepart={T.heroDepart} /> : null}
        <rect x={0} y={0} width={width} height={height} filter="url(#w02-grain)" opacity={0.12} style={{ mixBlendMode: "multiply" }} />
      </svg>
    </AbsoluteFill>
  );
};
void clamp01;
