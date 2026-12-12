import React, { useMemo } from "react";
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Lockup, LK } from "../Lockup";

/** Film 9 — One studio (the studio, all services). R4/R12 mixed-media collage (real photos as torn cut-outs, tape,
 *  halftone, paper) held by R2/R27 Swiss rules (grid, numerals, mono labels, one idea per frame).
 *  Problem → solution → eight services → outcome → its own ending (the lockup taped to the page). 45.5 s at 60 fps. */
export const COLLAGE_FPS = 60;
const MAIN = 37.5;
const END = 8;
export const COLLAGE_FRAMES = Math.round((MAIN + END) * COLLAGE_FPS);
const AV = '"Avenir Next", Avenir, "Helvetica Neue", sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';
const PAPER = "#efe9dd";

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const expoInOut = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2);
const backOut = (x: number, s = 1.5) => 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

/** a torn-paper polygon (percent coords) with a jagged edge, seeded */
const torn = (seed: number, amp = 1.6) => {
  const pts: string[] = [];
  const n = 26;
  const edge = (fx: (k: number) => [number, number], off: number) => {
    for (let k = 0; k <= n; k++) {
      const [x, y] = fx(k / n);
      const j = (rnd(seed * 31 + k + off) - 0.5) * amp;
      pts.push(`${(x + (off % 2 ? j : 0)).toFixed(2)}% ${(y + (off % 2 ? 0 : j)).toFixed(2)}%`);
    }
  };
  edge((k) => [k * 100, 1], 0);
  edge((k) => [99, k * 100], 1);
  edge((k) => [100 - k * 100, 99], 2);
  edge((k) => [1, 100 - k * 100], 3);
  return `polygon(${pts.join(",")})`;
};

const Tape: React.FC<{ x: number; y: number; w: number; rot: number }> = ({ x, y, w, rot }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: w * 0.28, transform: `rotate(${rot}deg)`, background: "rgba(246,240,222,0.78)", boxShadow: "0 1px 2px rgba(0,0,0,0.12)", clipPath: torn(Math.round(x + y), 3), mixBlendMode: "normal" }} />
);

/** a photo cut-out: white paper border, torn edge, soft shadow, optional halftone/duotone, two tape strips */
const Cut: React.FC<{ src: string; w: number; h: number; seed: number; duo?: boolean; halftone?: boolean; tape?: boolean }> = ({ src, w, h, seed, duo, halftone, tape = true }) => {
  const clip = useMemo(() => torn(seed), [seed]);
  return (
    <div style={{ position: "relative", width: w, height: h, filter: "drop-shadow(0 18px 22px rgba(30,20,10,0.22)) drop-shadow(0 2px 3px rgba(30,20,10,0.18))" }}>
      <div style={{ position: "absolute", inset: 0, background: "#faf8f3", clipPath: clip }} />
      <div style={{ position: "absolute", inset: w * 0.025, clipPath: clip, overflow: "hidden" }}>
        <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: duo ? "grayscale(1) contrast(1.25) brightness(1.05)" : "saturate(1.05) contrast(1.05)" }} />
        {duo && <div style={{ position: "absolute", inset: 0, background: LK.violet, mixBlendMode: "screen", opacity: 0.55 }} />}
        {duo && <div style={{ position: "absolute", inset: 0, background: LK.ink, mixBlendMode: "multiply", opacity: 0.25 }} />}
        {halftone && <div style={{ position: "absolute", inset: 0, backgroundImage: "radial-gradient(rgba(23,17,43,0.55) 30%, transparent 32%)", backgroundSize: "7px 7px", mixBlendMode: "multiply", opacity: 0.35 }} />}
      </div>
      {tape && (
        <>
          <Tape x={-w * 0.04} y={-h * 0.03} w={w * 0.22} rot={-14 + rnd(seed) * 8} />
          <Tape x={w * 0.82} y={h * 0.9} w={w * 0.22} rot={-10 + rnd(seed + 3) * 8} />
        </>
      )}
    </div>
  );
};

