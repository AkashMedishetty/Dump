import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Inks, printFrame, tint } from "./riso";
import { PH, PW, SCENES, word } from "./scenes";

/** Film 2 — Run-of-show in riso (Event management). R22's riso poster world × R27/R2 Swiss rules: a show day, cue by
 *  cue, each cue a poster that prints itself on the beat. 10 cues × 4 s + the v6 mark (8.5 s) = 48.5 s at 30 fps. */
export const ROS_FPS = 30;
const CUE = 4;
const B = 0.5; // 120 BPM
const PRINT_S = SCENES.length * CUE;
const pr = (t: number, a: number, b: number) => Math.max(0, Math.min(1, (t - a) / (b - a)));
export const ROS_FRAMES = Math.round((PRINT_S + 8) * ROS_FPS);
const MONO = 'Menlo, "JetBrains Mono", monospace';
const HUD = SCENES.filter((s) => s.hud);

function layout(W: number, H: number) {
  if (H > W) return { s: 1.0, x: 40, y: 300 }; // portrait: cue strip above, timecode below
  return { s: 0.82, x: 560, y: 28 }; // landscape: cue list left, timecode right
}

const Print: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const ref = useRef<HTMLCanvasElement>(null);
  const t = Math.floor((frame / fps) * 15) / 15; // on twos: the print holds each image for two frames
  const i = Math.min(SCENES.length - 1, Math.floor(t / CUE));
  const lt = t - i * CUE;
  useLayoutEffect(() => {
    const c = ref.current!;
    const L = layout(W, H);
    const portrait = H > W;
    printFrame(
      c,
      (ink: Inks) => {
        // the poster
        for (const g of Object.values(ink)) g.setTransform(L.s, 0, 0, L.s, L.x, L.y);
        SCENES[i].draw(ink, lt, B);
        // R22 band wipe across the cut: a pink ruled band sweeps down through the change of cue
        const into = lt < 0.3 ? 0.5 + lt / 0.6 : lt > CUE - 0.3 ? (lt - (CUE - 0.3)) / 0.6 : -1;
        if (into >= 0 && i > 0) {
          const y = -260 + into * (PH + 520);
          ink.p.fillStyle = "#000";
          ink.p.fillRect(0, y, PW, 260);
          ink.k.fillRect(0, y - 10, PW, 10);
          ink.k.fillRect(0, y + 260, PW, 10);
          for (let r = 1; r < 4; r++) ink.k.fillRect(0, y + r * 65, PW, 2);
        }
        // poster frame (registration marks at the corners, as on a print)
        ink.k.lineWidth = 3;
        for (const [cx, cy] of [[-20, -20], [PW + 20, -20], [-20, PH + 20], [PW + 20, PH + 20]]) {
          ink.k.beginPath();
          ink.k.arc(cx, cy, 12, 0, Math.PI * 2);
          ink.k.moveTo(cx - 22, cy);
          ink.k.lineTo(cx + 22, cy);
          ink.k.moveTo(cx, cy - 22);
          ink.k.lineTo(cx, cy + 22);
          ink.k.stroke();
        }
        // the Swiss cue sheet around it, in black ink
        for (const g of Object.values(ink)) g.setTransform(1, 0, 0, 1, 0, 0);
        const k = ink.k;
        const prog = (t + 0.0001) / PRINT_S;
        if (portrait) {
          word(k, "RUN OF SHOW · DAY 01", 40, 90, 44, { weight: 800, track: 2 });
          word(k, "PURPLEHAT EVENTS — EVENT MANAGEMENT", 40, 140, 22, { font: MONO, weight: 700 });
          HUD.forEach((s, j) => {
            const x = 40 + j * 111;
            const on = s === SCENES[i];
            if (on) {
              ink.v.fillStyle = "#000";
              ink.v.fillRect(x - 6, 180, 104, 70);
            }
            word(k, s.time, x, 212, 24, { font: MONO, weight: 700 });
            word(k, s.cue.split(" ")[0], x, 240, 16, { font: MONO, weight: 400 });
          });
          if (SCENES[i].time) word(k, SCENES[i].time, 40, 1790, 150, { outline: 5 });
          word(k, SCENES[i].cue, 520, 1700, 44, { weight: 800 });
          word(k, SCENES[i].hud ? `CUE ${String(HUD.indexOf(SCENES[i]) + 1).padStart(2, "0")} / ${HUD.length}` : "PURPLEHAT EVENTS", 520, 1750, 22, { font: MONO, weight: 700 });
          k.fillRect(40, 1840, 1000 * prog, 10);
          k.fillRect(40, 1855, 1000, 2);
        } else {
          word(k, "RUN OF SHOW", 60, 110, 64, { weight: 800, track: 2 });
          word(k, "DAY 01 · HALL A", 60, 150, 22, { font: MONO, weight: 700 });
          HUD.forEach((s, j) => {
            const y = 250 + j * 82;
            const on = s === SCENES[i];
            if (on) {
              ink.v.fillStyle = "#000";
              ink.v.fillRect(50, y - 46, 440, 70);
            }
            word(k, s.time, 66, y, 34, { font: MONO, weight: 700 });
            word(k, s.cue, 200, y, 30, { weight: on ? 800 : 500 });
          });
          word(k, "PURPLEHAT EVENTS — EVENT MANAGEMENT", 60, 1040, 18, { font: MONO, weight: 700 });
          if (SCENES[i].time) word(k, SCENES[i].time, 1440, 300, 140, { outline: 5 });
          word(k, SCENES[i].cue, 1440, 380, 40, { weight: 800 });
          word(k, SCENES[i].hud ? `CUE ${String(HUD.indexOf(SCENES[i]) + 1).padStart(2, "0")} / ${HUD.length}` : "PURPLEHAT EVENTS", 1440, 425, 20, { font: MONO, weight: 700 });
          ink.p.fillStyle = tint(ink.p, "p", 0.5);
          ink.p.fillRect(1440, 470, 420 * prog, 30);
          k.fillRect(1440, 505, 420, 2);
        }
      },
      { seed: 100 + i * 17, frame: Math.floor(t * 15), mis: 3.2, jitter: 1.2 },
    );
  }, [i, lt, t, W, H]);
  return <canvas ref={ref} width={W} height={H} style={{ width: W, height: H }} />;
};

