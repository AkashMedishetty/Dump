/**
 * PhE brand tokens for motion work (PurpleHat Events). Values come from
 * purplehat/brand/guidelines (palette p.25-26, type scale p.28, motion p.40-41).
 */

export const C = {
  /** Violet: type, strokes (~20% of a composition) */
  violet: "#2A0D6E",
  /** Electric Blue: the spark (~10%). One accent dot per composition besides the logo's own three. */
  blue: "#2563EB",
  /** Warm White: the default ground (~70%) */
  warm: "#F4F1EB",
  white: "#FFFFFF",
  /** Night Ink: long-form text */
  ink: "#1A1033",
  /** Flat tints from the extended palette (p.26) for quiet pattern work. Never for the logo. */
  violet100: "#E7E2F7",
  violet200: "#C9BFEB",
  violet400: "#6E57B8",
  blue100: "#E0EAFD",
  sand: "#E8E2D7",
} as const;

export type Ground = "warm" | "white" | "blue";
/** Allowed full-bleed grounds for reels. Violet grounds are not allowed in motion (client rule). */
export const GROUND: Record<Ground, string> = { warm: C.warm, white: C.white, blue: C.blue };

/** Reel frame (9:16) */
export const FRAME = { w: 1080, h: 1920, fps: 30 } as const;

/** DM Sans is the stand-in for Satoshi. Loaded locally from public/phe/fonts. */
export const FONT_FAMILY = "PheSans";
export const FONT_STACK = `${FONT_FAMILY}, "DM Sans", Arial, sans-serif`;
/** DM Sans cap height and x-height (fraction of the em) used for optical alignment */
export const FONT_METRICS = { cap: 0.7, x: 0.5, period: 0.1 } as const;

/**
 * Type scale for 1080x1920 (guidelines p.28 x ~2.4, snapped to the 8 px baseline grid).
 * size / line-height in px, tracking in em. Headlines Medium + tight, body Regular, labels Medium caps + wide.
 */
export const TYPE = {
  display: { size: 152, lh: 160, weight: 500, tracking: -0.035 },
  h1: { size: 104, lh: 112, weight: 500, tracking: -0.03 },
  h2: { size: 76, lh: 88, weight: 500, tracking: -0.02 },
  h3: { size: 56, lh: 64, weight: 500, tracking: -0.01 },
  bodyL: { size: 40, lh: 56, weight: 400, tracking: 0 },
  body: { size: 34, lh: 48, weight: 400, tracking: 0 },
  label: { size: 26, lh: 32, weight: 500, tracking: 0.22 },
} as const;
export type TypeRole = keyof typeof TYPE;
