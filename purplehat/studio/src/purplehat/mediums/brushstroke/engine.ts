/**
 * The brushstroke engine: every frame is a pure function of the frame number.
 *
 *  - the painting: the strokes from tools/paint.py, each revealed along its length (head first) at its onset
 *  - the boil: laid strokes re-settle a hair on fours, as hand-painted animation does
 *  - the flow: strokes lift and ride a divergence-free field (sum of sine stream functions), turning to point
 *    their dense head into the current and smearing longer with speed
 *  - the regroup: ~520 violet strokes are called, in the pen order of the mark, onto the PhE centre lines;
 *    ~60 blue strokes coil into the three dots. Everything else lifts off the paper (shrinks back to its head)
 *  - the resolve: the master mark draws over the painted one along its centre lines; the painted strokes under
 *    the pen lift away as it passes, each painted dot condenses into the clean dot on its beat
 *
 * Canvas 2D only: sprites from a single white atlas, tinted once per ink.
 */
import { GEOMETRY, type LogoPlace } from "../../../phe/Logo";
import { T } from "./timeline";

export type Orient = "v" | "h";

export interface StrokeData {
  w: number;
  h: number;
  region: [number, number, number, number];
  inks: [number, number, number][];
  sprite: { w: number; h: number; body: number; bends: number };
  strokes: number[][];
}

// ------------------------------------------------------------------ small maths

