/**
 * The event, as a machine. One marble-run drawn in hairline isometric on paper. Its floor is engraved with
 * grooves cut exactly along the PhE mark's master centre lines (24 units wide, round ends), so when the camera
 * rises to the plan view and the ink runs into the grooves, the machine's final state IS the mark.
 *
 * Everything here is pure: buildScene(frame, aspect) returns depth-sorted drawables for one frame.
 */
import { GEOMETRY } from "../../../phe/brand/phe-logo.js";
import { drop as brandDrop } from "../../../phe/brand/phe-logo.js";
import { EASE, clamp01, keys, prog, type Ease } from "../../../phe/motion";
import { placeLogo, type LogoPlace } from "../../../phe/Logo";
import {
  type Cam, type Frame3, type GPath, type Sample, type V2, type V3,
  along, arcTo, at, camLook, circle, clamp, depthOf, gpath, hull, lerp, lineTo, pitchV, project, rrect,
  sampleSvg, strokeOutline, upright,
} from "./iso";
import { B, T } from "./timeline";

export type Aspect = "9x16" | "16x9";
export type Style = "sil" | "dim" | "guide" | "groove" | "hi" | "dash" | "beam";
export interface Line { pts: V2[]; closed?: boolean; st: Style; p?: [number, number] }
export interface Disc { x: number; y: number; r: number; sx: number; sy: number; ang: number }
export interface Drawable { z: number; fill?: V2[]; lines: Line[]; disc?: Disc }
export interface Scene {
  ground: Drawable[];
  items: Drawable[];
  over: Drawable[];
  cam: Cam;
  /** 0..1 how far the camera has risen to plan */
  plan: number;
  place: LogoPlace;
  /** marble (screen) for the end card swap */
  marble: Disc | null;
  station: number;
}

/* ================================================================ static geometry (world = logo units) */

const STROKES = Object.fromEntries(GEOMETRY.strokes.map((s: { id: string; d: string }) => [s.id, sampleSvg(s.d, 1.2)])) as Record<string, V2[]>;
const GROOVE = Object.fromEntries(Object.entries(STROKES).map(([id, pts]) => [id, strokeOutline(pts, GEOMETRY.w / 2)])) as Record<string, V2[]>;
const DOTS = Object.fromEntries(GEOMETRY.dots.map((d: { id: string; x: number; y: number; r: number }) => [d.id, d])) as Record<string, { x: number; y: number; r: number }>;
const R = GEOMETRY.rd; // marble radius = the brand dot (12.75)

// route 1: P groove, the loop + corridor rail, up the h stem, over the arch to the catapult
const r1: V2[] = [...STROKES.P];
const pEnd = r1[r1.length - 1];
arcTo(r1, [pEnd[0], pEnd[1] + 48], 48, -Math.PI / 2, -Math.PI * 1.5);
const loopEnd = r1[r1.length - 1];
lineTo(r1, loopEnd, [131.94, loopEnd[1]]);
arcTo(r1, [131.94, 143.73], 55.3, Math.PI / 2, 0);
lineTo(r1, [187.24, 143.73], [187.24, 113.59]);
const arch = STROKES["h-arch"];
for (let i = 1; i < arch.length; i++) r1.push(arch[i]);
export const ROUTE1: GPath = gpath(r1);
const S_P = gpath(STROKES.P).len;
const S_STEM = S_P + Math.PI * 48 + (131.94 - pEnd[0]) + (Math.PI / 2) * 55.3;
const S_ARCH = S_STEM + 30.14;
const S_APEX = S_ARCH + gpath(arch).len / 2;
const S_PRINT = 128;

// route 2: E top (the stage apron), the U-turn, round the E bowl, out along the bar into the E socket
const r2: V2[] = [...STROKES["E-top"]];
const eTopEnd = r2[r2.length - 1];
const eb = STROKES["E-bowl"];
arcTo(r2, [eTopEnd[0], (eTopEnd[1] + eb[0][1]) / 2], (eb[0][1] - eTopEnd[1]) / 2, -Math.PI / 2, Math.PI / 2);
for (let i = 1; i < eb.length; i++) r2.push(eb[i]);
lineTo(r2, eb[eb.length - 1], [DOTS.E.x, DOTS.E.y]);
export const ROUTE2: GPath = gpath(r2);
const S2_TOPEND = gpath(STROKES["E-top"]).len;
const S2_CENTRE = 52;

// rails (temporary track, off the grooves): the loop/corridor, the U-turn, the run to the seat
const railPath = (a: number, b: number, P: GPath) => {
  const out: V2[] = [];
  for (let d = a; d <= b; d += 1.5) out.push(along(P, d).p);
  return gpath(out);
};
const RAIL_A = railPath(S_P, S_STEM, ROUTE1);
const RAIL_B = railPath(S2_TOPEND, S2_TOPEND + Math.PI * 27.8, ROUTE2);
const RAIL_C = railPath(ROUTE2.len - 31.9, ROUTE2.len, ROUTE2);
const offsetPath = (P: GPath, o: number): V2[] =>
  P.pts.map((_, i) => {
    const q = along(P, P.s[i]);
    return [q.p[0] - q.t[1] * o, q.p[1] + q.t[0] * o] as V2;
  });

