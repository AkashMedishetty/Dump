/**
 * PhE 2027, week 3: "Sankranti: everyone looks up." Layered cardstock (the paper-cut medium), Canvas 2D, deterministic.
 *
 * Story: Hyderabad terraces in cut card, a sky of paper kites over the Charminar. Three strings whip up from the
 * flyers' hands; everyone on the rooftops looks up; the camera tilts into the sky. "Sankranti week." "Everyone looks
 * up." The blue kite loops. A violet kite crosses its string (a pench), saws three times, and cuts it. The blue kite
 * drifts down like a leaf, trailing its thread, while the camera comes back down to the rooftops and the PhE mark is
 * laid into the sky as cut strips. The falling kite lands as the E's dot. "We compose experiences."
 *
 * Reuses the paper engine of mediums/paper-cut (cut edges, card shadows, grain, stamps) and its ink stocks.
 * Camera: a vertical tilt; each layer has a parallax factor p, screen y = world y + camY * p. Pieces move on twos,
 * the camera on ones.
 */
import TL from "./timeline.json";
import { GEOMETRY, drawCanvas, drop, restPose } from "../../../phe/brand/phe-logo.js";
import { cut, cutCircle, drawPiece, grainPattern, hash, layStamp, noise1, pathOf, roundRectPoly, scratchCanvas, strHash, type Pt } from "../../mediums/paper-cut/paper";
import { INK } from "../../mediums/paper-cut/scene";

export const W = 1080;
export const H = 1920;
export const FRAMES = TL.frames;
export const FPS = TL.fps;

const RIM: Record<string, string> = {
  [INK.warm]: "#FBF9F5",
  [INK.white]: "#FFFFFF",
  [INK.sand]: "#F4EFE7",
  [INK.violet]: "#4B3191",
  [INK.v400]: "#8D7BCE",
  [INK.v200]: "#DDD6F4",
  [INK.v100]: "#F3F0FB",
  [INK.blue]: "#5A88F0",
  [INK.ink]: "#3B2E5C",
};
const FONT = "PheSans, 'DM Sans', Arial, sans-serif";

// ------------------------------------------------------------------ small maths

const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const outCubic = (u: number) => 1 - (1 - u) ** 3;
const inOutCubic = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - (-2 * u + 2) ** 3 / 2);
const inOutSine = (u: number) => -(Math.cos(Math.PI * u) - 1) / 2;
const twos = (f: number) => Math.floor(f / 2) * 2;

// ------------------------------------------------------------------ the logo placement (kit endCardLayout: primary, 600 px, left 90, top 560)

const LK = 600 / 438.99;
const LOGO = { x: 90, y: 560, k: LK };
const DOT = Object.fromEntries(GEOMETRY.dots.map((d) => [d.id, { x: LOGO.x + d.x * LK, y: LOGO.y + d.y * LK, r: d.r * LK }])) as Record<"P" | "h" | "E", { x: number; y: number; r: number }>;
const TAG_BASE = 1112; // snap(place.y + place.h + clear * 2.3 + 76 * 0.7)
const URL_BASE = 1920 - 420 - 56;
const GREET_BASE = 472;

// ------------------------------------------------------------------ camera

const CAM_UP = 700;
const CAM_END = 120;
export function camY(f: number) {
  const [a, b] = TL.tiltUp, [c, d] = TL.tiltDown;
  let y: number;
  if (f < a) y = 0;
  else if (f < b) y = CAM_UP * inOutCubic((f - a) / (b - a));
  else if (f < c) y = CAM_UP + 24 * inOutSine((f - b) / (c - b));
  else if (f < d) y = lerp(CAM_UP + 24, CAM_END, inOutCubic((f - c) / (d - c)));
  else y = CAM_END;
  // the snap jolts the camera for three frames
  const s = f - TL.pench.snap;
  if (s >= 0 && s < 4) y += [7, -4, 2, 0][s];
  return y;
}

// ------------------------------------------------------------------ pieces

interface Piece { path: Path2D; fill: string; elev: number; seed: number; rule?: CanvasFillRule; grain?: number; rim?: boolean }
const P = (polys: Pt[][], fill: string, elev: number, seed: number, extra: Partial<Piece> = {}): Piece => ({ path: pathOf(polys), fill, elev, seed, ...extra });

function drawP(ctx: CanvasRenderingContext2D, pc: Piece, lift = 0) {
  drawPiece(ctx, pc.path, { fill: pc.fill, rim: pc.rim === false ? undefined : RIM[pc.fill], elev: pc.elev * (1 + 2 * lift), lift, scale: 1, rule: pc.rule, seed: pc.seed, grain: pc.grain ?? 1 });
}

/** a building block with a parapet lip, from x0..x1, roof at `top`, running down off the sheet */
function block(x0: number, x1: number, top: number, seed: number): Pt[] {
  const lip = 6, lipH = 13, bottom = top + 1400;
  return cut(
    [
      [x0 - lip, top], [x1 + lip, top], [x1 + lip, top + lipH], [x1, top + lipH],
      [x1, bottom], [x0, bottom], [x0, top + lipH], [x0 - lip, top + lipH],
    ],
    { amp: 1.3, seed, step: 6 },
  );
}

/** a black Sintex-style water tank on a little stand: a rounded drum with a lid */
function tank(cx: number, base: number, s: number, seed: number): Pt[][] {
  const w = 58 * s, h = 64 * s;
  const drum = cut(roundRectPoly(cx - w / 2, base - h - 8 * s, w, h, 12 * s), { amp: 0.7, seed });
  const lid = cut(roundRectPoly(cx - w * 0.22, base - h - 15 * s, w * 0.44, 9 * s, 4 * s), { amp: 0.4, seed: seed + 1 });
  const legs = cut([[cx - w * 0.42, base - 9 * s], [cx + w * 0.42, base - 9 * s], [cx + w * 0.42, base + 2], [cx - w * 0.42, base + 2]], { amp: 0.4, seed: seed + 2 });
  return [drum, lid, legs];
}

/** a stair-head room (mumty) with a door slit */
function mumty(x0: number, w: number, base: number, h: number, seed: number): { box: Pt[]; door: Pt[] } {
  const box = cut([[x0 - 4, base - h], [x0 + w + 4, base - h], [x0 + w + 4, base - h + 9], [x0 + w, base - h + 9], [x0 + w, base + 2], [x0, base + 2], [x0, base - h + 9], [x0 - 4, base - h + 9]], { amp: 1, seed });
  const door = cut([[x0 + w * 0.56, base - h * 0.68], [x0 + w * 0.82, base - h * 0.68], [x0 + w * 0.82, base + 2], [x0 + w * 0.56, base + 2]], { amp: 0.5, seed: seed + 1 });
  return { box, door };
}

/** a dish antenna on a pole */
function dish(cx: number, base: number, s: number, seed: number): Pt[][] {
  const pole = cut([[cx - 2.5 * s, base - 40 * s], [cx + 2.5 * s, base - 40 * s], [cx + 2.5 * s, base + 2], [cx - 2.5 * s, base + 2]], { amp: 0.3, seed });
  const N = 22, pts: Pt[] = [];
  const a0 = -0.5; // tilted towards the sky
  for (let i = 0; i < N; i++) {
    const t = (i / N) * Math.PI * 2;
    const ex = Math.cos(t) * 22 * s, ey = Math.sin(t) * 9 * s;
    pts.push([cx + 6 * s + ex * Math.cos(a0) - ey * Math.sin(a0), base - 52 * s + ex * Math.sin(a0) + ey * Math.cos(a0)]);
  }
  return [pole, cut(pts, { amp: 0.4, seed: seed + 1 })];
}

