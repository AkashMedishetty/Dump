/**
 * Tarang 2026 "One scan." - the shared timeline, beat sheet v3.
 *
 * TREATMENT.md v3 is one continuous camera through a single white studio world,
 * cut to Kinji's "windburn (Live)": 89.1 BPM, one beat every 0.673 s, and the
 * reel is song 0:29.38 - 0:59.38, so reel time and song time differ by exactly
 * that offset and every cut in the film lands on a *measured* beat of that take.
 *
 * ## Why the grid is a list, not a number
 *
 * v1 and v2 snapped to `120 BPM / 30 fps = 15 frames`, which is a synthetic
 * grid: it assumes the band is a click track. The measured beat times in
 * `data/music/grid.json` wander - 0.673 s on average, but 0.651 and 0.848 in
 * places, because it is a live take - so a synthetic grid drifts out of phase
 * with the music by a frame or two over thirty seconds, and the drift is
 * audible as a late cut. Every time below is snapped to the nearest of the
 * measured beats or its 8th, and the numbers in SHOTS are the frames that
 * landed on.
 *
 * ## The two masters
 *
 * Portrait 1080x1920 is the delivery master. Landscape 1920x1080 is the same
 * timeline; footage that was shot vertically is cover-filled on its focus point
 * rather than letterboxed, which is why every pick carries one. Both are
 * registered twice more with the music bed under them (`TarangReelAudio`), so
 * the silent master and the scored master are the same edit rather than two
 * edits that have to be kept in step by hand.
 */

import picksJson from "./picks.json";

export const FPS = 30;
export const TOTAL_FRAMES = 27 * FPS; // 810 - 27.0 s; the loop-back is gone

/** Kinji, "windburn (Live)". Reel time 0 is song time 29.38 s; the vox is at 59.9 s. */
export const SONG_IN = 29.38;
export const BPM = 89.1;
export const BEAT_S = 0.673;

/**
 * The measured beat times from data/music/grid.json, in reel seconds. Not
 * generated: these were measured off the take.
 */
export const BEATS_REEL_S: number[] = [
  0.001, 0.674, 1.348, 2.021, 2.694, 3.345, 4.041, 4.691, 5.388, 6.038, 6.711,
  7.385, 8.058, 8.732, 9.405, 10.078, 10.752, 11.425, 12.075, 12.888, 13.561,
  14.328, 15.001, 15.674, 16.464, 17.16, 17.95, 18.6, 19.273, 19.924, 20.597,
  21.27, 21.944, 22.617, 23.29, 23.964, 24.637, 25.311, 25.984, 26.657, 27.331,
  28.004, 28.678, 29.351,
];

/** The 8ths between the measured beats: the montage cuts on these. */
export const EIGHTHS_REEL_S: number[] = BEATS_REEL_S.slice(0, -1).map(
  (b, i) => (b + BEATS_REEL_S[i + 1]) / 2,
);

const MARKS = [...BEATS_REEL_S, ...EIGHTHS_REEL_S].sort((a, b) => a - b);

/** Snap a time in seconds to the nearest measured beat or 8th, in frames. */
export const snap = (seconds: number): number => {
  let best = MARKS[0];
  for (const m of MARKS) if (Math.abs(m - seconds) < Math.abs(best - seconds)) best = m;
  return Math.round(best * FPS);
};

/** Frames from a snapped time, when the time is already on the grid. */
export const at = (seconds: number): number => Math.round(seconds * FPS);

/** The sections of the track, in reel seconds (grid.json / the beat sheet). */
export const SECTIONS = {
  bandIn: 0.0,
  build: [8.0, 9.6] as [number, number],
  reduction: [15.7, 17.6] as [number, number],
  phraseHit: 17.6,
  payoff: 23.4,
  logoIn: 25.2,
};

/**
 * The phase hits the counter takes its 4% kick on (8.0, 9.6, 17.6, 24.0 s).
 * Re-exported from the generated curve rather than listed again here, so the
 * frames the counter kicks on cannot drift from the frames it lands on.
 */
export { HIT_FRAMES as HITS } from "./checkin";

export const WHITE = "#FAFAF8";
export const INK = "#111111";
export const GREY = "#8A8A86";
export const GOLD = "#D4A017"; // the noon wave's pass
export const BLUE = "#2563EB"; // the 5 pm wave's pass, and the PhE dot

