/**
 * The seven cues of "Standby… GO". Each scene draws in its own 900 x 700 stage (local px) and reports where the
 * film's one Electric Blue dot (the hero) is on every frame; the film places the stage per format and draws the
 * hero itself, so the dot can hop between scenes on the beat.
 *
 * Only Violet (strokes, solid shapes) and its flat tints are used here: the hero is the composition's single blue
 * accent. Built from the kit's primitives (Stroke, PillStroke, Capsule, toggleAnim, hopPose, motion presets).
 * Local frame lf: 0 = GO (the hero lands), 60 = STANDBY for the next cue, 75 = the hero departs.
 */
import React from "react";
import { C } from "../../../phe/tokens";
import { Stroke, PillStroke, linePath, circlePath, pillShape } from "../../../phe/Stroke";
import { Capsule, knobX, toggleAnim } from "../../../phe/Capsule";
import { hopPose } from "../../../phe/Dot";
import { EASE, anticipation, clamp01, contactSquash, lerp, prog, settle, squash } from "../../../phe/motion";

export const STAGE = { w: 900, h: 700 };

export interface HeroPose {
  x: number;
  y: number;
  r: number;
  sx?: number;
  sy?: number;
  /** degrees, only with anchor 'center' (stretch along a path) */
  rot?: number;
  /** 'bottom' scales about the ground contact (drops, hops); 'center' for knobs and travel */
  anchor?: "bottom" | "center";
}

export interface SceneDef {
  /** hero at lf = 0 (where it lands on GO) */
  inPose: HeroPose;
  /** hero at lf = 75 (where it leaves from) */
  outPose: HeroPose;
  render: (lf: number, fps: number) => { node: React.ReactNode; hero: HeroPose };
}

// ------------------------------------------------------------------ helpers

/**
 * A switched-on (solid) toggle that exits cleanly. The kit's Capsule reels its ring in along the path while the fill
 * slides by x, which lets the ring's round caps hook out past the fill on a solid pill. Once the pill is solid, the
 * exit is one flat shape: the left end slides home to the knob end, then the remaining circle closes on the knob.
 */
const ExitCapsule: React.FC<React.ComponentProps<typeof Capsule>> = (p) => {
  const r = clamp01(p.retract ?? 0);
  const w = p.w ?? 380, h = p.h ?? 150;
  if (r <= 0 || (p.fill ?? 0) < 0.999 || (p.draw ?? 1) < 1) return <Capsule {...p} />;
  if (r >= 1) return null;
  const right = p.cx + w / 2;
  const span = w * (1 - r);
  if (span >= h) return <path d={pillShape(right - span / 2, p.cy, span, h)} fill={p.color ?? C.violet} />;
  return <circle cx={right - h / 2} cy={p.cy} r={span / 2} fill={p.color ?? C.violet} />;
};

/** scale-in with overshoot (0 -> 1, may pass 1) */
const popIn = (lf: number, start: number, dur = 10) => (lf <= start ? 0 : EASE.overshoot(clamp01((lf - start) / dur)));
/** scale-out with a small anticipation swell first (1 -> ~1.06 -> 0) */
const popOut = (lf: number, start: number, dur = 10) => (lf <= start ? 1 : Math.max(0, 1 - EASE.anticipate(clamp01((lf - start) / dur))));
/** landing squash after a touch-down at frame `at` (brand ratio, jelly settle) */
const landQ = (lf: number, at: number, fps: number, k = 0.3) => k * contactSquash(lf, at, 3) + k * settle(lf, at + 3, fps);

/** a dot that rests on waypoints and hops between them (lands on each waypoint's frame) */
function heroHops(lf: number, fps: number, wps: Array<{ f: number; x: number; y: number; r: number }>, hopDur: number, apex: number): HeroPose {
  for (let k = 0; k < wps.length; k++) {
    const a = wps[k], b = wps[k + 1];
    const dep = b ? b.f - hopDur : Infinity;
    if (lf < dep) {
      const q = landQ(lf, a.f, fps) + (b ? anticipation(lf, dep, 4, 0.16) : 0);
      const s = squash(q);
      return { x: a.x, y: a.y, r: a.r, sx: s.sx, sy: s.sy, anchor: "bottom" };
    }
    if (b && lf < b.f) {
      const h = hopPose(lf, fps, a, b, dep, b.f, apex);
      return { x: h.x, y: h.y, r: h.r, sx: h.xf.sx, sy: h.xf.sy, anchor: "bottom" };
    }
  }
  const z = wps[wps.length - 1];
  return { x: z.x, y: z.y, r: z.r, anchor: "bottom" };
}

