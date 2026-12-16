/**
 * "We compose experiences." in layered cardstock. One Canvas 2D renderer, two layouts (9:16 and a 16:9 recomposition).
 *
 * Story: an empty hall is built card by card on held frames (walls, screen, stage, flown truss, seat rows), the people
 * (paper dots) pop up row by row, a torn sheet wipes to showtime (a closer camera, vellum light), the stage screen
 * receives the PhE mark (cut strips laid on, dots dropped; the one blue person hops up to become the E's dot), the
 * camera pushes into the screen until its white sheet is the end card.
 *
 * Camera: every layer has a depth exponent e; world p maps to screen (p - F) * z^e + A. e = 1 is the screen plane.
 */
import TL from "./timeline.json";
import { GEOMETRY, drawCanvas, drop, hop, restPose } from "../../../phe/brand/phe-logo.js";
import { cut, cutCircle, drawPiece, grainPattern, hash, layStamp, noise1, pathOf, rectPoly, scratchCanvas, strHash, type Pt } from "./paper";

// ------------------------------------------------------------------ palette (brand inks as paper stocks)

export const INK = {
  warm: "#F4F1EB",
  white: "#FFFFFF",
  sand: "#E8E2D7",
  violet: "#2A0D6E",
  v400: "#6E57B8",
  v200: "#C9BFEB",
  v100: "#E7E2F7",
  blue: "#2563EB",
  ink: "#1A1033",
} as const;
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

// ------------------------------------------------------------------ layout specs

interface RowSpec { y: number; tabW: number; tabH: number; bottom: number; color: string; headR: number; e: number; heads: string[] }
export interface Spec {
  name: "9x16" | "16x9";
  W: number;
  H: number;
  cornice: { x: number; y: number; w: number; h: number };
  wall: { x: number; y: number; w: number; h: number };
  slits: number[];
  slitY: [number, number];
  screen: { cx: number; y: number; w: number; h: number; border: number };
  truss: { x0: number; x1: number; y: number; h: number; towerW: number };
  cans: number[];
  beams: Array<{ can: number; to: [number, number] }>;
  stage: { x0: number; x1: number; lip: number; lipH: number; faceH: number };
  rows: RowSpec[];
  rowX: [number, number];
  fore: number | null;
  hero: { row: number; x: number };
  /** "Places" / "+ people" label */
  label: { x: number; baseline: number; size: number; lineGap: number | null };
  /** showtime: zoom and where the mark centre sits on screen */
  show: { z: number; mark: [number, number] };
  /** end card: primary lockup width + top-left, tagline, url */
  end: { width: number; left: number; top: number; tagX: number; tagBaselines: number[]; tagSize: number; tagLines: string[][]; urlX: number; urlBaseline: number };
  /** where the mark sits on the screen sheet, as a fraction of the opening's height */
  markOnScreenY: number;
}

const V = INK;
export const SPEC_9x16: Spec = {
  name: "9x16",
  W: 1080,
  H: 1920,
  cornice: { x: 34, y: 356, w: 1012, h: 30 },
  wall: { x: 48, y: 370, w: 984, h: 900 },
  slits: [100, 136, 930, 966],
  slitY: [540, 930],
  screen: { cx: 540, y: 470, w: 604, h: 404, border: 16 },
  truss: { x0: 104, x1: 976, y: 406, h: 38, towerW: 40 },
  cans: [232, 362, 718, 848],
  beams: [{ can: 0, to: [300, 470] }, { can: 3, to: [610, 780] }],
  stage: { x0: 124, x1: 956, lip: 958, lipH: 20, faceH: 74 },
  rows: [
    { y: 1134, tabW: 70, tabH: 40, bottom: 1262, color: V.v100, headR: 25, e: 1.15, heads: [V.v400, V.violet, V.ink] },
    { y: 1262, tabW: 82, tabH: 46, bottom: 1402, color: V.v200, headR: 30, e: 1.35, heads: [V.violet, V.v400, V.ink] },
    { y: 1400, tabW: 96, tabH: 54, bottom: 1566, color: V.v400, headR: 35, e: 1.6, heads: [V.violet, V.ink] },
    { y: 1556, tabW: 112, tabH: 62, bottom: 1770, color: V.violet, headR: 41, e: 1.9, heads: [V.ink, V.violet] },
  ],
  rowX: [40, 1040],
  fore: 1742,
  hero: { row: 1, x: 640 },
  label: { x: 90, baseline: 304, size: 104, lineGap: null },
  show: { z: 1.2, mark: [540, 548] },
  end: { width: 600, left: 90, top: 560, tagX: 91, tagBaselines: [1136, 1248], tagSize: 104, tagLines: [["We", "compose"], ["experiences."]], urlX: 91, urlBaseline: 1444 },
  markOnScreenY: 0.42,
};

