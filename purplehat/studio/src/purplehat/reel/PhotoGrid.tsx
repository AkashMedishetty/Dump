import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { F } from "../t8/fonts";
import { C, cl, inExpo, lerp, outExpo, pr, rng } from "../t8/theme";

export const PHOTOS = Array.from({ length: 22 }, (_, i) => `reel/photos/p${String(i + 1).padStart(2, "0")}.jpg`);

/** Section 9 — every tile a real moment: the grid fills on the beat (3×3 → 5×5), then collapses to the centre. 4 s. */
export const PhotoGrid: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const B = 0.5;
  // grid density steps on the downbeats: 3 → 4 → 5
  const n = t < 2 * B ? 3 : t < 4 * B ? 4 : 5;
  const cols = n;
  const rows = Math.round((n * H) / W);
  const gap = 10;
  const cw = (W - gap * (cols + 1)) / cols;
  const ch = (H - gap * (rows + 1)) / rows;
  const r = rng(n * 13);
  const collapse = inExpo(pr(t, 3.5, 4));
  const cx = W / 2;
  const cy = H / 2;
  const tiles = [];
  let k = 0;
  for (let y = 0; y < rows; y++)
    for (let x = 0; x < cols; x++) {
      const i = k++;
      const order = r();
      const stepStart = n === 3 ? 0 : n === 4 ? 2 * B : 4 * B;
      const pop = outExpo(pr(t, stepStart + order * 0.35, stepStart + order * 0.35 + 0.25));
      const px = gap + x * (cw + gap);
      const py = gap + y * (ch + gap);
      // collapse toward the centre tile
      const tx = lerp(px, cx - cw / 2, collapse);
      const ty = lerp(py, cy - ch / 2, collapse);
      const photo = PHOTOS[(i * 7 + n * 3) % PHOTOS.length];
      const push = 1.08 + 0.06 * Math.sin(t * 0.8 + i);
      tiles.push(
        <div
          key={`${n}-${i}`}
          style={{
            position: "absolute",
            left: tx,
            top: ty,
            width: cw,
            height: ch,
            overflow: "hidden",
            borderRadius: 6,
            transform: `scale(${0.6 + 0.4 * pop})`,
            opacity: cl(pop * 1.5) * (1 - collapse * 0.6),
            background: C.ink2,
          }}
        >
          <Img src={staticFile(photo)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${push})` }} />
          {/* brand duotone wash on every other tile */}
          {(i + n) % 3 === 0 && <div style={{ position: "absolute", inset: 0, background: C.purple, mixBlendMode: "color", opacity: 0.85 }} />}
        </div>,
      );
    }
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      {tiles}
      <AbsoluteFill style={{ justifyContent: "flex-end", padding: H > W ? "0 60px 120px" : "0 70px 60px", pointerEvents: "none" }}>
        <div style={{ background: C.ink, alignSelf: "flex-start", padding: "14px 20px", opacity: 1 - collapse }}>
          <div style={{ fontFamily: F.mono, fontSize: 22, letterSpacing: 5, color: C.lavender, fontWeight: 700 }}>ON THE GROUND</div>
          <div style={{ fontFamily: F.serif, fontStyle: "italic", fontSize: 58, color: C.cream, marginTop: 4 }}>OPAI · MBSE Summit · ANMPICON</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
