import React from "react";
import { loadFont as loadInter } from "@remotion/google-fonts/InterTight";
import { loadFont as loadSaira } from "@remotion/google-fonts/SairaCondensed";
import { CameraMotionBlur } from "@remotion/motion-blur";
import { AbsoluteFill, Easing, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame } from "remotion";
import { C, fade, Grain, Plate, ramp, Reveal, Truss, useDim, Vignette } from "./Fx";
import { BAR, BEAT, FPS, GREEN, T, XF } from "./timing";

/*
 * v2 type system: one family pair for the whole reel. Saira Condensed 600 (tracked caps) for the index line and the
 * lockup, Inter Tight 600 for room names and 300 for the line under them. Each room's voice is carried by how its
 * type MOVES, not by a different typeface (v1 used five families and read as a template sampler).
 */
const SAIRA = loadSaira("normal", { weights: ["600", "800"], subsets: ["latin"] }).fontFamily;
const INTER = loadInter("normal", { weights: ["300", "600"], subsets: ["latin"] }).fontFamily;

/* Wording from site/src/content/site.ts (eventTypes). */
const ROOMS = {
  conf: { n: "01", name: "Conferences & Seminars", short: "Medical, scientific and corporate congresses, national and international.", tag: "PLENARY STAGES · BREAKOUT AV · DELAY SCREENS" },
  corp: { n: "02", name: "Corporate", short: "Annual days, sales meets, dealer meets, family days, virtual conferences.", tag: "ANNUAL DAYS · SALES MEETS · DEALER MEETS" },
  live: { n: "03", name: "Live Events", short: "Concerts, award shows, red carpets, fashion and dance.", tag: "PA · LIGHT · LED · STAGE" },
  social: { n: "04", name: "Social Events", short: "Weddings, sangeets, receptions, milestone celebrations.", tag: "WEDDINGS · SANGEETS · RECEPTIONS" },
  act: { n: "05", name: "Brand Activations", short: "Launches, roadshows, multi-city campaigns.", tag: "LAUNCHES · ROADSHOWS · MULTI-CITY" },
};
const ROOM = 180 + XF;
/** Pre-roll: every room Sequence starts PRE frames before its downbeat, so each transition is centred on the beat. */
const PRE = XF / 2;
/** Positive modulo: JS % keeps the sign, and a negative frame in the pre-roll would blow up exp() envelopes. */
const mod = (a: number, n: number) => ((a % n) + n) % n;
/** Reels / Shorts keep their own UI over the bottom ~22 % and the top ~12 % of a 9:16 frame. */
const SAFE = { bottom: 520, top: 250 };

/** Lower-third type block shared by the rooms; `nameStyle` carries each room's motion voice. */
const Caption: React.FC<{ r: (typeof ROOMS)["conf"]; f: number; color?: string; nameStyle?: React.CSSProperties }> = ({ r, f, color = "#fff", nameStyle }) => {
  const { u, portrait } = useDim();
  return (
    <div style={{ position: "absolute", left: (portrait ? 80 : 110) * u, right: (portrait ? 80 : 110) * u, bottom: (portrait ? SAFE.bottom : 110) * u, color }}>
      <div style={{ fontFamily: SAIRA, fontWeight: 600, fontSize: (portrait ? 34 : 24) * u, letterSpacing: "0.3em", color: GREEN, opacity: fade(f, 2, 18), textShadow: "0 1px 12px rgba(0,0,0,0.6)" }}>
        {r.n} / 05{portrait ? "" : ` · ${r.tag}`}
      </div>
      <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: (portrait ? 124 : 128) * u, lineHeight: 0.98, letterSpacing: "-0.025em", marginTop: 16 * u, ...nameStyle }}>{r.name}</div>
      <div style={{ fontFamily: INTER, fontWeight: 300, fontSize: (portrait ? 42 : 32) * u, lineHeight: 1.25, marginTop: 22 * u, maxWidth: (portrait ? 920 : 980) * u, opacity: fade(f, 22, 40), transform: `translateY(${(1 - ramp(f, 22, 44)) * 14 * u}px)` }}>{r.short}</div>
    </div>
  );
};