/**
 * Where the source for a shot comes from.
 *
 * `blender` is a plate from the studio world, resolved at render time -
 * the sequence render if it exists, else its styleframe, else a slate.
 * `footage` is one or more cuts from `picks.json`. `type` is a card that exists
 * only as type (there are none in v3: the stat lines live in Blender).
 * `logo` is the PhE mark.
 */
export type ShotSource = "blender" | "footage" | "type" | "logo";

export interface Shot {
  /** Beat-sheet shot number. */
  id: number;
  /** First frame, inclusive. */
  from: number;
  /** Last frame, exclusive. */
  to: number;
  source: ShotSource;
  /** What the shot is, for the report and for the slate. */
  name: string;
  /** Blender shot number for the render lookup (same as `id` unless noted). */
  blender?: number;
  /**
   * Blender renders one continuous camera per *section*, so one file can carry
   * several shots. Naming it here overrides the per-shot lookup; `plateFrom` is
   * the source frame this shot starts on inside that file.
   */
  plate?: string;
  plateFrom?: number;
  /** The shot in picks.json that owns this shot's cuts. */
  slot?: number;
  /** Same-frame alternate take when a Blender holdout needs one. */
  plateAlt?: string;
  /**
   * Playback rate for a Blender plate, when the shot has to cover its frames in
   * less time than it was rendered in. 1.35 on the tear and the barcode, where
   * the plate was holding too long for the picture it was showing.
   */
  rate?: number;
  /** The counter is dark-on-white on studio shots and white-on-#111 on footage. */
  counter: "onWhite" | "onFootage";
}

/**
 * How fast the whole 1.33 s-to-first-scan stretch of the opening plate runs.
 *
 * v4 (director, 2026-11-09): shots 2-4 are remapped so the section lasts 2.4 s
 * in total (reveal ~0.8 s, tear ~0.9 s, red line ~0.7 s), giving the time to the
 * footage. The plate covers 3.37 s of rendered time (101 frames, f40-f141) in
 * 71 frames of reel (f40-f111), so 101/71 = 1.42x. That is ~0.04x faster than
 * the old 1.35x: the old rate was tuned for the old 2.0 s window, the new one
 * is arithmetic from the new window, and the move keeps the same frames.
 */
export const PLATE_RATE = 1.42;

/**
 * Beat sheet v4, with every boundary snapped to the measured grid. The comment
 * on each line is the beat-sheet time it came from and the beat it landed on -
 * the two differ by a frame or two, which is the point of the grid.
 *
 * Locked anchors (not beats, and they may not move to one): the payoff lands
 * on 23.4 s because that is when the count reaches 9,379, the logo in on
 * 25.2 s follows from it, and the reel ends at 27.0 s. Everything else is on
 * a measured beat or 8th.
 */
/**
 * The field's first plate runs at this rate: its first 3.6 s (108 frames of
 * plate) in 72 frames of reel, 9.6-12.0 s. 108/72 = 1.5x exactly - the hero,
 * the pull-back and the start of the waves, without the texture holding.
 */
export const FIELD_RATE = 1.5;

