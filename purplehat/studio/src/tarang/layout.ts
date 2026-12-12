/**
 * The geometry of the three things that sit on top of the picture.
 *
 * These are pure functions on purpose. The two bugs the director caught - a
 * counter too small to read and a mark drawn 1,248 px wide in a 1,080 px frame -
 * are both arithmetic, not judgement, and neither needed a render to catch: they
 * needed the numbers to exist in a form something could check. So the numbers
 * live here, the components read them, and `.work/odometer.test.ts` asserts the
 * things that were wrong: the counter's digits are 56 px at 1080 wide, the mark's
 * width is bounded by the frame, and the counter's flight lands exactly on the
 * payoff's number.
 *
 * Sizes are px in the portrait master's own coordinates (1080 x 1920), and the
 * landscape master scales from its own height rather than reusing portrait's
 * numbers - a 56 px digit is legible on a phone and small on a laptop.
 */

export interface Frame {
  width: number;
  height: number;
  portrait: boolean;
}

/** The top-centre counter. */
export interface CounterLayout {
  /** Top of the pill, in px from the frame's top. */
  top: number;
  digitHeight: number;
  labelSize: number;
  padX: number;
  padY: number;
  pillHeight: number;
  /** Centre of the digit row, in px. The flight targets this. */
  pillCentreY: number;
  /** The progress line under the pill, px tall. */
  barHeight: number;
  /** The width of the pill for a given number of digits and commas. */
  pillWidth: (digits: number, commas: number) => number;
  /** How far the pill travels to reach the payoff's number, and by how much it scales. */
  flightY: number;
  flightScale: number;
}

export const counterLayout = ({ width, height, portrait }: Frame): CounterLayout => {
  // 76 px at 1080 wide: 35% up on the first working version, because at 56 it
  // was "borderline" on a phone in sunlight, and a number nobody can read is a
  // number nobody trusts. The whole block scales with it - label, padding and
  // bar - so the proportions are the ones that were signed off. CHECKED IN is
  // 55% of the digit height (director, 2026-11-09): the review called it
  // unreadable on a low-end Android, and at 40% it was.
  const digitHeight = portrait ? Math.round(width * 0.0704) : Math.round(height * 0.078);
  const labelSize = Math.round(digitHeight * 0.55);
  const padX = digitHeight * 0.85;
  const padY = digitHeight * 0.34;
  // The progress line is 6 px tall and visibly filling (director, 2026-11-09):
  // at 3 px it was invisible on a phone, which is why the review could not tell
  // it was filling at all.
  const barHeight = 6;
  /**
   * One position for the whole reel, ~15% down a 1920-tall frame: below the
   * Instagram UI (the top 250 px) and clear of the pay-off's number, with the
   * label's own top edge as the reference. The counter used to shift between
   * shots, which the review read as the UI glitching; it does not move now.
   */
  const top = portrait ? Math.round(height * 0.151) : Math.round(height * 0.083);
  // CHECKED IN sits INSIDE the pill, above the number (director, v5), so it
  // never sits on a bright sky. The pill is therefore label + digits tall,
  // and the digits' centre is what the flight targets.
  const labelBlock = labelSize + labelSize * 0.9;
  const pillHeight = labelBlock + digitHeight + padY * 2;
  const pillCentreY = top + padY + labelBlock + digitHeight / 2;
  const pay = payoffLayout({ width, height, portrait });

  return {
    top,
    digitHeight,
    labelSize,
    padX,
    padY,
    pillHeight,
    pillCentreY,
    barHeight,
    pillWidth: (digits, commas) =>
      padX * 2 + digits * digitHeight * 0.62 + commas * digitHeight * 0.34,
    // The flight: the digits travel to the payoff's number and land on it at its
    // exact size, so the hand-off is invisible rather than merely close.
    flightY: pay.bigCentreY - pillCentreY,
    flightScale: pay.big / digitHeight,
  };
};

/** The payoff's big number and its tail. */
export interface PayoffLayout {
  big: number;
  label: number;
  /** Centre of "9,379". */
  bigCentreY: number;
  /** Top of "checked in.". */
  labelTop: number;
}

export const payoffLayout = ({ width, height, portrait }: Frame): PayoffLayout => {
  const big = portrait ? Math.round(width * 0.2407) : Math.round(height * 0.24);
  const label = portrait ? Math.round(width * 0.0593) : Math.round(height * 0.06);
  // 0.47 of the frame, not 0.5: the tail below the number is part of the block,
  // and a number optically centred with a line under it sits high.
  const bigCentreY = (portrait ? 0.47 : 0.46) * height;
  return { big, label, bigCentreY, labelTop: bigCentreY + big * 0.62 };
};

/** The mark, at the size the frame can hold. */
export interface LogoLayout {
  /** The mark's drawn width, in px. */
  markWidth: number;
  /** Its height, from the drawing's own aspect ratio. */
  markHeight: number;
  /** How many frames it fits across, for the assertion below. */
  framesWide: number;
  /** "On-site by PurpleHat Events", px: 34 portrait, 26 landscape (director, v5). */
  lineSize: number;
}

/**
 * The hook: the question, centred, in three stacked lines filling ~88% of the
 * frame's width.
 *
 * The hero line is "13,000 people?" and it is the line that sets the width - the
 * other two are sized to sit under it. "13,000 people?" is about 6.5 em of Inter
 * 800 with the tracking below, so 88% of 1080 px / 6.5 gives ~146 px, and the
 * two short lines are set at the 96 px the hook was specified at. Centred, so
 * the block reads as one object at thumbnail size instead of as a caption in a
 * corner.
 */
export interface HookLayout {
  fontSize: number;
  /** Font size of "13,000 people?", the hero line. */
  heroSize: number;
  top: number;
  /** Where the block ends, so the assertion can keep it off the ticket art. */
  bottom: number;
  /** The hero line's estimated width, as a fraction of the frame. */
  widthFraction: number;
}

/** Inter 800's advance for "13,000 people?" at -0.045em tracking, in em. */
export const HERO_LINE_EM = 6.5;

export const hookLayout = ({ width, height, portrait }: Frame): HookLayout => {
  const target = width * 0.88;
  const heroSize = portrait
    ? Math.round(target / HERO_LINE_EM)
    : Math.round(Math.min(height * 0.155, target / HERO_LINE_EM));
  const fontSize = Math.round(heroSize * 0.66);
  // Centred vertically in the upper half so the block clears the ticket art that
  // Blender moves underneath it, and stays under the Instagram UI at the top.
  const block = fontSize * 0.95 * 2 + heroSize * 0.95 + fontSize * 0.02;
  const top = portrait ? Math.round((height * 0.46 - block) / 2) : Math.round(height * 0.12);
  return {
    fontSize,
    heroSize,
    top,
    bottom: top + block,
    widthFraction: (heroSize * HERO_LINE_EM) / width,
  };
};

/** The mark's viewBox is 438.99 x 159.84 (phe-logo.js, GEOMETRY). */
export const MARK_ASPECT = 438.99 / 159.84;

export const logoLayout = ({ width, height, portrait }: Frame): LogoLayout => {
  const markWidth = width * (portrait ? 0.46 : 0.28);
  return {
    markWidth,
    markHeight: markWidth / MARK_ASPECT,
    framesWide: width / markWidth,
    // 34 px portrait / 26 px landscape, both masters (director, v5).
    lineSize: portrait ? 34 : 26,
  };
};