// corridor columns
const COLS: Array<{ s: number; side: number; p: V2; yaw: number; rest: number }> = [];
for (let d = S_P + 22, i = 0; d < S_STEM - 8; d += 15, i++) {
  const q = along(ROUTE1, d);
  for (const side of [-1, 1]) {
    const o = 21 * side;
    COLS.push({ s: d, side, p: [q.p[0] - q.t[1] * o, q.p[1] + q.t[0] * o], yaw: (Math.atan2(q.t[1], q.t[0]) * 180) / Math.PI, rest: 3 + 2.2 * (0.5 + 0.5 * Math.sin(i * 0.9 + (side > 0 ? 0.6 : 0))) });
  }
}

// seats: two rows in the E's counter, facing the stage
const SEATS: Array<{ x: number; y: number; i: number }> = [];
for (let row = 0; row < 2; row++) for (let i = 0; i < 6; i++) SEATS.push({ x: 335 + i * 17 + row * 4, y: 33 + row * 14, i: i + row * 6 });

/* ================================================================ helpers */

const E = (frame: number, start: number, dur: number, ease: keyof typeof EASE | Ease = "travel") => prog(frame, start, dur, ease);
const dist2 = (a: V2, b: V2) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const ringAt = (P: (x: number, y: number, z: number) => V2, F: Frame3, ring: Sample[], w: number) => ring.map((q) => P(...at(F, q.u, q.v, w)));

/** world-space fold: every solid sinks into the floor, staggered outward from the guest's seat */
const foldOf = (frame: number, p: V2) => {
  const d = dist2(p, [DOTS.E.x, DOTS.E.y]);
  const f0 = T.fold + (1 - d / 520) * 10;
  return E(frame, f0, 10, "anticipate");
};
const unplot = (frame: number, p: V2) => {
  const d = dist2(p, [DOTS.E.x, DOTS.E.y]);
  return 1 - E(frame, T.fold + (1 - d / 520) * 10 + 8, 8, "exit");
};

/* ================================================================ marble */

interface MarbleState { pos: V3; sx: number; sy: number; ang: number; route: 0 | 1 | 2; s: number }

function catapultAngle(frame: number) {
  // rests flat; dips (anticipation), throws through 112 degrees, falls back
  return keys(frame, [
    [T.fire - 5, 0],
    [T.fire, -6, "pulse"],
    [T.fire + 6, 112, EASE.overshoot],
    [T.fire + 26, 112],
    [T.fire + 40, 0, "travel"],
  ]);
}
const CAT_PIVOT: V3 = [276.24, 99, -1];
const catFrame = (deg: number): Frame3 => pitchV(upright(CAT_PIVOT[0], CAT_PIVOT[1], CAT_PIVOT[2], 90), -deg);
const RELEASE = T.fire + 4;

function marble(frame: number): MarbleState | null {
  const start = ROUTE1.pts[0];
  if (frame < T.drop - 14) return null;
  if (frame < T.roll1[0]) {
    const d = brandDrop((frame - T.drop) / 30, { H: 300, fadeIn: false });
    return { pos: [start[0], start[1], R - d.y], sx: d.sx, sy: d.sy, ang: 0, route: 1, s: 0 };
  }
  if (frame < T.roll3[1] + 1) {
    const s = keys(frame, [
      [T.roll1[0], 0],
      [T.roll1[1], S_PRINT, "travel"],
      [T.roll2[0], S_PRINT],
      [T.roll2[1], S_APEX - 26, "pulse"],
      [T.roll3[0], S_APEX - 26],
      [T.roll3[1], ROUTE1.len, "arrive"],
    ]);
    const q = along(ROUTE1, s);
    return { pos: [q.p[0], q.p[1], R], sx: 1, sy: 1, ang: 0, route: 1, s };
  }
  if (frame < RELEASE) {
    const F = catFrame(catapultAngle(frame));
    const c = at(F, 14.6, 0, 1 + R);
    const q = along(ROUTE1, ROUTE1.len);
    const w = clamp01((frame - T.roll3[1]) / 6);
    return { pos: [lerp(q.p[0], c[0], w), lerp(q.p[1], c[1], w), lerp(R, c[2], w)], sx: 1, sy: 1, ang: 0, route: 1, s: ROUTE1.len };
  }
  const p2 = ROUTE2.pts[0];
  if (frame < T.land2) {
    const F = catFrame(catapultAngle(RELEASE));
    const p0 = at(F, 14.6, 0, 1 + R);
    const u = (frame - RELEASE) / (T.land2 - RELEASE);
    const apex = 92;
    const z = lerp(p0[2], R, u) + 4 * apex * u * (1 - u);
    const vz = (R - p0[2]) + 4 * apex * (1 - 2 * u);
    const st = Math.min(0.2, Math.abs(vz) / 900);
    return { pos: [lerp(p0[0], p2[0], u), lerp(p0[1], p2[1], u), z], sx: 1 - st * 0.45, sy: 1 + st, ang: 0, route: 2, s: 0 };
  }
  if (frame < T.roll4[0]) {
    const d = brandDrop((frame - T.land2) / 30, { H: 60, h1: 18, fadeIn: false });
    return { pos: [p2[0], p2[1], R - d.y], sx: d.sx, sy: d.sy, ang: 0, route: 2, s: 0 };
  }
  const s = keys(frame, [
    [T.roll4[0], 0],
    [T.roll4[1], S2_CENTRE, "travel"],
    [T.roll5[0], S2_CENTRE],
    [T.roll5[1], ROUTE2.len, EASE.arrive],
  ]);
  const q = along(ROUTE2, s);
  let sx = 1, sy = 1;
  const dt = frame - T.seat;
  if (dt >= 0 && dt < 10) {
    const k = Math.sin((Math.PI * dt) / 10) * Math.exp(-dt / 6) * 0.22;
    sx = 1 + 0.75 * k; sy = 1 - k;
  }
  return { pos: [q.p[0], q.p[1], R], sx, sy, ang: 0, route: 2, s };
}