export const SHOTS: Shot[] = [
  {
    id: 1,
    plateFrom: 0,
    from: 0,
    to: snap(1.33), // 1.33 -> beat 1.348, f40. The 1.33 s light change.
    source: "blender",
    blender: 1,
    counter: "onFootage",
    name: "HOOK. Macro of the stub barcode, the camera already racing along the bars.",
  },
  {
    id: 2,
    plateFrom: snap(1.33),
    from: snap(1.33),
    to: snap(2.0), // f61, ~0.7 s of reveal
    source: "blender",
    blender: 2,
    rate: PLATE_RATE,
    counter: "onWhite",
    name: "The pull-back reveals the whole Gold ticket on white; a light sweep crosses TARANG 2026. Plate 1.42x.",
  },
  {
    id: 3,
    plateFrom: snap(2.0),
    from: snap(2.0),
    to: snap(2.7), // f81, ~0.7 s of tear
    source: "blender",
    blender: 3,
    rate: PLATE_RATE,
    counter: "onWhite",
    name: "Macro: the stub tears along the perforation. Plate running 1.42x.",
  },
  {
    id: 4,
    plateFrom: snap(2.7),
    from: snap(2.7),
    to: snap(3.7), // f111, ~1.0 s: the red line, then the first scan
    source: "blender",
    blender: 4,
    rate: PLATE_RATE,
    counter: "onWhite",
    name: "The torn stub's barcode fills the frame; a red scan line sweeps it. Match cut on the line. Plate 1.42x.",
  },
  {
    id: 5,
    from: snap(3.7),
    to: snap(5.7), // f111 -> 8th 5.713, f171
    source: "footage",
    slot: 5,
    counter: "onFootage",
    name: "Real scans: the first scan at 4.7 s (frame 141), then room for the scan phrase. 12 cuts, every clip once.",
  },
  {
    id: 6,
    from: snap(5.7),
    to: snap(7.7), // f171 -> 8th 7.7215, f232
    source: "footage",
    slot: 6,
    counter: "onFootage",
    name: "Wristband on: two 8ths, then IMG_0717 landing on the beat (frame 201) and holding to 232.",
  },
  {
    id: 7,
    from: snap(7.7),
    to: snap(8.7), // f232 -> 8th 8.732, f262: 1.0 s, 2 cuts
    source: "footage",
    slot: 7,
    counter: "onFootage",
    name: "The team: the crew at the console, punched in. 1.3 s max, two cuts of IMG_0810/0811/0812.",
  },
  {
    id: 8,
    plateFrom: 0,
    from: snap(8.7), // f262: field in, race at 9.6 s by the curve
    to: snap(12.0), // f362: the B plate's first 3.6 s at 1.5x (hero -> pull-back -> waves start)
    source: "blender",
    blender: 8,
    rate: FIELD_RATE,
    counter: "onFootage",
    name: "The field, first pass: the B plate's hero, pull-back and the start of the waves, at 1.5x.",
  },
  {
    id: 14,
    from: snap(12.0), // f362
    to: snap(14.4), // 14.4 -> 8th 14.328, f430: four fast cuts on 8ths
    source: "footage",
    slot: 14,
    counter: "onFootage",
    name: "The noon rush: four footage cuts - queue, lanes, scan, crowd - intercut into the field.",
  },
  {
    id: 15,
    plateFrom: snap(15.7) - 39, // the dive: the B plate's last 1.3 s (f431-470), at 1x
    from: snap(14.4), // f430
    to: snap(15.7), // f470
    source: "blender",
    blender: 8,
    rate: 1,
    counter: "onFootage",
    name: "The field, last pass: back on the B plate for the dive, 1.3 s at 1x.",
  },
  {
    id: 9,
    plateFrom: 0,
    from: snap(15.7),
    to: snap(17.6), // 17.6 -> 8th 17.555, f527
    source: "blender",
    blender: 9,
    counter: "onFootage",
    // Not `plate`: the plate lookup in assets.ts resolves this shot to
    // `renders/shots/shot_C_stats_<fmt>.mov` for whichever master is rendering,
    // preferring .mov, and marks it transparent. PORTAL_FLASHES play under it.
    name: "The reduction: three stat portals, ~0.6 s each, each one a push-through into real footage.",
  },
  {
    id: 10,
    from: snap(17.6),
    to: snap(22.6), // f527 -> 8th 22.617, f679. 152 frames, 15 cuts, none over 0.6 s.
    source: "footage",
    slot: 10,
    counter: "onFootage",
    name: "The fastest montage: queue, gates, the plaza at dusk, the packed hall - 15 cuts on 8ths, alternating wide/close and outdoor/indoor.",
  },
  {
    id: 11,
    from: snap(22.6), // f679
    to: at(25.2), // f756, locked. 77 frames of packed hall.
    source: "footage",
    slot: 11,
    counter: "onFootage",
    name: "Payoff footage: the strongest packed hall (IMG_0785), graded ~25% darker. 9,379 lands on it at 23.4 s.",
  },
  {
    id: 12,
    from: at(25.2),
    to: TOTAL_FRAMES, // 810, 27.0 s
    source: "logo",
    counter: "onWhite",
    name: "The PhE mark draw-drops in 1.0 s (completes f786, 26.2 s), holds the full lockup sharp to 27.0 (no fade to white), and On-site by PurpleHat Events.",
  },
];

/** The shot that owns a frame. */
export const shotAt = (frame: number): Shot | undefined =>
  SHOTS.find((s) => frame >= s.from && frame < s.to);

/** The cuts a footage shot is *meant* to have, so a stale picks.json cannot pass. */
export const EXPECTED_CUTS: Record<number, number> = { 5: 6, 6: 4, 7: 2, 10: 15, 11: 1, 14: 4, 91: 1, 92: 1, 93: 1 };

// ------------------------------------------------------------------ type ---

/** The hook is on screen from frame 0 - no fade - and leaves at 2.7 s (snap
 *  2.7 -> beat 2.694, f81), switching colour at the 1.33 s light change. */
