import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";

/**
 * Film grain: a static-seeded feTurbulence field that changes every frame.
 *
 * The treatment asks for "fine film grain" over everything, and asks for it in
 * the same breath as forbidding fake UI, glows and gradients - so this is not a
 * texture laid over the picture, it is a re-seeded noise field at 4-6% opacity,
 * which is what a print actually looks like. Three decisions carry it:
 *
 * * **The seed is the frame, not a random number.** `Math.random()` is banned in
 *   Remotion for the right reason: a render has to be reproducible frame for
 *   frame, and two workers rendering halves of the same film have to land on the
 *   same pixels. Seeding from the frame number is deterministic and still
 *   different every frame, which is exactly what grain is.
 * * **It is a filter, not an image.** A base64 PNG of noise would decode once per
 *   frame per worker and would resample - and therefore blur - whenever the film
 *   is scaled between 1080p and 4K. `feTurbulence` is generated at the frame's
 *   own resolution, so the grain stays one pixel of noise in every master.
 * * **`numOctaves` is 1.** More octaves make cloud; grain is one frequency.
 *
 * `baseFrequency` is in device pixels: 0.8 keeps the noise near a single pixel at
 * 1080x1920, which survives Instagram's bitrate as grain rather than as
 * compression noise.
 */

export interface GrainProps {
  /** 0.04 - 0.06 is the working range. Above that it reads as noise, not film. */
  opacity?: number;
  /** Noise cell size. Below ~0.5 the grain aliases into sparkle. */
  frequency?: number;
  /**
   * `overlay` holds the blacks; `screen` lifts them the way a print does but
   * greys the studio white, which is the one thing the white studio cannot lose.
   */
  blend?: "overlay" | "soft-light" | "screen";
}

export const Grain: React.FC<GrainProps> = ({ opacity = 0.05, frequency = 0.8, blend = "overlay" }) => {
  const frame = useCurrentFrame();
  const uid = React.useId().replace(/[^a-zA-Z0-9_-]/g, "");
  // Deterministic, and different every frame: `seed` takes an integer.
  const seed = 1 + (frame % 4096);
  const id = `tarang-grain-${uid}`;

  return (
    <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: blend, opacity }}>
      <svg width="100%" height="100%" preserveAspectRatio="none">
        <filter id={id} x="0" y="0" width="100%" height="100%">
          <feTurbulence
            type="fractalNoise"
            baseFrequency={frequency}
            numOctaves={1}
            seed={seed}
            stitchTiles="stitch"
            result="noise"
          />
          {/* Grain is luminance noise, not colour noise. Saturation is pulled out
              of the field before it composites, or it sparkles over the white. */}
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect x="0" y="0" width="100%" height="100%" filter={`url(#${id})`} />
      </svg>
    </AbsoluteFill>
  );
};
