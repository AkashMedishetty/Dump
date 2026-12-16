/**
 * PheReel2027W03: "Sankranti: everyone looks up" (PhE reels 2027, week 3, Moments). 1080 x 1920, 30 fps, 14.4 s,
 * 100 bpm.
 *
 * Three Violet strings whip up from the bottom edge and three dots fly on them as kites: two Violet, one Electric
 * Blue (the film's one accent dot). They sway on the wind while the words rise; the blue kite loops the loop, then
 * swoops across its neighbour's string and is cut where the strings cross. The free dot floats down, swaying like
 * a cut kite does, while the other two soar off the top; it falls the last stretch and lands as the logo's E dot.
 *
 * Warm White ground throughout (the calendar's blue sky is replaced by the client's Warm White rule), flat colour,
 * Violet strings and type. Timing lives in ./timeline.ts (shared with the score). `cover` renders the grid cover
 * (reel-cover template, guidelines p.58).
 */
import React from "react";
import { Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import {
  C,
  DRAW_DROP_STING,
  EASE,
  END_CARD_URL,
  Label,
  PheFrame,
  PheLogo,
  SAFE,
  Stroke,
  TextBlock,
  ToggleField,
  breathe,
  clamp01,
  contactSquash,
  drawDropPose,
  endCardLayout,
  endCardTimes,
  layoutText,
  lerp,
  measure,
  placeLogo,
  prog,
  restPose,
  settle,
  usePheFont,
  FONT_STACK,
  type DotId,
  type TypeSpec,
} from "../../../phe";
import { BEAT, TL, WHIP_DUR } from "./timeline";

export { DURATION as PHE_REEL_2027_W03_FRAMES, FPS as PHE_REEL_2027_W03_FPS } from "./timeline";

const RIGHT = 1080 - SAFE.side; // 990
const HEADER_BASE = 300;
/** kite strings: one constant width, round caps */
const STRING_W = 7;
const KITE_R = 24;

type P = { x: number; y: number };
const add = (a: P, b: P): P => ({ x: a.x + b.x, y: a.y + b.y });
const lerpP = (a: P, b: P, u: number): P => ({ x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u) });

// ------------------------------------------------------------------ the three kites

/** the flyers stand out of frame: one low on the left, two below the bottom edge on the right. The kites fly between. */
const KITES = [
  { id: "left", anchor: { x: -620, y: 1900 }, base: { x: 300, y: 624 }, color: C.violet, sway: { ax: 18, ay: 11, phase: 0.1 } },
  { id: "blue", anchor: { x: 902, y: 1990 }, base: { x: 604, y: 472 }, color: C.blue, sway: { ax: 24, ay: 12, phase: 0.55 } },
  { id: "right", anchor: { x: 1012, y: 1990 }, base: { x: 852, y: 764 }, color: C.violet, sway: { ax: 16, ay: 10, phase: 0.3 } },
] as const;
/** the fight: the blue and left kites swap sides, so their strings cross in an open X between them */
const FIGHT: P = { x: 190, y: 468 };
const LEFT_FIGHT: P = { x: 420, y: 598 };
const LOOP_R = 110;
/** the free dot hangs this far right of the E dot before its last fall */
const HOVER_DX = 72;

/** a kite string's centre line: nearly taut, with a slight gravity sag below the chord */
function stringPts(a: P, k: P, n = 96): P[] {
  const dx = k.x - a.x, dy = k.y - a.y;
  const sag = 0.03 * Math.hypot(dx, dy);
  const p1 = { x: a.x + dx / 3, y: a.y + dy / 3 + sag };
  const p2 = { x: a.x + (2 * dx) / 3, y: a.y + (2 * dy) / 3 + sag * 0.55 };
  const pts: P[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, m = 1 - t;
    pts.push({
      x: m * m * m * a.x + 3 * m * m * t * p1.x + 3 * m * t * t * p2.x + t * t * t * k.x,
      y: m * m * m * a.y + 3 * m * m * t * p1.y + 3 * m * t * t * p2.y + t * t * t * k.y,
    });
  }
  return pts;
}
function cumLen(pts: P[]) {
  const c = [0];
  for (let i = 1; i < pts.length; i++) c.push(c[i - 1] + Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y));
  return c;
}
/** point and unit tangent at a fraction of the length */
function at(pts: P[], cum: number[], frac: number) {
  const L = cum[cum.length - 1], s = clamp01(frac) * L;
  let i = 1;
  while (i < cum.length - 1 && cum[i] < s) i++;
  const u = (s - cum[i - 1]) / Math.max(1e-6, cum[i] - cum[i - 1]);
  const p = lerpP(pts[i - 1], pts[i], u);
  const dx = pts[i].x - pts[i - 1].x, dy = pts[i].y - pts[i - 1].y, d = Math.hypot(dx, dy) || 1;
  return { p, t: { x: dx / d, y: dy / d } };
}
const pathD = (pts: P[]) => "M" + pts.map((p) => `${p.x.toFixed(2)} ${p.y.toFixed(2)}`).join("L");

