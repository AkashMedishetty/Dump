/**
 * PhE hero logo film, 15 s, 30 fps, 120 bpm. 1920x1080 and 1080x1920 from one choreography.
 *
 * Flat colour only: Warm White ground, Violet strokes, Electric Blue dots, white and sand fills. No violet ground,
 * no gradients, glows or blur. The hero dot's one big moment is a bounded swell (act 3), never a blue ground.
 * The camera is 2D only: uniform scale + translate over a world laid out in the logo's own units, so every
 * element (capsules, rings, stroke-gap-dot lanes, the floor line) shares the mark's geometry and weight.
 * The mark is the master geometry through the kit's <PheLogo> (uniform scale + translate only). At rest the three
 * dots are free, as in the master: no element joins them to their strokes.
 *
 * Uses the PhE kit (src/phe) read-only. Beat sheet + sound cues: ./timeline.ts.
 */
import React, { useMemo } from "react";
import { AbsoluteFill, Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { PheLogo, placeLogo, restPose, GEOMETRY, type Pose } from "../../../phe/Logo";
import { TextBlock, layoutText, measure, usePheFont, type TypeSpec } from "../../../phe/Type";
import { Stroke, PillStroke, circlePath, linePath } from "../../../phe/Stroke";
import { Dot, hopPose } from "../../../phe/Dot";
import { EASE, clamp01, dropLand, keys, lerp, prog, squash, anticipation, contactSquash, settle, type Ease } from "../../../phe/motion";
import { rng } from "../../../phe/Patterns";
import { DROP, DURATION, FPS, TL } from "./timeline";

export type HeroFormat = "16x9" | "9x16";

// ------------------------------------------------------------------ world (logo units)

const D = Object.fromEntries(GEOMETRY.dots.map((d) => [d.id, d])) as unknown as Record<"P" | "h" | "E", { x: number; y: number; r: number }>;
const R = GEOMETRY.rd; // 12.75
/** the hero capsule: its ON knob position is the E dot's rest position, so the hero dot simply stays and becomes it */
const CAP = { h: 64, w: 158, ring: 10 };
const CAPC = { x: D.E.x + CAP.h / 2 - CAP.w / 2, y: D.E.y };
const KNOB_L = { x: CAPC.x - CAP.w / 2 + CAP.h / 2, y: CAPC.y };
const KNOB_R = { x: D.E.x, y: D.E.y };
/** the floor line the dots land on (its top edge is the dots' baseline) */
const FLOOR_W = 3;
const FLOOR_Y = D.E.y + R + FLOOR_W / 2;
const MARK_CX = GEOMETRY.width / 2;
/** pen: confident start, soft landing at the stroke's end */
const PEN: Ease = (u) => EASE.pen(u);
/** last frame of the act-3 swell (grow, hold, gather back with an undershoot, settle) */
const SWELL_END = TL.iris + TL.irisGrow + TL.irisHold + TL.irisOpen + 6;

interface Fmt {
  W: number;
  H: number;
  /** px per logo unit at camera zoom 1 (final framing) */
  k: number;
  tag: TypeSpec;
  tagLines: string[];
  url: TypeSpec;
  /** screen y of the end group's centre */
  groupScreenY: number;
  /** zoom multiplier for act 4 (portrait frames are narrower) */
  z4: number;
  /** how far the act-4 camera leans toward the E as it lands (0 = mark centre) */
  x4: number;
  sat: Satellites;
}

interface Satellites {
  toggle: { x: number; y: number; w: number; h: number };
  ring: { x: number; y: number; r: number };
  sgd: { x0: number; x1: number; y: number };
  pill: { x0: number; x1: number; y: number; h: number };
}

const FORMATS: Record<HeroFormat, Fmt> = {
  "16x9": {
    W: 1920,
    H: 1080,
    k: 600 / GEOMETRY.width,
    tag: { size: 36, lh: 48, weight: 400, tracking: 0 },
    tagLines: ["Events for a more connected tomorrow."],
    url: { size: 20, lh: 28, weight: 500, tracking: 0.22 },
    groupScreenY: 540,
    z4: 1,
    x4: 0.35,
    sat: {
      toggle: { x: -235, y: 40, w: 170, h: 70 },
      ring: { x: 668, y: 22, r: 38 },
      sgd: { x0: 560, x1: 700, y: 262 },
      pill: { x0: -350, x1: -140, y: 250, h: 84 },
    },
  },
  "9x16": {
    W: 1080,
    H: 1920,
    k: 720 / GEOMETRY.width,
    tag: { size: 50, lh: 64, weight: 400, tracking: -0.005 },
    tagLines: ["Events for a more", "connected tomorrow."],
    url: { size: 28, lh: 36, weight: 500, tracking: 0.22 },
    groupScreenY: 880,
    z4: 0.78,
    x4: 0.1,
    sat: {
      toggle: { x: 36, y: -175, w: 170, h: 70 },
      ring: { x: 410, y: -170, r: 38 },
      sgd: { x0: 40, x1: 170, y: 430 },
      pill: { x0: 280, x1: 460, y: 422, h: 84 },
    },
  },
};

/** end group layout in world units: lockup (0..250.55), tagline, URL */
function endLayout(f: Fmt) {
  const lockH = 250.55;
  const u = 1 / f.k; // world units per px at zoom 1
  const tagCap = f.tag.size * 0.7 * u;
  const tagTop = lockH + GEOMETRY.clear * 0.9;
  const tagBase = tagTop + tagCap; // first baseline (world)
  const tagLast = tagBase + (f.tagLines.length - 1) * f.tag.lh * u;
  const urlBase = tagLast + (f.tag.size * 0.6 + f.url.size * 0.7 + f.url.size * 1.3) * u;
  const bottom = urlBase + f.url.size * 0.1 * u;
  const cy = bottom / 2;
  return { tagBase, urlBase, cy, bottom };
}

// ------------------------------------------------------------------ camera

interface Cam { x: number; y: number; z: number }

function camera(frame: number, f: Fmt): Cam {
  const end = endLayout(f);
  // world centre so the group's centre sits at groupScreenY
  const zEnd = keys(frame, [[300, 1], [DURATION, 1.035, "pulse"]]);
  const fx = MARK_CX, fy = end.cy + (f.H / 2 - f.groupScreenY) / (f.k * zEnd);
  const irisEnd = TL.iris + TL.irisGrow + TL.irisHold + TL.irisOpen;
  const [L0, L1, L2] = TL.lands;
  const x = keys(frame, [
    [0, CAPC.x - 22],
    [TL.toggle, CAPC.x - 12, "pulse"],
    [TL.toggle + 20, CAPC.x, "travel"],
    [TL.push[0], CAPC.x + 26, "pulse"],
    [TL.iris - 2, KNOB_R.x, "travel"],
    [irisEnd, KNOB_R.x],
    [L0 - 2, lerp(D.P.x, MARK_CX, 0.42), "travel"],
    [L2 - 4, lerp(MARK_CX, D.E.x, f.x4), "pulse"],
    [300, fx, "arrive"],
  ]);
  const y = keys(frame, [
    [0, KNOB_L.y],
    [TL.push[0], CAPC.y - 6, "pulse"],
    [TL.iris - 2, KNOB_R.y, "travel"],
    [irisEnd, KNOB_R.y],
    [L0 - 2, 112, "travel"],
    [L2 - 4, 104, "pulse"],
    [300, fy, "arrive"],
  ]);
  const lz = keys(frame, [
    [0, Math.log(2.05)],
    [TL.heroLand + 6, Math.log(2.5), "arrive"],
    [TL.toggle, Math.log(2.3), "pulse"],
    [TL.pull[0], Math.log(2.3)],
    [TL.pull[0] + 5, Math.log(2.42), "pulse"],
    [TL.pull[0] + TL.pull[1], Math.log(0.6), "arrive"],
    [TL.push[0], Math.log(0.66), "pulse"],
    [TL.push[0] + TL.push[1], Math.log(1.95), "travel"],
    [irisEnd, Math.log(1.95)],
    [L0 - 2, Math.log(1.5 * f.z4), "travel"],
    [L2 - 4, Math.log(1.32 * f.z4), "pulse"],
    [300, 0, "arrive"],
  ]);
  // the camera reacts to the landings: a short damped push (no shake, no roll)
  let kick = 0;
  const bump = (at: number, a: number) => {
    const dt = (frame - at) / FPS;
    if (dt > 0 && dt < 0.7) kick += a * Math.sin(dt * Math.PI * 2 * 1.6) * Math.exp(-dt / 0.14);
  };
  bump(TL.heroLand, 0.022);
  bump(TL.toggle + TL.toggleDur, 0.018);
  bump(L0, 0.016);
  bump(L1, 0.016);
  bump(L2, 0.02);
  const z = frame >= 300 ? zEnd : Math.exp(lz);
  return { x, y, z: z * (1 + kick) };
}

// ------------------------------------------------------------------ field (act 2): lanes of capsules, people and strokes

type Kind = "pill" | "sand" | "toggle" | "ring" | "dot" | "sgd";
interface FEl { kind: Kind; x0: number; x1: number; y: number; dist: number; dir: 1 | -1; row: number; onAt?: number }

const FM = 56; // field module (capsule height), units
const FSW = 8; // field stroke weight, units

function buildField(f: Fmt): FEl[] {
  const zMin = 0.58;
  const halfW = f.W / 2 / (f.k * zMin) + 260;
  const halfH = f.H / 2 / (f.k * zMin) + FM;
  const pitch = FM * 1.75;
  const rand = rng(f.W === 1920 ? 11 : 23);
  const out: FEl[] = [];
  const rows = Math.ceil(halfH / pitch);
  const hx0 = CAPC.x - CAP.w / 2 - FM * 1.3, hx1 = CAPC.x + CAP.w / 2 + FM * 1.3;
  for (let r = -rows; r <= rows; r++) {
    const y = CAPC.y + r * pitch;
    const dir: 1 | -1 = r % 2 === 0 ? 1 : -1;
    let x = CAPC.x - halfW - rand() * FM * 2;
    while (x < CAPC.x + halfW) {
      const q = rand();
      let kind: Kind;
      let len: number;
      // calm, legible lanes: mostly white capsules (places), toggles and rings (people); few loose fills
      if (q < 0.4) { kind = "pill"; len = FM * (2 + Math.floor(rand() * 3)); }
      else if (q < 0.58) { kind = "toggle"; len = FM * 2; }
      else if (q < 0.76) { kind = "ring"; len = FM; }
      else if (q < 0.8) { kind = "dot"; len = FM * 0.5; }
      else { kind = "sgd"; len = FM * (2.2 + rand() * 1.4); }
      const x0 = x, x1 = x + len;
      const inHero = Math.abs(r) <= 1 && x1 > hx0 && x0 < hx1;
      const skip = rand() < 0.46;
      if (!inHero && !skip) {
        const cx = (x0 + x1) / 2;
        const dist = Math.hypot((cx - CAPC.x) * 0.8, y - CAPC.y);
        out.push({ kind, x0, x1, y, dist, dir, row: r });
      }
      x = x1 + FM * (0.55 + rand() * 0.5);
    }
  }
  // toggles nearest the hero switch on in turn on the eighths of the chorus (one in about seven)
  const toggles = out.filter((e) => e.kind === "toggle").sort((a, b) => a.dist - b.dist);
  toggles.slice(0, 6).forEach((e, i) => (e.onAt = TL.chorus + i * 7.5));
  return out;
}

/** in/out progress of a field element */
function fieldProg(frame: number, e: FEl, maxDist: number) {
  const tin = TL.fieldIn + 2 + e.dist / 34;
  const pin = prog(frame, tin, 16, "arrive");
  const tout = TL.fieldOut + ((maxDist - e.dist) / maxDist) * 26;
  const pout = prog(frame, tout, 12, "exit");
  return { pin, pout, tin };
}

const FieldEl: React.FC<{ e: FEl; frame: number; maxDist: number }> = ({ e, frame, maxDist }) => {
  const { pin, pout, tin } = fieldProg(frame, e, maxDist);
  if (pin <= 0 || pout >= 1) return null;
  // lanes glide on an authored curve (never a constant drift)
  const glide = e.dir * 70 * EASE.pulse(clamp01((frame - TL.fieldIn) / (TL.fieldOut + 30 - TL.fieldIn)));
  const slide = e.dir * -40 * (1 - pin);
  const dx = glide + slide;
  const x0 = e.x0 + dx, x1 = e.x1 + dx, y = e.y, cx = (x0 + x1) / 2;
  // grow outward: from the end nearer the hero
  const fromLeft = cx > CAPC.x;
  const lineD = fromLeft ? linePath(x0 + FM / 2, y, x1 - FM / 2, y) : linePath(x1 - FM / 2, y, x0 + FM / 2, y);
  const a = PEN(clamp01(pout)), b = PEN(clamp01(pin / 0.9));
  switch (e.kind) {
    case "pill":
    case "sand":
      return <Stroke d={lineD} range={[a, b]} width={FM} color={e.kind === "pill" ? C.white : C.sand} />;
    case "toggle": {
      const draw = clamp01(pin / 0.85);
      const on = e.onAt !== undefined ? prog(frame, e.onAt, 9, "travel") : 0;
      const kx = lerp(x0 + FM / 2, x1 - FM / 2, on);
      const ant = e.onAt !== undefined ? anticipation(frame, e.onAt, 4, 0.14) : 0;
      const hit = e.onAt !== undefined ? 0.22 * contactSquash(frame, e.onAt + 9, 4) + 0.2 * settle(frame, e.onAt + 13, FPS) : 0;
      const kp = EASE.overshoot(clamp01((pin - 0.55) / 0.45)) * (1 - EASE.anticipate(clamp01(pout * 1.6)));
      const kr = FM * 0.27 * Math.max(0, kp);
      const sx = 1 - ant - hit, sy = 1 + ant * 0.75 + hit * 0.75;
      return (
        <g>
          {pout < 1 ? <PillStroke cx={cx} cy={y} w={x1 - x0} h={FM} range={[a, PEN(draw)]} width={FSW} color={C.violet} /> : null}
          {kr > 0.2 ? (
            <g transform={`translate(${kx} ${y}) scale(${sx} ${sy})`}>
              {on > 0.02 ? <circle r={kr} fill={C.violet} /> : <circle r={Math.max(0, kr - FSW / 2)} fill="none" stroke={C.violet} strokeWidth={FSW} />}
            </g>
          ) : null}
        </g>
      );
    }
    case "ring": {
      const ang = Math.atan2(y - CAPC.y, cx - CAPC.x) + Math.PI;
      return <Stroke d={circlePath(cx, y, FM / 2 - FSW / 2, ang)} range={[a, b]} width={FSW} color={C.violet} />;
    }
    case "dot": {
      const s = EASE.overshoot(clamp01((frame - tin) / 12)) * (1 - EASE.anticipate(clamp01(pout)));
      return s > 0 ? <circle cx={cx} cy={y} r={FM * 0.2 * s} fill={C.violet} /> : null;
    }
    case "sgd": {
      const lx1 = x1 - FM * 0.62;
      const d = fromLeft ? linePath(x0 + 6, y, lx1, y) : linePath(lx1, y, x0 + 6, y);
      const ds = EASE.overshoot(clamp01((pin - 0.6) / 0.4)) * (1 - EASE.anticipate(clamp01(pout * 1.4)));
      return (
        <g>
          <Stroke d={d} range={[a, b]} width={12} color={C.violet} />
          {ds > 0 ? <circle cx={x1 - 9} cy={y} r={9 * ds} fill={C.violet} /> : null}
        </g>
      );
    }
  }
  return null;
};

// ------------------------------------------------------------------ hero dot + capsule (acts 1-3)

function heroDot(frame: number, fps: number, fallUnits: number) {
  // drop + bounce-land at the left knob
  if (frame < TL.toggle - 6) {
    const q = dropLand((frame - TL.heroLand) / fps, { unit: 1, fromPx: fallUnits, h1: DROP.h1, e: DROP.e });
    return { x: KNOB_L.x, y: KNOB_L.y, anchor: "bottom" as const, xf: q };
  }
  // the toggle: anticipation, travel (stretch along the track), squash against the end, settle
  const on = prog(frame, TL.toggle, TL.toggleDur, "travel");
  const land = TL.toggle + TL.toggleDur;
  const ant = anticipation(frame, TL.toggle, 6, 0.16);
  const mid = frame > TL.toggle && frame < land ? Math.sin(Math.PI * ((frame - TL.toggle) / TL.toggleDur)) * 0.16 : 0;
  const hit = 0.26 * contactSquash(frame, land, 4) + 0.26 * settle(frame, land + 4, fps);
  // iris anticipation: the dot gathers itself (squash) before it swells
  const pre = anticipation(frame, TL.iris, 7, 0.2);
  const sx = 1 - ant + mid - hit + pre * 0.75, sy = 1 + ant * 0.75 - mid * 0.6 + hit * 0.75 - pre;
  return { x: lerp(KNOB_L.x, KNOB_R.x, on), y: KNOB_L.y, anchor: "center" as const, xf: { x: 0, y: 0, sx, sy, o: 1 } };
}

const HeroCapsule: React.FC<{ frame: number }> = ({ frame }) => {
  const draw = PEN(prog(frame, TL.capDraw[0], TL.capDraw[1], "arrive"));
  const ret = prog(frame, TL.capRetract[0], TL.capRetract[1], "drop");
  if (draw <= 0 || ret >= 1) return null;
  return <PillStroke cx={CAPC.x} cy={CAPC.y} w={CAP.w} h={CAP.h} range={[ret, draw]} width={CAP.ring} color={C.violet} />;
};

// ------------------------------------------------------------------ satellites (act 4): fragments that frame the build

const SatelliteLayer: React.FC<{ frame: number; s: Satellites }> = ({ frame, s }) => {
  const [L0, L1, L2] = TL.lands;
  const out = (i: number) => PEN(prog(frame, TL.satOut + i * 3, 13, "exit"));
  const sw = 10;
  // toggle: arrives with the P dot, switches on with the h dot
  const tIn = prog(frame, L0 + 2, 15, "arrive");
  const tOn = prog(frame, L1 + 4, 9, "travel");
  const tHit = 0.22 * contactSquash(frame, L1 + 13, 4) + 0.2 * settle(frame, L1 + 17, FPS);
  const tAnt = anticipation(frame, L1 + 4, 4, 0.14);
  const tO = out(0);
  const tg = s.toggle;
  const kr = tg.h * 0.27 * EASE.overshoot(clamp01((frame - L0 - 10) / 10)) * (1 - EASE.anticipate(clamp01(tO * 1.5)));
  const kx = lerp(tg.x - tg.w / 2 + tg.h / 2, tg.x + tg.w / 2 - tg.h / 2, tOn);
  // ring (a person) with the h dot
  const rIn = PEN(prog(frame, L1 + 1, 16, "arrive"));
  const rO = out(1);
  const rd = EASE.overshoot(clamp01((frame - L1 - 9) / 10)) * (1 - EASE.anticipate(clamp01(rO * 1.5)));
  // stroke-gap-dot with the E dot
  const gIn = PEN(prog(frame, L2 + 1, 13, "arrive"));
  const gO = out(2);
  const gd = EASE.overshoot(clamp01((frame - L2 - 9) / 10)) * (1 - EASE.anticipate(clamp01(gO * 1.5)));
  // white capsule (a place) with the P dot, a beat later
  const pIn = PEN(prog(frame, L0 + 8, 18, "arrive"));
  const pO = out(3);
  return (
    <g>
      {s.pill && pIn > 0 && pO < 1 ? (
        <Stroke d={linePath(s.pill.x1 - s.pill.h / 2, s.pill.y, s.pill.x0 + s.pill.h / 2, s.pill.y)} range={[pO, pIn]} width={s.pill.h} color={C.white} />
      ) : null}
      {tIn > 0 && tO < 1 ? (
        <g>
          <PillStroke cx={tg.x} cy={tg.y} w={tg.w} h={tg.h} range={[tO, PEN(tIn)]} width={sw} color={C.violet} />
          {kr > 0.3 ? (
            <g transform={`translate(${kx} ${tg.y}) scale(${1 - tAnt - tHit} ${1 + 0.75 * (tAnt + tHit)})`}>
              {tOn > 0.02 ? <circle r={kr} fill={C.violet} /> : <circle r={Math.max(0, kr - sw / 2)} fill="none" stroke={C.violet} strokeWidth={sw} />}
            </g>
          ) : null}
        </g>
      ) : null}
      {rIn > 0 && rO < 1 ? (
        <g>
          <Stroke d={circlePath(s.ring.x, s.ring.y, s.ring.r, Math.PI)} range={[rO, rIn]} width={sw} color={C.violet} />
          {rd > 0 ? <circle cx={s.ring.x} cy={s.ring.y} r={s.ring.r * 0.36 * rd} fill={C.violet} /> : null}
        </g>
      ) : null}
      {gIn > 0 && gO < 1 ? (
        <g>
          <Stroke d={linePath(s.sgd.x0, s.sgd.y, s.sgd.x1, s.sgd.y)} range={[gO, gIn]} width={12} color={C.violet} />
          {gd > 0 ? <circle cx={s.sgd.x1 + 30} cy={s.sgd.y} r={9 * gd} fill={C.violet} /> : null}
        </g>
      ) : null}
    </g>
  );
};

// ------------------------------------------------------------------ the mark (acts 4-5)

function markPose(frame: number, fps: number, fallUnits: number): Pose {
  const p = restPose();
  for (const s of GEOMETRY.strokes) {
    const [a, d] = TL.strokes[s.id];
    p.strokes[s.id] = [0, PEN(clamp01((frame - a) / d))];
  }
  const nod = (at: number, amt = 0.16) =>
    keys(frame, [
      [at - 4, 0],
      [at, amt, "pulse"],
      [at + 4, -amt * 0.55, "arrive"],
      [at + 10, amt * 0.15, "pulse"],
      [at + 15, 0, "pulse"],
    ]);
  // P and h: drop and bounce-land on the floor line, nod as their letter leaves / arrives
  const [L0, L1, L2] = TL.lands;
  const P = dropLand((frame - L0) / fps, { unit: 1, fromPx: fallUnits, h1: DROP.h1, e: DROP.e });
  const pN = nod(TL.strokes.P[0] + 1);
  const breath = (at: number, amp: number) =>
    keys(frame, [
      [at - 1, 1],
      [at + 7, amp, "arrive"],
      [at + 22, 1, "pulse"],
    ]);
  const bP = breath(TL.breath - 8, 1.12);
  p.dots.P = { ...P, sx: P.sx * squash(pN).sx * bP, sy: P.sy * squash(pN).sy * bP };
  const h = dropLand((frame - L1) / fps, { unit: 1, fromPx: fallUnits, h1: DROP.h1, e: DROP.e });
  const hN = nod(TL.strokes["h-arch"][0] + TL.strokes["h-arch"][1], 0.14);
  const bh = breath(TL.breath - 4, 1.12);
  p.dots.h = { ...h, sx: h.sx * squash(hN).sx * bh, sy: h.sy * squash(hN).sy * bh };
  // E: the hero dot, already home. It answers with a hop in place on its beat.
  const hp = hopPose(frame, fps, { x: 0, y: 0, r: R }, { x: 0, y: 0, r: R }, TL.hop[0], TL.hop[1], 58);
  const eAnt = anticipation(frame, TL.hop[0], 5, 0.2);
  const eN = nod(TL.strokes["E-bowl"][0] + TL.strokes["E-bowl"][1], 0.12);
  const sq = squash(eAnt + eN);
  // sign-off breath: grows from the baseline 1 -> 1.22 -> 1
  const br = keys(frame, [
    [TL.breath - 1, 1],
    [TL.breath + 8, 1.22, "arrive"],
    [TL.breath + 24, 1, "pulse"],
  ]);
  const brA = squash(anticipation(frame, TL.breath, 5, 0.12));
  const inHop = frame > TL.hop[0] && frame < TL.hop[1];
  p.dots.E = {
    x: 0,
    y: inHop ? hp.y : 0,
    sx: (inHop ? hp.xf.sx : hp.xf.sx) * sq.sx * br * brA.sx,
    sy: (inHop ? hp.xf.sy : hp.xf.sy) * sq.sy * br * brA.sy,
    // the swell is the E dot until it settles back to size
    o: frame < SWELL_END ? 0 : 1,
  };
  void L2;
  const wu = prog(frame, TL.word[0], TL.word[1], "arrive");
  p.word = { y: 46 * (1 - wu), o: frame >= TL.word[0] ? 1 : 0 };
  return p;
}

// ------------------------------------------------------------------ swell (screen space)

/**
 * The hero dot's one big moment: it gathers, swells into a large Electric Blue disc that stays well inside the
 * frame (blue is the spark, not the room: never a blue ground), breathes, then gathers back down to the E dot
 * with a small undershoot and settle. Flat fill, authored easing throughout.
 */
const Swell: React.FC<{ frame: number; x: number; y: number; r0: number; W: number; H: number }> = ({ frame, x, y, r0, W, H }) => {
  const g0 = TL.iris, g1 = g0 + TL.irisGrow, h1 = g1 + TL.irisHold, o1 = h1 + TL.irisOpen;
  if (frame < g0 || frame >= o1 + 6) return null;
  const rMax = Math.min(W, H) * 0.25;
  let r: number;
  // grows past its size on the pop (frame g1), then settles back during the hold
  if (frame < g1) r = lerp(r0, rMax * 1.07, EASE.travel(clamp01((frame - g0) / TL.irisGrow)));
  else if (frame < h1) r = lerp(rMax * 1.07, rMax, EASE.arrive(clamp01((frame - g1) / TL.irisHold)));
  else if (frame < o1) r = lerp(rMax, r0 * 0.86, EASE.travel(clamp01((frame - h1) / TL.irisOpen)));
  else r = lerp(r0 * 0.86, r0, EASE.arrive(clamp01((frame - o1) / 6)));
  return <circle cx={x} cy={y} r={r} fill={C.blue} />;
};

// ------------------------------------------------------------------ the film

export const PheHero: React.FC<{ format?: HeroFormat; muted?: boolean }> = ({ format = "16x9", muted = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();
  const f = FORMATS[format];
  const field = useMemo(() => buildField(f), [f]);
  const maxDist = useMemo(() => Math.max(...field.map((e) => e.dist)), [field]);
  const end = endLayout(f);
  const cam = camera(frame, f);
  const ppu = cam.z * f.k; // px per unit now
  const toScreen = (wx: number, wy: number) => ({ x: f.W / 2 + (wx - cam.x) * ppu, y: f.H / 2 + (wy - cam.y) * ppu });

  // falls start from above the frame's top edge (in world units, at the zoom of the landing)
  const fallHero = f.H / 2 / (2.4 * f.k) + 60;
  const fallMark = f.H / 2 / (1.4 * f.z4 * f.k) + 120;

  const place = placeLogo("primary", { k: 1, left: 0, top: 0, frameW: f.W, frameH: f.H });
  // the swell owns the dot from its first frame to its settle; the mark (E dot already home) takes over after
  const inSwell = frame >= TL.iris && frame < SWELL_END;
  const showMark = frame >= TL.iris + TL.irisGrow + TL.irisHold;
  const hd = heroDot(frame, fps, fallHero);

  // floor line: draws out from the centre both ways, later reels away outward
  const fl = PEN(prog(frame, TL.floor[0], TL.floor[1], "arrive"));
  const flo = prog(frame, TL.floorOut[0], TL.floorOut[1], "exit");
  const FL = 1500;

  // text (px, laid out around the group's centre line and placed in world space)
  const tagW = f.tagLines.map((l) => measure(l, f.tag) - f.tag.tracking * f.tag.size);
  const url = "purplehatevents.in".toUpperCase();
  const urlW = measure(url, f.url) - f.url.tracking * f.url.size;
  const tagBlocks = f.tagLines.map((line, i) => layoutText([line], f.tag, -tagW[i] / 2, i * f.tag.lh));
  const urlBlock = layoutText([url], f.url, -urlW / 2, 0);
  const s = 1 / f.k;

  const dotScr = toScreen(KNOB_R.x, KNOB_R.y);

  return (
    <AbsoluteFill style={{ background: C.warm, fontFamily: FONT_STACK }}>
      <svg width={f.W} height={f.H} viewBox={`0 0 ${f.W} ${f.H}`} style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
        <g transform={`translate(${f.W / 2} ${f.H / 2}) scale(${ppu}) translate(${-cam.x} ${-cam.y})`}>
          {/* act 2-3: the room */}
          {frame >= TL.fieldIn && frame < TL.iris ? field.map((e, i) => <FieldEl key={i} e={e} frame={frame} maxDist={maxDist} />) : null}
          {/* act 1-3: the hero capsule + dot */}
          {!showMark ? (
            <g>
              <HeroCapsule frame={frame} />
              {inSwell ? null : <Dot x={hd.x} y={hd.y} r={R} anchor={hd.anchor} xf={hd.xf} color={C.blue} />}
            </g>
          ) : null}
          {/* act 4: floor line + satellites */}
          {fl > 0 && flo < 1 ? (
            <g>
              <Stroke d={linePath(MARK_CX, FLOOR_Y, MARK_CX - FL, FLOOR_Y)} range={[flo, fl]} width={FLOOR_W} color={C.violet} />
              <Stroke d={linePath(MARK_CX, FLOOR_Y, MARK_CX + FL, FLOOR_Y)} range={[flo, fl]} width={FLOOR_W} color={C.violet} />
            </g>
          ) : null}
          {showMark ? <SatelliteLayer frame={frame} s={f.sat} /> : null}
          {showMark ? (
            <g>
              <PheLogo place={place} pose={markPose(frame, fps, fallMark)} />
            </g>
          ) : null}
          {/* act 5: tagline + URL, set in px and placed in world space under the lockup */}
          {frame >= TL.tag ? (
            <g transform={`translate(${MARK_CX} ${end.tagBase}) scale(${s})`}>
              {tagBlocks.map((lay, i) => (
                <TextBlock key={i} layout={lay} frame={frame} color={C.violet} reveal={{ start: TL.tag + i * 4, dur: 18, by: "line", ease: EASE.enter }} />
              ))}
            </g>
          ) : null}
          {frame >= TL.url ? (
            <g transform={`translate(${MARK_CX} ${end.urlBase}) scale(${s})`}>
              <TextBlock layout={urlBlock} frame={frame} color={C.violet} reveal={{ start: TL.url, dur: 16, by: "line", ease: EASE.enter }} />
            </g>
          ) : null}
        </g>
        <Swell frame={frame} x={dotScr.x} y={dotScr.y} r0={R * ppu} W={f.W} H={f.H} />
      </svg>
      {muted ? null : <Html5Audio src={staticFile("purplehat/films/hero/hero.wav")} />}
    </AbsoluteFill>
  );
};

export const PheHero16x9: React.FC<{ muted?: boolean }> = ({ muted }) => <PheHero format="16x9" muted={muted} />;
export const PheHero9x16: React.FC<{ muted?: boolean }> = ({ muted }) => <PheHero format="9x16" muted={muted} />;
export const HERO_DURATION = DURATION;
export const HERO_FPS = FPS;
