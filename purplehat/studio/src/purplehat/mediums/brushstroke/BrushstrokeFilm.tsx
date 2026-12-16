/**
 * PheMedium-brushstroke: "We compose experiences." written for brush and paper.
 *
 * A real moment, the stage of MBSE Summit 2025 (INCOSE India, PCCOE Pune), is repainted live on Warm White paper
 * by ~14,000 bristle brushstrokes in the four PhE inks: big violet washes first, then smaller and smaller brushes,
 * the LED wall picked out in Electric Blue, lights left as bare paper. The painting holds and breathes (boil on
 * fours). Then the strokes lift, ride a current, and regroup along the centre lines of the PhE mark in its own pen
 * order; blue strokes coil into the three dots. The master mark inks over the painted one, each painted dot
 * condenses into the clean dot on its beat, the wordmark and "We compose experiences." rise.
 *
 * See NOTES in videos-2027/brushstroke and tools/paint.py for the painter.
 */
import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { AbsoluteFill, Html5Audio, continueRender, delayRender, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { snap } from "../../../phe/Layout";
import { PheLogo, placeLogo, restPose, type LogoPlace, type DotId } from "../../../phe/Logo";
import { Label, TextBlock, layoutText, usePheFont } from "../../../phe/Type";
import { END_CARD_TAGLINE, END_CARD_URL } from "../../../phe/EndCard";
import { breathe, contactSquash, prog, settle, EASE } from "../../../phe/motion";
import { drawFrame, loadSprites, makePlan, PEN, type Orient, type Plan, type Sprites, type StrokeData } from "./engine";
import { T, TOTAL } from "./timeline";
import atlasSrc from "./brushes.png";
import toothSrc from "./tooth.png";
import scoreWav from "./score.wav";
import dataV from "./strokes-v.json";
import dataH from "./strokes-h.json";

export const BRUSH_FRAMES = TOTAL;

// ------------------------------------------------------------------ layouts per orientation

export function layout(o: Orient) {
  if (o === "v") {
    const place = placeLogo("primary", { width: 600, left: 90, top: 560 });
    const tagBaseline = snap(place.y + place.h + place.clear * 2.3 + 76 * 0.7);
    return {
      W: 1080, H: 1920, place,
      tag: ["We compose", "experiences."], tagX: place.x + 0.75 * place.k, tagBaseline,
      url: { x: place.x + 0.75 * place.k, baseline: snap(1920 - 420 - 56) },
      label: { x: 90, baselines: [1448, 1488] },
    };
  }
  const place = placeLogo("primary", { width: 560, left: 548, top: 236, frameW: 1920, frameH: 1080 });
  const tagBaseline = snap(place.y + place.h + place.clear * 2.0 + 76 * 0.7);
  return {
    W: 1920, H: 1080, place,
    tag: [END_CARD_TAGLINE], tagX: place.x + 0.75 * place.k, tagBaseline,
    url: { x: place.x + 0.75 * place.k, baseline: snap(1080 - 112) },
    label: { x: 96, baselines: [968, 1008] },
  };
}

const plans: Partial<Record<Orient, Plan>> = {};
function planFor(o: Orient, place: LogoPlace) {
  if (!plans[o]) plans[o] = makePlan((o === "v" ? dataV : dataH) as unknown as StrokeData, place);
  return plans[o]!;
}

// ------------------------------------------------------------------ the end card pose (master geometry only)

function markPose(frame: number, fps: number) {
  const pose = restPose();
  for (const [id, [a, b]] of Object.entries(PEN)) {
    const u = prog(frame, T.pen + a, b - a, EASE.pen);
    pose.strokes[id as keyof typeof pose.strokes] = [0, u];
  }
  const ids: DotId[] = ["P", "h", "E"];
  ids.forEach((id, i) => {
    const beat = T.dots[i];
    if (frame < beat) { pose.dots[id] = { x: 0, y: 0, sx: 1, sy: 1, o: 0 }; return; }
    const q = 0.34 * contactSquash(frame, beat, 4) + 0.3 * settle(frame, beat + 4, fps);
    const idle = T.dots[2] + 30 + i * 8;
    const k = frame > idle ? breathe(frame - idle, 2.4 * fps, 0.07) : 1;
    pose.dots[id] = { x: 0, y: 0, sx: (1 + 0.75 * q) * k, sy: (1 - q) * k, o: 1 };
  });
  const u = prog(frame, T.word, 14, "enter");
  pose.word = { y: 46 * (1 - u), o: u > 0 ? 1 : 0 };
  return pose;
}

// ------------------------------------------------------------------ the film

export const BrushstrokeFilm: React.FC<{ orient: Orient; muted?: boolean; still?: "cover" }> = ({ orient, muted = false, still }) => {
  const frame0 = useCurrentFrame();
  const { fps } = useVideoConfig();
  const frame = still === "cover" ? 228 : frame0;
  const fontOK = usePheFont();
  const L = useMemo(() => layout(orient), [orient]);
  const plan = useMemo(() => planFor(orient, L.place), [orient, L.place]);
  const data = (orient === "v" ? dataV : dataH) as unknown as StrokeData;
  const ref = useRef<HTMLCanvasElement>(null);
  const [sprites, setSprites] = useState<Sprites | null>(null);
  const [handle] = useState(() => delayRender("brushstroke sprites"));
  useEffect(() => {
    loadSprites(atlasSrc, toothSrc, data.inks).then((s) => { setSprites(s); continueRender(handle); });
  }, [data.inks, handle]);
  useLayoutEffect(() => {
    const c = ref.current;
    if (!c || !sprites) return;
    const ctx = c.getContext("2d")!;
    drawFrame(ctx, plan, sprites, frame, C.warm, { still: still === "cover" });
  }, [frame, plan, sprites, still]);

  const showMark = frame >= T.pen;
  const pose = markPose(frame, fps);
  const tag = layoutText(L.tag, "h2", L.tagX, L.tagBaseline);
  const vb = `0 0 ${L.W} ${L.H}`;
  return (
    <AbsoluteFill style={{ background: C.warm, fontFamily: FONT_STACK }}>
      <canvas ref={ref} width={L.W} height={L.H} style={{ position: "absolute", inset: 0, width: L.W, height: L.H }} />
      <svg width={L.W} height={L.H} viewBox={vb} style={{ position: "absolute", inset: 0 }}>
        {fontOK ? (
          <g>
            <Label text="MBSE Summit 2025" x={L.label.x} baseline={L.label.baselines[0]} frame={frame} reveal={{ start: T.labelIn, dur: 14 }} exit={{ start: T.labelOut, dur: 10 }} />
            <Label text="INCOSE India · PCCOE Pune" x={L.label.x} baseline={L.label.baselines[1]} frame={frame} color={C.ink} reveal={{ start: T.labelIn + 4, dur: 14 }} exit={{ start: T.labelOut + 2, dur: 10 }} />
          </g>
        ) : null}
        {showMark ? <PheLogo place={L.place} pose={pose} /> : null}
        {fontOK ? <TextBlock layout={tag} frame={frame} color={C.violet} reveal={{ start: T.tag, stagger: 3, dur: 13, by: "line" }} /> : null}
        {fontOK ? <Label text={END_CARD_URL} x={L.url.x} baseline={L.url.baseline} frame={frame} reveal={{ start: T.url, dur: 12 }} /> : null}
      </svg>
      {!muted && !still ? <Html5Audio src={scoreWav} /> : null}
    </AbsoluteFill>
  );
};
