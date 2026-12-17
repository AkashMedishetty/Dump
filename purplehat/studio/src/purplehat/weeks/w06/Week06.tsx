/**
 * PheWeek-06 "The floor that answers" (Lab 01, concept study). Medium: one take, no cuts (mediums/onetake).
 *
 * One camera over one paper world. A footstep stamps onto blank paper and the floor wakes under it, tile by tile.
 * The camera pulls back with the walkers until the whole floor is awake; it rises to find the sensor (a nearer
 * plane, so it parallaxes), the sensed people become tracked points, the floor answers with light and rings, two
 * points meet and every tile pulses once. Three people walk to their marks, the floor folds back into the paper,
 * and their three points are the PhE dots; each letter grows out of its person.
 */
import React from "react";
import { AbsoluteFill, Html5Audio, staticFile, useCurrentFrame } from "remotion";
import { C } from "../../../phe/tokens";
import { EASE, clamp01, lerp, breathe } from "../../../phe/motion";
import { PheLogo, placeLogo, restPose } from "../../../phe/Logo";
import { Dot } from "../../../phe/Dot";
import { Label, TextBlock, layoutText, usePheFont } from "../../../phe/Type";
import { centroid, type Step } from "./walk";
import { FLOOR, FLOOR_C, T, TOTAL } from "./timeline";
import { FLOOR_H, FLOOR_W, MEET, W, H, allSteps, camAt, camTransform, inFloor, tileState, tiles, toScreen, walkers } from "./scene";

export const WEEK06_FRAMES = TOTAL;
export const WEEK06_FPS = 30;

const SAND = C.sand;
/** kraft overprint: tile shadows and paper fibres */
const KRAFT = "#D9D0C1";
const SID = "w06";
/** the light's afterglow on a tile */
const PALE = "#C3D3F8";

const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mixHex = (a: string, b: string, u: number) => {
  const A = hex(a), B = hex(b);
  return "#" + A.map((v, i) => Math.round(lerp(v, B[i], clamp01(u))).toString(16).padStart(2, "0")).join("");
};

// ------------------------------------------------------------------ footprints (rubber-stamp soles)

/** a sneaker sole (heading +x, centred on the step point, 46 units long); side flips it for the left foot */
const SOLE =
  "M23 1.2C23 5.6 19.5 8.6 13.5 8.6C8 8.6 4.5 7.1 0.5 5.9C-3.5 4.8-7 5.6-11 6.6C-15.5 7.7-23 7.2-23 0.6C-23-5.4-16.8-6.9-11.5-6.4C-7-6-3.5-5.6 0.5-6.6C5-7.7 9.5-9.2 14.5-8.8C19.8-8.4 23-4.4 23 1.2Z";
/** tread: thin knocked-out bars across the sole, like a rubber stamp's grooves */
const TREAD = Array.from({ length: 11 }, (_, i) => -20 + i * 4).map((x) => `M${x} -10V10`).join("");

function printOpacity(s: Step, f: number, w: number) {
  if (f < s.f) return 0;
  const land = walkers()[s.v].def.dot ? T.land[["P", "h", "E"].indexOf(walkers()[s.v].def.dot!)] : Infinity;
  const lift = Math.min(s.lift, land);
  const hold = Math.max(s.f + 24, lift);
  let o = f < hold ? 1 : 1 - EASE.exit(clamp01((f - hold) / (lift === land ? 4 : 70)));
  if (w >= 0 && f > T.clear + 10) o *= 1 - clamp01((f - T.clear - 10) / 10);
  return o;
}

const Footprints: React.FC<{ f: number }> = ({ f }) => (
  <g filter={`url(#${SID}-ink)`}>
    {allSteps().map((s) => {
      const o = printOpacity(s, f, 0);
      if (o <= 0.01) return null;
      const dt = f - s.f;
      const k = dt < 4 ? 1.1 - 0.1 * EASE.arrive(dt / 4) : 1;
      return (
        <g key={`${s.v}-${s.k}`} transform={`translate(${s.x.toFixed(2)} ${s.y.toFixed(2)}) rotate(${((s.a * 180) / Math.PI).toFixed(2)}) scale(${k.toFixed(3)} ${(k * (s.side === 1 ? 1 : -1)).toFixed(3)})`} opacity={o}>
          <path d={SOLE} fill={C.violet} mask={`url(#${SID}-tread)`} />
        </g>
      );
    })}
  </g>
);

