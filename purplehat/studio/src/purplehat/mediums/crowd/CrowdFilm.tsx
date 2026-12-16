/**
 * PheMedium_crowd: "We compose experiences." told as an architect's movement score.
 *
 * A venue plan drafts itself in fine violet technical-pen lines on paper. The crowd waits outside; the entrance
 * doors swing open and several hundred delegates (dots) pour in, queue at the scan gates, split into three halls
 * and find their seats without a single collision (ORCA, see ./sim.ts). Every step leaves a graphite trace on the
 * sheet. One blue dot is you: you arrive last and take the last seat. Then the partitions fold away and the
 * seating density of the three halls reads as one figure: the PhE mark. The camera pulls back, the drawing lifts
 * off the paper, the master strokes ink over the crowd and the end card resolves.
 */
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { SAFE, snap } from "../../../phe/Layout";
import { GEOMETRY, PheLogo, placeLogo, restPose, type LogoPlace } from "../../../phe/Logo";
import { Label, TextBlock, layoutText, usePheFont } from "../../../phe/Type";
import { EASE, clamp01, hopPx, prog, settle, contactSquash } from "../../../phe/motion";
import { PHASE, simulate, venueHorizontal, venueVertical, type SimResult, type Venue } from "./sim";
import { B, FOLLOW, SIM, SIM_OFFSET, T, TOTAL } from "./timeline";

export const CROWD_FRAMES = TOTAL;

// ------------------------------------------------------------------ data (memoised per orientation)

const cache: Partial<Record<"v" | "h", SimResult>> = {};
export function crowdSim(o: "v" | "h"): SimResult {
  if (!cache[o]) {
    const geo = { strokes: GEOMETRY.strokes, dots: GEOMETRY.dots, width: GEOMETRY.width };
    const venue = o === "v" ? venueVertical(geo) : venueHorizontal(geo);
    cache[o] = simulate(venue, { frames: TOTAL + SIM_OFFSET + 2, ...SIM[o] });
  }
  return cache[o]!;
}

// ------------------------------------------------------------------ layout of the end card per orientation

function endLayout(o: "v" | "h") {
  if (o === "v") {
    const place = placeLogo("primary", { width: 600, left: SAFE.side, top: 560 });
    const tagBaseline = snap(place.y + place.h + place.clear * 2.3 + 76 * 0.7);
    const urlBaseline = snap(1920 - SAFE.bottom - 56);
    return { place, tag: ["We compose", "experiences."], tagBaseline, urlBaseline, W: 1080, H: 1920 };
  }
  // the lockup and the one-line tagline sit as one left-aligned block, centred on the frame
  const place = placeLogo("primary", { width: 560, left: 548, top: 236, frameW: 1920, frameH: 1080 });
  const tagBaseline = snap(place.y + place.h + place.clear * 2.0 + 76 * 0.7);
  return { place, tag: ["We compose experiences."], tagBaseline, urlBaseline: snap(1080 - 120), W: 1920, H: 1080 };
}

// ------------------------------------------------------------------ helpers

const INK = C.violet;
const LIGHT = C.violet200;
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
/** a stroke drawn along its own length: 0..1 */
/** progress that draws on, then (optionally) undraws from its start */
const onOff = (f: number, a: number, dur: number, off?: number, offDur = 14) => {
  const on = prog(f, a, dur, EASE.pen);
  if (off === undefined) return { from: 0, to: on };
  const gone = prog(f, off, offDur, EASE.exit);
  return { from: gone, to: on };
};
const seg = (r: { from: number; to: number }) =>
  r.to - r.from <= 0.0005 ? null : r.from <= 0 && r.to >= 1 ? {} : { pathLength: 1, strokeDasharray: `${Math.max(0, r.to - r.from)} 2`, strokeDashoffset: -r.from };

type Pt = { x: number; y: number };

// ------------------------------------------------------------------ the plan

const Hatch: React.FC<{ id: string; gap?: number; color?: string; w?: number }> = ({ id, gap = 5.5, color = INK, w = 0.9 }) => (
  <pattern id={id} patternUnits="userSpaceOnUse" width={gap} height={gap} patternTransform="rotate(45)">
    <line x1={0} y1={0} x2={0} y2={gap} stroke={color} strokeWidth={w} />
  </pattern>
);

