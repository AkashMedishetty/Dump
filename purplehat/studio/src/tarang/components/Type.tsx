import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_FAMILY } from "../fonts";
import { hookLayout, logoLayout, payoffLayout } from "../layout";
import { HOOK_LINES, INK, PAYOFF, WHITE, shotAt } from "../Timeline";

/**
 * The type in the reel, in the four places v3 has it.
 *
 * The treatment is strict about type: it lives in the world (on the paper, on
 * the floor, in the camera's path) and never bounces in, never gradients, never
 * fades up from nothing. What that means here:
 *
 * * The **hook** is on screen from frame 0 with no fade - frame 1 is what
 *   Instagram shows as the cover, and the retention rule is "already in motion
 *   with the hook on screen". It sits in the top third, because Blender keeps
 *   that band of the studio dark and clean while the ticket and the barcode move
 *   underneath it; anywhere lower and the type is over the artwork, which is
 *   unreadable at any weight.
 * * The **stat lines** of shot 9 are Blender's; what is here is a slate that
 *   names them, so the edit is watchable while the plate renders.
 * * The **payoff** is one sentence in white space, and the **logo** is the mark's
 *   own draw-drop choreography, not a fade.
 */

/**
 * The hook: the client's question, centred, in three stacked lines.
 *
 * The review's complaint was not the words - it is a good question - but that
 * the type sat in a corner with the ticket moving underneath it, so the eye had
 * to choose between reading and watching, and nobody reads in under a second
 * while making that choice. Centred and stacked, the block reads as one object at
 * thumbnail size, and the hero line is sized to fill ~88% of the width, so
 * "13,000" lands before the first camera move is over. White over shot 1's dark
 * macro, ink over the white studio it cuts to at 1.3 s - read off the shot, not a
 * frame number, so the colour can never be a frame out of step with the cut.
 */
export const Hook: React.FC<{ from: number; to: number; portrait: boolean }> = ({ from, to, portrait }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const onMacro = shotAt(frame)?.id === 1;
  const { fontSize, heroSize, top } = hookLayout({ width, height, portrait });
  // After its window this is no longer the hook: the loop-back at the end shows
  // the same barcode with no text on it at all, deliberately.
  if (frame < from || frame >= to) return null;

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          left: width * 0.06,
          right: width * 0.06,
          top,
          textAlign: "center",
          fontFamily: FONT_FAMILY,
          color: onMacro ? WHITE : INK,
          fontSize,
          fontWeight: 800,
          letterSpacing: "-0.03em",
          lineHeight: 0.95,
          // The hero line is ~6.5em of Inter 800: it fits its column with a
          // little to spare, and it never reflows into something worse than what
          // was designed.
          whiteSpace: "nowrap",
        }}
      >
        {HOOK_LINES.map((line, i) => (
          <div
            key={line}
            style={
              i === HOOK_LINES.length - 1
                ? { fontSize: heroSize, letterSpacing: "-0.045em", marginTop: fontSize * 0.02 }
                : undefined
            }
          >
            {line}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

/**
 * "Team PurpleHat", on shot 7, in the lower third and inside the safe zone.
 * No wave dot: the counter's dot is the only dot in the film that means
 * something (which pass is being scanned), so this one had to go.
 */
export const TeamLine: React.FC<{ from: number; to: number; portrait: boolean }> = ({
  from,
  to,
  portrait,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  if (frame < from || frame >= to) return null;
  const size = portrait ? 44 : Math.round(height * 0.045);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          left: portrait ? width * 0.075 : width * 0.06,
          bottom: portrait ? height * 0.25 : height * 0.12,
          fontFamily: FONT_FAMILY,
          fontSize: size,
          fontWeight: 700,
          letterSpacing: "-0.02em",
          color: WHITE,
          textShadow: "0 1px 18px rgba(0,0,0,0.45)",
        }}
      >
        Team PurpleHat
      </div>
    </AbsoluteFill>
  );
};

/**
 * A stat portal slate: what Blender is rendering under it, in small grey type.
 * Deliberately quiet - the number is Blender's and this must not compete.
 */
export const StatSlate: React.FC<{ value: string; label: string; portrait: boolean }> = ({
  value,
  label,
  portrait,
}) => {
  const { width, height } = useVideoConfig();
  const size = portrait ? width * 0.03 : width * 0.019;
  return (
    <div
      style={{
        position: "absolute",
        left: portrait ? width * 0.075 : width * 0.06,
        bottom: portrait ? height * 0.26 : height * 0.14,
        fontFamily: FONT_FAMILY,
        color: "#8A8A86",
        fontSize: size,
        fontWeight: 500,
        letterSpacing: "0.02em",
        fontVariantNumeric: "tabular-nums",
      }}
    >
      {value} {label}
      <div style={{ opacity: 0.6, fontSize: size * 0.72, marginTop: size * 0.35 }}>Blender plate</div>
    </div>
  );
};

/**
 * The payoff: the number, huge, with the sentence's tail beneath it, over the
 * darkened packed hall.
 *
 * The counter's digits fly to exactly this box (see PAYOFF in the timeline) and
 * fade off it, so this is the odometer's landing rather than a title card that
 * happens to have the same number in it. Nothing fades up: at 23.4 s the number
 * is already counting here, because the counter has been flying for eight
 * frames. White type, because the hall underneath is graded ~25% darker
 * (see `dark` on the picks) to carry it.
 */
export const Payoff: React.FC<{ portrait: boolean }> = ({ portrait }) => {
  const { width, height } = useVideoConfig();
  // The same numbers the counter's flight targets: one source, in layout.ts.
  const { big, label, bigCentreY, labelTop } = payoffLayout({ width, height, portrait });
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: bigCentreY,
          transform: "translateY(-50%)",
          fontFamily: FONT_FAMILY,
          color: WHITE,
          fontSize: big,
          fontWeight: 800,
          letterSpacing: "-0.045em",
          lineHeight: 1,
          textAlign: "center",
          fontVariantNumeric: "tabular-nums",
          textShadow: "0 2px 28px rgba(0,0,0,0.45)",
        }}
      >
        9,379
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: labelTop,
          fontFamily: FONT_FAMILY,
          color: WHITE,
          fontSize: label,
          fontWeight: 500,
          letterSpacing: "-0.02em",
          textAlign: "center",
          textShadow: "0 1px 18px rgba(0,0,0,0.45)",
        }}
      >
        {PAYOFF.tail}
      </div>
    </AbsoluteFill>
  );
};

/** "On-site by PurpleHat Events", under the mark: 34 px portrait, 26 px landscape. */
export const LogoLine: React.FC<{ portrait: boolean }> = ({ portrait }) => {
  const { width, height } = useVideoConfig();
  const { lineSize } = logoLayout({ width, height, portrait });
  return (
    <div
      style={{
        fontFamily: FONT_FAMILY,
        color: INK,
        fontSize: lineSize,
        fontWeight: 500,
        letterSpacing: "0.04em",
        textAlign: "center",
      }}
    >
      On-site by PurpleHat Events
    </div>
  );
};
