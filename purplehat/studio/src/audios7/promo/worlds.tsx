// Audios 7 "Cue 7" — the hook, Q1 SOUND and Q2 LIGHT. Each world exposes where its cue light's GO lens sits on
// screen, so the next world can open out of that lens (Cue7.tsx). Layers per world: back haze and light,
// the built object, particles and air, then type. Times: hook takes global t; Q1/Q2 take t local to their GO.
import React from "react";
import { AbsoluteFill } from "remotion";
import { C, CueLight, G, GO, Haze, Layout, Rise, act, beatPulse, cl, expoIn, expoInOut, expoOut, goLens, lerp, pr, rand, settle, sineInOut } from "./kit";

const Dust: React.FC<{ L: Layout; t: number; n: number; lx: number; ly: number; light: number; tint: string; seed: number }> = ({ L, t, n, lx, ly, light, tint, seed }) => (
  <AbsoluteFill>
    {Array.from({ length: n }).map((_, i) => {
      const x = rand(i, seed) * L.W + Math.sin(t * 0.7 + i) * 18 * L.u;
      const y = (((rand(i, seed + 1) * L.H - t * L.u * (10 + 22 * rand(i, seed + 2))) % L.H) + L.H) % L.H;
      const r = (1.2 + 3.2 * rand(i, seed + 3)) * L.u;
      const near = Math.exp(-Math.hypot(x - lx, y - ly) / (380 * L.u));
      return (
        <div
          key={i}
          style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%", background: near * light > 0.15 ? tint : "#dfe6d8", opacity: 0.06 + 0.8 * near * light }}
        />
      );
    })}
  </AbsoluteFill>
);

const Bokeh: React.FC<{ L: Layout; t: number; spread: number; seed: number; tint: string }> = ({ L, t, spread, seed, tint }) => (
  <AbsoluteFill style={{ filter: `blur(${10 * L.u}px)` }}>
    {Array.from({ length: 7 }).map((_, i) => {
      const r = (50 + 80 * rand(i, seed)) * L.u;
      const x = L.cx + (rand(i, seed + 1) * 2 - 1) * L.W * 0.62 * spread + Math.sin(t * 0.3 + i) * 20 * L.u;
      const y = L.cy + (rand(i, seed + 2) * 2 - 1) * L.H * 0.55 * spread;
      return <div key={i} style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: "50%", background: i % 3 ? C.tungsten : tint, opacity: 0.05 + 0.07 * rand(i, seed + 3) }} />;
    })}
  </AbsoluteFill>
);

// ================================================================ HOOK (global t, 0 to the Q1 portal)
export const hookPose = (L: Layout) => ({ x: L.cx, y: L.cy + 250 * L.u, s: 1.5 * L.u });
export const hookLens = (t: number, L: Layout) => {
  const p = hookPose(L);
  return goLens(p.x, p.y, p.s, act(t));
};