export const SPEC_16x9: Spec = {
  name: "16x9",
  W: 1920,
  H: 1080,
  cornice: { x: 690, y: 104, w: 1182, h: 26 },
  wall: { x: 702, y: 116, w: 1158, h: 690 },
  slits: [790, 818, 1742, 1770],
  slitY: [250, 560],
  screen: { cx: 1281, y: 196, w: 604, h: 352, border: 14 },
  truss: { x0: 742, x1: 1820, y: 146, h: 32, towerW: 34 },
  cans: [880, 990, 1572, 1682],
  beams: [{ can: 0, to: [1010, 1130] }, { can: 3, to: [1432, 1552] }],
  stage: { x0: 760, x1: 1802, lip: 624, lipH: 18, faceH: 70 },
  rows: [
    { y: 762, tabW: 58, tabH: 34, bottom: 858, color: V.v100, headR: 21, e: 1.15, heads: [V.v400, V.violet, V.ink] },
    { y: 848, tabW: 66, tabH: 38, bottom: 950, color: V.v200, headR: 24, e: 1.35, heads: [V.violet, V.v400, V.ink] },
    { y: 942, tabW: 76, tabH: 44, bottom: 1060, color: V.v400, headR: 28, e: 1.6, heads: [V.violet, V.ink] },
    { y: 1046, tabW: 88, tabH: 50, bottom: 1200, color: V.violet, headR: 32, e: 1.9, heads: [V.ink, V.violet] },
  ],
  rowX: [694, 1868],
  fore: null,
  hero: { row: 1, x: 1360 },
  label: { x: 120, baseline: 470, size: 112, lineGap: 124 },
  show: { z: 1.3, mark: [960, 300] },
  end: { width: 520, left: 300, top: 392, tagX: 980, tagBaselines: [469, 581], tagSize: 104, tagLines: [["We", "compose"], ["experiences."]], urlX: 982, urlBaseline: 689 },
  markOnScreenY: 0.45,
};

// ------------------------------------------------------------------ build the cards (once per spec)

interface Card {
  id: string;
  path: Path2D;
  fill: string;
  elev: number;
  e: number;
  rule?: CanvasFillRule;
  seed: number;
  /** pivot (world) */
  cx: number;
  cy: number;
  alpha?: number;
  grain?: number;
}
interface Head extends Card { row: number; order: number; r: number; x: number; y: number; hero: boolean }
interface Scene {
  spec: Spec;
  cornice: Card;
  wall: Card;
  screenSheet: Card;
  screenFrame: Card;
  truss: Card;
  cans: Card[];
  beams: Card[];
  stage: Card[];
  rows: Card[];
  heads: Head[];
  fore: Card | null;
  wipe: Card;
  /** screen opening (world) */
  opening: { x: number; y: number; w: number; h: number };
  /** mark centre (world) and its world scale (px per logo unit at z = 1) */
  markW: [number, number];
  k0: number;
  em: number;
  zEnd: number;
  endMark: [number, number];
  endK: number;
  /** the planner's pencil drawing on the board, under where every card will land */
  plan: Array<{ pts: Pt[]; e: number; delay: number; w: number }>;
}

const card = (id: string, polys: Pt[][], fill: string, elev: number, e: number, extra: Partial<Card> = {}): Card => {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const p of polys[0]) {
    x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]);
  }
  return { id, path: pathOf(polys), fill, elev, e, seed: strHash(id) % 997, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, ...extra };
};

/** a strip with rounded seat backs along its top edge */
function seatStrip(row: RowSpec, x0: number, x1: number, seed: number): { poly: Pt[]; seats: number[] } {
  const n = Math.floor((x1 - x0) / row.tabW);
  const off = x0 + ((x1 - x0) - n * row.tabW) / 2;
  const base = row.y + row.tabH * 0.62;
  const tw = row.tabW - Math.max(6, row.tabW * 0.1);
  const rr = tw * 0.38;
  const pts: Pt[] = [[x0, row.bottom], [x0, base]];
  const seats: number[] = [];
  for (let j = 0; j < n; j++) {
    const cx = off + (j + 0.5) * row.tabW;
    seats.push(cx);
    const l = cx - tw / 2, r = cx + tw / 2;
    pts.push([l, base]);
    pts.push([l, row.y + rr]);
    for (let a = 1; a < 8; a++) {
      const t = Math.PI + (a / 8) * (Math.PI / 2);
      pts.push([l + rr + Math.cos(t) * rr, row.y + rr + Math.sin(t) * rr]);
    }
    pts.push([l + rr, row.y]);
    pts.push([r - rr, row.y]);
    for (let a = 1; a < 8; a++) {
      const t = -Math.PI / 2 + (a / 8) * (Math.PI / 2);
      pts.push([r - rr + Math.cos(t) * rr, row.y + rr + Math.sin(t) * rr]);
    }
    pts.push([r, row.y + rr]);
    pts.push([r, base]);
  }
  pts.push([x1, base], [x1, row.bottom]);
  return { poly: cut(pts, { seed, amp: 1.0, step: 5 }), seats };
}

/** a truss: a strip with alternating triangle windows (a Warren girder cut from one card) */
function trussPolys(x0: number, x1: number, y: number, h: number, seed: number, vertical = false): Pt[][] {
  const out: Pt[][] = [];
  const L = vertical ? h : x1 - x0;
  const T = vertical ? x1 - x0 : h; // thickness
  const m = Math.max(4, T * 0.17);
  const cell = T * 1.05;
  const n = Math.max(2, Math.round((L - 2 * m) / cell));
  const c = (L - 2 * m) / n;
  const P = (u: number, v: number): Pt => (vertical ? [x0 + v, y + u] : [x0 + u, y + v]);
  out.push(cut([P(0, 0), P(L, 0), P(L, T), P(0, T)].map((p) => p as Pt), { seed, amp: 0.8 }));
  const g = Math.max(3, T * 0.12); // web thickness
  for (let i = 0; i < n * 2; i++) {
    const a = m + (i / 2) * c, b = a + c / 2;
    const up = i % 2 === 0;
    const tri: Pt[] = up
      ? [P(a + g * 1.2, T - m), P(b, m + g * 0.4), P(b + (b - a) - g * 1.2, T - m)]
      : [P(a + g * 1.2, m), P(b + (b - a) - g * 1.2, m), P(b, T - m - g * 0.4)];
    // reverse winding not needed with evenodd
    if (b + (b - a) > L - m + 1) continue;
    out.push(cut(tri, { seed: seed + i * 13, amp: 0.5, step: 4 }));
  }
  return out;
}