export const HOOK_FROM = 0;
export const HOOK_TO = snap(2.7); // f81

/** "Team PurpleHat" rides shot 7 (232-262, 1.0 s). */
export const TEAM_FROM = snap(7.7); // f232
export const TEAM_TO = snap(8.7); // f262

/**
 * The three stat portals of shot 9, ~0.6 s each, as equal thirds of the shot.
 *
 * The only place in the film that is *not* snapped to the grid, deliberately:
 * shot 9 is the reduction, the two seconds where the music drops away, so there
 * is no beat for these three to land on - the portals are spaced by duration
 * ("about 0.6 s each" in the beat sheet), not by the take. Blender renders the
 * numbers themselves; what is here is the slate and the timing.
 */
const PORTAL_FROM = snap(15.7);
const PORTAL_TO = snap(17.6);
const thirds = [0, 1, 2, 3].map((i) =>
  PORTAL_FROM + Math.round(((PORTAL_TO - PORTAL_FROM) * i) / 3),
);

export const STAT_LINES = [
  { from: thirds[0], to: thirds[1], value: "3,420", label: "in one hour" },
  { from: thirds[1], to: thirds[2], value: "800", label: "in ten minutes" },
  { from: thirds[2], to: thirds[3], value: "96", label: "in one minute" },
];

/**
 * The payoff, and the one place its geometry is written down.
 *
 * The counter's flight lands on this number, so the target size and position
 * cannot be typed twice: `Counter.tsx` reads `big` and `centreY` from here and
 * flies the odometer's digits to exactly this box, then fades them off it. Type
 * both numbers anywhere else and the hand-off drifts by however much they differ.
 *
 * Sizes are px at 1080 wide, following the same rule as the counter: the 9:16
 * master is the delivery, and `big` is its biggest type in the film.
 */
export const PAYOFF = {
  frame: at(23.4), // f702: the count lands here, over the packed hall
  /** The end of the hold: the logo cuts in at 25.2 s. */
  to: at(25.2),
  /** "9,379": 800 weight, tabular, tight. */
  big: 260,
  /**
   * The line beneath. "of 13,000 checked in." and not "checked in.": the hook
   * asks about 13,000 and the payoff lands on 9,379, and a 3,600 gap between two
   * numbers the viewer is holding is the fastest way to look like an inflated
   * claim. Naming the 13,000 as the tickets issued closes the loop, so the maths
   * is done for them rather than by them.
   */
  label: 64,
  tail: "of 13,000 checked in.",
  /** Optical centre of the big number, as a fraction of frame height. */
  centreY: 0.47,
};

/** The payoff line and the logo. Both are locked anchors, so neither is snapped. */
export const PAYOFF_FRAME = PAYOFF.frame;
export const LOGO_FRAME = at(25.2);

/**
 * How fast the mark's own 5 s choreography runs.
 *
 * The logo in at 25.2 s (f756) has 54 frames (1.8 s) to the end of the reel,
 * and the draw-drop must complete by 26.2 s (f786) with a hold after it: 30
 * frames of motion. The preset's last event is its third dot at t = 3.35 s, so
 * 3.35 x 30 / 3.35 = 30 frames - 1.0 s - and 30 frames after 25.2 s is frame
 * 786, exactly 26.2 s. So the draw-drop completes by 26.2 s and the full lockup
 * holds sharp to 27.0 - no fade to white.
 */
export const LOGO_SPEED = 3.35;

/**
 * The hook's text, exactly as the client wrote it. Three lines, centred, with
 * "13,000" carrying the question: it is the number the payoff will resolve, so
 * it is the number the eye has to land on in the first second.
 */
export const HOOK_LINES = ["How do you", "check in", "13,000 people?"];

/**
 * The three portal flashes of shot 9.
 *
 * Shot 9 is the one plate Blender renders with a real holdout: `shot_C_stats`
 * comes back as RGBA with the portal area transparent, and these three cuts of
 * real footage play *underneath* it, one per portal, ~0.3 s each - so the camera
 * flies through a portal and there is a queue, a hall and a scan behind it
 * rather than a hole. They are positioned by the portal (the equal thirds in
 * STAT_LINES), not by the beat, which is why their windows are fixed frames.
 */
export const PORTAL_FLASHES: { slot: number; from: number; to: number; what: string }[] = [
  { slot: 91, from: 470, to: 482, what: "the queue, under 3,420 in one hour" },
  { slot: 92, from: 494, to: 504, what: "the hall, under 800 in ten minutes" },
  { slot: 93, from: 515, to: 527, what: "a scan, under 96 in one minute" },
];

