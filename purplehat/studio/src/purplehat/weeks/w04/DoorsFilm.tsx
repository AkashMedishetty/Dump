/**
 * PheWeek-04 "Doors" (Show Call 01), in the crowd medium: an auditorium plan in violet technical pen on warm paper,
 * with the shared ORCA crowd simulation (../../mediums/crowd/sim.ts) walking through it.
 *
 * 19:29:52. The house is empty and the crowd is pressed up against four shut doors. A stage manager's call runs in
 * real time on the show clock: each cue is put on STANDBY (the blue cue light comes on) and then GO (it goes off),
 * and each GO changes the drawing the way a lighting/sound/video plot would show it: the house downlights drop to
 * half, the PA's sound arcs stop, the LED wall's cabinets fill, the presenter's mic draws its pickup pattern, and at
 * 19:30:00 the four doors swing. The crowd pours in and fills the fan of seats front to back; every walk leaves a
 * graphite trace. "You will never hear the call." The cue light becomes the line's full stop, the drawing lifts
 * off the paper and the light lands as the E's dot of the PhE mark: "We compose experiences."
 */
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, FONT_STACK, TYPE } from "../../../phe/tokens";
import { SAFE } from "../../../phe/Layout";
import { EndCard, endCardTimes } from "../../../phe/EndCard";
import { Label, TextBlock, layoutText, usePheFont } from "../../../phe/Type";
import { EASE, clamp01, contactSquash, prog, settle } from "../../../phe/motion";
import { matchDot } from "../../../phe/Transitions";
import { PHASE } from "../../mediums/crowd/sim";
import { w04Sim } from "./crowd04";
import { AISLE_ANG, DY, FOH, HALL, LED, O, ROW0, ROW_PITCH, ROWS, STAGE, STAGE_R } from "./venue";
import { B, CLOCK0, CUES, SIM_OFFSET, T, TOTAL } from "./timeline";

export const DOORS_FRAMES = TOTAL;

const INK = C.violet;
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
type Pt = { x: number; y: number };

/** stroke-on / stroke-off along a path's own length */
const seg = (from: number, to: number) =>
  to - from <= 0.0005 ? null : from <= 0 && to >= 1 ? {} : { pathLength: 1, strokeDasharray: `${Math.max(0, to - from)} 2`, strokeDashoffset: -from };

// ------------------------------------------------------------------ fixed plan geometry (world px = frame px)

const STAGE_X = Math.sqrt(STAGE_R * STAGE_R - (STAGE.back - O.y) ** 2); // half-width where the stage front meets the back wall
const SPK: { p: Pt; dir: Pt; side: -1 | 1 }[] = [
  { p: { x: 196, y: 768 + DY - 120 }, dir: { x: 0.5, y: 0.866 }, side: -1 },
  { p: { x: 884, y: 768 + DY - 120 }, dir: { x: -0.5, y: 0.866 }, side: 1 },
];
const LECTERN = { x: 772, y: 748 + DY - 120 };
const MIC = { x: LECTERN.x - 3, y: LECTERN.y - 15 };
const FIXTURES: Pt[] = [];
for (const y of [948, 1070, 1192]) for (const x of [232, 386, 540, 694, 848]) FIXTURES.push({ x, y: y + DY - 120 });

/** cue bubbles: where each call is marked on the plan, and what its leader points at */
const BUBBLES: { c: Pt; to: Pt }[] = [
  { c: { x: 150, y: 1060 + DY - 120 }, to: { x: 224, y: 1068 + DY - 120 } },
  { c: { x: 120, y: 820 + DY - 120 }, to: { x: 178, y: 786 + DY - 120 } },
  { c: { x: 272, y: 706 + DY - 120 }, to: { x: LED.x0 - 4, y: LED.y } },
  { c: { x: 880, y: 700 + DY - 120 }, to: { x: MIC.x + 19, y: MIC.y - 10 } },
  { c: { x: 540, y: HALL.y1 - 48 }, to: { x: 540, y: HALL.y1 - 10 } },
];
const BUB_R = 25;

// header layout (screen space)
const HDR = { labels: 272, clock: 432, cueLabel: 512, cueText: 584 };
const LIGHT = { x: 1080 - SAFE.side - 22, y: HDR.clock - TYPE.display.size * 0.35, r: 22 };

// ------------------------------------------------------------------ small drawing parts