/* ================================================================ camera */

const ANCHOR: Record<Aspect, V2> = { "9x16": [540, 1070], "16x9": [960, 580] };
export function endPlace(aspect: Aspect): LogoPlace {
  if (aspect === "9x16") return placeLogo("primary", { width: 700, left: 190, top: 560 });
  return placeLogo("primary", { width: 640, left: 335, top: 330, frameW: 1920, frameH: 1080 });
}

function camera(frame: number, aspect: Aspect, m: MarbleState | null): { cam: Cam; plan: number } {
  const wide = aspect === "16x9";
  const zoom = wide ? 0.82 : 1;
  // keyed framings: [frame, x, y, z, S]
  const K: Array<[number, number, number, number, number]> = [
    [0, 4, 84, 8, 6.6],
    [T.drop, 12, 80, 10, 6.2],
    [T.roll1[1], 48, 62, 10, 5.7],
    [T.print + 10, 60, 66, 10, 5.5],
    [T.roll2[0] + 4, 78, 112, 8, 4.7],
    [T.roll2[0] + 32, 128, 170, 8, 4.4],
    [T.roll2[1] - 6, 205, 105, 10, 4.6],
    [T.roll3[1], 248, 92, 12, 4.6],
    [T.fire + 4, 296, 62, 34, 3.7],
    [T.land2 + 4, 362, 10, 40, 3.9],
    [T.lamps, 372, 2, 46, 4.0],
    [T.screen + 10, 376, 6, 42, 4.1],
    [T.roll5[0] + 4, 382, 40, 30, 3.8],
    [T.pull[1], 214, 82, 18, wide ? 1.72 : 1.78],
    [T.fold, 214, 84, 14, wide ? 1.74 : 1.8],
  ];
  const v = (j: number, e: Ease) => keys(frame, K.map((k, i) => [k[0], k[j], i ? e : undefined]) as Array<[number, number, Ease?]>);
  const e = EASE.travel;
  let tx = v(1, e), ty = v(2, e), tz = v(3, e), S = v(4, e) * zoom;
  if (frame >= T.pull[1]) S = v(4, e);
  // a slow breath in the azimuth keeps the drawing alive while the camera holds
  let az = 45 + 1.6 * Math.sin((frame / 30) * 0.7);
  let k = 0.5;
  let anchor: V2 = ANCHOR[aspect];
  // through the corridor the camera follows the guest (averaged over a few frames, a little ahead of it)
  const wF = prog(frame, T.roll2[0] + 2, 14, EASE.travel) * (1 - prog(frame, T.roll2[1] - 22, 16, EASE.travel));
  if (wF > 0 && m) {
    let ax = 0, ay = 0, n = 0;
    for (let d = -4; d <= 10; d += 2) {
      const q = marble(frame + d);
      if (q && q.route === 1) { ax += q.pos[0]; ay += q.pos[1]; n++; }
    }
    if (n) { tx = lerp(tx, ax / n, wF); ty = lerp(ty, ay / n, wF); }
  }
  // rise to plan: az -> 0, k -> 1, the mark lands exactly on the end-card place
  const place = endPlace(aspect);
  const plan = E(frame, T.rise[0], T.rise[1] - T.rise[0], EASE.travel);
  if (plan > 0) {
    const c: V3 = [219.5, 80, 0];
    const to = place.px(c[0], c[1]);
    tx = lerp(tx, c[0], plan); ty = lerp(ty, c[1], plan); tz = lerp(tz, 0, plan);
    S = Math.exp(lerp(Math.log(S), Math.log(place.k), plan));
    az = lerp(az, 0, plan);
    k = Math.sin(lerp(Math.asin(0.5), Math.PI / 2, plan));
    anchor = [lerp(anchor[0], to.x, plan), lerp(anchor[1], to.y, plan)];
  }
  return { cam: camLook([tx, ty, tz], anchor, az, k, S), plan };
}