// ---- the Charminar, front elevation, built in metres (1 m = u px), ground at (cx, gy)
function charminar(cx: number, gy: number, u: number, seed: number): { body: Pt[][]; minarets: Pt[][]; domes: Pt[][] } {
  const X = (m: number) => cx + m * u, Y = (m: number) => gy - m * u;
  // the facade with its great pointed arch and an upper arcade of small arches (holes, even-odd)
  const outer: Pt[] = [[X(-9.6), Y(0)], [X(-9.6), Y(31)], [X(9.6), Y(31)], [X(9.6), Y(0)]];
  const archPts = (x0: number, x1: number, y0: number, spring: number, n = 10): Pt[] => {
    // a pointed arch: two arcs, each centred on the springing line at 0.8 of the span from its own side
    const span = x1 - x0, r = 0.8 * span, xm = (x0 + x1) / 2;
    const th = Math.acos((x0 + r - xm) / r);
    const left: Pt[] = [];
    for (let i = 0; i <= n; i++) {
      const a = (i / n) * th;
      left.push([x0 + r - r * Math.cos(a), spring + r * Math.sin(a)]);
    }
    const right = left.slice(0, -1).reverse().map(([x, y]) => [2 * xm - x, y] as Pt);
    return [[x0, y0], ...left, ...right, [x1, y0]].map(([x, y]) => [X(x), Y(y)] as Pt);
  };
  const bigArch = archPts(-5.4, 5.4, 0, 12.2, 12).reverse();
  const small: Pt[][] = [];
  for (let i = 0; i < 6; i++) {
    const x0 = -7.6 + i * 2.6;
    small.push(archPts(x0, x0 + 1.6, 23.6, 26.6, 5).reverse());
  }
  // balcony band (a ledge that sticks out) and the parapet's little merlons
  const band = [[X(-10.4), Y(21.2)], [X(10.4), Y(21.2)], [X(10.4), Y(22.4)], [X(-10.4), Y(22.4)]] as Pt[];
  const merlons: Pt[][] = [];
  for (let i = 0; i < 9; i++) {
    const x0 = -8.6 + i * 2.05;
    merlons.push([[X(x0), Y(31)], [X(x0 + 1.1), Y(31)], [X(x0 + 1.1), Y(32.6)], [X(x0 + 0.55), Y(33.4)], [X(x0), Y(32.6)]]);
  }
  const body = [cut(outer, { amp: 0.9, seed }), ...[bigArch, ...small].map((p, i) => cut(p, { amp: 0.4, seed: seed + 10 + i }))];
  // minarets: a shaft of stacked storeys with balcony rings, then an onion dome and finial
  const minarets: Pt[][] = [band, ...merlons].map((p, i) => cut(p, { amp: 0.4, seed: seed + 40 + i }));
  const domes: Pt[][] = [];
  for (const side of [-1, 1]) {
    const mx = side * 9.9;
    const rings = [[0, 2.1], [20, 2.1], [21, 2.7], [22, 2.7], [22.6, 1.9], [32.5, 1.8], [33.3, 2.5], [34.2, 2.5], [34.8, 1.7], [42.5, 1.6], [43.2, 2.3], [44.0, 2.3], [44.6, 1.5], [49.4, 1.5], [50.0, 2.0], [50.6, 2.0]];
    // rebuild as a proper outline: right side going up, left side coming down
    const right: Pt[] = [], left: Pt[] = [];
    for (let i = 0; i < rings.length; i++) {
      const [y, r] = rings[i];
      const prev = i ? rings[i - 1][1] : r;
      if (i) right.push([X(mx + prev), Y(y)]);
      right.push([X(mx + r), Y(y)]);
    }
    for (let i = rings.length - 1; i >= 0; i--) {
      const [y, r] = rings[i];
      const prev = i ? rings[i - 1][1] : r;
      left.push([X(mx - r), Y(y)]);
      if (i) left.push([X(mx - prev), Y(y)]);
    }
    minarets.push(cut([...right, ...left], { amp: 0.35, seed: seed + 60 + side, step: 5 }));
    // onion dome on the top storey, with a finial
    const dome: Pt[] = [];
    const base = 50.6, hgt = 4.6, wd = 1.75;
    const N = 18;
    for (let i = 0; i <= N; i++) {
      const t = i / N;
      const bulge = Math.sin(Math.PI * Math.min(1, t * 1.25)) * 0.55 + (1 - t) * 0.9;
      dome.push([X(mx + wd * bulge * (1 - t * t * 0.6)), Y(base + hgt * t)]);
    }
    dome.push([X(mx + 0.18), Y(base + hgt + 1.6)], [X(mx - 0.18), Y(base + hgt + 1.6)]);
    for (let i = N; i >= 0; i--) {
      const t = i / N;
      const bulge = Math.sin(Math.PI * Math.min(1, t * 1.25)) * 0.55 + (1 - t) * 0.9;
      dome.push([X(mx - wd * bulge * (1 - t * t * 0.6)), Y(base + hgt * t)]);
    }
    domes.push(cut(dome, { amp: 0.25, seed: seed + 80 + side, step: 4 }));
  }
  return { body, minarets, domes };
}

// ---- figures: a capsule body + a round head (people = circles), arms as thin capsules

interface Fig { x: number; foot: number; s: number; body: string; head: string; seed: number; flyer?: "L" | "B" | "R"; point?: number; cheer?: number; order: number; lean: number }

function capsule(x0: number, y0: number, x1: number, y1: number, w: number): Pt[] {
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L, r = w / 2;
  const pts: Pt[] = [];
  const a = Math.atan2(dy, dx);
  for (let i = 0; i <= 8; i++) {
    const t = a + Math.PI / 2 + (i / 8) * Math.PI;
    pts.push([x0 + Math.cos(t) * r, y0 + Math.sin(t) * r]);
  }
  for (let i = 0; i <= 8; i++) {
    const t = a - Math.PI / 2 + (i / 8) * Math.PI;
    pts.push([x1 + Math.cos(t) * r, y1 + Math.sin(t) * r]);
  }
  void nx; void ny;
  return pts;
}

// ------------------------------------------------------------------ the static world (built once)

interface Layer { p: number; pieces: Piece[] }
interface World {
  far: Layer; // skyline + Charminar
  mid: Layer; // the neighbours' terraces
  midFigs: Fig[];
  fore: Layer; // our own terrace's parapet
  foreFigs: Fig[];
  farKites: Array<{ x: number; y: number; h: number; design: KiteDesign; seed: number }>;
}

