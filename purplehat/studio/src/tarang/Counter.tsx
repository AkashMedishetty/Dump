import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_FAMILY } from "./fonts";
import { counterLayout } from "./layout";
import { INK, PAYOFF, WHITE, shotAt } from "./Timeline";
import {
  COUNTER_START_FRAME,
  HIT_FRAMES,
  TICKETS,
  VALUE_BY_FRAME,
} from "./checkin";
import { glyphs, lastDigitIndex, progress, slide } from "./odometer";

/**
 * The counter. One number, tabular, updating every frame.
 *
 * ## What it counts
 *
 * Not a count-up at a constant rate: the real check-in timeline of 04/11,
 * re-parametrised by count (13 at 9.6 s, 9,379 at 23.4 s, accelerating, no
 * stalls - `checkin.ts`). The wall clock it is replaying is the inverse
 * lookup on the real day, and Blender's floor clock reads the same mapping
 * out of `data/counter_curve.json`.
 *
 * ## What it looks like, and why
 *
 * The first version rolled each digit on its own vertical strip with motion blur
 * on the moving wheels. On a phone that read as a *glitch* - doubled glyphs, a
 * stray digit in the hundreds - because at 200 check-ins a second every wheel is
 * permanently mid-carry at a different fraction. A viewer does not see a
 * mechanical odometer, they see a broken number, and a broken number in the one
 * figure you are asking them to trust kills the whole film. So: one clean
 * Inter 800 tabular number, fixed position, fixed size, no blur, no scramble.
 * The only movement left is the last digit sliding up over three frames while
 * the count is slow - the prologue's one-per-few-frames ticks, where a digit
 * arriving is the information - and it is switched off above 30 a second, where
 * the number changes faster than anyone can read a digit anyway. There is no
 * wave dot: the review read it as a recording indicator flickering, not design.
 *
 * ## When it is on screen
 *
 * Hidden for the hook, on from the first scan at 4.7 s (a pop, not a fade),
 * ticking 1, 2, 3 ... through the scans and the wristband, then the field races.
 * In the last eight frames before the payoff it stops being a pill -
 * background, label and bar fall away and the digits travel onto the payoff's
 * number, landing at its exact size and place - so the tally becomes the result
 * rather than cutting to it.
 */

export interface CounterProps {
  portrait: boolean;
}

export const Counter: React.FC<CounterProps> = ({ portrait }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const flightFrom = PAYOFF.frame - 8;
  const handoffTo = PAYOFF.frame + 4;
  if (frame < COUNTER_START_FRAME || frame > handoffTo) return null;

  const at = (f: number) => Math.max(0, Math.min(VALUE_BY_FRAME.length - 1, f));
  const value = VALUE_BY_FRAME[at(frame)] ?? 0;

  const onWhite = shotAt(frame)?.counter === "onWhite";

  // In on a pop, out on the flight. No fades on either end.
  const popFrames = 6;
  const pop =
    frame < COUNTER_START_FRAME + popFrames
      ? 0.9 + 0.1 * Easing.out(Easing.back(1.4))((frame - COUNTER_START_FRAME) / popFrames)
      : 1;

  const flying = frame >= flightFrom;
  const fp = flying ? Math.min(1, (frame - flightFrom) / 8) : 0;
  const flightEase = Easing.out(Easing.cubic)(fp);
  // Frames 702-706: the digits sit on the payoff's number, then fade off it.
  const handoff = Math.min(1, Math.max(0, (frame - PAYOFF.frame) / 4));

  const L = counterLayout({ width, height, portrait });
  const { digitHeight, labelSize, padX, padY, pillHeight, top, barHeight } = L;
  const ink = onWhite ? INK : WHITE;
  const track = onWhite ? "rgba(17,17,17,0.18)" : "rgba(250,250,248,0.32)";

  const pillScale = (1 + (L.flightScale - 1) * flightEase) * pop;
  const pillY = flying ? L.flightY * flightEase : 0;
  // The label and the rule go first, so what travels to the payoff is only
  // ever the digits. The pill's fill fades over the first half of the flight,
  // or the number would arrive inside a black box.
  const chrome = flying ? 0 : 1;
  const fill = flying ? Math.max(0, 1 - fp * 2) : 1;
  const pill = onWhite
    ? `rgba(255,255,255,${(0.9 * fill).toFixed(3)})`
    : `rgba(17,17,17,${(0.9 * fill).toFixed(3)})`;
  const digitsOpacity = flying ? 1 - handoff : 1;

  const list = glyphs(value);
  const moving = lastDigitIndex(list);
  // 1 while the last digit is still arriving, 0 once it has landed. Zero whenever
  // the count is running fast: see odometer.ts.
  const rise = slide(VALUE_BY_FRAME, frame);
  const digitCount = list.filter((g) => g.digit).length;
  const commaCount = list.length - digitCount;
  const pillWidth = L.pillWidth(digitCount, commaCount);
  const filled = progress(value, TICKETS);

  // A 2-frame 4% kick on the hits. The scale is about the pill's own centre, so
  // the kick does not move the number - it only swells it.
  const kick = !flying && HIT_FRAMES.some((h) => frame === h || frame === h + 1) ? 1.04 : 1;

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          fontFamily: FONT_FAMILY,
        }}
      >
        {/* CHECKED IN sits INSIDE the pill, above the number (director, v5),
            so it never sits on a bright sky. */}
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            padding: `${padY}px ${padX}px`,
            background: pill,
            borderRadius: pillHeight / 2,
            transform: `translateY(${pillY.toFixed(2)}px) scale(${(pillScale * kick).toFixed(4)})`,
            opacity: digitsOpacity,
          }}
        >
        <div
          style={{
            fontSize: labelSize,
            fontWeight: 600,
            letterSpacing: "0.12em",
            textTransform: "uppercase",
            color: onWhite ? "#8A8A86" : "rgba(250,250,248,0.85)",
            marginBottom: labelSize * 0.9,
            opacity: chrome,
          }}
        >
          Checked in
        </div>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              color: ink,
              fontSize: digitHeight,
              fontWeight: 800,
              letterSpacing: "-0.02em",
              lineHeight: 1,
              fontVariantNumeric: "tabular-nums",
            }}
          >
            {list.map((glyph, i) => (
              <span
                key={glyph.key}
                style={{
                  // Only the last digit moves, and only while the count is slow.
                  // 0.28em up is roughly a third of a digit's height: enough to
                  // see it arrive, not enough to look like a rolling wheel.
                  transform: i === moving && rise > 0 ? `translateY(${(rise * 0.28).toFixed(3)}em)` : undefined,
                  display: "inline-block",
                  minWidth: glyph.digit ? "0.62em" : undefined,
                  textAlign: "center",
                }}
              >
                {glyph.char}
              </span>
            ))}
          </div>
        </div>

        {/* The progress line, filling toward the 13,000 issued tickets. It is
            6 px tall now: at 1 px it was invisible, and the review could not
            tell it was filling at all. */}
        <div
          style={{
            width: pillWidth,
            height: barHeight,
            marginTop: digitHeight * 0.3,
            borderRadius: barHeight / 2,
            background: track,
            opacity: chrome,
          }}
        >
          <div
            style={{
              width: `${(filled * 100).toFixed(2)}%`,
              height: barHeight,
              borderRadius: barHeight / 2,
              background: ink,
            }}
          />
        </div>
      </div>
    </AbsoluteFill>
  );
};
