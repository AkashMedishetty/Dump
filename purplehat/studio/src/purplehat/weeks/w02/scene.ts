/**
 * "Conferences & PCO" as one hairline isometric machine (PhE 2027 · week 2 · Anatomy Fig. 01).
 *
 * Two inputs meet in one room. On the left the content line: abstracts drop into a hopper, ride a belt under a
 * review stamp and land in the programme board, slot by slot. On the right the people line: one delegate (the blue
 * dot) arrives, is badged at the desk and passes the gate. Both lines run into the plenary hall: the delegate takes
 * a seat among the others, and a session leaves the programme board along its rail to the speakers' ready room,
 * the speaker walks to the lectern and the slide builds on the screen. Pull back: the delegate's whole journey.
 *
 * Drawing kernel, line hierarchy and camera come from mediums/isometric (iso.ts); this file is pure:
 * buildScene(frame) returns depth-sorted drawables for one frame.
 */
import { EASE, clamp01, keys, prog, type Ease } from "../../../phe/motion";
import { drop as brandDrop } from "../../../phe/brand/phe-logo.js";
import {
  type Cam, type Frame3, type GPath, type Sample, type V2, type V3,
  along, arcTo, at, camLook, circle, depthOf, gpath, hull, lerp, lineTo, pitchV, project, rrect, upright,
} from "../../mediums/isometric/iso";
import { B, T } from "./timeline";

export type Style = "sil" | "dim" | "guide" | "hi" | "dash" | "beam" | "route";
export interface Line { pts: V2[]; closed?: boolean; st: Style; p?: [number, number] }
export interface Disc { x: number; y: number; r: number; sx: number; sy: number; ring?: boolean; o?: number }
export interface Drawable { z: number; fill?: V2[]; lines: Line[]; disc?: Disc }
export interface Scene {
  ground: Drawable[];
  items: Drawable[];
  over: Drawable[];
  cam: Cam;
  guest: Disc | null;
  /** screen points the callouts' leader lines point at, by callout number */
  anchors: Record<number, V2>;
}

/* ================================================================ world (units; y = south, z up) */

/** the delegate: about a third of the earlier isometric film's guest (12.75) */
export const RG = 3.4;
const SEAT_TOP = 4.5;

// the delegate's route: arrival pad -> desk -> gate -> hall door -> down the side -> along the aisle -> seat
export const PAD: V2 = [160, -50];
const DESK_STOP: V2 = [160, 8];
const ROUTE_PTS: V2[] = [];
lineTo(ROUTE_PTS, PAD, [160, 190]);
arcTo(ROUTE_PTS, [170, 190], 10, Math.PI, Math.PI / 2);
lineTo(ROUTE_PTS, [170, 200], [206, 200]);
export const ROUTE: GPath = gpath(ROUTE_PTS);
const S_DESK = DESK_STOP[1] - PAD[1];
export const SEAT_G: V2 = [210, 212];

// hall
const HALL = { x0: 106, y0: 106, x1: 296, y1: 306 };
const ROWS = [176, 193, 210, 227, 244];
const SEAT_Y = [146, 160, 174, 188, 212, 226, 240, 254];
const SEATS: Array<{ x: number; y: number; row: number; half: number }> = [];
ROWS.forEach((x, row) => SEAT_Y.forEach((y, j) => SEATS.push({ x, y, row, half: j < 4 ? 0 : 1 })));
const isGuestSeat = (s: { x: number; y: number }) => s.x === SEAT_G[0] && s.y === SEAT_G[1];

// programme
const HOPPER: V2 = [0, 36];
const STAMP: V2 = [0, 70];
const BELT_END: V2 = [0, 92];
const CELL_X = [-14, 10, 34];
const CELL_Y = [110, 126, 142, 158];
/** the whole content line sits up and to the left of the hall (its own coordinates are drawn shifted by this) */
const PO: V2 = [-56, -34];
const CELLS: V2[] = [];
for (const cy of CELL_Y) for (const cx of CELL_X) CELLS.push([cx, cy]);

// the session rail: programme board -> ready room by the stage
const RAIL_PTS: V2[] = [];
lineTo(RAIL_PTS, [-14 + PO[0], 110 + PO[1]], [62, 110 + PO[1]]);
arcTo(RAIL_PTS, [62, 110 + PO[1] + 12], 12, -Math.PI / 2, 0);
lineTo(RAIL_PTS, [74, 110 + PO[1] + 12], [74, 278]);
arcTo(RAIL_PTS, [86, 278], 12, Math.PI, Math.PI / 2);
lineTo(RAIL_PTS, [86, 290], [118, 290]);
const RAIL: GPath = gpath(RAIL_PTS);
const READY: V2 = [124, 290];

// stage + AV
const LECTERN: V2 = [139, 200];
const SPEAKER_AT: V2 = [131, 200];

// journey extras (05)
const HOTEL = { x0: 40, y0: -62, x1: 80, y1: -26 };
const TABLE: V2 = [262, 344];

/* ================================================================ helpers */

const E = (frame: number, start: number, dur: number, ease: keyof typeof EASE | Ease = "travel") => prog(frame, start, dur, ease);
const ringAt = (P: (x: number, y: number, z: number) => V2, F: Frame3, ring: Sample[], w: number) => ring.map((q) => P(...at(F, q.u, q.v, w)));
const dist = (a: V2, b: V2) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const offsetPath = (P: GPath, o: number, a = 0, b = P.len): V2[] => {
  const out: V2[] = [];
  for (let d = a; d <= b + 1e-6; d += 1.5) {
    const q = along(P, d);
    out.push([q.p[0] - q.t[1] * o, q.p[1] + q.t[0] * o]);
  }
  return out;
};

