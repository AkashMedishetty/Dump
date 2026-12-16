/**
 * Crowd flow for "PheMedium_crowd": a venue plan and a deterministic multi-agent simulation.
 *
 * Collision avoidance is ORCA (optimal reciprocal collision avoidance, van den Berg, Guy, Lin, Manocha 2011),
 * written here from the paper's construction: every neighbour pair gives a half-plane of permitted velocities that
 * each agent takes half the responsibility for, and each agent solves a small 2D linear program for the permitted
 * velocity closest to its preferred one. Walls are thick segments that agents are projected out of; routing is
 * by waypoints (doors, queue lanes, scan gates, hall doors, seats).
 *
 * Self-contained on purpose (no imports): the same file runs in Remotion and in plain Node (cue export).
 * Units: world px (the 9:16 plan is drawn 1:1 on the 1080x1920 frame), time in frames (30 fps).
 */

// ------------------------------------------------------------------ small vector maths
type V = { x: number; y: number };
const v = (x: number, y: number): V => ({ x, y });
const add = (a: V, b: V) => v(a.x + b.x, a.y + b.y);
const sub = (a: V, b: V) => v(a.x - b.x, a.y - b.y);
const mul = (a: V, s: number) => v(a.x * s, a.y * s);
const dot = (a: V, b: V) => a.x * b.x + a.y * b.y;
const det = (a: V, b: V) => a.x * b.y - a.y * b.x;
const absSq = (a: V) => a.x * a.x + a.y * a.y;
const len = (a: V) => Math.sqrt(absSq(a));
const norm = (a: V) => {
  const l = len(a);
  return l > 1e-9 ? mul(a, 1 / l) : v(0, 0);
};

/** deterministic PRNG (mulberry32) */
export function rng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ------------------------------------------------------------------ logo geometry -> seat field

export interface LogoGeometry {
  strokes: { id: string; d: string }[];
  dots: { id: string; x: number; y: number; r: number }[];
  /** viewBox width of the mark (438.99) */
  width: number;
}

/** sample an SVG path made of M / L / A commands (absolute) into a polyline, in logo units */
export function samplePath(d: string, step = 1.5): V[] {
  const tok = d.match(/[MLA]|-?\d*\.?\d+(?:e-?\d+)?/g) ?? [];
  const pts: V[] = [];
  let i = 0;
  let cur = v(0, 0);
  const num = () => parseFloat(tok[i++]);
  while (i < tok.length) {
    const c = tok[i++];
    if (c === "M") {
      cur = v(num(), num());
      pts.push(cur);
    } else if (c === "L") {
      const p = v(num(), num());
      const n = Math.max(1, Math.ceil(len(sub(p, cur)) / step));
      for (let k = 1; k <= n; k++) pts.push(add(cur, mul(sub(p, cur), k / n)));
      cur = p;
    } else if (c === "A") {
      const rx = num();
      num(); // ry (circular arcs only)
      num(); // rotation
      const large = num();
      const sweep = num();
      const p = v(num(), num());
      // endpoint -> centre parameterisation (circle)
      const mid = mul(add(cur, p), 0.5);
      const half = len(sub(p, cur)) / 2;
      const h = Math.sqrt(Math.max(0, rx * rx - half * half));
      const dir = norm(sub(p, cur));
      const perp = v(-dir.y, dir.x);
      const sgn = large !== sweep ? 1 : -1;
      const cc = add(mid, mul(perp, h * sgn));
      let a0 = Math.atan2(cur.y - cc.y, cur.x - cc.x);
      let a1 = Math.atan2(p.y - cc.y, p.x - cc.x);
      if (sweep && a1 < a0) a1 += 2 * Math.PI;
      if (!sweep && a1 > a0) a1 -= 2 * Math.PI;
      const n = Math.max(2, Math.ceil((Math.abs(a1 - a0) * rx) / step));
      for (let k = 1; k <= n; k++) {
        const a = a0 + ((a1 - a0) * k) / n;
        pts.push(v(cc.x + rx * Math.cos(a), cc.y + rx * Math.sin(a)));
      }
      cur = p;
    }
  }
  return pts;
}

const segDist = (p: V, a: V, b: V) => {
  const ab = sub(b, a);
  const t = Math.max(0, Math.min(1, dot(sub(p, a), ab) / Math.max(absSq(ab), 1e-9)));
  return len(sub(p, add(a, mul(ab, t))));
};

// ------------------------------------------------------------------ venue

export interface Wall { a: V; b: V; t: number }
export interface Door { c: V; w: number; /** unit normal pointing to the side the leaves swing into */ n: V; /** along-wall axis */ u: V }
export interface Hall { id: "A" | "B" | "C"; x0: number; x1: number; door: Door; /** all doors (door = doors[0]) */ doors: Door[]; label: V }
export interface Gate { p: V; /** unit vector from the gate down its queue lane */ lane: V; laneLen: number; hall: number; /** half the lane width */ hw: number }
export interface Seat { p: V; hall: number; special?: "P" | "h" | "E" }

