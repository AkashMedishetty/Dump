/**
 * PheWeek-01 — "2027. Standby... GO." A riso gig-poster run, printed live in four inks (cool grey, violet,
 * Electric Blue, Night Ink) by the press from mediums/riso/press.ts.
 *
 * Each frame is a fresh print (paper and drum jitter re-seed on twos). Sheets come off the press on the beat
 * (120 bpm) and land on the stack a little askew; the last one lands square, in register, with the PhE mark.
 * Sound: score.wav (score.py, numpy) is played here so the composition renders with sound; `muted` drops it.
 */
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, Html5Audio, useCurrentFrame } from "remotion";
import { usePheFont } from "../../../phe/Type";
import { EASE } from "../../../phe/motion";
import { PAPER, Press } from "../../mediums/riso/press";
import { drawSheet, feedAt, sheetAt, SKEW, FRAMES, FPS, type SheetId } from "./sheets";
import scoreWav from "./score.wav";

export const WEEK01_FRAMES = FRAMES;
export const WEEK01_FPS = FPS;
const W = 1080, H = 1920;
/** the paper stack under the sheets (a shade under the stock) */
const STACK = "#E6E1D6";

let press: Press | null = null;
const bufs: HTMLCanvasElement[] = [];
const buf = (i: number) => {
  while (bufs.length <= i) {
    const c = document.createElement("canvas");
    c.width = W;
    c.height = H;
    bufs.push(c);
  }
  return bufs[i];
};
function printSheet(sheet: SheetId, f: number, into: HTMLCanvasElement) {
  if (!press) press = new Press(W, H);
  press.begin();
  const st = drawSheet(press, sheet, f);
  press.print(into.getContext("2d")!, st.off, st.seed);
}
/** lay a printed sheet on the tray: rotated about its centre, shifted, with a faint cut-edge line on the leading edge */
function lay(out: CanvasRenderingContext2D, src: HTMLCanvasElement, rot: number, dx: number, dy: number, edge: boolean) {
  out.save();
  out.translate(W / 2 + dx, H / 2 + dy);
  out.rotate(rot);
  out.translate(-W / 2, -H / 2);
  out.drawImage(src, 0, 0);
  if (edge) {
    out.fillStyle = "rgba(26,16,51,0.14)";
    out.fillRect(-20, -1, W + 40, 2);
    out.fillRect(-1, 0, 1.5, H);
    out.fillRect(W - 0.5, 0, 1.5, H);
  }
  out.restore();
}

export const Week01: React.FC<{ muted?: boolean }> = ({ muted = false }) => {
  const frame = useCurrentFrame();
  const font = usePheFont();
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    const cv = ref.current;
    if (!cv || !font) return;
    const out = cv.getContext("2d")!;
    out.fillStyle = STACK;
    out.fillRect(0, 0, W, H);
    const feed = feedAt(frame);
    if (!feed) {
      const s = sheetAt(frame);
      printSheet(s, frame, buf(0));
      lay(out, buf(0), SKEW[s], 0, 0, SKEW[s] !== 0);
      return;
    }
    // the last print stays on the tray; the next sheet slides over it from the delivery end
    printSheet(feed.prev, frame, buf(0));
    lay(out, buf(0), SKEW[feed.prev], 0, 0, SKEW[feed.prev] !== 0);
    printSheet(feed.next, frame, buf(1));
    const e = EASE.arrive(Math.min(1, feed.u));
    const rot = SKEW[feed.next] + (1 - e) * 0.05;
    lay(out, buf(1), rot, (1 - e) * W * 0.04, (1 - e) * H * 1.04, true);
  }, [frame, font]);
  return (
    <AbsoluteFill style={{ backgroundColor: PAPER }}>
      <canvas ref={ref} width={W} height={H} style={{ width: W, height: H }} />
      {muted ? null : <Html5Audio src={scoreWav} />}
    </AbsoluteFill>
  );
};
