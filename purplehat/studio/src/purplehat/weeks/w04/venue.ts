/**
 * PheWeek-04 "Doors": the plan of one auditorium for the shared crowd simulation (../../mediums/crowd/sim.ts).
 *
 * A fan of curved seat rows faces a thrust stage; three double doors in the back wall, the waiting crowd in the
 * foyer outside. In the simulation's terms:
 *   entrances = the three foyer doors (shut until the Doors cue: the crowd presses up against them),
 *   gates     = ushers' ticket points in the back cross-aisle (a quick tear, one person a frame),
 *   halls     = the three seat blocks (left, centre, right), each entered from the cross-aisle behind it,
 *   seats     = every chair; each block fills farthest-from-its-door first, so the house fills front to back and
 *               nobody walks over a seated person.
 *
 * Type-only imports: this file also runs in plain Node for the cue export.
 */
import type { Door, Gate, Hall, Seat, Venue, Wall } from "../../mediums/crowd/sim";

type V = { x: number; y: number };
const v = (x: number, y: number): V => ({ x, y });

/** fan centre (above the frame) that every row arc and the stage front share */
/** the whole plan sits DY lower than the 0-based layout so the header gets room above it */
export const DY = 120;
export const O = v(540, 96 + DY);
export const ROW0 = 640;
export const ROW_PITCH = 34;
export const ROWS = 11;
export const SEAT_PITCH = 22;
/** radial aisles at +-AISLE_ANG (radians), each AISLE_W px wide */
export const AISLE_ANG = 0.212;
export const AISLE_W = 38;
export const STAGE_R = 598;

export const HALL = { x0: 70, x1: 1010, y0: 540 + DY, y1: 1320 + DY };
export const SEAT_X = { x0: 132, x1: 948 };
export const STAGE = { back: 556 + DY };
export const SEAT_MIN_Y = 724 + DY;
export const LED = { x0: 340, x1: 720, y: 586 + DY, t: 12 };
/** the front-of-house desk: where the show is called from (an obstacle in the cross-aisle) */
export const FOH = { x0: 488, x1: 592, y0: 1172 + DY, y1: 1206 + DY };
export const GATE_Y0 = 1146 + DY;
export const GATE_Y1 = 1290 + DY;
export const GATE_X0 = 110;
export const GATE_X1 = 970;
export const DOOR_W = 150;
export const ENT_XS = [200, 413, 667, 880];
export const GATES_PER_DOOR = 8;

export interface Row { k: number; R: number; seats: { p: V; th: number; block: number; i: number }[] }

export interface W04Venue extends Venue {
  rows: Row[];
  /** foyer columns (outside the back wall) */
  foyerCols: V[];
}

const wallH = (x0: number, x1: number, y: number, t: number, gaps: [number, number][] = []): Wall[] => {
  const out: Wall[] = [];
  let x = x0;
  for (const [g0, g1] of [...gaps].sort((a, b) => a[0] - b[0])) {
    if (g0 > x) out.push({ a: v(x, y), b: v(g0, y), t });
    x = g1;
  }
  if (x < x1) out.push({ a: v(x, y), b: v(x1, y), t });
  return out;
};