export const Hook: React.FC<{ t: number; L: Layout }> = ({ t, L }) => {
  const a = act(t);
  const P = hookPose(L);
  const u = L.u;
  const lens = goLens(P.x, P.y, P.s, a);
  const redY = P.y - 238 * P.s;
  const lit = expoOut(pr(t, 0.05, 0.8));
  const push = 1 + 0.04 * sineInOut(t / 2);
  const deskY = P.y + 2 * u;
  return (
    <AbsoluteFill style={{ background: C.ink, transform: `scale(${push})`, transformOrigin: `${lens.x}px ${lens.y}px` }}>
      {/* L1: air behind the box, lit by whichever lamp is on */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at ${lens.x}px ${lens.y}px, rgba(135,190,69,${0.34 * cl(a.green)}) 0px, rgba(0,0,0,0) ${760 * u}px), radial-gradient(circle at ${P.x}px ${redY}px, rgba(232,53,43,${0.2 * a.red}) 0px, rgba(0,0,0,0) ${520 * u}px), radial-gradient(ellipse 70% 40% at 78% 20%, rgba(169,200,255,${0.07 * lit}) 0, rgba(0,0,0,0) 70%)`,
        }}
      />
      <Haze L={L} t={t} id="a7h-haze" rgb={[0.42, 0.5, 0.36]} amount={0.06 + 0.3 * cl(a.green) + 0.14 * a.red} />
      {/* L2: the desk, its light pools and the box's reflection */}
      <svg width={L.W} height={L.H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="a7h-desk" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#15171a" />
            <stop offset="1" stopColor="#020303" />
          </linearGradient>
          <radialGradient id="a7h-poolG">
            <stop offset="0" stopColor={C.green} stopOpacity={0.7} />
            <stop offset="1" stopColor={C.green} stopOpacity={0} />
          </radialGradient>
          <radialGradient id="a7h-poolR">
            <stop offset="0" stopColor={C.red} stopOpacity={0.6} />
            <stop offset="1" stopColor={C.red} stopOpacity={0} />
          </radialGradient>
        </defs>
        <rect x={0} y={deskY} width={L.W} height={L.H - deskY} fill="url(#a7h-desk)" />
        <rect x={0} y={deskY} width={L.W} height={2 * u} fill="#9fb4c8" opacity={0.18 * lit} />
        <ellipse cx={P.x} cy={deskY + 40 * u} rx={520 * u} ry={90 * u} fill="url(#a7h-poolG)" opacity={0.7 * cl(a.green)} style={{ mixBlendMode: "screen" }} />
        <ellipse cx={P.x} cy={deskY + 30 * u} rx={320 * u} ry={60 * u} fill="url(#a7h-poolR)" opacity={0.45 * a.red} style={{ mixBlendMode: "screen" }} />
        <ellipse cx={P.x} cy={deskY + 4 * u} rx={170 * u * (1 / Math.sqrt(a.sq))} ry={14 * u} fill="#000" opacity={0.7 * (1 - 0.6 * a.hop)} />
      </svg>
      <AbsoluteFill style={{ transform: "scaleY(-1)", transformOrigin: `0px ${deskY}px`, opacity: 0.16, filter: `blur(${6 * u}px)` }}>
        <CueLight L={L} x={P.x} y={P.y} s={P.s} a={a} id="a7h-refl" lit={lit} />
      </AbsoluteFill>
      {/* L3: the character */}
      <CueLight L={L} x={P.x} y={P.y} s={P.s} a={a} id="a7h-cue" lit={lit} sway={a.hop * 30} />
      {/* L4: dust in the lamp light, then out-of-focus foreground */}
      <Dust L={L} t={t} n={70} lx={lens.x} ly={lens.y} light={Math.max(cl(a.green), 0.6 * a.red)} tint={a.green > a.red ? "#CDEFA6" : "#FFB0A3"} seed={3} />
      <Bokeh L={L} t={t} spread={1.1} seed={9} tint={C.green} />
    </AbsoluteFill>
  );
};

// ================================================================ Q1 SOUND (t local to GO[1])
const CAB_W = 1000;
const CAB_H = 270;
const GAP = 18;
const SPLAY = [0, 0.8, 1.6, 2.6, 4, 5.6, 7.6, 10]; // J-curve, cumulative degrees
const rad = (d: number) => (d * Math.PI) / 180;
const CABS = SPLAY.map((sp, k) => {
  let y = 0;
  for (let j = 0; j < k; j++) y += CAB_H * Math.cos(rad(SPLAY[j] * 2)) + GAP;
  return { k, x: -sp * 9, y, h: CAB_H * Math.cos(rad(sp * 2)), top: CAB_H * Math.sin(rad(sp * 2)) * 0.9 };
});
const HANG_H = CABS[7].y + CABS[7].h;
const FRAME_Y = -70;
const HERO = { x: CABS[2].x - 300, y: CABS[2].y + CABS[2].h / 2, r: 105 };
const LAMP_S = 0.9;
const LAMP_W = { x: 600, y: FRAME_Y + 30 + 392 * LAMP_S };
const WOOFERS = CABS.flatMap((c) => [-300, 300].map((dx) => ({ x: c.x + dx, y: c.y + c.h / 2, hero: c.k === 2 && dx < 0 })));

export const q1Cam = (t: number, L: Layout) => {
  const m = Math.min(L.W, L.H);
  const zClose = (0.34 * m) / HERO.r;
  const zFar = Math.min((0.74 * L.H) / (HANG_H + 700), (0.66 * L.W) / 1400);
  const p = expoInOut(pr(t, 0.8, 3.2));
  const q = sineInOut(pr(t, 3.2, 4.0));
  const z = Math.exp(lerp(Math.log(zClose), Math.log(zFar), p)) * (1 + 0.12 * q);
  const x = lerp(lerp(HERO.x, 60, p), LAMP_W.x, 0.3 * q);
  const y = lerp(lerp(HERO.y, HANG_H / 2 - 160, p), LAMP_W.y - 150, 0.3 * q);
  const sh = beatPulse(t + GO[1], GO[1], GO[2]) * 4 * L.u * (1 - 0.6 * p);
  return { z, x, y, sx: sh * 0.5, sy: sh, p };
};
const toScreen = (wx: number, wy: number, c: ReturnType<typeof q1Cam>, L: Layout) => ({ x: L.cx + (wx - c.x) * c.z + c.sx, y: L.cy + (wy - c.y) * c.z + c.sy });
export const q1Lens = (t: number, L: Layout) => {
  const c = q1Cam(t, L);
  const p = toScreen(LAMP_W.x, LAMP_W.y, c, L);
  return goLens(p.x, p.y, LAMP_S * c.z, act(t + GO[1]));
};

const Woofer: React.FC<{ x: number; y: number; ky: number; e: number; glow: number }> = ({ x, y, ky, e, glow }) => (
  <g transform={`translate(${x} ${y}) scale(1 ${ky})`}>
    <circle r={118} fill="#08090a" stroke="#2a2d31" strokeWidth={3} />
    {Array.from({ length: 8 }).map((_, i) => (
      <circle key={i} cx={112 * Math.cos((i * Math.PI) / 4 + 0.39)} cy={112 * Math.sin((i * Math.PI) / 4 + 0.39)} r={3.5} fill="#4a4e54" />
    ))}
    <circle r={105} fill="url(#a7q1-surround)" />
    <g transform={`scale(${1 + 0.055 * e})`}>
      <circle r={90} fill="url(#a7q1-cone)" />
      {[30, 45, 60, 75].map((rr) => (
        <circle key={rr} r={rr} fill="none" stroke="#ffffff" strokeOpacity={0.035 + 0.02 * e} strokeWidth={1.4} />
      ))}
      <circle r={31} fill="url(#a7q1-cap)" />
      <circle r={31} fill="url(#a7q1-capGlow)" opacity={glow} />
      <ellipse cx={-8} cy={-12} rx={13} ry={6} fill="#fff" opacity={0.16 + 0.1 * e} />
    </g>
  </g>
);

const Hang: React.FC<{ tg: number; e: number; glow: number; grille: number; rings: boolean }> = ({ tg, e, glow, grille, rings }) => (
  <g>
    {/* chain hoists and the fly frame */}
    {[-420, 420].map((hx) => (
      <g key={hx}>
        <line x1={hx} y1={FRAME_Y - 4000} x2={hx} y2={FRAME_Y - 380} stroke="#3b3f45" strokeWidth={9} strokeDasharray="16 7" />
        <rect x={hx - 75} y={FRAME_Y - 380} width={150} height={190} rx={18} fill="url(#a7q1-powder)" stroke="#33373c" strokeWidth={2} />
        <rect x={hx - 52} y={FRAME_Y - 350} width={104} height={22} rx={4} fill="#1d2023" />
        <line x1={hx} y1={FRAME_Y - 190} x2={hx} y2={FRAME_Y - 30} stroke="#4a4e54" strokeWidth={9} strokeDasharray="16 7" />
      </g>
    ))}
    <rect x={-620} y={FRAME_Y - 30} width={1240} height={60} rx={6} fill="url(#a7q1-alu)" stroke="#4a4e54" strokeWidth={2} />
    {[-560, -280, 0, 280, 560].map((px) => (
      <circle key={px} cx={px} cy={FRAME_Y} r={9} fill="#0c0d0f" stroke="#62676e" strokeWidth={2} />
    ))}
    {CABS.map((c) => (
      <g key={c.k} transform={`translate(${c.x} ${c.y})`}>
        {c.top > 1 && <rect x={-CAB_W / 2} y={-c.top} width={CAB_W} height={c.top} fill="#1d1f22" />}
        <rect x={-CAB_W / 2 - 24} y={6} width={24} height={c.h - 12} fill="url(#a7q1-alu)" />
        <rect x={CAB_W / 2} y={6} width={24} height={c.h - 12} fill="url(#a7q1-alu)" />
        <rect x={-CAB_W / 2} y={0} width={CAB_W} height={c.h} rx={10} fill="url(#a7q1-cab)" stroke="#2c2f33" strokeWidth={2} />
        <Woofer x={-300} y={c.h / 2} ky={c.h / CAB_H} e={e} glow={c.k === 2 ? glow : 0} />
        <Woofer x={300} y={c.h / 2} ky={c.h / CAB_H} e={e} glow={0} />
        <rect x={-120} y={10} width={240} height={c.h - 20} rx={8} fill="url(#a7q1-horn)" />
        <rect x={-14} y={16} width={28} height={c.h - 32} rx={4} fill="#030304" />
        <rect x={-CAB_W / 2} y={0} width={CAB_W} height={c.h} rx={10} fill="url(#a7q1-perf)" opacity={grille} />
        <rect x={-CAB_W / 2 + 30} y={c.h - 22} width={70} height={9} rx={2} fill="#2a2d31" opacity={0.8} />
      </g>
    ))}
    {rings &&
      G.q1rings.map((rt, j) => {
        const tau = tg - rt;
        if (tau < 0 || tau > 1.6) return null;
        const R = 105 + 760 * Math.pow(tau, 0.75);
        const o = Math.pow(1 - tau / 1.6, 1.6);
        return (
          <g key={j} filter="url(#a7q1-ringblur)">
            {WOOFERS.map((w, i) => (
              <circle key={i} cx={w.x} cy={w.y} r={R} fill="none" stroke="#CFEFB0" strokeOpacity={(w.hero ? 0.34 : 0.08) * o} strokeWidth={4 + 30 * (1 - tau / 1.6)} />
            ))}
          </g>
        );
      })}
  </g>
);

export const Q1: React.FC<{ t: number; L: Layout }> = ({ t, L }) => {
  const tg = t + GO[1];
  const u = L.u;
  const c = q1Cam(t, L);
  const a = act(tg);
  const e = beatPulse(tg, GO[1], GO[2]);
  const glow = 1 - sineInOut(pr(t, 0.1, 1.3)); // the GO glow cools into the dust cap
  const grille = pr(c.z, 2.6, 0.9) * 0.85;
  const lamp = toScreen(LAMP_W.x, LAMP_W.y, c, L);
  const lens = goLens(lamp.x, lamp.y, LAMP_S * c.z, a);
  const typeX = L.tall ? 80 * u : 120 * u;
  const typeY = L.tall ? 0.69 * L.H : 0.6 * L.H;
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      {/* L1: back light and textured haze, slower than the camera */}
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 60% 45% at ${30 - 6 * c.p}% ${8 + 4 * c.p}%, rgba(255,180,102,${0.12 + 0.12 * c.p}), rgba(0,0,0,0) 70%), radial-gradient(ellipse 50% 50% at 82% 34%, rgba(169,200,255,${0.06 + 0.1 * c.p}), rgba(0,0,0,0) 70%), radial-gradient(circle at 50% 50%, rgba(135,190,69,${0.25 * glow}), rgba(0,0,0,0) 60%)`,
        }}
      />
      <Haze L={L} t={tg} id="a7q1-haze" rgb={[0.6, 0.55, 0.45]} amount={0.12 + 0.16 * c.p} />
      {/* L2 + L3: the hang and its air, through one camera */}
      <svg width={L.W} height={L.H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id="a7q1-surround">
            <stop offset="0.8" stopColor="#0d0e10" />
            <stop offset="0.88" stopColor="#34373c" />
            <stop offset="0.95" stopColor="#141518" />
            <stop offset="1" stopColor="#060607" />
          </radialGradient>
          <radialGradient id="a7q1-cone" cx="0.46" cy="0.42">
            <stop offset="0" stopColor="#26282c" />
            <stop offset="1" stopColor="#0c0d0f" />
          </radialGradient>
          <radialGradient id="a7q1-cap" cx="0.4" cy="0.35">
            <stop offset="0" stopColor="#4a4f56" />
            <stop offset="1" stopColor="#121315" />
          </radialGradient>
          <radialGradient id="a7q1-capGlow" cx="0.45" cy="0.42">
            <stop offset="0" stopColor={C.greenHot} />
            <stop offset="0.5" stopColor={C.green} />
            <stop offset="1" stopColor="#3B5A18" />
          </radialGradient>
          <linearGradient id="a7q1-cab" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#1b1d20" />
            <stop offset="1" stopColor="#0a0b0c" />
          </linearGradient>
          <linearGradient id="a7q1-horn" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#141518" />
            <stop offset="0.5" stopColor="#050506" />
            <stop offset="1" stopColor="#1a1c1f" />
          </linearGradient>
          <linearGradient id="a7q1-alu" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#8d939b" />
            <stop offset="0.45" stopColor="#4c5157" />
            <stop offset="1" stopColor="#25282c" />
          </linearGradient>
          <linearGradient id="a7q1-powder" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#2a2d31" />
            <stop offset="1" stopColor="#0d0e10" />
          </linearGradient>
          <pattern id="a7q1-perf" width={10} height={10} patternUnits="userSpaceOnUse">
            <rect width={10} height={10} fill="#16181b" fillOpacity={0.55} />
            <circle cx={5} cy={5} r={3.2} fill="#000" fillOpacity={0.6} />
          </pattern>
          <filter id="a7q1-ringblur" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation={6} />
          </filter>
        </defs>
        <g transform={`translate(${L.cx + c.sx} ${L.cy + c.sy}) scale(${c.z}) translate(${-c.x} ${-c.y})`}>
          {[-2100, 2100].map((ox) => (
            <g key={ox} transform={`translate(${ox} 260) scale(0.82)`} opacity={0.5}>
              <Hang tg={tg} e={e * 0.6} glow={0} grille={0.85} rings={false} />
            </g>
          ))}
          <Hang tg={tg} e={e} glow={glow} grille={grille} rings />
        </g>
      </svg>
      {/* the character, clamped to the fly frame: it calls Q2 */}
      <CueLight L={L} x={lamp.x} y={lamp.y} s={LAMP_S * c.z} a={a} id="a7q1-cue" clamp rim={C.tungsten} sway={8 * Math.sin(tg * 2.1)} />
      <Dust L={L} t={tg} n={60} lx={lens.x} ly={lens.y} light={Math.max(cl(a.green), 0.6 * a.red, 0.25)} tint="#FFD9A8" seed={21} />
      {/* L4: foreground bokeh that slides out faster than the hang as the camera pulls back */}
      <Bokeh L={L} t={tg} spread={0.8 + 0.8 * c.p} seed={31} tint={C.green} />
      <Rise text="SOUND" t={t} start={0.45} exit={3.25} x={typeX} y={typeY} size={(L.tall ? 250 : 220) * u} ls={0.02} />
      <Rise text="Line arrays, flown or stacked" t={t} start={0.75} exit={3.2} x={typeX + 8 * u} y={typeY + (L.tall ? 262 : 232) * u} size={40 * u} weight={500} color="#C7CCC4" stagger={0.012} />
    </AbsoluteFill>
  );
};