/** a toggle knob that is the hero: lands at lf 0 in the off position, switches on at onAt (lands onAt + onDur) */
function knobHero(lf: number, fps: number, c: { cx: number; cy: number; w: number; h: number; r: number }, onAt: number, onDur: number) {
  const tog = toggleAnim(lf, fps, { drawAt: -100, drawDur: 1, onAt, onDur });
  const land = squash(landQ(lf, 0, fps));
  const pose: HeroPose = {
    x: knobX(c.cx, c.w, c.h, tog.on),
    y: c.cy,
    r: c.r,
    sx: (tog.knobXf.sx ?? 1) * land.sx,
    sy: (tog.knobXf.sy ?? 1) * land.sy,
    anchor: "center",
  };
  return { pose, on: tog.on };
}

/** rounded-rect centre line starting just after the top-left corner, clockwise */
function roundRectPath(x: number, y: number, w: number, h: number, r: number) {
  return `M${x + r} ${y}L${x + w - r} ${y}A${r} ${r} 0 0 1 ${x + w} ${y + r}L${x + w} ${y + h - r}A${r} ${r} 0 0 1 ${x + w - r} ${y + h}L${x + r} ${y + h}A${r} ${r} 0 0 1 ${x} ${y + h - r}L${x} ${y + r}A${r} ${r} 0 0 1 ${x + r} ${y}`;
}

/** a solid pill that grows from its left end (UI bars) */
const Bar: React.FC<{ x: number; cy: number; w: number; h: number; p: number; color: string }> = ({ x, cy, w, h, p, color }) => {
  if (p <= 0.001) return null;
  const ww = Math.max(h * Math.min(1, p * 3), w * p);
  return <path d={pillShape(x + ww / 2, cy, ww, h)} fill={color} />;
};

const SW = 12; // scene stroke weight (one constant monoline width)
const R = 30; // hero radius in local px

// ------------------------------------------------------------------ 01 Event management: the run of show

const S1: SceneDef = (() => {
  const y = 380, xs = [90, 270, 450, 630, 810];
  const wps = xs.map((x, i) => ({ f: i * 15, x, y, r: R }));
  return {
    inPose: { x: xs[0], y, r: R, anchor: "bottom" },
    outPose: { x: xs[4], y, r: R, anchor: "bottom" },
    render(lf, fps) {
      const draw = prog(lf, -12, 22, "pen");
      const tail = prog(lf, 64, 13, "drop");
      const ticks: React.ReactNode[] = [];
      for (let j = 0; j <= 16; j++) {
        if (j % 4 === 0) continue;
        const tx = 90 + j * 45;
        const a = prog(lf, -12 + 22 * (j / 16) * 0.75, 9, "arrive");
        const e = prog(lf, 62 + j * 0.25, 6, "drop");
        const len = 26 * a * (1 - e);
        if (len > 0.5) ticks.push(<Stroke key={j} d={linePath(tx, y + 34, tx, y + 34 + len)} width={5} color={C.violet200} />);
      }
      const rings = xs.map((x, i) => {
        const s = popIn(lf, -10 + i * 4, 12) * popOut(lf, 64 + i * 1.2, 9);
        if (s <= 0) return null;
        const fill = i < 4 ? popIn(lf, i * 15 + 7, 9) : 0;
        return (
          <g key={i} transform={`translate(${x} ${y}) scale(${s})`}>
            <circle r={20} fill={C.warm} stroke={C.violet} strokeWidth={9} />
            {fill > 0 ? <circle r={24.5 * Math.min(fill, 1.08)} fill={C.violet} /> : null}
          </g>
        );
      });
      return {
        node: (
          <g>
            <Stroke d={linePath(xs[0], y, xs[4], y)} range={[tail, draw]} width={SW} />
            {ticks}
            {rings}
          </g>
        ),
        hero: heroHops(lf, fps, wps, 11, 74),
      };
    },
  };
})();

// ------------------------------------------------------------------ 02 Conferences & PCO: the speaker switches on, the hall fills

