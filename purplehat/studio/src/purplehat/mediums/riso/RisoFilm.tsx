/**
 * PheMedium-riso: "We compose experiences." as a four-drum risograph poster run (9:16 and a 16:9 recomposition).
 *
 * Each frame is a fresh print: scene.ts draws coverage into ink masters, press.ts screens, misregisters and prints
 * them onto warm stock. Drawings move on twos, the paper and drum jitter re-seed every print, type prints in drum
 * passes on the beat (120 bpm = a sheet a beat). The score (score.py) is muxed after the render, so this is silent.
 */
import React, { useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { usePheFont } from "../../../phe/Type";
import { PAPER, Press, separatePhoto } from "./press";
import { EASE } from "../../../phe/motion";
import { drawFrame, feedAt, FPS, FRAMES, SHOTS, type Fmt, type Photos } from "./scene";

export const RISO_FRAMES = FRAMES;
export const RISO_FPS = FPS;

const SRC: Record<keyof Photos, { file: string; crop: [number, number, number, number] }> = {
  // crops (source px) chosen to read at chip size: the desk + delegates, the stage, the standee letters
  opai: { file: "purplehat/showreel/opai-desk.jpg", crop: [0, 120, 1100, 760] },
  mbse: { file: "purplehat/showreel/mbse-stage.jpg", crop: [170, 150, 940, 650] },
  anmpicon: { file: "purplehat/showreel/anmpicon-letters.jpg", crop: [0, 260, 960, 660] },
};

let photoCache: Photos | null = null;
let photoPromise: Promise<Photos> | null = null;
function loadPhotos(): Promise<Photos> {
  if (photoPromise) return photoPromise;
  const load = (src: string) =>
    new Promise<HTMLImageElement>((res, rej) => {
      const im = new Image();
      im.onload = () => res(im);
      im.onerror = () => rej(new Error(`riso: could not load ${src}`));
      im.src = staticFile(src);
    });
  photoPromise = Promise.all(
    (Object.keys(SRC) as (keyof Photos)[]).map(async (k) => {
      const im = await load(SRC[k].file);
      const [x, y, w, h] = SRC[k].crop;
      const outW = 680, outH = Math.round((680 * h) / w);
      return [k, separatePhoto(im, { x, y, w, h }, outW, outH)] as const;
    }),
  ).then((list) => {
    photoCache = Object.fromEntries(list) as Photos;
    return photoCache;
  });
  return photoPromise;
}
function usePhotos() {
  const [p, setP] = useState<Photos | null>(photoCache);
  const [handle] = useState(() => (photoCache ? null : delayRender("riso photos")));
  useLayoutEffect(() => {
    if (p) {
      if (handle !== null) continueRender(handle);
      return;
    }
    let live = true;
    loadPhotos().then((ph) => live && setP(ph));
    return () => {
      live = false;
    };
  }, [p, handle]);
  return p;
}

const presses = new Map<string, Press>();
const bufs = new Map<string, [HTMLCanvasElement, HTMLCanvasElement]>();
const getBufs = (W: number, H: number) => {
  const k = `${W}x${H}`;
  let b = bufs.get(k);
  if (!b) {
    const mk = () => {
      const c = document.createElement("canvas");
      c.width = W;
      c.height = H;
      return c;
    };
    b = [mk(), mk()];
    bufs.set(k, b);
  }
  return b;
};
const getPress = (W: number, H: number) => {
  const k = `${W}x${H}`;
  let p = presses.get(k);
  if (!p) {
    p = new Press(W, H);
    presses.set(k, p);
  }
  return p;
};

export const RisoFilm: React.FC<{ fmt: Fmt }> = ({ fmt }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const font = usePheFont();
  const photos = usePhotos();
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const cv = ref.current;
    if (!cv || !font || !photos) return;
    const P = getPress(width, height);
    const out = cv.getContext("2d")!;
    const feed = feedAt(frame);
    if (!feed) {
      P.begin();
      const st = drawFrame(P, frame, fmt, photos);
      P.print(out, st.off, st.seed);
      return;
    }
    // the last print stays on the tray; a fresh sheet slides over it (still blank but for its marks)
    const [a, b] = getBufs(width, height);
    P.begin();
    const st = drawFrame(P, frame, fmt, photos);
    P.print(a.getContext("2d")!, st.off, st.seed);
    P.begin();
    const st2 = drawFrame(P, SHOTS[feed.next][0] - 1, fmt, photos, feed.next);
    P.print(b.getContext("2d")!, st2.off, st2.seed);
    const e = EASE.arrive(Math.min(1, feed.u));
    const y = (1 - e) * height * 1.04, rot = (1 - e) * (fmt === "9x16" ? 0.05 : 0.035), x = (1 - e) * width * 0.04;
    out.drawImage(a, 0, 0);
    out.save();
    out.translate(width / 2 + x, height / 2 + y);
    out.rotate(rot);
    out.translate(-width / 2, -height / 2);
    out.drawImage(b, 0, 0);
    // the sheet's cut edge
    out.fillStyle = "rgba(26,16,51,0.16)";
    out.fillRect(-20, 0, width + 40, 2);
    out.restore();
  }, [frame, font, photos, width, height, fmt]);
  return (
    <AbsoluteFill style={{ backgroundColor: PAPER }}>
      <canvas ref={ref} width={width} height={height} style={{ width, height }} />
    </AbsoluteFill>
  );
};

export const PheMediumRiso: React.FC = () => <RisoFilm fmt="9x16" />;
export const PheMediumRisoWide: React.FC = () => <RisoFilm fmt="16x9" />;
