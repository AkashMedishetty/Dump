import React from "react";
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  Sequence,
  getStaticFiles,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { CameraMotionBlur } from "@remotion/motion-blur";
import { loadFont as loadSans } from "@remotion/google-fonts/InterTight";
import { loadFont as loadMono } from "@remotion/google-fonts/IBMPlexMono";
import { loadFont as loadBrand } from "@remotion/google-fonts/SairaCondensed";

/**
 * "The Rig" — Audios 7 capability reel. 25 fps, 100 BPM: one beat = 15 frames, 84 beats = 1260 f (50.4 s).
 * Render with --public-dir=public/audios7/rig so staticFile() resolves inside this lane only.
 *
 *  beats  0-7   COLD OPEN  hairline + timecode, "THE RIG", "A production house that owns the rig."
 *  beats  8-23  01 SOUND   woofer macro (pumps on the kicks) → the house → "Cardioid subs"
 *  beats 24-39  02 LIGHT   moving-head ignition macro → rigging film → "1,000+ lighting fixtures, owned"
 *  beats 40-55  03 LED     diode macro pulling back to the picture → stage film → "Screens that hold the room"
 *  beats 56-71  04 STAGE   truss coupler glide → workshop film → "Built in our own workshop"
 *  beats 72-83  LOGO       wordmark drawn as lines, filled #87BE45, tagline, since 2011
 * Every fact is from site/src/content/site.ts.
 */
export const RIG_FPS = 25;
export const BEAT = 15;
export const RIG_FRAMES = 84 * BEAT;
const GREEN = "#87BE45";
const INK = "#F2F1EC";

const { fontFamily: SANS } = loadSans("normal", { weights: ["300", "400", "600"], subsets: ["latin"] });
const { fontFamily: MONO } = loadMono("normal", { weights: ["400"], subsets: ["latin"] });
const { fontFamily: BRAND } = loadBrand("normal", { weights: ["500", "600"], subsets: ["latin"] });

const clamp = (v: number) => Math.min(1, Math.max(0, v));
const ease = (t: number) => {
  const x = clamp(t);
  return x * x * x * (x * (6 * x - 15) + 10);
};
const expo = (t: number) => {
  const x = clamp(t);
  return x === 1 ? 1 : 1 - Math.pow(2, -10 * x);
};

const files = new Set(getStaticFiles().map((f) => f.name));
const has = (p: string) => files.has(p);

const useU = () => {
  const { width, height } = useVideoConfig();
  return { u: Math.min(width, height) / 1080, w: width, h: height, portrait: height > width };
};

// ── picture ───────────────────────────────────────────────────────────────────

const Plate: React.FC<{
  src: string;
  dur: number;
  video?: boolean;
  from?: number;
  push?: [number, number];
  pan?: [number, number];
  dim?: number;
  blur?: number;
  rate?: number;
}> = ({ src, dur, video, from = 0, push = [1.0, 1.06], pan = [0, 0], dim = 0, blur = 0, rate = 1 }) => {
  const f = useCurrentFrame();
  const t = f / Math.max(1, dur - 1);
  const s = interpolate(t, [0, 1], push);
  const x = interpolate(t, [0, 1], pan);
  const style: React.CSSProperties = {
    width: "100%",
    height: "100%",
    objectFit: "cover",
    transform: `scale(${s}) translateX(${x}%)`,
    filter: blur ? `blur(${blur}px)` : undefined,
  };
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      {video ? (
        <OffthreadVideo src={staticFile(src)} muted trimBefore={from} playbackRate={rate} style={style} />
      ) : (
        <Img src={staticFile(src)} style={style} />
      )}
      {dim ? <AbsoluteFill style={{ backgroundColor: `rgba(0,0,0,${dim})` }} /> : null}
    </AbsoluteFill>
  );
};

/** Blender macro shot if it has been rendered into shots/, else the existing plate, pushed in. */
const Macro: React.FC<{ shot: string; fallback: string; dur: number }> = ({ shot, fallback, dur }) =>
  has(`shots/${shot}.mp4`) ? (
    <Plate src={`shots/${shot}.mp4`} video dur={dur} push={[1.0, 1.015]} />
  ) : (
    <Plate src={fallback} dur={dur} push={[1.04, 1.14]} />
  );