const S2: SceneDef = (() => {
  const P = { cx: 450, cy: 96, w: 250, h: 96 };
  const KR = R;
  const O = { x: 450, y: 96 };
  const rows = [0, 1, 2, 3, 4].map((k) => {
    const rr = 236 + k * 72;
    const a0 = (40 * Math.PI) / 180, a1 = (140 * Math.PI) / 180; // inside the stage: clear of the copy (16:9) and the 90 px margins (9:16)
    const n = Math.round((rr * (a1 - a0)) / 54) + 1;
    return Array.from({ length: n }, (_, j) => {
      const a = lerp(a0, a1, j / (n - 1));
      return { x: O.x + rr * Math.cos(a), y: O.y + rr * Math.sin(a), k, d: Math.abs(j / (n - 1) - 0.5) * 2 };
    });
  });
  return {
    inPose: { x: knobX(P.cx, P.w, P.h, 0), y: P.cy, r: KR, anchor: "center" },
    outPose: { x: knobX(P.cx, P.w, P.h, 1), y: P.cy, r: KR, anchor: "center" },
    render(lf, fps) {
      const k = knobHero(lf, fps, { ...P, r: KR }, 21, 9);
      const draw = prog(lf, -12, 15, "draw");
      const retract = prog(lf, 67, 9, "drop");
      const apron = prog(lf, -6, 16, "pen");
      const apronOut = prog(lf, 64, 10, "drop");
      const apronD = linePath(O.x - 176, 190, O.x + 176, 190);
      const seats = rows.flat().map((s, i) => {
        const sIn = popIn(lf, -6 + s.k * 3 + s.d * 6, 10) * popOut(lf, 62 + (4 - s.k) * 1.5 + s.d * 3, 9);
        if (sIn <= 0) return null;
        const f = popIn(lf, 31 + s.k * 4 + s.d * 9, 8);
        return (
          <g key={i} transform={`translate(${s.x} ${s.y}) scale(${sIn})`}>
            {f < 1 ? <circle r={10} fill="none" stroke={C.violet} strokeWidth={5} /> : null}
            {f > 0 ? <circle r={12.5 * f} fill={C.violet} /> : null}
          </g>
        );
      });
      return {
        node: (
          <g>
            <Stroke d={apronD} range={[apronOut, apron]} width={SW * 0.75} />
            {seats}
            <Capsule cx={P.cx} cy={P.cy} w={P.w} h={P.h} ring={SW} draw={draw} on={k.on} hideKnob retract={retract} />
          </g>
        ),
        hero: k.pose,
      };
    },
  };
})();

// ------------------------------------------------------------------ 03 MICE: a route between two places

