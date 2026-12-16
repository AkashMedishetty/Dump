/**
 * Sound is muxed after render (score.py -> ffmpeg), so the composition itself is silent.
 *
 * PheMedium_isometric — "The event, as a machine". Hairline isometric line on paper; one blue guest; the machine
 * folds away and its engraved floor, seen from above, is the PhE mark. "We compose experiences."
 */
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { PheLogo, DRAW_DROP_STING, restPose, type DotId } from "../../../phe/Logo";
import { drop as brandDrop } from "../../../phe/brand/phe-logo.js";
import { EASE, prog, keys, clamp01 } from "../../../phe/motion";
import { Label, TextBlock, layoutText, usePheFont } from "../../../phe/Type";
import { snap } from "../../../phe/Layout";
import { dClosed, dOpen, part, type V2 } from "./iso";
import { buildScene, type Aspect, type Drawable, type Line, type Style } from "./machine";
import { T, DURATION } from "./timeline";

export const ISO_FRAMES = DURATION;

const mixHex = (a: string, b: string, t: number) => {
  const p = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const A = p(a), Bc = p(b);
  return "#" + A.map((v, i) => Math.round(v * t + Bc[i] * (1 - t)).toString(16).padStart(2, "0")).join("");
};
const PAPER = C.warm;
const INK = C.violet;
const DIM = mixHex(INK, PAPER, 0.5);
const GUIDE = mixHex(INK, PAPER, 0.3);

const STYLE: Record<Style, { stroke: string; w: number; dash?: string }> = {
  sil: { stroke: INK, w: 2.1 },
  groove: { stroke: INK, w: 1.7 },
  dim: { stroke: DIM, w: 1.35 },
  guide: { stroke: GUIDE, w: 1.2, dash: "14 5 2 5" },
  hi: { stroke: C.blue, w: 2.3 },
  dash: { stroke: DIM, w: 1.4, dash: "6 7" },
  beam: { stroke: DIM, w: 1.25, dash: "3 6" },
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
      <g transform={`translate(${d.disc.x} ${d.disc.y + d.disc.r}) scale(${d.disc.sx} ${d.disc.sy})`}>
        <circle cx={0} cy={-d.disc.r} r={d.disc.r} fill={C.blue} />
      </g>
    ) : null}
  </g>
);

const STATIONS: Array<{ f: number; name: string }> = [
  { f: 10, name: "Arrival" },
  { f: T.print - 8, name: "Badges" },
  { f: T.roll2[0] + 8, name: "Corridor" },
  { f: T.roll2[1] - 12, name: "Doors" },
  { f: T.land2 - 6, name: "Stage" },
  { f: T.hoist - 2, name: "Lights" },
  { f: T.screen - 4, name: "Screen" },
  { f: T.roll5[0] + 10, name: "Your seat" },
];

