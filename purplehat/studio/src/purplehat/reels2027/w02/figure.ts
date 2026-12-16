/**
 * Fig. 01: the plan of a plenary hall, built only from the brand's module (centre-line strokes of one weight with
 * round caps, pills, circles and dots). Figure units: 900 wide, origin top-left; the camera maps them to the frame.
 *
 *   y   6-182   agenda board: three lanes of session pills (the hero's slot is lane 2, pill 2)
 *   y 240-900   the hall: walls with two doors, stage pill + lectern, two screens, two speakers,
 *               three blocks of seats (9 rows), FOH desk
 *   y 964-1016  foyer: registration desk
 *   y 1172-1220 delegate journey: three stops on a stroke·gap·dot line
 */
export const FIG_W = 900;
/** structure weight and annotation weight (figure units) */
export const SW = 7;
export const SW2 = 4;
export const HERO_R = 13;
export const SEAT_R = 6.5;
export const PILL_H = 48;

export type Group = "board" | "stage" | "hall" | "desk" | "journey";

// ------------------------------------------------------------------ agenda board

export const LANES: Array<{ y: number; pills: Array<[number, number]> }> = [
  { y: 30, pills: [[0, 170], [186, 250], [452, 130], [598, 302]] },
  { y: 94, pills: [[0, 250], [266, 150], [432, 214], [662, 238]] },
  { y: 158, pills: [[0, 120], [136, 300], [452, 200], [668, 232]] },
];
/** the hero's slot: lane 2, pill 2 */
export const SLOT = { lane: 1, pill: 1, x: 266, w: 150, cy: 94 };
export const SLOT_CX = SLOT.x + SLOT.w / 2;
export const SLOT_OFF = { x: SLOT.x + PILL_H / 2, y: SLOT.cy };
export const SLOT_ON = { x: SLOT.x + SLOT.w - PILL_H / 2, y: SLOT.cy };

// ------------------------------------------------------------------ hall

export const HALL = { x0: 0, x1: 900, y0: 240, y1: 900, r: 56, doors: [[230, 310], [590, 670]] as Array<[number, number]> };
/** wall halves drawn from the doors up to the top centre, and the wall between the doors drawn from the centre out */
export const WALLS = (() => {
  const { x0, x1, y0, y1, r, doors } = HALL;
  const left = `M${doors[0][0]} ${y1}H${x0 + r}A${r} ${r} 0 0 1 ${x0} ${y1 - r}V${y0 + r}A${r} ${r} 0 0 1 ${x0 + r} ${y0}H450`;
  const right = `M${doors[1][1]} ${y1}H${x1 - r}A${r} ${r} 0 0 0 ${x1} ${y1 - r}V${y0 + r}A${r} ${r} 0 0 0 ${x1 - r} ${y0}H450`;
  const midL = `M450 ${y1}H${doors[0][1]}`;
  const midR = `M450 ${y1}H${doors[1][0]}`;
  return { left, right, midL, midR };
})();

export const STAGE = { cx: 450, cy: 330, w: 460, h: 96 };
export const LECTERN = { x: 450, y: 330, r: 24 };
/** the wing: the stage's inner right end */
export const WING = { x: STAGE.cx + STAGE.w / 2 - STAGE.h / 2, y: STAGE.cy };
export const SCREENS: Array<[number, number, number, number]> = [
  [60, 330, 150, 330],
  [750, 330, 840, 330],
];
export const SCREEN_MID = SCREENS.map(([a, b, c, d]) => ({ x: (a + c) / 2, y: (b + d) / 2 }));
export const SPEAKERS = [{ x: 105, y: 400, r: 13 }, { x: 795, y: 400, r: 13 }];

const range = (a: number, n: number, step: number) => Array.from({ length: n }, (_, i) => a + i * step);
export const SEAT_COLS = [...range(82, 5, 36), ...range(342, 7, 36), ...range(674, 5, 36)];
export const SEAT_ROWS = range(470, 9, 40);
/** the hero's seat: centre block, middle column, row 5 */
export const SEAT = { x: 450, y: 630 };
export const FOH = { cx: 450, cy: 850, w: 150, h: 40 };

