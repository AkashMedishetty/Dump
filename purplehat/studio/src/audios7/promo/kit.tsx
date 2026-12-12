// Audios 7 "Cue 7" — shared kit. Every value here is a pure function of time; the clock is grid.json, which the
// score (scripts/audios7-promo/score.py) also reads, so picture and sound share one beat grid.
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont as loadDisplay } from "@remotion/google-fonts/SairaExtraCondensed";
import { loadFont as loadMono } from "@remotion/google-fonts/GeistMono";
import grid from "./grid.json";

export const DISPLAY = loadDisplay("normal", { weights: ["500", "700"], subsets: ["latin"] }).fontFamily;
export const MONO = loadMono("normal", { weights: ["400", "500"], subsets: ["latin"] }).fontFamily;

export const G = grid;
export const FPS = grid.fps;
export const DUR = grid.duration;
export const FRAMES = FPS * DUR;
export const BEAT = 60 / grid.bpm;
export const CUES = grid.cues;
export const GO: Record<number, number> = Object.fromEntries(grid.cues.map((c) => [c.q, c.go]));

export const C = {
  green: "#87BE45",
  greenHot: "#E6FBC8",
  red: "#E8352B",
  redHot: "#FFD6CC",
  ink: "#040505",
  tungsten: "#FFB466",
  cool: "#A9C8FF",
};

export const cl = (x: number) => Math.max(0, Math.min(1, x));
export const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
export const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
export const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
export const expoIn = (x: number) => (x <= 0 ? 0 : Math.pow(2, 10 * x - 10));
export const expoInOut = (x: number) =>
  x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? Math.pow(2, 20 * x - 10) / 2 : 1 - Math.pow(2, -20 * x + 10) / 2;
export const sineInOut = (x: number) => -(Math.cos(Math.PI * cl(x)) - 1) / 2;
// Damped overshoot: 0 at d = 0, past 1, rests at 1.
export const settle = (d: number, f = 2.4, k = 5) => (d <= 0 ? 0 : 1 - Math.exp(-k * d) * Math.cos(2 * Math.PI * f * d));
export const rand = (i: number, s = 1) => {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453;
  return x - Math.floor(x);
};
// A push on every beat in [from, to): fast attack, exponential release (the cone, the camera shake).
export const beatPulse = (t: number, from: number, to: number, att = 0.03, dec = 0.13) => {
  if (t < from) return 0;
  const k = Math.min(Math.floor((t - from) / BEAT), Math.round((to - from) / BEAT) - 1);
  const d = t - (from + k * BEAT);
  return d < att ? d / att : Math.exp(-(d - att) / dec);
};

export const useLayout = () => {
  const { width: W, height: H } = useVideoConfig();
  return { W, H, u: Math.min(W, H) / 1080, cx: W / 2, cy: H / 2, tall: H > W };
};
export type Layout = ReturnType<typeof useLayout>;
export const useT = () => useCurrentFrame() / FPS;

// ---------------------------------------------------------------- the character's acting, from the cue grid
const blink = (d: number) => (d < 0 || d > 0.4 ? 0 : d < 0.02 ? d / 0.02 : d < 0.17 ? 1 : Math.exp(-(d - 0.17) / 0.05));
export type Act = { red: number; green: number; sq: number; rot: number; hop: number };
export const act = (t: number): Act => {
  let red = 0;
  let green = 0;
  let sq = 1;
  let rot = 0;
  let hop = 0;
  for (const c of CUES) {
    const g = c.go;
    for (const off of G.standby) {
      const d = t - (g + off);
      red = Math.max(red, blink(d));
      if (d >= 0 && d < 0.5) rot += 1.8 * Math.exp(-d / 0.07) * Math.sin(2 * Math.PI * 17 * d); // the shiver
    }
    const dc = t - (g + G.crouch);
    if (dc >= 0 && t < g) {
      red = Math.max(red, 0.9);
      sq = Math.min(sq, 1 - 0.14 * sineInOut(dc / -G.crouch)); // anticipation: it crouches on its base
    }
    const d = t - g;
    if (d >= 0 && d < 2.2) {
      green = Math.max(green, d < 0.06 ? lerp(0.5, 1.35, d / 0.06) : d < 0.45 ? lerp(1.35, 1, (d - 0.06) / 0.39) : lerp(1, 0, pr(d, 0.45, 2.2)));
      sq = d < 0.1 ? lerp(0.86, 1.17, expoOut(d / 0.1)) : 1 + 0.17 * Math.exp(-(d - 0.1) * 5.5) * Math.cos(2 * Math.PI * 2.8 * (d - 0.1));
      hop = Math.max(hop, Math.sin(Math.PI * cl(d / 0.42)));
    }
  }
  return { red, green, sq, rot, hop };
};