// ------------------------------------------------------------------ the floor

const Floor: React.FC<{ f: number }> = ({ f }) => {
  const ts = tiles();
  const st = ts.map((t) => tileState(t, f));
  const R = FLOOR.r, S = FLOOR.tile;
  return (
    <g>
      {/* flat kraft shadows: the tiles are card, standing on the paper */}
      {ts.map((t, i) => {
        const s = st[i];
        if (s.show <= 0.001) return null;
        const sk = s.show, p = s.press;
        const off = 4.5 * (1 - 0.75 * Math.max(0, p));
        return <rect key={`s${i}`} x={t.cx - (S / 2) * sk + off * 0.6} y={t.cy - (S / 2) * sk + off} width={S * sk} height={S * sk} rx={R * sk} fill={KRAFT} />;
      })}
      {ts.map((t, i) => {
        const s = st[i];
        if (s.show <= 0.001) return null;
        const sk = s.show, p = Math.max(0, s.press);
        const base = mixHex(SAND, C.white, s.bright);
        // light passes through a clean pale blue (no grey mid-tones between kraft and blue)
        const fill = s.lit <= 0.001 ? base : s.lit < 0.45 ? mixHex(base, PALE, s.lit / 0.45) : mixHex(PALE, C.blue, (s.lit - 0.45) / 0.55);
        const dx = 2.2 * p, dy = 3.4 * p - 2.5 * Math.min(0, s.press);
        return <rect key={`t${i}`} x={t.cx - (S / 2) * sk + dx} y={t.cy - (S / 2) * sk + dy} width={S * sk} height={S * sk} rx={R * sk} fill={fill} />;
      })}
    </g>
  );
};

/** projected rings: from "Answer" on, every footstep sends a thin ring out across the floor */
const Rings: React.FC<{ f: number }> = ({ f }) => {
  const out: React.ReactNode[] = [];
  for (const s of allSteps()) {
    if (s.f < T.answer - 12 || s.f > T.toFinal[0] || !inFloor(s.x, s.y)) continue;
    const dt = f - s.f;
    if (dt <= 0 || dt > 32) continue;
    const u = dt / 32;
    out.push(<circle key={`${s.v}-${s.k}`} cx={s.x} cy={s.y} r={18 + 110 * EASE.arrive(u)} fill="none" stroke={C.violet} strokeWidth={0.8 + 2 * (1 - u)} opacity={0.75 * (1 - u)} />);
  }
  const dp = f - T.pulse;
  if (dp > 0 && dp < 40) {
    const u = dp / 40;
    out.push(<circle key="pulse" cx={MEET.x} cy={MEET.y} r={30 * dp} fill="none" stroke={C.violet} strokeWidth={1 + 2.5 * (1 - u)} opacity={1 - u} />);
  }
  return <g clipPath={`url(#${SID}-floor)`}>{out}</g>;
};

// ------------------------------------------------------------------ the sensed people

