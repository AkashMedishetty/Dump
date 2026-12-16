/**
 * PhE logo sting, 6 s, 30 fps, 150 bpm. Flat Warm White ground, the primary lockup from the master geometry
 * (uniform scale + translate only), centred, clear space respected.
 *
 * The dots are the hero. Each drops from above the frame onto the baseline on a beat (stretch in the fall, squash
 * on contact, two rebounds, jelly settle). On the next "and" it squashes into the baseline (anticipation) and its
 * letter grows out of it as one continuous pen stroke along the master centre lines; the dot recoils. Then the
 * wordmark rises from behind its line, the tagline rises, and the E dot signs off with one breath. Clean hold.
 *
 * Uses the PhE kit (src/phe) read-only. Beat sheet + sound cues: ./timeline.ts.
 */
import React from "react";
import { AbsoluteFill, Easing, Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { PheLogo, placeLogo, restPose, GEOMETRY, type LogoPlace, type DotId, type Pose } from "../../../phe/Logo";
import { TextBlock, layoutText, measure, usePheFont, type TypeSpec } from "../../../phe/Type";
import { EASE, clamp01, dropLand, keys, prog } from "../../../phe/motion";
import { DROP, DURATION, FPS, TL } from "./timeline";

export { DURATION as PHE_STING_FRAMES, FPS as PHE_STING_FPS };

export type StingFormat = "16x9" | "9x16";

/**
 * pen: leaves the dot with some speed (a slow start lets the round pen-down cap linger as a violet "fourth dot"),
 * travels, lands softly at the stroke's end
 */
const PEN = Easing.bezier(0.3, 0.3, 0.16, 1);

interface Fmt {
  W: number;
  H: number;
  /** lockup width px */
  lockW: number;
  /** vertical centre of the lockup + tagline group */
  cy: number;
  tag: TypeSpec;
  tagLines: string[];
  /** gap from the lockup's bottom to the tagline's cap top, in clear-space units (>= 1) */
  gap: number;
}

const FORMATS: Record<StingFormat, Fmt> = {
  "16x9": {
    W: 1920,
    H: 1080,
    lockW: 600,
    cy: 540,
    tag: { size: 36, lh: 48, weight: 400, tracking: 0 },
    tagLines: ["Events for a more connected tomorrow."],
    gap: 1.0,
  },
  "9x16": {
    W: 1080,
    H: 1920,
    lockW: 720,
    // optical centre of the 9:16 safe area (no text in the top 220 / bottom 420 px)
    cy: 900,
    tag: { size: 56, lh: 68, weight: 400, tracking: -0.005 },
    tagLines: ["Events for a more", "connected tomorrow."],
    gap: 1.0,
  },
};

function layout(f: Fmt) {
  // primary lockup: vb 438.99 x 250.55 units; group = lockup + gap + tagline block
  const k = f.lockW / 438.99;
  const lockH = 250.55 * k;
  const clear = 51 * k;
  const gap = clear * f.gap;
  const capH = f.tag.size * 0.7;
  const tagH = capH + (f.tagLines.length - 1) * f.tag.lh;
  const groupH = lockH + gap + tagH;
  const top = Math.round(f.cy - groupH / 2);
  const place: LogoPlace = placeLogo("primary", { width: f.lockW, cx: f.W / 2, top, frameW: f.W, frameH: f.H });
  const tagBaseline = Math.round(top + lockH + gap + capH);
  return { place, tagBaseline };
}

// ------------------------------------------------------------------ the sprouts (pen paths along the master centre lines)

const LEN = Object.fromEntries(GEOMETRY.strokes.map((s) => [s.id, s.len])) as Record<string, number>;
/** where the h arch meets the stem, as a fraction of the stem (top -> bottom) */
const H_JOIN = (113.59 - 12.37) / (143.73 - 12.37);

/** stroke ranges for letter `id` at pen progress u (0..1 along the letter's whole pen path) */
function sproutStrokes(id: DotId, u: number, p: Pose) {
  if (id === "P") {
    // from just above the P dot, up the stem and round the bowl
    p.strokes.P = [0, u];
  } else if (id === "h") {
    // back over the arch from its terminal (above the h dot) to the stem, then the stem grows both ways from the join
    const up = H_JOIN * LEN["h-stem"], down = (1 - H_JOIN) * LEN["h-stem"];
    const L = LEN["h-arch"] + up;
    const d = u * L;
    const a = Math.min(d, LEN["h-arch"]) / LEN["h-arch"];
    p.strokes["h-arch"] = [1 - a, 1];
    const e = Math.max(0, d - LEN["h-arch"]);
    p.strokes["h-stem"] = [H_JOIN - Math.min(e, up) / LEN["h-stem"], H_JOIN + Math.min(e * (down / up) * 1.6, down) / LEN["h-stem"]];
    if (e <= 0) p.strokes["h-stem"] = [H_JOIN, H_JOIN];
  } else {
    // bottom bar leftwards out of the E dot, round the bowl, the middle bar, then the top bar from its right end
    // the top bar sets off as the pen rounds into the middle bar, so the two finish together
    const lead = 0.72 * LEN["E-bowl"];
    const L = lead + LEN["E-top"];
    const d = u * L;
    const b = Math.min(1, d / LEN["E-bowl"]);
    p.strokes["E-bowl"] = [1 - b, 1];
    const t = Math.min(1, Math.max(0, d - lead) / LEN["E-top"]);
    p.strokes["E-top"] = [1 - t, 1];
  }
}

/**
 * The wordmark's reveal band (primary lockup units). The kit's own clip only trims above the word, so a rise from
 * below would pop on in one frame; the sting adds the line under the word: a clip whose bottom sits just under the
 * descender, and a rise that starts one full band low so the word is entirely hidden until it moves.
 */
const WORD_INK_BOTTOM = 250.55; // baseline 238.27 + descender 31.43 x 0.39066
const WORD_MASK_BOTTOM = WORD_INK_BOTTOM + 2;
const WORD_RISE = WORD_MASK_BOTTOM - (238.27 - 102.86 * 0.39066) + 2; // mask bottom to ascender top, plus a hair

/** the sting's pose at `frame` (logo units) */
export function stingPose(frame: number, fps: number, dropFromUnits: number): Pose {
  const p = restPose();
  for (const s of GEOMETRY.strokes) p.strokes[s.id] = [0, 0];
  (["P", "h", "E"] as DotId[]).forEach((id, i) => {
    // fall + land (brand physics, logo units)
    const q = dropLand((frame - TL.beats[i]) / fps, { unit: 1, fromPx: dropFromUnits, h1: DROP.h1, e: DROP.e });
    let sx = q.sx, sy = q.sy;
    // sprout: anticipation squash into the baseline, then a recoil stretch as the stroke leaves, settle
    const [S, dur] = TL.sprout[id];
    const sq = keys(frame, [
      [S - 5, 0],
      [S, 0.17, "pulse"],
      [S + 4, -0.1, "arrive"],
      [S + 11, 0.03, "pulse"],
      [S + 16, 0, "pulse"],
    ]);
    if (frame >= S - 5) {
      sx *= 1 + 0.75 * sq;
      sy *= 1 - sq;
    }
    p.dots[id] = { x: 0, y: q.y, sx, sy, o: q.o };
    sproutStrokes(id, PEN(clamp01((frame - S) / dur)), p);
  });
  // E dot sign-off: anticipation squash, swell to 1.2 from the baseline, settle
  if (frame >= TL.pulse - 5) {
    const sq = keys(frame, [
      [TL.pulse - 5, 0],
      [TL.pulse, 0.12, "pulse"],
      [TL.pulse + 5, 0, "arrive"],
    ]);
    const sc = keys(frame, [
      [TL.pulse - 1, 1],
      [TL.pulse + 7, 1.2, "arrive"],
      [TL.pulse + 21, 1, "pulse"],
    ]);
    const e = p.dots.E;
    p.dots.E = { ...e, sx: e.sx * (1 + 0.75 * sq) * sc, sy: e.sy * (1 - sq) * sc };
  }
  // wordmark: rises from behind its line (masked at WORD_MASK_BOTTOM by the caller), starting fully hidden below it
  const wu = prog(frame, TL.word[0], TL.word[1] - TL.word[0], "enter");
  p.word = { y: WORD_RISE * (1 - wu), o: frame >= TL.word[0] ? 1 : 0 };
  return p;
}

export const PheSting: React.FC<{ format?: StingFormat; muted?: boolean }> = ({ format = "16x9", muted = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();
  const f = FORMATS[format];
  const { place, tagBaseline } = layout(f);
  // the dots fall from just above the frame's top edge
  const dropFrom = (place.dot("P").y + place.dot("P").r + 30) / place.k;
  const pose = stingPose(frame, fps, dropFrom);

  // tagline, centred line by line
  const tagBlocks = f.tagLines.map((line, i) => {
    const w = measure(line, f.tag) - f.tag.tracking * f.tag.size;
    return layoutText([line], f.tag, Math.round(f.W / 2 - w / 2), tagBaseline + i * f.tag.lh);
  });

  return (
    <AbsoluteFill style={{ background: C.warm, fontFamily: FONT_STACK }}>
      <svg width={f.W} height={f.H} viewBox={`0 0 ${f.W} ${f.H}`} style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
        <defs>
          <clipPath id="phe-sting-wordline" clipPathUnits="userSpaceOnUse">
            <rect x={-f.W} y={-f.H * 4} width={f.W * 3} height={f.H * 4 + place.y + WORD_MASK_BOTTOM * place.k} />
          </clipPath>
        </defs>
        <g clipPath="url(#phe-sting-wordline)">
          <PheLogo place={place} pose={pose} />
        </g>
        {tagBlocks.map((lay, i) => (
          <TextBlock key={i} layout={lay} frame={frame} color={C.violet} reveal={{ start: TL.tag + i * TL.tagStagger, dur: TL.tagDur, by: "line", ease: EASE.enter }} />
        ))}
      </svg>
      {muted ? null : <Html5Audio src={staticFile("purplehat/films/sting/sting.wav")} />}
    </AbsoluteFill>
  );
};

export const PheSting16x9: React.FC<{ muted?: boolean }> = ({ muted }) => <PheSting format="16x9" muted={muted} />;
export const PheSting9x16: React.FC<{ muted?: boolean }> = ({ muted }) => <PheSting format="9x16" muted={muted} />;
export const STING_DURATION = DURATION;
export const STING_FPS = FPS;