let WORLD: World | null = null;
function world(): World {
  if (WORLD) return WORLD;
  const V = INK;

  // far skyline (lightest violet), the Charminar in sand
  const far: Layer = { p: 0.7, pieces: [] };
  const farBlocks: Array<[number, number, number]> = [[-30, 170, 1440], [170, 330, 1410], [330, 470, 1452], [470, 610, 1424], [960, 1110, 1330]];
  {
    // a small mosque dome and a slim minaret on the far left blocks (old-city skyline)
    const cx = 530, base = 1424, r = 44;
    const dome: Pt[] = [];
    for (let i = 0; i <= 20; i++) {
      const t = Math.PI + (i / 20) * Math.PI;
      dome.push([cx + Math.cos(t) * r, base - 6 + Math.sin(t) * r * 1.08]);
    }
    dome.push([cx + r, base + 2], [cx - r, base + 2]);
    far.pieces.push(P([cut(dome, { amp: 0.6, seed: 540 }), cut([[cx - 3, base - 50], [cx + 3, base - 50], [cx + 2, base - 70], [cx - 2, base - 70]], { amp: 0.2, seed: 541 })], V.v100, 2.4, 540));
    const mx = 652;
    far.pieces.push(P([cut(capsule(mx, 1470, mx, 1330, 14), { amp: 0.4, seed: 542 }), cut(roundRectPoly(mx - 11, 1350, 22, 7, 3), { amp: 0.3, seed: 543 })], V.v100, 2.4, 542));
  }
  const ch = charminar(790, 1580, 7.6, 500);
  far.pieces.push(P(ch.body, V.sand, 2.2, 502, { rule: "evenodd" }));
  far.pieces.push(P(ch.minarets.slice(0, 10), V.sand, 1.2, 501));
  far.pieces.push(P(ch.minarets.slice(10), V.sand, 2.4, 503));
  far.pieces.push(P(ch.domes, V.sand, 2.4, 504));
  farBlocks.forEach(([a, b, t], i) => far.pieces.push(P([block(a, b, t, 520 + i)], V.v100, 2.4, 520 + i)));

  // the neighbours' terraces (v200, two in v400) with tanks, a stair-head, a dish, and people (two of them flying)
  const mid: Layer = { p: 1.0, pieces: [] };
  const midBlocks: Array<[number, number, number, string]> = [[-30, 180, 1500, V.v200], [180, 360, 1476, V.v400], [360, 560, 1510, V.v200], [560, 760, 1462, V.v200], [760, 880, 1494, V.v400], [880, 1110, 1470, V.v200]];
  midBlocks.forEach(([a, b, t, c], i) => mid.pieces.push(P([block(a, b, t, 600 + i)], c, 3.4, 600 + i)));
  mid.pieces.push(P(tank(250, 1476, 0.85, 620), V.ink, 3, 620));
  mid.pieces.push(P(tank(1050, 1470, 0.8, 623), V.ink, 3, 623));
  const mm = mumty(585, 84, 1462, 80, 626);
  mid.pieces.push(P([mm.box], V.v200, 3.4, 626));
  mid.pieces.push(P([mm.door], V.v400, 1, 627));
  mid.pieces.push(P(dish(820, 1494, 0.85, 628), V.v200, 2.6, 628));
  for (const [a, b, t, c] of midBlocks) {
    if (c !== V.v200) continue;
    for (let k = 0; k < 2; k++) {
      const wx = a + (b - a) * (0.28 + 0.4 * k) - 12, wy = t + 64;
      mid.pieces.push(P([cut([[wx, wy], [wx + 24, wy], [wx + 24, wy + 34], [wx, wy + 34]], { amp: 0.4, seed: 640 + a + k })], V.v100, 0.8, 640 + k));
    }
  }
  const midFigs: Fig[] = [
    { x: 90, foot: 1500, s: 0.78, body: V.violet, head: V.violet, seed: 700, order: 3, lean: -1, cheer: 1 },
    { x: 330, foot: 1476, s: 0.74, body: V.violet, head: V.ink, seed: 701, order: 6, lean: 1, point: 1 },
    { x: 690, foot: 1462, s: 0.86, body: V.violet, head: V.ink, seed: 904, order: 0, lean: 1, flyer: "R" },
    { x: 950, foot: 1470, s: 0.84, body: V.violet, head: V.violet, seed: 902, order: 0, lean: -1, flyer: "L" },
  ];

  // our own terrace: a low parapet across the foot of the frame, the blue kite's flyer and two neighbours
  const fore: Layer = { p: 1.5, pieces: [] };
  fore.pieces.push(P([cut([[-40, 1818], [1120, 1806], [1120, 1834], [1100, 1834], [1100, 2600], [-20, 2600], [-20, 1846], [-40, 1846]], { amp: 1.6, seed: 950, step: 7 })], V.violet, 5, 950));
  const foreFigs: Fig[] = [
    { x: 150, foot: 1822, s: 1.5, body: V.violet, head: V.ink, seed: 960, order: 2, lean: -1, point: 1, cheer: 2 }, // a child, pointing
    { x: 420, foot: 1818, s: 2.2, body: V.violet, head: V.ink, seed: 961, order: 0, lean: 1, flyer: "B", cheer: 1 },
    { x: 900, foot: 1808, s: 2.1, body: V.violet, head: V.ink, seed: 962, order: 6, lean: -1, point: 1, cheer: 1 },
  ];

  // far kites: the city already flying (no lines: at this distance a thread is invisible).
  // Placed so they never sit under type: the headline (mid tilt) and the end card are both kept clear.
  const D: KiteDesign[] = [
    { fill: V.v200, mode: "solid" }, { fill: V.white, fill2: V.v200, mode: "top" }, { fill: V.sand, fill2: V.v400, mode: "half" },
    { fill: V.v100, fill2: V.v400, mode: "patch" }, { fill: V.v400, mode: "solid" }, { fill: V.white, fill2: V.violet, mode: "half" },
  ];
  const fk: Array<[number, number, number, number]> = [
    [150, 330, 50, 2], [440, 250, 28, 0], [690, 300, 36, 5], [300, -70, 38, 3], [560, -210, 30, 1], [90, -330, 28, 4],
    [930, 120, 46, 1], [1030, 330, 32, 4], [1010, 780, 54, 3], [960, 1000, 30, 0], [840, -150, 40, 2], [1000, -400, 36, 5],
  ];
  const farKites = fk.map(([x, y, h, d], i) => ({ x, y, h, design: D[d], seed: 1000 + i * 7 }));

  WORLD = { far, mid, midFigs, fore, foreFigs, farKites };
  return WORLD;
}

// ------------------------------------------------------------------ kites

interface KiteDesign { fill: string; fill2?: string; mode: "solid" | "top" | "half" | "patch" }

/** kite outline at size 100 (spine 100 units, top to bottom), slightly top-heavy like a patang */
const KT: Pt = [0, -55], KR: Pt = [50, -9], KB: Pt = [0, 45], KL: Pt = [-50, -9];
const kiteCache = new Map<string, { body: Path2D; patch: Path2D | null; tail: Path2D }>();
function kitePaths(seed: number, mode: KiteDesign["mode"]) {
  const key = seed + mode;
  let k = kiteCache.get(key);
  if (k) return k;
  const body = pathOf([cut([KT, KR, KB, KL], { amp: 0.9, fine: 0.25, wave: 30, step: 4, seed })]);
  let patch: Path2D | null = null;
  if (mode === "top") patch = pathOf([cut([KT, KR, [0, -9], KL], { amp: 0.5, wave: 20, step: 4, seed: seed + 1 })]);
  if (mode === "half") patch = pathOf([cut([KT, [0, -9], KB, KL], { amp: 0.5, wave: 20, step: 4, seed: seed + 1 })]);
  if (mode === "patch") patch = pathOf([cut([[0, -27], [22, -6], [0, 17], [-22, -6]], { amp: 0.4, wave: 16, step: 3, seed: seed + 1 })]);
  const tail = pathOf([cut([[0, 38], [13, 64], [-13, 64]], { amp: 0.4, wave: 12, step: 3, seed: seed + 2 })]);
  k = { body, patch, tail };
  kiteCache.set(key, k);
  return k;
}