const Sensed: React.FC<{ f: number }> = ({ f }) => {
  const ws = walkers();
  const nodes: React.ReactNode[] = [];
  ws.forEach((w, i) => {
    const c = centroid(w, f);
    if (!c) return;
    // 01 Sense: a detection ring with four notches
    const r0 = T.rings + i * 7.5;
    const ringIn = EASE.overshoot(clamp01((f - r0) / 9));
    const ringOut = 1 - EASE.anticipate(clamp01((f - T.sensorOut - i * 2) / 10));
    const rk = ringIn * ringOut;
    if (rk > 0.01) {
      const R = 46 * rk;
      nodes.push(
        <g key={`r${i}`} transform={`translate(${c.x.toFixed(2)} ${c.y.toFixed(2)})`} fill="none" stroke={C.violet} strokeWidth={2.4} strokeLinecap="round">
          <circle r={R} />
          {[0, 1, 2, 3].map((q) => {
            const a = (q * Math.PI) / 2 + Math.PI / 4;
            return <line key={q} x1={Math.cos(a) * (R + 5)} y1={Math.sin(a) * (R + 5)} x2={Math.cos(a) * (R + 13 * rk)} y2={Math.sin(a) * (R + 13 * rk)} />;
          })}
        </g>,
      );
    }
    // 02 Think: a tracked point and the positions it reported, many times a second
    const t0 = T.think + 3 + i * 4;
    if (f >= t0) {
      const age = 40;
      const trailEnd = Math.min(f, T.clear + 6);
      for (let g = Math.max(t0, f - age); g <= trailEnd; g += 2) {
        if (g > f - 2) continue;
        const q = centroid(w, g);
        if (!q) continue;
        const a = 1 - (f - g) / age;
        if (f > T.clear) continue;
        nodes.push(<circle key={`t${i}-${g}`} cx={q.x} cy={q.y} r={2.3} fill={C.violet} opacity={0.15 + 0.6 * a} />);
      }
      const dotId = w.def.dot;
      const land = dotId ? T.land[["P", "h", "E"].indexOf(dotId)] : Infinity;
      if (f < land) {
        const pop = EASE.overshoot(clamp01((f - t0) / 8));
        nodes.push(<circle key={`d${i}`} cx={c.x} cy={c.y} r={7 * pop} fill={C.violet} />);
      }
    }
  });
  // the meeting: a line joins the two points, then lets go as they walk on
  const a = centroid(ws[1], f), b = centroid(ws[2], f);
  if (a && b && f >= T.meetLine && f < T.lineOut + 12) {
    const gu = EASE.arrive(clamp01((f - T.meetLine) / 6));
    const ru = EASE.exit(clamp01((f - T.lineOut) / 10));
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    const p0 = { x: lerp(a.x, mx, ru), y: lerp(a.y, my, ru) };
    const p1 = { x: lerp(a.x, b.x, gu), y: lerp(a.y, b.y, gu) };
    const p1r = { x: lerp(p1.x, mx, ru), y: lerp(p1.y, my, ru) };
    if (Math.hypot(p1r.x - p0.x, p1r.y - p0.y) > 0.5) nodes.push(<line key="meet" x1={p0.x} y1={p0.y} x2={p1r.x} y2={p1r.y} stroke={C.violet} strokeWidth={3.4} strokeLinecap="round" />);
  }
  return <g>{nodes}</g>;
};

// ------------------------------------------------------------------ the sensor (a nearer plane: it parallaxes)

const DEPTH = 1.24;
const Sensor: React.FC<{ f: number }> = ({ f }) => {
  const din = clamp01((f - T.sensorDraw[0]) / (T.sensorDraw[1] - T.sensorDraw[0]));
  const dout = clamp01((f - T.sensorOut) / 14);
  if (din <= 0 || dout >= 1) return null;
  const c = camAt(f);
  const s = toScreen(f, FLOOR_C.x, FLOOR_C.y, DEPTH);
  const k = c.z * DEPTH * EASE.overshoot(clamp01(din / 0.35)) * (1 - EASE.anticipate(clamp01((dout - 0.35) / 0.65)));
  const lu = EASE.draw(clamp01((din - 0.2) / 0.8)) * (1 - EASE.exit(clamp01(dout / 0.6)));
  const corners = [
    [FLOOR.x, FLOOR.y],
    [FLOOR.x + FLOOR_W, FLOOR.y],
    [FLOOR.x + FLOOR_W, FLOOR.y + FLOOR_H],
    [FLOOR.x, FLOOR.y + FLOOR_H],
  ].map(([x, y]) => toScreen(f, x, y));
  const dev = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([sx, sy]) => ({ x: s.x + sx * 58 * k, y: s.y + sy * 16 * k }));
  const dash = `${(9 * c.z).toFixed(1)} ${(9 * c.z).toFixed(1)}`;
  return (
    <g>
      {/* frustum edges, from the lens down to the floor's corners (top view) */}
      {lu > 0
        ? corners.map((q, i) => (
            <line key={i} x1={dev[i].x} y1={dev[i].y} x2={lerp(dev[i].x, q.x, lu)} y2={lerp(dev[i].y, q.y, lu)} stroke={C.violet} strokeWidth={2} strokeDasharray={dash} strokeLinecap="round" />
          ))
        : null}
      {k > 0.01 ? (
        <g transform={`translate(${s.x.toFixed(2)} ${s.y.toFixed(2)}) scale(${k.toFixed(4)})`}>
          <rect x={-70 + 16} y={-24 + 22} width={140} height={48} rx={24} fill={KRAFT} />
          <rect x={-70} y={-24} width={140} height={48} rx={24} fill={C.white} stroke={C.violet} strokeWidth={3.2} />
          <circle cx={-38} cy={0} r={11} fill={C.warm} stroke={C.violet} strokeWidth={3.2} />
          <circle cx={38} cy={0} r={11} fill={C.warm} stroke={C.violet} strokeWidth={3.2} />
          <circle cx={0} cy={0} r={5.5} fill={C.violet} />
        </g>
      ) : null}
    </g>
  );
};

