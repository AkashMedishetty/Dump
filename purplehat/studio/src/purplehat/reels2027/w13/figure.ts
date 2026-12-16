/**
 * W13 figure geometry: five capsule plates drawn as a flat axonometric technical drawing.
 *
 * Plan space (u along the plate's long axis, v across it, z up) is projected to screen with a fixed rotation and a
 * 2:1 vertical foreshortening. Everything is projected point by point, so strokes keep one constant width on screen
 * (no scaled strokes) and dots stay perfectly round (dots are placed at projected points, never projected).
 */

export const THETA = (28 * Math.PI) / 180;
export const YS = 0.5;
const CS = Math.cos(THETA), SN = Math.sin(THETA);

/** plate plan: a stadium with centre segment half-length A and radius R; T = plate thickness on screen */
export const PLATE = { A: 170, R: 150, T: 18 } as const;
/** compact pitch (stacked), close pitch (dropped back into one), overview pitch, extra lift of the open window */
export const PITCH = { compact: 26, closed: 0, overview: 112, window: 150 } as const;

/** screen x of the figure axis */
export const FIG_CX = 500;

export type XY = [number, number];
export interface Proj { (u: number, v: number, z?: number): XY; base: number; cx: number; k: number }

/** projector for a figure standing with plate 01's face centre at (cx, base); k scales the whole figure (cover) */
export function projector(base: number, cx = FIG_CX, k = 1): Proj {
  const p = ((u: number, v: number, z = 0): XY => [cx + k * (u * CS - v * SN), base + k * (YS * (u * SN + v * CS) - z)]) as Proj;
  p.base = base;
  p.cx = cx;
  p.k = k;
  return p;
}

/** stadium outline in plan, counter-clockwise from the left end (n points) */
export function stadium(A: number, R: number, n = 72, cu = 0, cv = 0): Array<[number, number]> {
  const pts: Array<[number, number]> = [];
  const half = Math.floor(n / 2);
  for (let i = 0; i <= half; i++) {
    const a = Math.PI / 2 + (Math.PI * i) / half; // left semicircle, top -> bottom through the left end
    pts.push([cu - A + R * Math.cos(a), cv + R * Math.sin(a)]);
  }
  for (let i = 0; i <= half; i++) {
    const a = -Math.PI / 2 + (Math.PI * i) / half; // right semicircle, bottom -> top through the right end
    pts.push([cu + A + R * Math.cos(a), cv + R * Math.sin(a)]);
  }
  return pts;
}

/** stadium centre line as two halves from the left end to the right end (for symmetric draw-on) */
export function stadiumHalves(A: number, R: number, cu = 0, cv = 0, n = 40): [Array<[number, number]>, Array<[number, number]>] {
  const top: Array<[number, number]> = [], bot: Array<[number, number]> = [];
  const q = Math.floor(n / 2);
  for (let i = 0; i <= q; i++) {
    const a = Math.PI + (Math.PI / 2) * (i / q);
    top.push([cu - A + R * Math.cos(a), cv + R * Math.sin(a)]);
    bot.push([cu - A + R * Math.cos(a), cv - R * Math.sin(a)]);
  }
  for (let i = 0; i <= q; i++) {
    const a = -Math.PI / 2 + (Math.PI / 2) * (i / q);
    top.push([cu + A + R * Math.cos(a), cv + R * Math.sin(a)]);
    bot.push([cu + A + R * Math.cos(a), cv - R * Math.sin(a)]);
  }
  return [top, bot];
}

/** circle in plan from angle a0 (0 = +u), n points */
export function ring(R: number, cu = 0, cv = 0, a0 = Math.PI / 2, n = 96): Array<[number, number]> {
  return Array.from({ length: n + 1 }, (_, i) => {
    const a = a0 + (2 * Math.PI * i) / n;
    return [cu + R * Math.cos(a), cv + R * Math.sin(a)] as [number, number];
  });
}