/** Shared floor scrim: every room gets the same falloff behind its type, so contrast is consistent. */
const Scrim: React.FC<{ rgb?: string }> = ({ rgb = "2,4,7" }) => {
  const { portrait } = useDim();
  return <AbsoluteFill style={{ background: `linear-gradient(0deg, rgba(${rgb},0.88), rgba(${rgb},0.55) ${portrait ? 30 : 22}%, rgba(${rgb},0) ${portrait ? 62 : 58}%)` }} />;
};

/* 01 Conferences: calm and precise. Registration grid, timecode, tracking that closes, slow dissolve. */
const Conf: React.FC = () => {
  const r = useCurrentFrame();
  const f = r - PRE;
  const { u, w, h, portrait } = useDim();
  const grade = "saturate(0.86) contrast(1.06) brightness(0.92)";
  const t = Math.max(0, f);
  const tc = `${String(Math.floor(t / FPS)).padStart(2, "0")}:${String(t % FPS).padStart(2, "0")}`;
  return (
    <AbsoluteFill style={{ background: "#05080b" }}>
      <Sequence durationInFrames={130}><Plate src="photos/conferences-seminar.webp" dur={130} grade={grade} zoom={[1.04, 1.1]} tint="rgba(40,80,120,0.35)" /></Sequence>
      <Sequence from={96} durationInFrames={ROOM - 96}>
        <AbsoluteFill style={{ opacity: interpolate(r, [96, 128], [0, 1], { ...C, easing: Easing.inOut(Easing.sin) }) }}><Plate src="photos/conferences-seminar-6.webp" dur={ROOM - 96} grade={grade} zoom={[1.1, 1.04]} tint="rgba(40,80,120,0.35)" /></AbsoluteFill>
      </Sequence>
      <Scrim />
      <svg width={w} height={h} style={{ position: "absolute", opacity: 0.16 * ramp(f, 0, 30) }}>
        {Array.from({ length: 13 }, (_, i) => <line key={i} x1={(w / 12) * i} y1={0} x2={(w / 12) * i} y2={h * ramp(f, i * 2, 30 + i * 2)} stroke="#cfe3f2" strokeWidth={1} />)}
      </svg>
      <div style={{ position: "absolute", top: (portrait ? SAFE.top : 70) * u, right: 90 * u, fontFamily: SAIRA, fontWeight: 600, fontSize: 26 * u, color: "#cfe3f2", letterSpacing: "0.2em", opacity: 0.8 }}>00:00:{tc}</div>
      <Caption r={ROOMS.conf} f={f} nameStyle={{ letterSpacing: `${interpolate(f, [0, 60], [0.12, -0.025], { ...C, easing: Easing.out(Easing.cubic) })}em`, opacity: fade(f, 0, 24) }} />
    </AbsoluteFill>
  );
};

/* 02 Corporate: sharp launch. A plate per bar, slices that land on the downbeat (motion-blurred), words on beats. */
const Corp: React.FC = () => {
  const f = useCurrentFrame() - PRE;
  const { u, portrait } = useDim();
  const plates = ["photos/corporate-2.webp", "photos/corporate-6.webp", "photos/corporate-4.webp"];
  const idx = Math.max(0, Math.min(2, Math.floor(f / BAR)));
  const local = f - idx * BAR;
  const grade = "saturate(1.0) contrast(1.1) brightness(0.92)";
  const words = ROOMS.corp.name.split(" ");
  return (
    <AbsoluteFill style={{ background: "#020611" }}>
      {[0, 1, 2].map((s) => {
        const sl = idx === 0 ? 1 : ramp(local, s * 2, 9 + s * 2);
        return (
          <AbsoluteFill key={s} style={{ clipPath: `inset(${(s * 100) / 3}% 0 ${100 - ((s + 1) * 100) / 3}% 0)`, transform: `translateX(${(1 - sl) * (s % 2 ? -1 : 1) * 14}%)` }}>
            <Plate src={plates[idx]} dur={BAR} t={local} grade={grade} zoom={[1.12, 1.05]} tint="rgba(30,70,160,0.35)" />
          </AbsoluteFill>
        );
      })}
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(1,4,12,0.7), rgba(1,4,12,0) 70%)" }} />
      <Scrim rgb="1,4,12" />
      <Caption r={ROOMS.corp} f={f} nameStyle={{ transform: `translateY(${(1 - ramp(f, 0, 14)) * 30 * u}px)`, opacity: fade(f, 0, 10) }} />
      <div style={{ position: "absolute", top: (portrait ? SAFE.top : 80) * u, left: (portrait ? 80 : 110) * u, display: "flex", gap: 10 * u }}>
        {words.map((wd, i) => <div key={i} style={{ width: 60 * u, height: 6 * u, background: "#fff", transform: `scaleX(${ramp(f, i * BEAT, i * BEAT + 6)})`, transformOrigin: "0 50%" }} />)}
        {[1, 2, 3].map((i) => <div key={`b${i}`} style={{ width: 60 * u, height: 6 * u, background: i <= idx + 1 ? GREEN : "rgba(255,255,255,0.2)" }} />)}
      </div>
    </AbsoluteFill>
  );
};