/** first crossing of two polylines: fraction along `a` (by length) and the point */
function crossing(a: P[], b: P[]): { frac: number; p: P } | null {
  const ca = cumLen(a);
  for (let i = 1; i < a.length; i++) {
    const p = a[i - 1], r = { x: a[i].x - p.x, y: a[i].y - p.y };
    for (let j = 1; j < b.length; j++) {
      const q = b[j - 1], s = { x: b[j].x - q.x, y: b[j].y - q.y };
      const den = r.x * s.y - r.y * s.x;
      if (Math.abs(den) < 1e-9) continue;
      const t = ((q.x - p.x) * s.y - (q.y - p.y) * s.x) / den;
      const u = ((q.x - p.x) * r.y - (q.y - p.y) * r.x) / den;
      if (t >= 0 && t <= 1 && u >= 0 && u <= 1) {
        const len = ca[i - 1] + t * (ca[i] - ca[i - 1]);
        return { frac: len / ca[ca.length - 1], p: { x: p.x + t * r.x, y: p.y + t * r.y } };
      }
    }
  }
  return null;
}

const whipStart = (i: number) => TL.arrive[i] - Math.round(0.42 * WHIP_DUR);

/** wind: a slow figure of eight, x over four beats, y over two */
function sway(i: number, f: number): P {
  const k = KITES[i];
  const ramp = prog(f, TL.arrive[i] + 2, 36, "pulse");
  const ph = k.sway.phase * Math.PI * 2;
  return {
    x: ramp * k.sway.ax * Math.sin((2 * Math.PI * f) / (4 * BEAT) + ph),
    y: ramp * k.sway.ay * Math.sin((2 * Math.PI * f) / (2 * BEAT) + ph * 2),
  };
}

/** a tug on the string: the kite is pulled toward the flyer for 8 frames */
const tug = (f: number, t0: number, amt: number): P => {
  const u = (f - t0) / 9;
  if (u < 0 || u > 1) return { x: 0, y: 0 };
  const e = Math.sin(Math.PI * EASE.pulse(u)) * amt;
  return { x: e * 0.55, y: e * 0.84 };
};

/** where a kite is held (before any whip overshoot), frame by frame. The blue kite only until the cut. */
function heldPos(i: number, f: number): P {
  const k = KITES[i];
  let p = add(k.base, sway(i, f));
  if (k.id === "blue") {
    // the loop: the kite dives through a full circle below where it flies (clockwise on screen) and climbs back
    const th = 2 * Math.PI * prog(f, TL.loop[0], TL.loop[1] - TL.loop[0], "travel");
    p = add(p, { x: LOOP_R * Math.sin(th), y: LOOP_R * (1 - Math.cos(th)) });
    // the swoop to the fight, then two tugs
    const s = prog(f, TL.swoop[0], TL.swoop[1] - TL.swoop[0], "travel");
    const fight = add(FIGHT, { x: sway(i, f).x * 0.35, y: sway(i, f).y * 0.35 });
    p = lerpP(p, fight, s);
    p = add(p, add(tug(f, TL.tugs[0] - 4, 14), tug(f, TL.tugs[1] - 4, 18)));
  } else {
    // the Violet kites: the left one bobs free when the blue string is cut; both soar off the top on B12.5
    if (k.id === "left") {
      const s = prog(f, TL.swoop[0] + 2, TL.swoop[1] - TL.swoop[0], "travel");
      p = lerpP(p, add(LEFT_FIGHT, { x: sway(i, f).x * 0.35, y: sway(i, f).y * 0.35 }), s);
      p = add(p, { x: 0, y: -18 * Math.sin(Math.PI * clamp01((f - TL.cut) / 10)) * (f >= TL.cut ? 1 : 0) });
    }
    const up = prog(f, TL.soar + (k.id === "right" ? 3 : 0), 30, "anticipate");
    p = add(p, { x: -60 * up, y: -1250 * up });
  }
  return p;
}