/** a pencil circle: slightly open, the stroke overlapping where it started */
function circlePolyPts(cx: number, cy: number, r: number, seed: number): Pt[] {
  const pts: Pt[] = [];
  const a0 = hash(seed, 1) * Math.PI * 2;
  for (let i = 0; i <= 26; i++) {
    const a = a0 + (i / 24) * Math.PI * 2;
    const rr = r * (1 + noise1(i / 5, seed) * 0.05);
    pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]);
  }
  return pts;
}

const scenes: Record<string, Scene> = {};
export function sceneFor(spec: Spec): Scene {
  if (scenes[spec.name]) return scenes[spec.name];
  const S = spec;
  const cornice = card("cornice", [cut(rectPoly(S.cornice.x, S.cornice.y, S.cornice.w, S.cornice.h), { seed: 3 })], INK.v200, 3, 0.92);
  const wallPolys: Pt[][] = [cut(rectPoly(S.wall.x, S.wall.y, S.wall.w, S.wall.h), { seed: 5, amp: 1.6 })];
  S.slits.forEach((x, i) => wallPolys.push(cut(rectPoly(x - 7, S.slitY[0], 14, S.slitY[1] - S.slitY[0]), { seed: 40 + i, amp: 0.7, step: 4 })));
  const wall = card("wall", wallPolys, INK.sand, 4, 0.92, { rule: "evenodd" });

  const sc = S.screen;
  const sx0 = sc.cx - sc.w / 2;
  const opening = { x: sx0 + sc.border, y: sc.y + sc.border, w: sc.w - 2 * sc.border, h: sc.h - 2 * sc.border };
  const screenSheet = card("screen-sheet", [cut(rectPoly(opening.x - 6, opening.y - 6, opening.w + 12, opening.h + 12), { seed: 8 })], INK.white, 2, 1.0);
  const screenFrame = card(
    "screen-frame",
    [cut(rectPoly(sx0, sc.y, sc.w, sc.h), { seed: 9, amp: 1.2 }), cut(rectPoly(opening.x, opening.y, opening.w, opening.h), { seed: 10, amp: 0.9 })],
    INK.violet,
    5,
    1.03,
    { rule: "evenodd" },
  );

  const tr = S.truss;
  const tPolys = [
    ...trussPolys(tr.x0, tr.x1, tr.y, tr.h, 21),
    ...trussPolys(tr.x0, tr.x0 + tr.towerW, tr.y + tr.h - 2, S.stage.lip - (tr.y + tr.h) + 2, 22, true),
    ...trussPolys(tr.x1 - tr.towerW, tr.x1, tr.y + tr.h - 2, S.stage.lip - (tr.y + tr.h) + 2, 23, true),
  ];
  // one card: outline polys are separate subpaths; union by nonzero would fill windows, so draw as three cards
  const trussAll = card("truss", tPolys, INK.violet, 9, 1.06, { rule: "evenodd" });

  const canH = tr.h * 1.15, canW = tr.h * 0.95;
  const cans = S.cans.map((x, i) => {
    const y = tr.y + tr.h - 2;
    const poly: Pt[] = [[x - canW * 0.32, y], [x + canW * 0.32, y], [x + canW * 0.5, y + canH], [x - canW * 0.5, y + canH]];
    return card(`can-${i}`, [cut(poly, { seed: 60 + i, amp: 0.5, step: 3 })], INK.ink, 10, 1.06);
  });
  const beams = S.beams.map((b, i) => {
    const x = S.cans[b.can], y = tr.y + tr.h - 2 + canH;
    const poly: Pt[] = [[x - canW * 0.46, y], [x + canW * 0.46, y], [b.to[1], S.stage.lip + 2], [b.to[0], S.stage.lip + 2]];
    return card(`beam-${i}`, [cut(poly, { seed: 70 + i, amp: 1.2, step: 6 })], INK.white, 3, 1.06, { alpha: 0.42, grain: 0.6 });
  });

  const st = S.stage;
  const stage = [
    card("stage-face", [cut(rectPoly(st.x0, st.lip + st.lipH - 2, st.x1 - st.x0, st.faceH), { seed: 31, amp: 1.2 })], INK.violet, 6, 1.04),
    card("stage-lip", [cut(rectPoly(st.x0 - 8, st.lip, st.x1 - st.x0 + 16, st.lipH), { seed: 32, amp: 0.8 })], INK.v400, 7, 1.045),
  ];

  const rows: Card[] = [];
  const heads: Head[] = [];
  S.rows.forEach((row, ri) => {
    const { poly, seats } = seatStrip(row, S.rowX[0], S.rowX[1], 100 + ri);
    rows.push(card(`row-${ri}`, [poly], row.color, 8 + ri * 1.5, row.e));
    // people: a dot in most seats; the order they pop is shuffled but stable
    const order = seats.map((_, j) => j).sort((a, b) => hash(a, 300 + ri) - hash(b, 300 + ri));
    const heroJ = ri === S.hero.row ? seats.reduce((best, x, j) => (Math.abs(x - S.hero.x) < Math.abs(seats[best] - S.hero.x) ? j : best), 0) : -1;
    seats.forEach((x, j) => {
      const hero = j === heroJ;
      if (!hero && hash(j, 400 + ri) < 0.1) return; // an empty seat or two: it's a real room
      const r = row.headR * (0.92 + hash(j, 500 + ri) * 0.16);
      const y = row.y - r * 0.55 + (hash(j, 600 + ri) - 0.5) * row.headR * 0.16;
      const col = hero ? INK.blue : row.heads[Math.floor(hash(j, 700 + ri) * row.heads.length)];
      const h = card(`head-${ri}-${j}`, [cutCircle(x, y, r, 800 + ri * 50 + j, r * 0.035)], col, 5, row.e) as Head;
      Object.assign(h, { row: ri, order: order.indexOf(j), r, x, y, hero });
      heads.push(h);
    });
  });


  // the plan: hand-drafted pencil lines (overshooting corners, as architects draw), seat ticks and head circles
  const plan: Scene["plan"] = [];
  const line = (a: Pt, b: Pt, e: number, delay: number, seed: number, over = 10, w = 1.5) => {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1;
    const ux = dx / L, uy = dy / L;
    const pts: Pt[] = [];
    const n = Math.max(2, Math.round((L + 2 * over) / 12));
    for (let i = 0; i <= n; i++) {
      const s_ = -over + (i / n) * (L + 2 * over);
      const wob = noise1(s_ / 60, seed) * 1.2;
      pts.push([a[0] + ux * s_ - uy * wob, a[1] + uy * s_ + ux * wob]);
    }
    plan.push({ pts, e, delay, w });
  };
  const box = (x: number, y: number, w: number, h: number, e: number, delay: number, seed: number) => {
    line([x, y], [x + w, y], e, delay, seed);
    line([x + w, y], [x + w, y + h], e, delay + 1, seed + 1);
    line([x + w, y + h], [x, y + h], e, delay + 2, seed + 2);
    line([x, y + h], [x, y], e, delay + 3, seed + 3);
  };
  box(S.wall.x, S.wall.y, S.wall.w, S.wall.h, 0.92, -8, 501);
  box(sx0, sc.y, sc.w, sc.h, 1.0, -4, 511);
  box(st.x0, st.lip, st.x1 - st.x0, st.lipH + st.faceH, 1.04, 0, 521);
  line([tr.x0, tr.y], [tr.x1, tr.y], 1.06, 2, 531);
  line([tr.x0, tr.y + tr.h], [tr.x1, tr.y + tr.h], 1.06, 3, 532);
  line([tr.x0, tr.y], [tr.x0, st.lip], 1.06, 4, 533);
  line([tr.x1, tr.y], [tr.x1, st.lip], 1.06, 4, 534);
  S.rows.forEach((row, ri) => {
    line([S.rowX[0], row.y], [S.rowX[1], row.y], row.e, 5 + ri, 540 + ri, 14);
  });
  heads.forEach((h, i) => {
    const pts = circlePolyPts(h.x, h.y, h.r * 0.92, 900 + i);
    plan.push({ pts, e: h.e, delay: 8 + h.row * 1.5 + (h.order % 4) * 0.5, w: 1.2 });
  });

  const fore = S.fore === null ? null : card("fore", [cut([[-20, S.fore], [S.W + 20, S.fore], [S.W + 20, S.H + 20], [-20, S.H + 20]], { seed: 90, amp: 5, wave: 40, fine: 1.4, step: 4 })], INK.warm, 14, 2.1);

  // the wipe: a big warm-white sheet torn on both long edges
  const WW = S.W * 1.5;
  const torn = (x: number, seed: number, dir: number): Pt[] => {
    const pts: Pt[] = [];
    for (let y = -40; y <= S.H + 40; y += 5) pts.push([x + dir * (noise1(y / 90, seed) * 16 + noise1(y / 17, seed + 1) * 6 + noise1(y / 4, seed + 2) * 1.6), y]);
    return pts;
  };
  const wipePoly: Pt[] = [...torn(0, 91, 1), ...torn(WW, 92, -1).reverse()];
  const wipe = card("wipe", [wipePoly], INK.white, 22, 1);

  // mark on the screen: centre in world, and the scale law (the room rushes past; the mark grows less than the screen)
  const markW: [number, number] = [opening.x + opening.w / 2, opening.y + opening.h * S.markOnScreenY];
  const endK = S.end.width / 438.99;
  const endMark: [number, number] = [S.end.left + 219.495 * endK, S.end.top + 79.92 * endK];
  // zoom at which the opening covers the frame around the end mark position
  const need = Math.max(
    endMark[0] / (markW[0] - opening.x),
    (S.W - endMark[0]) / (opening.x + opening.w - markW[0]),
    endMark[1] / (markW[1] - opening.y),
    (S.H - endMark[1]) / (opening.y + opening.h - markW[1]),
  );
  const zEnd = need * 1.05;
  const em = 0.42;
  const k0 = endK / Math.pow(zEnd, em);
  const sc_: Scene = { spec, cornice, wall, screenSheet, screenFrame, truss: trussAll, cans, beams, stage, rows, heads, fore, wipe, opening, markW, k0, em, zEnd, endMark, endK, plan };
  scenes[spec.name] = sc_;
  return sc_;
}

