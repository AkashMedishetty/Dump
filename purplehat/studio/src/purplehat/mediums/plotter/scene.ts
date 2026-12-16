/**
 * Plotter medium: a conference auditorium, built as pen-plotter paths.
 *
 * Technique (written for this film; ideas studied from fogleman/ln and LingDong-/fishdraw, both MIT, no code copied):
 *  - a small pinhole camera projects a simple 3D hall (stage, LED wall, truss + fixtures, curved rows of audience)
 *  - every element yields polylines: contours (0.5 pen) and hatching (0.2 pen) whose spacing sets the tone
 *  - hidden lines are removed "ln style": elements are emitted near-to-far, each line is chopped into short samples
 *    and tested against an occupancy mask of everything nearer; visible runs are refined by bisection
 *  - the PhE mark is reserved before anything is drawn: every line stops at the master stroke centre-lines
 *    (stroke 24 units, round caps) plus a hair of paper, so the finished drawing leaves the mark as negative space
 *  - paths are ordered like a plotter would (vpype-style greedy linesort per layer) and costed in plot time.
 * Pure TS, no DOM: the same module feeds the Remotion film and the sound cue export.
 */
import { GEOMETRY } from "../../../phe/brand/phe-logo.js";

export type Pen = 0 | 1;
/** line widths in paper units (1 unit = 1 px at zoom 1): a 0.5 and a 0.2 fine-liner */
export const PEN_W: Record<Pen, number> = { 0: 1.75, 1: 0.95 };

export interface Stroke {
  p: Float32Array; // x0 y0 x1 y1 ...
  pen: Pen;
  g: string;
  len: number;
  /** cumulative arc length at each vertex */
  acc: Float32Array;
  /** optional plot-order key inside a group (seat rank * 4 + part); NN sort happens within equal keys */
  o?: number;
}

export interface MarkPlace { x: number; y: number; k: number }

export interface PlateSpec {
  W: number;
  H: number;
  /** pinhole camera: focal (px), principal point (px), eye height (m) */
  f: number;
  cx: number;
  cy: number;
  eye: number;
  /** half width of the hall (m) */
  hall: number;
  mark: MarkPlace;
  /** rows of seats: nearest z, count */
  rowNear: number;
  rowCount: number;
  /** which row (0 = nearest) the second shot watches */
  watchRow: number;
  seed: number;
}

// ------------------------------------------------------------------ utils