/** the whip: an overshoot curve along the string; returns the kite centre and the drawn fraction of the string */
function whip(i: number, f: number) {
  const u = clamp01((f - whipStart(i)) / WHIP_DUR);
  return { q: f < whipStart(i) ? 0 : EASE.overshoot(u) };
}

interface KiteState {
  kite: P | null;
  /** strings to draw: centre line + drawn range */
  strings: Array<{ pts: P[]; range: [number, number] }>;
  r: number;
}

/** the blue string frozen at the cut, and the cut point on it */
function cutGeometry() {
  const kc = heldPos(1, TL.cut);
  const bluePts = stringPts(KITES[1].anchor, kc);
  const leftPts = stringPts(KITES[0].anchor, heldPos(0, TL.cut));
  const x = crossing(bluePts, leftPts) ?? { frac: 0.78, p: at(bluePts, cumLen(bluePts), 0.78).p };
  return { kc, bluePts, frac: x.frac, p: x.p };
}

/** the free blue dot after the cut: a released hop up, a swaying float down to above the E, then the last fall */
function freeBlue(f: number, e: { x: number; y: number; r: number }, cg: ReturnType<typeof cutGeometry>) {
  const hover = { x: e.x + HOVER_DX, y: e.y - 290 };
  const A = (f - TL.cut) / (TL.hover - TL.cut);
  if (f < TL.hover) {
    const u = clamp01(A);
    const base = { x: lerp(cg.kc.x, hover.x, EASE.travel(u)), y: lerp(cg.kc.y, hover.y, EASE.pulse(u)) };
    const ph = (2 * Math.PI * (f - TL.cut)) / (2 * BEAT); // extremes on the half beats
    const env = Math.pow(1 - u, 1.1);
    const swayX = 70 * env * Math.sin(ph);
    const lift = -18 * env * Math.sin(ph) ** 2; // a falling leaf rises a little at each end of its swing
    const carry = -150 * Math.sin(Math.PI * EASE.pulse(u)) ** 1.4; // the wind carries it up before it floats down
    const recoil = -26 * Math.sin(Math.PI * clamp01((f - TL.cut) / 12)); // the released kite jumps as the tension goes
    const y = base.y + lift + carry + recoil;
    const x = base.x + swayX;
    const r = lerp(KITE_R, e.r, EASE.travel(u));
    return { x, y, r };
  }
  // the last stretch: gravity, onto the E dot's rest position on B17. It falls just clear of the E's bar ends, then
  // tucks in under them (the last swing of a falling leaf), so it never crosses the strokes.
  const u = clamp01((f - TL.hover) / (TL.beats[2] - TL.hover));
  const yf = fallEase(u);
  const tuck = 1 - EASE.travel(clamp01((yf - 0.55) / 0.45));
  return { x: e.x + HOVER_DX * tuck, y: lerp(hover.y, e.y, yf), r: e.r };
}
/** ease-in with a little arrival speed (a fall), authored bezier */
const fallEase = (u: number) => EASE.drop(u);

// ------------------------------------------------------------------ the end card (series layout, greeting instead of tagline)

const GREETING = ["Happy Sankranti,", "Hyderabad."];

