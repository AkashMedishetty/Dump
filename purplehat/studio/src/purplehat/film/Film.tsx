import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { BookLayer } from "./book/BookLayer";
import { BookTitles } from "./book/BookTitles";
import { T } from "./book/bookTime";

/**
 * "It starts with a dot." — the final cut: one world (the prompt book), one beat (96 BPM), then the lockup.
 * Cold open: the film's best second (the GO drop) plays first; then everything rewinds at ~40× — pages whip back
 * through every pop-up, night runs back into morning — and lands on the pencil's tap.
 */
export const OPEN = 2.5;
const COLD: [number, number] = [32.72, 33.97];
export const HOME = T.end + OPEN;
const smoother = (x: number) => {
  const u = Math.max(0, Math.min(1, x));
  return u * u * u * (u * (u * 6 - 15) + 10);
};
/** film time → book time */
export const bookClock = (t: number) => {
  if (t < 1.25) return COLD[0] + t * ((COLD[1] - COLD[0]) / 1.25);
  if (t < OPEN) return COLD[1] * (1 - smoother((t - 1.25) / (OPEN - 1.25)));
  return t - OPEN;
};
export const PURPLEHAT_FINAL_FRAMES = Math.round((HOME + 5.5) * 60);

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const expoIn = (x: number) => (x <= 0 ? 0 : Math.pow(2, 10 * x - 10));
/**
 * The end (PhE brand, Nov 2026): the full stop — now the Electric Blue PhE dot — ripples out of frame centre (the camera
 * is locked on it): a blue ring, then Warm White behind it. The Warm White ground is the first frame of the brand's own
 * draw-drop animation (assets/brand/animation/video), which plays as the film's logo end. Never a redrawn mark.
 */
const FLOOD = [HOME - 0.65, HOME + 0.02] as const;
const BLUE = "#2563EB";
/** the draw-drop video's ground as decoded (#F4F1EB after the kit's encode) so the cut into it is invisible */
const GROUND = "#F3EFE8";
const DRAW_DROP = 5;

const Flood: React.FC<{ t: number; width: number; height: number }> = ({ t, width, height }) => {
  const p = pr(t, FLOOD[0], FLOOD[1]);
  if (p <= 0 || t > HOME + 0.2) return null;
  // the blue dot grows as a solid disc first; Warm White blooms out of its centre only once it is large
  const q = pr(p, 0.62, 1);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={width} height={height}>
        <circle cx={width / 2} cy={height / 2} r={2300 * expoIn(p) + 10 * p} fill={BLUE} />
        {q > 0 && <circle cx={width / 2} cy={height / 2} r={2300 * expoIn(q)} fill={GROUND} />}
      </svg>
    </AbsoluteFill>
  );
};

export const PurpleHatFinal: React.FC<{ muted?: boolean }> = ({ muted = false }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  const bookOn = t < HOME + 0.3;
  const aspect = height > width ? "9x16" : "16x9";
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <BookLayer t={t} frame={frame} width={width} height={height} active={bookOn} clock={bookClock} />
      {bookOn && t >= OPEN && <BookTitles t={t - OPEN} />}
      <Flood t={t} width={width} height={height} />
      {t >= HOME && (
        <AbsoluteFill style={{ background: GROUND }}>
          {t < HOME + DRAW_DROP ? (
            <Sequence from={Math.round(HOME * fps)} durationInFrames={Math.round(DRAW_DROP * fps)} layout="none">
              <OffthreadVideo
                src={staticFile(`brand/phe-A-draw-drop_${aspect}_light.mp4`)}
                volume={muted ? 0 : 0.75}
                style={{ width, height }}
              />
            </Sequence>
          ) : (
            <Img src={staticFile(`brand/phe-A-draw-drop_${aspect}_last.png`)} style={{ width, height }} />
          )}
        </AbsoluteFill>
      )}
      {!muted && <Audio src={staticFile("film_score.wav")} />}
    </AbsoluteFill>
  );
};