/* ================================================================ the delegate */

interface Guest { pos: V3; sx: number; sy: number }
function guest(frame: number): Guest | null {
  if (frame < T.pad) return null;
  if (frame < T.toDesk[0]) {
    const d = brandDrop((frame - T.pad) / 30, { H: 60, h1: 9, fadeIn: false });
    return { pos: [PAD[0], PAD[1], RG - d.y], sx: d.sx, sy: d.sy };
  }
  if (frame < T.toSeat[0]) {
    const s = keys(frame, [[T.toDesk[0], 0], [T.toDesk[1], S_DESK, EASE.arrive]]);
    const q = along(ROUTE, s);
    return { pos: [q.p[0], q.p[1], RG], sx: 1, sy: 1 };
  }
  const hopAt = T.toSeat[1] - 9;
  if (frame < hopAt) {
    const s = keys(frame, [[T.toSeat[0], S_DESK], [T.toSeat[0] + 10, S_DESK + 10, "anticipate"], [hopAt, ROUTE.len, "travel"]]);
    const q = along(ROUTE, s);
    return { pos: [q.p[0], q.p[1], RG], sx: 1, sy: 1 };
  }
  const end = ROUTE.pts[ROUTE.pts.length - 1];
  if (frame < T.toSeat[1]) {
    const u = (frame - hopAt) / (T.toSeat[1] - hopAt);
    const z = lerp(RG, SEAT_TOP + RG, u) + 4 * 9 * u * (1 - u);
    return { pos: [lerp(end[0], SEAT_G[0], u), lerp(end[1], SEAT_G[1], u), z], sx: 0.92, sy: 1.1 };
  }
  const d = brandDrop((frame - T.toSeat[1]) / 30, { H: 9, h1: 3, fadeIn: false });
  return { pos: [SEAT_G[0], SEAT_G[1], SEAT_TOP + RG - d.y], sx: d.sx, sy: d.sy };
}

/* ================================================================ camera */

/** keyed framings: [frame, world x, y, z, scale, screen x, screen y] */
const CAM_KEYS: Array<[number, number, number, number, number, number, number]> = [
  [0, 162, -4, 0, 5.0, 700, 1270],
  [T.pad + 4, 162, -4, 0, 5.0, 700, 1270],
  [T.c1 + 8, -40, 60, 8, 5.6, 560, 790],
  [T.snap + 10, -38, 66, 6, 5.4, 560, 790],
  [T.c2 + 6, 166, 12, 8, 5.8, 560, 780],
  [T.gate + 4, 166, 22, 8, 5.4, 560, 760],
  [T.c3 + 4, 202, 204, 10, 3.45, 540, 800],
  [T.toSeat[1] + 10, 204, 204, 10, 3.6, 540, 800],
  [T.c4 + 6, 122, 232, 22, 4.6, 600, 760],
  [T.speaker[1] + 6, 122, 230, 22, 4.75, 600, 760],
  [T.pull[1], 112, 140, 10, 2.62, 540, 800],
  [T.fold, 114, 142, 10, 2.68, 540, 800],
];
function camera(frame: number): Cam {
  const v = (j: number) => keys(frame, CAM_KEYS.map((k, i) => [k[0], k[j], i ? EASE.travel : undefined]) as Array<[number, number, Ease?]>);
  const S = Math.exp(keys(frame, CAM_KEYS.map((k, i) => [k[0], Math.log(k[4]), i ? EASE.travel : undefined]) as Array<[number, number, Ease?]>));
  // a slow breath in the azimuth keeps the drawing alive while it holds
  const az = 45 + 1.4 * Math.sin((frame / 30) * 0.6);
  return camLook([v(1), v(2), v(3)], [v(5), v(6)], az, 0.5, S);
}

/* ================================================================ scene */