// ── type and measured lines ───────────────────────────────────────────────────

const Words: React.FC<{
  text: string;
  at: number;
  size: number;
  weight?: number;
  track?: number;
  color?: string;
  font?: string;
  stagger?: number;
  out?: number;
  upper?: boolean;
}> = ({ text, at, size, weight = 400, track = 0, color = INK, font = SANS, stagger = 3, out, upper }) => {
  const f = useCurrentFrame();
  const words = text.split(" ");
  const o = out === undefined ? 1 : 1 - ease((f - out) / 10);
  return (
    <div
      style={{
        fontFamily: font,
        fontWeight: weight,
        fontSize: size,
        lineHeight: 1.06,
        color,
        letterSpacing: `${track}em`,
        textTransform: upper ? "uppercase" : undefined,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        gap: `0 ${0.28 + track}em`,
        opacity: o,
      }}
    >
      {words.map((wd, i) => {
        const p = ease((f - at - i * stagger) / 16);
        return (
          <span key={i} style={{ display: "inline-block", overflow: "hidden", paddingBottom: "0.08em" }}>
            <span
              style={{
                display: "inline-block",
                transform: `translateY(${(1 - p) * 105}%)`,
                filter: `blur(${(1 - p) * 6}px)`,
                opacity: 0.2 + 0.8 * p,
              }}
            >
              {wd}
            </span>
          </span>
        );
      })}
    </div>
  );
};

const Mono: React.FC<{ children: React.ReactNode; size: number; color?: string; o?: number; track?: number }> = ({
  children,
  size,
  color = "rgba(242,241,236,0.72)",
  o = 1,
  track = 0.18,
}) => (
  <div style={{ fontFamily: MONO, fontSize: size, letterSpacing: `${track}em`, color, opacity: o, textTransform: "uppercase" }}>
    {children}
  </div>
);

/** A drafting dimension line: end ticks, interior ticks, drawn on with an expo ease. */
const Measure: React.FC<{ x: number; y: number; len: number; at: number; dur?: number; ticks?: number; label?: string; color?: string }> = ({
  x,
  y,
  len,
  at,
  dur = 22,
  ticks = 8,
  label,
  color = "rgba(242,241,236,0.8)",
}) => {
  const f = useCurrentFrame();
  const { u } = useU();
  const p = expo((f - at) / dur);
  const lo = ease((f - at - dur * 0.6) / 12);
  const th = Math.max(1, u * 1.4);
  return (
    <div style={{ position: "absolute", left: x, top: y, width: len, height: u * 40 }}>
      <div style={{ position: "absolute", left: 0, top: u * 20, height: th, width: len * p, backgroundColor: color }} />
      {Array.from({ length: ticks + 1 }).map((_, i) => {
        const tx = (len * i) / ticks;
        const vis = p * len >= tx - 0.5 ? 1 : 0;
        const big = i === 0 || i === ticks;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: tx - th / 2,
              top: u * 20 - (big ? u * 12 : u * 5),
              width: th,
              height: big ? u * 24 : u * 10,
              backgroundColor: color,
              opacity: vis,
            }}
          />
        );
      })}
      {label ? (
        <div style={{ position: "absolute", left: 0, top: u * 34, opacity: lo }}>
          <Mono size={u * 17}>{label}</Mono>
        </div>
      ) : null}
    </div>
  );
};

const Timecode: React.FC<{ base: number; o: number }> = ({ base, o }) => {
  const f = useCurrentFrame() + base;
  const { u } = useU();
  const ss = Math.floor(f / RIG_FPS);
  const ff = f % RIG_FPS;
  const tc = `00:00:${String(ss).padStart(2, "0")}:${String(ff).padStart(2, "0")}`;
  return (
    <Mono size={u * 16} o={o} track={0.22}>
      {tc}
    </Mono>
  );
};

// ── lens and grade ───────────────────────────────────────────────────────────