/** film 2's own ending: the press prints the PurpleHat lockup, one ink per pass (violet, then pink, then black),
 *  each pass a roller sweeping down the sheet; the misregistration settles as the last pass lands */
const PressEnding: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const ref = useRef<HTMLCanvasElement>(null);
  const t = Math.floor((frame / fps) * 15) / 15;
  useLayoutEffect(() => {
    const portrait = H > W;
    const fs = portrait ? W * 0.11 : W * 0.065;
    const cx = W / 2;
    const my = H / 2 - fs * 1.2;
    const passes = [pr(t, 0.2, 1.3), pr(t, 1.5, 2.6), pr(t, 2.8, 3.9)];
    const clipTo = (g: CanvasRenderingContext2D, k: number) => {
      g.beginPath();
      g.rect(0, 0, W, H * passes[k]);
      g.clip();
    };
    printFrame(
      ref.current!,
      (ink: Inks) => {
        // pass 1 — violet: the four petals (v6 geometry, rotated 45°)
        const a = fs * 0.85;
        const gap = fs * 0.09;
        const petal = (g: CanvasRenderingContext2D, i: number) => {
          const [sx, sy] = [[-1, -1], [1, -1], [1, 1], [-1, 1]][i];
          const x0 = sx < 0 ? -a - gap / 2 : gap / 2;
          const y0 = sy < 0 ? -a - gap / 2 : gap / 2;
          const ox = x0 + (sx > 0 ? a : 0), oy = y0 + (sy > 0 ? a : 0);
          const ix = x0 + (sx > 0 ? 0 : a), iy = y0 + (sy > 0 ? 0 : a);
          g.save();
          g.translate(cx, my);
          g.rotate(Math.PI / 4);
          g.beginPath();
          g.rect(x0, y0, a, a);
          g.clip();
          g.beginPath();
          g.arc(ox, oy, a, 0, Math.PI * 2);
          g.clip();
          g.beginPath();
          g.arc(ix, iy, a, 0, Math.PI * 2);
          g.fill();
          g.restore();
        };
        ink.v.save();
        clipTo(ink.v, 0);
        ink.v.fillStyle = "#000";
        [0, 2, 3].forEach((i) => petal(ink.v, i));
        ink.v.restore();
        // pass 2 — pink: the accent petal as a light tint (pink over paper reads lilac next to the violet)
        ink.p.save();
        clipTo(ink.p, 1);
        ink.p.fillStyle = tint(ink.p, "p", 0.35);
        petal(ink.p, 1);
        ink.v.save();
        clipTo(ink.v, 1);
        ink.v.fillStyle = tint(ink.v, "v", 0.4);
        petal(ink.v, 1);
        ink.v.restore();
        ink.p.restore();
        // pass 3 — black: the wordmark and the line beneath
        ink.k.save();
        clipTo(ink.k, 2);
        const by = H / 2 + fs * 0.95;
        ink.k.font = `700 ${fs}px "Avenir Next", Avenir, sans-serif`;
        const w1 = ink.k.measureText("PurpleHat").width;
        ink.k.font = `400 ${fs}px "Avenir Next", Avenir, sans-serif`;
        const w2 = ink.k.measureText("Events").width;
        const x0 = cx - (w1 + fs * 0.25 + w2 + fs * 0.25) / 2;
        ink.k.font = `700 ${fs}px "Avenir Next", Avenir, sans-serif`;
        ink.k.fillText("PurpleHat", x0, by);
        ink.k.font = `400 ${fs}px "Avenir Next", Avenir, sans-serif`;
        ink.k.fillText("Events", x0 + w1 + fs * 0.25, by);
        ink.k.restore();
        ink.v.save();
        clipTo(ink.v, 2);
        ink.v.fillStyle = "#000";
        ink.v.beginPath();
        ink.v.arc(x0 + w1 + fs * 0.25 + w2 + fs * 0.12, by - fs * 0.07, fs * 0.075, 0, Math.PI * 2);
        ink.v.fill();
        ink.v.restore();
        if (t > 4.4) {
          ink.k.font = `700 ${portrait ? 26 : 22}px Menlo, monospace`;
          ink.k.textAlign = "center";
          ink.k.fillText("EVENT MANAGEMENT · PURPLEHATEVENTS.IN", cx, by + fs * 0.9);
          ink.k.textAlign = "left";
        }
        // the roller: a dark bar riding the current pass
        const live = passes.findIndex((p) => p > 0 && p < 1);
        if (live >= 0) {
          const y = H * passes[live];
          ink.k.fillRect(0, y - 6, W, 12);
        }
      },
      { seed: 900, frame: Math.floor(t * 15), mis: 3.2 * (1 - pr(t, 3.9, 4.6)) + 0.6, jitter: 1.0 * (1 - pr(t, 3.9, 4.6)) },
    );
  }, [t, W, H]);
  return <canvas ref={ref} width={W} height={H} style={{ width: W, height: H }} />;
};

export const RunOfShow: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#f2ede2" }}>
      <svg width="0" height="0" style={{ position: "absolute" }}>
        <filter id="riso-rough" x="-2%" y="-2%" width="104%" height="104%">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={3} result="n" />
          <feDisplacementMap in="SourceGraphic" in2="n" scale={2.2} xChannelSelector="R" yChannelSelector="G" />
        </filter>
      </svg>
      <Sequence durationInFrames={Math.round(PRINT_S * fps)}>
        <Print />
      </Sequence>
      <Sequence from={Math.round(PRINT_S * fps)}>
        <PressEnding />
      </Sequence>
      {!muted && <Audio src={staticFile("series/ros_score.wav")} />}
    </AbsoluteFill>
  );
};