const S3: SceneDef = (() => {
  const O = { x: 150, y: 540 }, D = { x: 750, y: 540 }, H = 370;
  const at = (u: number) => ({ x: lerp(O.x, D.x, u), y: lerp(O.y, D.y, u) - 4 * H * u * (1 - u) });
  const N = 23;
  const items = Array.from({ length: N }, (_, k) => {
    const u = lerp(0.075, 0.925, k / (N - 1));
    const du = (0.85 / (N - 1)) * 0.36;
    const a = at(u - du), m = at(u), b = at(u + du);
    return { u, m, d: `M${a.x} ${a.y}Q${2 * m.x - (a.x + b.x) / 2} ${2 * m.y - (a.y + b.y) / 2} ${b.x} ${b.y}`, dash: k % 2 === 0 };
  });
  const T0 = 20, T1 = 45;
  return {
    inPose: { x: O.x, y: O.y, r: R, anchor: "center" },
    outPose: { x: D.x, y: D.y, r: R, anchor: "center" },
    render(lf, fps) {
      // hero: rests in the origin ring, anticipates, flies the arc (stretched along its velocity), lands in D
      let hero: HeroPose;
      if (lf < T0) {
        const q = landQ(lf, 0, fps) + anticipation(lf, T0, 5, 0.18);
        hero = { x: O.x, y: O.y, r: R, ...squash(q), anchor: "center" };
      } else if (lf < T1) {
        const u = prog(lf, T0, T1 - T0, "travel");
        const p = at(u), p2 = at(Math.min(1, u + 0.01));
        const sp = Math.sin(Math.PI * clamp01((lf - T0) / (T1 - T0)));
        const rot = (Math.atan2(p2.y - p.y, p2.x - p.x) * 180) / Math.PI;
        hero = { x: p.x, y: p.y, r: R, sx: 1 + 0.22 * sp, sy: 1 - 0.12 * sp, rot, anchor: "center" };
      } else {
        const q = landQ(lf, T1, fps, 0.34);
        hero = { x: D.x, y: D.y, r: R, ...squash(q), anchor: "center" };
      }
      const heroU = lf < T0 ? 0 : prog(lf, T0, T1 - T0, "travel");
      const route = items.map((it, k) => {
        const s = popIn(lf, 1 + k * 0.8, 8) * popOut(lf, 62 + k * 0.5, 8);
        if (s <= 0) return null;
        // the route behind the dot is travelled: it thins out
        const done = heroU > it.u ? 1 - 0.4 * EASE.arrive(clamp01((heroU - it.u) * 6)) : 1;
        if (it.dash) return <Stroke key={k} d={it.d} range={[0, Math.min(1, s)]} width={10 * done} />;
        return <circle key={k} cx={it.m.x} cy={it.m.y} r={6.5 * s * done} fill={C.violet} />;
      });
      const ringO = popIn(lf, -10, 12) * popOut(lf, 64, 10);
      const ringD = popIn(lf, 8, 12) * popOut(lf, 68, 10);
      const ripples = [T1, T1 + 6].map((f0, i) => {
        const u = prog(lf, f0, 18, "arrive");
        if (u <= 0 || u >= 1) return null;
        return <circle key={i} cx={D.x} cy={D.y} r={lerp(56, 160, u)} fill="none" stroke={C.violet} strokeWidth={8 * (1 - u)} />;
      });
      return {
        node: (
          <g>
            {route}
            {ringO > 0 ? <circle cx={O.x} cy={O.y} r={50 * ringO} fill="none" stroke={C.violet} strokeWidth={12 * Math.min(1, ringO)} /> : null}
            {ringD > 0 ? <circle cx={D.x} cy={D.y} r={50 * ringD} fill="none" stroke={C.violet} strokeWidth={12 * Math.min(1, ringD)} /> : null}
            {ripples}
            {/* base line: the ground both places stand on */}
            <Stroke d={linePath(O.x - 60, O.y + 110, D.x + 60, D.y + 110)} range={[prog(lf, 63, 12, "drop"), prog(lf, -8, 22, "pen")]} width={5} color={C.violet200} />
          </g>
        ),
        hero,
      };
    },
  };
})();

// ------------------------------------------------------------------ 04 Corporate events: the agenda switches on, one by one

const S4: SceneDef = (() => {
  const ys = [150, 350, 550], cx = 450, w = 420, h = 116, KR = R;
  return {
    inPose: { x: knobX(cx, w, h, 0), y: ys[2], r: KR, anchor: "center" },
    outPose: { x: knobX(cx, w, h, 1), y: ys[2], r: KR, anchor: "center" },
    render(lf, fps) {
      const onAt = [6, 21, 36];
      const hk = knobHero(lf, fps, { cx, cy: ys[2], w, h, r: KR }, onAt[2], 9);
      const caps = ys.map((cy, i) => {
        const tog = toggleAnim(lf, fps, { drawAt: -16 + i * 4, drawDur: 14, onAt: onAt[i], onDur: 9 });
        const retract = prog(lf, 64 + i * 3, 11, "drop");
        const isHero = i === 2;
        const kx = knobX(cx, w, h, tog.on);
        const ks = popIn(lf, -6 + i * 4, 10) * popOut(lf, 63 + i * 3, 8);
        return (
          <g key={i}>
            <ExitCapsule cx={cx} cy={cy} w={w} h={h} ring={SW} draw={tog.draw} on={tog.on} fill={tog.on} hideKnob retract={retract} />
            {!isHero && ks > 0 ? (
              <g transform={`translate(${kx} ${cy}) scale(${(tog.knobXf.sx ?? 1) * ks} ${(tog.knobXf.sy ?? 1) * ks})`}>
                {tog.on < 0.5 ? <circle r={KR - 5} fill="none" stroke={C.violet} strokeWidth={10} /> : <circle r={KR} fill={C.warm} />}
              </g>
            ) : null}
          </g>
        );
      });
      return { node: <g>{caps}</g>, hero: hk.pose };
    },
  };
})();

