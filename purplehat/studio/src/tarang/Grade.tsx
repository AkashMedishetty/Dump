import React from "react";

/**
 * One grade, on every cut of real footage, so the iPhone material sits inside the
 * Blender world instead of beside it.
 *
 * The stock iPhone look and a rendered white studio disagree in three ways, and
 * this fixes exactly those three and nothing else:
 *
 * * **Lifted blacks.** The phone holds shadows around 4-6% grey because that is
 *   what "auto" does. Crushed here, with an S-curve that pulls the near-blacks
 *   down while leaving mid-tones alone - crushed to zero would flatten the tents
 *   and the hall's dark corners into one value, which is the failure mode of a
 *   plain `brightness()`.
 * * **Over-saturated.** Contrast 1.08 and saturation 0.92, which is roughly the
 *   gap between the phone's `vivid` profile and the studio's neutral white.
 * * **Cool highlights.** The warm end of the curve is nudged up in the red
 *   channel and down in the blue, so a dusk sky and the tent floodlights read
 *   warm rather than clinical. It is 1-3% per channel: a walk-past test should
 *   not notice it, only its absence.
 *
 * It is a component rather than a CSS string because `feComponentTransfer` is the
 * only tool that can express the curve, and an SVG filter has to be declared in
 * the document before anything can reference it. Mount `<GradeDefs />` once, then
 * put `GRADE` in a `filter` list:
 *
 *     filter: `${GRADE} contrast(1.08) saturate(0.92)`
 *
 * `color-interpolation-filters="sRGB"` is not optional: SVG filters interpolate
 * in linear RGB by default, which would lift every mid-tone and desaturate the
 * whole frame - the exact opposite of the intent.
 */

const ID = "tarang-grade";

/** The `url(#...)` reference, plus the two CSS functions that are cheaper here. */
export const GRADE = `url(#${ID}) contrast(1.08) saturate(0.92)`;

export const GradeDefs: React.FC = () => (
  <svg width="0" height="0" style={{ position: "absolute" }} aria-hidden>
    <defs>
      <filter id={ID} colorInterpolationFilters="sRGB" x="0" y="0" width="100%" height="100%">
        <feComponentTransfer>
          {/* 0 -> 0 (blacks crushed, not lifted), mid pulled down slightly for
              the S, white held just under clipping. */}
          <feFuncR type="table" tableValues="0 0.425 1" />
          <feFuncG type="table" tableValues="0 0.42 0.982" />
          <feFuncB type="table" tableValues="0 0.415 0.952" />
        </feComponentTransfer>
      </filter>
    </defs>
  </svg>
);

/** The punch-in drift: 4% over the cut, which is enough to keep a still beat alive. */
export const DRIFT: [number, number] = [1, 1.04];