// ================================================================ Q2 LIGHT (t local to GO[2])
export const q2Pose = (L: Layout) => {
  const trussY = (L.tall ? 0.25 : 0.2) * L.H;
  const sp = (L.tall ? 0.19 : 0.15) * L.W;
  return { trussY, sp, heads: [0, 1, 2, 3, 4].map((i) => L.cx + (i - 2) * sp), lamp: { x: L.cx, y: trussY - 36 * L.u, s: 0.42 * L.u } };
};
export const q2Lens = (t: number, L: Layout) => {
  const P = q2Pose(L);
  return goLens(P.lamp.x, P.lamp.y, P.lamp.s, act(t + GO[2]));
};
// Power-up homing, as a real moving head does it (OFL-style 540° pan / 270° tilt): pan runs to its end stop and
// back, tilt follows a beat behind, both overshoot home. Normalised: pan, tilt in -1..1.
const homing = (t: number, i: number) => {
  const d = t - (G.q2home[i] - GO[2]);
  if (d < 0) return { pan: 0, tilt: 0.55 };
  const pan = d < 0.7 ? -sineInOut(d / 0.7) : -1 + settle(d - 0.7, 1.8, 4.2);
  const td = d - 0.15;
  const tilt = td < 0 ? 0.55 : td < 0.6 ? lerp(0.55, -1, sineInOut(td / 0.6)) : -1 + settle(td - 0.6, 2.0, 4.5);
  return { pan, tilt };
};
const FIRE = G.q2fire - GO[2];
const aim = (t: number, i: number, conv: number) => {
  const k = i - 2;
  const targets = [k * 8, k * 17, -k * 13, conv];
  const times = [FIRE, ...G.q2chase.map((c) => c - GO[2])];
  let ang = targets[0];
  for (let j = 1; j < times.length; j++) {
    const d = t - times[j];
    if (d >= 0) ang = lerp(targets[j - 1], targets[j], settle(d, 2.2, 6));
  }
  return ang;
};