/** The flash on screen at a frame, if any. */
export const portalFlashesAt = (frame: number) =>
  PORTAL_FLASHES.find((f) => frame >= f.from && frame < f.to);

/**
 * The counter: it arrives at 4.7 s with the first scan, lands at 23.4 s over
 * the packed hall and leaves with the logo at 25.2 s. Taken from the generated
 * curve rather than re-derived here, so the frame the counter appears on and
 * the frame the curve starts rising on cannot disagree. The payoff frame is
 * `at(23.4)` and not a grid snap, for the same reason the montage ends there:
 * the number is locked to the second, not to the take.
 */
export { COUNTER_START_FRAME as COUNTER_IN, COUNTER_LAND_FRAME as COUNTER_LAND, COUNTER_OUT_FRAME as COUNTER_OUT } from "./checkin";

/** The bed, as it will sit in the public dir on the work volume. */
export const BED = "audio/windburn_cut.wav";

// --------------------------------------------------------------- the picks ---

export interface PickRampPoint {
  at: number;
  rate: number;
}

export interface PickSegment {
  index: number;
  clip: string;
  in_s: number;
  out_s: number;
  frames: number;
  ramp: PickRampPoint[];
  consume_s: number;
  worst_s: number;
  focus: { x: number; y: number } | null;
  focus_why: string | null;
  punch: number;
  orange: "none" | "volunteers" | "lighting";
  subject: string | null;
  description: string;
  hero_score: number;
  quality: number;
  camera_motion: string;
  vertical_safe: boolean;
  clip_duration: number;
  /** Wide or close, for the montage's no-two-similar-in-a-row rule. */
  framing?: "wide" | "close";
  /** Outdoor or indoor, the other half of that rule. */
  setting?: "outdoor" | "indoor";
  /** Graded ~25% darker than the shared grade (the payoff hall). */
  dark?: boolean;
  why?: string;
}

export interface PickShot {
  shot: number;
  label: string;
  from_frame: number;
  to_frame: number;
  cut_frames: number[];
  segments: PickSegment[];
  alternates: PickSegment[];
}

interface PicksFile {
  version: number;
  shots: PickShot[];
}

export const PICKS = (picksJson as unknown as PicksFile).shots;

/** The cuts of one footage shot. */
export const pickShots = (slot: number): PickShot | undefined => PICKS.find((p) => p.shot === slot);

/**
 * The one thing that can go wrong quietly here: `picks.json` is generated by
 * `pick_footage.py` from the beat sheet, and this file is the beat sheet. If
 * the two ever disagree about a shot's length the picture and the sound drift
 * apart without either file looking wrong, so say so at load.
 */
if (typeof console !== "undefined") {
  for (const shot of SHOTS) {
    if (shot.source !== "footage" || shot.slot === undefined) continue;
    const p = pickShots(shot.slot);
    if (!p) {
      console.warn(`[tarang] shot ${shot.id}: no picks for slot ${shot.slot}`);
      continue;
    }
    if (p.from_frame !== shot.from || p.to_frame !== shot.to) {
      console.warn(
        `[tarang] shot ${shot.id}: timeline ${shot.from}-${shot.to} but picks.json ${p.from_frame}-${p.to_frame}. Re-run pick_footage.py.`,
      );
    }
    const want = EXPECTED_CUTS[shot.slot];
    if (want !== undefined && p.segments.length !== want) {
      console.warn(`[tarang] shot ${shot.id}: ${p.segments.length} cuts, expected ${want}`);
    }
    const total = p.segments.reduce((n, s) => n + s.frames, 0);
    if (total !== p.to_frame - p.from_frame) {
      console.warn(`[tarang] shot ${shot.id}: cuts total ${total}f, shot is ${p.to_frame - p.from_frame}f`);
    }
  }
  // The portal flashes are held here rather than in SHOTS, so they are checked
  // here: a flash whose window moves is a flash showing through the wrong portal.
  for (const flash of PORTAL_FLASHES) {
    const p = pickShots(flash.slot);
    if (!p) {
      console.warn(`[tarang] portal flash ${flash.slot}: no picks`);
      continue;
    }
    if (p.from_frame !== flash.from || p.to_frame !== flash.to) {
      console.warn(
        `[tarang] portal flash ${flash.slot}: timeline ${flash.from}-${flash.to} but picks.json ${p.from_frame}-${p.to_frame}. Re-run pick_footage.py.`,
      );
    }
  }
}