const Hatch: React.FC<{ id: string; gap: number; w: number; color?: string; angle?: number }> = ({ id, gap, w, color = INK, angle = 45 }) => (
  <pattern id={id} patternUnits="userSpaceOnUse" width={gap} height={gap} patternTransform={`rotate(${angle})`}>
    <line x1={0} y1={0} x2={0} y2={gap} stroke={color} strokeWidth={w} />
  </pattern>
);

/** a thick wall: hatched poche between two pen lines; it undraws from its far end as the drawing lifts */
const WallShape: React.FC<{ a: Pt; b: Pt; t: number; gone: number }> = ({ a, b, t, gone }) => {
  const dx = b.x - a.x, dy = b.y - a.y;
  const L = Math.hypot(dx, dy);
  const ang = (Math.atan2(dy, dx) * 180) / Math.PI;
  const keep = 1 - gone;
  if (keep <= 0) return null;
  const h = t / 2;
  const s = seg(0, keep) ?? { opacity: 0 };
  return (
    <g transform={`translate(${a.x} ${a.y}) rotate(${ang})`}>
      <rect x={-h} y={-h} width={(L + t) * keep} height={t} fill="url(#w04-hatch)" stroke="none" />
      <path d={`M${-h} ${-h} H${L + h}`} {...s} />
      <path d={`M${-h} ${h} H${L + h}`} {...s} />
      {keep > 0.999 ? <path d={`M${L + h} ${-h} V${h}`} /> : null}
      <path d={`M${-h} ${-h} V${h}`} />
    </g>
  );
};

/** double door, leaves hinged at the jambs, swinging into the house (n); the swing arcs are drawn as it opens */
const DoorLeaves: React.FC<{ c: Pt; w: number; n: Pt; u: Pt; open: number; keep: number }> = ({ c, w, n, u, open, keep }) => {
  if (keep <= 0) return null;
  const leaf = w / 2;
  const out: React.ReactNode[] = [];
  for (const side of [-1, 1]) {
    const hinge = { x: c.x + side * u.x * leaf, y: c.y + side * u.y * leaf };
    const closedDir = { x: -side * u.x, y: -side * u.y };
    const th = (open * Math.PI) / 2;
    const dir = { x: closedDir.x * Math.cos(th) + n.x * Math.sin(th), y: closedDir.y * Math.cos(th) + n.y * Math.sin(th) };
    const tip = { x: hinge.x + dir.x * leaf * keep, y: hinge.y + dir.y * leaf * keep };
    const closedTip = { x: hinge.x + closedDir.x * leaf, y: hinge.y + closedDir.y * leaf };
    const sweep = closedDir.x * n.y - closedDir.y * n.x > 0 ? 1 : 0;
    out.push(<path key={"l" + side} d={`M${hinge.x} ${hinge.y} L${tip.x} ${tip.y}`} strokeWidth={2} />);
    if (open > 0.03 && keep > 0.99)
      out.push(<path key={"a" + side} d={`M${closedTip.x} ${closedTip.y} A${leaf} ${leaf} 0 0 ${sweep} ${hinge.x + dir.x * leaf} ${hinge.y + dir.y * leaf}`} strokeWidth={0.9} stroke={C.violet400} strokeDasharray="5 4" />);
  }
  return <g>{out}</g>;
};

/** one character slot of the show clock: the old digit rises out of its band as the new one rises in */
const ClockChar: React.FC<{ prev: string; next: string; u: number; x: number; y: number; w: number; size: number; id: string; exitU: number; color: string }> = ({ prev, next, u, x, y, w, size, id, exitU, color }) => {
  // the band is the digits' own cap height (plus a hair), so a rolling digit never shows outside the line
  const band = size * 0.8;
  const top = y - size * 0.76;
  const txt = (ch: string, dy: number) => (
    <text x={x + w / 2} y={y + dy} textAnchor="middle" fontFamily={FONT_STACK} fontWeight={500} fontSize={size} fill={color} style={{ fontFeatureSettings: '"tnum" 1' }}>
      {ch}
    </text>
  );
  if (exitU >= 1) return null;
  const shift = -exitU * band;
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <rect x={x - 4} y={top} width={w + 8} height={band} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>
        {u < 1 && prev !== next ? txt(prev, -u * band + shift) : null}
        {txt(next, prev !== next ? (1 - u) * band + shift : shift)}
      </g>
    </g>
  );
};

const two = (n: number) => String(n).padStart(2, "0");
const clockAt = (sec: number) => {
  const m = 29 + Math.floor(sec / 60), s = ((sec % 60) + 60) % 60;
  return `19:${two(m)}:${two(s)}`;
};