export function buildScene(frame: number): Scene {
  const cam = camera(frame);
  const P0 = project(cam);
  const D0 = depthOf(cam);
  let OFF: V2 = [0, 0];
  const P = (x: number, y: number, z: number) => P0(x + OFF[0], y + OFF[1], z);
  const D = (x: number, y: number, z: number) => D0(x + OFF[0], y + OFF[1], z);
  const ground: Drawable[] = [];
  const items: Drawable[] = [];
  const over: Drawable[] = [];
  const front = (nx: number, ny: number) => nx * Math.sin(cam.az) + ny * Math.cos(cam.az) >= -1e-6;
  const W = (x: number, y: number, z: number) => P(x, y, z);
  const g = guest(frame);

  // the fold: every solid sinks and the pen lifts, sweeping in toward the delegate's seat
  const fd = (p: V2) => (1 - Math.min(1, dist([p[0] + OFF[0], p[1] + OFF[1]], SEAT_G) / 330)) * 12;
  const foldK = (p: V2) => 1 - E(frame, T.fold + fd(p), 10, "anticipate");
  const unplot = (p: V2) => 1 - E(frame, T.fold + fd(p) + 6, 9, "exit");
  const plotIn = (f0: number, dur: number) => E(frame, f0, dur, EASE.pen);
  const pl = (f0: number, dur: number, p: V2) => plotIn(f0, dur) * unplot(p);

  const solid = (F: Frame3, ring: Sample[], w0: number, w1: number, o: { lid?: Sample[]; crease?: Sample[]; st?: Style; plot?: number; extra?: Line[]; noFill?: boolean } = {}): Drawable => {
    if (w1 - w0 < 0.05) w1 = w0 + 0.05;
    const foot = ringAt(P, F, ring, w0);
    const lid = ringAt(P, F, o.lid ?? ring, w1);
    const h = hull(foot.concat(lid));
    const pp = o.plot ?? 1;
    const lines: Line[] = [{ pts: h, closed: true, st: o.st ?? "sil", p: [0, pp] }];
    if (o.crease) {
      const wn = (q: Sample): [number, number] => [F.U[0] * q.nu + F.V[0] * q.nv, F.U[1] * q.nu + F.V[1] * q.nv];
      const ok = o.crease.map((q) => { const n = wn(q); return front(n[0], n[1]); });
      let st = ok.findIndex((v, i) => v && !ok[(i + ok.length - 1) % ok.length]);
      if (st < 0) st = 0;
      const run: V2[] = [];
      for (let k = 0; k < ok.length && ok[(st + k) % ok.length]; k++) run.push(P(...at(F, o.crease[(st + k) % ok.length].u, o.crease[(st + k) % ok.length].v, w1)));
      if (run.length > 1) lines.push({ pts: run, st: "dim", p: [0, pp] });
    }
    if (o.extra) lines.push(...o.extra.map((l) => ({ ...l, p: l.p ?? ([0, pp] as [number, number]) })));
    const cu = ring.reduce((a, q) => a + q.u, 0) / ring.length, cv = ring.reduce((a, q) => a + q.v, 0) / ring.length;
    const cw = at(F, cu, cv, (w0 + w1) / 2);
    return { z: D(cw[0], cw[1], cw[2]), fill: o.noFill ? undefined : h, lines };
  };
  const box = (x0: number, y0: number, x1: number, y1: number, z0: number, h: number, o: Parameters<typeof solid>[4] & { r?: number; inset?: number } = {}) => {
    const r = o.r ?? 2;
    const ins = o.inset ?? 2.2;
    return solid(upright(0, 0, z0), rrect(x0, y0, x1, y1, r), 0, h, { crease: o.crease === undefined && h > 2 ? rrect(x0 + ins, y0 + ins, x1 - ins, y1 - ins, Math.max(0.4, r - 1)) : o.crease, ...o });
  };
  /** a thin sheet of paper with two hairlines of "text" */
  const sheet = (x: number, y: number, z: number, yaw: number, st: Style, plot: number, w = 7, h = 5) => {
    const F = upright(x, y, z, yaw);
    const ln = (v: number, a: number, b: number): Line => ({ pts: [P(...at(F, a, v, 0.7)), P(...at(F, b, v, 0.7))], st: "dim" });
    return solid(F, rrect(-w, -h, w, h, 1.2), 0, 0.7, { st, plot, extra: [ln(-1.8, -w + 2.4, w - 2.4), ln(1.2, -w + 2.4, w - 6)] });
  };
  const disc = (x: number, y: number, z: number, r: number, o: { ring?: boolean; sx?: number; sy?: number; o?: number } = {}): Drawable => {
    const c = P(x, y, z);
    return { z: D(x, y, z), lines: [], disc: { x: c[0], y: c[1], r: r * cam.S, sx: o.sx ?? 1, sy: o.sy ?? 1, ring: o.ring, o: o.o } };
  };
  const anchors: Record<number, V2> = {};

  /* ---------------- 01 · programme & abstracts: hopper, belt, review stamp, programme board */
  OFF = PO;
  {
    const f0 = T.plotProg;
    // hopper (an open tray the abstracts fall into)
    const kH = foldK(HOPPER);
    let p = pl(f0, 16, HOPPER);
    if (p > 0) items.push(box(HOPPER[0] - 12, HOPPER[1] - 10, HOPPER[0] + 12, HOPPER[1] + 10, 0, 9 * kH, { plot: p, inset: 1.6, r: 3 }));
    // belt with slats that run while abstracts ride it
    p = pl(f0 + 4, 16, [0, 70]);
    const kB = foldK([0, 70]);
    if (p > 0) {
      const run = keys(frame, [[T.sheets[0], 0], [T.sheets[5] + 26, 1, "travel"]]) * 60;
      const slats: Line[] = [];
      for (let i = 0; i < 9; i++) {
        const y = 47 + ((i * 5 + run) % 44);
        slats.push({ pts: [W(-7.5, y, 5 * kB), W(7.5, y, 5 * kB)], st: "dim" });
      }
      items.push(box(-9, 46, 9, 92, 0, 5 * kB, { plot: p, r: 2.5, crease: undefined, extra: slats }));
    }
    // review stamp: a gantry over the belt, its plunger presses each abstract
    p = pl(f0 + 8, 16, STAMP);
    const kS = foldK(STAMP);
    if (p > 0) {
      for (const sx of [-13, 13]) items.push(box(sx - 1.6, STAMP[1] - 1.6, sx + 1.6, STAMP[1] + 1.6, 0, 26 * kS, { plot: p, r: 0.8, crease: undefined }));
      items.push(box(-15, STAMP[1] - 2.4, 15, STAMP[1] + 2.4, 26 * kS, 3.4 * kS, { plot: p, r: 1.2, crease: undefined }));
      const presses: Array<[number, number, Ease?]> = [[0, 0]];
      T.sheets.forEach((s) => { presses.push([s + 10, 0], [s + 12, 1, EASE.drop], [s + 13, 1], [s + 18, 0, EASE.overshoot]); });
      const press = clamp01(keys(frame, presses));
      const hi = T.sheets.some((s) => frame >= s + 11 && frame < s + 17);
      const bot = lerp(16, 6.2, press) * kS;
      items.push(solid(upright(STAMP[0], STAMP[1], 26 * kS), circle(1.2, 16), -(26 * kS - bot - 4 * kS), 0, { plot: p }));
      items.push(solid(upright(STAMP[0], STAMP[1], bot), circle(4.2, 28), 0, 4 * kS, { crease: circle(2.8, 28), st: hi ? "hi" : "sil", plot: p }));
    }
    // programme board: three days by four sessions
    const BC: V2 = [10, 134];
    p = pl(f0 + 10, 20, BC);
    const kP = foldK(BC);
    if (p > 0) {
      const cellLines: Line[] = CELLS.map(([cx, cy]) => ({ pts: rrect(cx - 10, cy - 6.6, cx + 10, cy + 6.6, 1.4).map((q) => W(q.u, q.v, 3 * kP)), closed: true, st: "dim" as Style }));
      items.push(solid(upright(0, 0, 0), rrect(-28, 100, 48, 168, 3), 0, 3 * kP, { plot: p, extra: cellLines }));
      // header pills over the three days
      CELL_X.forEach((cx) => items.push(box(cx - 9, 101.6, cx + 9, 103.6, 3 * kP, 0.8 * kP, { plot: p, r: 1, crease: undefined })));
    }
    anchors[1] = W(44, 166, 3);
    // abstracts: drop into the hopper, ride to the stamp, get pressed, hop to their slot
    T.sheets.forEach((s, i) => {
      if (frame < s - 6) return;
      const cell = CELLS[i];
      let pos: V3;
      let yaw = 0;
      const land = s + 6;
      if (frame < land) {
        const u = clamp01((frame - (s - 6)) / 12);
        pos = [HOPPER[0], HOPPER[1], lerp(70, 9.4, u * u)];
        yaw = (1 - u) * 14;
      } else if (frame < s + 11) {
        const u = EASE.arrive(clamp01((frame - land) / 5));
        pos = [0, lerp(HOPPER[1], STAMP[1], u), 5.2];
      } else if (frame < s + 17) {
        const press = clamp01(keys(frame, [[s + 11, 0], [s + 12, 1, EASE.drop], [s + 14, 1], [s + 17, 0]]));
        pos = [STAMP[0], STAMP[1], 5.2 - 0.3 * press];
      } else if (frame < s + 20) {
        const u = EASE.drop(clamp01((frame - (s + 17)) / 3));
        pos = [0, lerp(STAMP[1], BELT_END[1], u), 5.2];
      } else {
        const u = EASE.travel(clamp01((frame - (s + 20)) / 6));
        const z = lerp(5.2, 3.1, u) + 4 * 16 * u * (1 - u);
        pos = [lerp(BELT_END[0], cell[0], u), lerp(BELT_END[1], cell[1], u), z];
        yaw = 0;
      }
      if (i === 0 && frame >= T.rail[0] - 2) return; // this one leaves for the ready room in 04
      const k = foldK(cell);
      const fz = frame >= T.fold ? pos[2] * k : pos[2];
      const p2 = unplot(cell);
      const hi = frame >= s + 11 && frame < s + 30;
      if (p2 > 0) items.push(sheet(pos[0], pos[1], fz, yaw, hi ? "hi" : "sil", p2));
    });
    // the rest of the programme snaps into place on 16ths
    for (let i = 6; i < 12; i++) {
      const f = T.snap + Math.round((i - 6) * 3.75);
      if (frame < f - 5) continue;
      const cell = CELLS[i];
      const d = brandDrop((frame - f) / 30, { H: 30, h1: 4, fadeIn: false });
      const p2 = unplot(cell);
      // the session that will leave for the ready room is the board's first slot (Day 1, session 1)
      if (p2 > 0) items.push(sheet(cell[0], cell[1], (3.1 - d.y) * foldK(cell), 0, "sil", p2));
    }
  }

  OFF = [0, 0];

  /* ---------------- 02 · registration & badging: pad, queue rails, desk, badge printer, gate */
  {
    const f0 = T.plotReg;
    // queue rails either side of the delegate's path, from the pad to the hall door
    const lane = gpath((() => { const o: V2[] = []; lineTo(o, PAD, [160, 102]); return o; })());
    const rp = plotIn(f0, 22) * unplot([160, 40]);
    if (rp > 0) {
      for (const o of [-8, 8]) ground.push({ z: -1e6, lines: [{ pts: offsetPath(lane, o).map((q) => W(q[0], q[1], 0)), st: "dim", p: [0, rp] }] });
    }
    // arrival pad: a socket with centre marks, waiting for the dot
    const sp = plotIn(f0 + 2, 12) * unplot(PAD);
    if (sp > 0) {
      const ring = circle(RG + 2.2, 48, PAD[0], PAD[1]).map((q) => W(q.u, q.v, 0));
      const t = 3.2;
      const c = (x0: number, y0: number, x1: number, y1: number): Line => ({ pts: [W(x0, y0, 0), W(x1, y1, 0)], st: "guide", p: [0, sp] });
      ground.push({ z: -1e6, lines: [
        { pts: ring, closed: true, st: "dim", p: [0, sp] },
        c(PAD[0] - RG - 2.2 - t, PAD[1], PAD[0] - RG + 1, PAD[1]), c(PAD[0] + RG - 1, PAD[1], PAD[0] + RG + 2.2 + t, PAD[1]),
        c(PAD[0], PAD[1] - RG - 2.2 - t, PAD[0], PAD[1] - RG + 1), c(PAD[0], PAD[1] + RG - 1, PAD[0], PAD[1] + RG + 2.2 + t),
      ] });
    }
    // desk with a kiosk screen facing the lane
    const DK: V2 = [142, 6];
    let p = pl(f0 + 4, 18, DK);
    let k = foldK(DK);
    if (p > 0) {
      items.push(box(132, -10, 150, 22, 0, 12 * k, { plot: p }));
      items.push(box(141, -2, 143, 14, 12 * k, 10 * k, { plot: p, r: 0.8, crease: undefined, st: frame >= T.toDesk[1] - 2 && frame < T.print ? "hi" : "sil" }));
    }
    // badge printer: the plunger stamps, a badge slides out onto the tray
    const PR: V2 = [180, 4];
    p = pl(f0 + 8, 18, PR);
    k = foldK(PR);
    if (p > 0) {
      const press = keys(frame, [[T.print - 4, 0], [T.print - 1, -1.2, "pulse"], [T.print + 2, 4, EASE.drop], [T.print + 9, 0, EASE.overshoot]]);
      const hgt = 14 * k;
      items.push(box(170, -8, 190, 14, 0, hgt, { plot: p, r: 3, extra: [{ pts: [W(173.5, 14, hgt * 0.5), W(186.5, 14, hgt * 0.5)], st: "sil" }] }));
      items.push(solid(upright(180, 0, hgt), circle(3.4, 24), 0, Math.max(0.2, (5 - press) * k), { crease: circle(2.2, 24), plot: p }));
      // the tray
      items.push(box(171, 16, 189, 30, 0, 1.2 * k, { plot: p, r: 1.6, crease: undefined }));
      const out = E(frame, T.print + 2, 10, EASE.arrive);
      if (out > 0) {
        const y = lerp(10, 23, out), z = lerp(hgt * 0.5, 1.2 * k, E(frame, T.print + 7, 5, "drop"));
        const tilt = keys(frame, [[T.print + 2, 0], [T.print + 10, 5], [T.print + 16, 3, "arrive"]]);
        const hiBadge = frame < T.gate + 4;
        items.push(sheet(180, y, z, tilt, hiBadge ? "hi" : "sil", p, 6, 4.4));
      }
    }
    anchors[2] = W(186, 29, 1.5);
    // the gate: a barrier arm across the lane, it lifts for the badged delegate
    const GT: V2 = [174, 34];
    p = pl(f0 + 12, 14, GT);
    k = foldK(GT);
    if (p > 0) {
      const lift = keys(frame, [[T.gate - 4, 0], [T.gate - 1, -5, "pulse"], [T.gate + 8, 80, EASE.overshoot], [T.gate + 40, 80], [T.gate + 52, 0, "travel"]]);
      const hi = frame >= T.gate - 4 && frame < T.gate + 30;
      items.push(solid(upright(GT[0], GT[1], 0), circle(1.9, 18), 0, 12 * k, { plot: p }));
      const F = pitchV(upright(GT[0], GT[1], 10 * k, 180), -lift);
      items.push(solid(F, rrect(-4, -1, 26, 1, 1), -1, 1, { st: hi ? "hi" : "sil", plot: p }));
    }
  }

  /* ---------------- 03 · the hall: walls, stage, screen, truss, lamps, PA, seats, FOH */
  {
    const f0 = T.plotHall;
    // walls as a double floor line with the two doors left open
    const wp = plotIn(f0, 26) * unplot([200, 200]);
    if (wp > 0) {
      const wall = (o: number): V2[][] => {
        const { x0, y0, x1, y1 } = HALL;
        const a: V2[] = [], b: V2[] = [];
        lineTo(a, [150 - o, y0 - o], [x0 - o, y0 - o]); lineTo(a, [x0 - o, y0 - o], [x0 - o, y1 + o]); lineTo(a, [x0 - o, y1 + o], [242 - o, y1 + o]);
        lineTo(b, [170 + o, y0 - o], [x1 + o, y0 - o]); lineTo(b, [x1 + o, y0 - o], [x1 + o, y1 + o]); lineTo(b, [x1 + o, y1 + o], [282 + o, y1 + o]);
        return [a, b];
      };
      const lines: Line[] = [];
      for (const [o, st] of [[0, "sil"], [3, "dim"]] as Array<[number, Style]>) for (const seg of wall(o)) lines.push({ pts: seg.map((q) => W(q[0], q[1], 0)), st, p: [0, wp] });
      ground.push({ z: -1e6, lines });
    }
    // aisle guide (drafting centre line) the delegate follows
    const ap = plotIn(f0 + 20, 16) * unplot([200, 200]);
    if (ap > 0) ground.push({ z: -1e6, lines: [{ pts: [W(166, 200, 0), W(290, 200, 0)], st: "guide", p: [0, ap] }] });
    // stage
    const SC: V2 = [131, 200];
    let p = pl(f0 + 6, 18, SC);
    let k = foldK(SC);
    const stH = 7 * k;
    if (p > 0) items.push(box(114, 132, 150, 268, 0, stH, { plot: p, r: 3 }));
    // screen on its legs, facing the room; scans on, later shows the session's slide
    p = pl(f0 + 12, 16, [119, 200]);
    if (p > 0) {
      const z0 = stH + 6 * k, z1 = z0 + 44 * k;
      const extra: Line[] = [];
      const fx = 121.2;
      if (k > 0.05) {
        const on = E(frame, T.screen, 12, EASE.pen);
        if (on > 0) {
          extra.push({ pts: [W(fx, 160, z0 + 3 * k), W(fx, 240, z0 + 3 * k), W(fx, 240, z1 - 3 * k), W(fx, 160, z1 - 3 * k)], closed: true, st: frame < T.screen + 22 ? "hi" : "dim", p: [0, on] });
          // scan lines
          const n = 9;
          for (let i = 0; i < n; i++) {
            const zz = z1 - 7 * k - i * ((z1 - z0 - 14 * k) / (n - 1));
            const pi = E(frame, T.screen + i * 1.3, 7, EASE.pen) * (1 - E(frame, T.slide - 6, 6, "exit"));
            if (pi > 0) extra.push({ pts: [W(fx, 166, zz), W(fx, 234, zz)], st: "dim", p: [0, pi] });
          }
        }
        // the session's slide: a title bar, three lines of text, a figure
        const sl = (i: number, a: number, b: number, zz: number, st: Style = "dim"): void => {
          const pi = E(frame, T.slide + i * 2, 8, EASE.pen);
          if (pi > 0) extra.push({ pts: [W(fx, a, zz), W(fx, b, zz)], st, p: [0, pi] });
        };
        if (frame >= T.slide) {
          sl(0, 168, 206, z1 - 10 * k, "sil");
          sl(1, 168, 196, z1 - 18 * k);
          sl(2, 168, 200, z1 - 24 * k);
          sl(3, 168, 190, z1 - 30 * k);
          const pc = E(frame, T.slide + 8, 10, EASE.pen);
          if (pc > 0) extra.push({ pts: circle(9 * k, 36).map((q) => W(fx, 220 + q.u, (z0 + z1) / 2 + q.v)), closed: true, st: "dim", p: [0, pc] });
        }
      }
      for (const y of [162, 238]) items.push(box(118.6, y - 1, 120.6, y + 1, stH, 6 * k, { plot: p, r: 0.6, crease: undefined }));
      items.push(solid(upright(0, 0, z0), rrect(118, 156, 121, 244, 1), 0, z1 - z0, { plot: p, extra }));
    }
    anchors[3] = W(150, 262, stH);
    // PA stacks either side of the stage
    p = pl(f0 + 14, 14, SC);
    if (p > 0) {
      for (const y of [123, 277]) for (let i = 0; i < 3; i++) items.push(box(124, y - 5, 134, y + 5, i * 7 * k, 6.4 * k, { plot: p, r: 1.6 }));
    }
    // truss: two towers and a laced beam, three lamps hanging from it
    p = pl(f0 + 16, 18, SC);
    if (p > 0) {
      for (const y of [140, 260]) items.push(box(126.5, y - 2.5, 131.5, y + 2.5, stH, 74 * k, { plot: p, r: 1, inset: 1 }));
      const z0 = stH + 70 * k, z1 = z0 + 6 * k;
      const lace: V2[] = [];
      for (let y = 140, i = 0; y <= 260; y += 6, i++) lace.push(W(131.6, y, i % 2 ? z1 - 1 * k : z0 + 1 * k));
      items.push(solid(upright(0, 0, z0), rrect(126.5, 138, 131.6, 262, 1.4), 0, z1 - z0, { plot: p, extra: [{ pts: lace, st: "dim" }] }));
      // lamps: down at rest, they find the room on the lamps cue, then the speaker
      const toRoom = E(frame, T.lamps, 10, EASE.overshoot);
      const toLect = E(frame, T.speaker[1] - 2, 12, EASE.travel);
      ([176, 200, 224] as number[]).forEach((y, i) => {
        const piv: V3 = [129, y, z0 - 2 * k];
        const room: V3 = [192 + i * 4, 170 + i * 30, 0];
        const lect: V3 = [SPEAKER_AT[0] + 2, SPEAKER_AT[1] + (i - 1) * 4, stH];
        const down: V3 = [150, y, 0];
        let aim: V3 = [lerp(down[0], room[0], toRoom), lerp(down[1], room[1], toRoom), lerp(down[2], room[2], toRoom)];
        aim = [lerp(aim[0], lect[0], toLect), lerp(aim[1], lect[1], toLect), lerp(aim[2], lect[2], toLect)];
        let dx = aim[0] - piv[0], dy = aim[1] - piv[1], dz = aim[2] - piv[2];
        const L = Math.hypot(dx, dy, dz) || 1; dx /= L; dy /= L; dz /= L;
        const Wv: V3 = [dx, dy, dz];
        let Uv: V3 = [-dy, dx, 0];
        const ul = Math.hypot(Uv[0], Uv[1]);
        Uv = ul < 1e-3 ? [1, 0, 0] : [Uv[0] / ul, Uv[1] / ul, 0];
        const Vv: V3 = [Wv[1] * Uv[2] - Wv[2] * Uv[1], Wv[2] * Uv[0] - Wv[0] * Uv[2], Wv[0] * Uv[1] - Wv[1] * Uv[0]];
        const F: Frame3 = { o: piv, U: Uv, V: Vv, W: Wv };
        const lit = frame >= T.lamps + 2 && k > 0.9;
        const lens = ringAt(P, F, circle(2.6, 20), 7);
        items.push(solid(F, circle(2.6, 20), 1.2, 7, { plot: p, extra: [{ pts: lens, closed: true, st: "dim" }] }));
        items.push({ z: D(piv[0], piv[1], piv[2] + 1), lines: [{ pts: [W(129, y, z0), P(...at(F, 0, 0, 1.2))], st: "sil", p: [0, p] }] });
        const bp = E(frame, T.lamps + 3 + i * 2, 10, EASE.pen) * (1 - E(frame, T.fold - 6, 8, "exit"));
        if (lit && bp > 0) {
          const pool = circle(8 + 4 * (1 - toLect), 36, aim[0], aim[1]).map((q) => W(q.u, q.v, aim[2]));
          const hh = hull(lens.concat(pool));
          const isL = (q: V2) => lens.includes(q);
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
    // lectern, centre stage, facing the room
    p = pl(f0 + 18, 12, LECTERN);
    if (p > 0) {
      const hi = frame >= T.speaker[1] - 1 && frame < T.c5 - 4;
      items.push(box(LECTERN[0] - 3, LECTERN[1] - 5, LECTERN[0] + 3, LECTERN[1] + 5, stH, 13 * k, { plot: p, r: 1.4, st: hi ? "hi" : "sil", inset: 1.2 }));
    }
    anchors[4] = W(LECTERN[0], LECTERN[1], stH + 16);
    // seats: rows face the stage; delegates fill them, row by row, on 16ths
    SEATS.forEach((s, i) => {
      const p2 = pl(f0 + 8 + s.row * 2 + (i % 8) * 0.6, 10, [s.x, s.y]);
      if (p2 <= 0) return;
      const ks = foldK([s.x, s.y]);
      items.push(box(s.x - 4.6, s.y - 5.4, s.x + 4.6, s.y + 5.4, 0, SEAT_TOP * ks, { plot: p2, r: 1.8, inset: 1.2 }));
      items.push(box(s.x + 4.8, s.y - 5.4, s.x + 6.6, s.y + 5.4, 0, 8.6 * ks, { plot: p2, r: 0.7, crease: undefined }));
      if (isGuestSeat(s)) return;
      const f = T.fill + Math.round((s.row * 2 + s.half) * 3.75);
      if (frame < f - 6) return;
      const d = brandDrop((frame - f) / 30, { H: 26, h1: 5, fadeIn: false });
      const zz = (SEAT_TOP + RG) * ks - d.y;
      const o = unplot([s.x, s.y]);
      if (o > 0) items.push(disc(s.x - 0.6, s.y, zz, RG * (0.35 + 0.65 * ks), { ring: true, sx: d.sx, sy: d.sy, o }));
    });
    // front-of-house desk at the back of the room, its faders moving
    const FOH: V2 = [276, 200];
    p = pl(f0 + 22, 12, FOH);
    k = foldK(FOH);
    if (p > 0) {
      const h = 9 * k;
      const fad: Line[] = [];
      for (let i = 0; i < 5; i++) {
        const y = 192 + i * 4;
        const tt = frame >= T.screen ? Math.sin((frame - T.screen) / 7 + i * 1.7) * 0.5 + 0.5 : 0.3;
        const xv = lerp(270, 282, tt);
        fad.push({ pts: [W(270, y, h), W(282, y, h)], st: "dim" });
        fad.push({ pts: [W(xv, y - 1.3, h), W(xv, y + 1.3, h)], st: "sil" });
      }
      items.push(box(266, 186, 286, 214, 0, h, { plot: p, r: 2.4, crease: undefined, extra: fad }));
    }
  }

  /* ---------------- 04 · speakers & sessions: the rail, the ready room, the speaker */
  {
    const f0 = T.plotHall + 10;
    const rp = plotIn(f0, 24) * unplot([74, 200]);
    if (rp > 0) {
      const a = offsetPath(RAIL, -3).map((q) => W(q[0], q[1], 0)), b = offsetPath(RAIL, 3).map((q) => W(q[0], q[1], 0));
      ground.push({ z: -1e6, lines: [{ pts: a, st: "dim", p: [0, rp] }, { pts: b, st: "dim", p: [0, rp] }] });
    }
    // ready room table with a laptop
    let p = pl(f0 + 10, 14, READY);
    const k = foldK(READY);
    if (p > 0) {
      items.push(box(READY[0] - 8, READY[1] - 9, READY[0] + 8, READY[1] + 9, 0, 9 * k, { plot: p, r: 2 }));
      const L = upright(READY[0] - 1, READY[1] + 2, 9 * k, 0);
      items.push(solid(L, rrect(-4, -5, 4, 5, 0.8), 0, 0.6, { plot: p }));
      const lid = pitchV(upright(READY[0] - 5, READY[1] + 2, 9.6 * k, 0), -78);
      items.push(solid(lid, rrect(0, -5, 8, 5, 0.8), -0.3, 0.3, { plot: p, st: frame >= T.rail[1] - 2 && frame < T.slide + 10 ? "hi" : "sil" }));
    }
    // the session leaves the board (Day 1, session 1) along the rail
    if (frame >= T.rail[0] - 2) {
      const s = keys(frame, [[T.rail[0], 0], [T.rail[0] + 4, -2, "pulse"], [T.rail[1], RAIL.len, "travel"]]);
      const q = along(RAIL, Math.max(0, s));
      const yaw = (Math.atan2(q.t[1], q.t[0]) * 180) / Math.PI;
      const lift = keys(frame, [[T.rail[0], 3.1], [T.rail[0] + 5, 4.5, "arrive"], [T.rail[1] - 4, 4.5], [T.rail[1], 9 * k + 0.6, "arrive"]]);
      const hi = frame < T.slide + 8;
      p = unplot(q.p);
      if (p > 0) items.push(sheet(q.p[0], q.p[1], lift * (frame >= T.fold ? foldK(q.p) : 1), yaw, hi ? "hi" : "sil", p));
    }
    // the speaker: waits by the laptop, then walks (hops) to the lectern on the beat
    {
      const a: V3 = [READY[0] + 1, READY[1] - 13, RG];
      const b: V3 = [SPEAKER_AT[0], SPEAKER_AT[1], 7 + RG];
      const appear = E(frame, T.plotHall + 30, 8, "arrive");
      let pos: V3 = a, sx = 1, sy = 1;
      if (frame >= T.speaker[0] && frame < T.speaker[1]) {
        const u = (frame - T.speaker[0]) / (T.speaker[1] - T.speaker[0]);
        const ue = EASE.travel(u);
        pos = [lerp(a[0], b[0], ue), lerp(a[1], b[1], ue), lerp(a[2], b[2], u) + 4 * 22 * u * (1 - u)];
        sx = 0.9; sy = 1.12;
      } else if (frame >= T.speaker[1]) {
        const d = brandDrop((frame - T.speaker[1]) / 30, { H: 12, h1: 4, fadeIn: false });
        pos = [b[0], b[1], b[2] - d.y];
        sx = d.sx; sy = d.sy;
      }
      const o = unplot([pos[0], pos[1]]) * appear;
      const ks = foldK([pos[0], pos[1]]);
      if (o > 0) items.push(disc(pos[0], pos[1], pos[2] * (frame >= T.fold ? ks : 1), RG, { ring: true, sx, sy, o }));
    }
  }

  /* ---------------- 05 · the delegate journey: hotel, the route, lunch */
  {
    const f0 = T.c5 - 6;
    // hotel: where the conference starts, the night before
    const HC: V2 = [(HOTEL.x0 + HOTEL.x1) / 2, (HOTEL.y0 + HOTEL.y1) / 2];
    let p = pl(f0, 16, HC);
    let k = foldK(HC);
    if (p > 0) {
      const h = 40 * k;
      const win: Line[] = [];
      for (let lv = 1; lv <= 4; lv++) {
        const z = (lv * 8) * k;
        win.push({ pts: [W(HOTEL.x0 + 4, HOTEL.y1, z), W(HOTEL.x1 - 4, HOTEL.y1, z)], st: "dim" });
        win.push({ pts: [W(HOTEL.x1, HOTEL.y0 + 4, z), W(HOTEL.x1, HOTEL.y1 - 4, z)], st: "dim" });
      }
      items.push(box(HOTEL.x0, HOTEL.y0, HOTEL.x1, HOTEL.y1, 0, h, { plot: p, r: 3, extra: win }));
    }
    // lunch: a round table with six stools
    p = pl(f0 + 8, 14, TABLE);
    k = foldK(TABLE);
    if (p > 0) {
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2 + 0.3;
        items.push(solid(upright(TABLE[0] + 17 * Math.cos(a), TABLE[1] + 17 * Math.sin(a), 0), circle(3, 20), 0, 4.4 * k, { crease: circle(2, 20), plot: p }));
      }
      items.push(solid(upright(TABLE[0], TABLE[1], 0), circle(11, 40), 0, 7 * k, { crease: circle(9.6, 40), plot: p }));
    }
    // the route, drawn as a dashed line along the delegate's own path: hotel -> pad -> ... -> seat -> lunch
    const rp = plotIn(T.route[0], T.route[1] - T.route[0]) * (1 - E(frame, T.fold, 10, "exit"));
    if (rp > 0) {
      const r: V2[] = [];
      lineTo(r, [HOTEL.x1 + 2, PAD[1]], [PAD[0] - RG - 3, PAD[1]]);
      r.push(...ROUTE.pts);
      lineTo(r, ROUTE.pts[ROUTE.pts.length - 1], SEAT_G);
      const back: V2[] = [];
      lineTo(back, SEAT_G, [216, 200]);
      lineTo(back, [216, 200], [252, 200]);
      arcTo(back, [252, 212], 12, -Math.PI / 2, 0);
      lineTo(back, [264, 212], [264, 322]);
      const L1 = gpath(r).len, L2 = gpath(back).len;
      const tot = L1 + L2;
      const a = clamp01((rp * tot) / L1), b = clamp01((rp * tot - L1) / L2);
      ground.push({ z: -1e6, lines: [
        { pts: r.map((q) => W(q[0], q[1], 0.2)), st: "route", p: [0, a] },
        ...(b > 0 ? [{ pts: back.map((q) => W(q[0], q[1], 0.2)), st: "dash" as Style, p: [0, b] as [number, number] }] : []),
      ] });
    }
    anchors[5] = W(TABLE[0] + 11, TABLE[1], 7);
  }

  /* ---------------- the delegate */
  let gd: Disc | null = null;
  if (g) {
    const c = P(g.pos[0], g.pos[1], g.pos[2]);
    gd = { x: c[0], y: c[1], r: RG * cam.S, sx: g.sx, sy: g.sy };
    items.push({ z: D(g.pos[0], g.pos[1], g.pos[2]), lines: [], disc: gd });
  }

  items.sort((a, b) => a.z - b.z);
  return { ground, items, over, cam, guest: gd, anchors };
}

export { B };