/** draw a kite centred at (x, y) with spine length h px, rotated rot. morph 0..1 rounds it into a disc of radius rEnd. */
function drawKite(ctx: CanvasRenderingContext2D, x: number, y: number, h: number, rot: number, d: KiteDesign, seed: number, elev: number, lift = 0, morph = 0, rEnd = 0) {
  const s = h / 100;
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.translate(x, y);
  ctx.rotate(rot);
  if (morph > 0) {
    // the landing: corners fold under, the card rounds into the dot (radial blend from the kite outline to a circle)
    const N = 64, pts: Pt[] = [];
    const poly = [KT, KR, KB, KL];
    for (let i = 0; i < N; i++) {
      const a = (i / N) * Math.PI * 2 - Math.PI / 2;
      // ray-polygon distance for the kite
      const dx = Math.cos(a), dy = Math.sin(a);
      let rk = 50;
      for (let j = 0; j < 4; j++) {
        const p0 = poly[j], p1 = poly[(j + 1) % 4];
        const ex = p1[0] - p0[0], ey = p1[1] - p0[1];
        const den = dx * ey - dy * ex;
        if (Math.abs(den) < 1e-9) continue;
        const t = (p0[0] * ey - p0[1] * ex) / den, u = (p0[0] * dy - p0[1] * dx) / den;
        if (t > 0 && u >= 0 && u <= 1) rk = t;
      }
      const rc = rEnd / s;
      const r = lerp(rk * s, rc * s, morph);
      pts.push([Math.cos(a) * r, Math.sin(a) * r + lerp(0, 0, morph)]);
    }
    const sc = 1 + 0.0; void sc;
    drawPiece(ctx, pathOf([pts]), { fill: d.fill, rim: RIM[d.fill], elev: elev * (1 + 2 * lift), lift, scale: 1, seed });
    if (morph < 0.6) {
      ctx.save();
      ctx.scale(s * (1 - morph), s * (1 - morph));
      sticks(ctx, s * (1 - morph), 1 - morph / 0.6);
      ctx.restore();
    }
    ctx.restore();
    return;
  }
  ctx.scale(s, s);
  const k = kitePaths(seed, d.mode);
  const e = elev * (1 + 2 * lift);
  drawPiece(ctx, k.tail, { fill: d.fill2 ?? d.fill, rim: RIM[d.fill2 ?? d.fill], elev: e * 0.9, lift, scale: 1, seed: seed + 3, grain: 0.9 });
  drawPiece(ctx, k.body, { fill: d.fill, rim: RIM[d.fill], elev: e, lift, scale: 1, seed, grain: 1 });
  if (k.patch && d.fill2) drawPiece(ctx, k.patch, { fill: d.fill2, rim: RIM[d.fill2], elev: 0.6, scale: 1, seed: seed + 5, grain: 1 });
  sticks(ctx, s, 1);
  ctx.restore();
}

/** the bamboo spine and bow, seen through the paper */
function sticks(ctx: CanvasRenderingContext2D, s: number, a: number) {
  ctx.save();
  ctx.lineCap = "round";
  ctx.strokeStyle = `rgba(26,16,51,${0.28 * a})`;
  ctx.lineWidth = Math.max(1.2 / s, 2.2);
  ctx.beginPath();
  ctx.moveTo(KT[0], KT[1] + 2);
  ctx.lineTo(KB[0], KB[1] - 2);
  ctx.moveTo(KL[0] + 3, KL[1]);
  ctx.quadraticCurveTo(0, -44, KR[0] - 3, KR[1]);
  ctx.stroke();
  ctx.restore();
}

/** a thread: a polyline, Night Ink, hairline */
function thread(ctx: CanvasRenderingContext2D, pts: Pt[], w = 1.6, a = 0.6) {
  if (pts.length < 2) return;
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.strokeStyle = `rgba(26,16,51,${a})`;
  ctx.lineWidth = w;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.stroke();
  ctx.restore();
}

/** a kite line from the hand (a) to the bridle (b): a shallow sag, plus a travelling whip on launch */
function line(a: Pt, b: Pt, f: number, whipAt: number, seed: number, sag = 0.035): Pt[] {
  const N = 48, pts: Pt[] = [];
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  const tw = (f - whipAt) / 16;
  for (let i = 0; i <= N; i++) {
    const u = i / N;
    let x = a[0] + dx * u, y = a[1] + dy * u;
    // sag: gravity pulls the middle down
    y += Math.sin(Math.PI * u) * L * sag;
    // whip: a wave running up the line as it snaps taut
    if (tw >= 0 && tw < 1) {
      const amp = 46 * (1 - tw) * (1 - tw) * Math.sin(Math.PI * u);
      const w = Math.sin(2 * Math.PI * (u * 1.6 - tw * 2.2)) * amp;
      x += nx * w;
      y += ny * w;
    }
    // a little flutter in the line
    const fl = noise1(u * 4 + twos(f) * 0.15, seed) * 2.2 * Math.sin(Math.PI * u);
    pts.push([x + nx * fl, y + ny * fl]);
  }
  return pts;
}

// ------------------------------------------------------------------ main kites (screen space; the camera follows them)

type Key = [number, number, number] | [number, number, number, "whip"]; // frame, x, y (+ a fast out-ease)
function track(keys: Key[], f: number): [number, number] {
  if (f <= keys[0][0]) return [keys[0][1], keys[0][2]];
  for (let i = 1; i < keys.length; i++) {
    if (f <= keys[i][0]) {
      const [f0, x0, y0] = keys[i - 1], [f1, x1, y1] = keys[i];
      const v = (f - f0) / (f1 - f0);
      const u = keys[i][3] === "whip" ? 1 - (1 - v) ** 4 : inOutSine(v);
      return [lerp(x0, x1, u), lerp(y0, y1, u)];
    }
  }
  const l = keys[keys.length - 1];
  return [l[1], l[2]];
}

const DES = {
  B: { fill: INK.blue, mode: "solid" } as KiteDesign,
  R: { fill: INK.violet, fill2: INK.white, mode: "top" } as KiteDesign,
  L: { fill: INK.v200, fill2: INK.violet, mode: "half" } as KiteDesign,
};
const SIZE = { B: 150, R: 138, L: 124 };
const SNAP = TL.pench.snap;
// after the snap the two other kites climb away to the upper right, so their lines lean clear of the end card
const KEYS: Record<"B" | "R" | "L", Key[]> = {
  B: [[-2, 486, 1520], [12, 600, 760, "whip"], [30, 620, 700], [104, 640, 860], [140, 660, 760], [162, 660, 600], [SNAP, 664, 590]],
  R: [[2, 734, 1350], [16, 820, 640, "whip"], [34, 860, 600], [104, 860, 980], [132, 880, 900], [150, 800, 900], [162, 400, 800], [SNAP, 410, 750], [232, 700, 380], [272, 1300, -300]],
  L: [[-6, 904, 1366], [8, 300, 800, "whip"], [28, 260, 760], [104, 220, 1080], [150, 200, 1040], [204, 240, 1000], [240, 320, 420], [286, 1320, -420]],
};
const LAUNCH = { L: TL.whip[0], B: TL.whip[1], R: TL.whip[2] };

function kitePose(id: "B" | "R" | "L", f: number) {
  const fq = twos(f);
  const [bx, by] = track(KEYS[id], fq);
  const seed = { B: 11, R: 23, L: 37 }[id];
  // wind sway, on twos
  let x = bx + 16 * noise1(fq / 22, seed) + 6 * noise1(fq / 7, seed + 1);
  let y = by + 10 * noise1(fq / 27, seed + 2);
  const [px] = track(KEYS[id], fq - 4);
  let rot = 0.16 * noise1(fq / 15, seed + 3) + clamp01(Math.abs(bx - px) / 80) * Math.sign(bx - px) * 0.35;
  let size = SIZE[id];
  // launch: thrown up from the hand
  const l = (f - LAUNCH[id]) / 12;
  if (l < 1) {
    const u = outCubic(clamp01(l));
    size *= lerp(0.45, 1, u);
  }
  // the blue kite's loop
  if (id === "B" && fq >= TL.loop[0] && fq < TL.loop[1]) {
    const u = inOutCubic((fq - TL.loop[0]) / (TL.loop[1] - TL.loop[0]));
    const R = 120;
    x += R * Math.sin(2 * Math.PI * u);
    y += R * (1 - Math.cos(2 * Math.PI * u)) * 0.9;
    rot += 2 * Math.PI * u;
  }
  // the pench: both kites jerk on each saw
  for (const s of TL.pench.saw) {
    const k = fq - s;
    if (k >= 0 && k < 6 && (id === "B" || id === "R")) {
      const j = (k === 0 ? 1 : k === 2 ? -0.5 : 0.2) * (id === "B" ? 1 : -1);
      y += j * 12;
      rot += j * 0.12;
    }
  }
  // after the snap the camera's tilt down carries the sky (the other two kites ride it up)
  if (f > TL.tiltDown[0] && id !== "B") y += (camY(f) - camY(TL.tiltDown[0])) * 0.85;
  return { x, y, rot, size };
}