export const Q2: React.FC<{ t: number; L: Layout }> = ({ t, L }) => {
  const tg = t + GO[2];
  const u = L.u;
  const P = q2Pose(L);
  const a = act(tg);
  const on = t >= FIRE;
  const len = expoOut(pr(t, FIRE, FIRE + 0.12));
  const flare = on ? 1 + 0.6 * Math.exp(-(t - FIRE) / 0.12) : 0;
  const floorY = L.H * (L.tall ? 0.9 : 0.93);
  const push = 1 + 0.05 * sineInOut(t / 4);
  const snapIn = expoIn(pr(t, 0, 0.3));
  const hazeLift = on ? 0.22 + 0.1 * beatPulse(tg, G.q2fire, GO[3]) : 0.08;
  const heads = P.heads.map((hx, i) => {
    const h = homing(t, i);
    const lensRest = { x: hx, y: P.trussY + 194 * u };
    const conv = (Math.atan2(L.cx - hx, floorY - lensRest.y) * -180) / Math.PI;
    const ang = on ? aim(t, i, conv) : h.tilt * 40;
    const ra = rad(ang);
    const lx = hx - 62 * u * Math.sin(ra);
    const ly = P.trussY + 132 * u + 62 * u * Math.cos(ra);
    const dx = -Math.sin(ra);
    const dy = Math.cos(ra);
    const Lb = 2.4 * L.H * len;
    const w0 = 14 * u;
    const w1 = w0 + Lb * 0.056;
    const col = i % 2 ? "#E9F1FF" : "#C4EC8C";
    return { hx, i, h, ang, lx, ly, dx, dy, Lb, w0, w1, col, yokeSX: 0.25 + 0.75 * Math.abs(Math.cos((h.pan * Math.PI) / 2)) };
  });
  const typeX = L.tall ? 80 * u : 120 * u;
  const typeY = L.tall ? 0.69 * L.H : 0.6 * L.H;
  return (
    <AbsoluteFill style={{ background: C.ink, transform: `scale(${push})`, transformOrigin: `${L.cx}px ${P.trussY}px` }}>
      {/* L1: back wall glow and a far rig, dim and small */}
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 50% at 50% 30%, rgba(135,190,69,${0.05 + 0.08 * cl(a.green)}), rgba(0,0,0,0) 70%), radial-gradient(ellipse 80% 30% at 50% 100%, rgba(169,200,255,${on ? 0.08 : 0.02}), rgba(0,0,0,0) 70%)` }} />
      <svg width={L.W} height={L.H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="a7q2-chord" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#b9bfc7" />
            <stop offset="0.5" stopColor="#5b6067" />
            <stop offset="1" stopColor="#2a2d31" />
          </linearGradient>
          <linearGradient id="a7q2-head" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#2e3237" />
            <stop offset="1" stopColor="#0c0d0f" />
          </linearGradient>
          <filter id="a7q2-glow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation={16 * u} />
          </filter>
          <filter id="a7q2-noise" x="0" y="0" width="100%" height="100%" filterUnits="userSpaceOnUse">
            <feTurbulence type="fractalNoise" baseFrequency="0.004 0.011" numOctaves={3} seed={11} />
            <feColorMatrix type="matrix" values="1.5 0 0 0 0.1  1.5 0 0 0 0.1  1.5 0 0 0 0.1  0 0 0 0 1" />
          </filter>
          <mask id="a7q2-haze" maskUnits="userSpaceOnUse" x={0} y={0} width={L.W} height={L.H}>
            <rect x={-300} y={-300} width={L.W + 600} height={L.H + 600} filter="url(#a7q2-noise)" transform={`translate(${-tg * 22 * u} ${-tg * 8 * u})`} />
          </mask>
          {heads.map((b) => (
            <linearGradient key={b.i} id={`a7q2-beam${b.i}`} gradientUnits="userSpaceOnUse" x1={b.lx} y1={b.ly} x2={b.lx + b.dx * 2.2 * L.H} y2={b.ly + b.dy * 2.2 * L.H}>
              <stop offset="0" stopColor={b.col} stopOpacity={0.95} />
              <stop offset="0.35" stopColor={b.col} stopOpacity={0.35} />
              <stop offset="1" stopColor={b.col} stopOpacity={0} />
            </linearGradient>
          ))}
        </defs>
        {/* far truss and thin far beams (depth) */}
        <rect x={0} y={P.trussY * 0.55} width={L.W} height={6 * u} fill="#2a2d31" opacity={0.6} />
        {on &&
          Array.from({ length: 9 }).map((_, j) => {
            const fx = (j + 0.5) * (L.W / 9);
            const fa = rad(Math.sin(tg * 1.3 + j) * 18);
            const fy = P.trussY * 0.55 + 6 * u;
            const fl = 1.6 * L.H * len;
            return <line key={j} x1={fx} y1={fy} x2={fx - Math.sin(fa) * fl} y2={fy + Math.cos(fa) * fl} stroke="#C4EC8C" strokeOpacity={0.06} strokeWidth={10 * u} />;
          })}
        {/* L3: beams through textured haze, with a soft bloom under each core */}
        {on && (
          <g mask="url(#a7q2-haze)" style={{ mixBlendMode: "screen" }}>
            {heads.map((b) => {
              const nx = b.dy;
              const ny = -b.dx;
              const pts = [
                [b.lx + nx * b.w0, b.ly + ny * b.w0],
                [b.lx - nx * b.w0, b.ly - ny * b.w0],
                [b.lx + b.dx * b.Lb - nx * b.w1, b.ly + b.dy * b.Lb - ny * b.w1],
                [b.lx + b.dx * b.Lb + nx * b.w1, b.ly + b.dy * b.Lb + ny * b.w1],
              ]
                .map((p) => p.join(","))
                .join(" ");
              return (
                <g key={b.i}>
                  <polygon points={pts} fill={`url(#a7q2-beam${b.i})`} filter="url(#a7q2-glow)" opacity={0.55 * flare} />
                  <polygon points={pts} fill={`url(#a7q2-beam${b.i})`} opacity={0.8 * Math.min(1.2, flare)} />
                </g>
              );
            })}
          </g>
        )}
        {/* floor and beam hits */}
        <rect x={0} y={floorY} width={L.W} height={L.H - floorY} fill="#060707" />
        {on &&
          heads.map((b) => {
            const s = (floorY - b.ly) / Math.max(0.2, b.dy);
            if (s > b.Lb) return null;
            const hx = b.lx + b.dx * s;
            const rx = (b.w0 + s * 0.056) * 1.4;
            return <ellipse key={b.i} cx={hx} cy={floorY} rx={rx} ry={rx * 0.16} fill={b.col} opacity={0.35} filter="url(#a7q2-glow)" />;
          })}
        {/* L2: the truss and the heads */}
        {[0, 40].map((dy) => (
          <rect key={dy} x={-20} y={P.trussY + dy * u} width={L.W + 40} height={9 * u} rx={4 * u} fill="url(#a7q2-chord)" />
        ))}
        {Array.from({ length: Math.ceil(L.W / (40 * u)) + 1 }).map((_, j) => (
          <line key={j} x1={j * 40 * u} y1={P.trussY + 4 * u} x2={(j + 1) * 40 * u} y2={P.trussY + 44 * u} stroke="#6b7179" strokeWidth={3 * u} />
        ))}
        {heads.map((b) => (
          <g key={b.i} transform={`translate(${b.hx} ${P.trussY + 40 * u}) scale(${u})`}>
            <rect x={-38} y={-2} width={76} height={24} rx={6} fill="#141619" stroke="#2c3035" strokeWidth={1.5} />
            <g transform={`scale(${b.yokeSX} 1)`}>
              <path d="M -58 18 L -58 104 L -40 104 L -40 34 L 40 34 L 40 104 L 58 104 L 58 18 Z" fill="url(#a7q2-head)" stroke="#3a3e44" strokeWidth={1.5} />
            </g>
            <g transform={`translate(0 92) rotate(${b.ang})`}>
              <rect x={-40} y={-30} width={80} height={96} rx={18} fill="url(#a7q2-head)" stroke="#3a3e44" strokeWidth={2} />
              <rect x={-30} y={-18} width={60} height={5} rx={2} fill="#ffffff" opacity={0.08} />
              <circle cx={0} cy={62} r={27} fill="#0b0d0f" stroke="#60656c" strokeWidth={3} />
              <circle cx={0} cy={62} r={20} fill={b.col} opacity={on ? 0.9 * Math.min(1, flare) : 0.06} />
            </g>
          </g>
        ))}
        {/* the rings from Q1 snap into the lenses, then each lens throws a spark burst (mojs-style) */}
        {t < 0.42 &&
          heads.map((b) => {
            const cx = lerp(L.cx, b.lx, snapIn);
            const cy = lerp(L.cy, b.ly, snapIn);
            return (
              <circle key={b.i} cx={cx} cy={cy} r={lerp(380 * u, 4 * u, snapIn)} fill="none" stroke="#CFEFB0" strokeOpacity={0.5 * (1 - pr(t, 0.28, 0.42))} strokeWidth={lerp(18, 2, snapIn) * u} />
            );
          })}
        {heads.map((b) =>
          Array.from({ length: 8 }).map((_, k) => {
            const d = t - 0.3;
            if (d < 0 || d > 0.32) return null;
            const ang = (k / 8) * Math.PI * 2 + b.i;
            const r0 = lerp(10, 70, expoOut(d / 0.32)) * u;
            const r1 = r0 + 16 * u * (1 - d / 0.32);
            return <line key={`${b.i}-${k}`} x1={b.lx + Math.cos(ang) * r0} y1={b.ly + Math.sin(ang) * r0} x2={b.lx + Math.cos(ang) * r1} y2={b.ly + Math.sin(ang) * r1} stroke="#E6FBC8" strokeWidth={3 * u} strokeLinecap="round" opacity={1 - d / 0.32} />;
          }),
        )}
      </svg>
      <Haze L={L} t={tg} id="a7q2-hazeL" rgb={[0.55, 0.62, 0.5]} amount={hazeLift} freq={0.0026} drift={26} />
      {/* the character sits on the truss and calls Q3 */}
      <CueLight L={L} x={P.lamp.x} y={P.lamp.y} s={P.lamp.s} a={a} id="a7q2-cue" rim={C.cool} sway={6 * Math.sin(tg * 1.7)} />
      <Dust L={L} t={tg} n={70} lx={L.cx} ly={L.cy} light={on ? 0.5 : 0.1} tint="#E9F1FF" seed={41} />
      <Bokeh L={L} t={tg} spread={1.2} seed={51} tint="#E9F1FF" />
      <Rise text="LIGHT" t={t} start={0.45} exit={3.3} x={typeX} y={typeY} size={(L.tall ? 250 : 220) * u} ls={0.02} />
      <Rise text="1,000+ lighting fixtures owned" t={t} start={0.75} exit={3.25} x={typeX + 8 * u} y={typeY + (L.tall ? 262 : 232) * u} size={40 * u} weight={500} color="#C7CCC4" stagger={0.012} />
    </AbsoluteFill>
  );
};

export { expoInOut };