// ------------------------------------------------------------------ 05 Experiential installations: a floor that answers the visitor

const S5: SceneDef = (() => {
  const P0 = { x: 140, y: 520 }, C1 = { x: 360, y: 700 }, C2 = { x: 540, y: 20 }, P3 = { x: 770, y: 210 };
  const bez = (u: number) => {
    const v = 1 - u;
    return {
      x: v * v * v * P0.x + 3 * v * v * u * C1.x + 3 * v * u * u * C2.x + u * u * u * P3.x,
      y: v * v * v * P0.y + 3 * v * v * u * C1.y + 3 * v * u * u * C2.y + u * u * u * P3.y,
    };
  };
  const T0 = 8, T1 = 60;
  const heroAt = (lf: number) => bez(lf <= T0 ? 0 : prog(lf, T0, T1 - T0, "travel"));
  const pitch = 50;
  const grid: Array<{ x: number; y: number }> = [];
  for (let gy = 25; gy < 700; gy += pitch) for (let gx = 25; gx < 900; gx += pitch) grid.push({ x: gx, y: gy });
  const fall = (d: number) => {
    const u = clamp01(1 - d / 185);
    return u * u * (3 - 2 * u);
  };
  return {
    inPose: { x: P0.x, y: P0.y, r: R, anchor: "center" },
    outPose: { x: P3.x, y: P3.y, r: R, anchor: "center" },
    render(lf, fps) {
      const trail = Array.from({ length: 9 }, (_, k) => ({ p: heroAt(lf - k * 2.5), w: 1 - k / 9 }));
      // the floor parts around the visitor: dots under and around the hero shrink to keep a clean ring of air
      const hp = lf < T0 ? P0 : lf < T1 ? heroAt(lf) : P3;
      const dots = grid.map((g, i) => {
        const s = popIn(lf, -12 + Math.hypot(g.x - P0.x, g.y - P0.y) / 75, 10) * popOut(lf, 62 + Math.hypot(g.x - P3.x, g.y - P3.y) / 95, 9);
        if (s <= 0) return null;
        let f = 0;
        for (const t of trail) f = Math.max(f, fall(Math.hypot(g.x - t.p.x, g.y - t.p.y)) * t.w);
        const room = Math.hypot(g.x - hp.x, g.y - hp.y) - R * 1.18 - 10;
        const r = Math.min((3.6 + 13 * f) * s, Math.max(0, room));
        if (r <= 0.4) return null;
        return <circle key={i} cx={g.x} cy={g.y} r={r} fill={f > 0.02 ? C.violet : C.violet400} />;
      });
      let hero: HeroPose;
      if (lf < T0) {
        hero = { ...P0, r: R, ...squash(landQ(lf, 0, fps) + anticipation(lf, T0, 4, 0.14)), anchor: "center" };
      } else if (lf < T1) {
        const p = heroAt(lf), p2 = heroAt(lf + 1);
        const sp = Math.sin(Math.PI * clamp01((lf - T0) / (T1 - T0)));
        hero = { x: p.x, y: p.y, r: R, sx: 1 + 0.16 * sp, sy: 1 - 0.1 * sp, rot: (Math.atan2(p2.y - p.y, p2.x - p.x) * 180) / Math.PI, anchor: "center" };
      } else {
        hero = { ...P3, r: R, ...squash(landQ(lf, T1, fps, 0.26)), anchor: "center" };
      }
      return { node: <g>{dots}</g>, hero };
    },
  };
})();

// ------------------------------------------------------------------ 06 Branding & design: the capsule, constructed