function buildEndCard(frame: number, fps: number) {
  const L = endCardLayout();
  const place = L.place;
  const T = endCardTimes(TL.beats, fps);
  const sc = 0.6;
  const s = DRAW_DROP_STING;
  const t = (frame - T.strokesStart) / fps;
  const strokes = Object.fromEntries(Object.entries(s.strokes).map(([k, [a, b]]) => [k, [(a - s.strokes.P[0]) * sc, (b - s.strokes.P[0]) * sc]])) as typeof s.strokes;
  const b = TL.beats.map((f) => (f - T.strokesStart) / fps) as [number, number, number];
  const dropFrom = (place.dot("P").y + 60) / place.k;
  const pose = drawDropPose(t, { drawEase: EASE.pen, strokes, beats: b, word: [(T.wordAt - T.strokesStart) / fps, (T.wordAt + T.wordDur - T.strokesStart) / fps], dropHeight: dropFrom });
  const ids: DotId[] = ["P", "h", "E"];
  ids.forEach((id, i) => {
    const f0 = T.idleAt + i * 8;
    if (frame > f0) {
      const k = breathe(frame - f0, 2.4 * fps, 0.08);
      pose.dots[id] = { ...pose.dots[id], sx: pose.dots[id].sx * k, sy: pose.dots[id].sy * k };
    }
  });
  // the E dot is the cut kite: it lands on B17 with a squash and a jelly settle
  if (frame >= TL.beats[2]) {
    const q = 0.34 * contactSquash(frame, TL.beats[2], 4) + 0.3 * settle(frame, TL.beats[2] + 4, fps);
    const k = frame > T.idleAt + 16 ? breathe(frame - T.idleAt - 16, 2.4 * fps, 0.08) : 1;
    pose.dots.E = { x: 0, y: 0, sx: (1 + 0.75 * q) * k, sy: (1 - q) * k, o: 1 };
  }
  const tag = layoutText(GREETING, "h2", place.x + 0.75 * place.k, L.tagBaseline);
  const node = (
    <g>
      <PheLogo place={place} pose={pose} hideDots={frame < TL.beats[2] ? ["E"] : []} />
      <TextBlock layout={tag} frame={frame} color={C.violet} reveal={{ start: T.tagAt, stagger: 3, dur: 13, by: "line" }} />
      <Label text={END_CARD_URL} x={place.x + 0.75 * place.k} baseline={L.urlBaseline} frame={frame} reveal={{ start: T.urlAt, dur: 12 }} />
    </g>
  );
  return { node, place, T };
}

// ------------------------------------------------------------------ render helpers

/** a flying dot: stretched along its velocity (volume kept), a perfect circle at rest */
const FlyDot: React.FC<{ p: P; prev: P; r: number; color: string; squashQ?: number }> = ({ p, prev, r, color, squashQ = 0 }) => {
  const vx = (p.x - prev.x) * 30, vy = (p.y - prev.y) * 30;
  const v = Math.hypot(vx, vy);
  const s = Math.min(0.22, v / 9000);
  if (squashQ !== 0) {
    // squash about the contact point under the dot
    return (
      <g transform={`translate(${p.x} ${p.y + r}) scale(${1 + 0.75 * squashQ} ${1 - squashQ})`}>
        <circle cx={0} cy={-r} r={r} fill={color} />
      </g>
    );
  }
  if (s < 0.004) return <circle cx={p.x} cy={p.y} r={r} fill={color} />;
  const ang = (Math.atan2(vy, vx) * 180) / Math.PI;
  return <ellipse cx={0} cy={0} rx={r * (1 + s)} ry={r * (1 - 0.45 * s)} fill={color} transform={`translate(${p.x} ${p.y}) rotate(${ang})`} />;
};

// ------------------------------------------------------------------ the film

