import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { BOOK_FONTS } from "./BookLayer";

/**
 * Titles in the book's own type: a mono cue label, the service in Instrument Serif, one line of real scope in the
 * book serif. Lines arrive one by one out of soft focus (the David Whyte move) and leave the same way.
 * Ink on the day desk; paper once the lamp is the only light.
 */
type Cue = { at: number; out: number; label: string; head: string; sub: string };
export const BOOK_TITLES: Cue[] = [
  { at: 2.55, out: 4.55, label: "CUE 00 · STANDBY", head: "It starts with a dot.", sub: "" },
  { at: 6.8, out: 9.1, label: "CUE 01 · DESIGN & BRANDING", head: "Design & branding", sub: "Identity, key art, print, wayfinding" },
  { at: 10.6, out: 12.85, label: "CUE 02 · WEBSITES, APPS & SOFTWARE", head: "Websites, apps\n& software", sub: "Platforms, registration, check-in" },
  { at: 14.4, out: 16.6, label: "CUE 03 · CONFERENCES & PCO", head: "Conferences & PCO", sub: "Registration, badges, abstracts, the room itself" },
  { at: 18.15, out: 20.35, label: "CUE 04 · MICE", head: "MICE", sub: "Meetings, incentive travel, stays and transfers" },
  { at: 21.9, out: 23.9, label: "CUE 05 · BRAND ACTIVATIONS", head: "Brand activations", sub: "Launches and crowds, drawn in" },
  { at: 25.0, out: 27.7, label: "CUE 06 · EXPERIENTIAL TECH", head: "Experiential tech", sub: "Projection mapping, installations, RFID, NFC" },
  { at: 29.4, out: 31.1, label: "CUE 07 · PRODUCTION", head: "Production", sub: "Stages, AV, LED walls, lighting, rigging" },
  { at: 31.65, out: 34.6, label: "CUE 08 · EVENT MANAGEMENT", head: "Event management", sub: "Planning, vendors, crew, show-calling" },
  { at: 36.3, out: 38.9, label: "CUE 09 · CORPORATE", head: "Corporate", sub: "Summits, town halls, annual days, awards" },
];

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const outCubic = (x: number) => 1 - Math.pow(1 - x, 3);
const inCubic = (x: number) => x * x * x;
const smooth = (x: number) => x * x * (3 - 2 * x);

const Line: React.FC<{ t: number; at: number; out: number; top: number; children: React.ReactNode; style: React.CSSProperties }> = ({ t, at, out, top, children, style }) => {
  const a = outCubic(pr(t, at, at + 0.75));
  const e = inCubic(pr(t, out, out + 0.4));
  const o = a * (1 - e);
  if (o <= 0.001) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 84,
        right: 84,
        top,
        opacity: o,
        filter: `blur(${(1 - a) * 10 + e * 6}px)`,
        transform: `translateY(${(1 - a) * 14 - e * 8}px)`,
        whiteSpace: "pre",
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** A pencil stroke drawn under the headline as it lands: one quick, slightly uneven line. */
const Stroke: React.FC<{ t: number; at: number; out: number; top: number; w: number; color: string }> = ({ t, at, out, top, w, color }) => {
  const d = outCubic(pr(t, at, at + 0.55));
  const e = inCubic(pr(t, out, out + 0.35));
  if (d <= 0 || e >= 1) return null;
  const L = w + 40;
  return (
    <svg style={{ position: "absolute", left: 80, top, overflow: "visible" }} width={w + 20} height={20}>
      <path
        d={`M 2 12 Q ${w * 0.3} 6 ${w * 0.55} 10 T ${w} 8`}
        fill="none"
        stroke={color}
        strokeWidth={5}
        strokeLinecap="round"
        strokeDasharray={L}
        strokeDashoffset={L * (1 - d)}
        opacity={0.9 * (1 - e)}
      />
    </svg>
  );
};

export const BookTitles: React.FC<{ t: number }> = ({ t }) => {
  // ink by day, paper under the lamp
  // the dot's dark stage (before the book) and the lamp-lit night both take paper-coloured type
  const night = smooth(pr(t, 23.9, 24.7));
  const ink = `rgb(${Math.round(36 + (244 - 36) * night)},${Math.round(33 + (239 - 33) * night)},${Math.round(29 + (230 - 29) * night)})`;
  const soft = night > 0.5 ? "rgba(244,239,230,0.72)" : "rgba(36,33,29,0.66)";
  // portrait: a fixed band under the book. Landscape: the clear desk at bottom-left, a little smaller, the block's
  // last line sitting the same distance off the bottom edge whatever its height.
  const { width, height } = useVideoConfig();
  const land = width > height;
  const k = land ? 0.74 : 1;
  const W = width / k;
  const Hk = height / k;
  const topOf = (c: Cue) => {
    if (!land) return 1300;
    const lines = c.head.split("\n").length;
    const block = 40 + lines * 112 + (c.sub ? 56 + 46 : 10);
    return Hk - 96 / k - block;
  };
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: Hk, transform: `scale(${k})`, transformOrigin: "0 0" }}>
      {BOOK_TITLES.map((c) => (land ? { ...c, head: c.head.replace("\n", " ") } : c)).filter((c) => t > c.at - 0.05 && t < c.out + 0.5).map((c) => {
        const TOP = topOf(c);
        return (
        <React.Fragment key={c.at}>
          <Line t={t} at={c.at} out={c.out} top={TOP} style={{ fontFamily: BOOK_FONTS.mono, fontSize: 24, letterSpacing: "0.26em", color: soft }}>
            {c.label}
          </Line>
          {c.head.split("\n").map((ln, i) => (
            <Line key={i} t={t} at={c.at + 0.16 + i * 0.1} out={c.out + 0.04} top={TOP + 40 + i * 112} style={{ fontFamily: BOOK_FONTS.display, fontSize: 104, lineHeight: "112px", letterSpacing: "-0.01em", color: ink }}>
              {ln}
            </Line>
          ))}
          <Stroke t={t} at={c.at + 0.42} out={c.out} top={TOP + 40 + c.head.split("\n").length * 112 - 4} w={Math.min(880, Math.max(...c.head.split("\n").map((l) => l.length)) * 43)} color={night > 0.5 ? "#2563EB" : "#2A0D6E"} />
          {c.sub && (
            <Line t={t} at={c.at + 0.36} out={c.out + 0.08} top={TOP + 168 + (c.head.split("\n").length - 1) * 112} style={{ fontFamily: BOOK_FONTS.book, fontSize: 34, color: soft }}>
              {c.sub}
            </Line>
          )}
        </React.Fragment>
        );
      })}
      </div>
    </AbsoluteFill>
  );
};