// ------------------------------------------------------------------ the mark

const L = () => placeLogo("primary", { width: 600, left: 90, top: 560 });
type SK = "P" | "h-stem" | "h-arch" | "E-top" | "E-bowl";
/** each letter grows out of its person: [start, end] in the draw window, and whether it draws backwards */
const GROW: Record<SK, [number, number, boolean]> = {
  P: [0, 0.78, false],
  "h-arch": [0.08, 0.5, true],
  "h-stem": [0.42, 0.82, true],
  "E-bowl": [0.16, 0.7, true],
  "E-top": [0.6, 1, true],
};

const Mark: React.FC<{ f: number }> = ({ f }) => {
  const place = L();
  const pose = restPose();
  for (const id of Object.keys(GROW) as SK[]) {
    const [a, b, rev] = GROW[id];
    const u = EASE.pen(clamp01(((f - T.draw[0]) / (T.draw[1] - T.draw[0]) - a) / (b - a)));
    pose.strokes[id] = rev ? [1 - u, 1] : [0, u];
  }
  const wu = clamp01((f - T.word) / 16);
  pose.word = { y: 46 * (1 - EASE.arrive(wu)), o: wu > 0 ? 1 : 0 };
  return <PheLogo place={place} pose={pose} hideDots={["P", "h", "E"]} />;
};

/** the three tracked points become the PhE dots: they swell, turn blue and settle on the baseline */
const LogoDots: React.FC<{ f: number }> = ({ f }) => {
  const ws = walkers();
  const place = L();
  return (
    <g>
      {(["P", "h", "E"] as const).map((id, i) => {
        const land = T.land[i];
        if (f < land) return null;
        const w = ws.find((q) => q.def.dot === id)!;
        const c = centroid(w, f)!;
        const rest = place.dot(id);
        const u = clamp01((f - land) / 9);
        const r = lerp(7, rest.r, EASE.overshoot(u));
        // a squash on the swell, then rest; breathe once the card has settled
        const sq = Math.sin(Math.PI * clamp01((f - land) / 7)) * 0.16 * (1 - u);
        const idle = T.url + 24 + i * 8;
        const bk = f > idle ? breathe(f - idle, 72, 0.05) : 1;
        const x = lerp(c.x, rest.x, EASE.arrive(u)), y = lerp(c.y, rest.y, EASE.arrive(u));
        return <Dot key={id} x={x} y={y} r={r} color={C.blue} xf={{ sx: (1 + 0.75 * sq) * bk, sy: (1 - sq) * bk }} anchor="center" />;
      })}
    </g>
  );
};

// ------------------------------------------------------------------ type (screen space, inside the safe zones)

const CALLOUTS = [
  { n: "01", title: "Sense", desc: ["A depth camera above the floor sees", "every visitor, no wearables."], at: T.sense, out: T.think },
  { n: "02", title: "Think", desc: ["Tracking software gives each person a", "position, many times a second."], at: T.think, out: T.answer },
  { n: "03", title: "Answer", desc: ["Light, sound and projection respond", "under their feet."], at: T.answer, out: T.textOut },
];