const Grade: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 46%, rgba(0,0,0,0) 48%, rgba(0,0,0,0.62) 100%)" }} />
      <AbsoluteFill style={{ mixBlendMode: "soft-light", background: "linear-gradient(180deg, rgba(40,60,70,0.25), rgba(60,45,30,0.18))" }} />
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, opacity: 0.075, mixBlendMode: "overlay" }}>
        <filter id={`g${f}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 97} />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${f})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** A luminous scan line sweeping across the frame: the light-plot transition between chapters. */
const Scan: React.FC<{ at: number; dur?: number }> = ({ at, dur = 26 }) => {
  const f = useCurrentFrame();
  const { u, w } = useU();
  const p = ease((f - at) / dur);
  if (p <= 0 || p >= 1) return null;
  const x = -0.15 * w + p * 1.3 * w;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ backgroundColor: `rgba(0,0,0,${0.55 * Math.sin(Math.PI * p)})` }} />
      <div
        style={{
          position: "absolute",
          left: x - u * 160,
          top: 0,
          width: u * 320,
          height: "100%",
          background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(220,240,200,0.18) 45%, rgba(255,255,255,0.9) 50%, rgba(220,240,200,0.18) 55%, rgba(255,255,255,0))",
          mixBlendMode: "screen",
        }}
      />
    </AbsoluteFill>
  );
};

// ── chapters ─────────────────────────────────────────────────────────────────

type ChapterDef = {
  cue: string;
  name: string;
  shot: string;
  fallback: string;
  film: string;
  filmFrom: number;
  still: string;
  kicker: string;
  big: string;
  line: string;
  spec: string;
};

const CHAPTERS: ChapterDef[] = [
  {
    cue: "01",
    name: "Sound",
    shot: "sound",
    fallback: "plates/sound-on.webp",
    film: "film/house-1920.mp4",
    filmFrom: 25,
    still: "film/full-house.webp",
    kicker: "The bass you feel",
    big: "Cardioid subs",
    line: "Deep bass for the crowd, less on stage.",
    spec: "Line arrays · flown or stacked · 2-, 3- and 4-way",
  },
  {
    cue: "02",
    name: "Light",
    shot: "light",
    fallback: "plates/light-on.webp",
    film: "film/rigging-1920.mp4",
    filmFrom: 75,
    still: "film/moving-lights.webp",
    kicker: "Moving heads · beams · washes",
    big: "1,000+",
    line: "Lighting fixtures, owned.",
    spec: "Design + programming",
  },
  {
    cue: "03",
    name: "LED",
    shot: "led",
    fallback: "plates/av-on.webp",
    film: "film/stage-1920.mp4",
    filmFrom: 40,
    still: "film/stage-lit.webp",
    kicker: "Pixel by pixel",
    big: "Screens that hold the room",
    line: "LED walls, switching and signal networks.",
    spec: "Delay screens for the back of large halls",
  },
  {
    cue: "04",
    name: "Stage",
    shot: "stage",
    fallback: "plates/production-on.webp",
    film: "film/workshop-1920.mp4",
    filmFrom: 30,
    still: "film/welding.webp",
    kicker: "Truss · decks · build",
    big: "Built in our own workshop",
    line: "2,500 sq yd in Moula Ali. 80+ production crew.",
    spec: "In-house design · woodwork + fabrication",
  },
];

const Chapter: React.FC<{ c: ChapterDef; base: number }> = ({ c, base }) => {
  const f = useCurrentFrame();
  const { u, w, h, portrait } = useU();
  const titleO = 1 - ease((f - 70) / 12);
  const pad = portrait ? u * 70 : u * 96;
  const bigSize = c.big.length <= 6 ? (portrait ? u * 300 : u * 260) : portrait ? u * 104 : u * 112;
  return (
    <AbsoluteFill>
      {/* 0-90: the macro product shot, chapter slate */}
      <Sequence durationInFrames={90}>
        <Macro shot={c.shot} fallback={c.fallback} dur={90} />
        <CameraMotionBlur shutterAngle={180} samples={6}>
          <AbsoluteFill style={{ justifyContent: "flex-end", padding: pad, opacity: titleO }}>
            <div style={{ display: "flex", alignItems: "baseline", gap: u * 26 }}>
              <Mono size={u * 20} color={GREEN} o={ease((f - 6) / 10)}>
                {c.cue} / 04
              </Mono>
              <Words text={c.name} at={8} size={portrait ? u * 120 : u * 104} weight={600} track={0.3} upper />
            </div>
            <div style={{ marginTop: u * 18 }}>
              <Words text={c.kicker} at={24} size={u * 30} weight={300} track={0.04} color="rgba(242,241,236,0.82)" stagger={2} />
            </div>
          </AbsoluteFill>
        </CameraMotionBlur>
        <Measure x={pad} y={pad * 0.7} len={w - pad * 2} at={4} dur={30} ticks={16} label={`${c.name} · ${c.cue}`} />
      </Sequence>
      {/* 90-150: the client's own film */}
      <Sequence from={90} durationInFrames={60}>
        <Plate src={c.film} video from={c.filmFrom} dur={60} push={[1.06, 1.12]} />
        <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "flex-end", padding: pad }}>
          <Timecode base={base + 90} o={0.75} />
        </AbsoluteFill>
      </Sequence>
      {/* 150-210: the fact */}
      <Sequence from={150} durationInFrames={90}>
        <Plate src={c.still} dur={90} push={[1.12, 1.2]} dim={0.62} blur={u * 3} />
        <CameraMotionBlur shutterAngle={180} samples={6}>
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: pad, textAlign: "center" }}>
            <Words text={c.big} at={2} size={bigSize} weight={300} track={-0.02} stagger={4} />
            <div style={{ height: u * 30 }} />
            <Words text={c.line} at={16} size={portrait ? u * 40 : u * 36} weight={400} stagger={2} color="rgba(242,241,236,0.86)" />
          </AbsoluteFill>
        </CameraMotionBlur>
        <Measure x={w / 2 - u * 260} y={h / 2 + (portrait ? u * 330 : u * 250)} len={u * 520} at={24} dur={20} ticks={10} color={GREEN} />
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: pad }}>
          <Mono size={u * 16} o={ease((f - 150 - 30) / 12)}>
            {c.spec}
          </Mono>
        </AbsoluteFill>
        <Scan at={60} />
      </Sequence>
    </AbsoluteFill>
  );
};

const Cold: React.FC = () => {
  const f = useCurrentFrame();
  const { u, w, h, portrait } = useU();
  const out = 1 - ease((f - 108) / 10);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", opacity: out }}>
      <Measure x={u * 90} y={h / 2 - u * 20} len={w - u * 180} at={2} dur={45} ticks={24} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", top: portrait ? -u * 170 : -u * 120 }}>
        <CameraMotionBlur shutterAngle={180} samples={6}>
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
            <Words text="THE RIG" at={58} size={portrait ? u * 150 : u * 132} weight={600} track={0.42} stagger={6} />
          </AbsoluteFill>
        </CameraMotionBlur>
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", top: portrait ? u * 140 : u * 110 }}>
        <Words text="A production house that owns the rig." at={84} size={u * 30} weight={300} stagger={2} color="rgba(242,241,236,0.8)" />
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: u * 80 }}>
        <Timecode base={0} o={ease((f - 4) / 10) * 0.8} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const GLYPHS = [
  "M0 24 C0 10 5 2 11.5 2 C18 2 23 10 23 24 L23 98 L14 98 L14 26 L9 26 L9 98 L0 98 Z",
  "M29 2 L38 2 L38 80 C38 85 38.9 87 40.5 87 C42.1 87 43 85 43 80 L43 2 L52 2 L52 80 C52 91 47 98 40.5 98 C34 98 29 91 29 80 Z",
  "M58 2 L75 2 C79 2 81 4 81 10 L81 90 C81 96 79 98 75 98 L58 98 Z M67 11 L67 89 L71 89 C71.7 89 72 88 72 85 L72 15 C72 12 71.7 11 71 11 Z",
  "M87 2 L96 2 L96 98 L87 98 Z",
  "M114 2 C120.5 2 125 10 125 26 L125 74 C125 90 120.5 98 114 98 C107.5 98 103 90 103 74 L103 26 C103 10 107.5 2 114 2 Z M114 11 C112.4 11 112 14 112 26 L112 74 C112 86 112.4 89 114 89 C115.6 89 116 86 116 74 L116 26 C116 14 115.6 11 114 11 Z",
  "M154 27 C154 10 149.5 2 142.5 2 C135.5 2 131 10 131 27 C131 39 133.5 45 140 50 C145.5 54.5 149 57 149 67 L149 73 C149 84 147 89 142.5 89 C138 89 136 84 136 73 L136 66 L131 66 L131 73 C131 90 135.5 98 142.5 98 C149.5 98 154 90 154 73 C154 61 151.5 55 145 50 C139.5 45.5 136 43 136 33 L136 27 C136 16 138 11 142.5 11 C147 11 149 16 149 27 L149 34 L154 34 Z",
  "M163 2 L201 2 L201 13 L184 98 L174 98 L190 13 L163 13 Z",
];

const LogoEnd: React.FC = () => {
  const f = useCurrentFrame();
  const { u, portrait } = useU();
  const W = portrait ? u * 860 : u * 980;
  const fill = ease((f - 22) / 18);
  const sweep = ease((f - 40) / 34);
  const fadeOut = 1 - ease((f - 160) / 20);
  const glow = 0.35 + 0.65 * Math.exp(-Math.max(0, f - 30) / 20);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", justifyContent: "center", alignItems: "center", opacity: fadeOut }}>
      <div style={{ position: "relative", width: W, height: (W * 100) / 203, marginTop: portrait ? -u * 80 : -u * 40 }}>
        <svg viewBox="-2 -2 207 104" width={W} height={(W * 104) / 207} style={{ overflow: "visible", filter: `drop-shadow(0 0 ${u * 30 * glow}px rgba(135,190,69,${0.45 * fill}))` }}>
          <defs>
            <linearGradient id="spec" x1="0" x2="1" y1="0" y2="0.2">
              <stop offset={Math.max(0, sweep * 1.4 - 0.3)} stopColor={GREEN} />
              <stop offset={Math.max(0, sweep * 1.4 - 0.15)} stopColor="#E9F7D6" />
              <stop offset={Math.max(0, sweep * 1.4)} stopColor={GREEN} />
            </linearGradient>
          </defs>
          {GLYPHS.map((d, i) => {
            const p = expo((f - 2 - i * 2.5) / 16);
            return (
              <path
                key={i}
                d={d}
                pathLength={1}
                fill="url(#spec)"
                fillOpacity={fill}
                fillRule="evenodd"
                stroke={GREEN}
                strokeWidth={0.6}
                strokeDasharray="1"
                strokeDashoffset={1 - p}
                strokeOpacity={1 - fill * 0.8}
              />
            );
          })}
        </svg>
      </div>
      <div style={{ position: "absolute", top: "50%", marginTop: portrait ? u * 240 : u * 230, width: "100%" }}>
        <div style={{ fontFamily: BRAND, fontWeight: 500, color: INK, display: "flex", justifyContent: "center" }}>
          <Words text="SOUND · LIGHT · AV · PRODUCTION" at={56} size={portrait ? u * 40 : u * 36} weight={500} track={0.34} font={BRAND} stagger={3} />
        </div>
        <div style={{ height: u * 26 }} />
        <div style={{ display: "flex", justifyContent: "center", opacity: ease((f - 84) / 14) }}>
          <Mono size={u * 17} track={0.3}>
            Since 2011 · Hyderabad
          </Mono>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const RigReel: React.FC<{ muted: boolean }> = ({ muted }) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Sequence durationInFrames={8 * BEAT}>
        <Cold />
      </Sequence>
      {CHAPTERS.map((c, i) => (
        <Sequence key={c.name} from={(8 + 16 * i) * BEAT} durationInFrames={16 * BEAT}>
          <Chapter c={c} base={(8 + 16 * i) * BEAT} />
        </Sequence>
      ))}
      <Sequence from={72 * BEAT} durationInFrames={12 * BEAT}>
        <LogoEnd />
      </Sequence>
      <Grade />
      {muted ? null : <Audio src={staticFile("rig_score.wav")} />}
    </AbsoluteFill>
  );
};