export function venueW04(): W04Venue {
  const W = 1080, H = 1920;
  // ---- seats: arcs about O; blocks split by the two radial aisles
  const rows: Row[] = [];
  const seats: Seat[] = [];
  let idx = 0;
  for (let k = 0; k < ROWS; k++) {
    const R = ROW0 + k * ROW_PITCH;
    const dth = SEAT_PITCH / R;
    const half = AISLE_W / 2 / R;
    const row: Row = { k, R, seats: [] };
    // walk outwards from the centre line in whole seat steps so the rows stay symmetric
    const n = Math.floor(Math.asin(Math.min(1, (SEAT_X.x1 - O.x) / R)) / dth);
    for (let j = -n; j <= n; j++) {
      const th = j * dth + (k % 2 ? dth / 2 : 0); // stagger alternate rows (sightlines)
      const p = v(O.x + R * Math.sin(th), O.y + R * Math.cos(th));
      if (p.x < SEAT_X.x0 || p.x > SEAT_X.x1) continue;
      if (p.y < SEAT_MIN_Y) continue; // a fan: nobody sits beside the stage
      if (Math.abs(Math.abs(th) - AISLE_ANG) < half + dth * 0.42) continue;
      const block = th < -AISLE_ANG ? 0 : th > AISLE_ANG ? 2 : 1;
      row.seats.push({ p, th, block, i: -1 });
    }
    // fill order inside a row: from the middle of each block outwards (people move in to the centre)
    const mid = [-(AISLE_ANG + 0.62) / 1, 0, AISLE_ANG + 0.62];
    row.seats.sort((a, b) => Math.abs(a.th - mid[a.block] * 0.55) - Math.abs(b.th - mid[b.block] * 0.55));
    for (const st of row.seats) {
      st.i = idx++;
      seats.push({ p: st.p, hall: st.block });
    }
    row.seats.sort((a, b) => a.th - b.th);
    rows.push(row);
  }
  // the three "logo" seats the simulation needs (P, h, E): the last three to fill, back row, one per block.
  // (In this film they are ordinary seats; E is the seat of the agent the sim calls "you".)
  const back = rows[rows.length - 1].seats;
  const pick = (b: number, side: number) => {
    const bs = back.filter((s) => s.block === b).sort((a, c) => side * (a.p.x - c.p.x));
    return bs[0];
  };
  const specials: [number, "P" | "h" | "E"][] = [
    [pick(0, -1).i, "P"],
    [pick(1, 1).i, "h"],
    [pick(2, 1).i, "E"],
  ];
  for (const [i, id] of specials) seats[i].special = id;

  // ---- halls (= blocks): each entered from the cross-aisle behind it
  // every seat is its own "door": the agent walks to a point just behind its chair and steps in (the sim picks
  // the door nearest the seat). Equal door distances keep the seats' own order, so SEAT ORDER is the fill order.
  const halls: Hall[] = [
    { id: "A" as const, x0: HALL.x0, x1: 392 },
    { id: "B" as const, x0: 392, x1: 688 },
    { id: "C" as const, x0: 688, x1: HALL.x1 },
  ].map((h, hi) => {
    const doors: Door[] = seats.filter((s) => s.hall === hi).map((s) => ({ c: v(s.p.x, s.p.y + 14), w: 20, n: v(0, 1), u: v(1, 0) }));
    return { id: h.id, x0: h.x0, x1: h.x1, door: doors[0], doors, label: v((h.x0 + h.x1) / 2, 0) };
  });

  // ---- the foyer doors (swing into the house)
  const entX = ENT_XS;
  const entrances: Door[] = entX.map((x) => ({ c: v(x, HALL.y1), w: DOOR_W, n: v(0, -1), u: v(1, 0) }));

  const T = 14;
  const walls: Wall[] = [
    ...wallH(HALL.x0, HALL.x1, HALL.y0, T),
    { a: v(HALL.x0, HALL.y0), b: v(HALL.x0, HALL.y1), t: T },
    { a: v(HALL.x1, HALL.y0), b: v(HALL.x1, HALL.y1), t: T },
    ...wallH(HALL.x0, HALL.x1, HALL.y1, T, entrances.map((e) => [e.c.x - e.w / 2, e.c.x + e.w / 2] as [number, number])),
    { a: v(FOH.x0 + 17, (FOH.y0 + FOH.y1) / 2), b: v(FOH.x1 - 17, (FOH.y0 + FOH.y1) / 2), t: FOH.y1 - FOH.y0 },
  ];

  // ---- one "gate" per person: points scattered through the back of the house just inside the doors (where an
  // usher tears your ticket). The blocks' points are interleaved across the whole width, so everyone steps in
  // straight ahead from the door they waited at, and only then turns towards their block: no jam at the doors.
  const cap = halls.map((_, hi) => seats.filter((s) => s.hall === hi).length);
  const N = cap.reduce((a, b) => a + b, 0);
  const cols = Math.ceil(Math.sqrt(N * 4.2)), rws = Math.ceil((N * 1.2) / cols);
  const pts: V[] = [];
  let seed = 9;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let i = 0; pts.length < N; i++) {
    const c = i % cols, r = Math.floor(i / cols);
    const q = v(GATE_X0 + ((GATE_X1 - GATE_X0) * (c + 0.2 + 0.6 * rnd())) / cols, GATE_Y0 + ((GATE_Y1 - GATE_Y0) * (r + 0.2 + 0.6 * rnd())) / rws);
    if (q.x > FOH.x0 - 22 && q.x < FOH.x1 + 22 && q.y > FOH.y0 - 26 && q.y < FOH.y1 + 30) continue;
    pts.push(q);
  }
  pts.sort((p, q) => p.x - q.x);
  const given = [0, 0, 0];
  const gates: Gate[] = pts.map((p, i) => {
    // weighted round robin: the block furthest behind its share takes the next point
    let best = 0, bv = -1e9;
    for (let h = 0; h < 3; h++) {
      const val = (cap[h] * (i + 1)) / N - given[h];
      if (given[h] < cap[h] && val > bv) { bv = val; best = h; }
    }
    given[best]++;
    return { p, lane: v(0, 1), laneLen: 0, hall: best, hw: 20 };
  });

  const foyerCols: V[] = [];

  return {
    key: "v", W, H,
    mark: { x: 0, y: 0, k: 1 },
    ballroom: { x0: HALL.x0, y0: HALL.y0, x1: HALL.x1, y1: HALL.y1 },
    foyer: { x0: HALL.x0, y0: HALL.y1, x1: HALL.x1, y1: H },
    walls, partitions: [], entrances, halls, gates, seats,
    grid: { ox: 0, oy: 0, s: SEAT_PITCH },
    spawn: { a: v(150, 1990), b: v(930, 1990), dir: v(0, -1) },
    agentR: 5.6,
    labels: [],
    columns: [],
    rows,
    foyerCols,
  };
}