// ------------------------------------------------------------------ timing helpers

const B = TL.build, HD = TL.heads, SH = TL.show, WP = TL.wipe, PU = TL.push, EN = TL.end;
const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const outCubic = (u: number) => 1 - (1 - u) ** 3;
const inOutCubic = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - (-2 * u + 2) ** 3 / 2);
const inOutSine = (u: number) => -(Math.cos(Math.PI * u) - 1) / 2;
/** held frames: stop-motion pieces update on twos */
const twos = (f: number) => Math.floor(f / 2) * 2;

/**
 * A card slid into place by hand: held on twos, eased out, a one-step overshoot, lifted (bigger shadow) while moving.
 * Returns u (0 = start pose, 1 = placed), lift 0..1, and whether it is on the table yet.
 */
function placed(f: number, land: number, dur: number) {
  const fq = twos(f);
  const t0 = land - dur;
  if (fq < t0) return { u: 0, lift: 1, on: false };
  if (fq < land) {
    const p = (fq - t0) / dur;
    return { u: outCubic(p), lift: 1, on: true };
  }
  const after = fq - land;
  const u = after === 0 ? 1.018 : 1;
  const lift = after === 0 ? 0.35 : 0;
  return { u, lift, on: true };
}

/** the camera at frame f */
function camera(sc: Scene, f: number) {
  const S = sc.spec;
  if (f < WP.cover) {
    // the build: a slow creep in on the model (on ones), so the layers part in parallax like a lit diorama
    const u = inOutSine(clamp01(f / WP.cover));
    const z = lerp(0.955, 1.0, u);
    return { F: sc.markW, A: [sc.markW[0] + lerp(-10, 0, u) * (S.W / 1080), sc.markW[1] + lerp(26, 0, u)] as [number, number], z };
  }
  const creep = 1 + 0.025 * clamp01((f - WP.cover) / (PU.start - WP.cover));
  const z0 = S.show.z * creep;
  if (f < PU.start) return { F: sc.markW, A: S.show.mark as [number, number], z: z0 };
  const zFinal = sc.zEnd;
  const u = inOutCubic(clamp01((f - PU.start) / (PU.end - PU.start)));
  const z = z0 * Math.pow(zFinal / z0, u);
  const A: [number, number] = [lerp(S.show.mark[0], sc.endMark[0], u), lerp(S.show.mark[1], sc.endMark[1], u)];
  return { F: sc.markW, A, z };
}
type Cam = ReturnType<typeof camera>;