/** a thick wall: hatched poché between two pen lines; the hatch follows the pen in */
const WallShape: React.FC<{ a: Pt; b: Pt; t: number; r: { from: number; to: number }; i: number }> = ({ a, b, t, r, i }) => {
  const dx = b.x - a.x, dy = b.y - a.y;
  const L = Math.hypot(dx, dy);
  const ang = (Math.atan2(dy, dx) * 180) / Math.PI;
  const s = seg(r);
  if (s === null) return null;
  const h = t / 2;
  const fillTo = clamp01((r.to - 0.08) / 0.92), fillFrom = r.from;
  return (
    <g transform={`translate(${a.x} ${a.y}) rotate(${ang})`}>
      {fillTo > fillFrom ? <rect x={-h + fillFrom * (L + t)} y={-h} width={(fillTo - fillFrom) * (L + t)} height={t} fill="url(#crowd-hatch)" /> : null}
      <path d={`M${-h} ${-h} H${L + h}`} {...s} />
      <path d={`M${L + h} ${h} H${-h}`} {...(seg({ from: 1 - r.to, to: 1 - r.from }) ?? { opacity: 0 })} />
      {r.to > 0.98 && r.from < 0.02 ? (
        <>
          <path d={`M${-h} ${-h} V${h}`} />
          <path d={`M${L + h} ${-h} V${h}`} />
        </>
      ) : null}
      <title>{i}</title>
    </g>
  );
};

/** double door: two leaves hinged at the jambs, swinging to the n side; arcs show the swing */
const DoorLeaves: React.FC<{ c: Pt; w: number; n: Pt; u: Pt; open: number; vis: { from: number; to: number }; pw: (w: number) => number }> = ({ c, w, n, u, open, vis, pw }) => {
  const s = seg(vis);
  if (s === null) return null;
  const leaf = w / 2;
  const out: React.ReactNode[] = [];
  for (const side of [-1, 1]) {
    const hinge = { x: c.x + side * u.x * leaf, y: c.y + side * u.y * leaf };
    const closedDir = { x: -side * u.x, y: -side * u.y };
    const th = (open * Math.PI) / 2;
    const dir = { x: closedDir.x * Math.cos(th) + n.x * Math.sin(th), y: closedDir.y * Math.cos(th) + n.y * Math.sin(th) };
    const tip = { x: hinge.x + dir.x * leaf, y: hinge.y + dir.y * leaf };
    const closedTip = { x: hinge.x + closedDir.x * leaf, y: hinge.y + closedDir.y * leaf };
    const sweep = (closedDir.x * n.y - closedDir.y * n.x) > 0 ? 1 : 0;
    out.push(<path key={"l" + side} d={`M${hinge.x} ${hinge.y} L${tip.x} ${tip.y}`} strokeWidth={pw(1.7)} {...s} />);
    if (open > 0.02)
      out.push(<path key={"a" + side} d={`M${closedTip.x} ${closedTip.y} A${leaf} ${leaf} 0 0 ${sweep} ${tip.x} ${tip.y}`} strokeWidth={pw(0.8)} stroke={C.violet400} opacity={vis.from > 0 ? 1 - vis.from : 1} />);
  }
  return <g>{out}</g>;
};

/** the operable partition between two halls: hatched panels that fold like an accordion into a stack at the top */
const Partition: React.FC<{ x: number; y0: number; y1: number; draw: number; fold: number; lift: number; pw: (w: number) => number }> = ({ x, y0, y1, draw, fold, lift, pw }) => {
  const n = 10;
  const pl = (y1 - y0) / n;
  const w = 8;
  const fe = fold;
  // accordion: each panel turns by +-theta about its own centre while the pitch closes up towards the top
  const theta = (78 * Math.PI) / 180 * fe;
  const pitch = lerp(pl, pl * Math.cos(theta) + w * 0.4, fe);
  const panels: React.ReactNode[] = [];
  const gone = lift;
  for (let i = 0; i < n; i++) {
    const appear = clamp01(draw * (n + 3) - i);
    if (appear <= 0 || gone >= 1) continue;
    const cy = y0 + pitch * (i + 0.5);
    const ang = (theta * 180) / Math.PI * (i % 2 ? 1 : -1);
    panels.push(
      <g key={i} transform={`translate(${x} ${cy}) rotate(${ang})`} opacity={1 - gone}>
        <rect x={-w / 2} y={(-pl / 2) * appear} width={w} height={pl * appear - 1.5} fill="url(#crowd-hatch-fine)" stroke={INK} strokeWidth={pw(1.1)} />
      </g>,
    );
  }
  return (
    <g>
      {/* ceiling track: dashed, overhead */}
      <path d={`M${x} ${y0} V${y1}`} stroke={LIGHT} strokeWidth={pw(0.8)} fill="none" strokeDasharray={`${pw(8)} ${pw(5)}`} opacity={(1 - gone) * (draw > 0 ? 1 : 0)} />
      {panels}
    </g>
  );
};