export const mulberry32 = (a: number) => () => {
  a |= 0;
  a = (a + 0x6d2b79f5) | 0;
  let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

type BB = [number, number, number, number];
const bbOf = (pts: number[]): BB => {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (let i = 0; i < pts.length; i += 2) {
    x0 = Math.min(x0, pts[i]); x1 = Math.max(x1, pts[i]);
    y0 = Math.min(y0, pts[i + 1]); y1 = Math.max(y1, pts[i + 1]);
  }
  return [x0, y0, x1, y1];
};
const inPoly = (pts: number[], x: number, y: number) => {
  let c = false;
  for (let i = 0, j = pts.length - 2; i < pts.length; j = i, i += 2) {
    const xi = pts[i], yi = pts[i + 1], xj = pts[j], yj = pts[j + 1];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
};
const circlePts = (cx: number, cy: number, r: number, a0 = 0, a1 = Math.PI * 2, ry = r) => {
  const n = Math.max(10, Math.ceil(Math.abs(a1 - a0) * Math.max(r, ry) / 1.6));
  const out: number[] = [];
  for (let i = 0; i <= n; i++) {
    const a = a0 + ((a1 - a0) * i) / n;
    out.push(cx + r * Math.cos(a), cy + ry * Math.sin(a));
  }
  return out;
};

// ------------------------------------------------------------------ the mark, flattened (master geometry, uniform scale only)

/** Flatten an SVG path made of M / L / A (circular arcs) into polylines, in logo units. */
export function flattenLogoPath(d: string, step = 1.5): number[][] {
  const tok = d.match(/[MLA]|-?[\d.]+(?:e-?\d+)?/g) ?? [];
  const out: number[][] = [];
  let cur: number[] = [];
  let x = 0, y = 0, i = 0;
  const num = () => parseFloat(tok[i++]);
  while (i < tok.length) {
    const c = tok[i++];
    if (c === "M") {
      x = num(); y = num();
      cur = [x, y];
      out.push(cur);
    } else if (c === "L") {
      x = num(); y = num();
      cur.push(x, y);
    } else if (c === "A") {
      const r = num(); num(); num(); const large = num(); const sweep = num(); const x2 = num(), y2 = num();
      // endpoint -> centre (circle)
      const mx = (x - x2) / 2, my = (y - y2) / 2;
      const dd = Math.hypot(mx, my);
      const rr = Math.max(r, dd);
      const h = Math.sqrt(Math.max(0, rr * rr - dd * dd));
      const sgn = large === sweep ? -1 : 1;
      const ux = my / dd, uy = -mx / dd;
      const ccx = (x + x2) / 2 + sgn * h * ux, ccy = (y + y2) / 2 + sgn * h * uy;
      let a0 = Math.atan2(y - ccy, x - ccx), a1 = Math.atan2(y2 - ccy, x2 - ccx);
      if (sweep && a1 < a0) a1 += Math.PI * 2;
      if (!sweep && a1 > a0) a1 -= Math.PI * 2;
      const n = Math.max(6, Math.ceil((Math.abs(a1 - a0) * rr) / step));
      for (let k = 1; k <= n; k++) {
        const a = a0 + ((a1 - a0) * k) / n;
        cur.push(ccx + rr * Math.cos(a), ccy + rr * Math.sin(a));
      }
      x = x2; y = y2;
    }
  }
  return out;
}

/** paper reserved around the mark (logo units) so the later marker stroke sits in a clean channel */
export const MARK_MARGIN = 3.5;

function markTester(m: MarkPlace) {
  const segs: number[] = [];
  for (const s of GEOMETRY.strokes) {
    for (const pl of flattenLogoPath(s.d)) {
      for (let i = 0; i + 3 < pl.length; i += 2) segs.push(m.x + pl[i] * m.k, m.y + pl[i + 1] * m.k, m.x + pl[i + 2] * m.k, m.y + pl[i + 3] * m.k);
    }
  }
  const rs = (GEOMETRY.w / 2 + MARK_MARGIN) * m.k;
  const rd = (GEOMETRY.rd + MARK_MARGIN) * m.k;
  const dots = GEOMETRY.dots.map((d) => [m.x + d.x * m.k, m.y + d.y * m.k]);
  const bx0 = m.x - rd, by0 = m.y - rd, bx1 = m.x + GEOMETRY.width * m.k + rd, by1 = m.y + GEOMETRY.height * m.k + rd;
  const rs2 = rs * rs, rd2 = rd * rd;
  return (x: number, y: number) => {
    if (x < bx0 || x > bx1 || y < by0 || y > by1) return false;
    for (const [dx, dy] of dots) if ((x - dx) ** 2 + (y - dy) ** 2 < rd2) return true;
    for (let i = 0; i < segs.length; i += 4) {
      const ax = segs[i], ay = segs[i + 1], vx = segs[i + 2] - ax, vy = segs[i + 3] - ay;
      const L = vx * vx + vy * vy;
      let t = L > 0 ? ((x - ax) * vx + (y - ay) * vy) / L : 0;
      t = t < 0 ? 0 : t > 1 ? 1 : t;
      const ex = ax + t * vx - x, ey = ay + t * vy - y;
      if (ex * ex + ey * ey < rs2) return true;
    }
    return false;
  };
}

// ------------------------------------------------------------------ occupancy mask (hidden-line removal)

class Mask {
  R = 2;
  w: number;
  h: number;
  a: Uint8Array;
  constructor(W: number, H: number) {
    this.w = Math.ceil(W * this.R);
    this.h = Math.ceil(H * this.R);
    this.a = new Uint8Array(this.w * this.h);
  }
  get(x: number, y: number) {
    const i = Math.floor(x * this.R), j = Math.floor(y * this.R);
    if (i < 0 || j < 0 || i >= this.w || j >= this.h) return 1;
    return this.a[j * this.w + i];
  }
  fillPoly(pts: number[]) {
    const [, y0, , y1] = bbOf(pts);
    const j0 = Math.max(0, Math.floor(y0 * this.R)), j1 = Math.min(this.h - 1, Math.ceil(y1 * this.R));
    const xs: number[] = [];
    for (let j = j0; j <= j1; j++) {
      const yc = (j + 0.5) / this.R;
      xs.length = 0;
      for (let i = 0, k = pts.length - 2; i < pts.length; k = i, i += 2) {
        const ya = pts[k + 1], yb = pts[i + 1];
        if ((ya <= yc && yb > yc) || (yb <= yc && ya > yc)) xs.push(pts[k] + ((yc - ya) / (yb - ya)) * (pts[i] - pts[k]));
      }
      xs.sort((a, b) => a - b);
      for (let q = 0; q + 1 < xs.length; q += 2) {
        const i0 = Math.max(0, Math.ceil(xs[q] * this.R - 0.5)), i1 = Math.min(this.w - 1, Math.floor(xs[q + 1] * this.R - 0.5));
        if (i1 >= i0) this.a.fill(1, j * this.w + i0, j * this.w + i1 + 1);
      }
    }
  }
  fillFn(bb: BB, inside: (x: number, y: number) => boolean) {
    const i0 = Math.max(0, Math.floor(bb[0] * this.R)), i1 = Math.min(this.w - 1, Math.ceil(bb[2] * this.R));
    const j0 = Math.max(0, Math.floor(bb[1] * this.R)), j1 = Math.min(this.h - 1, Math.ceil(bb[3] * this.R));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) if (inside((i + 0.5) / this.R, (j + 0.5) / this.R)) this.a[j * this.w + i] = 1;
  }
}

// ------------------------------------------------------------------ the builder

export interface Scene {
  spec: PlateSpec;
  strokes: Stroke[];
  /** named anchors (paper units) the camera uses */
  anchors: Record<string, [number, number]>;
}

export function buildScene(spec: PlateSpec): Scene {
  const { W, H, f, cx, cy, eye, hall } = spec;
  const rnd = mulberry32(spec.seed);
  const mask = new Mask(W, H);
  const inMark = markTester(spec.mark);
  const strokes: Stroke[] = [];
  const anchors: Scene["anchors"] = {};
  const blocked = (x: number, y: number) => x < 0.5 || y < 0.5 || x > W - 0.5 || y > H - 0.5 || inMark(x, y) || mask.get(x, y) === 1;

  const P = (x: number, y: number, z: number): [number, number] => [cx + (f * x) / z, cy - (f * (y - eye)) / z];
  const poly3 = (pts: Array<[number, number, number]>) => pts.flatMap(([x, y, z]) => P(x, y, z));

  let curO: number | undefined = undefined;
  const push = (pts: number[], pen: Pen, g: string) => {
    if (pts.length < 4) return;
    const acc = new Float32Array(pts.length / 2);
    let L = 0;
    for (let i = 2; i < pts.length; i += 2) {
      L += Math.hypot(pts[i] - pts[i - 2], pts[i + 1] - pts[i - 1]);
      acc[i / 2] = L;
    }
    if (L < 0.7) return;
    strokes.push({ p: new Float32Array(pts), pen, g, len: L, acc, o: curO });
  };

  /** visible runs of a polyline (samples every `step`, edges refined by bisection) */
  const runs = (pts: number[], vis: (x: number, y: number) => boolean, step = 0.6): number[][] => {
    const out: number[][] = [];
    let cur: number[] | null = null;
    let px = pts[0], py = pts[1];
    let pv = vis(px, py);
    if (pv) cur = [px, py];
    for (let i = 2; i < pts.length; i += 2) {
      const bx = pts[i], by = pts[i + 1];
      const ax = pts[i - 2], ay = pts[i - 1];
      const L = Math.hypot(bx - ax, by - ay);
      const n = Math.max(1, Math.ceil(L / step));
      for (let s = 1; s <= n; s++) {
        const t = s / n;
        const x = ax + (bx - ax) * t, y = ay + (by - ay) * t;
        const v = vis(x, y);
        if (v !== pv) {
          // bisection between (px,py) and (x,y)
          let lo = 0, hi = 1;
          for (let k = 0; k < 7; k++) {
            const m = (lo + hi) / 2;
            if (vis(px + (x - px) * m, py + (y - py) * m) === pv) lo = m; else hi = m;
          }
          const m = pv ? lo : hi;
          const ex = px + (x - px) * m, ey = py + (y - py) * m;
          if (pv && cur) { cur.push(ex, ey); out.push(cur); cur = null; }
          else cur = [ex, ey];
        }
        pv = v;
        px = x; py = y;
      }
      if (pv && cur) cur.push(bx, by);
    }
    if (pv && cur) out.push(cur);
    return out;
  };

  const vis0 = (x: number, y: number) => !blocked(x, y);
  /** contour line, hidden parts removed */
  const line = (pts: number[], pen: Pen, g: string) => {
    for (const r of runs(pts, vis0)) push(r, pen, g);
  };
  /** hatching of a region: parallel lines at `angle` (deg), `spacing` px apart, serpentine like a plotter */
  const hatch = (bb: BB, inside: (x: number, y: number) => boolean, angle: number, spacing: number, pen: Pen, g: string, o: { phase?: number; wobble?: number; dash?: (t: number, i: number) => boolean } = {}) => {
    const a = (angle * Math.PI) / 180;
    const dx = Math.cos(a), dy = Math.sin(a), nx = -dy, ny = dx;
    const cs = [[bb[0], bb[1]], [bb[2], bb[1]], [bb[0], bb[3]], [bb[2], bb[3]]];
    const ns = cs.map(([x, y]) => x * nx + y * ny), ts = cs.map(([x, y]) => x * dx + y * dy);
    const n0 = Math.min(...ns), n1 = Math.max(...ns), t0 = Math.min(...ts) - 1, t1 = Math.max(...ts) + 1;
    const vis = (x: number, y: number) => inside(x, y) && !blocked(x, y);
    let li = 0;
    for (let s = n0 + (o.phase ?? rnd()) * spacing; s < n1; s += spacing, li++) {
      const ax = nx * s + dx * t0, ay = ny * s + dy * t0, bx = nx * s + dx * t1, by = ny * s + dy * t1;
      let rs = runs([ax, ay, bx, by], vis, Math.min(0.6, spacing * 0.5));
      if (o.dash) {
        const d2: number[][] = [];
        for (const r of rs) {
          // split into dashes along the run
          const L = Math.hypot(r[2] - r[0], r[3] - r[1]);
          const n = Math.max(1, Math.ceil(L / 1.5));
          let cur: number[] | null = null;
          for (let k = 0; k <= n; k++) {
            const x = r[0] + ((r[2] - r[0]) * k) / n, y = r[1] + ((r[3] - r[1]) * k) / n;
            const on = o.dash((x * dx + y * dy - t0) / (t1 - t0), li);
            if (on) { if (!cur) cur = [x, y]; else { cur.length = 2; cur.push(x, y); } } else if (cur) { if (cur.length >= 4) d2.push(cur); cur = null; }
          }
          if (cur && cur.length >= 4) d2.push(cur);
        }
        rs = d2;
      }
      if (li % 2 === 1) rs = rs.reverse().map((r) => { const q: number[] = []; for (let i = r.length - 2; i >= 0; i -= 2) q.push(r[i], r[i + 1]); return q; });
      for (const r of rs) push(r, pen, g);
    }
  };
  const fillPoly = (pts: number[]) => mask.fillPoly(pts);

  // ================================================================ 1. audience (nearest first)
  const STAGE_Z = 30;
  let watchD = Infinity;
  const rowStep = 1.02;
  for (let ri = 0; ri < spec.rowCount; ri++) {
    const zr = spec.rowNear + ri * rowStep;
    const R = STAGE_Z - zr;
    const g = `row-${String(ri).padStart(2, "0")}`;
    const pitch = 0.58;
    const thMax = Math.min(0.95, Math.asin(Math.min(0.999, (hall - 0.7) / R)));
    const off = (ri % 2) * 0.5;
    const seats: Array<{ x: number; z: number; occ: boolean }> = [];
    for (let k = -200; k <= 200; k++) {
      const th = ((k + off) * pitch) / R;
      if (Math.abs(th) > thMax) continue;
      const x = R * Math.sin(th), z = STAGE_Z - R * Math.cos(th);
      if (Math.abs(x) < 0.8 || Math.abs(Math.abs(x) - hall * 0.66) < 0.55) continue; // aisles
      seats.push({ x, z, occ: rnd() < 0.84 });
    }
    // seats sorted near->far within the row (outer seats curve toward the stage)
    // plot order: left to right along the row; emission (for hidden lines): near to far
    const rank = new Map(seats.slice().sort((a, b) => a.x - b.x).map((st, k) => [st, k]));
    seats.sort((a, b) => a.z - b.z);
    let watchRank = -1;
    const rowFirst = strokes.length;
    for (const s of seats) {
      const sr = rank.get(s)!;
      curO = sr * 4 + 2;
      const sc = f / s.z; // px per m at the person
      // --- seat back (nearer than the person)
      const zb = s.z - 0.3;
      const bw = 0.27, top = 0.86, bot = 0.3, rc = 0.08;
      const back: Array<[number, number, number]> = [[s.x - bw, bot, zb]];
      for (let q = 0; q <= 6; q++) { const a = Math.PI - (q / 6) * (Math.PI / 2); back.push([s.x - bw + rc + rc * Math.cos(a), top - rc + rc * Math.sin(a), zb]); }
      for (let q = 0; q <= 6; q++) { const a = Math.PI / 2 - (q / 6) * (Math.PI / 2); back.push([s.x + bw - rc + rc * Math.cos(a), top - rc + rc * Math.sin(a), zb]); }
      back.push([s.x + bw, bot, zb]);
      const bp = poly3(back);
      const bbb = bbOf(bp);
      const [, topY] = P(s.x, top - 0.04, zb);
      const scb = f / zb;
      if (bbb[3] < 0 || bbb[1] > H || bbb[2] < 0 || bbb[0] > W) continue;
      line([...bp, bp[0], bp[1]], 0, g);
      hatch(bbb, (x, y) => inPoly(bp, x, y) && y > topY + 0.6, 90, 2.3, 1, g, { phase: 0.5 });
      fillPoly(bp);
      void scb;
      if (!s.occ) continue;
      // --- person: shoulders + head, rim-lit from the stage
      curO = sr * 4 + 0;
      const jx = (rnd() - 0.5) * 0.06, hr = 0.104 * (0.9 + rnd() * 0.2), hy = 1.21 + (rnd() - 0.5) * 0.06;
      // bust seen from behind: sloping shoulders into the neck (smoothed with two Chaikin passes)
      const sw = 0.23 * (0.92 + rnd() * 0.16), bx = s.x + jx * 0.5;
      let prof: number[][] = [[-0.97, 0.42], [-1, 0.94], [-0.96, 1.02], [-0.78, 1.065], [-0.42, 1.085], [-0.22, 1.1], [-0.2, 1.16], [0.2, 1.16], [0.22, 1.1], [0.42, 1.085], [0.78, 1.065], [0.96, 1.02], [1, 0.94], [0.97, 0.42]];
      for (let pass = 0; pass < 2; pass++) {
        const q: number[][] = [prof[0]];
        for (let k = 0; k + 1 < prof.length; k++) { const [x1, y1] = prof[k], [x2, y2] = prof[k + 1]; q.push([0.75 * x1 + 0.25 * x2, 0.75 * y1 + 0.25 * y2], [0.25 * x1 + 0.75 * x2, 0.25 * y1 + 0.75 * y2]); }
        q.push(prof[prof.length - 1]);
        prof = q;
      }
      const sh3: Array<[number, number, number]> = prof.map(([u, y]) => [bx + u * sw, y, s.z]);
      const sp = poly3(sh3);
      const spb = bbOf(sp);
      const [hcx, hcy] = P(s.x + jx, hy, s.z);
      const hrs = hr * sc;
      const rim = Math.max(0.9, hrs * 0.26);
      const inHead = (x: number, y: number) => (x - hcx) ** 2 + (y - hcy) ** 2 < hrs * hrs;
      const inHair = (x: number, y: number) => inHead(x, y) && (x - hcx) ** 2 + (y - hcy - rim) ** 2 < hrs * hrs;
      // head first (it is a hair nearer than the shoulders' outline where they meet)
      line(circlePts(hcx, hcy, hrs, -0.25, Math.PI + 0.25), 0, g);
      hatch([hcx - hrs, hcy - hrs, hcx + hrs, hcy + hrs], inHair, 62, 1.25, 1, g);
      mask.fillFn([hcx - hrs - 1, hcy - hrs - 1, hcx + hrs + 1, hcy + hrs + 1], inHead);
      curO = sr * 4 + 1;
      const rimS = Math.max(0.9, 0.022 * sc);
      line(sp.slice(2, sp.length - 2), 0, g);
      hatch(spb, (x, y) => inPoly(sp, x, y) && inPoly(sp, x, y - rimS), 38, 1.9, 1, g);
      hatch(spb, (x, y) => inPoly(sp, x, y) && inPoly(sp, x, y - rimS * 2.2), -48, 2.8, 1, g);
      fillPoly(sp);
      if (ri === spec.watchRow) {
        // the opening shot watches a head that is clear of the (still invisible) mark, nearest the centre line
        let clear = true;
        for (let q = 0; q < 24 && clear; q++) for (const rr of [1.5, 3, 4.5]) if (inMark(hcx + rr * hrs * Math.cos(q * 0.26), hcy + rr * hrs * Math.sin(q * 0.26))) clear = false;
        const d = Math.abs(hcx - W * 0.5);
        if (clear && d < watchD) { watchD = d; watchRank = sr; anchors.watch = [hcx, hcy]; anchors.watchStart = [hcx + hrs * Math.cos(-0.25), hcy + hrs * Math.sin(-0.25)]; }
      }
    }
    curO = undefined;
    if (watchRank >= 0) {
      const n = seats.length;
      for (let q = rowFirst; q < strokes.length; q++) {
        const o = strokes[q].o!;
        strokes[q].o = (((Math.floor(o / 4) - watchRank + n) % n) * 4) + (o % 4);
      }
    }
  }

  // ================================================================ 2. stage lip, truss, fixtures, beams
  const ZP = 22; // proscenium plane
  const op = { x: 9, y0: 1, y1: 10 }; // opening (m)
  const lipY = P(0, 0, ZP)[1];
  // apron face (z=22, y 0..1): dark vertical hatching
  {
    const pts = poly3([[-op.x, 0, ZP], [op.x, 0, ZP], [op.x, 1, ZP], [-op.x, 1, ZP]]);
    line(poly3([[-op.x, 1, ZP], [op.x, 1, ZP]]), 0, "stage-lip");
    line(poly3([[-op.x, 0.92, ZP - 0.02], [op.x, 0.92, ZP - 0.02]]), 1, "stage-lip");
    hatch(bbOf(pts), (x, y) => inPoly(pts, x, y), 90, 1.6, 1, "stage-lip");
    hatch(bbOf(pts), (x, y) => inPoly(pts, x, y), 0, 2.2, 1, "stage-lip");
    fillPoly(pts);
  }
  // floor monitors (wedges) on the stage edge
  for (const mx of [-3.2, 3.2]) {
    const z0 = 22.35, z1 = 22.85, w = 0.32;
    const front = poly3([[mx - w, 1, z0], [mx + w, 1, z0], [mx + w, 1.2, z0], [mx - w, 1.2, z0]]);
    const topF = poly3([[mx - w, 1.2, z0], [mx + w, 1.2, z0], [mx + w * 0.92, 1.4, z1], [mx - w * 0.92, 1.4, z1]]);
    line([...front, front[0], front[1]], 0, "stage-props");
    line([...topF, topF[0], topF[1]], 0, "stage-props");
    hatch(bbOf(front), (x, y) => inPoly(front, x, y), 90, 1.4, 1, "stage-props");
    hatch(bbOf(topF), (x, y) => inPoly(topF, x, y), 0, 1.6, 1, "stage-props");
    fillPoly(front); fillPoly(topF);
  }

  // fixtures hang under the truss and point at pools on the stage floor
  const TZ = 21, TY = 9.35, TD = 0.45, TH = 0.45;
  const fx = [-7.5, -4.5, -1.5, 1.5, 4.5, 7.5];
  const pools: number[][] = [];
  fx.forEach((x, i) => {
    const g = i === 2 ? "lightA" : "lights";
    const gb = i === 2 ? "beamA" : "beams";
    const pivot: [number, number, number] = [x, TY - 0.2, TZ + TD / 2];
    const target: [number, number, number] = [x * 0.55 + (i % 2 ? 0.4 : -0.4), 1, 24.2 + (i % 3) * 0.7];
    const d = [target[0] - pivot[0], target[1] - pivot[1], target[2] - pivot[2]];
    const dl = Math.hypot(d[0], d[1], d[2]);
    const ax = [d[0] / dl, d[1] / dl, d[2] / dl];
    // orthonormal basis around the axis
    const up = [0, 1, 0];
    let u = [ax[1] * up[2] - ax[2] * up[1], ax[2] * up[0] - ax[0] * up[2], ax[0] * up[1] - ax[1] * up[0]];
    const ul = Math.hypot(u[0], u[1], u[2]); u = u.map((v) => v / ul);
    const v = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2], ax[0] * u[1] - ax[1] * u[0]];
    const ring = (o: number, r: number) => {
      const c = [pivot[0] + ax[0] * o, pivot[1] + ax[1] * o, pivot[2] + ax[2] * o];
      const out: number[] = [];
      for (let q = 0; q <= 40; q++) {
        const a = (q / 40) * Math.PI * 2;
        const pt = P(c[0] + r * (Math.cos(a) * u[0] + Math.sin(a) * v[0]), c[1] + r * (Math.cos(a) * u[1] + Math.sin(a) * v[1]), c[2] + r * (Math.cos(a) * u[2] + Math.sin(a) * v[2]));
        out.push(pt[0], pt[1]);
      }
      return out;
    };
    const back = ring(-0.3, 0.17), lens = ring(0.38, 0.24), mid = ring(0.05, 0.22);
    // convex hull of the can = its silhouette
    const all: Array<[number, number]> = [];
    for (const r of [back, mid, lens]) for (let q = 0; q < r.length; q += 2) all.push([r[q], r[q + 1]]);
    all.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cross = (o: number[], a: number[], b: number[]) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo: number[][] = [], hi: number[][] = [];
    for (const p of all) { while (lo.length >= 2 && cross(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (let q = all.length - 1; q >= 0; q--) { const p = all[q]; while (hi.length >= 2 && cross(hi[hi.length - 2], hi[hi.length - 1], p) <= 0) hi.pop(); hi.push(p); }
    const hull = [...lo.slice(0, -1), ...hi.slice(0, -1)].flat();
    // lens (nearest part, looking up at it) first, then the body
    line(lens, 0, g);
    const lensC = P(pivot[0] + ax[0] * 0.38, pivot[1] + ax[1] * 0.38, pivot[2] + ax[2] * 0.38);
    if (i === 2) anchors.lightA = lensC;
    // concentric lens rings (a fresnel), thin pen
    for (const rr of [0.17, 0.1]) line(ring(0.38, rr), 1, g);
    fillPoly(lens);
    line([...hull, hull[0], hull[1]], 0, g);
    hatch(bbOf(hull), (x, y) => inPoly(hull, x, y), 35, 1.5, 1, g);
    hatch(bbOf(hull), (x, y) => inPoly(hull, x, y), -55, 2.4, 1, g);
    // yoke: a U from the clamp on the truss down around the can
    const yk = poly3([[x - 0.3, TY - 0.02, TZ + TD / 2], [x - 0.3, TY - 0.3, TZ + TD / 2], [x + 0.3, TY - 0.3, TZ + TD / 2], [x + 0.3, TY - 0.02, TZ + TD / 2]]);
    line(yk, 0, g);
    fillPoly(hull);
    // beam: lines from the lens rim to the pool rim, thinning out toward the floor (dashes get sparser)
    const pool: number[] = [];
    const pr = 0.95;
    for (let q = 0; q <= 48; q++) { const a = (q / 48) * Math.PI * 2; const pt = P(target[0] + pr * Math.cos(a), 1, target[2] + pr * Math.sin(a)); pool.push(pt[0], pt[1]); }
    pools.push(pool);
    const n = 12;
    for (let q = 0; q < n; q++) {
      const a = (q / n) * Math.PI * 2 + i;
      const l3 = [pivot[0] + ax[0] * 0.4 + 0.22 * (Math.cos(a) * u[0] + Math.sin(a) * v[0]), pivot[1] + ax[1] * 0.4 + 0.22 * (Math.cos(a) * u[1] + Math.sin(a) * v[1]), pivot[2] + ax[2] * 0.4 + 0.22 * (Math.cos(a) * u[2] + Math.sin(a) * v[2])];
      const t3 = [target[0] + pr * Math.cos(a + 0.2), 1, target[2] + pr * Math.sin(a + 0.2)];
      const A = P(l3[0], l3[1], l3[2]), B = P(t3[0], t3[1], t3[2]);
      // solid from the lens, each ray ending at its own length; two short dashes carry it on (light falling off)
      const rs = mulberry32(spec.seed + i * 97 + q);
      const solid = 0.55 + 0.4 * rs();
      const at = (t: number) => [A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t];
      const pts: number[][] = [[...at(0), ...at(solid)]];
      let t = solid;
      for (let k = 0; k < 2 && t < 0.97; k++) {
        t += 0.025 + 0.02 * k;
        const t2 = Math.min(1, t + 0.035 - 0.012 * k);
        pts.push([...at(t), ...at(t2)]);
        t = t2;
      }
      for (const pl of pts) if (pl.length >= 4) line(pl, 1, gb);
    }
  });
  // truss: box truss, front face + underside (we look up at it), lattice of zig-zags
  {
    const x0 = -hall + 0.6, x1 = hall - 0.6;
    const zf = TZ, zb = TZ + TD, yb = TY, yt = TY + TH;
    const env = poly3([[x0, yt, zf], [x1, yt, zf], [x1, yb, zf], [x1, yb, zb], [x0, yb, zb], [x0, yb, zf]]);
    const chords: Array<[[number, number, number], [number, number, number]]> = [
      [[x0, yt, zf], [x1, yt, zf]], [[x0, yb, zf], [x1, yb, zf]], [[x0, yb, zb], [x1, yb, zb]],
    ];
    for (const [a, b] of chords) {
      const A = P(...a), B = P(...b);
      line([A[0], A[1], B[0], B[1]], 0, "truss");
      line([A[0], A[1] + 1.3, B[0], B[1] + 1.3], 1, "truss"); // tube thickness
    }
    const step = 0.5;
    const zigF: number[] = [], zigB: number[] = [];
    for (let k = 0, x = x0; x <= x1 + 1e-6; k++, x += step) {
      zigF.push(...P(x, k % 2 ? yt : yb, zf));
      zigB.push(...P(x, yb, k % 2 ? zb : zf));
    }
    line(zigF, 1, "truss");
    line(zigB, 1, "truss");
    // end plates + hoist chains up into the dark
    for (const x of [x0, x1]) line(poly3([[x, yb, zf], [x, yt, zf]]), 0, "truss");
    for (const hx of [-6.5, 6.5]) {
      const A = P(hx, yt, zf + TD / 2), B = P(hx, 14, zf + TD / 2);
      const pts: number[] = [];
      const n = Math.ceil(Math.hypot(B[0] - A[0], B[1] - A[1]) / 3.2);
      for (let q = 0; q <= n; q++) pts.push(A[0] + (q % 2 ? 1.1 : -1.1), A[1] + ((B[1] - A[1]) * q) / n);
      line(pts, 1, "hoist");
      const hb = P(hx, yt + 0.9, zf + TD / 2);
      const box = [hb[0] - 7, hb[1] - 9, hb[0] + 7, hb[1] - 9, hb[0] + 7, hb[1] + 9, hb[0] - 7, hb[1] + 9];
      line([...box, box[0], box[1]], 0, "hoist");
      hatch(bbOf(box), (x, y) => inPoly(box, x, y), 90, 1.5, 1, "hoist");
      fillPoly(box);
    }
    anchors.truss = P(x0 + 0.2, yb, zf);
    fillPoly(env);
  }

  // ================================================================ 3. proscenium wall (z = 22) with the opening
  const opPts = poly3([[-op.x, op.y0, ZP], [op.x, op.y0, ZP], [op.x, op.y1, ZP], [-op.x, op.y1, ZP]]);
  const opBB = bbOf(opPts);
  const inOpening = (x: number, y: number) => x > opBB[0] && x < opBB[2] && y > opBB[1] && y < opBB[3];
  {
    const wall = poly3([[-hall, 0, ZP], [hall, 0, ZP], [hall, 14, ZP], [-hall, 14, ZP]]);
    // arch moulding: two rules around the opening
    line([...opPts, opPts[0], opPts[1]].slice(2, 10), 0, "prosc");
    const m2 = poly3([[-op.x - 0.35, op.y0, ZP - 0.05], [-op.x - 0.35, op.y1 + 0.35, ZP - 0.05], [op.x + 0.35, op.y1 + 0.35, ZP - 0.05], [op.x + 0.35, op.y0, ZP - 0.05]]);
    line(m2, 1, "prosc");
    const inWall = (x: number, y: number) => inPoly(wall, x, y) && !inOpening(x, y);
    hatch(bbOf(wall), inWall, 45, 3.6, 1, "prosc");
    hatch(bbOf(wall), inWall, -45, 5.4, 1, "prosc");
    hatch(bbOf(wall), (x, y) => inWall(x, y) && y < P(0, op.y1 + 1.2, ZP)[1], 90, 3.0, 1, "prosc");
  }

  // ================================================================ 4. stage interior (behind the opening)
  {
    const vis = inOpening;
    // teaser (top masking border) and legs: velvet folds
    const teaser = poly3([[-op.x, 8.7, 22.4], [op.x, 8.7, 22.4], [op.x, op.y1, 22.4], [-op.x, op.y1, 22.4]]);
    line(poly3([[-op.x, 8.7, 22.4], [op.x, 8.7, 22.4]]), 0, "stage-drape");
    hatch(bbOf(teaser), (x, y) => vis(x, y) && inPoly(teaser, x, y), 90, 2.0, 1, "stage-drape");
    hatch(bbOf(teaser), (x, y) => vis(x, y) && inPoly(teaser, x, y), 0, 2.6, 1, "stage-drape");
    fillPoly(teaser);
    for (const sgn of [-1, 1]) {
      const leg = poly3([[sgn * op.x, 1, 22.5], [sgn * (op.x - 1.0), 1, 22.5], [sgn * (op.x - 1.0), 8.7, 22.5], [sgn * op.x, 8.7, 22.5]]);
      const lb = bbOf(leg);
      line(poly3([[sgn * (op.x - 1.0), 1, 22.5], [sgn * (op.x - 1.0), 8.7, 22.5]]), 0, "stage-drape");
      // folds: vertical wavy lines, bunching toward the outside
      for (let q = 0; q < 26; q++) {
        const u = q / 25;
        const xx = lb[0] + (lb[2] - lb[0]) * (sgn > 0 ? u ** 0.8 : 1 - u ** 0.8);
        const pts: number[] = [];
        for (let y = lb[1]; y <= lb[3]; y += 3) pts.push(xx + Math.sin(y * 0.03 + q) * 0.8, y);
        for (const r of runs(pts, (x, y) => vis(x, y) && !blocked(x, y))) push(r, 1, "stage-drape");
      }
      hatch(lb, (x, y) => vis(x, y) && inPoly(leg, x, y), 0, 2.4, 1, "stage-drape");
      fillPoly(leg);
    }
    // lectern + speaker
    {
      const lx = 5.0, lz = 24.6, lw = 0.32, ld = 0.24, ly0 = 1, ly1 = 2.12;
      const head = P(lx + 0.05, 2.78, lz + 0.35);
      const hr = (0.11 * f) / (lz + 0.35);
      const front = poly3([[lx - lw, ly0, lz - ld], [lx + lw, ly0, lz - ld], [lx + lw + 0.05, ly1, lz - ld - 0.06], [lx - lw - 0.05, ly1, lz - ld - 0.06]]);
      const side = poly3([[lx - lw, ly0, lz - ld], [lx - lw, ly0, lz + ld], [lx - lw - 0.05, ly1 + 0.12, lz + ld], [lx - lw - 0.05, ly1, lz - ld - 0.06]]);
      const top = poly3([[lx - lw - 0.05, ly1, lz - ld - 0.06], [lx + lw + 0.05, ly1, lz - ld - 0.06], [lx + lw + 0.05, ly1 + 0.12, lz + ld], [lx - lw - 0.05, ly1 + 0.12, lz + ld]]);
      line([...front, front[0], front[1]], 0, "stage-props");
      line(side, 0, "stage-props");
      hatch(bbOf(front), (x, y) => inPoly(front, x, y), 90, 2.2, 1, "stage-props");
      hatch(bbOf(side), (x, y) => inPoly(side, x, y), 90, 1.2, 1, "stage-props");
      hatch(bbOf(side), (x, y) => inPoly(side, x, y), 20, 1.8, 1, "stage-props");
      line([...top, top[0], top[1]], 1, "stage-props");
      fillPoly(front); fillPoly(side); fillPoly(top);
      // gooseneck mic
      const m0 = P(lx - 0.1, ly1 + 0.1, lz - 0.1), m1 = P(lx - 0.18, ly1 + 0.42, lz - 0.2), m2 = P(lx - 0.05, ly1 + 0.55, lz - 0.25);
      const mic: number[] = [];
      for (let q = 0; q <= 12; q++) { const t = q / 12; mic.push((1 - t) ** 2 * m0[0] + 2 * (1 - t) * t * m1[0] + t * t * m2[0], (1 - t) ** 2 * m0[1] + 2 * (1 - t) * t * m1[1] + t * t * m2[1]); }
      line(mic, 1, "stage-props");
      // speaker: shoulders + head above the lectern, rim lit by the stage wash behind
      const shp: number[] = [];
      for (let q = 0; q <= 20; q++) { const a = Math.PI - (q / 20) * Math.PI; const c = Math.cos(a), s = Math.sin(a); shp.push(...P(lx + 0.05 + 0.24 * Math.sign(c) * Math.abs(c) ** 0.7, 2.5 + 0.15 * Math.abs(s) ** 0.45, lz + 0.35)); }
      shp.push(...P(lx + 0.29, 1.4, lz + 0.35), ...P(lx - 0.19, 1.4, lz + 0.35));
      line(circlePts(head[0], head[1], hr), 0, "stage-props");
      hatch([head[0] - hr, head[1] - hr, head[0] + hr, head[1] + hr], (x, y) => (x - head[0]) ** 2 + (y - head[1]) ** 2 < hr * hr && x > head[0] - hr * 0.35, 60, 1.1, 1, "stage-props");
      mask.fillFn([head[0] - hr - 1, head[1] - hr - 1, head[0] + hr + 1, head[1] + hr + 1], (x, y) => (x - head[0]) ** 2 + (y - head[1]) ** 2 < hr * hr);
      line(shp.slice(0, 42), 0, "stage-props");
      hatch(bbOf(shp), (x, y) => inPoly(shp, x, y), 75, 1.3, 1, "stage-props");
      fillPoly(shp);
      anchors.lectern = P(lx, ly1, lz);
    }
    // LED wall on the back wall: lit (paper white) with its tile grid
    {
      const zw = 27.9, x0 = -7, x1 = 7, y0 = 2.1, y1 = 8.4;
      const led = poly3([[x0, y0, zw], [x1, y0, zw], [x1, y1, zw], [x0, y1, zw]]);
      line([...led, led[0], led[1]], 0, "stage-led");
      for (let x = x0 + 0.5; x < x1 - 1e-6; x += 0.5) line(poly3([[x, y0, zw], [x, y1, zw]]), 1, "stage-led");
      for (let y = y0 + 0.5; y < y1 - 1e-6; y += 0.5) line(poly3([[x0, y, zw], [x1, y, zw]]), 1, "stage-led");
      // frame + feet
      line(poly3([[x0 - 0.12, y0 - 0.12, zw], [x1 + 0.12, y0 - 0.12, zw], [x1 + 0.12, y1 + 0.12, zw], [x0 - 0.12, y1 + 0.12, zw], [x0 - 0.12, y0 - 0.12, zw]]), 1, "stage-led");
      for (const x of [x0 + 1, x1 - 1]) line(poly3([[x, 1, zw], [x, y0 - 0.12, zw]]), 0, "stage-led");
      fillPoly(poly3([[x0 - 0.12, y0 - 0.12, zw], [x1 + 0.12, y0 - 0.12, zw], [x1 + 0.12, y1 + 0.12, zw], [x0 - 0.12, y1 + 0.12, zw]]));
      anchors.led = P(0, (y0 + y1) / 2, zw);
    }
    // back wall: black drape, vertical folds
    {
      const zw = 28;
      const bw = poly3([[-op.x, 1, zw], [op.x, 1, zw], [op.x, 9, zw], [-op.x, 9, zw]]);
      const bb = bbOf(bw);
      for (let x = bb[0]; x <= bb[2]; x += 2.3) {
        const pts: number[] = [];
        for (let y = bb[1]; y <= bb[3]; y += 3) pts.push(x + Math.sin(y * 0.05 + x * 0.7) * 0.7, y);
        for (const r of runs(pts, (xx, yy) => vis(xx, yy) && inPoly(bw, xx, yy) && !blocked(xx, yy))) push(r, 1, "stage-drape");
      }
      hatch(bb, (x, y) => vis(x, y) && inPoly(bw, x, y), 0, 3.2, 1, "stage-drape");
      line(poly3([[-op.x, 1, zw], [op.x, 1, zw]]), 0, "stage-floor");
      fillPoly(bw);
    }
    // stage floor: boards converge to the vanishing point; shading broken by the light pools
    {
      const fl = poly3([[-op.x, 1, ZP], [op.x, 1, ZP], [op.x, 1, 28], [-op.x, 1, 28]]);
      for (let x = -op.x + 0.36; x < op.x; x += 0.36) line(poly3([[x, 1, ZP], [x, 1, 28]]), 1, "stage-floor");
      const inPool = (x: number, y: number) => pools.some((p) => inPoly(p, x, y));
      hatch(bbOf(fl), (x, y) => vis(x, y) && inPoly(fl, x, y) && !inPool(x, y), 7, 2.3, 1, "stage-floor");
      // a soft edge to each pool: a second, sparser band just outside it
      for (const p of pools) line([...p, p[0], p[1]], 1, "stage-floor");
    }
  }

  // ================================================================ 5. hall: ceiling + side walls (dark)
  {
    const zn = 6;
    const ceil = poly3([[-hall, 14, ZP], [hall, 14, ZP], [hall, 14, zn], [-hall, 14, zn]]);
    for (let z = ZP - 1.5; z > zn; z -= 1.5) line(poly3([[-hall, 14, z], [hall, 14, z]]), 0, "ceiling");
    for (let x = -hall; x <= hall + 1e-6; x += 2) line(poly3([[x, 14, ZP], [x, 14, zn]]), 1, "ceiling");
    line(poly3([[-hall, 14, ZP], [hall, 14, ZP]]), 0, "ceiling");
    hatch(bbOf(ceil), (x, y) => inPoly(ceil, x, y), 30, 3.2, 1, "ceiling");
    hatch(bbOf(ceil), (x, y) => inPoly(ceil, x, y), -60, 5.2, 1, "ceiling");
    fillPoly(ceil);
    for (const sgn of [-1, 1]) {
      const wl = poly3([[sgn * hall, 0, ZP], [sgn * hall, 14, ZP], [sgn * hall, 14, zn], [sgn * hall, 0, zn]]);
      for (let z = ZP - 1.2; z > zn; z -= 1.2) line(poly3([[sgn * hall, 0, z], [sgn * hall, 14, z]]), 1, "walls");
      line(poly3([[sgn * hall, 0, ZP], [sgn * hall, 14, ZP]]), 0, "walls");
      hatch(bbOf(wl), (x, y) => inPoly(wl, x, y), sgn * 70, 2.8, 1, "walls");
      fillPoly(wl);
    }
  }

  // ================================================================ 6. house: the dark between the seats (drawn last)
  {
    const inHouse = (x: number, y: number) => y > lipY - 0.5;
    hatch([0, lipY, W, H], inHouse, 38, 3.3, 1, "house");
    hatch([0, lipY, W, H], inHouse, -52, 4.4, 1, "house");
  }

  // plate mark: the etching plate's edge
  {
    const i = 0.0;
    push([W - i, H - i, i, H - i, i, i, W - i, i, W - i, H - i], 0, "plate");
  }
  void rnd;
  return { spec, strokes, anchors };
}

// ------------------------------------------------------------------ plot order + plot clock

export interface PlotItem {
  s: Stroke;
  /** reversed drawing direction */
  rev: boolean;
  /** clock (plot units) when the pen lands / lifts */
  t0: number;
  t1: number;
}
export interface Plot {
  items: PlotItem[];
  total: number;
  groupStart: Record<string, number>;
  groupEnd: Record<string, number>;
}

/** cost of pen-up travel per unit, and per lift (servo up + down) */
const TRAVEL_K = 0.32, LIFT = 5;

export function planPlot(scene: Scene, order: string[], start: [number, number]): Plot {
  const byG = new Map<string, Stroke[]>();
  for (const s of scene.strokes) {
    const key = order.find((o) => s.g === o || (o.endsWith("*") && s.g.startsWith(o.slice(0, -1)))) ?? "_";
    if (!byG.has(key)) byG.set(key, []);
    byG.get(key)!.push(s);
  }
  const items: PlotItem[] = [];
  const groupStart: Record<string, number> = {}, groupEnd: Record<string, number> = {};
  let [px, py] = start;
  let clock = 0;
  const keys = [...order, "_"];
  for (const key of keys) {
    const list = byG.get(key);
    if (!list?.length) continue;
    // sub-groups keep their own order (rows near->far), each sorted greedily (linesort)
    const subs = new Map<string, Stroke[]>();
    for (const s of list) { if (!subs.has(s.g)) subs.set(s.g, []); subs.get(s.g)!.push(s); }
    const subKeys = [...subs.keys()].sort();
    for (const sk of subKeys) {
      groupStart[sk] = clock;
      const all = subs.get(sk)!;
      const parts = new Map<number, Stroke[]>();
      for (const st of all) { const o = st.o ?? 0; if (!parts.has(o)) parts.set(o, []); parts.get(o)!.push(st); }
      for (const ok of [...parts.keys()].sort((a, b) => a - b)) {
      const pool = parts.get(ok)!;
      const used = new Uint8Array(pool.length);
      for (let n = 0; n < pool.length; n++) {
        let best = -1, bd = Infinity, brev = false;
        for (let q = 0; q < pool.length; q++) {
          if (used[q]) continue;
          const p = pool[q].p;
          const d0 = (p[0] - px) ** 2 + (p[1] - py) ** 2;
          const d1 = (p[p.length - 2] - px) ** 2 + (p[p.length - 1] - py) ** 2;
          if (d0 < bd) { bd = d0; best = q; brev = false; }
          if (d1 < bd) { bd = d1; best = q; brev = true; }
        }
        used[best] = 1;
        const s = pool[best];
        const travel = Math.sqrt(bd);
        clock += travel * TRAVEL_K + (travel > 0.8 ? LIFT : 0);
        const t0 = clock;
        clock += s.len;
        items.push({ s, rev: brev, t0, t1: clock });
        const p = s.p;
        if (brev) { px = p[0]; py = p[1]; } else { px = p[p.length - 2]; py = p[p.length - 1]; }
      }
      }
      groupEnd[sk] = clock;
      groupStart[key] = Math.min(groupStart[key] ?? Infinity, groupStart[sk]);
      groupEnd[key] = clock;
    }
  }
  return { items, total: clock, groupStart, groupEnd };
}

/** point at arc length `l` along a stroke (respecting direction) */
export function pointAt(it: PlotItem, l: number): [number, number] {
  const { p, acc, len } = it.s;
  const L = it.rev ? len - l : l;
  let lo = 0, hi = acc.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (acc[m] <= L) lo = m; else hi = m; }
  const seg = acc[hi] - acc[lo];
  const t = seg > 0 ? Math.min(1, Math.max(0, (L - acc[lo]) / seg)) : 0;
  return [p[lo * 2] + (p[hi * 2] - p[lo * 2]) * t, p[lo * 2 + 1] + (p[hi * 2 + 1] - p[lo * 2 + 1]) * t];
}

/** index of the item being drawn (or last finished) at clock c */
export function itemAt(plot: Plot, c: number): number {
  const it = plot.items;
  let lo = 0, hi = it.length - 1;
  if (c < it[0].t0) return -1;
  while (lo < hi) { const m = (lo + hi + 1) >> 1; if (it[m].t0 <= c) lo = m; else hi = m - 1; }
  return lo;
}

/** pen position + state at clock c */
export function penAt(plot: Plot, c: number, home: [number, number]): { x: number; y: number; down: boolean } {
  const i = itemAt(plot, c);
  if (i < 0) {
    const p = plot.items[0];
    const s = pointAt(p, 0);
    const u = Math.max(0, Math.min(1, 1 + (c - p.t0) / 30));
    return { x: home[0] + (s[0] - home[0]) * u, y: home[1] + (s[1] - home[1]) * u, down: false };
  }
  const it = plot.items[i];
  if (c <= it.t1) { const [x, y] = pointAt(it, c - it.t0); return { x, y, down: true }; }
  // travelling to the next
  const nx = plot.items[i + 1];
  const [ex, ey] = pointAt(it, it.s.len);
  if (!nx) return { x: ex, y: ey, down: false };
  const [sx, sy] = pointAt(nx, 0);
  const u = (c - it.t1) / Math.max(1e-6, nx.t0 - it.t1);
  const e = u < 0.5 ? 2 * u * u : 1 - (-2 * u + 2) ** 2 / 2;
  return { x: ex + (sx - ex) * e, y: ey + (sy - ey) * e, down: false };
}
