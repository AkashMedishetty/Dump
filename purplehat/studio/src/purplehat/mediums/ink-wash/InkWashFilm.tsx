/**
 * PheMedium_ink_wash: "We compose experiences." as an ink hanging scroll (9:16) and handscroll (16:9).
 *
 * The painting is rasterised once per page (scene.ts -> raster.ts) into ink layers that know when the brush
 * touches each pixel; every frame then lets the ink bloom into the paper (composite.ts) under a slow camera.
 * The PhE strokes are brushed in the same ink, and the master-geometry mark (SVG, kit PheLogo) settles over
 * them as they dry. Sound is composed separately (score.py) and muxed after the render, so this is silent.
 */
import React, { useLayoutEffect, useMemo, useRef } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { PheLogo, placeLogo, restPose, type DotId, type LogoPlace } from "../../../phe/Logo";
import { drop as brandDrop } from "../../../phe/brand/phe-logo.js";
import { EASE, prog } from "../../../phe/motion";
import { Label, TextBlock, layoutText, usePheFont } from "../../../phe/Type";
import { endCardLayout, END_CARD_TAGLINE, END_CARD_URL } from "../../../phe/EndCard";
import { snap } from "../../../phe/Layout";
import { CanvasEmitter, type World } from "./raster";
import { compositeFrame } from "./composite";
import { buildVertical, buildWide, camU, MARK_STROKES, T, WORLD, type Layout } from "./scene";
import { birds } from "./birds";

export const INK_WASH_FRAMES = T.frames;
export const INK_WASH_FPS = T.fps;

type Fmt = "9x16" | "16x9";

/** end-card placement in frame px: the kit's end card for 9:16; a colophon to the left of the painting for 16:9 */
export function endPlacement(fmt: Fmt) {
  if (fmt === "9x16") {
    // the kit's end-card proportions, set lower so the painting keeps the top of the frame
    const L = endCardLayout();
    const place = placeLogo("primary", { width: 600, left: 90, top: 760 });
    const tagX = place.x + 0.75 * place.k;
    return { place, tagX, tagBase: snap(place.y + place.h + place.clear * 2.3 + 76 * 0.7), urlX: tagX, urlBase: L.urlBaseline, tagLines: [END_CARD_TAGLINE] };
  }
  const place = placeLogo("primary", { width: 560, left: 150, top: 286, frameW: 1920, frameH: 1080 });
  const tagX = place.x + 0.75 * place.k;
  return { place, tagX, tagBase: snap(place.y + place.h + place.clear * 2.1 + 76 * 0.7), urlX: tagX, urlBase: 1080 - 150, tagLines: [END_CARD_TAGLINE] };
}

const cache = new Map<Fmt, { world: World; layout: Layout }>();
function getWorld(fmt: Fmt, place: LogoPlace) {
  let hit = cache.get(fmt);
  if (!hit) {
    const probe = { W: WORLD[fmt].W, H: WORLD[fmt].H };
    const t0 = performance.now();
    const em = new CanvasEmitter(probe.W, probe.H);
    const logo = { x: place.x, y: place.y, k: place.k };
    const layout = fmt === "9x16" ? buildVertical(em, logo) : buildWide(em, logo);
    if (layout.W !== probe.W || layout.H !== probe.H) throw new Error(`ink-wash: world size mismatch ${layout.W}x${layout.H}`);
    const t1 = performance.now();
    hit = { world: em.finish(), layout };
    console.log(`ink-wash world ${fmt}: paint ${(t1 - t0).toFixed(0)} ms, read back ${(performance.now() - t1).toFixed(0)} ms`);
    cache.set(fmt, hit);
  }
  return hit;
}

const penInv = (frame: number, t0: number, dur: number) => prog(frame, t0, dur, EASE.pen);

const Film: React.FC<{ fmt: Fmt }> = ({ fmt }) => {
  const frame = useCurrentFrame();
  const ready = usePheFont();
  const { width, height, fps } = useVideoConfig();
  const ref = useRef<HTMLCanvasElement>(null);
  const E = useMemo(() => endPlacement(fmt), [fmt]);
  const place = E.place;
  const markDone = T.mark[1] + 4;
  const markInk = 1 - 0.7 * prog(frame, markDone, 22, EASE.pulse);

  useLayoutEffect(() => {
    const c = ref.current;
    if (!c || !ready) return;
    const { world, layout } = getWorld(fmt, place);
    const [cx, cy] = layout.cam(camU(frame));
    const ix = Math.floor(cx), iy = Math.floor(cy);
    const bw = width + 1, bh = height + 1;
    const buf = document.createElement("canvas");
    buf.width = bw;
    buf.height = bh;
    const bg = buf.getContext("2d")!;
    const img = bg.createImageData(bw, bh);
    compositeFrame(img.data, bw, bh, world, ix, iy, frame, { markInk });
    bg.putImageData(img, 0, 0);
    const g = c.getContext("2d")!;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.drawImage(buf, -(cx - ix), -(cy - iy));
    birds(g, frame, cx, cy, fmt);
    buf.width = buf.height = 1;
  }, [frame, ready, fmt, width, height, place, markInk]);

  // the mark: master geometry, drawn along its centre lines just behind the brush; dots land as the brush lifts
  const pose = restPose();
  for (const [id, t0, dur] of MARK_STROKES) pose.strokes[id as keyof typeof pose.strokes] = [0, penInv(frame, t0 + 3, dur)];
  (["P", "h", "E"] as DotId[]).forEach((id, i) => {
    const H = (place.dot(id).y + 80) / place.k;
    pose.dots[id] = brandDrop((frame - T.dots[i]) / fps, { H, fadeIn: false });
  });
  const wu = prog(frame, T.word, 14, "enter");
  pose.word = { y: 46 * (1 - wu), o: wu > 0 ? 1 : 0 };
  const showLogo = frame >= T.mark[0];
  const tag = layoutText(E.tagLines, "h2", E.tagX, E.tagBase);

  return (
    <AbsoluteFill style={{ background: C.warm, fontFamily: FONT_STACK }}>
      <canvas ref={ref} width={width} height={height} style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }} />
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} style={{ position: "absolute", inset: 0 }}>
        {showLogo ? <PheLogo place={place} pose={pose} /> : null}
        <TextBlock layout={tag} frame={frame} color={C.violet} reveal={{ start: T.tag, stagger: 4, dur: 14, by: "line" }} />
        <Label text={END_CARD_URL} x={E.urlX} baseline={E.urlBase} frame={frame} reveal={{ start: T.url, dur: 12 }} />
      </svg>
    </AbsoluteFill>
  );
};

export const PheMedium_ink_wash: React.FC = () => <Film fmt="9x16" />;
export const PheMedium_ink_wash_16x9: React.FC = () => <Film fmt="16x9" />;