// ------------------------------------------------------------------ the film

export const CrowdFilm: React.FC<{ orient?: "v" | "h" }> = ({ orient = "v" }) => {
  const frame = useCurrentFrame();
  usePheFont();
  const sim = useMemo(() => crowdSim(orient), [orient]);
  const ven = sim.venue;
  const end = useMemo(() => endLayout(orient), [orient]);
  const sf = Math.min(sim.frames - 1, frame + SIM_OFFSET);
  const n = sim.n;
  const P = (f: number, i: number) => ({ x: sim.pos[(f * n + i) * 2], y: sim.pos[(f * n + i) * 2 + 1] });
  const ph = (f: number, i: number) => sim.phase[f * n + i];

  // ---------------- camera: a slow settle during the flow, then a dolly to the end-card framing
  const markCW = { x: ven.mark.x + 219.5 * ven.mark.k, y: ven.mark.y + 80 * ven.mark.k };
  const placeC = { x: end.place.x + 219.5 * end.place.k, y: end.place.y + 80 * end.place.k };
  const camStart = orient === "v" ? { s: 1.06, fw: { x: 540, y: 1000 }, fs: { x: 540, y: 960 } } : { s: 1.14, fw: { x: 960, y: 560 }, fs: { x: 960, y: 540 } };
  const camPlan = orient === "v" ? { s: 1.0, fw: { x: 540, y: 960 }, fs: { x: 540, y: 960 } } : { s: 1.1, fw: { x: 960, y: 528 }, fs: { x: 960, y: 540 } };
  const camEnd = { s: end.place.k / ven.mark.k, fw: markCW, fs: placeC };
  const u1 = prog(frame, 0, T.partitions, EASE.travel);
  const u2 = prog(frame, T.dolly, T.dollyDur, EASE.travel);
  // in the middle of the flow the camera finds you in the crowd and walks with you, then lets go for the reveal
  const FOL = FOLLOW[orient];
  const uF = prog(frame, FOL.in, 44, EASE.travel) * (1 - prog(frame, FOL.out, 50, EASE.travel));
  const youAt = (f: number) => {
    const ff = Math.max(sim.spawnF[sim.you] - SIM_OFFSET, Math.min(T.youLand - 16, f));
    return P(Math.max(0, Math.min(sim.frames - 1, ff + SIM_OFFSET)), sim.you);
  };
  let fx = 0, fy = 0, wsum = 0;
  for (let k = -12; k <= 12; k++) {
    const w = 1 - Math.abs(k) / 13;
    const q = youAt(frame + k);
    fx += q.x * w;
    fy += q.y * w;
    wsum += w;
  }
  const follow = { x: fx / wsum, y: fy / wsum };
  const base = {
    s: lerp(camStart.s, camPlan.s, u1),
    fw: { x: lerp(camStart.fw.x, camPlan.fw.x, u1), y: lerp(camStart.fw.y, camPlan.fw.y, u1) },
    fs: { x: lerp(camStart.fs.x, camPlan.fs.x, u1), y: lerp(camStart.fs.y, camPlan.fs.y, u1) },
  };
  const mid = {
    s: lerp(base.s, FOL.s, uF),
    fw: { x: lerp(base.fw.x, follow.x, uF), y: lerp(base.fw.y, follow.y, uF) },
    fs: { x: lerp(base.fs.x, FOL.fs.x, uF), y: lerp(base.fs.y, FOL.fs.y, uF) },
  };
  const cam = {
    s: lerp(mid.s, camEnd.s, u2),
    fw: { x: lerp(mid.fw.x, camEnd.fw.x, u2), y: lerp(mid.fw.y, camEnd.fw.y, u2) },
    fs: { x: lerp(mid.fs.x, camEnd.fs.x, u2), y: lerp(mid.fs.y, camEnd.fs.y, u2) },
  };
  const camXf = `translate(${cam.fs.x} ${cam.fs.y}) scale(${cam.s}) translate(${-cam.fw.x} ${-cam.fw.y})`;
  /** pen widths stay constant on screen while the camera moves */
  const pw = (w: number) => w / cam.s;

  // ---------------- the drawing lifts off: everything undraws in reverse order over the dolly
  const liftAt = T.dolly + 2;

  // ---------------- grid lines (centre lines through the columns)
  const xs = [...new Set(ven.columns.map((c) => Math.round(c.x)))].sort((a, b) => a - b);
  const ys = [...new Set(ven.columns.map((c) => Math.round(c.y)))].sort((a, b) => a - b);
  const bb = { x0: ven.ballroom.x0 - 40, x1: ven.ballroom.x1 + 40, y0: ven.ballroom.y0 - 40, y1: ven.foyer.y1 + 40 };

  // ---------------- doors
  const entOpen = orient === "v" || true ? clamp01(prog(frame, T.entranceOpen, 14, EASE.overshoot)) : 0;
  const hallOpen = prog(frame, T.hallDoorsOpen, 12, EASE.overshoot);

  // ---------------- agents
  const you = sim.you;
  const youSeat = ven.seats[sim.seat[you]]?.p ?? ven.seats.find((s) => s.special === "E")!.p;
  const hopF0 = T.youLand - 16;
  const youPos = (f: number): { x: number; y: number; sx: number; sy: number } => {
    if (f < hopF0) {
      const p = P(Math.min(sim.frames - 1, f + SIM_OFFSET), you);
      return { ...p, sx: 1, sy: 1 };
    }
    const p0 = P(Math.min(sim.frames - 1, hopF0 + SIM_OFFSET), you);
    if (f < T.youLand) {
      const h = hopPx(f, hopF0, T.youLand, p0.x, p0.y, youSeat.x, youSeat.y, 70, 30);
      return { x: h.x, y: h.y, sx: h.sx, sy: h.sy };
    }
    const q = 0.35 * contactSquash(f, T.youLand, 3) + 0.25 * settle(f, T.youLand + 3, 30);
    return { x: youSeat.x, y: youSeat.y, sx: 1 + 0.75 * q, sy: 1 - q };
  };

  // trails: graphite traces, sampled every 2 frames; they rewind into each seat as the drawing lifts
  const trails: React.ReactNode[] = [];
  const dots: React.ReactNode[] = [];
  const r = ven.agentR;
  const rewind = (i: number) => prog(frame, T.partitions + 6 + ((i * 7) % 13), B(1.5), EASE.travel);
  for (let i = 0; i < n; i++) {
    if (ph(sf, i) === PHASE.off) continue;
    const s0 = Math.max(0, sim.spawnF[i]);
    const isYou = i === you;
    const s1 = isYou ? Math.min(sf, hopF0 + SIM_OFFSET) : sim.seatF[i] >= 0 && sim.seatF[i] <= sf ? sim.seatF[i] : sf;
    const rw = rewind(i);
    const a0 = Math.round(lerp(s0, s1, rw));
    if (s1 - a0 >= 2) {
      let d = "";
      for (let f = a0; f <= s1; f += 2) {
        const p = P(f, i);
        d += (d ? "L" : "M") + p.x.toFixed(1) + " " + p.y.toFixed(1);
      }
      const pe = P(s1, i);
      d += "L" + pe.x.toFixed(1) + " " + pe.y.toFixed(1);
      if (isYou && frame >= hopF0) {
        // the hop itself, as a pen arc
        for (let f = hopF0; f <= Math.min(frame, T.youLand); f += 1) {
          const q = youPos(f);
          d += "L" + q.x.toFixed(1) + " " + q.y.toFixed(1);
        }
      }
      trails.push(
        <path key={i} d={d} fill="none" stroke={isYou ? C.blue : INK} strokeOpacity={isYou ? 0.9 : 0.15} strokeWidth={pw(isYou ? 1.5 : 1)} strokeLinejoin="round" strokeLinecap="round" />,
      );
    }
    if (isYou) continue;
    const p = P(sf, i);
    const seated = sim.seatF[i] >= 0 && sim.seatF[i] <= sf;
    let k = 1;
    if (seated) {
      const df = sf - sim.seatF[i];
      k = 1 + 0.45 * Math.exp(-df / 3) * Math.sin(Math.min(Math.PI, df * 0.9));
    }
    const isDotP = i === sim.dotAgents.P, isDoth = i === sim.dotAgents.h;
    if (isDotP || isDoth) continue; // drawn with the logo dots below
    dots.push(<circle key={i} cx={p.x} cy={p.y} r={r * k} />);
  }

  // ---------------- logo dots: P and h delegates bloom into the mark's dots, you become the E dot
  const lp: LogoPlace = placeLogo("primary", { k: ven.mark.k, left: ven.mark.x, top: ven.mark.y, frameW: ven.W, frameH: ven.H });
  const bloom = (id: "P" | "h", agent: number, at: number) => {
    const d = lp.dot(id);
    const seated = sim.seatF[agent] >= 0 && sim.seatF[agent] <= sf;
    const p = seated ? { x: d.x, y: d.y } : P(sf, agent);
    if (agent < 0 || ph(sf, agent) === PHASE.off) return null;
    const g = prog(frame, at - 2, 10, EASE.overshoot);
    const rr = lerp(r, d.r, g);
    const q = 0.3 * contactSquash(frame, at + 6, 3);
    const blue = frame >= at - 2;
    return <ellipse key={id} cx={p.x} cy={p.y} rx={rr * (1 + 0.75 * q)} ry={rr * (1 - q)} fill={blue ? C.blue : INK} />;
  };
  const yp = youPos(frame);
  const showYou = ph(sf, you) !== PHASE.off;
  const eD = lp.dot("E");
  const eg = prog(frame, T.dotE - 2, 10, EASE.overshoot);
  const youR = lerp(r * 1.25, eD.r, eg);
  const eq = 0.3 * contactSquash(frame, T.dotE + 6, 3);

  // ---------------- master strokes ink over the crowd
  const pose = restPose();
  const sOrder: [string, number, number][] = [["P", 0, 0.42], ["h-stem", 0.22, 0.5], ["h-arch", 0.36, 0.66], ["E-top", 0.48, 0.74], ["E-bowl", 0.56, 1]];
  for (const [id, a, b] of sOrder) {
    const u = EASE.pen(clamp01((frame - T.strokes - a * T.strokesDur) / ((b - a) * T.strokesDur)));
    (pose.strokes as Record<string, [number, number]>)[id] = [0, u];
  }
  for (const id of ["P", "h", "E"] as const) pose.dots[id] = { ...pose.dots[id], o: 0 };
  const wu = prog(frame, T.word, 16, "enter");
  pose.word = { y: 46 * (1 - wu), o: wu > 0 ? 1 : 0 };
  const strokesOn = frame >= T.strokes;
  // after the bloom the real logo dots take over (identical geometry), so the end card is the master artwork
  const handover = frame >= T.dotE + 14;
  if (handover) for (const id of ["P", "h", "E"] as const) pose.dots[id] = { x: 0, y: 0, sx: 1, sy: 1, o: 1 };

  // ---------------- the plan drawing (draft-on timings)
  const D = (i: number, n0: number, base: number, span: number) => base + (span * i) / Math.max(1, n0);
  const liftR = (i: number, n0: number) => liftAt + Math.round((B(0.8) * (n0 - 1 - i)) / Math.max(1, n0));

  const walls = ven.walls.filter((w) => w.t > 3);
  const ropes = ven.walls.filter((w) => w.t <= 3);
  const fold = prog(frame, T.partitions, B(1.25), EASE.overshoot);

  // seat grid (hex) stamped in, row by row
  const rowH = (ven.grid.s * Math.sqrt(3)) / 2;
  const stamp = prog(frame, 8, 34, EASE.enter);
  const gridGone = prog(frame, liftAt, B(1.2), EASE.exit);

  const label = (L: Venue["labels"][number], i: number) => {
    const at = 18 + i * 3;
    // labels sink into their masks while the camera walks with you (they would leave the safe zones)
    const rise = Math.max(1 - prog(frame, at, 14, "enter"), uF);
    const fall = prog(frame, liftAt + i * 2, 10, "exit");
    const rr = fall > 0 ? -fall : rise;
    if (Math.abs(rr) >= 1) return null;
    const size = 19;
    const tr = lerp(0.24, 0.42, rise > 0 ? rise : 0);
    return (
      <g key={"lab" + i} clipPath={`url(#crowd-lab-${i})`}>
        <defs>
          <clipPath id={`crowd-lab-${i}`}>
            <rect x={L.p.x - 300} y={L.p.y - size} width={600} height={size * 1.3} />
          </clipPath>
        </defs>
        <text x={L.p.x} y={L.p.y + rr * size * 1.3} fontFamily={FONT_STACK} fontSize={size} fontWeight={500} letterSpacing={`${tr}em`} textAnchor={L.anchor ?? "start"} fill={INK}>
          {L.text}
        </text>
      </g>
    );
  };

  // gate cabinets + flaps
  const gates = ven.gates.map((g, gi) => {
    const at = D(gi, ven.gates.length, 10, 16);
    const a = prog(frame, at, 8, EASE.overshoot);
    const out = clamp01(1 - prog(frame, liftAt + gi, 10, EASE.exit));
    if (a <= 0 || out <= 0) return null;
    // flap opens while someone scans here
    let open = 0;
    for (let i = 0; i < n; i++) {
      const s = sim.scanF[i];
      if (s >= 0 && ven.gates[gi] && sf >= s && sf < s + 7) {
        // only the agent at this gate
        const p = P(s, i);
        if (Math.abs(p.x - g.p.x) < 12 && Math.abs(p.y - g.p.y) < 12) open = Math.max(open, Math.sin((Math.PI * (sf - s)) / 7));
      }
    }
    const half = (ven.gates.length > 1 ? Math.abs(ven.gates[1].p.x - ven.gates[0].p.x) : 50) / 2;
    const flapL = half - 8;
    return (
      <g key={"g" + gi} opacity={out} transform={`translate(${g.p.x} ${g.p.y}) scale(${a})`}>
        {[-1, 1].map((sd) => (
          <g key={sd}>
            <line x1={sd * (half - 2)} y1={0} x2={sd * (half - 2) - sd * flapL * Math.cos(open * 1.3)} y2={-flapL * Math.sin(open * 1.3)} stroke={INK} strokeWidth={pw(1.2)} />
          </g>
        ))}
      </g>
    );
  });
  const cabinets = ven.gates.length
    ? (() => {
        const half = (ven.gates.length > 1 ? Math.abs(ven.gates[1].p.x - ven.gates[0].p.x) : 50) / 2;
        const xs2 = [ven.gates[0].p.x - half, ...ven.gates.map((g) => g.p.x + half)];
        return xs2.map((x, i) => {
          const at = D(i, xs2.length, 8, 16);
          const a = prog(frame, at, 9, EASE.overshoot);
          const out = clamp01(1 - prog(frame, liftAt + i, 10, EASE.exit));
          if (a <= 0 || out <= 0) return null;
          const y = ven.gates[0].p.y;
          return <rect key={"cab" + i} x={x - 4.5} y={y - 15} width={9} height={28 * a} rx={4.5} fill={C.warm} stroke={INK} strokeWidth={pw(1.2)} opacity={out} />;
        });
      })()
    : null;

  // rope posts every ~40 px along each lane rope
  const posts: React.ReactNode[] = [];
  ropes.forEach((w, ri) => {
    const L = Math.hypot(w.b.x - w.a.x, w.b.y - w.a.y);
    const m = Math.max(1, Math.round(L / 40));
    const at = D(ri, ropes.length, 12, 18);
    const rr = onOff(frame, at, 14, liftR(ri, ropes.length) - B(0.4), 12);
    const s = seg(rr);
    if (s === null) return;
    posts.push(<path key={"rope" + ri} d={`M${w.a.x} ${w.a.y + 14} L${w.b.x} ${w.b.y}`} stroke={C.violet400} strokeWidth={pw(0.8)} {...s} />);
    for (let k = 1; k <= m; k++) {
      const u = k / m;
      if (u > rr.to + 0.02 || u < rr.from) continue;
      posts.push(<circle key={`post${ri}-${k}`} cx={lerp(w.a.x, w.b.x, u)} cy={lerp(w.a.y + 14, w.b.y, u)} r={pw(2.6)} fill={INK} />);
    }
  });

  // canopy (overhead, dashed) outside the entrance, scale bar + north point in the margin
  const canopy = orient === "v" ? { x0: 250, y0: ven.foyer.y1, x1: 830, y1: ven.foyer.y1 + 96 } : null;
  const canopyR = onOff(frame, 22, 20, liftAt, 12);

  return (
    <AbsoluteFill style={{ background: C.warm }}>
      <svg width={ven.W} height={ven.H} viewBox={`0 0 ${ven.W} ${ven.H}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <Hatch id="crowd-hatch" gap={pw(5.5)} w={pw(0.9)} />
          <Hatch id="crowd-hatch-fine" gap={pw(3.5)} w={pw(0.7)} />
          <pattern id="crowd-seats" patternUnits="userSpaceOnUse" x={ven.grid.ox} y={ven.grid.oy} width={ven.grid.s} height={rowH * 2}>
            <circle cx={0} cy={0} r={2.1} fill="none" stroke={C.violet400} strokeWidth={pw(0.7)} />
            <circle cx={ven.grid.s} cy={0} r={2.1} fill="none" stroke={C.violet400} strokeWidth={pw(0.7)} />
            <circle cx={ven.grid.s / 2} cy={rowH} r={2.1} fill="none" stroke={C.violet400} strokeWidth={pw(0.7)} />
            <circle cx={0} cy={rowH * 2} r={2.1} fill="none" stroke={C.violet400} strokeWidth={pw(0.7)} />
            <circle cx={ven.grid.s} cy={rowH * 2} r={2.1} fill="none" stroke={C.violet400} strokeWidth={pw(0.7)} />
          </pattern>
          <filter id="crowd-paper" x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={11} result="n" />
            <feColorMatrix type="matrix" values="0 0 0 0 0.16  0 0 0 0 0.05  0 0 0 0 0.43  0 0 0 -1.1 0.62" />
          </filter>
          <filter id="crowd-fibre" x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.012 0.05" numOctaves={3} seed={4} />
            <feColorMatrix type="matrix" values="0 0 0 0 0.55  0 0 0 0 0.48  0 0 0 0 0.35  0 0 0 -0.9 0.5" />
          </filter>
        </defs>

        {/* paper: grain and long fibres, from the medium itself */}
        <rect x={0} y={0} width={ven.W} height={ven.H} filter="url(#crowd-fibre)" opacity={0.18} />
        <rect x={0} y={0} width={ven.W} height={ven.H} filter="url(#crowd-paper)" opacity={0.22} />

        <g transform={camXf}>
          {/* centre lines through the columns (dash-dot, light) */}
          <g stroke={LIGHT} strokeWidth={pw(0.8)} fill="none" strokeDasharray={`${pw(16)} ${pw(5)} ${pw(2)} ${pw(5)}`}>
            {xs.map((x, i) => {
              const rr = onOff(frame, i * 2 - 10, 22, liftR(i, xs.length + ys.length), 12);
              const p = rr.to - rr.from;
              if (p <= 0) return null;
              return <line key={"gx" + x} x1={x} x2={x} y1={bb.y0} y2={lerp(bb.y0, bb.y1, rr.to)} opacity={1 - rr.from} />;
            })}
            {ys.map((y, i) => {
              const rr = onOff(frame, i * 2 - 6, 22, liftR(xs.length + i, xs.length + ys.length), 12);
              if (rr.to - rr.from <= 0) return null;
              return <line key={"gy" + y} y1={y} y2={y} x1={bb.x0} x2={lerp(bb.x0, bb.x1, rr.to)} opacity={1 - rr.from} />;
            })}
          </g>

          {/* seat grid: every place in the halls, stamped in row by row */}
          {stamp > 0 && gridGone < 1 ? (
            <g opacity={1 - gridGone}>
              <defs>
                <clipPath id="crowd-stamp">
                  <rect x={ven.ballroom.x0} y={ven.ballroom.y0} width={ven.ballroom.x1 - ven.ballroom.x0} height={(ven.ballroom.y1 - ven.ballroom.y0) * stamp} />
                </clipPath>
              </defs>
              <rect clipPath="url(#crowd-stamp)" x={ven.ballroom.x0 + 26} y={ven.ballroom.y0 + 64} width={ven.ballroom.x1 - ven.ballroom.x0 - 52} height={ven.ballroom.y1 - ven.ballroom.y0 - 100} fill="url(#crowd-seats)" opacity={0.55} />
            </g>
          ) : null}

          {/* graphite traces of every walk */}
          <g>{trails}</g>

          {/* walls */}
          <g stroke={INK} strokeWidth={pw(1.5)} fill="none" strokeLinecap="square">
            {walls.map((w, i) => (
              <WallShape key={"w" + i} a={w.a} b={w.b} t={w.t} i={i} r={onOff(frame, D(i, walls.length, -6, 18), 18, liftR(i, walls.length) + 4, 12)} />
            ))}
          </g>
          {/* columns */}
          <g>
            {ven.columns.map((c, i) => {
              const a = prog(frame, D(i, ven.columns.length, 2, 14), 8, EASE.overshoot);
              const out = 1 - prog(frame, liftAt + 4 + i, 10, EASE.exit);
              if (a <= 0 || out <= 0) return null;
              return <rect key={"c" + i} x={c.x - 9 * a} y={c.y - 9 * a} width={18 * a} height={18 * a} fill="url(#crowd-hatch)" stroke={INK} strokeWidth={pw(1.4)} opacity={out} />;
            })}
          </g>
          {/* partitions */}
          {ven.partitions.map((pt, i) => (
            <Partition key={"pt" + i} x={pt.x} y0={pt.y0 + 7} y1={pt.y1 - 5} draw={prog(frame, 6 + i * 4, 22, EASE.enter)} fold={fold} lift={prog(frame, liftAt, 12, EASE.exit)} pw={pw} />
          ))}
          {/* doors */}
          <g stroke={INK} fill="none" strokeLinecap="round">
            {ven.entrances.map((e, i) => (
              <DoorLeaves key={"e" + i} c={e.c} w={e.w} n={e.n} u={e.u} open={entOpen} vis={onOff(frame, 16 + i * 2, 10, liftAt + 4 + i, 10)} pw={pw} />
            ))}
            {ven.halls.flatMap((h, i) =>
              h.doors.map((d, j) => <DoorLeaves key={`hd${i}-${j}`} c={d.c} w={d.w} n={d.n} u={d.u} open={hallOpen} vis={onOff(frame, 20 + i * 2 + j, 10, liftAt + 4 + i, 10)} pw={pw} />),
            )}
          </g>
          {/* lanes, posts, gates */}
          <g fill="none" strokeLinecap="round">{posts}</g>
          <g>{cabinets}</g>
          <g>{gates}</g>
          {canopy ? (
            <path
              d={`M${canopy.x0} ${canopy.y0} V${canopy.y1} H${canopy.x1} V${canopy.y0}`}
              fill="none"
              stroke={C.violet400}
              strokeWidth={pw(1)}
              strokeDasharray={`${pw(9)} ${pw(6)}`}
              opacity={canopyR.to > 0 ? 1 - canopyR.from : 0}
              clipPath="url(#crowd-canopy)"
            />
          ) : null}
          {canopy ? (
            <defs>
              <clipPath id="crowd-canopy">
                <rect x={canopy.x0 - 10} y={canopy.y0 - 10} width={(canopy.x1 - canopy.x0 + 20) * canopyR.to} height={canopy.y1 - canopy.y0 + 20} />
              </clipPath>
            </defs>
          ) : null}
          {/* labels */}
          <g>{ven.labels.map(label)}</g>

          {/* the crowd */}
          <g fill={INK}>{dots}</g>
          {bloom("P", sim.dotAgents.P, T.dotP)}
          {bloom("h", sim.dotAgents.h, T.doth)}

          {/* the master mark inks over the crowd */}
          {strokesOn ? <PheLogo place={lp} pose={pose} /> : null}
          {showYou && !handover ? <ellipse cx={yp.x} cy={yp.y - (yp.sy - 1) * youR} rx={youR * yp.sx * (1 + 0.75 * eq)} ry={youR * yp.sy * (1 - eq)} fill={C.blue} /> : null}
        </g>

        {/* end card type, in screen space */}
        <TextBlock layout={layoutText(end.tag, "h2", end.place.x + 0.75 * end.place.k, end.tagBaseline)} frame={frame} color={C.violet} reveal={{ start: T.tag, stagger: 3, dur: 13, by: "line" }} />
        <Label text="purplehatevents.in" x={end.place.x + 0.75 * end.place.k} baseline={end.urlBaseline} frame={frame} reveal={{ start: T.url, dur: 12 }} />
      </svg>
    </AbsoluteFill>
  );
};
