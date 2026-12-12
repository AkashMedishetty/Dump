import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { continueRender, delayRender, staticFile } from "remotion";
import { loadFont as loadDisplay } from "@remotion/google-fonts/InstrumentSerif";
import { loadFont as loadHand } from "@remotion/google-fonts/Kalam";
import { loadFont as loadBook } from "@remotion/google-fonts/Newsreader";
import { loadFont as loadMono } from "@remotion/google-fonts/SpaceMono";
import { BookRenderer } from "./bookRenderer";
import type { Fonts } from "./textures";

const display = loadDisplay("normal", { weights: ["400"], subsets: ["latin"] });
const hand = loadHand("normal", { weights: ["400"], subsets: ["latin"] });
const book = loadBook("normal", { weights: ["400"], subsets: ["latin"] });
const bookItalic = loadBook("italic", { weights: ["400"], subsets: ["latin"] });
const mono = loadMono("normal", { weights: ["400", "700"], subsets: ["latin"] });
export const BOOK_FONTS: Fonts = {
  display: `"${display.fontFamily}"`,
  hand: `"${hand.fontFamily}"`,
  book: `"${book.fontFamily}"`,
  mono: `"${mono.fontFamily}"`,
};

/** motion blur + AA: renders per frame, over half a frame at 60 fps (a 180° shutter) */
const SAMPLES = Number(process.env.REMOTION_SAMPLES ?? 4);
const SHUTTER = 0.5 / 60;

const loadImg = (src: string) =>
  new Promise<HTMLImageElement | null>((resolve) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = staticFile(src);
  });

/**
 * The prompt book at film time t (s), read through `clock` (film time → book time: the cold open, the rewind).
 * Hidden (and not rendered) when `active` is false.
 */
export const BookLayer: React.FC<{ t: number; frame: number; width: number; height: number; active: boolean; opacity?: number; clock?: (t: number) => number }> = ({
  t,
  clock = (x) => x,
  frame,
  width,
  height,
  active,
  opacity = 1,
}) => {
  const canvas = useRef<HTMLCanvasElement>(null);
  /** the WebGL canvas renders off-screen; each film frame is the average of SAMPLES renders across a 180° shutter */
  const gl = useRef<HTMLCanvasElement | null>(null);
  const engine = useRef<BookRenderer | null>(null);
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("building the book", { timeoutInMilliseconds: 120000 }));

  useEffect(() => {
    let cancelled = false;
    (async () => {
      await Promise.all([display.waitUntilDone(), hand.waitUntilDone(), book.waitUntilDone(), bookItalic.waitUntilDone(), mono.waitUntilDone()]);
      await Promise.all([
        document.fonts.load(`400 48px ${BOOK_FONTS.display}`),
        document.fonts.load(`400 48px ${BOOK_FONTS.hand}`),
        document.fonts.load(`400 48px ${BOOK_FONTS.book}`),
        document.fonts.load(`italic 400 48px ${BOOK_FONTS.book}`),
        document.fonts.load(`400 48px ${BOOK_FONTS.mono}`),
        document.fonts.load(`700 48px ${BOOK_FONTS.mono}`),
      ]);
      const [photo, stage, letters, badges, scan] = await Promise.all(
        ["book/photo.jpg", "book/p11.jpg", "book/p05.jpg", "book/p06.jpg", "book/p22.jpg"].map(loadImg),
      );
      if (cancelled || !canvas.current) return;
      const g = document.createElement("canvas");
      g.width = width;
      g.height = height;
      gl.current = g;
      const e = new BookRenderer(g, width, height);
      e.build(BOOK_FONTS, photo, { stage, letters, badges, scan });
      engine.current = e;
      setReady(true);
      continueRender(handle);
    })();
    return () => {
      cancelled = true;
    };
  }, [handle, width, height]);

  useLayoutEffect(() => {
    const e = engine.current;
    const ctx = canvas.current?.getContext("2d");
    if (!ready || !active || !e || !ctx || !gl.current) return;
    // more samples when book time runs fast (the rewind), so it smears instead of strobing
    const speed = Math.abs(clock(t + 1 / 240) - clock(t - 1 / 240)) * 120;
    const n = Math.min(28, Math.max(SAMPLES, Math.ceil(SAMPLES * speed)));
    for (let i = 0; i < n; i++) {
      e.render(clock(t + ((i + 0.5) / n - 0.5) * SHUTTER), frame * 32 + i);
      ctx.globalAlpha = 1 / (i + 1);
      ctx.drawImage(gl.current, 0, 0);
    }
    ctx.globalAlpha = 1;
  }, [ready, active, t, frame, clock]);

  return <canvas ref={canvas} width={width} height={height} style={{ position: "absolute", inset: 0, width, height, opacity: active ? opacity : 0 }} />;
};