/* 03 Live: loud, but graded. A plate per bar on the downbeat, a punch on the bar, a light pulse on the beat. */
const Live: React.FC = () => {
  const f = useCurrentFrame() - PRE;
  const plates = ["photos/live-events-4.webp", "photos/live-events-1.webp", "photos/live-events-5.webp"];
  const idx = Math.max(0, Math.min(2, Math.floor(f / BAR)));
  const on = f >= 0 ? 1 : 0;
  const bar = on * Math.exp(-mod(f, BAR) / 6);
  const beat = on * Math.exp(-mod(f, BEAT) / 3.5);
  const strobe = f >= BAR && mod(f, BAR) < 1 ? 0.12 : 0;
  const grade = `saturate(1.12) contrast(1.12) brightness(${0.86 + beat * 0.08})`;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Plate src={plates[idx]} dur={BAR} t={f - idx * BAR} grade={grade} zoom={[1.08, 1.02]} punch={bar * 0.035} />
      <Vignette k={0.35} />
      <AbsoluteFill style={{ background: "#fff", opacity: strobe }} />
      <Scrim rgb="0,0,0" />
      <Caption r={ROOMS.live} f={f} nameStyle={{ transform: `scale(${1 + bar * 0.025})`, transformOrigin: "0% 100%", opacity: fade(f, 0, 6) }} />
    </AbsoluteFill>
  );
};

/* 04 Social: warm evening. Half-time drift, golden grade, fairy-light bokeh, the name resolves out of blur. */
const Social: React.FC = () => {
  const r = useCurrentFrame();
  const f = r - PRE;
  const { u, w, h } = useDim();
  const grade = "sepia(0.12) saturate(1.06) contrast(1.04) brightness(0.9)";
  return (
    <AbsoluteFill style={{ background: "#120a04" }}>
      <Plate src="photos/social-events-3.webp" dur={ROOM} grade={grade} zoom={[1.04, 1.12]} drift={[3, 0]} tint="rgba(255,170,80,0.4)" />
      <Sequence from={104}>
        <AbsoluteFill style={{ opacity: interpolate(r, [104, 136], [0, 1], { ...C, easing: Easing.inOut(Easing.sin) }) }}><Plate src="photos/social-events-1.webp" dur={ROOM - 104} grade={grade} zoom={[1.12, 1.06]} tint="rgba(255,170,80,0.4)" /></AbsoluteFill>
      </Sequence>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(20,9,2,0.6), rgba(20,9,2,0) 38%)" }} />
      <Scrim rgb="20,9,2" />
      {Array.from({ length: 34 }, (_, i) => {
        const s = (Math.sin(i * 91.7) * 0.5 + 0.5) * 70 + 24;
        const x = ((Math.sin(i * 12.9) * 0.5 + 0.5) * w + r * (0.4 + (i % 5) * 0.15) * u) % w;
        const y = (Math.sin(i * 4.3) * 0.5 + 0.5) * h * 0.7 - r * 0.2 * u;
        return <div key={i} style={{ position: "absolute", left: x, top: y, width: s * u, height: s * u, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,214,150,0.6), rgba(255,180,90,0) 70%)", opacity: 0.55 + 0.45 * Math.sin(r / 9 + i), mixBlendMode: "screen" }} />;
      })}
      <Caption r={ROOMS.social} f={f} color="#fbe7c6" nameStyle={{ opacity: fade(f, 0, 36), filter: `blur(${(1 - ramp(f, 0, 40)) * 8 * u}px)` }} />
    </AbsoluteFill>
  );
};