// ---------------------------------------------------------------- the cue light (local units: 200 x 300 box, origin at the base)
export const CueLight: React.FC<{ L: Layout; x: number; y: number; s: number; a: Act; id: string; rim?: string; lit?: number; clamp?: boolean; sway?: number }> = ({
  L,
  x,
  y,
  s,
  a,
  id,
  rim = C.cool,
  lit: key = 1,
  clamp = false,
  sway = 0,
}) => {
  const sx = 1 / Math.sqrt(a.sq);
  const lift = a.hop * 22 * s;
  const g = cl(a.green);
  const r = cl(a.red);
  const id_ = (k: string) => `${id}-${k}`;
  return (
    <svg width={L.W} height={L.H} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <defs>
        <linearGradient id={id_("body")} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#24272c" />
          <stop offset="0.5" stopColor="#121417" />
          <stop offset="1" stopColor="#07080a" />
        </linearGradient>
        <linearGradient id={id_("rim")} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor={rim} stopOpacity={0.15} />
          <stop offset="0.7" stopColor={rim} stopOpacity={0} />
          <stop offset="1" stopColor={rim} stopOpacity={0.95} />
        </linearGradient>
        <radialGradient id={id_("bezel")}>
          <stop offset="0.72" stopColor="#5a5e65" />
          <stop offset="0.86" stopColor="#1a1c20" />
          <stop offset="1" stopColor="#3c4046" />
        </radialGradient>
        <radialGradient id={id_("gOff")} cx="0.45" cy="0.4">
          <stop offset="0" stopColor="#2c4417" />
          <stop offset="1" stopColor="#060904" />
        </radialGradient>
        <radialGradient id={id_("gOn")} cx="0.48" cy="0.45">
          <stop offset="0" stopColor={C.greenHot} />
          <stop offset="0.3" stopColor="#BFEA86" />
          <stop offset="0.65" stopColor={C.green} />
          <stop offset="1" stopColor="#3B5A18" />
        </radialGradient>
        <radialGradient id={id_("rOff")} cx="0.45" cy="0.4">
          <stop offset="0" stopColor="#4a1410" />
          <stop offset="1" stopColor="#0c0303" />
        </radialGradient>
        <radialGradient id={id_("rOn")} cx="0.48" cy="0.45">
          <stop offset="0" stopColor={C.redHot} />
          <stop offset="0.35" stopColor="#FF6B55" />
          <stop offset="0.75" stopColor={C.red} />
          <stop offset="1" stopColor="#5a0f0a" />
        </radialGradient>
        <radialGradient id={id_("bloomG")}>
          <stop offset="0" stopColor={C.green} stopOpacity={0.85} />
          <stop offset="0.25" stopColor={C.green} stopOpacity={0.3} />
          <stop offset="1" stopColor={C.green} stopOpacity={0} />
        </radialGradient>
        <radialGradient id={id_("bloomR")}>
          <stop offset="0" stopColor={C.red} stopOpacity={0.8} />
          <stop offset="0.3" stopColor={C.red} stopOpacity={0.22} />
          <stop offset="1" stopColor={C.red} stopOpacity={0} />
        </radialGradient>
      </defs>
      <g transform={`translate(${x} ${y - lift}) rotate(${a.rot}) scale(${s * sx} ${s * a.sq})`}>
        {/* cable, with a little sway as the box moves */}
        <path d={`M 55 -6 C 70 50, ${110 + sway} 110, ${150 + sway * 2} 300`} stroke="#030303" strokeWidth={11} fill="none" />
        <path d={`M 55 -6 C 70 50, ${110 + sway} 110, ${150 + sway * 2} 300`} stroke="#2b2e33" strokeWidth={2} fill="none" transform="translate(-3 0)" />
        {clamp ? (
          <g>
            <rect x={-34} y={-352} width={68} height={58} rx={8} fill="#0d0e10" stroke="#34373c" strokeWidth={2} />
            <rect x={-8} y={-392} width={16} height={46} rx={4} fill="#2a2d31" />
          </g>
        ) : (
          <g>
            <rect x={-92} y={-6} width={44} height={12} rx={5} fill="#050505" />
            <rect x={48} y={-6} width={44} height={12} rx={5} fill="#050505" />
          </g>
        )}
        {/* powder-coated body with bevels and a rim light */}
        <rect x={-100} y={-300} width={200} height={296} rx={20} fill={`url(#${id_("body")})`} />
        <rect x={-100} y={-300} width={200} height={296} rx={20} fill="#000" opacity={0.85 * (1 - cl(key))} />
        <rect x={-98.5} y={-298.5} width={197} height={293} rx={19} fill="none" stroke={`url(#${id_("rim")})`} strokeWidth={3} opacity={cl(key)} />
        <rect x={-88} y={-292} width={176} height={6} rx={3} fill="#ffffff" opacity={0.06 * cl(key)} />
        <rect x={-84} y={-284} width={168} height={266} rx={12} fill="none" stroke="#000" strokeOpacity={0.6} strokeWidth={2} />
        {[[-76, -276], [76, -276], [-76, -28], [76, -28]].map(([sx_, sy_], i) => (
          <g key={i} transform={`translate(${sx_} ${sy_}) rotate(${30 + i * 40})`}>
            <circle r={6} fill="#3a3e44" />
            <rect x={-4.5} y={-0.8} width={9} height={1.6} fill="#0b0c0d" />
          </g>
        ))}
        <text x={0} y={-190} textAnchor="middle" fontFamily={MONO} fontSize={14} letterSpacing={3} fill="#7b8087" opacity={0.75 * cl(key)}>
          STANDBY
        </text>
        <text x={0} y={-40} textAnchor="middle" fontFamily={MONO} fontSize={14} letterSpacing={3} fill="#7b8087" opacity={0.75 * cl(key)}>
          GO
        </text>
        {/* red STANDBY lamp */}
        <circle cx={0} cy={-238} r={34} fill={`url(#${id_("bezel")})`} opacity={0.4 + 0.6 * cl(key)} />
        <circle cx={0} cy={-238} r={25} fill={`url(#${id_("rOff")})`} />
        <circle cx={0} cy={-238} r={25} fill={`url(#${id_("rOn")})`} opacity={r} />
        <circle cx={0} cy={-238} r={170} fill={`url(#${id_("bloomR")})`} opacity={0.75 * r} style={{ mixBlendMode: "screen" }} />
        {/* round green GO lamp: a fresnel lens behind a chrome bezel */}
        <circle cx={0} cy={-118} r={72} fill={`url(#${id_("bezel")})`} opacity={0.4 + 0.6 * cl(key)} />
        <circle cx={0} cy={-118} r={56} fill={`url(#${id_("gOff")})`} />
        <circle cx={0} cy={-118} r={56} fill={`url(#${id_("gOn")})`} opacity={cl(g)} />
        {[18, 30, 42, 52].map((rr) => (
          <circle key={rr} cx={0} cy={-118} r={rr} fill="none" stroke="#fff" strokeOpacity={0.05 + 0.08 * g} strokeWidth={1.2} />
        ))}
        <circle cx={0} cy={-118} r={340} fill={`url(#${id_("bloomG")})`} opacity={0.8 * Math.min(1.4, a.green)} style={{ mixBlendMode: "screen" }} />
        <ellipse cx={-20} cy={-140} rx={15} ry={8} transform="rotate(-32 -20 -140)" fill="#fff" opacity={0.5 * cl(key)} />
        <ellipse cx={-9} cy={-247} rx={8} ry={4} transform="rotate(-32 -9 -247)" fill="#fff" opacity={0.45 * cl(key)} />
      </g>
    </svg>
  );
};
// Where the GO lens sits on screen for a cue light drawn at (x, y, s).
export const goLens = (x: number, y: number, s: number, a: Act) => ({ x, y: y - a.hop * 22 * s - 118 * s * a.sq, r: 56 * s });

