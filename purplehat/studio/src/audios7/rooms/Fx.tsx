import React, { createContext, useContext } from "react";
import { AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame } from "remotion";
import { GREEN } from "./timing";

export const Dim = createContext({ w: 1920, h: 1080 });
export const useDim = () => {
  const d = useContext(Dim);
  return { ...d, u: Math.min(d.w, d.h) / 1080, portrait: d.h > d.w };
};
export const ease = Easing.bezier(0.16, 1, 0.3, 1);
export const C = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const ramp = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], { ...C, easing: ease });
/** Opacity fades use a symmetric ease: the expo-out `ramp` dumps most of a fade into 2-3 frames and reads as a pop. */
export const fade = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], { ...C, easing: Easing.inOut(Easing.cubic) });
/** One house grade under every room, so the five rooms read as one film; rooms add only a small accent on top. */
export const HOUSE = "contrast(1.06) saturate(0.92) brightness(0.96)";

/**
 * A graded client photo with an authored camera move. Frame is relative to its Sequence unless `t` is given:
 * rooms that cut plates inside one Sequence must pass the plate's own local frame, or the move freezes after the first plate.
 */
export const Plate: React.FC<{
  src: string;
  dur: number;
  grade: string;
  zoom?: [number, number];
  drift?: [number, number];
  tint?: string;
  punch?: number;
  t?: number;
}> = ({ src, dur, grade, zoom = [1.05, 1.14], drift = [0, 0], tint, punch = 0, t }) => {
  const own = useCurrentFrame();
  const f = t ?? own;
  const p = interpolate(f, [0, dur], [0, 1], C);
  const z = zoom[0] + (zoom[1] - zoom[0]) * p + punch;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `translate(${drift[0] * (p - 0.5)}%, ${drift[1] * (p - 0.5)}%) scale(${z})`,
          filter: `${HOUSE} ${grade}`,
        }}
      />
      {tint ? <AbsoluteFill style={{ background: tint, mixBlendMode: "soft-light" }} /> : null}
    </AbsoluteFill>
  );
};

export const Grain: React.FC<{ amount?: number }> = ({ amount = 0.08 }) => {
  const f = useCurrentFrame();
  const id = `rg${f}`;
  return (
    <AbsoluteFill style={{ opacity: amount, mixBlendMode: "overlay", pointerEvents: "none" }}>
      <svg width="100%" height="100%">
        <filter id={id}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 89} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#${id})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{ k?: number }> = ({ k = 0.6 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 42%, rgba(0,0,0,${k}) 100%)` }} />
);

/** A lit truss section: two chords and the lacing between them. */
export const Truss: React.FC<{ len: number; thick: number; vertical?: boolean; glow?: number }> = ({ len, thick, vertical = true, glow = 1 }) => {
  const n = Math.ceil(len / thick);
  const lace = Array.from({ length: n }, (_, i) => `M${i * thick} 0 L${(i + 0.5) * thick} ${thick} L${(i + 1) * thick} 0`).join(" ");
  return (
    <svg
      width={vertical ? thick : len}
      height={vertical ? len : thick}
      viewBox={`0 0 ${len} ${thick}`}
      preserveAspectRatio="none"
      style={{ overflow: "visible", filter: `drop-shadow(0 0 ${12 * glow}px ${GREEN}) drop-shadow(0 0 ${40 * glow}px rgba(135,190,69,0.5))` }}
    >
      <g transform={vertical ? `rotate(90 ${thick / 2} ${thick / 2})` : undefined} stroke="#e9f5dc" strokeWidth={2.2} fill="none">
        <path d={`M0 1 L${len} 1 M0 ${thick - 1} L${len} ${thick - 1}`} strokeWidth={3.4} />
        <path d={lace} />
      </g>
    </svg>
  );
};

/**
 * Transition from the craft. Wraps the INCOMING scene; `p` runs 0 to 1 over the transition.
 * truss: a lit truss line wipes across; beam: moving-light beams sweep and flash;
 * bloom: crowd light blooms to gold and opens on the next room; led: the frame re-builds pixel by pixel like an LED wall.
 */