// ------------------------------------------------------------------ the film

export const DoorsFilm: React.FC = () => {
  const frame = useCurrentFrame();
  usePheFont();
  const sim = useMemo(() => w04Sim(), []);
  const ven = sim.venue;
  const n = sim.n;
  const F = sim.frames;
  const sf = Math.min(F - 1, frame + SIM_OFFSET);
  const P = (f: number, i: number) => {
    const ff = Math.max(0, Math.min(F - 1, f));
    return { x: sim.pos[(ff * n + i) * 2], y: sim.pos[(ff * n + i) * 2 + 1] };
  };
  const ph = (f: number, i: number) => sim.phase[Math.max(0, Math.min(F - 1, f)) * n + i];
  /** the pressed crowd shuffles; a short temporal filter turns solver jitter into weight shifts */
  const Ps = (f: number, i: number) => {
    let x = 0, y = 0, w = 0;
    for (let k = -3; k <= 3; k++) {
      const wk = 4 - Math.abs(k);
      const q = P(f + k, i);
      x += q.x * wk;
      y += q.y * wk;
      w += wk;
    }
    return { x: x / w, y: y / w };
  };
  const doorsSF = T.doors + SIM_OFFSET;

  // ---------------- camera: a slow lean towards the doors over the countdown, released after they open
  const push = prog(frame, 0, T.doors, EASE.travel) * (1 - prog(frame, T.doors + 6, B(5), EASE.travel));
  const cs = 1 + 0.03 * push;
  const focus = { x: 540, y: 1150 + DY - 120 };
  const camXf = `translate(${focus.x} ${focus.y}) scale(${cs}) translate(${-focus.x} ${-focus.y})`;

  // ---------------- the drawing lifts off the paper: from the stage end to the doors
  const liftAt = T.lift;
  const liftY = (y: number) => liftAt + Math.round(((y - HALL.y0) / (HALL.y1 - HALL.y0)) * B(1.6));
  const liftU = (y: number, dur = 12) => prog(frame, liftY(y), dur, EASE.exit);

  // ---------------- cues
  const goAt = (i: number) => CUES[i].go;
  const stbyAt = (i: number) => (i === 0 ? -40 : CUES[i].standby);

  // Q1 house to half: each downlight's fill drops to its lower half, rippling back from the stage
  const fixtures = FIXTURES.map((p, i) => {
    const a = goAt(0) + Math.round((p.y - FIXTURES[0].y) / 60) + (i % 5 === 2 ? 0 : 1);
    const half = prog(frame, a, 9, EASE.overshoot);
    const gone = liftU(p.y);
    if (gone >= 1) return null;
    const r = 9;
    const fillTop = p.y - r + half * r; // the level drains from full to half
    return (
      <g key={"fx" + i} opacity={1 - gone}>
        <clipPath id={`w04-fx${i}`}>
          <rect x={p.x - r - 1} y={fillTop} width={2 * r + 2} height={p.y + r + 1 - fillTop} />
        </clipPath>
        <circle cx={p.x} cy={p.y} r={r} fill={C.violet200} clipPath={`url(#w04-fx${i})`} />
        <circle cx={p.x} cy={p.y} r={r} fill="none" stroke={INK} strokeWidth={1.1} />
        <path d={`M${p.x - r - 5} ${p.y} H${p.x + r + 5} M${p.x} ${p.y - r - 5} V${p.y + r + 5}`} stroke={INK} strokeWidth={0.9} />
      </g>
    );
  });

  // Q2 walk-in music out: the PA's arcs ride the walk-in beat, then stop; the last ones run out into the house
  const arcs: React.ReactNode[] = [];
  SPK.forEach((s, si) => {
    for (let e = -B(3); e < goAt(1); e += B(1)) {
      const age = frame - e;
      if (age < 0 || age > 40) continue;
      const rad = 26 + age * 3.4;
      const op = Math.pow(1 - age / 40, 1.4) * (1 - liftU(s.p.y));
      const a0 = Math.atan2(s.dir.y, s.dir.x);
      const span = 0.62;
      const p0 = { x: s.p.x + rad * Math.cos(a0 - span), y: s.p.y + rad * Math.sin(a0 - span) };
      const p1 = { x: s.p.x + rad * Math.cos(a0 + span), y: s.p.y + rad * Math.sin(a0 + span) };
      arcs.push(<path key={`arc${si}-${e}`} d={`M${p0.x} ${p0.y} A${rad} ${rad} 0 0 1 ${p1.x} ${p1.y}`} fill="none" stroke={C.violet400} strokeWidth={1.3} strokeLinecap="round" opacity={op} />);
    }
  });
  const speakers = SPK.map((s, si) => {
    const ang = (Math.atan2(s.dir.y, s.dir.x) * 180) / Math.PI - 90;
    const gone = liftU(s.p.y);
    if (gone >= 1) return null;
    return (
      <g key={"spk" + si} transform={`translate(${s.p.x} ${s.p.y}) rotate(${ang})`} opacity={1 - gone}>
        <rect x={-22} y={-15} width={44} height={22} fill="url(#w04-hatch-fine)" stroke={INK} strokeWidth={1.4} />
        <path d="M-22 7 L-14 15 H14 L22 7" fill={C.warm} stroke={INK} strokeWidth={1.4} strokeLinejoin="round" />
      </g>
    );
  });

  // Q3 LED wall: opener - the cabinets light from the centre out, one module a frame
  const ledN = Math.round((LED.x1 - LED.x0) / 20);
  const ledW = (LED.x1 - LED.x0) / ledN;
  const ledGone = liftU(LED.y);
  const led = ledGone >= 1 ? null : (
    <g opacity={1 - ledGone}>
      {Array.from({ length: ledN }, (_, k) => {
        const mid = Math.abs(k + 0.5 - ledN / 2);
        const on = prog(frame, goAt(2) + Math.round(mid * 0.9), 5, EASE.arrive);
        const x = LED.x0 + k * ledW;
        return (
          <g key={"led" + k}>
            {on > 0 ? <rect x={x + 1.5} y={LED.y - LED.t / 2 + 1.5 + (1 - on) * (LED.t - 3) * 0.5} width={ledW - 3} height={(LED.t - 3) * on} fill={INK} /> : null}
            <rect x={x} y={LED.y - LED.t / 2} width={ledW} height={LED.t} fill="none" stroke={INK} strokeWidth={1} />
          </g>
        );
      })}
    </g>
  );

  // Q4 presenter mic live: a cardioid pickup pattern pens itself round the mic, open to the presenter (upstage)
  const cardU = prog(frame, goAt(3), 13, EASE.pen);
  let card = "";
  if (cardU > 0) {
    const a = 17;
    const steps = 64;
    for (let k = 0; k <= steps * cardU; k++) {
      const th = (k / steps) * 2 * Math.PI;
      const rr = a * (1 + Math.cos(th));
      // facing -y (upstage): rotate so th = 0 points up
      const x = MIC.x + rr * Math.sin(th);
      const y = MIC.y - rr * Math.cos(th);
      card += (k ? "L" : "M") + x.toFixed(2) + " " + y.toFixed(2);
    }
  }
  const micGone = liftU(LECTERN.y);
  const lectern = micGone >= 1 ? null : (
    <g opacity={1 - micGone}>
      <rect x={LECTERN.x - 18} y={LECTERN.y - 9} width={36} height={20} rx={2} fill="url(#w04-hatch-fine)" stroke={INK} strokeWidth={1.4} />
      <line x1={LECTERN.x - 3} y1={LECTERN.y - 9} x2={MIC.x} y2={MIC.y + 4} stroke={INK} strokeWidth={1.2} />
      <circle cx={MIC.x} cy={MIC.y} r={3.6} fill={frame >= goAt(3) ? INK : C.warm} stroke={INK} strokeWidth={1.2} />
      {card ? <path d={card} fill="none" stroke={C.violet400} strokeWidth={1.2} strokeLinejoin="round" /> : null}
    </g>
  );

  // the front-of-house desk, where the show is called from
  const fohGone = liftU(FOH.y0);
  const foh = fohGone >= 1 ? null : (
    <g opacity={1 - fohGone}>
      <rect x={FOH.x0} y={FOH.y0} width={FOH.x1 - FOH.x0} height={FOH.y1 - FOH.y0} fill="url(#w04-hatch-fine)" stroke={INK} strokeWidth={1.4} />
      <rect x={FOH.x0 + 10} y={FOH.y0 + 7} width={FOH.x1 - FOH.x0 - 20} height={FOH.y1 - FOH.y0 - 14} fill={C.warm} stroke={INK} strokeWidth={1} />
      <text x={(FOH.x0 + FOH.x1) / 2} y={(FOH.y0 + FOH.y1) / 2 + 5.5} textAnchor="middle" fontFamily={FONT_STACK} fontWeight={500} fontSize={15} letterSpacing="0.3em" fill={INK}>
        FOH
      </text>
    </g>
  );

  // Q5 doors: all four swing (overshoot), centre pair a frame ahead
  const doorOpen = (i: number) => prog(frame, T.doors + [2, 0, 0, 2][i], 13, EASE.overshoot);

  // cue bubbles: ring + leader at STANDBY, flood fill at GO
  const bubbles = BUBBLES.map((b, i) => {
    const sb = Math.max(stbyAt(i), -40);
    const ring = i === 0 ? 1 : prog(frame, sb, 10, EASE.pen);
    const lead = i === 0 ? 1 : prog(frame, sb + 5, 9, EASE.pen);
    const fill = prog(frame, goAt(i), 8, EASE.overshoot);
    const pop = 1 + 0.12 * contactSquash(frame, goAt(i) + 3, 3);
    const gone = prog(frame, T.headerOut + 4 + i * 2, 10, EASE.exit);
    if (ring <= 0 || gone >= 1) return null;
    const dx = b.to.x - b.c.x, dy = b.to.y - b.c.y;
    const L = Math.hypot(dx, dy);
    const s0 = { x: b.c.x + (dx / L) * BUB_R, y: b.c.y + (dy / L) * BUB_R };
    const rs = BUB_R * pop * (1 - gone);
    const tsize = 19;
    const label = CUES[i].q;
    const txt = (col: string) => (
      <text x={b.c.x} y={b.c.y + tsize * 0.35} textAnchor="middle" fontFamily={FONT_STACK} fontWeight={500} fontSize={tsize} letterSpacing="0.04em" fill={col}>
        {label}
      </text>
    );
    const tIn = i === 0 ? 1 : prog(frame, sb + 4, 10, EASE.enter);
    return (
      <g key={"bub" + i}>
        {lead > 0 && gone < 1 ? (
          <path d={`M${s0.x} ${s0.y} L${lerp(s0.x, b.to.x, lead)} ${lerp(s0.y, b.to.y, lead)}`} stroke={INK} strokeWidth={1.1} fill="none" opacity={1 - gone} />
        ) : null}
        {lead >= 1 && gone <= 0 ? <circle cx={b.to.x} cy={b.to.y} r={2.4} fill={INK} /> : null}
        <circle cx={b.c.x} cy={b.c.y} r={rs} fill={C.warm} stroke="none" />
        <circle cx={b.c.x} cy={b.c.y} r={rs} fill="none" stroke={INK} strokeWidth={1.6} {...(seg(0, ring) ?? {})} transform={`rotate(-90 ${b.c.x} ${b.c.y})`} />
        <clipPath id={`w04-bt${i}`}>
          <rect x={b.c.x - BUB_R} y={b.c.y - BUB_R * 0.8 + (1 - tIn) * BUB_R * 1.4} width={BUB_R * 2} height={BUB_R * 1.6} />
        </clipPath>
        <g clipPath={`url(#w04-bt${i})`} opacity={1 - gone}>
          {txt(INK)}
        </g>
        {fill > 0 ? (
          <g>
            <circle cx={b.c.x} cy={b.c.y} r={rs * Math.min(1, fill)} fill={INK} />
            <clipPath id={`w04-bf${i}`}>
              <circle cx={b.c.x} cy={b.c.y} r={rs * Math.min(1, fill)} />
            </clipPath>
            <g clipPath={`url(#w04-bf${i})`} opacity={1 - gone}>
              {txt(C.warm)}
            </g>
          </g>
        ) : null}
      </g>
    );
  });

  // ---------------- seats (chair symbols, facing the stage)
  const chairs: React.ReactNode[] = [];
  for (const row of ven.rows)
    for (const s of row.seats) {
      const g = liftU(s.p.y, 8);
      if (g >= 1) continue;
      const ang = (-s.th * 180) / Math.PI;
      chairs.push(
        <rect key={"ch" + s.i} x={-6.5} y={-4.5} width={13} height={10} rx={2.4} transform={`translate(${s.p.x} ${s.p.y}) rotate(${ang}) scale(${1 - g})`} />,
      );
    }

  // ---------------- crowd: graphite traces from the doors on, and the people
  const trails: React.ReactNode[] = [];
  const dots: React.ReactNode[] = [];
  const r = ven.agentR;
  const trailFade = prog(frame, liftAt, B(1.4), EASE.exit);
  for (let i = 0; i < n; i++) {
    const p0 = ph(sf, i);
    if (p0 === PHASE.off) continue;
    const seatF = sim.seatF[i];
    const seated = seatF >= 0 && seatF <= sf;
    // trace: from the moment the doors open (or the agent arrives) to now / its seat
    const t1 = seated ? seatF : sf;
    let t0 = Math.max(doorsSF, sim.spawnF[i]);
    while (t0 < t1 && sim.pos[(t0 * n + i) * 2 + 1] > HALL.y1 - 6) t0 += 2;
    if (t1 - t0 >= 2 && trailFade < 1) {
      let d = "";
      for (let f = t0; f <= t1; f += 2) {
        const q = P(f, i);
        d += (d ? "L" : "M") + q.x.toFixed(1) + " " + q.y.toFixed(1);
      }
      const q = P(t1, i);
      d += "L" + q.x.toFixed(1) + " " + q.y.toFixed(1);
      trails.push(<path key={"t" + i} d={d} />);
    }
    let q: Pt;
    let k = 1;
    if (seated) {
      q = P(seatF, i);
      const df = sf - seatF;
      k = 1 + 0.4 * Math.exp(-df / 3) * Math.sin(Math.min(Math.PI, df * 0.9));
    } else {
      // before the doors open, and for a few frames after, smooth the press; once moving, read it straight
      const a = clamp01((sf - doorsSF - 2) / 6);
      const s1 = Ps(sf, i), s2 = P(sf, i);
      q = { x: lerp(s1.x, s2.x, a), y: lerp(s1.y, s2.y, a) };
    }
    // as the house goes dark the people go too, front rows first (latecomers still walking last)
    const out = prog(frame, liftY(q.y) + 4, 10, EASE.exit);
    if (out >= 1) continue;
    dots.push(<circle key={"d" + i} cx={q.x} cy={q.y} r={r * k * (1 - out)} />);
  }

  // ---------------- walls, stage, doors
  const walls = ven.walls.filter((w) => w.t > 3);
  const stageGone = liftU(STAGE.back + 40);
  const stageFront = (() => {
    const a0 = Math.atan2(STAGE.back - O.y, -STAGE_X), a1 = Math.atan2(STAGE.back - O.y, STAGE_X);
    const p0 = { x: O.x + STAGE_R * Math.cos(a0), y: O.y + STAGE_R * Math.sin(a0) };
    const p1 = { x: O.x + STAGE_R * Math.cos(a1), y: O.y + STAGE_R * Math.sin(a1) };
    return { p0, p1, d: `M${p0.x} ${p0.y} A${STAGE_R} ${STAGE_R} 0 0 0 ${p1.x} ${p1.y}` };
  })();
  const aisleLines = [-AISLE_ANG, AISLE_ANG].map((a, i) => {
    const r0 = STAGE_R + 34, r1 = ROW0 + (ROWS - 1) * ROW_PITCH + 30;
    const g = liftU(O.y + r0);
    if (g >= 1) return null;
    return (
      <line key={"ai" + i} x1={O.x + r0 * Math.sin(a)} y1={O.y + r0 * Math.cos(a)} x2={O.x + r1 * Math.sin(a)} y2={O.y + r1 * Math.cos(a)} stroke={C.violet200} strokeWidth={1} strokeDasharray="14 5 2 5" opacity={1 - g} />
    );
  });

  // ---------------- header: show clock, cue light, the call
  // the clock stops ticking once the header leaves, so no new second rolls in during the exit
  const tick = Math.floor(Math.max(0, Math.min(frame, T.headerOut - 1)) / 30);
  const tickU = prog(frame - tick * 30, 0, 7, EASE.enter);
  const now = clockAt(CLOCK0 + tick), before = clockAt(CLOCK0 + tick - 1);
  const hdrOut = prog(frame, T.headerOut, 10, EASE.exit);
  const dsz = TYPE.display.size;
  const digitW = dsz * 0.6, colonW = dsz * 0.27;
  let cx = SAFE.side - 22;
  const clockChars = [...now].map((ch, j) => {
    const w = ch === ":" ? colonW : digitW;
    const node = (
      <ClockChar key={"ck" + j} id={`w04-ck${j}`} prev={tick > 0 ? before[j] : ch} next={ch} u={tick > 0 ? tickU : 1} x={cx} y={HDR.clock} w={w} size={dsz} exitU={prog(frame, T.headerOut + j, 10, EASE.exit)} color={INK} />
    );
    cx += w;
    return node;
  });

  // the cue light: ON at standby (blinks on the beat while it waits), OFF on the GO; back ON for the last call
  let lightOn = 0;
  let lightPop = 0;
  CUES.forEach((c, i) => {
    const sb = i === 0 ? -40 : c.standby;
    if (frame >= sb && frame < c.go) {
      const since = frame - sb;
      const blink = i === 0 ? (frame % B(1)) < 10 || frame < 2 : since < 9 || since > 12;
      lightOn = blink ? 1 : 0;
      lightPop = Math.max(lightPop, contactSquash(frame, sb + 1, 3));
    }
  });
  const goFlash = CUES.reduce((a, c) => Math.max(a, contactSquash(frame, c.go, 3)), 0);
  const relight = B(27.5) - 12; // the light comes on for the last call and hops into the line's full stop
  const lineLayout = layoutText(["You will never", "hear the call."], "h1", SAFE.side, 424, { stop: "dot" });
  const stop = lineLayout.stop!;
  const hopA = relight + 4, hopB = B(27.5) + 3;
  const ecT = endCardTimes(T.end, 30);
  const heroDepart = T.end[2] - 20;
  const endOn = frame >= Math.min(ecT.strokesStart, heroDepart) - 1;
  let light: React.ReactNode = null;
  if (!endOn) {
    if (frame < relight) {
      const on = lightOn;
      const sq = 0.28 * lightPop + 0.22 * goFlash;
      const rr = LIGHT.r * (1 - hdrOut * 0.0);
      const opa = 1 - prog(frame, T.headerOut - 4, 8, EASE.exit) * (on ? 0 : 1);
      light = (
        <g opacity={opa}>
          <circle cx={LIGHT.x} cy={LIGHT.y} r={rr - 1} fill="none" stroke={C.blue} strokeWidth={2} />
          {on ? <ellipse cx={LIGHT.x} cy={LIGHT.y + sq * rr * 0.5} rx={rr * (1 + 0.75 * sq)} ry={rr * (1 - sq)} fill={C.blue} /> : null}
        </g>
      );
    } else {
      const on = prog(frame, relight, 6, EASE.overshoot);
      const m = matchDot(frame, 30, { x: LIGHT.x, y: LIGHT.y, r: LIGHT.r }, stop, hopA, hopB, 90);
      const q = frame >= hopB ? 0.3 * contactSquash(frame, hopB, 3) + 0.25 * settle(frame, hopB + 3, 30) : 0;
      light =
        frame < hopA ? (
          <circle cx={LIGHT.x} cy={LIGHT.y} r={LIGHT.r * on} fill={C.blue} />
        ) : frame < hopB ? (
          <ellipse cx={m.x + m.xf.x} cy={m.y + m.xf.y} rx={m.r * m.xf.sx} ry={m.r * m.xf.sy} fill={C.blue} />
        ) : (
          <ellipse cx={stop.x} cy={stop.y + q * stop.r} rx={stop.r * (1 + 0.75 * q)} ry={stop.r * (1 - q)} fill={C.blue} />
        );
    }
  }

  // cue rows
  const cueRows: React.ReactNode[] = [];
  CUES.forEach((c, i) => {
    const sb = i === 0 ? -40 : c.standby;
    const nextSb = i < CUES.length - 1 ? CUES[i + 1].standby : T.headerOut;
    cueRows.push(
      <Label key={"cl" + i} text={`${c.q} · ${c.dept}`} x={SAFE.side} baseline={HDR.cueLabel} frame={frame} reveal={{ start: sb, dur: 10 }} exit={{ start: nextSb - 2, dur: 8 }} />,
      <TextBlock key={"ct" + i} layout={layoutText([c.text], "h3", SAFE.side - 2, HDR.cueText)} frame={frame} color={INK} reveal={{ start: sb + 2, dur: 12 }} exit={{ start: nextSb, dur: 9 }} />,
      <Label key={"cs" + i} text="Standby" anchor="end" x={1080 - SAFE.side} baseline={HDR.cueLabel} frame={frame} color={C.blue} reveal={{ start: sb, dur: 8 }} exit={{ start: c.go - 1, dur: 5 }} />,
      <Label key={"cg" + i} text="Go" anchor="end" x={1080 - SAFE.side} baseline={HDR.cueLabel} frame={frame} reveal={{ start: c.go + 4, dur: 8 }} exit={{ start: nextSb - 2, dur: 7 }} />,
    );
  });

  return (
    <AbsoluteFill style={{ background: C.warm }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <Hatch id="w04-hatch" gap={5.5} w={0.9} />
          <Hatch id="w04-hatch-fine" gap={3.6} w={0.7} />
          <Hatch id="w04-hatch-stage" gap={9} w={0.7} color={C.violet200} angle={-45} />
          <filter id="w04-paper" x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={11} result="n" />
            <feColorMatrix type="matrix" values="0 0 0 0 0.16  0 0 0 0 0.05  0 0 0 0 0.43  0 0 0 -1.1 0.62" />
          </filter>
          <filter id="w04-fibre" x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.012 0.05" numOctaves={3} seed={4} />
            <feColorMatrix type="matrix" values="0 0 0 0 0.55  0 0 0 0 0.48  0 0 0 0 0.35  0 0 0 -0.9 0.5" />
          </filter>
        </defs>

        {/* paper: grain and long fibres, from the medium itself */}
        <rect x={0} y={0} width={1080} height={1920} filter="url(#w04-fibre)" opacity={0.18} />
        <rect x={0} y={0} width={1080} height={1920} filter="url(#w04-paper)" opacity={0.22} />

        <g transform={camXf}>
          {/* stage: a lens of fine hatch under the front edge (double pen line) */}
          {stageGone < 1 ? (
            <g opacity={1 - stageGone}>
              <path d={`${stageFront.d} L${stageFront.p0.x} ${stageFront.p0.y} Z`} fill="url(#w04-hatch-stage)" stroke="none" />
              <path d={stageFront.d} fill="none" stroke={INK} strokeWidth={1.6} />
              <text x={540} y={STAGE.back + 96} textAnchor="middle" fontFamily={FONT_STACK} fontWeight={500} fontSize={18} letterSpacing="0.32em" fill={INK}>
                STAGE
              </text>
            </g>
          ) : null}
          {aisleLines}

          {/* house downlights (overhead) */}
          <g>{fixtures}</g>

          {/* chairs */}
          <g fill="none" stroke={C.violet400} strokeWidth={0.9}>
            {chairs}
          </g>

          {/* graphite traces of every walk since the doors */}
          <g fill="none" stroke={INK} strokeOpacity={0.14 * (1 - trailFade)} strokeWidth={1} strokeLinejoin="round" strokeLinecap="round">
            {trails}
          </g>

          {/* walls */}
          <g stroke={INK} strokeWidth={1.5} fill="none" strokeLinecap="square">
            {walls.map((w, i) => (
              <WallShape key={"w" + i} a={w.a} b={w.b} t={w.t} gone={prog(frame, liftY(Math.min(w.a.y, w.b.y)) + 2, 14, EASE.exit)} />
            ))}
          </g>
          <g stroke={INK} fill="none" strokeLinecap="round">
            {ven.entrances.map((e, i) => (
              <DoorLeaves key={"e" + i} c={e.c} w={e.w} n={e.n} u={e.u} open={doorOpen(i)} keep={1 - prog(frame, liftY(e.c.y), 10, EASE.exit)} />
            ))}
          </g>

          {/* the plot: PA, LED wall, lectern */}
          <g>{arcs}</g>
          <g>{speakers}</g>
          {led}
          {lectern}
          {foh}

          {/* the crowd */}
          <g fill={INK}>{dots}</g>

          {/* the calls, marked on the plan */}
          <g>{bubbles}</g>
        </g>

        {/* header (screen space): show clock + cue light, the call */}
        <Label text="Show call · 01" x={SAFE.side} baseline={HDR.labels} frame={frame} reveal={{ start: -40, dur: 10 }} exit={{ start: T.headerOut, dur: 8 }} />
        <Label text="Doors 19:30" anchor="end" x={1080 - SAFE.side} baseline={HDR.labels} frame={frame} reveal={{ start: -40, dur: 10 }} exit={{ start: T.headerOut + 2, dur: 8 }} />
        <g>{clockChars}</g>
        <g>{cueRows}</g>
        <TextBlock layout={lineLayout} frame={frame} color={INK} reveal={{ start: T.line, stagger: 4, dur: 14, by: "line" }} exit={{ start: T.lineOut, stagger: 3, dur: 10 }} />
        {light}
        {endOn ? <EndCard frame={frame} fps={30} beats={T.end} heroFrom={{ x: stop.x, y: stop.y, r: stop.r }} heroDepart={heroDepart} /> : null}
      </svg>
    </AbsoluteFill>
  );
};