const SERVICES: { n: string; name: string; line: string; img: string; sub: string; duo?: boolean }[] = [
  { n: "01", name: "Design & branding", line: "Identities, key art, wayfinding, motion kits.", img: "series/collage/brand.png", sub: "series/collage/content.jpg" },
  { n: "02", name: "Websites & apps", line: "Conference sites, registration, check-in, dashboards.", img: "series/collage/web.jpg", sub: "series/collage/brand.png" },
  { n: "03", name: "Event management", line: "Planning, vendors, crew, show-calling.", img: "series/collage/event.jpg", sub: "series/collage/mice.jpg", duo: true },
  { n: "04", name: "Production & sets", line: "Stages, LED walls, lighting, rigging.", img: "series/collage/production.jpg", sub: "series/collage/pco.jpg" },
  { n: "05", name: "Content & motion", line: "Stage content, films, LED wall shows.", img: "series/collage/content.jpg", sub: "series/collage/production.jpg" },
  { n: "06", name: "Conferences & PCO", line: "Congresses, abstracts, badging, certificates.", img: "series/collage/pco.jpg", sub: "series/collage/mice.jpg", duo: true },
  { n: "07", name: "Brand activations", line: "Experiences people step into.", img: "series/collage/activation.jpg", sub: "series/collage/event.jpg" },
  { n: "08", name: "MICE & corporate", line: "Meetings, travel, launches, annual days.", img: "series/collage/mice.jpg", sub: "series/collage/web.jpg", duo: true },
];
const VENDORS = ["AV vendor", "PRINT SHOP", "Web agency", "DÉCOR", "registration desk", "Content team"];
const VFONTS = ['Georgia, serif', MONO, '"Avenir Next Condensed", sans-serif', '"Times New Roman", serif', '"Helvetica Neue", sans-serif', 'Courier, monospace'];