const S6: SceneDef = (() => {
  const cx = 450, cy = 350, w = 520, h = 140, KR = Math.round(h * 0.27);
  const lx = cx - w / 2 + h / 2, rx = cx + w / 2 - h / 2, r = h / 2;
  const HAIR = 2.5;
  return {
    inPose: { x: lx, y: cy, r: KR, anchor: "center" },
    outPose: { x: rx, y: cy, r: KR, anchor: "center" },
    render(lf, fps) {
      const k = knobHero(lf, fps, { cx, cy, w, h, r: KR }, 36, 9);
      const guides: Array<[number, number, number, number]> = [
        [60, cy - r, 840, cy - r],
        [60, cy, 840, cy],
        [60, cy + r, 840, cy + r],
        [lx - r, 170, lx - r, 530],
        [lx, 170, lx, 530],
        [rx, 170, rx, 530],
        [rx + r, 170, rx + r, 530],
      ];
      const g = guides.map(([x0, y0, x1, y1], i) => (
        <Stroke key={i} d={linePath(x0, y0, x1, y1)} range={[prog(lf, 46 + i * 1.5, 12, "drop"), prog(lf, -14 + i * 2, 16, "pen")]} width={HAIR} color={C.violet200} />
      ));
      const circles = [lx, rx].map((x, i) => (
        <Stroke key={i} d={circlePath(x, cy, r, Math.PI)} range={[prog(lf, 48 + i * 2, 12, "drop"), prog(lf, 4 + i * 3, 16, "pen")]} width={HAIR} color={C.violet400} />
      ));
      const anchors: Array<[number, number, number]> = [
        [lx, cy - r, 0], [rx, cy - r, 1], [lx - r, cy, 2], [rx + r, cy, 3], [lx, cy + r, 4], [rx, cy + r, 5],
      ];
      const handles = anchors.map(([x, y, i]) => {
        const s = popIn(lf, 12 + i * 2, 10) * popOut(lf, 46 + i * 1.5, 9);
        if (s <= 0) return null;
        const horiz = i !== 2 && i !== 3;
        const hl = 54 * EASE.arrive(clamp01((lf - 14 - i * 2) / 12)) * (s > 0 ? Math.min(1, s) : 0);
        return (
          <g key={i}>
            {hl > 1 ? (
              <g>
                <Stroke d={horiz ? linePath(x - hl, y, x + hl, y) : linePath(x, y - hl, x, y + hl)} width={HAIR} color={C.violet400} />
                <circle cx={horiz ? x - hl : x} cy={horiz ? y : y - hl} r={5 * Math.min(1, s)} fill={C.violet400} />
                <circle cx={horiz ? x + hl : x} cy={horiz ? y : y + hl} r={5 * Math.min(1, s)} fill={C.violet400} />
              </g>
            ) : null}
            <g transform={`translate(${x} ${y}) scale(${s})`}>
              <circle r={9} fill={C.warm} stroke={C.violet} strokeWidth={4} />
            </g>
          </g>
        );
      });
      const draw = prog(lf, 1, 17, "draw");
      const retract = prog(lf, 66, 9, "drop");
      return {
        node: (
          <g>
            {g}
            {circles}
            <ExitCapsule cx={cx} cy={cy} w={w} h={h} ring={14} draw={draw} on={k.on} fill={k.on} hideKnob retract={retract} />
            {handles}
          </g>
        ),
        hero: k.pose,
      };
    },
  };
})();

// ------------------------------------------------------------------ 07 Websites & apps: tap, register, switch on