const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const easeInOut = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const easeOut = (u: number) => 1 - Math.pow(1 - u, 3);
const easeIn = (u: number) => u * u * u;
const smooth = (a: number, b: number, x: number) => {
  const t = clamp01((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
const angDiff = (a: number, b: number) => {
  let d = b - a;
  while (d > Math.PI) d -= 2 * Math.PI;
  while (d < -Math.PI) d += 2 * Math.PI;
  return d;
};
const hash = (i: number, j: number) => {
  let h = (i * 374761393 + j * 668265263) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
};
/** the pen ease of the kit (cubic-bezier .25,.5,.25,1), solved numerically */
const pen = (u: number) => {
  if (u <= 0) return 0;
  if (u >= 1) return 1;
  let lo = 0, hi = 1, t = u;
  for (let k = 0; k < 18; k++) {
    t = (lo + hi) / 2;
    const x = 3 * (1 - t) * (1 - t) * t * 0.25 + 3 * (1 - t) * t * t * 0.25 + t * t * t;
    if (x < u) lo = t; else hi = t;
  }
  return 3 * (1 - t) * (1 - t) * t * 0.5 + 3 * (1 - t) * t * t * 1 + t * t * t;
};

// ------------------------------------------------------------------ the mark's centre lines, sampled

type PathPt = { x: number; y: number; a: number; s: number };

/** sample an SVG path made of M / L / A (circular arcs) every `step` units */
function samplePath(d: string, step = 1): PathPt[] {
  const tok = d.match(/[MLA]|-?\d*\.?\d+(?:e-?\d+)?/g) ?? [];
  const pts: { x: number; y: number }[] = [];
  let i = 0, cx = 0, cy = 0;
  const num = () => parseFloat(tok[i++]);
  while (i < tok.length) {
    const c = tok[i++];
    if (c === "M") { cx = num(); cy = num(); pts.push({ x: cx, y: cy }); }
    else if (c === "L") {
      const x = num(), y = num();
      const L = Math.hypot(x - cx, y - cy), n = Math.max(1, Math.ceil(L / step));
      for (let k = 1; k <= n; k++) pts.push({ x: cx + ((x - cx) * k) / n, y: cy + ((y - cy) * k) / n });
      cx = x; cy = y;
    } else if (c === "A") {
      const r = num(); num(); num(); const large = num(); const sweep = num(); const x = num(), y = num();
      // centre of a circular arc from (cx,cy) to (x,y)
      const mx = (cx + x) / 2, my = (cy + y) / 2, dx = x - cx, dy = y - cy, q = Math.hypot(dx, dy);
      const hgt = Math.sqrt(Math.max(0, r * r - (q / 2) * (q / 2)));
      const sgn = large === sweep ? -1 : 1;
      const ox = mx + (sgn * hgt * -dy) / q, oy = my + (sgn * hgt * dx) / q;
      let a0 = Math.atan2(cy - oy, cx - ox), a1 = Math.atan2(y - oy, x - ox);
      let da = a1 - a0;
      if (sweep && da < 0) da += 2 * Math.PI;
      if (!sweep && da > 0) da -= 2 * Math.PI;
      const n = Math.max(2, Math.ceil((Math.abs(da) * r) / step));
      for (let k = 1; k <= n; k++) { const a = a0 + (da * k) / n; pts.push({ x: ox + r * Math.cos(a), y: oy + r * Math.sin(a) }); }
      cx = x; cy = y;
    }
  }
  const out: PathPt[] = [];
  let s = 0;
  for (let k = 0; k < pts.length; k++) {
    if (k > 0) s += Math.hypot(pts[k].x - pts[k - 1].x, pts[k].y - pts[k - 1].y);
    const p0 = pts[Math.max(0, k - 1)], p1 = pts[Math.min(pts.length - 1, k + 1)];
    out.push({ x: pts[k].x, y: pts[k].y, a: Math.atan2(p1.y - p0.y, p1.x - p0.x), s });
  }
  return out;
}

function at(path: PathPt[], s: number): PathPt {
  let lo = 0, hi = path.length - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (path[m].s < s) lo = m; else hi = m; }
  const a = path[lo], b = path[hi], u = b.s > a.s ? clamp01((s - a.s) / (b.s - a.s)) : 0;
  return { x: lerp(a.x, b.x, u), y: lerp(a.y, b.y, u), a: a.a + angDiff(a.a, b.a) * u, s };
}

/** pen windows (frames after T.pen) of the master strokes: P, h-stem, h-arch, E-top, E-bowl */
export const PEN: Record<string, [number, number]> = { P: [0, 10], "h-stem": [4, 10], "h-arch": [8, 15], "E-top": [11, 16], "E-bowl": [13, 22] };

// ------------------------------------------------------------------ the plan: per-stroke roles and targets

export interface Plan {
  n: number;
  x: Float32Array; y: Float32Array; a: Float32Array; L: Float32Array; w: Float32Array;
  spr: Uint8Array; flip: Uint8Array; ink: Uint8Array; o: Float32Array; layer: Uint8Array; t: Float32Array; d: Float32Array;
  /** 0 = lifts off, 1 = mark line, 2 = mark dot */
  role: Uint8Array;
  tx: Float32Array; ty: Float32Array; ta: Float32Array; tL: Float32Array; tw: Float32Array; tspr: Uint8Array; tflip: Uint8Array;
  /** regroup start (frame), pen pass (frame) or dot beat (frame), lift-off frame */
  rg: Float32Array; pass: Float32Array; lift: Float32Array;
  /** centre of the dot a dot-stroke condenses into */
  dcx: Float32Array; dcy: Float32Array;
  /** mark-line strokes: which centre line, slot arclength and lateral offset (logo units) */
  pk: Uint8Array; ps: Float32Array; plat: Float32Array;
  paths: PathPt[][];
  place: LogoPlace;
  center: { x: number; y: number };
  W: number; H: number; body: number; SW: number; SH: number; bends: number;
}

export function makePlan(data: StrokeData, place: LogoPlace): Plan {
  const S = data.strokes, n = S.length;
  const F = (k: number) => Float32Array.from(S, (s) => s[k]);
  const U = (k: number) => Uint8Array.from(S, (s) => s[k]);
  const p: Plan = {
    n, x: F(0), y: F(1), a: F(2), L: F(3), w: F(4), spr: U(5), flip: U(6), ink: U(7), o: F(8), layer: U(9), t: F(10), d: F(11),
    role: new Uint8Array(n), tx: new Float32Array(n), ty: new Float32Array(n), ta: new Float32Array(n), tL: new Float32Array(n), tw: new Float32Array(n),
    tspr: new Uint8Array(n), tflip: new Uint8Array(n), rg: new Float32Array(n), pass: new Float32Array(n), lift: new Float32Array(n), dcx: new Float32Array(n), dcy: new Float32Array(n),
    pk: new Uint8Array(n), ps: new Float32Array(n), plat: new Float32Array(n), paths: [], place,
    center: { x: (data.region[0] + data.region[2]) / 2, y: (data.region[1] + data.region[3]) / 2 },
    W: data.w, H: data.h, body: data.sprite.body, SW: data.sprite.w, SH: data.sprite.h, bends: data.sprite.bends,
  };
  const k = place.k;
  const sw = GEOMETRY.w * k; // master stroke width in px
  // --- mark line slots, in pen order
  const order = ["P", "h-stem", "h-arch", "E-top", "E-bowl"];
  const paths = order.map((id) => samplePath(GEOMETRY.strokes.find((s) => s.id === id)!.d, 0.5));
  p.paths = paths;
  const total = paths.reduce((acc, ps) => acc + ps[ps.length - 1].s, 0);
  type Slot = { x: number; y: number; a: number; L: number; w: number; bend: number; flip: number; gs: number; pass: number; pk: number; s: number; lat: number };
  const slots: Slot[] = [];
  const NSLOT = 540;
  let acc = 0;
  paths.forEach((ps, pi) => {
    const len = ps[ps.length - 1].s;
    const m = Math.max(6, Math.round((NSLOT * len) / total));
    const [p0, p1] = PEN[order[pi]];
    for (let j = 0; j < m; j++) {
      const r1 = hash(pi * 1000 + j, 7), r2 = hash(pi * 1000 + j, 9), r3 = hash(pi * 1000 + j, 11);
      const Lu = (sw * (1.25 + 0.5 * r1)) / k; // stroke length in logo units
      // keep the stroke inside the centre line's ends (round caps are painted by the end strokes)
      const s = Math.min(len - Lu * 0.32, Math.max(Lu * 0.32, ((j + 0.5) / m) * len + (r2 - 0.5) * 3));
      const c = at(ps, s);
      const lat = (r3 - 0.5) * 0.22 * GEOMETRY.w;
      const nx = -Math.sin(c.a), ny = Math.cos(c.a);
      // sag of the centre line across the stroke -> sprite bend
      const e0 = at(ps, Math.max(0, s - Lu / 2)), e1 = at(ps, Math.min(len, s + Lu / 2));
      const mx = (e0.x + e1.x) / 2, my = (e0.y + e1.y) / 2;
      const sag = ((c.x - mx) * nx + (c.y - my) * ny) * k;
      const wpx = sw * (0.9 + 0.12 * hash(pi * 1000 + j, 13));
      const Dh = wpx / p.body, unit = (10 / 64) * Dh;
      const bends = [0, 0.5, 1];
      let bi = 0, best = 1e9;
      bends.forEach((bb, q) => { const e = Math.abs(bb * unit - Math.abs(sag)); if (e < best) { best = e; bi = q; } });
      const P = place.px(c.x + nx * lat, c.y + ny * lat);
      slots.push({ x: P.x, y: P.y, a: c.a + Math.PI, L: Lu * k, w: wpx, bend: bi, flip: sag < 0 ? 0 : 1, gs: (acc + s) / total, pass: T.pen + p0 + (p1 - p0) * pen(s / len) + 1, pk: pi, s, lat });
    }
    acc += len;
  });
  // --- dot slots: a little coil of strokes in each dot
  const dotIds = ["P", "h", "E"] as const;
  type DSlot = { x: number; y: number; a: number; L: number; w: number; cx: number; cy: number; beat: number; gs: number };
  const dslots: DSlot[] = [];
  const PER_DOT = 18;
  dotIds.forEach((id, di) => {
    const d = place.dot(id);
    for (let j = 0; j < PER_DOT; j++) {
      const th = (2 * Math.PI * j) / PER_DOT + hash(di * 100 + j, 3) * 0.4;
      const rr = d.r * (0.2 + 0.45 * hash(di * 100 + j, 5));
      dslots.push({ x: d.x + rr * Math.cos(th), y: d.y + rr * Math.sin(th), a: th + Math.PI / 2, L: d.r * 1.25, w: d.r * 0.78, cx: d.x, cy: d.y, beat: T.dots[di], gs: [0.08, 0.62, 0.98][di] });
    }
  });
  // --- choose the strokes: violet ones for the lines, blue ones for the dots (deterministic)
  const viol: number[] = [], blue: number[] = [];
  for (let i = 0; i < n; i++) {
    const L = p.layer[i];
    if (p.ink[i] === 1 && L >= 1 && L <= 3 && p.o[i] > 0.45) viol.push(i);
    if (p.ink[i] === 2 && L >= 1 && L <= 3) blue.push(i);
  }
  const pick = (arr: number[], m: number, salt: number) => arr.map((i) => [hash(i, salt), i]).sort((a, b) => a[0] - b[0]).slice(0, m).map((v) => v[1]);
  const lineIdx = pick(viol, slots.length, 21);
  const dotIdx = pick(blue, dslots.length, 23);
  // spatial pairing: strokes from the left of the painting fly to the left of the mark, etc. (fewer crossings)
  const byPos = (idx: number[]) => idx.slice().sort((a, b) => p.x[a] + 0.35 * p.y[a] - (p.x[b] + 0.35 * p.y[b]));
  const slotOrder = slots.map((s, i) => [s.x + 0.35 * s.y, i]).sort((a, b) => a[0] - b[0]).map((v) => v[1]);
  const lineSorted = byPos(lineIdx);
  lineSorted.forEach((i, r) => {
    const s = slots[slotOrder[Math.floor((r * slots.length) / lineSorted.length)]];
    p.role[i] = 1;
    p.tx[i] = s.x; p.ty[i] = s.y; p.ta[i] = s.a; p.tL[i] = s.L; p.tw[i] = s.w;
    p.tspr[i] = Math.floor(p.spr[i] / p.bends) * p.bends + s.bend; p.tflip[i] = s.flip;
    p.pk[i] = s.pk; p.ps[i] = s.s; p.plat[i] = s.lat;
    p.rg[i] = T.regroup + s.gs * 40 + hash(i, 31) * 10;
    p.pass[i] = s.pass;
  });
  const dotSorted = byPos(dotIdx);
  const dslotOrder = dslots.map((s, i) => [s.x + 0.35 * s.y, i]).sort((a, b) => a[0] - b[0]).map((v) => v[1]);
  dotSorted.forEach((i, r) => {
    const s = dslots[dslotOrder[Math.floor((r * dslots.length) / dotSorted.length)]];
    p.role[i] = 2;
    p.tx[i] = s.x; p.ty[i] = s.y; p.ta[i] = s.a; p.tL[i] = s.L; p.tw[i] = s.w;
    p.tspr[i] = Math.floor(p.spr[i] / p.bends) * p.bends + 2; p.tflip[i] = 0;
    p.rg[i] = T.regroup + s.gs * 36 + hash(i, 37) * 8;
    p.pass[i] = s.beat;
    p.dcx[i] = s.cx; p.dcy[i] = s.cy;
  });
  // --- everyone else lifts off during the flow: paper-white glazes first, then fine to coarse
  for (let i = 0; i < n; i++) {
    if (p.role[i]) continue;
    // every ink lifts at the same rate so the painting thins out evenly instead of darkening;
    // the broad underpainting washes leave a little earlier, the fine marks linger
    const r = hash(i, 41);
    p.lift[i] = T.flow + 8 + r * 50 - (p.layer[i] === 0 ? 8 : 0) + p.layer[i] * 2;
  }
  return p;
}

// ------------------------------------------------------------------ the flow field and its integration

interface Wave { kx: number; ky: number; ph: number; om: number; sp: number }
function waves(W: number, H: number): Wave[] {
  const base = Math.min(W, H);
  const spec = [
    [0.92, 0.3, 6.5], [0.62, 1.9, 4.6], [0.41, 3.7, 3.2], [1.3, 5.1, 2.4], [0.28, 0.9, 1.6],
  ];
  return spec.map(([lam, dir, sp], i) => {
    const k = (2 * Math.PI) / (lam * base);
    return { kx: k * Math.cos(dir), ky: k * Math.sin(dir), ph: i * 1.7 + 0.4, om: 0.035 * (i % 2 ? 1 : -1), sp };
  });
}

/** stream-function flow: divergence free, so strokes swirl instead of clumping */
function vel(ws: Wave[], x: number, y: number, t: number) {
  let vx = 0, vy = 0;
  for (const w of ws) {
    const c = Math.cos(w.kx * x + w.ky * y + w.ph + w.om * t) * w.sp;
    const k = Math.hypot(w.kx, w.ky);
    vx += (c * w.ky) / k;
    vy -= (c * w.kx) / k;
  }
  return { vx, vy };
}

export const flowAmt = (f: number) => smooth(T.flow, T.flow + 26, f);

class Flow {
  ws: Wave[];
  f = -1;
  x: Float32Array; y: Float32Array; a: Float32Array; sp: Float32Array;
  constructor(private p: Plan) {
    this.ws = waves(p.W, p.H);
    this.x = new Float32Array(p.n); this.y = new Float32Array(p.n); this.a = new Float32Array(p.n); this.sp = new Float32Array(p.n);
  }
  reset() {
    const p = this.p;
    this.x.set(p.x); this.y.set(p.y); this.a.set(p.a); this.sp.fill(0);
    this.f = T.flow;
  }
  to(frame: number) {
    if (frame < this.f || this.f < 0) this.reset();
    const p = this.p;
    while (this.f < frame) {
      const f = this.f;
      const m = flowAmt(f);
      for (let i = 0; i < p.n; i++) {
        if (!p.role[i] && f > p.lift[i] + 16) continue;
        const v = vel(this.ws, this.x[i], this.y[i], f);
        // fine strokes are lighter: they ride the current a little faster
        const g = m * (1 + 0.12 * p.layer[i]);
        // the strokes the mark will need are gathered while they swirl, so the regroup is a short merge
        if (p.role[i]) {
          const pull = 0.03 * smooth(T.flow + 16, T.regroup + 24, f);
          v.vx += ((p.tx[i] - this.x[i]) * pull) / Math.max(g, 1e-3);
          v.vy += ((p.ty[i] - this.y[i]) * pull) / Math.max(g, 1e-3);
        }
        this.x[i] += v.vx * g;
        this.y[i] += v.vy * g;
        const sp = Math.hypot(v.vx, v.vy) * g;
        this.sp[i] = sp;
        if (sp > 0.05) {
          const head = Math.atan2(v.vy, v.vx) + Math.PI; // the dense head leads, the frayed tail trails
          this.a[i] += angDiff(this.a[i], head) * Math.min(0.2, 0.025 * sp);
        }
      }
      this.f++;
    }
  }
}

// ------------------------------------------------------------------ camera

/** a slow push into the painting while it is made and held, released as the strokes lift */
export function camera(f: number) {
  const push = 0.035 * easeInOut(clamp01(f / T.flow));
  const back = easeInOut(clamp01((f - T.flow) / 40));
  return 1 + push * (1 - back);
}

// ------------------------------------------------------------------ assets

export interface Sprites {
  ink: HTMLCanvasElement[];
  tooth: HTMLImageElement;
}

const loadImg = (src: string) =>
  new Promise<HTMLImageElement>((res, rej) => {
    const im = new Image();
    im.onload = () => res(im);
    im.onerror = () => rej(new Error("brushstroke: could not load " + src));
    im.src = src;
  });

let spritesP: Promise<Sprites> | null = null;
export function loadSprites(atlasSrc: string, toothSrc: string, inks: [number, number, number][]): Promise<Sprites> {
  if (!spritesP) {
    spritesP = Promise.all([loadImg(atlasSrc), loadImg(toothSrc)]).then(([atlas, tooth]) => {
      const ink = inks.map(([r, g, b]) => {
        const c = document.createElement("canvas");
        c.width = atlas.width; c.height = atlas.height;
        const x = c.getContext("2d")!;
        x.drawImage(atlas, 0, 0);
        x.globalCompositeOperation = "source-in";
        x.fillStyle = `rgb(${r},${g},${b})`;
        x.fillRect(0, 0, c.width, c.height);
        return c;
      });
      return { ink, tooth };
    });
  }
  return spritesP;
}

// ------------------------------------------------------------------ draw one frame

const flows = new WeakMap<Plan, Flow>();

export interface DrawOpts {
  /** freeze the boil (for the cover still) */
  still?: boolean;
}

export function drawFrame(ctx: CanvasRenderingContext2D, p: Plan, sp: Sprites, frame: number, paper: string, opts: DrawOpts = {}) {
  const { W, H, SW, SH, body } = p;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalCompositeOperation = "source-over";
  ctx.globalAlpha = 1;
  ctx.fillStyle = paper;
  ctx.fillRect(0, 0, W, H);

  const flowing = frame >= T.flow;
  let fl: Flow | undefined;
  if (flowing) {
    fl = flows.get(p);
    if (!fl) { fl = new Flow(p); flows.set(p, fl); }
    fl.to(frame);
  }
  const cam = camera(frame);
  const cx = p.center.x, cy = p.center.y;
  const boilStep = Math.floor(frame / 4);
  const boilAmt = opts.still ? 0 : 1 - smooth(T.flow, T.flow + 12, frame);

  for (let i = 0; i < p.n; i++) {
    const t0 = p.t[i];
    if (frame < t0) continue;
    const role = p.role[i];
    let x = p.x[i], y = p.y[i], a = p.a[i], L = p.L[i], w = p.w[i], o = p.o[i];
    let spr = p.spr[i], flip = p.flip[i];
    let reveal = pen(clamp01((frame - t0) / p.d[i]));
    // brush press: the stroke widens a touch as the bristles load onto the paper
    w *= 0.86 + 0.14 * reveal;

    if (boilAmt > 0 && frame > t0 + p.d[i]) {
      const s = Math.sqrt(w / 14) * boilAmt;
      x += (hash(i, boilStep) - 0.5) * 0.9 * s;
      y += (hash(i, boilStep + 7777) - 0.5) * 0.9 * s;
      a += (hash(i, boilStep + 3333) - 0.5) * 0.012 * boilAmt;
    }

    if (flowing && fl) {
      const m = flowAmt(frame);
      x = fl.x[i]; y = fl.y[i]; a = fl.a[i];
      L *= 1 + Math.min(0.4, 0.035 * fl.sp[i]) * m;
      if (role === 0) {
        const k = 1 - easeIn(clamp01((frame - p.lift[i]) / 16));
        if (k <= 0.001) continue;
        reveal = Math.min(reveal, k);
        w *= 0.55 + 0.45 * k;
      } else {
        const u0 = clamp01((frame - p.rg[i]) / T.regroupDur);
        const u = easeInOut(u0);
        if (u > 0) {
          // target: dots coil in place; mark strokes first fly to a point earlier on their centre line, then
          // slide along it into their slot, head first, so each letter is written by the current in pen order
          const SPLIT = 0.55;
          if (role === 1) {
            const path = p.paths[p.pk[i]], s0 = p.ps[i], se = s0 * 0.5;
            const lat = p.plat[i], K = p.place.k;
            const onLine = (q: PathPt) => p.place.px(q.x - Math.sin(q.a) * lat, q.y + Math.cos(q.a) * lat);
            if (u0 < SPLIT) {
              // a Hermite curve from where the current left the stroke to the entry point, arriving tangent to the
              // centre line and still moving, so the stroke merges into the letter instead of hitting it
              const ce = at(path, se), E = onLine(ce);
              const dist = Math.hypot(E.x - x, E.y - y);
              const m0x = Math.cos(a + Math.PI) * dist * 0.25, m0y = Math.sin(a + Math.PI) * dist * 0.25;
              const vv = ((s0 - se) * K * 1.6) / (1 - SPLIT) * SPLIT + dist * 0.9; // arrive along the line, from behind
              const m1x = Math.cos(ce.a) * vv, m1y = Math.sin(ce.a) * vv;
              const t = u0 / SPLIT, tt = 2 * t * t - t * t * t;
              const t2 = tt * tt, t3 = t2 * tt;
              const h00 = 2 * t3 - 3 * t2 + 1, h10 = t3 - 2 * t2 + tt, h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
              const d00 = 6 * t2 - 6 * tt, d10 = 3 * t2 - 4 * tt + 1, d01 = -6 * t2 + 6 * tt, d11 = 3 * t2 - 2 * tt;
              const X = h00 * x + h10 * m0x + h01 * E.x + h11 * m1x;
              const Y = h00 * y + h10 * m0y + h01 * E.y + h11 * m1y;
              const hx = d00 * x + d10 * m0x + d01 * E.x + d11 * m1x, hy = d00 * y + d10 * m0y + d01 * E.y + d11 * m1y;
              const head = Math.atan2(hy, hx) + Math.PI;
              a = a + angDiff(a, head) * smooth(0, 0.3, t);
              x = X; y = Y;
              L *= 1 + 0.45 * Math.sin(Math.PI * t);
            } else {
              // then it slides along the centre line into its slot, slowing as it lands
              const v = clamp01((u0 - SPLIT) / (1 - SPLIT));
              const ve = 1 - (1 - v) * (1 - v);
              const c = at(path, lerp(se, s0, ve)), P = onLine(c);
              x = P.x; y = P.y; a = c.a + Math.PI;
              L *= 1 + 0.6 * (1 - ve);
            }
          } else {
            // dots: a bowed flight into the coil
            const TX = p.tx[i], TY = p.ty[i];
            const uP2 = easeInOut(clamp01(u0 + 0.02));
            const dx = TX - x, dy = TY - y, dist = Math.hypot(dx, dy);
            const bk = dist * (0.32 + 0.16 * hash(i, 51));
            const bow = Math.sin(Math.PI * u) * bk, bow2 = Math.sin(Math.PI * uP2) * bk;
            const nx = dist > 1e-3 ? -dy / dist : 0, ny = dist > 1e-3 ? dx / dist : 0;
            const hx = (uP2 - u) * dx + (bow2 - bow) * nx, hy = (uP2 - u) * dy + (bow2 - bow) * ny;
            const fly = Math.atan2(hy, hx) + Math.PI;
            const a1 = a + angDiff(a, fly) * smooth(0, 0.25, u0);
            a = a1 + angDiff(a1, p.ta[i]) * smooth(0.7, 1, u0);
            x = lerp(x, TX, u) + nx * bow;
            y = lerp(y, TY, u) + ny * bow;
            L *= 1 + 0.9 * Math.sin(Math.PI * u0) * (1 - u0);
          }
          L = lerp(L, p.tL[i], u);
          w = lerp(w, p.tw[i], u);
          o = lerp(o, 0.96, u);
          if (u > 0.5) { spr = p.tspr[i]; flip = p.tflip[i]; }
        }
        if (role === 1) {
          // the master pen passes: the painted stroke lifts back into its head
          const k = 1 - easeOut(clamp01((frame - p.pass[i]) / 5));
          if (k <= 0.001) continue;
          reveal = Math.min(reveal, k);
        } else {
          // the dot's coil tightens and condenses into the clean dot on the beat
          const beat = p.pass[i];
          if (frame >= beat) continue;
          const c = easeIn(clamp01((frame - (beat - 7)) / 7));
          x = lerp(x, p.dcx[i], c); y = lerp(y, p.dcy[i], c);
          L *= 1 - 0.55 * c; w *= 1 - 0.35 * c;
          a += c * 1.4;
        }
      }
    }
    if (cam !== 1) { x = cx + (x - cx) * cam; y = cy + (y - cy) * cam; L *= cam; w *= cam; }
    if (reveal <= 0.002) continue;
    const Dh = w / body;
    const ca = Math.cos(a), sa = Math.sin(a), fs = flip ? -1 : 1;
    ctx.setTransform(ca, sa, -sa * fs, ca * fs, x, y);
    ctx.globalAlpha = o;
    const bends = p.bends;
    const sx = (spr % bends) * SW, sy = Math.floor(spr / bends) * SH;
    ctx.drawImage(sp.ink[p.ink[i]], sx, sy, SW * reveal, SH, -L / 2, -Dh / 2, L * reveal, Dh);
  }
  // the paper's tooth over everything painted
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  ctx.globalCompositeOperation = "multiply";
  ctx.drawImage(sp.tooth, 0, 0, W, H, 0, 0, W, H);
  ctx.globalCompositeOperation = "source-over";
}

