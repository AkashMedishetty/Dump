import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { fitText } from "@remotion/layout-utils";
import { F } from "../t8/fonts";
import { C, cl, inExpo, lerp, mix, outBack, outExpo, pr } from "../t8/theme";

/** Section 10 — the bookend (R24): the four-petal mark opens into a 3×3 grid of the reel's own shots, plays one bar,
 *  closes back into the mark, and the wordmark lands with the dot as its full stop. 4 s. */
type Tile = { src: string; kind: "v" | "i"; from?: number };
const tilesFor = (portrait: boolean): Tile[] => {
  const o = portrait ? "Portrait" : "Landscape";
  const f = portrait ? "portrait" : "landscape";
  return [
    { src: `reel/shots/hook_${f}.mp4`, kind: "v", from: 70 },
    { src: `reel/content/Orations-${o}.mp4`, kind: "v", from: 60 },
    { src: `reel/shots/desk_${f}.mp4`, kind: "v", from: 200 },
    { src: "reel/photos/p09.jpg", kind: "i" },
    { src: `reel/shots/hall_${f}.mp4`, kind: "v", from: 160 },
    { src: "reel/sites/tgasicon-2026-desktop.mp4", kind: "v", from: 60 },
    { src: "reel/content/standby-wall.mp4", kind: "v", from: 60 },
    { src: "reel/photos/p20.jpg", kind: "i" },
    { src: portrait ? "reel/sites/neurotrauma-2026-new-build-phone.mp4" : "reel/sites/neurotrauma-2026-new-build-desktop.mp4", kind: "v", from: 90 },
  ];
};

const A = 100;
const tilePath = (x: number, y: number, s: number, r: number[]) => {
  const [tl, tr, br, bl] = r;
  return `M ${x + tl} ${y} L ${x + s - tr} ${y} A ${tr} ${tr} 0 0 1 ${x + s} ${y + tr} L ${x + s} ${y + s - br} A ${br} ${br} 0 0 1 ${x + s - br} ${y + s} L ${x + bl} ${y + s} A ${bl} ${bl} 0 0 1 ${x} ${y + s - bl} L ${x} ${y + tl} A ${tl} ${tl} 0 0 1 ${x + tl} ${y} Z`;
};
const PETALS = [
  { sx: -1, sy: -1, r: [A, 0, A, 0] },
  { sx: 1, sy: -1, r: [0, A, 0, A] },
  { sx: 1, sy: 1, r: [A, 0, A, 0] },
  { sx: -1, sy: 1, r: [0, A, 0, A] },
];

const Mark: React.FC<{ s: number; rot: number; gap: number; colors: string[] }> = ({ s, rot, gap, colors }) => (
  <g transform={`rotate(${rot}) scale(${s})`}>
    {PETALS.map((p, i) => {
      const x = p.sx < 0 ? -A - gap / 2 : gap / 2;
      const y = p.sy < 0 ? -A - gap / 2 : gap / 2;
      return <path key={i} d={tilePath(x, y, A, p.r)} fill={colors[i]} />;
    })}
  </g>
);

export const Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const tiles = tilesFor(portrait);
  // timeline (s): 0–0.5 mark · 0.5–0.9 open · 0.9–2.6 grid plays · 2.6–3.0 close · 3.0–4.0 lockup
  const open = outExpo(pr(t, 0.45, 0.95));
  const close = inExpo(pr(t, 2.55, 2.95));
  const grid = open * (1 - close);
  const gap = 12;
  const cw = (W - gap * 4) / 3;
  const ch = (H - gap * 4) / 3;
  const markIn = outBack(pr(t, 0, 0.35), 1.8);
  const markS = (portrait ? 1.1 : 0.9) * (markIn * (1 - open) + close);
  const lock = pr(t, 2.95, 4);
  const bg = mix(C.ink, C.cream, outExpo(pr(t, 2.85, 3.2)));
  // after the close, the mark rises above the wordmark
  const markY = lerp(H / 2, H / 2 - (portrait ? 260 : 200), outExpo(pr(t, 3.0, 3.5)));
  const markFinal = lerp(1, portrait ? 0.95 : 0.8, outExpo(pr(t, 3.0, 3.5)));
  const word = "PurpleHat Events";
  const fs = Math.min(portrait ? 120 : 110, fitText({ text: word + ".", withinWidth: portrait ? W * 0.86 : W * 0.6, fontFamily: F.num, fontWeight: "800" }).fontSize);
  const chars = Math.floor(outExpo(pr(t, 3.1, 3.55)) * word.length);
  const dot = outBack(pr(t, 3.5, 3.75), 3);
  const rot = 45 * outExpo(pr(t, 0, 0.45)) + 45 * outExpo(pr(t, 2.9, 3.4));
  const petalCols = t < 2.9 ? [C.cream, C.purple, C.cream, C.cream] : [C.ink, C.purple, C.ink, C.ink];
  return (
    <AbsoluteFill style={{ background: bg, overflow: "hidden" }}>
      {/* the grid of the reel's own shots: centre first, then the ring */}
      {grid > 0.001 &&
        tiles.map((tile, i) => {
          const gx = i % 3;
          const gy = Math.floor(i / 3);
          const ring = gx === 1 && gy === 1 ? 0 : (gx === 1 || gy === 1 ? 1 : 2);
          const p = cl((grid - ring * 0.12) / (1 - ring * 0.12));
          const x = gap + gx * (cw + gap);
          const y = gap + gy * (ch + gap);
          const cx = lerp(W / 2 - cw / 2, x, p);
          const cy = lerp(H / 2 - ch / 2, y, p);
          const style: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover" };
          return (
            <div key={i} style={{ position: "absolute", left: cx, top: cy, width: cw, height: ch, borderRadius: lerp(cw / 2, 8, p), overflow: "hidden", transform: `scale(${p})`, opacity: cl(p * 2), background: C.ink2 }}>
              {tile.kind === "v" ? <OffthreadVideo src={staticFile(tile.src)} muted startFrom={tile.from ?? 0} style={style} /> : <Img src={staticFile(tile.src)} style={{ ...style, transform: `scale(${1.05 + 0.05 * t})` }} />}
            </div>
          );
        })}
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(${W / 2} ${markY}) scale(${markFinal})`}>{markS > 0.001 && <Mark s={markS} rot={rot} gap={14} colors={petalCols} />}</g>
      </svg>
      {/* wordmark with the dot as the full stop, and the address */}
      {lock > 0 && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", paddingTop: portrait ? 260 : 220 }}>
          <div style={{ fontFamily: F.num, fontWeight: 800, fontSize: fs, color: C.ink, letterSpacing: -fs * 0.03, display: "flex", alignItems: "baseline", whiteSpace: "pre" }}>
            {word.slice(0, chars)}
            <span style={{ display: "inline-block", width: fs * 0.2, height: fs * 0.2, borderRadius: fs, background: C.purple, marginLeft: fs * 0.06, transform: `scale(${dot})` }} />
          </div>
          <div style={{ fontFamily: F.mono, fontSize: portrait ? 26 : 24, letterSpacing: 6, color: C.ink, opacity: 0.6 * outExpo(pr(t, 3.6, 3.9)), marginTop: 26 }}>
            {portrait ? (
              <div style={{ textAlign: "center", lineHeight: 1.7 }}>
                EVENTS · MOTION · CONTENT · CODE
                <br />
                PURPLEHATEVENTS.IN
              </div>
            ) : (
              "EVENTS · MOTION · CONTENT · CODE — PURPLEHATEVENTS.IN"
            )}
          </div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};