const S7: SceneDef = (() => {
  const B = { x: 30, y: 60, w: 620, h: 440, r: 28 };
  const Ph = { x: 600, y: 180, w: 250, h: 490, r: 46 };
  const CTA = { x: 72, cy: 392, w: 196, h: 64 };
  const CTAc = { x: CTA.x + CTA.w / 2, y: CTA.cy };
  const T = { cx: Ph.x + Ph.w / 2, cy: 590, w: 172, h: 84 };
  const KR = Math.round(T.h * 0.27);
  const ui = 8;
  return {
    inPose: { x: CTAc.x, y: CTAc.y, r: 22, anchor: "center" },
    outPose: { x: knobX(T.cx, T.w, T.h, 1), y: T.cy, r: KR, anchor: "center" },
    render(lf, fps) {
      const out = (i: number) => prog(lf, 62 + i, 10, "drop");
      const bDraw = prog(lf, -16, 20, "pen");
      const pDraw = prog(lf, 4, 18, "pen");
      const bar = (start: number) => prog(lf, start, 14, "enter") * (1 - out(start % 5));
      // hero: tap on the CTA (lands lf 0), hop into the phone's toggle (lands 30), switch on (lands 45)
      let hero: HeroPose;
      let on = 0;
      const tog = toggleAnim(lf, fps, { drawAt: 14, drawDur: 12, onAt: 36, onDur: 9 });
      if (lf < 18) {
        hero = { ...CTAc, r: 22, ...squash(landQ(lf, 0, fps, 0.36) + anticipation(lf, 18, 4, 0.16)), anchor: "center" };
      } else if (lf < 30) {
        const a = { x: CTAc.x, y: CTAc.y, r: 22 }, b = { x: knobX(T.cx, T.w, T.h, 0), y: T.cy, r: KR };
        const hp = hopPose(lf, fps, a, b, 18, 30, 150);
        hero = { x: hp.x, y: hp.y, r: hp.r, sx: hp.xf.sx, sy: hp.xf.sy, anchor: "bottom" };
      } else {
        on = tog.on;
        const land = squash(landQ(lf, 30, fps, 0.3));
        hero = { x: knobX(T.cx, T.w, T.h, on), y: T.cy, r: KR, sx: (tog.knobXf.sx ?? 1) * land.sx, sy: (tog.knobXf.sy ?? 1) * land.sy, anchor: "center" };
      }
      // the CTA presses when the dot lands on it
      const press = 1 - 0.07 * contactSquash(lf, 0, 6);
      const cta = popIn(lf, -10, 10) * popOut(lf, 63, 9);
      const rows = [0, 1, 2].map((i) => {
        const y = 300 + i * 72;
        const s = popIn(lf, 14 + i * 3, 10) * popOut(lf, 62 + i, 8);
        return (
          <g key={i}>
            {s > 0 ? <circle cx={Ph.x + 50} cy={y} r={17 * s} fill={C.violet200} /> : null}
            <Bar x={Ph.x + 80} cy={y - 9} w={120} h={13} p={prog(lf, 15 + i * 3, 13, "enter") * (1 - out(i))} color={C.violet} />
            <Bar x={Ph.x + 80} cy={y + 12} w={80} h={11} p={prog(lf, 17 + i * 3, 13, "enter") * (1 - out(i + 1))} color={C.violet200} />
          </g>
        );
      });
      const dotsS = popIn(lf, 0, 9) * popOut(lf, 62, 8);
      return {
        node: (
          <g>
            {/* browser */}
            <Stroke d={roundRectPath(B.x, B.y, B.w, B.h, B.r)} range={[out(4), bDraw]} width={10} />
            <Stroke d={linePath(B.x, B.y + 64, B.x + B.w, B.y + 64)} range={[out(3), prog(lf, -6, 14, "pen")]} width={6} />
            {[0, 1, 2].map((i) => (dotsS > 0 ? <circle key={i} cx={B.x + 34 + i * 26} cy={B.y + 32} r={7 * dotsS} fill={C.violet} /> : null))}
            {prog(lf, -2, 14, "pen") > 0 ? <PillStroke cx={B.x + 400} cy={B.y + 32} w={300} h={30} range={[out(2), prog(lf, -2, 14, "pen")]} width={5} /> : null}
            <Bar x={CTA.x} cy={190} w={330} h={38} p={bar(-8)} color={C.violet} />
            <Bar x={CTA.x} cy={250} w={400} h={18} p={bar(-5)} color={C.violet200} />
            <Bar x={CTA.x} cy={286} w={290} h={18} p={bar(-3)} color={C.violet200} />
            {cta > 0 ? (
              <g transform={`translate(${CTAc.x} ${CTAc.y}) scale(${cta * press} ${cta * (2 - press)})`}>
                <path d={pillShape(0, 0, CTA.w, CTA.h)} fill="none" stroke={C.violet} strokeWidth={ui} />
              </g>
            ) : null}
            {/* phone */}
            {pDraw > 0 && out(0) < 1 ? <rect x={Ph.x} y={Ph.y} width={Ph.w} height={Ph.h} rx={Ph.r} fill={C.warm} /> : null}
            <Stroke d={roundRectPath(Ph.x, Ph.y, Ph.w, Ph.h, Ph.r)} range={[out(0), pDraw]} width={10} />
            <Bar x={T.cx - 32} cy={Ph.y + 34} w={64} h={14} p={prog(lf, 12, 10, "enter") * (1 - out(1))} color={C.violet} />
            {rows}
            <ExitCapsule cx={T.cx} cy={T.cy} w={T.w} h={T.h} ring={ui} draw={tog.draw} on={on} fill={on} hideKnob retract={prog(lf, 66, 9, "drop")} />
          </g>
        ),
        hero,
      };
    },
  };
})();

export const SCENES: SceneDef[] = [S1, S2, S3, S4, S5, S6, S7];