export const pathOf = (pts: XY[], close = false) =>
  pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(2)} ${p[1].toFixed(2)}`).join("") + (close ? "Z" : "");

export const projPath = (P: Proj, pts: Array<[number, number]>, z: number, close = false) => pathOf(pts.map(([u, v]) => P(u, v, z)), close);

/** Andrew's monotone chain convex hull */
export function hull(points: XY[]): XY[] {
  const p = points.slice().sort((a, b) => (a[0] === b[0] ? a[1] - b[1] : a[0] - b[0]));
  const cross = (o: XY, a: XY, b: XY) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lower: XY[] = [];
  for (const q of p) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], q) <= 0) lower.pop();
    lower.push(q);
  }
  const upper: XY[] = [];
  for (let i = p.length - 1; i >= 0; i--) {
    const q = p[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], q) <= 0) upper.pop();
    upper.push(q);
  }
  upper.pop();
  lower.pop();
  return lower.concat(upper);
}

/** the plate's right-most screen point (for the callout leader), plan point of tangency */
export const RIGHT_TIP: [number, number] = [PLATE.A + PLATE.R * CS, -PLATE.R * SN];

// ------------------------------------------------------------------ glyphs (plan coordinates)

/** 01 The story: three lines of a script, stroke · gap · dot. The middle line's full stop is the hero. */
export const STORY = {
  lines: [
    { v: -78, u0: -205, u1: 70 },
    { v: 0, u0: -235, u1: 120 },
    { v: 78, u0: -205, u1: 10 },
  ],
  gap: 36,
};
export const STORY_SPOT: [number, number] = [STORY.lines[1].u1 + STORY.gap, 0];

/** 02 The stage: stage pill, LED wall behind it, two side screens; the hero lands centre stage */
export const STAGE = { cu: 0, cv: -40, A: 120, R: 48, wallV: -124, wallU: 165, screenV: -90, screenU: [205, 250] as [number, number] };
export const STAGE_SPOT: [number, number] = [STAGE.cu, STAGE.cv];
/** audience: three short rows of dashes in front of the stage */
export const STAGE_ROWS = [52, 92];

/** 03 The room: three blocks of seats with aisles; one empty seat for the hero */
export const SEATS = (() => {
  const out: Array<{ u: number; v: number; row: number; col: number }> = [];
  const rows = [-96, -48, 0, 48, 96];
  const cols = [-250, -210, -170, -130, -60, -20, 20, 60, 130, 170, 210, 250];
  rows.forEach((v, row) =>
    cols.forEach((u, col) => {
      // keep inside the rounded ends with a margin
      const du = Math.max(0, Math.abs(u) - PLATE.A);
      if (Math.hypot(du, v) > PLATE.R - 34) return;
      out.push({ u, v, row, col });
    }),
  );
  return out;
})();
export const ROOM_SPOT: [number, number] = [20, 0];

/** 04 The guests: an arrival capsule (the place); guests queue in from the left; the hero switches it on */
export const ARRIVAL = { cu: 60, cv: 0, A: 70, R: 46 };
export const GUEST_QUEUE: Array<[number, number]> = [
  [-280, 0],
  [-220, 0],
  [-160, 0],
  [-100, 0],
];
export const KNOB_OFF: [number, number] = [ARRIVAL.cu - ARRIVAL.A, 0];
export const KNOB_ON: [number, number] = [ARRIVAL.cu + ARRIVAL.A, 0];

/** 05 The moment: rings ripple out from the hero at the centre */
export const MOMENT_RINGS = [52, 92, 132];
export const MOMENT_SPOT: [number, number] = [0, 0];

/** hero radius on each layer (px at k = 1) */
export const HERO_R = { story: 11, stage: 15, room: 11, guests: 15, moment: 17 } as const;
export const SPOTS: Array<[number, number]> = [STORY_SPOT, STAGE_SPOT, ROOM_SPOT, KNOB_OFF, MOMENT_SPOT];
export const SPOT_R = [HERO_R.story, HERO_R.stage, HERO_R.room, HERO_R.guests, HERO_R.moment];