const Main: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const pad = portrait ? 60 : 72;
  const big = portrait ? 120 : 132;
  const items: React.ReactNode[] = [];

  // 0–5 problem: mismatched vendor scraps pile up; 5–9 they fly off and one clean card says ONE STUDIO
  if (t < 9) {
    const off = expoInOut(pr(t, 4.9, 5.6));
    VENDORS.forEach((v, i) => {
      const at = 0.3 + i * 0.35;
      const a = backOut(pr(t, at, at + 0.4));
      if (a <= 0) return;
      const x = W * (0.12 + rnd(i * 3) * 0.5) + off * (rnd(i) - 0.5) * W * 2;
      const y = H * (portrait ? 0.38 : 0.3) + rnd(i * 5) * H * 0.38 - off * H * 0.8;
      const rot = (rnd(i * 7) - 0.5) * 30 + off * 90;
      const w = portrait ? 420 : 460;
      items.push(
        <div key={v} style={{ position: "absolute", left: x, top: y, width: w, transform: `rotate(${rot}deg) scale(${a})`, filter: "drop-shadow(0 10px 14px rgba(30,20,10,0.2))" }}>
          <div style={{ background: ["#fff7c2", "#ffffff", "#ffd8e6", "#e6f0ff", "#f2f2f2", "#e9ffe6"][i], clipPath: torn(i + 40, 2.4), padding: "34px 30px", fontFamily: VFONTS[i], fontSize: 46, color: "#333", fontWeight: i % 2 ? 700 : 400 }}>
            {v}
            <div style={{ fontSize: 22, marginTop: 10, opacity: 0.6 }}>{["brief_v3_FINAL.pdf", "proof 2 of 5", "need content by Fri", "colours?", "who has the list", "logo files pls"][i]}</div>
          </div>
        </div>,
      );
    });
    items.push(
      <div key="p1" style={{ position: "absolute", left: pad, top: portrait ? 150 : 90 }}>
        <Line t={t} at={0.4} out={4.9} size={big}>Six vendors.</Line>
        <Line t={t} at={1.6} out={4.9} size={big} color={LK.violet}>Six briefs.</Line>
      </div>,
    );
    if (t > 5.2) {
      const a = backOut(pr(t, 5.4, 6.0), 1.3);
      items.push(
        <div key="one" style={{ position: "absolute", left: W / 2, top: H / 2, transform: `translate(-50%,-50%) rotate(${(1 - a) * -8}deg) scale(${a})` }}>
          <div style={{ background: "#faf8f3", clipPath: torn(77, 1.2), padding: portrait ? "70px 70px" : "70px 110px", filter: "drop-shadow(0 18px 22px rgba(30,20,10,0.22))" }}>
            <div style={{ fontFamily: AV, fontWeight: 700, fontSize: big * 1.15, color: LK.ink, letterSpacing: -4, lineHeight: 1 }}>One studio<span style={{ color: LK.violet }}>.</span></div>
            <div style={{ fontFamily: MONO, fontSize: 22, letterSpacing: 3, marginTop: 20, color: LK.ink, opacity: expoOut(pr(t, 6.2, 6.8)) }}>EIGHT SERVICES · ONE TEAM · ONE BRIEF</div>
          </div>
          <Tape x={-30} y={-24} w={180} rot={-12} />
          <Tape x={portrait ? 560 : 820} y={portrait ? 230 : 210} w={180} rot={8} />
        </div>,
      );
    }
  }

  // 9–33 eight services, 3 s each: the page fills, one cut-out per beat-bar, Swiss labels hold the grid
  if (t >= 9 && t < 33) {
    const i = Math.min(7, Math.floor((t - 9) / 3));
    for (let j = Math.max(0, i - 2); j <= i; j++) {
      const s = SERVICES[j];
      const lt = t - 9 - j * 3;
      const a = expoOut(pr(lt, 0, 0.6));
      const depth = i - j;
      const mw = portrait ? W * 0.84 : W * 0.5;
      const mh = mw * (portrait ? 0.78 : 0.66);
      const x = portrait ? W * 0.08 + depth * 26 : W * 0.44 + depth * 30;
      const y = (portrait ? H * 0.2 : H * 0.14) + depth * 22 + (1 - a) * H * 0.6;
      const rot = (rnd(j * 9) - 0.5) * 7 + (1 - a) * 12 - depth * 2;
      items.push(
        <div key={`m${j}`} style={{ position: "absolute", left: x, top: y, transform: `rotate(${rot}deg)`, opacity: depth > 1 ? 0.55 : 1 }}>
          <Cut src={s.img} w={mw} h={mh} seed={j + 1} duo={s.duo} halftone={j % 2 === 1} />
        </div>,
      );
      if (j === i) {
        const b = expoOut(pr(lt, 0.35, 0.95));
        const sw = mw * 0.42;
        items.push(
          <div key={`s${j}`} style={{ position: "absolute", left: portrait ? W * 0.5 : W * 0.33, top: (portrait ? H * 0.2 + mh * 0.7 : H * 0.14 + mh * 0.68) + (1 - b) * 200, transform: `rotate(${(rnd(j * 13) - 0.5) * 10}deg)`, opacity: b }}>
            <Cut src={s.sub} w={sw} h={sw * 0.72} seed={j + 20} duo={!s.duo} tape={false} />
          </div>,
        );
      }
    }
    const s = SERVICES[i];
    const lt = t - 9 - i * 3;
    items.push(
      <div key={`txt${i}`} style={{ position: "absolute", left: pad, top: portrait ? H * 0.68 : H * 0.18, width: portrait ? W - pad * 2 : W * 0.34 }}>
        <div style={{ fontFamily: AV, fontWeight: 700, fontSize: portrait ? 220 : 240, lineHeight: 0.85, color: LK.violet, letterSpacing: -10, opacity: expoOut(pr(lt, 0.05, 0.4)), transform: `translateY(${(1 - expoOut(pr(lt, 0.05, 0.5))) * 40}px)` }}>{s.n}</div>
        <Line t={lt} at={0.15} out={2.75} size={portrait ? 84 : 72}>{s.name}</Line>
        <div style={{ fontFamily: MONO, fontSize: portrait ? 24 : 22, color: LK.ink, marginTop: 16, letterSpacing: 1, opacity: expoOut(pr(lt, 0.5, 1)) * (1 - pr(lt, 2.75, 2.95)) }}>{s.line}</div>
      </div>,
    );
  }

  // 33–37.5 outcome: all eight on one page
  if (t >= 33) {
    const lt = t - 33;
    const cols = portrait ? 2 : 4;
    const cw = (W - pad * 2 - (cols - 1) * 24) / cols;
    const chh = cw * 0.7;
    SERVICES.forEach((s, j) => {
      const a = expoOut(pr(lt, j * 0.08, j * 0.08 + 0.6));
      const c = j % cols;
      const r = Math.floor(j / cols);
      items.push(
        <div key={`o${j}`} style={{ position: "absolute", left: pad + c * (cw + 24), top: (portrait ? H * 0.12 : H * 0.12) + r * (chh + (portrait ? 30 : 40)) + (1 - a) * 80, transform: `rotate(${(rnd(j * 17) - 0.5) * 5}deg)`, opacity: a }}>
          <Cut src={s.img} w={cw} h={chh} seed={j + 60} duo={s.duo} tape={j % 3 === 0} />
          <div style={{ fontFamily: MONO, fontSize: 18, marginTop: 10, color: LK.ink }}>{`${s.n} ${s.name.toUpperCase()}`}</div>
        </div>,
      );
    });
    items.push(
      <div key="out" style={{ position: "absolute", left: pad, bottom: portrait ? 180 : 90, background: PAPER, padding: "16px 22px 10px 0" }}>
        <Line t={lt} at={1.0} size={portrait ? 66 : 84}>Everything an event needs<span style={{ color: LK.violet }}>.</span></Line>
        <Line t={lt} at={1.4} size={portrait ? 66 : 84} color={LK.violet}>One team.</Line>
      </div>,
    );
  }

  const chap = t < 5 ? "THE PROBLEM" : t < 9 ? "THE STUDIO" : t < 33 ? SERVICES[Math.min(7, Math.floor((t - 9) / 3))].name.toUpperCase() : "EVERYTHING";
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <Grain />
      {items}
      <AbsoluteFill style={{ padding: pad, fontFamily: MONO, fontSize: 16, letterSpacing: 2, color: LK.ink, pointerEvents: "none" }}>
        <div style={{ display: "flex", justifyContent: "space-between", opacity: 0.8 }}>
          <span>PURPLEHAT EVENTS — THE STUDIO</span>
          <span>{chap}</span>
        </div>
        <div style={{ position: "absolute", left: pad, right: pad, bottom: pad, height: 3, background: "rgba(23,17,43,0.12)" }}>
          <div style={{ height: 3, width: `${cl(t / MAIN) * 100}%`, background: LK.violet }} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Line: React.FC<{ t: number; at: number; out?: number; size: number; color?: string; children: React.ReactNode }> = ({ t, at, out = 999, size, color = LK.ink, children }) => {
  const a = expoOut(pr(t, at, at + 0.55));
  const b = expoInOut(pr(t, out, out + 0.35));
  if (a <= 0 || b >= 1) return null;
  return (
    <div style={{ overflow: "hidden", paddingBottom: size * 0.1 }}>
      <div style={{ fontFamily: AV, fontWeight: 700, fontSize: size, letterSpacing: -size * 0.035, lineHeight: 1, color, transform: `translateY(${(1 - a) * 110 - b * 110}%)`, whiteSpace: "nowrap" }}>{children}</div>
    </div>
  );
};

