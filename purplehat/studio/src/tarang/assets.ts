/**
 * Where every file the reel needs actually lives, and what to show when it is
 * not there yet.
 *
 * The public dir for this film is the work volume, not the repo:
 *
 *   /Volumes/KINGSTON/PurpleHat /tarang-reel-work
 *
 * so `staticFile()` resolves against that. The proxy footage the edit cuts from
 * sits in `proxy/` there (1 GB of h264), the Blender output lands in
 * `renders/shots/`, its styleframes in `renders/styleframes/`, and the music bed
 * at `audio/windburn_cut.wav`.
 *
 * ## Why this asks instead of assuming
 *
 * The reel is assembled while Blender is still rendering, so at any moment some
 * shots exist as video, some only as styleframes, and some only as a line in the
 * beat sheet. `getStaticFiles()` lists what the bundler can actually see, so the
 * film shows the best version of each shot that exists *at this render*, and a
 * slate - not a crash, and not a black frame - for the rest. That also means the
 * director can drop a plate in and re-render without touching any code.
 */

import { getStaticFiles, staticFile } from "remotion";
import type { PickSegment } from "./Timeline";

const FORMATS: ("9x16" | "16x9")[] = ["9x16", "16x9"];

const pad2 = (n: number) => String(n).padStart(2, "0");

let listing: Set<string> | null = null;

/** Every file the bundler can see in the public dir, as public-dir-relative paths. */
const files = (): Set<string> => {
  if (listing) return listing;
  try {
    listing = new Set(getStaticFiles().map((f) => f.name.replace(/^\.?\//, "")));
  } catch {
    // Outside a bundle (a unit test, a tool) there is no listing: assume nothing
    // exists, and every Blender shot shows its slate. Better than pretending.
    listing = new Set();
  }
  return listing;
};

export const exists = (rel: string): boolean => files().has(rel);

/** A plate, and whether it carries an alpha channel that has to be honoured. */
export interface PlateRef {
  src: string;
  /** ProRes 4444 with the portals held out: the footage underneath shows through. */
  transparent: boolean;
}

/**
 * The plate names that are not the shot's number.
 *
 * Blender renders one continuous camera per section, so the plates are named by
 * section: `shot_C_stats` is shot 9, the stat portals on RGBA with the portal
 * area transparent. A, B and D are the other three sections and they are .mp4 -
 * add them here the moment their shot mapping is fixed, one line each, with
 * `plateFrom` in `Timeline.ts` for the frame a later shot starts on inside a
 * shared file. Until then those shots fall back to their own shotNN name and
 * then to their slate, which is honest: a slate says which file it wants.
 */
export const PLATE_NAMES: Record<number, string> = {
  1: "shot_A_open", 2: "shot_A_open", 3: "shot_A_open", 4: "shot_A_open",
  8: "shot_B_field",
  9: "shot_C_stats",
  11: "shot_D_payoff",
  // The loop-back at the end is the opening plate's first 66 frames again, at
  // 1x, with no text over it: the last thing seen is the first thing seen.
  13: "shot_A_open",
};

/**
 * The candidate paths for a Blender shot, best first: a named section plate,
 * then the shot's own render, then a still of the same frame, then the two
 * shortened styleframe folders the first test renders landed in. Both shapes are
 * tried for every shot so a portrait-only render still fills a landscape master.
 *
 * `.mov` is tried before `.mp4` at every step, because the plates that carry an
 * alpha channel - the stat portals, anything Blender renders with a holdout -
 * are ProRes 4444, and a transparent plate that is missed is a portal with
 * nothing behind it.
 */
export const blenderCandidates = (shot: number, portrait: boolean): string[] => {
  const nn = pad2(shot);
  const named = PLATE_NAMES[shot];
  const order = portrait ? FORMATS : [...FORMATS].reverse();
  const out: string[] = [];
  for (const fmt of order) {
    const short = fmt === "9x16" ? "p" : "l"; // the Blender scripts' own suffix
    const stems = named ? [named, `shot${nn}`] : [`shot${nn}`];
    for (const stem of stems) {
      out.push(
        `renders/shots/${stem}_${fmt}.mov`,
        `renders/shots/${stem}_${fmt}.mp4`,
        `renders/shots/${stem}_${short}.mov`,
        `renders/shots/${stem}_${short}.mp4`,
      );
    }
    out.push(
      `renders/styleframes/frame${nn}_${fmt}.png`,
      `renders/styleframes_v2/frame${nn}_${fmt}.png`,
      `renders/styleframes_test/frame${nn}_${fmt}.png`,
    );
  }
  return out;
};

/** The first candidate that exists, or null so the caller can draw a slate. */
export const resolveBlender = (shot: number, portrait: boolean): PlateRef | null => {
  const found = blenderCandidates(shot, portrait).find(exists);
  return found ? { src: staticFile(found), transparent: found.endsWith(".mov") } : null;
};

/** Where a footage cut lives in the public dir. */
export const footageSrc = (clip: string): string => staticFile(`proxy/${clip}.mp4`);

/** The bed. Copied from data/music/windburn_cut_29.38-59.38.wav. */
export const bedSrc = (): string => staticFile("audio/windburn_cut.wav");

/**
 * How far past cover-fill a cut is pushed in. `focus` picks the point the crop
 * is anchored on; both come from the picks, both were set to keep the client's
 * orange-shirt volunteers out of frame.
 */
export const focusOf = (seg: PickSegment): { x: number; y: number } => seg.focus ?? { x: 0.5, y: 0.5 };