/** hand of a flyer (screen), given the kite position */
function handOf(fig: Fig, layerDy: number, kite: [number, number]): { shoulder: Pt; hand: Pt } {
  const s = fig.s;
  const sh: Pt = [fig.x + 6 * s * Math.sign(kite[0] - fig.x || 1), fig.foot + layerDy - 84 * s];
  let ang = Math.atan2(kite[1] - sh[1], kite[0] - sh[0]);
  // keep the arm raised: between 25 and 155 degrees above horizontal
  const up = -ang;
  const cl = Math.max(0.45, Math.min(Math.PI - 0.45, up));
  ang = -cl;
  const L = 52 * s;
  return { shoulder: sh, hand: [sh[0] + Math.cos(ang) * L, sh[1] + Math.sin(ang) * L] };
}

// ------------------------------------------------------------------ type, set flat then laid as cut card

function measureWord(text: string, size: number, tracking: number) {
  const m = scratchCanvas("w03-measure", 4, 4).g;
  m.font = `500 ${size}px ${FONT}`;
  (m as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = `${tracking * size}px`;
  return m.measureText(text).width;
}

function stampText(ctx: CanvasRenderingContext2D, key: string, text: string, size: number, x: number, baseline: number, o: { color?: string; tracking?: number; elev?: number; lift?: number; dy?: number; dx?: number; rot?: number; flat?: boolean }) {
  const tracking = o.tracking ?? -0.03;
  const pad = Math.ceil(size * 0.4);
  const w = Math.ceil(measureWord(text, size, tracking)) + pad * 2;
  const h = Math.ceil(size * 1.3) + pad * 2;
  const { c, g } = scratchCanvas("w03-t-" + key, w, h);
  g.font = `500 ${size}px ${FONT}`;
  (g as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = `${tracking * size}px`;
  g.fillStyle = o.color ?? INK.violet;
  g.textBaseline = "alphabetic";
  const by = pad + size;
  g.fillText(text, pad, by);
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const X = x - pad + (o.dx ?? 0), Y = baseline - by + (o.dy ?? 0);
  if (o.flat) {
    g.save();
    g.globalCompositeOperation = "source-atop";
    g.globalAlpha = 0.6;
    g.fillStyle = grainPattern(g);
    g.fillRect(0, 0, w, h);
    g.restore();
    ctx.drawImage(c, X, Y);
  } else {
    layStamp(ctx, c, X, Y, { elev: o.elev ?? 3, lift: o.lift ?? 0, seed: strHash(key) % 512, rot: o.rot ?? 0, px: pad + 20, py: by, grain: 0.7 });
  }
  ctx.restore();
}

/** a word set down by hand: lifted on the two steps before it lands */
function wordIn(f: number, land: number) {
  const fq = twos(f);
  if (fq < land - 4) return null;
  if (fq < land) return { dy: fq === land - 4 ? -28 : -9, dx: 0, rot: fq === land - 4 ? -0.035 : -0.01, lift: 1 };
  return { dy: 0, dx: 0, rot: 0, lift: fq === land ? 0.3 : 0 };
}
/** ...and picked up again: lifted, then slid off to the left */
function wordOut(f: number, off: number) {
  const fq = twos(f);
  if (fq < off) return { dy: 0, dx: 0, rot: 0, lift: 0 };
  const k = (fq - off) / 2;
  if (k === 0) return { dy: -10, dx: 0, rot: 0.01, lift: 1 };
  return { dy: -14 - k * 6, dx: -k * k * 60, rot: 0.02 + k * 0.01, lift: 1 };
}

const LINE1 = ["Sankranti", "week."];
const LINE2 = ["Everyone", "looks", "up."];
const HEAD = { size: 104, x: 90, b1: 404, b2: 516 };

function drawHeadline(ctx: CanvasRenderingContext2D, f: number) {
  if (f >= TL.textOff[1] + 14) return;
  const lines: Array<[string[], number[], number]> = [[LINE1, TL.words1, HEAD.b1], [LINE2, TL.words2, HEAD.b2]];
  let i = 0;
  for (const [words, lands, base] of lines) {
    let x = HEAD.x;
    words.forEach((w, wi) => {
      const a = wordIn(f, lands[wi]);
      const b = wordOut(f, TL.textOff[0] + i * 2);
      i++;
      if (a && b.dx > -1400) {
        const lift = Math.max(a.lift, b.lift);
        stampText(ctx, "h-" + w, w, HEAD.size, x, base, { dy: a.dy + b.dy, dx: b.dx, rot: a.rot + b.rot, lift, elev: 3 });
      }
      x += measureWord(w + " ", HEAD.size, -0.03);
    });
  }
}

// ------------------------------------------------------------------ flyers

/** every flyer with the parallax of the terrace they stand on */
function flyers(): Record<"B" | "R" | "L", { fig: Fig; p: number }> {
  const Wd = world();
  const out = {} as Record<"B" | "R" | "L", { fig: Fig; p: number }>;
  for (const [figs, p] of [[Wd.midFigs, Wd.mid.p], [Wd.foreFigs, Wd.fore.p]] as Array<[Fig[], number]>) {
    for (const fig of figs) if (fig.flyer) out[fig.flyer] = { fig, p };
  }
  return out;
}
function flyerHand(id: "B" | "R" | "L", f: number, kite: [number, number]): Pt {
  const { fig, p } = flyers()[id];
  return handOf(fig, camY(f) * p, kite).hand;
}

// ------------------------------------------------------------------ the frame

export function renderFrame(ctx: CanvasRenderingContext2D, frame: number) {
  const f = frame;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  ctx.globalCompositeOperation = "source-over";
  if (f >= TL.insert[0] && f < TL.insert[1]) {
    drawInsert(ctx, f);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    return;
  }
  const Wd = world();
  const cy = camY(f);

  // the sky is the board itself: Warm White card, its grain drifts a little with the tilt
  ctx.fillStyle = INK.warm;
  ctx.fillRect(0, 0, W, H);
  {
    const pat = grainPattern(ctx);
    pat.setTransform(new DOMMatrix().translate(0, cy * 0.12));
    ctx.fillStyle = pat;
    ctx.fillRect(0, 0, W, H);
  }
  const fq = twos(f);
  const layer = (L: Layer, seed: number) => {
    const bx = (hash(fq / 2, seed) - 0.5) * 0.7, by = (hash(fq / 2, seed + 1) - 0.5) * 0.7;
    ctx.setTransform(1, 0, 0, 1, bx, cy * L.p + by);
    for (const pc of L.pieces) drawP(ctx, pc);
  };

  // far kites (on twos, each in its own wind)
  for (const k of Wd.farKites) {
    const yy = k.y + cy * 0.45;
    if (yy < -80 || yy > H + 80) continue;
    const x = k.x + 7 * noise1(fq / 26, k.seed) + 3 * noise1(fq / 9, k.seed + 1);
    const y = yy + 5 * noise1(fq / 31, k.seed + 2);
    drawKite(ctx, x, y, k.h, 0.2 * noise1(fq / 17, k.seed + 3), k.design, k.seed, 2.2);
  }

  // far skyline
  layer(Wd.far, 2);

  // what everyone watches: the sky, then the falling blue kite
  const watch = (): [number, number] => {
    if (f < SNAP) return [560, 300];
    const b = blueFree(f);
    return [b.x, b.y];
  };
  const poses = { L: kitePose("L", f), B: kitePose("B", f), R: kitePose("R", f) };
  const bridle = (k: { x: number; y: number; rot: number; size: number }): Pt => {
    const s = k.size / 100;
    return [k.x - Math.sin(k.rot) * 8 * s, k.y + Math.cos(k.rot) * 8 * s];
  };
  const fl = flyers();
  const target = (fig: Fig): [number, number] => {
    if (!fig.flyer) return watch();
    if (fig.flyer === "B" && f >= SNAP) return watch();
    const k = poses[fig.flyer];
    return [k.x, k.y];
  };
  const hand = (id: "B" | "R" | "L") => handOf(fl[id].fig, cy * fl[id].p, [poses[id].x, poses[id].y]).hand;

  // the neighbours' terraces: two lines, then people (the parapet hides their feet)
  for (const id of ["L", "R"] as const) thread(ctx, line(hand(id), bridle(poses[id]), f, LAUNCH[id], id === "L" ? 5 : 7), 1.6, 0.6);
  for (const fig of Wd.midFigs) drawFigure(ctx, fig, f, cy * Wd.mid.p, target(fig));
  layer(Wd.mid, 3);

  // the blue line, from our own terrace
  if (f < SNAP) {
    thread(ctx, line(hand("B"), bridle(poses.B), f, LAUNCH.B, 3), 1.8, 0.64);
  } else {
    // after the cut: what is left of the line falls away from the flyer's hand, slackening
    const t = (twos(f) - TL.insert[1] + 6) / 30;
    if (t < 0.8) {
      const a = hand("B");
      const end: Pt = [a[0] + 260 - 120 * t, a[1] - 1300 + 0.5 * 5200 * t * t];
      const pts: Pt[] = [];
      for (let i = 0; i <= 40; i++) {
        const u = i / 40;
        pts.push([lerp(a[0], end[0], u) + noise1(u * 5 + fq * 0.2, 9) * 8 * t, lerp(a[1], end[1], u) + Math.sin(Math.PI * u) * (60 + 500 * t)]);
      }
      thread(ctx, pts, 1.8, 0.64);
    }
  }
  for (const fig of Wd.foreFigs) drawFigure(ctx, fig, f, cy * Wd.fore.p, target(fig));
  layer(Wd.fore, 5);

  // the other two kites
  for (const id of ["L", "R"] as const) {
    const k = poses[id];
    if (k.y < -200) continue;
    drawKite(ctx, k.x, k.y, k.size, k.rot, DES[id], { L: 37, R: 23 }[id], 9);
  }

  // headline
  drawHeadline(ctx, f);

  // the mark, laid into the sky
  if (f >= TL.strokes.P[0]) drawMark(ctx, f);

  // the blue kite: on its line, then free, then the E's dot
  if (f < SNAP) {
    const k = poses.B;
    drawKite(ctx, k.x, k.y, k.size, k.rot, DES.B, 11, 9);
  } else {
    const b = blueFree(f);
    if (b.morph < 0.3) {
      // the cut thread trails from the bridle, shortening as the kite drifts away
      const s = b.size / 150;
      const L0 = (snapLen() + 40) * s * (1 - b.morph / 0.3);
      const pts: Pt[] = [];
      const bx = b.x - Math.sin(b.rot) * 8 * (b.size / 100), by = b.y + Math.cos(b.rot) * 8 * (b.size / 100);
      for (let i = 0; i <= 30; i++) {
        const u = i / 30;
        const sw = noise1(u * 3 - fq * 0.12, 41) * 30 * u * s - b.vx * 0.05 * u * u;
        pts.push([bx + sw, by + u * L0]);
      }
      thread(ctx, pts, 1.5, 0.55);
    }
    drawKite(ctx, b.x, b.y, b.size, b.rot, DES.B, 11, b.elev, b.lift, b.morph, DOT.E.r);
  }

  // end-card type
  drawEndType(ctx, f);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}

// ------------------------------------------------------------------ the insert: the pench, close up

/** a twisted thread (manja) at close range: a dark core with a lighter twist that slides when the line is pulled */
function manja(ctx: CanvasRenderingContext2D, pts: Pt[], slide: number, w = 6) {
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  const path = new Path2D();
  path.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) path.lineTo(pts[i][0], pts[i][1]);
  // a soft contact shadow on the sky card
  ctx.strokeStyle = "rgba(26,16,51,0.14)";
  ctx.lineWidth = w + 2;
  ctx.translate(5, 9);
  ctx.stroke(path);
  ctx.translate(-5, -9);
  ctx.strokeStyle = INK.ink;
  ctx.lineWidth = w;
  ctx.stroke(path);
  ctx.strokeStyle = "rgba(244,241,235,0.42)";
  ctx.lineWidth = w * 0.32;
  ctx.setLineDash([w * 0.9, w * 1.6]);
  ctx.lineDashOffset = -slide;
  ctx.stroke(path);
  ctx.restore();
}

/** short fibres sticking out of a frayed point */
function fray(ctx: CanvasRenderingContext2D, x: number, y: number, n: number, len: number, seed: number) {
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.strokeStyle = "rgba(26,16,51,0.75)";
  ctx.lineWidth = 1.3;
  ctx.lineCap = "round";
  for (let i = 0; i < n; i++) {
    const a = hash(i, seed) * Math.PI * 2, l = len * (0.4 + 0.6 * hash(i, seed + 1));
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.quadraticCurveTo(x + Math.cos(a + 0.5) * l * 0.5, y + Math.sin(a + 0.5) * l * 0.5, x + Math.cos(a) * l, y + Math.sin(a) * l);
    ctx.stroke();
  }
  ctx.restore();
}

function drawInsert(ctx: CanvasRenderingContext2D, f: number) {
  const fq = twos(f);
  const [i0] = TL.insert;
  const snap = SNAP;
  // a slow push in on ones, a jolt at the snap
  const z = 1 + 0.05 * ((f - i0) / (TL.insert[1] - i0));
  const jolt = f >= snap && f < snap + 4 ? [8, -5, 3, 0][f - snap] : 0;
  ctx.fillStyle = INK.warm;
  ctx.fillRect(0, 0, W, H);
  {
    const pat = grainPattern(ctx);
    pat.setTransform(new DOMMatrix().translate(-300, -500).scale(1.6));
    ctx.fillStyle = pat;
    ctx.fillRect(0, 0, W, H);
  }
  const Z = (p: Pt): Pt => [W / 2 + (p[0] - W / 2) * z, H / 2 + (p[1] - H / 2) * z + jolt];
  // the rival pulls on every saw: its top end swings and the twist slides along
  let pull = 0, swing = 0;
  for (const s of TL.pench.saw) {
    const k = fq - s;
    if (k >= 0) pull += 150 * Math.min(1, k / 4) * (k < 6 ? 1 : 1);
    if (k >= 0 && k < 8) swing += [1, 0.8, 0.4, 0.15][Math.floor(k / 2)] * (s === TL.pench.saw[1] ? -1 : 1);
  }
  // the two kites, cropped into the top corners
  const kB: Pt = Z([880, 70 + swing * 6]), kR: Pt = Z([200 + swing * 40, 150]);
  const rotR = 0.32 + swing * 0.05;
  const rotB = -0.28 - swing * 0.04 + (f >= snap ? -0.25 * (1 - Math.exp(-(f - snap) / 4)) : 0);
  const sB = 5.2 * z, sR = 4.7 * z;
  const brB: Pt = [kB[0] - Math.sin(rotB) * 8 * sB, kB[1] + Math.cos(rotB) * 8 * sB], brR: Pt = [kR[0] - Math.sin(rotR) * 8 * sR, kR[1] + Math.cos(rotR) * 8 * sR];
  const botB: Pt = Z([170, 2060]), botR: Pt = Z([960, 2060]);
  // contact point = intersection of the two straight lines
  const inter = (a0: Pt, a1: Pt, b0: Pt, b1: Pt): Pt => {
    const d1x = a1[0] - a0[0], d1y = a1[1] - a0[1], d2x = b1[0] - b0[0], d2y = b1[1] - b0[1];
    const t = ((b0[0] - a0[0]) * d2y - (b0[1] - a0[1]) * d2x) / (d1x * d2y - d1y * d2x);
    return [a0[0] + d1x * t, a0[1] + d1y * t];
  };
  const C = inter(botB, brB, botR, brR);
  // the lines press into each other: a small kink at the contact
  const press = f < snap ? 5 + 3 * Math.abs(swing) : 0;
  const kinkB: Pt = [C[0] + press, C[1] + press * 0.3], kinkR: Pt = [C[0] - press, C[1] - press * 0.3];
  drawKite(ctx, kR[0], kR[1], 470 * z, rotR, DES.R, 23, 12);
  drawKite(ctx, kB[0], kB[1], 520 * z, rotB, DES.B, 11, 12);
  if (f < snap) {
    manja(ctx, [botR, kinkR, brR], pull * 1.0);
    manja(ctx, [botB, kinkB, brB], 0);
    // fibres fraying where they rub, more with every saw
    const n = TL.pench.saw.filter((s) => fq >= s).length;
    if (n) fray(ctx, C[0], C[1], 3 * n, 8 + 5 * n, 70 + fq);
  } else {
    manja(ctx, [botR, C, brR], pull);
    // the blue line parts at the contact: the top recoils up toward its kite, the bottom drops away
    const t = (f - snap) / 30;
    const up = 1 - Math.exp(-t * 14);
    const topEnd: Pt = [lerp(C[0], brB[0], 0.22 * up) + Math.sin(t * 30) * 30 * (1 - up * 0.6), lerp(C[1], brB[1], 0.22 * up)];
    const botEnd: Pt = [lerp(C[0], botB[0], 0.12 * up) - 40 * up, C[1] + 0.5 * 4000 * t * t + 30 * up];
    const curl = (a: Pt, b: Pt, amt: number): Pt[] => {
      const pts: Pt[] = [];
      for (let i = 0; i <= 24; i++) {
        const u = i / 24;
        pts.push([lerp(a[0], b[0], u) + Math.sin(u * Math.PI * 0.5) ** 6 * amt, lerp(a[1], b[1], u)]);
      }
      return pts;
    };
    manja(ctx, curl(brB, topEnd, 40 * up), 0);
    manja(ctx, curl(botB, botEnd, -60 * up), 0);
    fray(ctx, topEnd[0], topEnd[1], 7, 16, 91);
    fray(ctx, botEnd[0], botEnd[1], 7, 16, 92);
  }
}

// ------------------------------------------------------------------ figures

function drawFigure(ctx: CanvasRenderingContext2D, fig: Fig, f: number, dy: number, target: [number, number]) {
  const s = fig.s;
  const fq = twos(f);
  // look up: heads bowed at the start, then pop up (staggered), and lean back a touch toward what they watch
  const [l0, l1] = TL.lookUp;
  const land = twos(l0 + (fig.flyer ? 0 : Math.round((fig.order / 8) * (l1 - l0))));
  let up = fq < land - 2 ? 0 : fq < land ? 0.6 : fq === land ? 1.15 : 1;
  if (fig.flyer) up = 1;
  const E = TL.dots.E;
  const cheering = !!fig.cheer && fq >= E + 2;
  // the child hops when the kite lands
  const hopY = fig.cheer === 2 && fq >= E + 2 && fq < E + 10 ? [-18 * s, -12 * s, -4 * s, 0][(fq - E - 2) / 2] : 0;
  const foot = fig.foot + dy + hopY;
  const lean = (fig.flyer ? -0.05 : -0.08) * up * Math.sign(target[0] - fig.x || fig.lean) * -1;
  const bodyTop = foot - 96 * s;
  const headR = 16 * s;
  const ox = fig.x;
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.translate(ox, foot);
  ctx.rotate(lean * 0.5);
  ctx.translate(-ox, -foot);
  // breathing on the beat (a held one-step bob)
  const bob = (fq % 36 === 0 && fq > 40 && hash(fig.seed, fq) < 0.4) ? -2 : 0;
  const body = cut(capsule(ox, bodyTop + 18 * s + bob, ox, foot + 30, 36 * s), { amp: 0.4, seed: fig.seed, step: 4 });
  // head: bowed (lower, forward) -> up (higher, tipped back)
  const dir = Math.sign(target[0] - ox) || fig.lean;
  const hx = ox + lerp(4 * dir, -2 * dir, up) * s;
  const hy = bodyTop - headR - 3 * s + lerp(7, -5, up) * s + bob;
  const head = cutCircle(hx, hy, headR, fig.seed + 1, 0.4);
  // arms: a flyer's arm reaches to the line; a pointer raises an arm after looking up
  let arm: Pt[] | null = null;
  if (cheering) {
    // both arms up, a held wave
    for (const side of [-1, 1]) {
      const sh: Pt = [ox + 9 * s * side, foot - 82 * s];
      const a = -Math.PI / 2 + side * (0.5 + 0.08 * noise1(fq / 8, fig.seed + side)) + (fq === E + 2 ? side * 0.4 : 0);
      const L = 58 * s;
      drawPiece(ctx, pathOf([cut(capsule(sh[0], sh[1], sh[0] + Math.cos(a) * L, sh[1] + Math.sin(a) * L, 10.5 * s), { amp: 0.3, seed: fig.seed + 5 + side, step: 4 })]), { fill: fig.body, rim: RIM[fig.body], elev: 2.4, scale: 1, seed: fig.seed + 5 });
    }
  } else if (fig.flyer && !(fig.flyer === "B" && f >= SNAP + 12)) {
    const sh: Pt = [ox + 6 * s * Math.sign(target[0] - ox || 1), foot - 84 * s];
    let ang = Math.atan2(target[1] - sh[1], target[0] - sh[0]);
    const upA = Math.max(0.45, Math.min(Math.PI - 0.45, -ang));
    ang = -upA;
    const L = 52 * s;
    arm = capsule(sh[0], sh[1], sh[0] + Math.cos(ang) * L, sh[1] + Math.sin(ang) * L, 11 * s);
  } else if (fig.point && fq >= land + 12) {
    const sh: Pt = [ox + 8 * s * dir, foot - 80 * s];
    const a = -Math.PI / 2 + dir * 0.42 + 0.06 * noise1(fq / 10, fig.seed);
    const L = 56 * s;
    arm = capsule(sh[0], sh[1], sh[0] + Math.cos(a) * L, sh[1] + Math.sin(a) * L, 10 * s);
  } else if (fig.flyer === "B") {
    // the line has gone: the flyer's hand comes down to the hip... then points at the falling kite
    const sh: Pt = [ox + 8 * s * dir, foot - 80 * s];
    const a = -Math.PI / 2 + dir * 0.5;
    const L = 56 * s;
    arm = capsule(sh[0], sh[1], sh[0] + Math.cos(a) * L, sh[1] + Math.sin(a) * L, 10 * s);
  }
  if (arm) drawPiece(ctx, pathOf([cut(arm, { amp: 0.3, seed: fig.seed + 2, step: 4 })]), { fill: fig.body, rim: RIM[fig.body], elev: 2.4, scale: 1, seed: fig.seed + 2 });
  drawPiece(ctx, pathOf([body]), { fill: fig.body, rim: RIM[fig.body], elev: 3, lift: fq === land - 2 ? 0.5 : 0, scale: 1, seed: fig.seed });
  drawPiece(ctx, pathOf([head]), { fill: fig.head, rim: RIM[fig.head], elev: 3, lift: fq === land ? 0.4 : 0, scale: 1, seed: fig.seed + 1 });
  ctx.restore();
}

// ------------------------------------------------------------------ the cut and the fall

let SNAP_CACHE: { pt: Pt; len: number; start: { x: number; y: number; rot: number; size: number } } | null = null;
function snapInfo() {
  if (SNAP_CACHE) return SNAP_CACHE;
  const f = SNAP;
  const pB = kitePose("B", f), pR = kitePose("R", f);
  const hB = flyerHand("B", f, [pB.x, pB.y]), hR = flyerHand("R", f, [pR.x, pR.y]);
  // intersection of the two lines, hand -> kite
  const a0 = hB, a1: Pt = [pB.x, pB.y], b0 = hR, b1: Pt = [pR.x, pR.y];
  const d1x = a1[0] - a0[0], d1y = a1[1] - a0[1], d2x = b1[0] - b0[0], d2y = b1[1] - b0[1];
  const den = d1x * d2y - d1y * d2x;
  let t = 0.75;
  if (Math.abs(den) > 1e-6) t = ((b0[0] - a0[0]) * d2y - (b0[1] - a0[1]) * d2x) / den;
  t = Math.max(0.3, Math.min(0.97, t));
  const pt: Pt = [a0[0] + d1x * t, a0[1] + d1y * t];
  SNAP_CACHE = { pt, len: Math.hypot(pt[0] - pB.x, pt[1] - pB.y), start: pB };
  return SNAP_CACHE;
}
const snapLen = () => Math.min(360, snapInfo().len);

/** the free blue kite: a falling leaf from the cut to the E's dot */
function blueFree(f: number) {
  const S = snapInfo().start;
  const f0 = SNAP, f1 = TL.dots.E;
  const fq = twos(f);
  const t = clamp01((fq - f0) / (f1 - f0));
  // the base path, slow then settling onto the dot
  const ease = inOutSine(t);
  let x = lerp(S.x, DOT.E.x, ease);
  let y = lerp(S.y, DOT.E.y, Math.pow(t, 1.3));
  // pendulum swings that die away (a leaf, or a cut patang, side-slipping)
  const ph = 2 * Math.PI * 2.4 * t;
  const A = 230 * Math.pow(1 - t, 1.4);
  x += A * Math.sin(ph);
  y -= 34 * Math.pow(1 - t, 1.2) * Math.abs(Math.sin(ph)); // it rises a little at each end of a swing
  const vx = A * Math.cos(ph) * 2 * Math.PI * 2.4 / ((f1 - f0) / 30);
  let rot = 0.55 * Math.cos(ph) * Math.pow(1 - t, 0.8) + S.rot * (1 - clamp01(t * 4));
  // it drifts away from us as it falls: the kite shrinks to the size of the dot
  const size = lerp(SIZE.B, (DOT.E.r * 2 * 100) / 100, Math.pow(t, 1.8));
  // the last steps: it folds into the dot
  const morph = clamp01((fq - (f1 - 12)) / 12);
  rot *= 1 - morph;
  let lift = 1 - clamp01((fq - (f1 - 6)) / 6);
  let elev = lerp(9, 2.2, Math.pow(t, 1.5));
  // after landing: one tiny paper bounce, then rest
  if (f >= f1) {
    const p = drop((fq - f1) / 30, { H: 1, h1: 10, e: 0.3, squash: 0, fadeIn: false });
    x = DOT.E.x;
    y = DOT.E.y + p.y * LK;
    rot = 0;
    lift = 0;
    elev = 2.2;
  }
  return { x, y, rot, size: f >= f1 ? DOT.E.r * 2 : size, morph: f >= f1 ? 1 : morph, lift, elev, vx };
}

// ------------------------------------------------------------------ the mark and the end card

function drawMark(ctx: CanvasRenderingContext2D, f: number) {
  const fq = twos(f);
  const pose = restPose();
  for (const [id, [a, b]] of Object.entries(TL.strokes) as Array<[keyof typeof TL.strokes, number[]]>) {
    pose.strokes[id] = [0, inOutSine(clamp01((fq - a) / (b - a)))];
  }
  for (const id of ["P", "h", "E"] as const) pose.dots[id].o = 0;
  const wu = clamp01((fq - TL.word) / 12);
  pose.word = { y: 46 * (1 - outCubic(wu)), o: wu > 0 ? 1 : 0 };
  const pad = 40;
  const layout = wu > 0 ? "primary" : "mark";
  const hU = layout === "primary" ? 250.55 : 159.84;
  const Wc = Math.ceil(438.99 * LK + pad * 2), Hc = Math.ceil(hU * LK + pad * 2);
  const { c, g } = scratchCanvas("w03-mark", Wc, Hc);
  drawCanvas(g, { layout, scale: LK, x: pad, y: pad, pose, color: INK.violet, dotColor: INK.blue, wordClip: true });
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  layStamp(ctx, c, LOGO.x - pad, LOGO.y - pad, { elev: 2.4, seed: 77, grain: 0.75 });
  ctx.restore();
  // P and h: blue paper discs dropped from above the frame, on the beats
  for (const id of ["P", "h"] as const) {
    const land = TL.dots[id];
    const t = (fq - land) / 30;
    const Hd = (DOT[id].y + 120) / LK;
    const p = drop(t, { H: Hd, h1: 16, e: 0.3, squash: 0, fadeIn: false });
    if (t < -Math.sqrt((2 * Hd) / 4200)) continue;
    const r = DOT[id].r;
    ctx.setTransform(r, 0, 0, r, DOT[id].x, DOT[id].y + p.y * LK);
    const pts = cutCircle(0, 0, 1, 900 + id.charCodeAt(0), 0.02);
    drawPiece(ctx, pathOf([pts]), { fill: INK.blue, rim: RIM[INK.blue], elev: 2.2 + clamp01(-p.y / 40) * 6, lift: clamp01(-p.y / 40), scale: 1, seed: 33 });
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}

function drawEndType(ctx: CanvasRenderingContext2D, f: number) {
  // greeting: a label in caps, wide tracking, above the mark's clear space
  const gIn = wordIn(f, TL.greet);
  if (gIn) stampText(ctx, "greet", "HAPPY SANKRANTI, HYDERABAD", 30, LOGO.x + 1, GREET_BASE, { ...gIn, tracking: 0.2, elev: 1.6, color: INK.violet });
  const tagX = LOGO.x + 0.75 * LK;
  const lines: string[][] = [["We", "compose"], ["experiences."]];
  let i = 0;
  lines.forEach((ln, li) => {
    let x = tagX;
    for (const w of ln) {
      const st = wordIn(f, TL.tag[Math.min(i, TL.tag.length - 1)]);
      i++;
      if (st) stampText(ctx, "tag-" + w, w, 76, x, TAG_BASE + li * 88, { ...st, tracking: -0.02, elev: 2.6 });
      x += measureWord(w + " ", 76, -0.02);
    }
  });
  if (twos(f) >= TL.url) stampText(ctx, "url", "PURPLEHATEVENTS.IN", 30, tagX, URL_BASE, { flat: true, tracking: 0.2, color: INK.violet });
}