const Grain: React.FC = () => (
  <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, opacity: 0.35, mixBlendMode: "multiply" }}>
    <filter id="papergrain">
      <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves={3} seed={4} />
      <feColorMatrix type="matrix" values="0 0 0 0 0.55  0 0 0 0 0.5  0 0 0 0 0.42  0 0 0 0.35 0" />
    </filter>
    <rect width="100%" height="100%" filter="url(#papergrain)" />
  </svg>
);

/** film 9's own ending: a strip of paper tears away across the page and the lockup is taped underneath */
const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const rip = expoInOut(pr(t, 0.2, 1.4));
  const tape = backOut(pr(t, 2.6, 3.0), 2);
  const fs = H > W ? W * 0.105 : W * 0.06;
  const my = H / 2 - fs * 1.75; // the mark's centre in the lockup column
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <Grain />
      <Lockup p={pr(t, 1.0, 4.0)} W={W} H={H} tagline="ONE STUDIO" />
      {tape > 0 && (
        <>
          <Tape x={W / 2 - fs * 1.6} y={my - fs * 1.3} w={fs * 1.5} rot={-18} />
          <Tape x={W / 2 + fs * 0.4} y={my + fs * 0.7} w={fs * 1.5} rot={-12} />
        </>
      )}
      {/* the torn strip covering the page pulls away diagonally */}
      <div style={{ position: "absolute", left: -W * 0.1, top: lerp(-H * 0.05, -H * 1.3, rip), width: W * 1.2, height: H * 1.1, background: "#e6dfd0", clipPath: torn(91, 2.5), transform: `rotate(${-6 - rip * 8}deg)`, filter: "drop-shadow(0 20px 26px rgba(30,20,10,0.25))" }}>
        <Grain />
      </div>
    </AbsoluteFill>
  );
};

export const Collage: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <Sequence durationInFrames={Math.round(MAIN * fps)}>
        <Main />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/collage_score.wav")} />}
    </AbsoluteFill>
  );
};