/* ================================================================ scene */

export function buildScene(frame: number, aspect: Aspect): Scene {
  const m = marble(frame);
  const { cam, plan } = camera(frame, aspect, m);
  const P = project(cam);
  const D = depthOf(cam);
  const ground: Drawable[] = [];
  const items: Drawable[] = [];
  const over: Drawable[] = [];
  const front = (nx: number, ny: number) => nx * Math.sin(cam.az) + ny * Math.cos(cam.az) >= -1e-6;

  /** a rounded solid: foot ring at w0, lid ring at w1 (optionally a different lid ring), one crease */
  const solid = (F: Frame3, ring: Sample[], w0: number, w1: number, o: { lid?: Sample[]; crease?: Sample[]; st?: Style; plot?: number; extra?: Line[]; noFill?: boolean } = {}) => {
    if (w1 - w0 < 0.05 && !o.lid) w1 = w0 + 0.05;
    const foot = ringAt(P, F, ring, w0);
    const lid = ringAt(P, F, o.lid ?? ring, w1);
    const h = hull(foot.concat(lid));
    const pl = o.plot ?? 1;
    const lines: Line[] = [{ pts: h, closed: true, st: o.st ?? "sil", p: [0, pl] }];
    if (o.crease) {
      // the crease: the camera-facing run of the inset lid ring
      const wn = (q: Sample): [number, number] => [F.U[0] * q.nu + F.V[0] * q.nv, F.U[1] * q.nu + F.V[1] * q.nv];
      const ok = o.crease.map((q) => { const n = wn(q); return front(n[0], n[1]); });
      let st = ok.findIndex((v, i) => v && !ok[(i + ok.length - 1) % ok.length]);
      if (st < 0) st = 0;
      const run: V2[] = [];
      for (let kk = 0; kk < ok.length && ok[(st + kk) % ok.length]; kk++) run.push(P(...at(F, o.crease[(st + kk) % ok.length].u, o.crease[(st + kk) % ok.length].v, w1)));
      if (run.length > 1) lines.push({ pts: run, st: "dim", p: [0, pl] });
    }
    if (o.extra) lines.push(...o.extra.map((l) => ({ ...l, p: l.p ?? ([0, pl] as [number, number]) })));
    const c = at(F, 0, 0, (w0 + w1) / 2);
    const cu = ring.reduce((a, q) => a + q.u, 0) / ring.length, cv = ring.reduce((a, q) => a + q.v, 0) / ring.length;
    const cw = at(F, cu, cv, (w0 + w1) / 2);
    void c;
    return { z: D(cw[0], cw[1], cw[2]), fill: o.noFill ? undefined : h, lines } as Drawable;
  };
  const W = (x: number, y: number, z: number) => P(x, y, z);
  const plotIn = (f0: number, dur: number) => E(frame, f0, dur, EASE.pen);

  /* ---------------- ground: board, grooves, centre lines, rails, sockets */
  const grooveWin: Record<string, [number, number]> = {
    P: [4, 30], "h-stem": [B(8), 18], "h-arch": [B(8.6), 22], "E-top": [B(12.2), 16], "E-bowl": [B(12.6), 26],
  };
  for (const id of Object.keys(GROOVE)) {
    const [f0, dur] = grooveWin[id];
    const p = plotIn(f0, dur);
    if (p <= 0) continue;
    const out = GROOVE[id].map((q) => W(q[0], q[1], 0));
    // groove floor: the same outline 3 units down, only the inner wall that faces us (dim), drawn before the rim
    const cl = STROKES[id].map((q) => W(q[0], q[1], 0));
    const guideFade = 1 - E(frame, T.rise[0], 14, "exit");
    ground.push({ z: -1e6, lines: [
      ...(guideFade > 0 ? [{ pts: cl, st: "guide" as Style, p: [0, p * guideFade] as [number, number] }] : []),
      { pts: out, closed: true, st: "groove", p: [0, p] },
    ] });
  }
  // rails: twin hairlines either side of the marble's track, laid just ahead of the guest
  const railLines = (G: GPath, laid: number, gone: number): Line[] => {
    if (laid <= 0 || gone >= 1) return [];
    const a = offsetPath(G, -6).map((q) => W(q[0], q[1], 0)), b = offsetPath(G, 6).map((q) => W(q[0], q[1], 0));
    return [{ pts: a, st: "dim", p: [gone, laid] }, { pts: b, st: "dim", p: [gone, laid] }];
  };
  const unr = (pp: V2) => 1 - unplot(frame, pp);
  {
    // corridor rail is laid ~90 units ahead of the marble
    const ms = m && m.route === 1 ? m.s : m && m.route === 2 ? 1e4 : 0;
    const laidA = frame < T.roll2[0] - 10 ? 0 : clamp01((ms + 120 - S_P) / RAIL_A.len) * plotIn(T.roll2[0] - 12, 10);
    ground.push({ z: -1e6, lines: railLines(RAIL_A, laidA, unr([110, 180])) });
    ground.push({ z: -1e6, lines: railLines(RAIL_B, plotIn(B(12.6), 14), unr([450, 41])) });
    ground.push({ z: -1e6, lines: railLines(RAIL_C, plotIn(B(13), 10), unr([410, 147])) });
  }
  // sockets: three wells with centre marks, waiting for the dots
  const sockWin: Record<string, number> = { P: 10, h: B(9), E: B(13) };
  for (const id of ["P", "h", "E"]) {
    const d = DOTS[id];
    const p = plotIn(sockWin[id], 14);
    const landed = id === "P" ? T.dots[0] : id === "h" ? T.dots[1] : T.seat + 6;
    const gone = E(frame, landed, 6, "exit");
    if (p <= 0 || gone >= 1) continue;
    const ring = circle(R + 2.4, 56, d.x, d.y).map((q) => W(q.u, q.v, 0));
    const t = 5;
    ground.push({ z: -1e6, lines: [
      { pts: ring, closed: true, st: "dim", p: [gone, p] },
      { pts: [W(d.x - R - t - 2.4, d.y, 0), W(d.x - R + 4, d.y, 0)], st: "guide", p: [gone, p] },
      { pts: [W(d.x + R - 4, d.y, 0), W(d.x + R + t + 2.4, d.y, 0)], st: "guide", p: [gone, p] },
      { pts: [W(d.x, d.y - R - t - 2.4, 0), W(d.x, d.y - R + 4, 0)], st: "guide", p: [gone, p] },
      { pts: [W(d.x, d.y + R - 4, 0), W(d.x, d.y + R + t + 2.4, 0)], st: "guide", p: [gone, p] },
    ] });
  }

  /* ---------------- 1 · registration: desk, kiosk, barrier, badge printer */
  const sink = (p: V2) => 1 - foldOf(frame, p);
  {
    const k = sink([-38, 76]);
    const pl = plotIn(6, 22) * unplot(frame, [-38, 76]);
    if (pl > 0) {
      items.push(solid(upright(0, 0, 0), rrect(-62, 44, -26, 110, 4), 0, 15 * k, { crease: rrect(-59.5, 46.5, -28.5, 107.5, 2), plot: pl }));
      // kiosk screen on the desk, facing the groove
      items.push(solid(upright(0, 0, 15 * k), rrect(-46, 60, -43.4, 86, 1), 0, 15 * k, { plot: pl }));
    }
  }
  {
    const k = sink([33, 82]);
    const pl = plotIn(14, 18) * unplot(frame, [33, 82]);
    const lift = keys(frame, [[T.gate - 4, 0], [T.gate - 1, -5, "pulse"], [T.gate + 9, 78, EASE.overshoot], [T.roll1[0] + 22, 78], [T.roll1[0] + 34, 0, "travel"],
      [T.tick[0], 0], [T.tick[0] + 6, 60, EASE.overshoot], [T.tick[1] - 2, 60], [T.tick[1] + 6, 0, "travel"]]);
    const hi = frame >= T.gate - 4 && frame < T.roll1[0] + 30;
    if (pl > 0) {
      items.push(solid(upright(33, 82, 0), circle(2.6, 20), 0, 16 * k, { plot: pl }));
      const F = pitchV(upright(33, 82, 13 * k, 180), -lift);
      items.push(solid(F, rrect(-7, -1.3, 36, 1.3, 1.3), -1.3, 1.3, { st: hi ? "hi" : "sil", plot: pl }));
    }
  }
  {
    const k = sink([63, 57]);
    const pl = plotIn(10, 22) * unplot(frame, [63, 57]);
    if (pl > 0) {
      const press = keys(frame, [[T.print - 4, 0], [T.print - 1, -1.5, "pulse"], [T.print + 2, 5, EASE.drop], [T.print + 9, 0, EASE.overshoot],
        [T.tick[1] - 1, 0], [T.tick[1] + 2, 5, EASE.drop], [T.tick[1] + 9, 0, EASE.overshoot]]);
      const hgt = 19 * k;
      items.push(solid(upright(0, 0, 0), rrect(40, 36, 86, 70, 5), 0, hgt, {
        crease: rrect(42.5, 38.5, 83.5, 67.5, 3), plot: pl,
        extra: [{ pts: [W(50, 70, hgt * 0.48), W(76, 70, hgt * 0.48)], st: "sil" }],
      }));
      items.push(solid(upright(63, 52, hgt), circle(4.6, 28), 0, Math.max(0.2, (7 - press) * k), { crease: circle(3, 28), plot: pl }));
      // badges: a fanned stack on the tray; a new one slides out of the slot on the stamp
      const fan = [-5, 3, -1];
      fan.forEach((yaw, i) => {
        items.push(solid(upright(63, 82, i * 1.3 * k, yaw), rrect(-11, -6, 11, 6, 1.6), 0, 1.0 * k, { plot: pl }));
      });
      const out = E(frame, T.print + 3, 11, EASE.arrive);
      if (out > 0 && k > 0.02) {
        const y = lerp(64, 82, out), z = lerp(hgt * 0.48, 3 * 1.3 * k, E(frame, T.print + 9, 6, "drop"));
        const tilt = keys(frame, [[T.print + 3, 0], [T.print + 12, 4], [T.print + 18, 2, "arrive"]]);
        const hiBadge = frame < T.roll2[0] + 6;
        items.push(solid(upright(63, y, z, tilt), rrect(-11, -6, 11, 6, 1.6), 0, 1.0, { st: hiBadge ? "hi" : "sil", plot: pl }));
      }
    }
  }

  /* ---------------- 2 · corridor: columns rise in a wave around the guest */
  {
    const ms = m && m.route === 1 ? m.s : m && m.route === 2 ? 1e4 : -1e4;
    const tickWave = frame >= T.tick[0] ? ((frame - T.tick[0]) / (T.tick[2] - T.tick[0])) : -1;
    for (const c of COLS) {
      const laid = clamp01((ms + 120 - c.s) / 30) * plotIn(T.roll2[0] - 12, 10);
      const pl = laid * unplot(frame, c.p);
      if (pl <= 0) continue;
      const dd = c.s - (ms + 10);
      let rise = 34 * Math.exp(-(dd * dd) / (2 * 38 * 38));
      if (tickWave >= 0 && tickWave <= 1.4) {
        const sw = S_P + tickWave * (S_STEM - S_P + 80) - 40, d2 = c.s - sw;
        rise = Math.max(rise, 18 * Math.exp(-(d2 * d2) / (2 * 30 * 30)));
      }
      const k = sink(c.p);
      const h = (c.rest + rise) * k * Math.min(1, laid * 1.2);
      items.push(solid(upright(c.p[0], c.p[1], 0, c.yaw), rrect(-3.6, -3.6, 3.6, 3.6, 1.6), 0, h, { crease: rrect(-2.4, -2.4, 2.4, 2.4, 0.8), plot: pl }));
    }
  }

  /* ---------------- doors on the arch (into the plenary) */
  {
    const ax = 231.74, ay = 69.09;
    const pl = plotIn(B(8.8), 18) * unplot(frame, [ax, ay]);
    const k = sink([ax, ay]);
    if (pl > 0) {
      const open = keys(frame, [[T.doors - 3, 0], [T.doors + 10, 17, EASE.overshoot], [T.roll3[1] + 6, 17], [T.roll3[1] + 18, 0, "travel"],
        [T.tick[2] - 2, 0], [T.tick[2] + 8, 17, EASE.overshoot]]);
      for (const sd of [-1, 1]) items.push(solid(upright(ax - 4.5, ay + sd * 19, 0), circle(2.3, 20), 0, 31 * k, { plot: pl }));
      items.push(solid(upright(ax - 4.5, ay, 31 * k), rrect(-2.4, -22, 2.4, 22, 1.2), 0, 3 * k, { plot: pl }));
      const hi = frame >= T.doors - 3 && frame < T.roll3[1] + 4;
      for (const sd of [-1, 1]) {
        const y0 = ay + sd * (0.4 + open), y1 = ay + sd * (15.6 + open);
        items.push(solid(upright(ax, 0, 0.5), rrect(-0.9, Math.min(y0, y1), 0.9, Math.max(y0, y1), 0.6), 0, 27 * k, { st: hi ? "hi" : "sil", plot: pl }));
      }
    }
  }

  /* ---------------- catapult at the arch's foot */
  {
    const pl = plotIn(B(9.4), 14) * unplot(frame, [276, 100]);
    const k = sink([276, 100]);
    if (pl > 0) {
      for (const sd of [-1, 1]) items.push(solid(upright(276.24 + sd * 9, 99, 0), rrect(-2, -4, 2, 4, 1.4), 0, 6 * k, { plot: pl }));
      const ang = catapultAngle(frame);
      const F = catFrame(ang);
      const Fk: Frame3 = { ...F, o: [F.o[0], F.o[1], F.o[2] * k] };
      const hi = frame >= T.fire - 6 && frame < T.fire + 20;
      items.push(solid(Fk, rrect(-2, -1.6, 17, 1.6, 1.4), -1, 0.6, { st: hi ? "hi" : "sil", plot: pl }));
      items.push(solid(Fk, circle(5.2, 28, 14.6, 0), 0.6, 2.4, { lid: circle(6.2, 28, 14.6, 0), st: hi ? "hi" : "sil", plot: pl }));
    }
    // the throw's path, drawn as a dashed construction curve just before it happens
    const g0 = E(frame, T.fire - 12, 10, EASE.pen), g1 = E(frame, T.land2 + 4, 12, "exit");
    if (g0 > 0 && g1 < 1) {
      const F = catFrame(catapultAngle(RELEASE));
      const p0 = at(F, 14.6, 0, 1 + R), p2 = ROUTE2.pts[0];
      const pts: V2[] = [];
      for (let i = 0; i <= 48; i++) { const u = i / 48; pts.push(P(lerp(p0[0], p2[0], u), lerp(p0[1], p2[1], u), lerp(p0[2], R, u) + 4 * 92 * u * (1 - u))); }
      over.push({ z: 1e6, lines: [{ pts, st: "dash", p: [g1, g0] }] });
    }
  }

  /* ---------------- 3 · plenary: stage, screen, truss, lamps, seats, FOH desk */
  const ePl = (f0: number, dur: number, p: V2) => plotIn(f0, dur) * unplot(frame, p);
  {
    const pl = ePl(B(12.4), 16, [375, -30]);
    const k = sink([375, -30]);
    if (pl > 0) items.push(solid(upright(0, 0, 0), rrect(316, -58, 434, -3, 3), 0, 9 * k, { crease: rrect(318.5, -55.5, 431.5, -5.5, 1.5), plot: pl }));
  }
  // screen: scans on, hairline by hairline, top to bottom
  {
    const pl = ePl(B(12.8), 16, [375, -48]);
    const k = sink([375, -48]);
    if (pl > 0) {
      const z0 = 9 * k, z1 = z0 + 52 * k;
      const extra: Line[] = [];
      const on = frame >= T.screen - 2;
      if (on && k > 0.05) {
        const n = 15;
        for (let i = 0; i < n; i++) {
          const zz = z1 - 4.5 * k - i * ((z1 - z0 - 9 * k) / (n - 1));
          const pi = E(frame, T.screen + i * 1.2, 8, EASE.pen);
          if (pi > 0) extra.push({ pts: [W(335.5, -46.6, zz), W(414.5, -46.6, zz)], st: "dim", p: [0, pi] });
        }
        const b = E(frame, T.screen, 12, EASE.pen);
        extra.push({ pts: [W(334, -46.6, z0 + 2 * k), W(416, -46.6, z0 + 2 * k), W(416, -46.6, z1 - 2 * k), W(334, -46.6, z1 - 2 * k)], closed: true, st: frame < T.screen + 26 ? "hi" : "sil", p: [0, b] });
      }
      items.push(solid(upright(0, 0, z0), rrect(332, -49.5, 418, -46.6, 1), 0, z1 - z0, { plot: pl, extra }));
    }
  }
  // truss: two towers, a laced beam hoisted on cables, lamps that find the guest
  const hoist = keys(frame, [[T.hoist - 3, 0], [T.hoist, -0.03, "pulse"], [T.hoist + 18, 1.04, EASE.arrive], [T.hoist + 26, 1, "pulse"]]);
  const beamZ = lerp(10, 94, hoist);
  {
    const pl = ePl(B(13), 18, [375, -30]);
    const k = sink([375, -30]);
    if (pl > 0) {
      for (const x of [309, 441]) items.push(solid(upright(x, -14, 0), rrect(-2.6, -2.6, 2.6, 2.6, 1), 0, 108 * k, { crease: rrect(-1.6, -1.6, 1.6, 1.6, 0.5), plot: pl }));
      const z0 = beamZ * k, z1 = z0 + 7 * k;
      const lace: V2[] = [];
      for (let x = 313, i = 0; x <= 437; x += 6, i++) lace.push(W(x, -10.8, i % 2 ? z1 - 1 * k : z0 + 1 * k));
      const cables: Line[] = [309, 441].map((x) => ({ pts: [W(x + (x < 375 ? 4 : -4), -14, 108 * k), W(x + (x < 375 ? 5 : -5), -14, z1)], st: "dim" as Style }));
      items.push(solid(upright(0, 0, z0), rrect(312, -17, 438, -11, 1.4), 0, z1 - z0, { plot: pl, extra: [{ pts: lace, st: "dim" }, ...cables] }));
      // lamps
      const on = E(frame, T.lamps, 10, EASE.overshoot);
      const LX = [337, 375, 413];
      LX.forEach((x, i) => {
        const piv: V3 = [x, -14, z0 - 2 * k];
        const tgt: V3 = m ? [m.pos[0], m.pos[1], 0] : [x, 0, 0];
        const down: V3 = [x, -14, 0];
        const wgt = clamp01(on);
        const aim: V3 = [lerp(down[0], tgt[0], wgt), lerp(down[1], tgt[1], wgt), 0];
        let dx = aim[0] - piv[0], dy = aim[1] - piv[1], dz = aim[2] - piv[2];
        const L = Math.hypot(dx, dy, dz) || 1; dx /= L; dy /= L; dz /= L;
        // frame with W along the lamp axis
        const Wv: V3 = [dx, dy, dz];
        let Uv: V3 = [-dy, dx, 0];
        const ul = Math.hypot(Uv[0], Uv[1]);
        Uv = ul < 1e-3 ? [1, 0, 0] : [Uv[0] / ul, Uv[1] / ul, 0];
        const Vv: V3 = [Wv[1] * Uv[2] - Wv[2] * Uv[1], Wv[2] * Uv[0] - Wv[0] * Uv[2], Wv[0] * Uv[1] - Wv[1] * Uv[0]];
        const F: Frame3 = { o: piv, U: Uv, V: Vv, W: Wv };
        const lit = frame >= T.lamps + 2 && k > 0.9;
        const lens = ringAt(P, F, circle(3.4, 24), 10);
        items.push(solid(F, circle(3.4, 24), 1.5, 10, { plot: pl, st: "sil", extra: [{ pts: lens, closed: true, st: lit && frame < T.screen - 2 ? "hi" : "dim" }] }));
        items.push({ z: D(piv[0], piv[1], piv[2] + 1), lines: [{ pts: [W(x, -14, z0), W(...at(F, 0, 0, 1.5))], st: "sil", p: [0, pl] }] });
        // beam: dashed cone from the lens to a pool round the guest
        const bp = E(frame, T.lamps + 3 + i * 2, 10, EASE.pen) * (1 - E(frame, T.fold - 4, 8, "exit"));
        if (lit && bp > 0) {
          const pool = circle(15, 40, aim[0], aim[1]).map((q) => W(q.u, q.v, 0));
          const hh = hull(lens.concat(pool));
          const isL = (p: V2) => lens.some((q) => q === p);
          const cone: Line[] = [];
          for (let j = 0; j < hh.length; j++) {
            const a = hh[j], b = hh[(j + 1) % hh.length];
            if (isL(a) !== isL(b)) cone.push({ pts: isL(a) ? [a, b] : [b, a], st: "beam", p: [0, bp] });
          }
          over.push({ z: 1e6, lines: cone });
          ground.push({ z: -1e6, lines: [{ pts: pool, closed: true, st: "beam", p: [0, bp] }] });
        }
      });
    }
  }
  // seats: folded flat; they stand to face the stage in a wave that starts at the guest
  {
    for (const s of SEATS) {
      const pl = ePl(B(13.2) + s.i * 0.6, 10, [s.x, s.y]);
      if (pl <= 0) continue;
      const k = sink([s.x, s.y]);
      const d = Math.hypot(s.x - 376, s.y - 13);
      const up = E(frame, T.seats + d * 0.22, 9, EASE.overshoot);
      const tickUp = frame >= T.tick[0] ? 1 - 0.35 * Math.sin(Math.PI * clamp01((frame - T.tick[0] - d * 0.2) / 10)) : 1;
      const bh = lerp(1.4, 16, up) * tickUp * k;
      items.push(solid(upright(s.x, s.y, 0), rrect(-6.6, -4.2, 6.6, 4.2, 1.8), 0, Math.max(0.6, lerp(1.4, 5.5, up) * k), { crease: rrect(-5.4, -3, 5.4, 3, 1), plot: pl }));
      items.push(solid(upright(s.x, s.y + 5.3, 0), rrect(-6.6, -1.1, 6.6, 1.1, 0.8), 0, Math.max(0.6, bh), { plot: pl }));
    }
  }
  // front-of-house desk in the E's bowl, faders that move on the beat
  {
    const pl = ePl(B(13.4), 14, [385, 108]);
    const k = sink([385, 108]);
    if (pl > 0) {
      const h = 10 * k, hb = 5 * k;
      const fad: Line[] = [];
      for (let i = 0; i < 5; i++) {
        const x = 376 + i * 4.6;
        const tt = frame >= T.screen ? Math.sin((frame - T.screen) / 7 + i * 1.7) * 0.5 + 0.5 : 0.3;
        const v = lerp(101, 113, tt);
        const zAt = (y: number) => lerp(h, hb, (y - 99) / 17);
        fad.push({ pts: [W(x, 101, zAt(101)), W(x, 114, zAt(114))], st: "dim" });
        fad.push({ pts: [W(x - 1.3, v, zAt(v)), W(x + 1.3, v, zAt(v))], st: "sil" });
      }
      items.push(solid(upright(0, 0, 0), rrect(372, 97, 398, 118, 3), 0, h, { lid: rrect(372, 97, 398, 118, 3).map((q) => ({ ...q })), plot: pl, extra: fad }));
    }
  }

  /* ---------------- the guest */
  let disc: Disc | null = null;
  if (m) {
    const c = P(m.pos[0], m.pos[1], m.pos[2]);
    const r = R * cam.S;
    disc = { x: c[0], y: c[1], r, sx: m.sx, sy: m.sy, ang: 0 };
    items.push({ z: D(m.pos[0], m.pos[1], m.pos[2]), lines: [], disc });
  }

  items.sort((a, b) => a.z - b.z);
  const station = frame < T.print + 12 ? (frame < T.print - 6 ? 0 : 1) : frame < T.roll2[1] - 4 ? 2 : frame < T.land2 - 4 ? 3 : frame < T.lamps - 4 ? 4 : frame < T.screen - 2 ? 5 : frame < T.roll5[1] ? 6 : 7;
  return { ground, items, over, cam, plan, place: endPlace(aspect), marble: disc, station };
}

export const DOT_E = DOTS.E;
export { clamp };