export const PheReel2027W03: React.FC<{ muted?: boolean; debug?: boolean | "force"; cover?: boolean }> = ({ muted = false, debug = false, cover = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();
  if (cover) return <Cover debug={debug} />;

  const end = buildEndCard(frame, fps);
  const eDot = end.place.dot("E");
  const cg = cutGeometry();

  // ---------------------------------------------------------- kites + strings
  const strings: React.ReactNode[] = [];
  const dots: React.ReactNode[] = [];

  const kiteAt = (i: number, f: number): KiteState => {
    const k = KITES[i];
    if (f < whipStart(i)) return { kite: null, strings: [], r: KITE_R };
    const held = heldPos(i, f);
    const { q } = whip(i, f);
    if (q < 1) {
      const pts = stringPts(k.anchor, held);
      const tip = at(pts, cumLen(pts), q).p;
      return { kite: tip, strings: [{ pts, range: [0, q] }], r: KITE_R };
    }
    // past the height: the kite overshoots along the string's end tangent, the string follows it
    const base = stringPts(k.anchor, held);
    const tan = at(base, cumLen(base), 0.999).t;
    const kp = add(held, { x: tan.x * (q - 1) * 420, y: tan.y * (q - 1) * 420 });
    const pts = stringPts(k.anchor, kp);
    // Violet strings fall away once their kites are gone (the top end recedes to the hand)
    let range: [number, number] = [0, 1];
    if (k.id !== "blue") range = [0, 1 - prog(f, TL.reel + (k.id === "right" ? 3 : 0), 22, "exit")];
    return { kite: kp, strings: [{ pts, range }], r: KITE_R };
  };

  KITES.forEach((k, i) => {
    if (k.id === "blue" && frame >= TL.cut) {
      // the cut: the lower piece falls slack (drops and recedes to the hand); the upper piece trails the free dot
      const pf = prog(frame, TL.cut, 16, "exit");
      const fall = 260 * pf * pf;
      const lower = cg.bluePts.map((p, j) => ({ x: p.x, y: p.y + fall * (j / cg.bluePts.length) }));
      const keep = cg.frac * (1 - pf);
      if (keep > 0.002) strings.push(<Stroke key="blue-lower" d={pathD(lower)} range={[0, keep]} width={STRING_W} color={C.violet} />);
      const now = freeBlue(frame, eDot, cg);
      const prev = freeBlue(frame - 1, eDot, cg);
      // the tail: hangs under the free dot and reels in to nothing over 1.4 s
      const L0 = Math.min(240, Math.hypot(cg.p.x - cg.kc.x, cg.p.y - cg.kc.y));
      const tl = L0 * (1 - prog(frame, TL.cut, 42, "arrive"));
      if (tl > 1.5) {
        const d0 = { x: (cg.p.x - cg.kc.x) / L0, y: (cg.p.y - cg.kc.y) / L0 };
        const d1 = { x: 0.12, y: 1 };
        const w = prog(frame, TL.cut, 18, "arrive");
        const dx = lerp(d0.x, d1.x, w), dy = lerp(d0.y, d1.y, w), dn = Math.hypot(dx, dy) || 1;
        const vx = now.x - prev.x; // the tail lags the swing
        const end = { x: now.x + (dx / dn) * tl - vx * 2.2, y: now.y + (dy / dn) * tl };
        const mid = { x: (now.x + end.x) / 2 - vx * 1.6, y: (now.y + end.y) / 2 };
        strings.push(<path key="blue-tail" d={`M${now.x} ${now.y}Q${mid.x} ${mid.y} ${end.x} ${end.y}`} fill="none" stroke={C.violet} strokeWidth={STRING_W} strokeLinecap="round" />);
      }
      if (frame < TL.beats[2]) dots.push(<FlyDot key="blue" p={now} prev={prev} r={now.r} color={C.blue} />);
      return;
    }
    const s = kiteAt(i, frame);
    if (!s.kite) return;
    s.strings.forEach((st, j) => strings.push(<Stroke key={`${k.id}-${j}`} d={pathD(st.pts)} range={st.range} width={STRING_W} color={C.violet} />));
    const prevS = kiteAt(i, frame - 1);
    if (s.kite.y > -KITE_R * 2) dots.push(<FlyDot key={k.id} p={s.kite} prev={prevS.kite ?? s.kite} r={s.r} color={k.color} />);
  });

  // ---------------------------------------------------------- type
  const header = (
    <g>
      <Label text="Moments" x={SAFE.side} baseline={HEADER_BASE} frame={frame} reveal={{ start: TL.header, dur: 12 }} exit={{ start: TL.headerOut, dur: 10, dir: "up" }} />
      <Label text="Week 03 of 52" x={RIGHT} anchor="end" baseline={HEADER_BASE} frame={frame} reveal={{ start: TL.header + 2, dur: 12 }} exit={{ start: TL.headerOut + 2, dur: 10, dir: "up" }} />
    </g>
  );
  const HEAD: TypeSpec = { size: 112, lh: 120, weight: 500, tracking: -0.032 };
  const h1 = layoutText(["Sankranti", "week."], HEAD, SAFE.side - 0.03 * HEAD.size, 1264);
  const h2 = layoutText(["Everyone", "looks up."], HEAD, SAFE.side - 0.03 * HEAD.size, 1264);
  const head1 = (
    <TextBlock layout={h1} frame={frame} reveal={{ start: TL.head1, stagger: BEAT / 2, dur: 15, by: "line" }} exit={{ start: TL.head1Out, stagger: 3, dur: 10, dir: "up" }} />
  );
  const head2 = (
    <TextBlock layout={h2} frame={frame} reveal={{ start: TL.head2, stagger: BEAT / 2, dur: 15, by: "line" }} exit={{ start: TL.head2Out, stagger: 3, dur: 10, dir: "up" }} />
  );

  const endMount = Math.floor(end.T.strokesStart) - 1;
  return (
    <PheFrame ground="warm" debug={debug} html={muted ? null : <Html5Audio src={staticFile("phe/reels2027/w03.wav")} />}>
      {frame >= TL.header && frame < TL.headerOut + 16 ? header : null}
      {frame >= TL.head1 && frame < TL.head1Out + 16 ? head1 : null}
      {frame >= TL.head2 && frame < TL.head2Out + 16 ? head2 : null}
      {strings}
      {frame >= endMount ? end.node : null}
      {dots}
    </PheFrame>
  );
};

// ------------------------------------------------------------------ grid cover (guidelines p.58, reel-cover template A)

const Cover: React.FC<{ debug?: boolean | "force" }> = ({ debug }) => {
  usePheFont();
  const big: TypeSpec = { size: 400, lh: 400, weight: 500, tracking: -0.04 };
  const num = layoutText(["03"], big, SAFE.side - 0.03 * big.size, 744);
  // tracker: 52 Fridays in two rows of 26; past weeks filled, this week the accent, the rest still to come (outline)
  const rows = 2, perRow = 26, trR = 6, curR = 11;
  const tx0 = SAFE.side + curR, tx1 = RIGHT - trR, ty0 = 846, tdy = 40;
  const tracker: React.ReactNode[] = [];
  for (let i = 0; i < rows * perRow; i++) {
    const r = Math.floor(i / perRow), c = i % perRow;
    const x = lerp(tx0, tx1, c / (perRow - 1)), y = ty0 + r * tdy;
    tracker.push(
      i === 2 ? (
        <circle key={i} cx={x} cy={y} r={curR} fill={C.blue} />
      ) : i < 2 ? (
        <circle key={i} cx={x} cy={y} r={trR} fill={C.violet} />
      ) : (
        <circle key={i} cx={x} cy={y} r={trR - 1.25} fill="none" stroke={C.violet} strokeWidth={2.5} />
      ),
    );
  }
  const title = layoutText(["Sankranti:", "everyone looks up."], "h1", SAFE.side - 4, 1030);
  const mark = placeLogo("mark", { width: 176, left: SAFE.side, top: 1500 });
  const markBox = { x: 0, y: 1440, w: 1080, h: 200 };
  return (
    <PheFrame ground="warm" debug={debug}>
      <ToggleField x={0} y={0} w={1080} h={246} u={66} accent={false} seed={11} exclude={[]} />
      <ToggleField x={0} y={1700} w={1080} h={220} u={66} accent={false} seed={5} exclude={[markBox]} />
      <Label text="Moments" x={SAFE.side} baseline={368} frame={0} />
      <Label text="Week 03 of 52" x={RIGHT} anchor="end" baseline={368} frame={0} />
      <TextBlock layout={num} frame={0} />
      {tracker}
      <TextBlock layout={title} frame={0} />
      <PheLogo place={mark} pose={restPose()} />
      <CoverFoot />
    </PheFrame>
  );
};

const CoverFoot: React.FC = () => {
  const s: TypeSpec = { size: 32, lh: 40, weight: 400, tracking: 0 };
  const t = "New every Friday";
  const w = measure(t, s);
  return (
    <text x={RIGHT - w} y={1562} fill={C.ink} fontFamily={FONT_STACK} fontSize={s.size} fontWeight={s.weight}>
      {t}
    </text>
  );
};