// ---------------------------------------------------------------- type rising out of a mask, one glyph at a time
export const Rise: React.FC<{
  text: string;
  t: number;
  start: number;
  exit?: number;
  x: number;
  y: number;
  size: number;
  font?: string;
  weight?: number;
  color?: string;
  ls?: number;
  stagger?: number;
}> = ({ text, t, start, exit, x, y, size, font = DISPLAY, weight = 700, color = "#F2F4EF", ls = 0, stagger = 0.035 }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      display: "flex",
      whiteSpace: "pre",
      overflow: "hidden",
      fontFamily: font,
      fontWeight: weight,
      fontSize: size,
      lineHeight: 1.05,
      letterSpacing: `${ls}em`,
      color,
      paddingBottom: size * 0.06,
    }}
  >
    {[...text].map((ch, i) => {
      const s0 = start + i * stagger;
      const r = expoOut(pr(t, s0, s0 + 0.75));
      const o = exit === undefined ? 0 : expoIn(pr(t, exit + i * stagger * 0.5, exit + 0.5 + i * stagger * 0.5));
      return (
        <span key={i} style={{ display: "inline-block", transform: `translateY(${(1 - r) * 112 + o * -112}%)` }}>
          {ch}
        </span>
      );
    })}
  </div>
);

// ---------------------------------------------------------------- the cue-stack readout (a lighting desk's cue list)
export const CueStack: React.FC<{ t: number; L: Layout }> = ({ t, L }) => {
  const u = L.u;
  let k = 0;
  CUES.forEach((c, i) => {
    if (t >= c.go - 2.0) k = i;
  });
  const cur = CUES[k];
  const go = t >= cur.go;
  const fade = pr(t, cur.go, cur.go + 1.0);
  const fs = 23 * u;
  const x = L.tall ? 72 * u : 96 * u;
  const y = L.tall ? 150 * u : L.H - 210 * u;
  const appear = expoOut(pr(t, 0.2, 0.9)) * (1 - pr(t, GO[7] + 0.2, GO[7] + 0.8));
  const row = (i: number, dim: number) => {
    const c = CUES[i];
    if (!c) return null;
    const isCur = i === k;
    const label = `Q${c.q}  ${c.name.padEnd(11, " ")}`;
    return (
      <div key={i} style={{ display: "flex", gap: 0, opacity: dim, height: fs * 1.55, alignItems: "center", whiteSpace: "pre" }}>
        <span style={{ color: isCur ? "#EEF1EC" : "#80858b" }}>{label}</span>
        {isCur ? (
          <>
            <span style={{ display: "inline-block", width: fs * 0.55, height: fs * 0.55, marginRight: fs * 0.4, background: go ? C.green : C.red, opacity: go ? 1 : 0.5 + 0.5 * act(t).red }} />
            <span style={{ color: go ? "#5f646a" : "#FF7A68" }}>STANDBY</span>
            <span style={{ color: go ? C.green : "#5f646a" }}>{"  ▸ GO"}</span>
          </>
        ) : (
          <span style={{ color: "#5f646a" }}>{i < k ? "DONE" : ""}</span>
        )}
      </div>
    );
  };
  return (
    <div style={{ position: "absolute", left: x, top: y, fontFamily: MONO, fontSize: fs, letterSpacing: "0.04em", opacity: appear }}>
      <div style={{ color: "#5c6167", fontSize: fs * 0.72, letterSpacing: "0.22em", marginBottom: fs * 0.35 }}>CUE STACK · MAIN</div>
      <div style={{ width: fs * 17.5, height: 1, background: "#2c3034", marginBottom: fs * 0.25 }} />
      {row(k - 1, 0.55)}
      {row(k, 1)}
      <div style={{ width: fs * 17.5, height: 2 * u, background: "#1d2023", marginTop: 2 * u }}>
        <div style={{ width: `${(go ? fade : 0) * 100}%`, height: "100%", background: C.green }} />
      </div>
      {row(k + 1, 0.4)}
    </div>
  );
};