// ------------------------------------------------------------------ foyer + journey

export const DESK = { cx: 450, cy: 990, w: 280, h: 52 };
export const DESK_FRONT = { x: 450, y: 1056 };
/** badge: a vertical pill drawn round the hero at the desk */
export const BADGE = { cx: 450, cy: 1056, w: 46, h: 66 };
export const STOPS = [{ x: 210, y: 1196 }, { x: 450, y: 1196 }, { x: 690, y: 1196 }];
export const STOP_R = 24;
/** stroke·gap·dot run along the journey row, skipping the stop rings */
export const JOURNEY_MARKS = (() => {
  const out: Array<{ kind: "dash" | "dot"; x0: number; x1: number; y: number }> = [];
  const y = STOPS[0].y;
  const free = (x: number) => STOPS.every((s) => Math.abs(x - s.x) > STOP_R + 18);
  let x = 60, k = 0;
  while (x < STOPS[2].x) {
    if (k % 2 === 0) {
      const x1 = x + 20;
      if (free(x) && free(x1)) out.push({ kind: "dash", x0: x, x1, y });
      x = x1 + 16;
    } else {
      if (free(x)) out.push({ kind: "dot", x0: x, x1: x, y });
      x += 16;
    }
    k++;
  }
  return out;
})();

export const FIG_TOP = 6;
export const FIG_BOTTOM = STOPS[0].y + STOP_R + SW / 2;

// ------------------------------------------------------------------ callouts

export const CALLOUT_COPY: Array<{ n: string; title: string; desc: string; group: Group }> = [
  { n: "01", title: "Programme & abstracts", desc: "Calls for papers, reviews, the agenda: every session in its slot.", group: "board" },
  { n: "02", title: "Speakers & sessions", desc: "Ready room, slides, mics and the walk to the lectern, on cue.", group: "stage" },
  { n: "03", title: "Hall, stage & AV", desc: "Sightlines, screens, sound: a room where every seat works.", group: "hall" },
  { n: "04", title: "Registration & badging", desc: "Every delegate checked in, badged and seated without a queue.", group: "desk" },
  { n: "05", title: "Delegate journey", desc: "Travel, stays, meals and the way in: the conference before the hall.", group: "journey" },
];

/** pull-back tags: anchor (figure units) on each part; the leader runs right to the margin */
export const TAG_ANCHORS: Array<{ x: number; y: number }> = [
  { x: 900, y: LANES[0].y },
  { x: 600, y: STAGE.cy - STAGE.h / 2 + SW / 2 },
  { x: 818, y: SEAT.y },
  { x: DESK.cx + DESK.w / 2, y: DESK.cy },
  { x: STOPS[2].x + STOP_R, y: STOPS[2].y },
];

// ------------------------------------------------------------------ camera

export interface Cam { cx: number; cy: number; s: number; vx: number; vy: number }
/** build view: the whole figure, centred in the safe area */
export const CAM_FIT: Cam = { cx: 450, cy: 615, s: 0.86, vx: 540, vy: 880 };
/** callout views: the figure window is the frame above the rule (y < 1100); vy is the window's visual centre */
export const CAM_CALLOUT: Cam[] = [
  { cx: 450, cy: 150, s: 1.0, vx: 540, vy: 660 },
  { cx: 450, cy: 350, s: 1.55, vx: 540, vy: 690 },
  { cx: 450, cy: 590, s: 1.0, vx: 540, vy: 700 },
  { cx: 450, cy: 1040, s: 1.5, vx: 540, vy: 690 },
  { cx: 450, cy: 1140, s: 1.3, vx: 540, vy: 690 },
];
/** the plate: whole figure on the left grid edge, numbered on the right margin */
export const CAM_PLATE: Cam = { cx: 450, cy: 615, s: 0.66, vx: 90 + 450 * 0.66, vy: 700 };

export const camX = (c: Cam, x: number) => c.vx + (x - c.cx) * c.s;
export const camY = (c: Cam, y: number) => c.vy + (y - c.cy) * c.s;
export const camT = (c: Cam) => `translate(${c.vx} ${c.vy}) scale(${c.s}) translate(${-c.cx} ${-c.cy})`;