/* 05 Activations: playful. Cards pop on syncopated beats with springs over the activation floor. */
const Act: React.FC = () => {
  const r = useCurrentFrame();
  const f = r - PRE;
  const { u, portrait } = useDim();
  const cards = ["photos/brand-activation-4.webp", "photos/brand-activation-1.webp", "photos/brand-activation-5.webp"];
  return (
    <AbsoluteFill style={{ background: "#0b0b0b" }}>
      <Plate src="photos/brand-activation-2.webp" dur={ROOM} grade="saturate(1.06) contrast(1.06) brightness(0.82)" zoom={[1.06, 1.14]} />
      <Scrim rgb="0,0,0" />
      {cards.map((src, i) => {
        const at = 20 + i * BEAT * 2 + (i === 1 ? BEAT / 2 : 0);
        const s = spring({ frame: f - at, fps: FPS, config: { damping: 12, stiffness: 150, mass: 0.7 } });
        const bob = Math.sin((r - at) / 9 + i) * 5 * u;
        const left = portrait ? 120 + i * 270 : 980 + i * 300;
        const top = portrait ? SAFE.top + 20 + i * 110 : 120 + (i % 2) * 140;
        return (
          <div key={i} style={{ position: "absolute", left: left * u, top: top * u + bob, width: 330 * u, height: 420 * u, borderRadius: 22 * u, overflow: "hidden", border: `${5 * u}px solid ${i === 1 ? GREEN : "#fff"}`, transform: `scale(${s}) rotate(${(i - 1) * 6 + Math.sin(r / 13 + i) * 1.5}deg)`, boxShadow: `0 ${30 * u}px ${60 * u}px rgba(0,0,0,0.5)` }}>
            <Plate src={src} dur={ROOM} grade="saturate(1.05) contrast(1.04)" zoom={[1.15, 1.05]} />
          </div>
        );
      })}
      <Caption r={ROOMS.act} f={f} nameStyle={{ transform: `translateY(${(1 - spring({ frame: f, fps: FPS, config: { damping: 14, stiffness: 170 } })) * 40 * u}px)` }} />
    </AbsoluteFill>
  );
};

/* Resolve: five rooms as five strips, then the crew on the client film, then "One crew." */
const Crew: React.FC = () => {
  const r = useCurrentFrame();
  const f = r - PRE;
  const { u, portrait } = useDim();
  const strips = ["photos/conferences-seminar.webp", "photos/corporate-2.webp", "photos/live-events-4.webp", "photos/social-events-3.webp", "photos/brand-activation-2.webp"];
  const close = fade(f, 48, 70);
  const film = ["film/rigging-1920.mp4", "film/trucks-1920.mp4", "film/workshop-1920.mp4"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence from={56}>
        {film.map((src, i) => (
          <Sequence key={src} from={i * 42} durationInFrames={i === 2 ? 200 : 54}>
            <AbsoluteFill style={{ opacity: fade(r - 56 - i * 42, 0, 12) }}>
              {/* The film is 25 fps; playbackRate 1.2 maps one source frame to every 30 fps output frame (v1 repeated every 6th). */}
              <OffthreadVideo src={staticFile(src)} muted playbackRate={1.2} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.06) saturate(0.88) brightness(0.86)" }} />
            </AbsoluteFill>
          </Sequence>
        ))}
        <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,0.75), rgba(0,0,0,0.1) 60%)" }} />
      </Sequence>
      <AbsoluteFill style={{ display: "flex", flexDirection: portrait ? "column" : "row", opacity: 1 - close }}>
        {strips.map((src, i) => {
          const s = ramp(f, i * 4, 22 + i * 4);
          return (
            <div key={src} style={{ position: "relative", flex: 1, overflow: "hidden", transform: portrait ? `translateX(${(1 - s) * (i % 2 ? 100 : -100)}%)` : `translateY(${(1 - s) * (i % 2 ? 100 : -100)}%)` }}>
              <Plate src={src} dur={80} grade="saturate(0.9) contrast(1.06) brightness(0.8)" zoom={[1.2, 1.1]} />
              <div style={{ position: "absolute", left: 24 * u, top: 24 * u, fontFamily: SAIRA, fontWeight: 600, fontSize: 30 * u, color: GREEN, letterSpacing: "0.2em" }}>0{i + 1}</div>
            </div>
          );
        })}
      </AbsoluteFill>
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", flexDirection: "column", color: "#fff", fontFamily: INTER, fontWeight: 600, letterSpacing: "-0.03em", textShadow: "0 2px 30px rgba(0,0,0,0.55)" }}>
        <div style={{ fontSize: 120 * u, opacity: fade(f, 12, 26) * (1 - fade(f, 48, 60)) }}>Five rooms.</div>
        <div style={{ fontSize: 176 * u, opacity: fade(f, 66, 86), transform: `translateY(${(1 - ramp(f, 66, 94)) * 36 * u}px)`, marginTop: -110 * u }}>One crew.</div>
      </div>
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

