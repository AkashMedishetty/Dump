import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { C, DISPLAY, EASE, MONO, SAFE } from "./theme";
import { CueLabel, Grain } from "./Chrome";
import { CUES } from "./timing";
import { MONTAGE, SLOT } from "./timing30";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const pad = (n: number) => String(n).padStart(2, "0");
const WORDS = ["Design", "Websites", "Activations", "Experiential", "Production", "Management", "Conferences", "MICE", "Corporate", "Weddings"];
const BG = [C.ink, C.violet, C.paper, C.ink, C.paper, C.violet, C.ink, C.paper, C.violet, C.ink];

const tag = (fg: string, bg: string) =>
  ({
    position: "absolute",
    left: SAFE.left,
    top: 1418,
    padding: "12px 18px",
    background: bg,
    color: fg,
    fontFamily: MONO,
    fontWeight: 700,
    fontSize: 26,
    letterSpacing: "0.14em",
  }) as const;

// 22–26 s: the whole show at once. Every eighth note is a cut: a service name, full width,
// or a frame from PurpleHat's own floor. The riser runs underneath into GO.
export const Montage: React.FC<{ globalFrame: number }> = ({ globalFrame }) => {
  const m = useCurrentFrame();
  const k = Math.min(MONTAGE.length - 1, Math.floor(m / SLOT));
  const s = m - k * SLOT;
  const pop = interpolate(s, [0, SLOT], [1.12, 1], { easing: EASE.out, ...clamp });
  const slot = MONTAGE[k];
  if (slot.k === "p") {
    return (
      <AbsoluteFill style={{ background: C.ink }}>
        <Img
          src={staticFile(slot.src)}
          style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${pop})`, filter: "contrast(1.08) saturate(0.9)" }}
        />
        <div style={tag(C.paper, C.ink)}>{slot.caption}</div>
        <CueLabel text="ALL CUES" dark globalFrame={globalFrame} />
      </AbsoluteFill>
    );
  }
  const bg = BG[slot.i];
  const fg = bg === C.paper ? C.ink : C.paper;
  const word = WORDS[slot.i];
  const size = Math.min(420, Math.floor(1000 / (word.length * 0.58)));
  return (
    <AbsoluteFill style={{ background: bg, alignItems: "center", justifyContent: "center" }}>
      <div
        style={{
          fontFamily: DISPLAY,
          fontWeight: 800,
          fontSize: size,
          letterSpacing: "-0.05em",
          lineHeight: 0.9,
          color: fg,
          transform: `scale(${pop})`,
        }}
      >
        {word}
      </div>
      <div style={tag(fg, "transparent")}>{`CUE ${pad(slot.i + 1)} · ${CUES[slot.i].label}`}</div>
      <CueLabel text="ALL CUES" dark={bg !== C.paper} globalFrame={globalFrame} />
      <Grain dark={bg !== C.paper} />
    </AbsoluteFill>
  );
};