// ------------------------------------------------------------------ drawing

interface Motion { dx?: number; dy?: number; rot?: number; s?: number; lift?: number }

function put(ctx: CanvasRenderingContext2D, cam: Cam, c: Card, m: Motion = {}, boil = 0, f = 0) {
  const z = Math.pow(cam.z, c.e);
  const step = Math.floor(f / 2);
  const bx = boil ? (hash(step, c.seed) - 0.5) * boil : 0;
  const by = boil ? (hash(step, c.seed + 1) - 0.5) * boil : 0;
  const br = boil ? (hash(step, c.seed + 2) - 0.5) * boil * 0.0016 : 0;
  const s = m.s ?? 1, lift = m.lift ?? 0;
  ctx.setTransform(z, 0, 0, z, cam.A[0] - cam.F[0] * z, cam.A[1] - cam.F[1] * z);
  ctx.translate(c.cx + (m.dx ?? 0) + bx, c.cy + (m.dy ?? 0) + by);
  ctx.rotate((m.rot ?? 0) + br);
  const sl = s * (1 + 0.012 * lift);
  ctx.scale(sl, sl);
  ctx.translate(-c.cx, -c.cy);
  drawPiece(ctx, c.path, { fill: c.fill, rim: c.alpha ? undefined : RIM[c.fill], elev: c.elev * (1 + 2.2 * lift), lift, scale: z * sl, rule: c.rule, seed: c.seed, alpha: c.alpha, grain: c.grain ?? 1 });
}

/** a slide-in by hand from an offset, with a little rotation that settles */
function slide(ctx: CanvasRenderingContext2D, cam: Cam, c: Card, f: number, land: number, dur: number, from: [number, number], rot0: number) {
  const p = placed(f, land, dur);
  if (!p.on) return;
  const k = 1 - p.u;
  put(ctx, cam, c, { dx: from[0] * k, dy: from[1] * k, rot: rot0 * k, lift: p.lift }, 0.5, f);
}

function threads(ctx: CanvasRenderingContext2D, cam: Cam, sc: Scene, dy: number, rot: number) {
  const tr = sc.spec.truss;
  const z = Math.pow(cam.z, 1.06);
  ctx.save();
  ctx.setTransform(z, 0, 0, z, cam.A[0] - cam.F[0] * z, cam.A[1] - cam.F[1] * z);
  ctx.strokeStyle = "rgba(26,16,51,0.55)";
  ctx.lineWidth = 1.4 / Math.sqrt(z);
  const cx = (tr.x0 + tr.x1) / 2;
  for (const x of [tr.x0 + tr.towerW * 2.2, tr.x1 - tr.towerW * 2.2]) {
    const ax = cx + (x - cx) * Math.cos(rot), ay = tr.y + dy + (x - cx) * Math.sin(rot);
    ctx.beginPath();
    ctx.moveTo(ax, ay + 4);
    ctx.lineTo(ax + noise1(x, 3) * 2, -2000);
    ctx.stroke();
  }
  ctx.restore();
}