/* Logo: glyphs draw on as light, fill green on the beat, a light sweep crosses, the frame keeps a slow push-in. */
const LogoResolve: React.FC = () => {
  const r = useCurrentFrame();
  const f = r - PRE;
  const { u, portrait } = useDim();
  const W = (portrait ? 820 : 1000) * u;
  const sx = interpolate(f, [76, 116], [-60, 270], { ...C, easing: Easing.inOut(Easing.cubic) });
  const push = 1 + 0.045 * interpolate(r, [0, T.end - T.logo + PRE], [0, 1], { ...C, easing: Easing.out(Easing.quad) });
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, #0d1309 0%, #000 70%)", alignItems: "center", justifyContent: "center" }}>
      <div style={{ width: W, transform: `scale(${push})`, filter: `drop-shadow(0 0 ${30 * u * ramp(f, 30, 60)}px rgba(135,190,69,0.4))` }}>
        <svg viewBox="-2 -2 207 104" width={W} style={{ overflow: "visible" }}>
          <defs>
            <linearGradient id="rooms-sweep" gradientUnits="userSpaceOnUse" x1={sx - 26} y1={0} x2={sx + 26} y2={0}>
              <stop offset="0" stopColor="#fff" stopOpacity={0} />
              <stop offset="0.5" stopColor="#fff" stopOpacity={0.7} />
              <stop offset="1" stopColor="#fff" stopOpacity={0} />
            </linearGradient>
          </defs>
          {GLYPHS.map((d, i) => {
            const draw = ramp(f, i * 3, 26 + i * 3);
            const fill = ramp(f, 30 + i * (BEAT / 3), 40 + i * (BEAT / 3));
            return <path key={i} d={d} pathLength={1} fillRule="evenodd" fill={GREEN} fillOpacity={fill} stroke={fill > 0.9 ? GREEN : "#eaffd2"} strokeWidth={0.8} strokeDasharray={1} strokeDashoffset={1 - draw} />;
          })}
          {f > 70 ? GLYPHS.map((d, i) => <path key={`s${i}`} d={d} fillRule="evenodd" fill="url(#rooms-sweep)" style={{ mixBlendMode: "screen" }} />) : null}
        </svg>
        <div style={{ marginTop: 26 * u, textAlign: "center", whiteSpace: "nowrap", fontFamily: SAIRA, fontWeight: 600, fontSize: (portrait ? 27 : 30) * u, color: "#e7efe0", letterSpacing: `${interpolate(f, [50, 100], [0.8, portrait ? 0.32 : 0.42], { ...C, easing: Easing.out(Easing.cubic) })}em`, opacity: fade(f, 50, 76) }}>
          SOUND LIGHT AV &amp; PRODUCTION
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* Intro: the truss is already flying in on frame 0 and the title lands inside the first second (v1 sat on black ~1 s). */
const Intro: React.FC = () => {
  const f = useCurrentFrame();
  const { u, w, portrait } = useDim();
  const x = interpolate(f, [0, 26], [-0.7 * w, 0], { ...C, easing: (t) => 1 - Math.pow(1 - t, 4) });
  return (
    <AbsoluteFill style={{ background: "#000", alignItems: "center", justifyContent: "center" }}>
      <div style={{ position: "absolute", top: "50%", left: 0, transform: `translate(${x}px, ${-40 * u}px)` }}>
        <Truss len={w} thick={80 * u} vertical={false} glow={0.6 + 0.4 * Math.sin(f / 6)} />
      </div>
      <div style={{ position: "absolute", top: `calc(50% + ${70 * u}px)`, width: "100%", textAlign: "center", color: "#fff", fontFamily: SAIRA, fontWeight: 800, textTransform: "uppercase", fontSize: (portrait ? 92 : 110) * u, letterSpacing: "0.06em" }}>
        {["Five", "rooms,", "one", "crew."].map((wd, i) => (
          <span key={i} style={{ display: "inline-block", marginRight: 26 * u, opacity: fade(f, 10 + i * 6, 22 + i * 6), transform: `translateY(${(1 - ramp(f, 10 + i * 6, 28 + i * 6)) * 50 * u}px)`, color: i >= 2 ? GREEN : "#fff" }}>{wd}</span>
        ))}
      </div>
    </AbsoluteFill>
  );
};

type Kind = "truss" | "beam" | "bloom" | "led" | "whip" | "flare";
/** Transitions that move get real sub-frame motion blur (180-degree shutter, per Dump/entries/claude-opus-video-motion-blur.md). */
const MOVES: Kind[] = ["truss", "whip", "beam"];

/** Reads its own frame, so CameraMotionBlur's sub-frame samples move the transition too, not only the room under it. */
const Xin: React.FC<{ kind: Kind; children: React.ReactNode }> = ({ kind, children }) => {
  const f = useCurrentFrame();
  return <Reveal kind={kind} p={interpolate(f, [0, XF], [0, 1], C)}>{children}</Reveal>;
};

/** A room Sequence's body: the transition in, with motion blur only on frames that move (`blur` adds in-room windows). */
const Room: React.FC<{ kind: Kind; blur?: (f: number) => boolean; children: React.ReactNode }> = ({ kind, blur, children }) => {
  const f = useCurrentFrame();
  const inner = <Xin kind={kind}>{children}</Xin>;
  const on = (MOVES.includes(kind) && f <= XF) || (blur ? blur(f - PRE) : false);
  return on ? <CameraMotionBlur shutterAngle={180} samples={6}>{inner}</CameraMotionBlur> : inner;
};

const at = (start: number, len: number) => ({ from: start, durationInFrames: len });
/** Corp's slices slide for the first ~13 frames of bars 2 and 3. */
const corpBlur = (f: number) => f >= BAR && mod(f, BAR) < 14;

export const RoomsReel: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Sequence {...at(T.intro, T.conf + PRE)}><Intro /></Sequence>
    <Sequence {...at(T.conf - PRE, ROOM)}><Room kind="truss"><Conf /></Room></Sequence>
    <Sequence {...at(T.corp - PRE, ROOM)}><Room kind="whip" blur={corpBlur}><Corp /></Room></Sequence>
    <Sequence {...at(T.live - PRE, ROOM)}><Room kind="beam"><Live /></Room></Sequence>
    <Sequence {...at(T.social - PRE, ROOM)}><Room kind="bloom"><Social /></Room></Sequence>
    <Sequence {...at(T.act - PRE, ROOM)}><Room kind="led"><Act /></Room></Sequence>
    <Sequence {...at(T.crew - PRE, T.logo - T.crew + XF)}><Room kind="truss"><Crew /></Room></Sequence>
    <Sequence {...at(T.logo - PRE, T.end - T.logo + PRE)}><Room kind="flare"><LogoResolve /></Room></Sequence>
    <Vignette k={0.42} />
    <Grain amount={0.06} />
  </AbsoluteFill>
);