export const PheMediumIsometric: React.FC<{ aspect?: Aspect; muted?: boolean }> = ({ aspect = "9x16" }) => {
  usePheFont();
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const sc = useMemo(() => buildScene(frame, aspect), [frame, aspect]);
  const wide = aspect === "16x9";
  const place = sc.place;

  // ink runs into the grooves: the mark draws along its own centre lines
  const showLogo = frame >= T.ink[0];
  const pose = restPose();
  const inkK = (T.ink[1] - T.ink[0]) / (0.9 * fps);
  for (const [id, [a, b]] of Object.entries(DRAW_DROP_STING.strokes)) {
    const f0 = T.ink[0] + a * fps * inkK, f1 = T.ink[0] + b * fps * inkK;
    pose.strokes[id as keyof typeof pose.strokes] = [0, prog(frame, f0, f1 - f0, EASE.pen)];
  }
  (["P", "h"] as DotId[]).forEach((id, i) => {
    const H = (place.dot(id).y + 80) / place.k;
    pose.dots[id] = brandDrop((frame - T.dots[i]) / fps, { H, fadeIn: false });
  });
  {
    // the guest answers: a small hop in its seat, landing on the third beat
    const f0 = T.dots[2] - 9;
    const u = clamp01((frame - f0) / 9);
    const lift = frame >= f0 && frame < T.dots[2] ? 4 * 26 * u * (1 - u) : 0;
    const d = frame >= T.dots[2] ? brandDrop((frame - T.dots[2]) / fps, { H: 26, h1: 14, fadeIn: false }) : { x: 0, y: -lift, sx: 1, sy: 1, o: 1 };
    pose.dots.E = { ...d, o: 1 };
  }
  const wu = prog(frame, T.word, 14, "enter");
  pose.word = { y: 46 * (1 - wu), o: wu > 0 ? 1 : 0 };

  // grooves stay until the ink is in, then the drawing is only the mark
  const groovesOff = frame >= T.ink[1] + 3;
  const ground = groovesOff ? sc.ground.filter((g) => !g.lines.some((l) => l.st === "groove")) : sc.ground;

  // type
  const tagX = wide ? 1165 : place.x + 0.75 * place.k;
  const tagBase = wide ? 470 : snap(place.y + place.h + place.clear * 2.1 + 76 * 0.7);
  const tag = layoutText(["We compose", "experiences."], "h2", tagX, tagBase);
  const urlBase = wide ? 700 : snap(1920 - 420 - 56);
  const labTop = wide ? 120 : 300;
  const labL = wide ? 96 : 90, labR = wide ? 1824 : 990;
  const labelsOut = T.fold - 6;
  const rule = prog(frame, T.tag - 6, 14, EASE.pen);

  return (
    <AbsoluteFill style={{ background: PAPER, fontFamily: FONT_STACK }}>
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <filter id="iso-grain" x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={11} stitchTiles="stitch" />
            <feColorMatrix type="matrix" values="0 0 0 0 0.42  0 0 0 0 0.36  0 0 0 0 0.30  0 0 0 0.6 -0.22" />
          </filter>
        </defs>
        {ground.map((d, i) => <DrawableEl key={`g${i}`} d={d} />)}
        {sc.items.map((d, i) => (d.disc && showLogo ? null : <DrawableEl key={`i${i}`} d={d} />))}
        {sc.over.map((d, i) => <DrawableEl key={`o${i}`} d={d} />)}
        {showLogo ? <PheLogo place={place} pose={pose} /> : null}

        {/* figure labels: the read-out sits outside the drawing, as in a technical sheet */}
        {STATIONS.map((s, i) => {
          const next = STATIONS[i + 1]?.f ?? labelsOut;
          if (frame < s.f - 2 || frame > next + 2) return null;
          return (
            <g key={s.name}>
              <Label text={`Fig. ${i + 1}`} x={labL} baseline={labTop} frame={frame} reveal={{ start: s.f, dur: 12 }} exit={{ start: next - 10, dur: 9 }} />
              <Label text={s.name} x={labR} anchor="end" baseline={labTop} frame={frame} reveal={{ start: s.f + 2, dur: 12 }} exit={{ start: next - 10, dur: 9 }} color={C.violet} />
            </g>
          );
        })}

        {wide && rule > 0 ? <path d={`M${1085} ${360}L${1085} ${360 + 380 * rule}`} stroke={DIM} strokeWidth={1.4} /> : null}
        <TextBlock layout={tag} frame={frame} color={C.violet} reveal={{ start: T.tag, stagger: 4, dur: 14, by: "line" }} />
        <Label text="purplehatevents.in" x={wide ? 1167 : tagX} baseline={urlBase} frame={frame} reveal={{ start: T.url, dur: 12 }} />
        <rect x={0} y={0} width={width} height={height} filter="url(#iso-grain)" opacity={0.2} style={{ mixBlendMode: "multiply" }} />
      </svg>
    </AbsoluteFill>
  );
};

export const PheMediumIsometric16x9: React.FC<{ muted?: boolean }> = ({ muted }) => <PheMediumIsometric aspect="16x9" muted={muted} />;
void keys;