/** text set flat in DM Sans, then laid as a cut card */
function paperText(ctx: CanvasRenderingContext2D, key: string, text: string, size: number, x: number, baseline: number, o: { color?: string; tracking?: number; elev?: number; lift?: number; dy?: number; rot?: number; weight?: number; grain?: number; flat?: boolean }) {
  const tracking = o.tracking ?? -0.03;
  const pad = Math.ceil(size * 0.4);
  const mctx = scratchCanvas("measure", 4, 4).g;
  mctx.font = `${o.weight ?? 500} ${size}px ${FONT}`;
  (mctx as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = `${tracking * size}px`;
  const w = Math.ceil(mctx.measureText(text).width) + pad * 2;
  const h = Math.ceil(size * 1.3) + pad * 2;
  const { c, g } = scratchCanvas("text-" + key, w, h);
  g.font = mctx.font;
  (g as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = `${tracking * size}px`;
  g.fillStyle = o.color ?? INK.violet;
  g.textBaseline = "alphabetic";
  const by = pad + size * 1.0;
  g.fillText(text, pad, by);
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (o.flat) {
    // printed: ink sits in the paper, no shadow
    const gg = c.getContext("2d")!;
    gg.globalCompositeOperation = "source-atop";
    gg.globalAlpha = o.grain ?? 0.9;
    gg.fillStyle = grainPattern(gg);
    gg.fillRect(0, 0, w, h);
    ctx.drawImage(c, x - pad, baseline - by + (o.dy ?? 0));
  } else {
    layStamp(ctx, c, x - pad, baseline - by + (o.dy ?? 0), { elev: o.elev ?? 3, lift: o.lift ?? 0, seed: strHash(key) % 512, rot: o.rot ?? 0, px: pad + 20, py: by, grain: o.grain ?? 0.7 });
  }
  ctx.restore();
  return w - pad * 2;
}

/** a stamped word: lifted on the two steps before it lands */
function wordPlaced(f: number, land: number) {
  const fq = twos(f);
  if (fq < land - 4) return null;
  if (fq < land) return { dy: fq === land - 4 ? -26 : -8, rot: fq === land - 4 ? -0.035 : -0.01, lift: 1 };
  return { dy: 0, rot: 0, lift: fq === land ? 0.3 : 0 };
}

// ------------------------------------------------------------------ the frame

export function renderFrame(ctx: CanvasRenderingContext2D, spec: Spec, frame: number) {
  const sc = sceneFor(spec);
  const S = spec;
  const f = frame;
  const cam = camera(sc, f);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  ctx.globalCompositeOperation = "source-over";

  // the table: warm board, its grain moves slightly with the camera
  ctx.fillStyle = INK.warm;
  ctx.fillRect(0, 0, S.W, S.H);
  {
    const z = Math.pow(cam.z, 0.8);
    const pat = grainPattern(ctx);
    pat.setTransform(new DOMMatrix().translate(cam.A[0] - cam.F[0] * z, cam.A[1] - cam.F[1] * z).scale(Math.pow(z, 0.2)));
    ctx.fillStyle = pat;
    ctx.fillRect(0, 0, S.W, S.H);
  }

  const showtime = f >= WP.cover;
  const H = S.H;

  // ---- the plan, sketched in pencil on the board (draws on in the first beats; covered as the cards land)
  if (f < WP.cover) {
    ctx.save();
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    for (const L of sc.plan) {
      const u = clamp01((f - L.delay + 24) / 8);
      if (u <= 0) continue;
      const z = Math.pow(cam.z, L.e);
      ctx.setTransform(z, 0, 0, z, cam.A[0] - cam.F[0] * z, cam.A[1] - cam.F[1] * z);
      ctx.strokeStyle = "rgba(26,16,51,0.42)";
      ctx.lineWidth = L.w * 1.25;
      const n = Math.max(2, Math.ceil(L.pts.length * outCubic(u)));
      ctx.beginPath();
      ctx.moveTo(L.pts[0][0], L.pts[0][1]);
      for (let i = 1; i < n; i++) ctx.lineTo(L.pts[i][0], L.pts[i][1]);
      ctx.stroke();
    }
    ctx.restore();
  }

  // ---- walls
  slide(ctx, cam, sc.wall, f, B.wall, 12, [0, H * 0.55], 0.012);
  slide(ctx, cam, sc.cornice, f, B.wall + 2, 12, [0, -H * 0.35], -0.01);

  // ---- screen: the white sheet and its violet frame arrive together, from above
  slide(ctx, cam, sc.screenSheet, f, B.screen, 12, [0, -H * 0.5], -0.02);
  slide(ctx, cam, sc.screenFrame, f, B.screen + 2, 12, [0, -H * 0.5], -0.02);

  // ---- stage from below
  for (const [i, c] of sc.stage.entries()) slide(ctx, cam, c, f, B.stage + i * 2, 12, [0, H * 0.5], 0.008);

  // ---- vellum light (showtime only), under the truss
  if (showtime) sc.beams.forEach((b, i) => { if (twos(f) >= SH.beams[i]) put(ctx, cam, b, {}, 0.3, f); });

  // ---- truss: flown in on threads, swings and settles
  {
    const fq = twos(f);
    const t0 = B.truss - 20;
    if (fq >= t0) {
      const p = clamp01((fq - t0) / 20);
      const dy = -(1 - outCubic(p)) * H * 0.42;
      const tt = Math.max(0, fq - B.truss);
      const rot = fq < B.truss ? 0.02 * (1 - p) : 0.006 * Math.exp(-tt / 14) * Math.sin(tt * 0.45);
      threads(ctx, cam, sc, dy, rot);
      const lift = fq < B.truss ? 1 : Math.max(0, 1 - tt / 6);
      put(ctx, cam, sc.truss, { dy, rot, lift: lift * 0.6 }, 0.4, f);
      sc.cans.forEach((c, i) => {
        const land = B.cans + i * 2;
        if (fq < land - 2) return;
        const sw = fq < land ? -0.18 : 0.05 * Math.exp(-(fq - land) / 10) * Math.sin((fq - land) * 0.6 + i);
        // cans hang from the truss: same motion, plus their own little swing about the clamp
        const cx = c.cx, cy = sc.spec.truss.y + sc.spec.truss.h;
        const z = Math.pow(cam.z, c.e);
        ctx.save();
        put(ctx, { ...cam }, { ...c, cx, cy }, { dy, rot: rot + sw }, 0.3, f);
        ctx.restore();
        void z;
      });
    }
  }

  // ---- seat rows and their people (heads sit behind their own row, in front of the row behind)
  const rowFrom = (i: number): [number, number] => [(i % 2 === 0 ? -1 : 1) * S.W * 1.05, 0];
  const heroHead = sc.heads.find((h) => h.hero)!;
  const heroGone = twos(f) >= SH.heroDepart;
  sc.rows.forEach((row, ri) => {
    for (const h of sc.heads) {
      if (h.row !== ri) continue;
      if (h.hero && heroGone) continue;
      const fq = twos(f);
      const n = sc.heads.filter((x) => x.row === ri).length;
      const land = h.hero ? HD.hero : HD.rows[ri] + twos(Math.floor((h.order * 14) / n));
      if (fq < land - 4) continue;
      let up = fq === land - 4 ? 0.35 : fq === land - 2 ? 0.8 : fq === land ? 1.1 : 1;
      // showtime: people bob on the beats
      if (showtime && !h.hero) {
        for (const bt of SH.bounce) {
          if (hash(h.order + ri * 31, bt) < 0.42 && fq >= bt && fq < bt + 4) up += fq < bt + 2 ? 0.16 : 0.07;
        }
      }
      const dy = (1 - up) * h.r * 2.3;
      put(ctx, cam, h, { dy, lift: fq < land ? 0.6 : 0 }, 0.45, f);
    }
    slide(ctx, cam, row, f, B.rows[ri], 14, rowFrom(ri), (ri % 2 === 0 ? -1 : 1) * 0.01);
  });
  if (sc.fore) slide(ctx, cam, sc.fore, f, B.fore, 12, [0, H * 0.3], 0);

  // ---- the mark on the screen
  if (showtime) drawMark(ctx, sc, cam, f, heroHead);

  // ---- labels (build only)
  if (!showtime) drawLabels(ctx, S, f);

  // ---- end card type
  if (f >= EN.tag[0] - 4) drawEndType(ctx, S, f);

  // ---- the torn sheet wipe (on ones: it's a hand pulling a sheet through)
  if (f >= WP.in && f <= WP.out) {
    const x = wipeX(S, f);
    ctx.save();
    const camW = { F: [0, 0] as [number, number], A: [x, 0] as [number, number], z: 1 };
    put(ctx, camW, sc.wipe, { lift: 1 }, 0, f);
    ctx.restore();
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}

/** leading (left) edge of the wipe sheet */
export function wipeX(S: Spec, f: number) {
  const a = S.W + 40, mid = -S.W * 0.25, b = -S.W * 1.5 - 80;
  if (f <= WP.cover) return lerp(a, mid, Math.pow(clamp01((f - WP.in) / (WP.cover - WP.in)), 1.6));
  return lerp(mid, b, 1 - Math.pow(1 - clamp01((f - WP.cover) / (WP.out - WP.cover)), 1.6));
}

function drawLabels(ctx: CanvasRenderingContext2D, S: Spec, f: number) {
  const L = S.label;
  const a = wordPlaced(f, B.places);
  if (!a) return;
  const w = paperText(ctx, "places", "Places", L.size, L.x, L.baseline, { ...a, elev: 3 });
  const b = wordPlaced(f, B.people);
  if (!b) return;
  if (L.lineGap === null) {
    const space = L.size * 0.26;
    paperText(ctx, "people", "+ people", L.size, L.x + w + space, L.baseline, { ...b, elev: 3 });
  } else {
    paperText(ctx, "people", "+ people", L.size, L.x, L.baseline + L.lineGap, { ...b, elev: 3 });
  }
}

/** the PhE mark laid on the screen: cut strips laid along the master centre lines, dots dropped (paper, no squash) */
function drawMark(ctx: CanvasRenderingContext2D, sc: Scene, cam: Cam, f: number, heroHead: Head) {
  const fq = twos(f);
  // position on screen follows the screen plane (e = 1); scale follows z^em
  const k = sc.k0 * Math.pow(cam.z, sc.em);
  const cx = (sc.markW[0] - cam.F[0]) * cam.z + cam.A[0];
  const cy = (sc.markW[1] - cam.F[1]) * cam.z + cam.A[1];
  const ox = cx - 219.495 * k, oy = cy - 79.92 * k; // logo origin (px)
  const pose = restPose();
  for (const [id, [a, b]] of Object.entries(SH.strokes) as Array<[keyof typeof SH.strokes, number[]]>) {
    const u = clamp01((fq - a) / (b - a));
    pose.strokes[id] = [0, inOutSine(u)];
  }
  for (const id of ["P", "h", "E"] as const) pose.dots[id].o = 0;
  const wu = clamp01((twos(f) - EN.word) / 12);
  pose.word = { y: 46 * (1 - outCubic(wu)), o: wu > 0 ? 1 : 0 };
  const pad = 40;
  const layout = wu > 0 ? "primary" : "mark";
  const hU = layout === "primary" ? 250.55 : 159.84;
  const W = Math.ceil(438.99 * k + pad * 2), Hh = Math.ceil(hU * k + pad * 2);
  const { c, g } = scratchCanvas("mark", W, Hh);
  drawCanvas(g, { layout, scale: k, x: pad, y: pad, pose, color: INK.violet, dotColor: INK.blue, wordClip: true });
  ctx.save();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const z = Math.max(1, k / sc.k0);
  layStamp(ctx, c, ox - pad, oy - pad, { elev: 2.2 * Math.min(z, 2), seed: 77, grain: 0.75 });
  ctx.restore();

  // dots: paper discs. P and h fall from above; E is the blue person from the audience
  const D = Object.fromEntries(GEOMETRY.dots.map((d) => [d.id, d]));
  const dotAt = (id: "P" | "h" | "E", dyUnits: number, r: number, x?: number, y?: number, lift = 0) => {
    const d = D[id];
    const px = x ?? ox + d.x * k, py = y ?? oy + (d.y + dyUnits) * k;
    const circ = new Path2D();
    const pts = cutCircle(0, 0, 1, 900 + id.charCodeAt(0), 0.02);
    circ.moveTo(pts[0][0], pts[0][1]);
    for (const p of pts) circ.lineTo(p[0], p[1]);
    circ.closePath();
    ctx.setTransform(r, 0, 0, r, px, py);
    drawPiece(ctx, circ, { fill: INK.blue, rim: RIM[INK.blue], elev: 2.2 + lift * 6, lift, scale: 1, seed: 33 });
  };
  const rr = D.P.r * k;
  for (const id of ["P", "h"] as const) {
    const land = SH.dots[id];
    const t = (fq - land) / 30;
    const H = (oy + 200) / k;
    const p = drop(t, { H, h1: 16, e: 0.3, squash: 0, fadeIn: false });
    if (t < -Math.sqrt((2 * H) / 4200)) continue;
    dotAt(id, p.y, rr, undefined, undefined, clamp01(-p.y / 40));
  }
  // the hero hops from its seat to the E
  const land = SH.dots.E;
  if (fq >= SH.heroDepart) {
    const hz = Math.pow(cam.z, heroHead.e);
    const hx = (heroHead.x - cam.F[0]) * hz + cam.A[0], hy = (heroHead.y - cam.F[1]) * hz + cam.A[1];
    const ex = ox + D.E.x * k, ey = oy + D.E.y * k;
    if (fq < land) {
      const tt = fq / 30;
      const hp = hop(tt, SH.heroDepart / 30, land / 30, hx, hy, ex, ey, 150);
      const u = clamp01((fq - SH.heroDepart) / (land - SH.heroDepart));
      dotAt("E", 0, lerp(heroHead.r * hz, rr, u), hp.x, hp.y, 1 - u * 0.5);
    } else {
      const t = (fq - land) / 30;
      const p = drop(t, { H: 1, h1: 14, e: 0.3, squash: 0, fadeIn: false });
      dotAt("E", p.y, rr, undefined, undefined, 0);
    }
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
}

function drawEndType(ctx: CanvasRenderingContext2D, S: Spec, f: number) {
  const E = S.end;
  let i = 0;
  E.tagLines.forEach((line, li) => {
    let x = E.tagX;
    line.forEach((word) => {
      const land = EN.tag[Math.min(i, EN.tag.length - 1)];
      i++;
      const st = wordPlaced(f, land);
      const mctx = scratchCanvas("measure", 4, 4).g;
      mctx.font = `500 ${E.tagSize}px ${FONT}`;
      (mctx as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = `${-0.03 * E.tagSize}px`;
      const w = mctx.measureText(word + " ").width;
      if (st) paperText(ctx, `tag-${word}`, word, E.tagSize, x, E.tagBaselines[li], { ...st, elev: 2.6 });
      x += w;
    });
  });
  if (twos(f) >= EN.url) {
    paperText(ctx, "url", "PURPLEHATEVENTS.IN", 30, E.urlX, E.urlBaseline, { flat: true, tracking: 0.2, color: INK.violet, grain: 0.6 });
  }
}
