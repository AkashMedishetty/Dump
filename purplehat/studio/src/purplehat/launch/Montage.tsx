import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Dot, DotState, Key, Portal, along } from "./Dot";
import { FONT, K, expoOut, lerp, pr } from "./theme";

type Cut = { photo?: string; caption?: string; words?: string; bg?: string; fg?: string };
const CUTS: Cut[] = [
  { photo: "purplehat/showreel/opai-desk.jpg", caption: "OPAI 2025 · Hyderabad" },
  { words: "Six crafts.", bg: K.violet, fg: K.paper },
  { photo: "purplehat/showreel/mbse-stage.jpg", caption: "MBSE Summit 2025 · Pune" },
  { words: "One crew.", bg: K.paper, fg: K.ink },
  { photo: "purplehat/showreel/anmpicon-letters.jpg", caption: "ANMPICON 2025 · Hyderabad" },
  { words: "No seams.", bg: K.ink, fg: K.lilac },
  { photo: "purplehat/showreel/mbse-laminates.jpg", caption: "MBSE Summit 2025" },
  { photo: "purplehat/showreel/mbse-crew.jpg", caption: "Our crew, on the floor" },
  { photo: "purplehat/showreel/opai-scan.jpg", caption: "OPAI 2025 · check-in" },
  { words: "Since 2020.", bg: K.violet, fg: K.paper },
];
const CUT = 0.25;
const SPOTS = [
  [300, 1480],
  [790, 1380],
  [260, 1300],
  [800, 1470],
  [330, 1360],
  [760, 1300],
  [300, 1450],
  [780, 1390],
  [320, 1320],
  [540, 960],
] as const;

export const montageStart = (s: DotState) => s;
const keysFrom = (s: DotState): Key[] => [
  { t: 0, x: s.x, y: s.y, r: s.r },
  ...SPOTS.map(([x, y], k) => ({ t: (k + 1) * CUT - 0.02, x, y, r: k === 9 ? 20 : 18, hop: 160 })),
];

const Face: React.FC<{ c: Cut; lt: number }> = ({ c, lt }) => {
  if (c.photo) {
    const s = lerp(1.12, 1.02, expoOut(pr(lt, 0, 0.4)));
    return (
      <AbsoluteFill style={{ background: K.ink }}>
        <Img src={staticFile(c.photo)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${s})`, filter: "contrast(1.06) saturate(1.05)" }} />
        <AbsoluteFill style={{ background: "linear-gradient(to bottom, transparent 55%, rgba(14,11,26,0.65) 100%)" }} />
        <div style={{ position: "absolute", left: 90, top: 1160, fontFamily: FONT, fontWeight: 700, fontSize: 44, color: K.paper, letterSpacing: "-0.01em" }}>{c.caption}</div>
      </AbsoluteFill>
    );
  }
  const r = expoOut(pr(lt, 0.02, 0.2));
  return (
    <AbsoluteFill style={{ background: c.bg, alignItems: "center", justifyContent: "center" }}>
      <div style={{ overflow: "hidden", height: 190 }}>
        <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 150, lineHeight: "190px", letterSpacing: "-0.035em", color: c.fg, transform: `translateY(${(1 - r) * 190}px)` }}>{c.words}</div>
      </div>
    </AbsoluteFill>
  );
};

// 23.0–25.5 s: back to back, on the eighth note. The dot bounces across the cuts; each cut opens out of it.
export const Montage: React.FC<{ t: number; start: DotState }> = ({ t, start }) => {
  const keys = keysFrom(start);
  const at = (tt: number) => ({ ...along(keys, tt), glow: 0.5 });
  const k = Math.min(CUTS.length - 1, Math.floor(t / CUT));
  const lands = SPOTS.map((_, i) => (i + 1) * CUT - 0.02);
  const origin = (i: number) => (i === 0 ? start : along(keys, i * CUT));
  return (
    <AbsoluteFill>
      {[k - 1, k].map((i) => {
        if (i < 0) return null;
        const lt = t - i * CUT;
        const o = origin(i);
        return (
          <Portal key={i} p={pr(lt, 0, 0.12)} x={o.x} y={o.y} r0={o.r}>
            <Face c={CUTS[i]} lt={lt} />
          </Portal>
        );
      })}
      <Dot at={at} t={t} landings={lands} />
    </AbsoluteFill>
  );
};
