/**
 * The counter's arithmetic, with no React in it, so it can be tested.
 *
 * ## What this is not any more
 *
 * It used to roll each digit on its own vertical strip, with motion blur on the
 * wheels that were moving. On a phone that read as a broken render - doubled and
 * ghosted glyphs, a stray digit where the hundreds should be - because at 200
 * check-ins a second every wheel is permanently mid-carry, and half of them are
 * mid-carry at a different fraction. A viewer does not see a mechanical
 * odometer; they see a glitch, and a glitch in the number you are asking them to
 * trust is worse than no number at all.
 *
 * ## What it is
 *
 * One number, tabular, updating every frame - which is what a check-in system
 * actually looks like on a screen. The only movement is on the last digit, and
 * only while the count is *slow* (the prologue's one-per-few-frames ticks, where
 * a digit popping into place is the whole point), where it slides up over three
 * frames. Above 30 a second the number is changing faster than the eye can read
 * a digit anyway, so a slide there is not animation, it is smear.
 */

/** The displayed value: the curve's value, floored. */
export const shown = (value: number): number => Math.floor(value);

/** The displayed value with thousands separators, as it reads on screen. */
export const format = (value: number): string => shown(value).toLocaleString("en-US");

export interface Glyph {
  char: string;
  /** Stable across frames, so React does not re-mount glyphs as digits change. */
  key: string;
  /** False for the thousands separator, which never moves. */
  digit: boolean;
}

/**
 * The number, character by character. Split out as glyphs because exactly one of
 * them - the last digit - is animated, and animating one character of a text run
 * means it has to be its own element.
 */
export const glyphs = (value: number): Glyph[] =>
  [...format(value)].map((char, i) => ({
    char,
    key: `g${i}`,
    digit: char >= "0" && char <= "9",
  }));

/** The index of the last digit, or -1. */
export const lastDigitIndex = (list: Glyph[]): number => {
  for (let i = list.length - 1; i >= 0; i--) if (list[i].digit) return i;
  return -1;
};

/** How many frames a slow digit takes to slide into place. */
export const SLIDE_FRAMES = 3;

/** Below this, a digit is moving slowly enough that a slide reads as a tick. */
export const SLOW_PER_SECOND = 30;

/** How far back the rate is measured. One frame is too jittery to call "slow". */
export const RATE_WINDOW = 5;

/** Check-ins a second at this frame, averaged over the window. */
export const ratePerSecond = (table: number[], frame: number, fps = 30): number => {
  const now = table[Math.max(0, Math.min(table.length - 1, frame))] ?? 0;
  const then = table[Math.max(0, Math.min(table.length - 1, frame - RATE_WINDOW))] ?? 0;
  return ((now - then) / RATE_WINDOW) * fps;
};

/**
 * Frames since the displayed number last changed, capped at SLIDE_FRAMES + 1.
 * 1 means it changed on this frame, which is when the slide starts.
 */
export const framesSinceChange = (table: number[], frame: number): number => {
  const v = shown(table[Math.max(0, Math.min(table.length - 1, frame))] ?? 0);
  for (let k = 1; k <= SLIDE_FRAMES + 1; k++) {
    const f = frame - k;
    if (f < 0) return SLIDE_FRAMES + 1;
    if (shown(table[f] ?? 0) !== v) return k;
  }
  return SLIDE_FRAMES + 1;
};

/**
 * How far up the sliding digit still is, 1 at the frame it changes to 0 when it
 * has landed. 0 whenever the count is running faster than SLOW_PER_SECOND.
 */
export const slide = (table: number[], frame: number, fps = 30): number => {
  if (ratePerSecond(table, frame, fps) >= SLOW_PER_SECOND) return 0;
  const since = framesSinceChange(table, frame);
  if (since > SLIDE_FRAMES) return 0;
  // Linear in, eased out: the digit arrives fast and settles.
  const t = Math.min(1, (since - 1) / SLIDE_FRAMES);
  return 1 - t * t;
};

/** How full the progress line is: the check-ins, against the tickets issued. */
export const progress = (value: number, tickets: number): number =>
  Math.max(0, Math.min(1, shown(value) / tickets));