export const Reveal: React.FC<{ kind: "truss" | "beam" | "bloom" | "led" | "whip" | "flare"; p: number; children: React.ReactNode }> = ({ kind, p, children }) => {
  const { w, h, u } = useDim();
  if (p >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
  if (kind === "whip") {
    // Whip pan: the next room arrives from the right on an expo-out; CameraMotionBlur (Rooms.tsx) smears it.
    const x = (1 - ease(p)) * w;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{ background: "#000", opacity: 0.55 * interpolate(p, [0, 0.4], [0, 1], C) }} />
        <AbsoluteFill style={{ transform: `translateX(${x}px)` }}>{children}</AbsoluteFill>
      </AbsoluteFill>
    );
  }
  if (kind === "flare") {
    // Lens pass: dip to black while an anamorphic streak crosses the frame; the streak peaks on the downbeat (p = 0.5).
    const s = interpolate(p, [0.2, 0.5, 0.85], [0, 1, 0], C);
    const x = interpolate(p, [0, 1], [-0.35, 0.35]) * w;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{ background: "#000", opacity: fade(p, 0, 0.45) }} />
        <AbsoluteFill style={{ opacity: fade(p, 0.45, 1) }}>{children}</AbsoluteFill>
        <div style={{ position: "absolute", left: x - w * 0.2, top: h / 2 - 2 * u, width: w * 1.4, height: 4 * u, opacity: s, mixBlendMode: "screen", background: "radial-gradient(ellipse at 50% 50%, rgba(255,255,255,1) 0%, rgba(205,235,255,0.7) 18%, rgba(135,190,69,0.25) 45%, rgba(0,0,0,0) 70%)" }} />
        <div style={{ position: "absolute", left: x - w * 0.1, top: h / 2 - 50 * u, width: w * 1.2, height: 100 * u, opacity: s * 0.35, mixBlendMode: "screen", filter: `blur(${24 * u}px)`, background: "radial-gradient(ellipse at 50% 50%, rgba(190,225,255,0.9) 0%, rgba(0,0,0,0) 65%)" }} />
      </AbsoluteFill>
    );
  }
  if (kind === "truss") {
    const x = p * (w + 160 * u) - 80 * u;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{ clipPath: `inset(0 ${Math.max(0, w - x)}px 0 0)` }}>{children}</AbsoluteFill>
        <div style={{ position: "absolute", left: x - 40 * u, top: 0 }}>
          <Truss len={h} thick={80 * u} />
        </div>
      </AbsoluteFill>
    );
  }
  if (kind === "beam") {
    const a = interpolate(p, [0, 1], [-70, 70]);
    const flash = interpolate(p, [0.35, 0.5, 0.75], [0, 1, 0], C) * 0.28;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{ opacity: interpolate(p, [0.45, 0.55], [0, 1], C) }}>{children}</AbsoluteFill>
        {[-0.3, 0, 0.3].map((o, i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              left: w * (0.5 + o) - 120 * u,
              top: -h * 0.2,
              width: 240 * u,
              height: h * 1.6,
              transformOrigin: "50% 0%",
              transform: `rotate(${a + o * 40}deg)`,
              background: "linear-gradient(180deg, rgba(255,255,255,0.6), rgba(190,225,255,0.22) 45%, rgba(255,255,255,0))",
              filter: `blur(${18 * u}px)`,
              mixBlendMode: "screen",
            }}
          />
        ))}
        <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      </AbsoluteFill>
    );
  }
  if (kind === "bloom") {
    const r = interpolate(p, [0, 0.55], [0, 140], C);
    const o = interpolate(p, [0, 0.45, 1], [0, 0.5, 0], C);
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{ opacity: interpolate(p, [0.4, 0.8], [0, 1], C) }}>{children}</AbsoluteFill>
        <AbsoluteFill
          style={{
            opacity: o,
            mixBlendMode: "screen",
            background: `radial-gradient(circle at 50% 70%, rgba(255,247,226,1) 0%, rgba(255,203,120,0.9) ${r * 0.35}%, rgba(255,140,60,0.35) ${r * 0.7}%, rgba(0,0,0,0) ${r}%)`,
          }}
        />
      </AbsoluteFill>
    );
  }
  // led: pixel-grid mask plus the switching cells lit as LED pixels.
  const cell = 40 * u;
  const cols = Math.ceil(w / cell);
  const rows = Math.ceil(h / cell);
  let mask = "";
  const lit: React.ReactNode[] = [];
  for (let j = 0; j < rows; j++) {
    for (let i = 0; i < cols; i++) {
      const th = random(`led-${i}-${j}`) * 0.22 + (i / cols) * 0.62 + (j / rows) * 0.16;
      const q = p * 1.15 - th;
      if (q > 0) mask += `<rect x='${i}' y='${j}' width='1.02' height='1.02'/>`;
      if (q > -0.08 && q < 0.1) {
        lit.push(
          <rect key={`${i}-${j}`} x={i + 0.08} y={j + 0.08} width={0.84} height={0.84} rx={0.18} fill={q > 0 ? "#fff" : GREEN} opacity={1 - Math.abs(q) * 9} />,
        );
      }
    }
  }
  const svg = `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 ${cols} ${rows}' preserveAspectRatio='none' fill='#fff'>${mask}</svg>`;
  const url = `url("data:image/svg+xml;utf8,${encodeURIComponent(svg)}")`;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ WebkitMaskImage: url, maskImage: url, WebkitMaskSize: "100% 100%", maskSize: "100% 100%" }}>{children}</AbsoluteFill>
      <svg viewBox={`0 0 ${cols} ${rows}`} preserveAspectRatio="none" style={{ position: "absolute", inset: 0, width: "100%", height: "100%", mixBlendMode: "screen", filter: `drop-shadow(0 0 ${6 * u}px ${GREEN})` }}>
        {lit}
      </svg>
    </AbsoluteFill>
  );
};