export interface Venue {
  key: "v" | "h";
  W: number;
  H: number;
  /** logo placement in world px (plan view) */
  mark: { x: number; y: number; k: number };
  ballroom: { x0: number; y0: number; x1: number; y1: number };
  foyer: { x0: number; y0: number; x1: number; y1: number };
  walls: Wall[];
  /** partitions between halls (fold away at doors-open) */
  partitions: { x: number; y0: number; y1: number }[];
  entrances: Door[];
  halls: Hall[];
  gates: Gate[];
  seats: Seat[];
  /** hex seat grid: origin + spacing (all hall floor seats, drawn faintly) */
  grid: { ox: number; oy: number; s: number };
  /** where agents appear (off frame) and the direction they walk in */
  spawn: { a: V; b: V; dir: V };
  agentR: number;
  labels: { text: string; p: V; anchor?: "start" | "middle" | "end" }[];
  columns: V[];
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
const wallV = (x: number, y0: number, y1: number, t: number, gaps: [number, number][] = []): Wall[] =>
  wallH(y0, y1, 0, t, gaps).map((w) => ({ a: v(x, w.a.x), b: v(x, w.b.x), t }));

/** seats: hex grid points inside the mark's strokes (centre-line distance <= dMax units), plus the 3 dot seats */
function seatField(geo: LogoGeometry, mark: Venue["mark"], grid: Venue["grid"], halls: Hall[], dMax: number): Seat[] {
  const lines = geo.strokes.map((s) => samplePath(s.d, 1.2));
  const toW = (p: V) => v(mark.x + p.x * mark.k, mark.y + p.y * mark.k);
  const seats: Seat[] = [];
  const x0 = mark.x - 20, x1 = mark.x + 439 * mark.k + 20, y0 = mark.y - 20, y1 = mark.y + 160 * mark.k + 20;
  const rowH = grid.s * Math.sqrt(3) / 2;
  const r0 = Math.floor((y0 - grid.oy) / rowH), r1 = Math.ceil((y1 - grid.oy) / rowH);
  for (let r = r0; r <= r1; r++) {
    const y = grid.oy + r * rowH;
    const off = (((r % 2) + 2) % 2) * grid.s * 0.5;
    const c0 = Math.floor((x0 - grid.ox - off) / grid.s), c1 = Math.ceil((x1 - grid.ox - off) / grid.s);
    for (let c = c0; c <= c1; c++) {
      const p = v(grid.ox + off + c * grid.s, y);
      const u = v((p.x - mark.x) / mark.k, (p.y - mark.y) / mark.k);
      let best = 1e9;
      for (const L of lines) for (let k = 1; k < L.length; k++) best = Math.min(best, segDist(u, L[k - 1], L[k]));
      if (best > dMax) continue;
      // keep clear of the three logo dots (they are seats of their own)
      if (geo.dots.some((d) => len(sub(u, v(d.x, d.y))) < d.r + 7)) continue;
      const hall = halls.findIndex((h) => p.x >= h.x0 && p.x < h.x1);
      seats.push({ p, hall });
    }
  }
  for (const d of geo.dots) {
    const p = toW(v(d.x, d.y));
    seats.push({ p, hall: halls.findIndex((h) => p.x >= h.x0 && p.x < h.x1), special: d.id as "P" | "h" | "E" });
  }
  return seats;
}

/** gates (ordered left to right) go to halls in proportion to each hall's seats, so every queue drains together */
function shareGates(gates: Gate[], seats: Seat[], halls: Hall[]) {
  // a hall's load = its seats x how far they are from its door (people walk further to fill it)
  const load = halls.map((h, hi) => {
    const hs = seats.filter((s) => s.hall === hi);
    const md = hs.reduce((a, s) => a + Math.min(...h.doors.map((d) => len(sub(s.p, d.c)))), 0) / Math.max(1, hs.length);
    return hs.length * (md + 260);
  });
  const tot = load.reduce((a, b) => a + b, 0);
  let acc = 0;
  const bounds = load.map((c) => (acc += c) / tot);
  gates.forEach((g, i) => {
    const u = (i + 0.5) / gates.length;
    g.hall = bounds.findIndex((b) => u <= b + 1e-9);
  });
}

/** 9:16 plan: ballroom (three halls behind operable partitions) on top, foyer with scan gates, entrance below. */
export function venueVertical(geo: LogoGeometry): Venue {
  const W = 1080, H = 1920;
  const k = 860 / geo.width;
  const mark = { x: 110, y: 400, k };
  const ballroom = { x0: 70, y0: 300, x1: 1010, y1: 820 };
  const foyer = { x0: 70, y0: 820, x1: 1010, y1: 1440 };
  const px = (ux: number) => mark.x + ux * k;
  const partX = [px(158.5), px(300)];
  const hallX = [ballroom.x0, partX[0], partX[1], ballroom.x1];
  const hallDoorX = [px(70), px(231.74), px(368)];
  const doorW = 100;
  const halls: Hall[] = (["A", "B", "C"] as const).map((id, i) => ({
    id,
    x0: hallX[i],
    x1: hallX[i + 1],
    door: { c: v(hallDoorX[i], ballroom.y1), w: doorW, n: v(0, 1), u: v(1, 0) },
    doors: [{ c: v(hallDoorX[i], ballroom.y1), w: doorW, n: v(0, 1), u: v(1, 0) }],
    label: v((hallX[i] + hallX[i + 1]) / 2, 352),
  }));
  const entX = [330, 540, 750];
  const entrances: Door[] = entX.map((x) => ({ c: v(x, foyer.y1), w: 116, n: v(0, -1), u: v(1, 0) }));
  const T = 14; // outer wall thickness
  const walls: Wall[] = [
    ...wallH(ballroom.x0, ballroom.x1, ballroom.y0, T),
    ...wallV(ballroom.x0, ballroom.y0, foyer.y1, T),
    ...wallV(ballroom.x1, ballroom.y0, foyer.y1, T),
    ...wallH(ballroom.x0, ballroom.x1, ballroom.y1, 10, halls.map((h) => [h.door.c.x - doorW / 2, h.door.c.x + doorW / 2] as [number, number])),
    ...wallH(foyer.x0, foyer.x1, foyer.y1, T, entrances.map((e) => [e.c.x - e.w / 2, e.c.x + e.w / 2] as [number, number])),
  ];
  // a line of scan gates across the foyer; each gate feeds the hall whose door is nearest; short queue lanes below
  const gateY = 1030;
  const gates: Gate[] = [];
  const nG = 16, gx0 = 140, gx1 = 940;
  for (let g = 0; g < nG; g++) {
    const x = gx0 + ((gx1 - gx0) * g) / (nG - 1);
    gates.push({ p: v(x, gateY), lane: v(0, 1), laneLen: 120, hall: 0, hw: (gx1 - gx0) / (nG - 1) / 2 });
  }
  // gate posts + lane ropes act as thin walls (one rope between neighbouring lanes)
  const half = (gx1 - gx0) / (nG - 1) / 2;
  for (let g = 0; g <= nG; g++) {
    const x = gx0 - half + g * 2 * half;
    walls.push({ a: v(x, gateY - 12), b: v(x, gateY + 120), t: 2 });
  }
  const grid = { ox: mark.x, oy: mark.y, s: 15.5 };
  const seats = seatField(geo, mark, grid, halls, 9.6);
  shareGates(gates, seats, halls);
  const labels: Venue["labels"] = [
    ...halls.map((h) => ({ text: `HALL ${h.id}`, p: h.label, anchor: "middle" as const })),
    { text: "FOYER", p: v(130, 904), anchor: "start" },
    { text: "SCAN GATES", p: v(130, 992), anchor: "start" },
    { text: "ENTRANCE", p: v(130, 1408), anchor: "start" },
  ];
  const columns: V[] = [];
  for (const x of [ballroom.x0, 305, 540, 775, ballroom.x1]) for (const y of [ballroom.y1, 1110]) if (!(y === 1110 && (x === ballroom.x0 || x === ballroom.x1))) columns.push(v(x, y));
  return {
    key: "v", W, H, mark, ballroom, foyer, walls, partitions: partX.map((x) => ({ x, y0: ballroom.y0, y1: ballroom.y1 })),
    entrances, halls, gates, seats, grid, spawn: { a: v(230, 1950), b: v(850, 1950), dir: v(0, -1) }, agentR: 5.2, labels, columns,
  };
}

/** 16:9 plan: the same building re-planned for landscape: a wide, shallow ballroom over a long foyer. */
export function venueHorizontal(geo: LogoGeometry): Venue {
  const W = 1920, H = 1080;
  const k = 880 / geo.width;
  const ballroom = { x0: 470, y0: 96, x1: 1450, y1: 520 };
  const mark = { x: 520, y: 0, k };
  mark.y = Math.round(ballroom.y0 + 66);
  const foyer = { x0: 300, y0: 520, x1: 1620, y1: 944 };
  const px = (ux: number) => mark.x + ux * k;
  const partX = [px(158.5), px(300)];
  const hallX = [ballroom.x0, partX[0], partX[1], ballroom.x1];
  const hallDoors = [[px(28), px(122)], [px(196), px(268)], [px(332), px(414)]];
  const doorW = 84;
  const halls: Hall[] = (["A", "B", "C"] as const).map((id, i) => ({
    id,
    x0: hallX[i],
    x1: hallX[i + 1],
    door: { c: v(hallDoors[i][0], ballroom.y1), w: doorW, n: v(0, 1), u: v(1, 0) },
    doors: hallDoors[i].map((x) => ({ c: v(x, ballroom.y1), w: doorW, n: v(0, 1), u: v(1, 0) })),
    label: v((hallX[i] + hallX[i + 1]) / 2, ballroom.y0 + 40),
  }));
  const entrances: Door[] = [700, 960, 1220].map((x) => ({ c: v(x, foyer.y1), w: 116, n: v(0, -1), u: v(1, 0) }));
  const T = 14;
  const walls: Wall[] = [
    ...wallH(ballroom.x0, ballroom.x1, ballroom.y0, T),
    ...wallV(ballroom.x0, ballroom.y0, ballroom.y1, T),
    ...wallV(ballroom.x1, ballroom.y0, ballroom.y1, T),
    ...wallH(foyer.x0, ballroom.x0, foyer.y0, T),
    ...wallH(ballroom.x1, foyer.x1, foyer.y0, T),
    ...wallH(ballroom.x0, ballroom.x1, ballroom.y1, 10, halls.flatMap((h) => h.doors.map((d) => [d.c.x - doorW / 2, d.c.x + doorW / 2] as [number, number]))),
    ...wallV(foyer.x0, foyer.y0, foyer.y1, T),
    ...wallV(foyer.x1, foyer.y0, foyer.y1, T),
    ...wallH(foyer.x0, foyer.x1, foyer.y1, T, entrances.map((e) => [e.c.x - e.w / 2, e.c.x + e.w / 2] as [number, number])),
  ];
  const gateY = 628;
  const gates: Gate[] = [];
  const nG = 18, gx0 = 450, gx1 = 1470;
  const half = (gx1 - gx0) / (nG - 1) / 2;
  for (let g = 0; g < nG; g++) gates.push({ p: v(gx0 + ((gx1 - gx0) * g) / (nG - 1), gateY), lane: v(0, 1), laneLen: 80, hall: 0, hw: half });
  for (let g = 0; g <= nG; g++) {
    const x = gx0 - half + g * 2 * half;
    walls.push({ a: v(x, gateY - 12), b: v(x, gateY + 80), t: 2 });
  }
  const grid = { ox: mark.x, oy: mark.y, s: 15.5 * (k / (860 / geo.width)) };
  const seats = seatField(geo, mark, grid, halls, 9.6);
  shareGates(gates, seats, halls);
  const labels: Venue["labels"] = [
    ...halls.map((h) => ({ text: `HALL ${h.id}`, p: h.label, anchor: "middle" as const })),
    { text: "FOYER", p: v(330, 560), anchor: "start" },
    { text: "SCAN GATES", p: v(330, 604), anchor: "start" },
    { text: "ENTRANCE", p: v(330, 916), anchor: "start" },
  ];
  const columns: V[] = [];
  for (const x of [foyer.x0, 715, 960, 1205, foyer.x1]) columns.push(v(x, ballroom.y1));
  for (const x of [foyer.x0, foyer.x1]) columns.push(v(x, foyer.y1));
  return {
    key: "h", W, H, mark, ballroom, foyer, walls, partitions: partX.map((x) => ({ x, y0: ballroom.y0, y1: ballroom.y1 })),
    entrances, halls, gates, seats, grid, spawn: { a: v(560, 1130), b: v(1360, 1130), dir: v(0, -1) }, agentR: 5.2 * (k / (860 / geo.width)), labels, columns,
  };
}

// ------------------------------------------------------------------ ORCA

interface Line { point: V; direction: V }
const EPS = 1e-5;

function lp1(lines: Line[], no: number, radius: number, opt: V, dirOpt: boolean, res: { v: V }): boolean {
  const L = lines[no];
  const dp = dot(L.point, L.direction);
  const disc = dp * dp + radius * radius - absSq(L.point);
  if (disc < 0) return false;
  const sq = Math.sqrt(disc);
  let tL = -dp - sq, tR = -dp + sq;
  for (let i = 0; i < no; i++) {
    const den = det(L.direction, lines[i].direction);
    const num = det(lines[i].direction, sub(L.point, lines[i].point));
    if (Math.abs(den) <= EPS) {
      if (num < 0) return false;
      continue;
    }
    const t = num / den;
    if (den >= 0) tR = Math.min(tR, t);
    else tL = Math.max(tL, t);
    if (tL > tR) return false;
  }
  if (dirOpt) res.v = dot(opt, L.direction) > 0 ? add(L.point, mul(L.direction, tR)) : add(L.point, mul(L.direction, tL));
  else {
    const t = Math.max(tL, Math.min(tR, dot(L.direction, sub(opt, L.point))));
    res.v = add(L.point, mul(L.direction, t));
  }
  return true;
}

function lp2(lines: Line[], radius: number, opt: V, dirOpt: boolean, res: { v: V }): number {
  if (dirOpt) res.v = mul(opt, radius);
  else if (absSq(opt) > radius * radius) res.v = mul(norm(opt), radius);
  else res.v = opt;
  for (let i = 0; i < lines.length; i++) {
    if (det(lines[i].direction, sub(lines[i].point, res.v)) > 0) {
      const tmp = res.v;
      if (!lp1(lines, i, radius, opt, dirOpt, res)) {
        res.v = tmp;
        return i;
      }
    }
  }
  return lines.length;
}

function lp3(lines: Line[], begin: number, radius: number, res: { v: V }) {
  let distance = 0;
  for (let i = begin; i < lines.length; i++) {
    if (det(lines[i].direction, sub(lines[i].point, res.v)) > distance) {
      const proj: Line[] = [];
      for (let j = 0; j < i; j++) {
        const d = det(lines[i].direction, lines[j].direction);
        let point: V;
        if (Math.abs(d) <= EPS) {
          if (dot(lines[i].direction, lines[j].direction) > 0) continue;
          point = mul(add(lines[i].point, lines[j].point), 0.5);
        } else point = add(lines[i].point, mul(lines[i].direction, det(lines[j].direction, sub(lines[i].point, lines[j].point)) / d));
        proj.push({ point, direction: norm(sub(lines[j].direction, lines[i].direction)) });
      }
      const tmp = res.v;
      if (lp2(proj, radius, v(-lines[i].direction.y, lines[i].direction.x), true, res) < proj.length) res.v = tmp;
      distance = det(lines[i].direction, sub(lines[i].point, res.v));
    }
  }
}

// ------------------------------------------------------------------ simulation

export const PHASE = { off: 0, walk: 1, queue: 2, scan: 3, toHall: 4, toSeat: 5, seated: 6 } as const;

export interface SimOpts {
  frames: number;
  /** frame range in which agents enter */
  spawnFrom: number;
  spawnTo: number;
  /** frames a scan takes, min gap between two scans at one gate */
  scan: number;
  seed: number;
  /** the frame "you" (blue) spawns */
  youSpawn: number;
  /** the entrance doors are shut (the crowd gathers outside) until this frame */
  entOpen: number;
}

export interface SimResult {
  venue: Venue;
  n: number;
  frames: number;
  /** [frame][agent][x,y] */
  pos: Float32Array;
  /** [frame][agent] phase */
  phase: Uint8Array;
  spawnF: Int32Array;
  seatF: Int32Array;
  scanF: Int32Array;
  seat: Int32Array;
  /** gate each agent used */
  gate: Int32Array;
  you: number;
  /** agents seated on the P and h logo dots */
  dotAgents: { P: number; h: number; E: number };
}

interface Agent {
  i: number;
  p: V;
  vel: V;
  pref: V;
  phase: number;
  route: V[];
  ri: number;
  gate: number;
  hall: number;
  seat: number;
  spawnF: number;
  scanAt: number;
  seatF: number;
  you: boolean;
}

export function simulate(venue: Venue, o: SimOpts): SimResult {
  const R = rng(o.seed);
  const seats = venue.seats;
  const n = seats.length;
  const r = venue.agentR;
  const maxSpeed = 7.6 * (r / 5.2);
  const subN = 2;
  const dt = 1 / subN;
  const tau = 10; // frames
  const neighborDist = r * 9;

  // hall capacities
  const cap = venue.halls.map((_, h) => seats.filter((s) => s.hall === h).length);
  // spawn order: weighted round robin by capacity, "you" (hall of the E dot) spawns last
  const Eseat = seats.findIndex((s) => s.special === "E");
  const Pseat = seats.findIndex((s) => s.special === "P");
  const hseat = seats.findIndex((s) => s.special === "h");
  const left = [...cap];
  const hallOrder: number[] = [];
  const youHall = seats[Eseat].hall;
  left[youHall] -= 1;
  for (let k = 0; k < n - 1; k++) {
    // pick the hall with the most remaining share (deterministic, slightly jittered)
    let best = -1, bv = -1;
    for (let h = 0; h < left.length; h++) {
      if (left[h] <= 0) continue;
      const val = left[h] / cap[h] + R() * 0.35;
      if (val > bv) { bv = val; best = h; }
    }
    hallOrder.push(best);
    left[best]--;
  }
  // spawn frames: a gently swelling stream
  const spawnTimes: number[] = [];
  for (let k = 0; k < n - 1; k++) {
    const u = k / (n - 2);
    const shaped = Math.pow(u, 0.82); // a few early, then the rush
    spawnTimes.push(Math.round(o.spawnFrom + shaped * (o.spawnTo - o.spawnFrom)));
  }

  const agents: Agent[] = [];
  for (let k = 0; k < n; k++) {
    const isYou = k === n - 1;
    const hall = isYou ? youHall : hallOrder[k];
    const sp = venue.spawn;
    const u = R();
    let p = add(sp.a, mul(sub(sp.b, sp.a), u));
    // spread the stream in depth so it does not arrive as a wall
    p = add(p, mul(sp.dir, -R() * 60));
    if (isYou) p = venue.key === "v" ? v(560, 1950) : v(980, 1130);
    agents.push({
      i: k, p, vel: v(0, 0), pref: v(0, 0), phase: PHASE.off, route: [], ri: 0, gate: -1, hall, seat: -1,
      spawnF: isYou ? o.youSpawn : spawnTimes[k], scanAt: -1, seatF: -1, you: isYou,
    });
  }

  // seat queues per hall: farthest-from-door first; the dot seats go to the last agent of their hall
  const seatQueue: number[][] = venue.halls.map((h, hi) => {
    const list = seats.map((s, i) => ({ s, i })).filter(({ s }) => s.hall === hi && !s.special);
    const dd = (p: V) => Math.min(...h.doors.map((d) => len(sub(p, d.c))));
    list.sort((a, b) => dd(b.s.p) - dd(a.s.p));
    return list.map((x) => x.i);
  });
  const dotSeatOfHall = venue.halls.map((_, hi) => [Pseat, hseat, Eseat].filter((s) => seats[s].hall === hi));
  for (let hi = 0; hi < venue.halls.length; hi++) seatQueue[hi].push(...dotSeatOfHall[hi].filter((s) => s !== Eseat));

  const gateQ: number[][] = venue.gates.map(() => []);
  const gateBusyUntil = venue.gates.map(() => -1);
  const gateAssigned = venue.gates.map(() => 0);

  const nearestEntrance = (p: V) => {
    let best = venue.entrances[0], bd = 1e9;
    for (const e of venue.entrances) {
      const d = len(sub(e.c, p)) + (R() - 0.5) * 120;
      if (d < bd) { bd = d; best = e; }
    }
    return best;
  };

  const F = o.frames;
  const pos = new Float32Array(F * n * 2);
  const phase = new Uint8Array(F * n);
  const seatF = new Int32Array(n).fill(-1);
  const scanF = new Int32Array(n).fill(-1);
  const seatIdx = new Int32Array(n).fill(-1);

  // spatial hash
  const cell = neighborDist;
  const hash = new Map<number, number[]>();
  const key = (cx: number, cy: number) => (cx + 1000) * 4096 + (cy + 1000);

  const shut: Wall[] = venue.entrances.map((e) => ({ a: add(e.c, mul(e.u, -e.w / 2)), b: add(e.c, mul(e.u, e.w / 2)), t: 6 }));
  let fNow = 0;
  const wallPush = (a: Agent) => {
    for (const w of fNow < o.entOpen ? [...venue.walls, ...shut] : venue.walls) {
      const ab = sub(w.b, w.a);
      const t = Math.max(0, Math.min(1, dot(sub(a.p, w.a), ab) / Math.max(absSq(ab), 1e-9)));
      const q = add(w.a, mul(ab, t));
      const d = sub(a.p, q);
      const dl = len(d);
      const min = r + w.t / 2;
      if (dl < min) {
        const nn = dl > 1e-6 ? mul(d, 1 / dl) : v(-ab.y, ab.x);
        a.p = add(q, mul(norm(nn), min));
        const vn = dot(a.vel, norm(nn));
        if (vn < 0) a.vel = sub(a.vel, mul(norm(nn), vn));
      }
    }
  };

  for (let f = 0; f < F; f++) {
    fNow = f;
    // queues re-order by who is actually nearest the gate (a straggler must not hold up the line)
    gateQ.forEach((q, gi) => {
      const g = venue.gates[gi];
      const key = (i: number) => {
        const a = agents[i];
        if (a.phase === PHASE.scan) return -1e9;
        const across = Math.abs(det(g.lane, sub(a.p, g.p)));
        return dot(sub(a.p, g.p), g.lane) + (across > g.hw ? 1e4 : 0);
      };
      q.sort((x, y) => key(x) - key(y));
    });
    // spawn + routing decisions (once per frame)
    for (const a of agents) {
      if (a.phase === PHASE.off && f >= a.spawnF) {
        a.phase = PHASE.walk;
        // gate: the hall's gate with the shorter (assigned) queue
        const cands = venue.gates.map((g, gi) => ({ g, gi })).filter(({ g }) => g.hall === a.hall);
        cands.sort((x, y) => gateAssigned[x.gi] - gateAssigned[y.gi] || len(sub(x.g.p, a.p)) - len(sub(y.g.p, a.p)));
        a.gate = a.you ? cands[cands.length - 1].gi : cands[0].gi;
        gateAssigned[a.gate]++;
        const e = nearestEntrance(a.p);
        const g = venue.gates[a.gate];
        const mouth = add(g.p, mul(g.lane, g.laneLen + 16));
        const jitter = (R() - 0.5) * e.w * 0.5;
        a.route = [add(add(e.c, mul(e.n, -40)), mul(e.u, jitter)), add(add(e.c, mul(e.n, 34)), mul(e.u, jitter)), mouth];
        a.ri = 0;
      }
      if (a.phase === PHASE.walk && a.ri >= a.route.length) {
        a.phase = PHASE.queue;
        gateQ[a.gate].push(a.i);
      }
      if (a.phase === PHASE.queue) {
        const q = gateQ[a.gate];
        const g = venue.gates[a.gate];
        const idx = q.indexOf(a.i);
        if (idx === 0 && len(sub(a.p, g.p)) < 8 && f >= gateBusyUntil[a.gate]) {
          a.phase = PHASE.scan;
          a.scanAt = f;
          scanF[a.i] = f;
          gateBusyUntil[a.gate] = f + o.scan + 1;
        }
      }
      if (a.phase === PHASE.scan && f >= a.scanAt + o.scan) {
        gateQ[a.gate].shift();
        a.phase = PHASE.toHall;
        // seat: next in the hall's queue (you: the E dot)
        a.seat = a.you ? Eseat : seatQueue[a.hall].shift()!;
        seatIdx[a.i] = a.seat;
        const h = venue.halls[a.hall];
        const g = venue.gates[a.gate];
        const s = seats[a.seat].p;
        // the hall's door nearest to the seat (ties: nearest to the gate)
        const door = [...h.doors].sort((d1, d2) => len(sub(d1.c, s)) + 0.4 * len(sub(d1.c, g.p)) - (len(sub(d2.c, s)) + 0.4 * len(sub(d2.c, g.p))))[0];
        const dj = (R() - 0.5) * door.w * 0.45;
        a.route = [add(g.p, mul(g.lane, -40)), add(add(door.c, mul(door.n, 26)), v(dj, 0)), add(add(door.c, mul(door.n, -30)), v(dj, 0)), s];
        a.ri = 0;
      }
      if (a.phase === PHASE.toHall && a.ri >= a.route.length - 1) a.phase = PHASE.toSeat;
      if (a.phase === PHASE.toSeat && len(sub(a.p, seats[a.seat].p)) < 1.6) {
        a.phase = PHASE.seated;
        a.p = seats[a.seat].p;
        a.vel = v(0, 0);
        a.seatF = f;
        seatF[a.i] = f;
      }
    }

    for (let s = 0; s < subN; s++) {
      // preferred velocities
      for (const a of agents) {
        if (a.phase === PHASE.off || a.phase === PHASE.seated) continue;
        let target: V;
        let slow = 1;
        if (a.phase === PHASE.queue || a.phase === PHASE.scan) {
          const g = venue.gates[a.gate];
          const idx = gateQ[a.gate].indexOf(a.i);
          target = add(g.p, mul(g.lane, Math.max(0, idx) * (r * 2.9)));
          slow = 0.8;
          // not inside its own lane yet (or slipped into a neighbour's): go back round to the lane mouth first
          const along = dot(sub(a.p, g.p), g.lane);
          const across = Math.abs(det(g.lane, sub(a.p, g.p)));
          const inLane = across < g.hw - r * 0.6 || along > g.laneLen + 8;
          if (!inLane) {
            target = add(g.p, mul(g.lane, g.laneLen + 18));
            slow = 1;
          }
          if (a.phase === PHASE.scan) target = g.p;
        } else {
          target = a.route[Math.min(a.ri, a.route.length - 1)];
          if (a.phase === PHASE.walk && a.ri === a.route.length - 1) {
            // caught between the lane ropes on the way to its lane mouth: step back out of the lanes first
            const g = venue.gates[a.gate];
            const along = dot(sub(a.p, g.p), g.lane);
            const across = Math.abs(det(g.lane, sub(a.p, g.p)));
            if (along > -12 && along < g.laneLen + 6 && across > g.hw) target = add(a.p, mul(g.lane, g.laneLen + 20 - along));
          }
        }
        const d = sub(target, a.p);
        const dl = len(d);
        const last = a.phase === PHASE.toSeat || a.phase === PHASE.queue || a.phase === PHASE.scan;
        if ((a.phase === PHASE.walk || a.phase === PHASE.toHall) && dl < r * 3.2) {
          a.ri++;
        }
        const sp = maxSpeed * slow * (a.you ? 1.06 : 0.92 + 0.16 * ((a.i * 0.618) % 1));
        // arrive: slow down near the final target
        const want = last ? Math.min(sp, dl * (a.phase === PHASE.toSeat ? 0.6 : 1.0)) : sp;
        a.pref = dl > 1e-6 ? mul(d, want / dl) : v(0, 0);
        if (venue.key === "h" && a.phase === PHASE.walk) {
          // keep right: a small consistent bias breaks the symmetric stand-offs of two crossing streams
          const c = Math.cos(0.12), sn = Math.sin(0.12);
          a.pref = v(a.pref.x * c - a.pref.y * sn, a.pref.x * sn + a.pref.y * c);
        }
      }
      // hash moving agents
      hash.clear();
      for (const a of agents) {
        if (a.phase === PHASE.off || a.phase === PHASE.seated) continue;
        const kk = key(Math.floor(a.p.x / cell), Math.floor(a.p.y / cell));
        const b = hash.get(kk);
        if (b) b.push(a.i);
        else hash.set(kk, [a.i]);
      }
      // ORCA
      const newVel: V[] = new Array(n);
      const invTau = 1 / tau;
      for (const a of agents) {
        if (a.phase === PHASE.off || a.phase === PHASE.seated) continue;
        const lines: Line[] = [];
        const cx = Math.floor(a.p.x / cell), cy = Math.floor(a.p.y / cell);
        const neigh: { j: number; d2: number }[] = [];
        for (let ox = -1; ox <= 1; ox++)
          for (let oy = -1; oy <= 1; oy++) {
            const b = hash.get(key(cx + ox, cy + oy));
            if (!b) continue;
            for (const j of b) {
              if (j === a.i) continue;
              const d2 = absSq(sub(agents[j].p, a.p));
              if (d2 < neighborDist * neighborDist) neigh.push({ j, d2 });
            }
          }
        neigh.sort((x, y) => x.d2 - y.d2);
        // final approach to a seat: walk through the seated rows, do not negotiate
        const ghost = a.phase === PHASE.toSeat && len(sub(a.p, seats[a.seat].p)) < r * 7;
        if (!ghost)
          for (const { j } of neigh.slice(0, 10)) {
            const b = agents[j];
            if (b.phase === PHASE.toSeat && len(sub(b.p, seats[b.seat].p)) < r * 7) continue;
            const relPos = sub(b.p, a.p);
            const relVel = sub(a.vel, b.vel);
            const distSq = absSq(relPos);
            const Rr = 2 * r;
            const R2 = Rr * Rr;
            let direction: V, u: V;
            if (distSq > R2) {
              const w = sub(relVel, mul(relPos, invTau));
              const wl2 = absSq(w);
              const dp1 = dot(w, relPos);
              if (dp1 < 0 && dp1 * dp1 > R2 * wl2) {
                const wl = Math.sqrt(wl2);
                const uw = mul(w, 1 / wl);
                direction = v(uw.y, -uw.x);
                u = mul(uw, Rr * invTau - wl);
              } else {
                const leg = Math.sqrt(distSq - R2);
                if (det(relPos, w) > 0) direction = mul(v(relPos.x * leg - relPos.y * Rr, relPos.x * Rr + relPos.y * leg), 1 / distSq);
                else direction = mul(v(relPos.x * leg + relPos.y * Rr, -relPos.x * Rr + relPos.y * leg), -1 / distSq);
                u = sub(mul(direction, dot(relVel, direction)), relVel);
              }
            } else {
              const invDt = 1 / dt;
              const w = sub(relVel, mul(relPos, invDt));
              const wl = len(w);
              const uw = wl > 1e-9 ? mul(w, 1 / wl) : v(1, 0);
              direction = v(uw.y, -uw.x);
              u = mul(uw, Rr * invDt - wl);
            }
            lines.push({ point: add(a.vel, mul(u, 0.5)), direction });
          }
        const res = { v: a.pref };
        const fail = lp2(lines, maxSpeed * 1.1, a.pref, false, res);
        if (fail < lines.length) lp3(lines, fail, maxSpeed * 1.1, res);
        newVel[a.i] = res.v;
      }
      for (const a of agents) {
        if (a.phase === PHASE.off || a.phase === PHASE.seated) continue;
        // a little inertia reads as weight
        a.vel = add(mul(a.vel, 0.25), mul(newVel[a.i], 0.75));
        a.p = add(a.p, mul(a.vel, dt));
        const ghost = a.phase === PHASE.toSeat && len(sub(a.p, seats[a.seat].p)) < r * 7;
        if (!ghost) wallPush(a);
      }
    }
    for (const a of agents) {
      pos[(f * n + a.i) * 2] = a.p.x;
      pos[(f * n + a.i) * 2 + 1] = a.p.y;
      phase[f * n + a.i] = a.phase;
    }
  }

  const who = (s: number) => agents.findIndex((a) => a.seat === s);
  return {
    venue, n, frames: F, pos, phase,
    spawnF: Int32Array.from(agents.map((a) => a.spawnF)),
    seatF, scanF, seat: seatIdx, gate: Int32Array.from(agents.map((a) => a.gate)), you: n - 1,
    dotAgents: { P: who(Pseat), h: who(hseat), E: who(Eseat) },
  };
}