// ---------------------------------------------------------------- textured haze (3D-noise look: two drifting turbulence layers)
export const Haze: React.FC<{ L: Layout; t: number; id: string; rgb: [number, number, number]; amount: number; freq?: number; drift?: number }> = ({
  L,
  t,
  id,
  rgb,
  amount,
  freq = 0.0032,
  drift = 18,
}) => (
  <svg width={L.W} height={L.H} style={{ position: "absolute", inset: 0, mixBlendMode: "screen", opacity: amount }}>
    <filter id={id} x="0" y="0" width="100%" height="100%" filterUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency={`${freq} ${freq * 2.4}`} numOctaves={4} seed={7} />
      <feColorMatrix type="matrix" values={`0 0 0 0 ${rgb[0]}  0 0 0 0 ${rgb[1]}  0 0 0 0 ${rgb[2]}  1.6 0 0 0 -0.55`} />
    </filter>
    <rect x={-400 + ((t * drift) % 400)} y={-200} width={L.W + 800} height={L.H + 400} filter={`url(#${id})`} transform={`translate(${-t * drift * 0.6} ${-t * drift * 0.25})`} />
  </svg>
);

// ---------------------------------------------------------------- finish: vignette and animated grain (lens + film pass)
export const Finish: React.FC<{ L: Layout; f: number }> = ({ L, f }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 78% 72% at 50% 48%, rgba(0,0,0,0) 52%, rgba(0,0,0,0.62) 100%)" }} />
    <svg width={L.W} height={L.H} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.2 }}>
      <filter id="a7c7-grain" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency={0.9} numOctaves={2} seed={f % 61} stitchTiles="stitch" />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width={L.W} height={L.H} filter="url(#a7c7-grain)" />
    </svg>
  </AbsoluteFill>
);