const Type: React.FC<{ f: number }> = ({ f }) => {
  const hook = layoutText(["Every step", "is an input."], "h1", 90, 392);
  const place = L();
  const tag = layoutText(["We compose", "experiences."], "h2", place.x + 0.75 * place.k, 1112);
  return (
    <g>
      <TextBlock layout={hook} frame={f} reveal={{ start: T.hook, stagger: 5, dur: 15, by: "line" }} exit={{ start: T.hookOut, stagger: 3, dur: 10 }} />
      <Label text="Lab 01 · Concept study" x={90} baseline={1296} frame={f} reveal={{ start: T.kicker, dur: 14 }} exit={{ start: T.textOut + 4, dur: 10 }} />
      {CALLOUTS.map((c, i) => {
        const last = i === CALLOUTS.length - 1;
        const ex = { start: c.out - (last ? 0 : 7), stagger: 2, dur: 9 };
        const title = layoutText([c.title], "h3", 162, 1376);
        const desc = layoutText(c.desc, "body", 90, 1440);
        return (
          <g key={c.n}>
            <Label text={c.n} x={90} baseline={1376} frame={f} reveal={{ start: c.at + 2, dur: 12 }} exit={ex} />
            <TextBlock layout={title} frame={f} reveal={{ start: c.at + 3, stagger: 3, dur: 14, by: "line" }} exit={ex} />
            <TextBlock layout={desc} frame={f} color={C.ink} reveal={{ start: c.at + 7, stagger: 4, dur: 14, by: "line" }} exit={{ ...ex, start: ex.start + 1 }} />
          </g>
        );
      })}
      <TextBlock layout={tag} frame={f} reveal={{ start: T.tag, stagger: 4, dur: 14, by: "line" }} />
      <Label text="purplehatevents.in" x={place.x + 0.75 * place.k} baseline={1440} frame={f} reveal={{ start: T.url, dur: 12 }} />
    </g>
  );
};

// ------------------------------------------------------------------ the film

export const W06Frame: React.FC<{ f: number }> = ({ f }) => {
  const c = camAt(f);
  // the world rect the camera can see (for the paper fibres)
  const vw = W / c.z + 80, vh = H / c.z + 80;
  return (
    <AbsoluteFill style={{ background: C.warm }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          {/* rubber-stamp ink: the print breaks up where the sole did not quite touch */}
          <filter id={`${SID}-ink`} x="-20%" y="-20%" width="140%" height="140%" primitiveUnits="userSpaceOnUse" colorInterpolationFilters="sRGB">
            <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves={2} seed={4} result="n" />
            <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -5.2 0 0 0 3.55" result="a" />
            <feComposite in="SourceGraphic" in2="a" operator="in" />
          </filter>
          <filter id={`${SID}-fib`} x={c.x - vw / 2} y={c.y - vh / 2} width={vw} height={vh} filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse">
            <feTurbulence type="fractalNoise" baseFrequency="1.1 0.2" numOctaves={2} seed={9} result="n" />
            <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 17 -11.2" result="a" />
            <feComposite in="SourceGraphic" in2="a" operator="in" />
          </filter>
          <mask id={`${SID}-tread`} maskContentUnits="userSpaceOnUse" x="-30" y="-15" width="60" height="30" maskUnits="userSpaceOnUse">
            <rect x={-30} y={-15} width={60} height={30} fill="#fff" />
            <path d={TREAD} stroke="#000" strokeWidth={1.3} />
            <path d="M-4.5 -10V10" stroke="#000" strokeWidth={2.6} />
          </mask>
          <clipPath id={`${SID}-floor`}>
            <rect x={FLOOR.x} y={FLOOR.y} width={FLOOR_W} height={FLOOR_H} />
          </clipPath>
        </defs>
        <g transform={camTransform(f)}>
          <Floor f={f} />
          {/* paper fibres over everything on the floor plane: the texture is the paper's own */}
          <rect x={c.x - vw / 2} y={c.y - vh / 2} width={vw} height={vh} fill={KRAFT} filter={`url(#${SID}-fib)`} opacity={0.55} style={{ mixBlendMode: "multiply" }} />
          <Rings f={f} />
          <Footprints f={f} />
          <Sensed f={f} />
          {f >= T.draw[0] ? <Mark f={f} /> : null}
          <LogoDots f={f} />
        </g>
        <Sensor f={f} />
        <Type f={f} />
      </svg>
    </AbsoluteFill>
  );
};

export const PheWeek06: React.FC<{ muted?: boolean }> = ({ muted = false }) => {
  const frame = useCurrentFrame();
  const ready = usePheFont();
  if (!ready) return <AbsoluteFill style={{ background: C.warm }} />;
  return (
    <AbsoluteFill>
      <W06Frame f={frame} />
      {muted ? null : <Html5Audio src={staticFile("phe/weeks/w06.wav")} />}
    </AbsoluteFill>
  );
};
