// Round 2 layers: the real-3D stage (stage3d.ts) on a canvas, then SVG/HTML UI only: titles and the lockup.
import React, { useLayoutEffect, useRef, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, DISPLAY, FPS, G, GO, Layout, MONO, Rise, cl, pr, settle } from "./kit";
import type { Stage } from "./scene3d";
import { getStage } from "./scene3d";

/** the 7's centre in px, shared by the lockup and the 3D lamp that flies into it */
export const sevenAt = (L: Layout) => {
  const size = L.tall ? 0.19 * L.W : 0.11 * L.W;
  return { x: L.cx + 1.38 * size, y: L.tall ? 0.44 * L.H : 0.42 * L.H, size };
};

export const Stage3D: React.FC<{ L: Layout }> = ({ L }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const ref = useRef<HTMLCanvasElement>(null);
  const [handle] = useState(() => delayRender("stage3d", { timeoutInMilliseconds: 170000 }));
  const latest = useRef(frame);
  latest.current = frame;
  const stage = useRef<Stage | null>(null);
  const s7 = sevenAt(L);
  const ndc: [number, number] = [(s7.x / L.W) * 2 - 1, 1 - (s7.y / L.H) * 2];
  useLayoutEffect(() => {
    if (stage.current) {
      stage.current.render(frame / FPS, frame, ndc);
      return;
    }
    getStage(ref.current!, width, height, staticFile("studio_small_09_1k.hdr"))
      .then((s) => {
        const first = !stage.current;
        stage.current = s;
        s.render(latest.current / FPS, latest.current, ndc);
        if (first) continueRender(handle);
      })
      .catch((e) => cancelRender(e));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [frame]);
  return <canvas ref={ref} width={width} height={height} style={{ position: "absolute", left: 0, top: 0, width: "100%", height: "100%" }} />;
};

const ITEMS: [number, string, string, number?][] = [
  [GO[1], "SOUND", "Line arrays, flown or stacked", 0.72],
  [GO[2], "LIGHT", "1,000+ lighting fixtures owned"],
  [GO[3], "AV", "LED walls · projection"],
  [GO[4], "PRODUCTION", "Woodwork, printing, fabrication"],
  [GO[5], "SHOW", "80+ production crew"],
];

/** world titles, always inside a 6 % safe margin: x from 7 % of the width, sizes capped to 84 % of it */
export const Titles: React.FC<{ t: number; L: Layout }> = ({ t, L }) => {
  const x = 0.07 * L.W;
  return (
    <>
      {ITEMS.map(([g, title, sub, ty]) => {
        const u = t - g;
        if (u < 0.3 || u > 3.75) return null;
        const y = L.tall ? (ty ?? 0.64) * L.H : 0.09 * L.H;
        const scrim = Math.min(1, (u - 0.3) / 0.3) * Math.min(1, Math.max(0, (3.75 - u) / 0.4));
        const size = Math.min((L.tall ? 220 : 180) * L.u, (0.84 * L.W) / (0.5 * title.length));
        const subSize = Math.min(40 * L.u, (0.84 * L.W) / (0.5 * sub.length));
        return (
          <React.Fragment key={title}>
            <div style={{ position: "absolute", left: 0, top: y - 0.06 * L.H, width: 0.9 * L.W, height: 0.26 * L.H, opacity: 0.75 * scrim, background: "radial-gradient(ellipse 60% 50% at 32% 45%, rgba(1,2,2,0.85), rgba(1,2,2,0) 100%)" }} />
            <Rise text={title} t={u} start={0.45} exit={3.25} x={x} y={y} size={size} ls={0.02} />
            <Rise text={sub} t={u} start={0.75} exit={3.2} x={x + 6 * L.u} y={y + size * 1.06} size={subSize} weight={500} color="#C7CCC4" stagger={0.012} />
          </React.Fragment>
        );
      })}
    </>
  );
};

const Sized: React.FC<{ text: string; size: number; font?: string; weight?: number; ls?: number; children: React.ReactNode }> = ({ text, size, font = DISPLAY, weight = 700, ls = 0, children }) => (
  <div style={{ position: "relative" }}>
    <div style={{ visibility: "hidden", whiteSpace: "pre", fontFamily: font, fontWeight: weight, fontSize: size, lineHeight: 1.05, letterSpacing: `${ls}em`, paddingBottom: size * 0.06 }}>{text}</div>
    {children}
  </div>
);

/** AUDIOS 7: the letters rise at 25.2 s, the GO lamp lands in the 7 on the 26.0 downbeat and lights it */
export const Lockup: React.FC<{ t: number; L: Layout }> = ({ t, L }) => {
  if (t < GO[7] + 1.1) return null;
  const s7 = sevenAt(L);
  const lit = t >= G.land7 ? settle(t - G.land7, 2.2, 5) : 0;
  const glow = t >= G.land7 ? Math.exp(-(t - G.land7) * 2.2) : 0;
  const u = t - (GO[7] + 1.2);
  const sub = L.tall ? 44 * L.u : 34 * L.u;
  return (
    <>
      <div style={{ position: "absolute", left: 0, width: s7.x - 0.34 * s7.size, top: s7.y - 0.55 * s7.size, display: "flex", justifyContent: "flex-end" }}>
        <Sized text="AUDIOS" size={s7.size} ls={0.03}>
          <Rise text="AUDIOS" t={u} start={0} x={0} y={0} size={s7.size} ls={0.03} />
        </Sized>
      </div>
      <div
        style={{
          position: "absolute",
          left: s7.x - 0.32 * s7.size,
          top: s7.y - 0.55 * s7.size,
          width: 0.64 * s7.size,
          textAlign: "center",
          fontFamily: DISPLAY,
          fontWeight: 700,
          fontSize: s7.size,
          lineHeight: 1.05,
          color: lit > 0 ? C.green : "rgba(242,244,239,0.08)",
          opacity: cl(pr(t, GO[7] + 1.2, GO[7] + 1.6)),
          transform: `scale(${1 + 0.06 * (1 - Math.min(1, lit))})`,
          textShadow: lit > 0 ? `0 0 ${(18 + 60 * glow) * L.u}px rgba(135,190,69,${0.55 + 0.4 * glow}), 0 0 ${6 * L.u}px rgba(230,251,200,${0.5 * glow})` : "none",
        }}
      >
        7
      </div>
      {[
        ["Sound · Light · AV & Production", 26.35, DISPLAY, 500, "#E3E6E0"],
        ["Why settle for less?", 26.8, DISPLAY, 500, C.green],
        ["Hyderabad, since 2011", 27.2, MONO, 400, "#9EA49B"],
      ].map(([text, at, font, w, color], i) => (
        <div key={i} style={{ position: "absolute", left: 0, width: L.W, top: s7.y + (0.62 + i * 0.36) * s7.size + i * 6 * L.u, display: "flex", justifyContent: "center" }}>
          <Sized text={text as string} size={i === 2 ? sub * 0.7 : sub} font={font as string} weight={w as number}>
            <Rise text={text as string} t={t} start={at as number} x={0} y={0} size={i === 2 ? sub * 0.7 : sub} font={font as string} weight={w as number} color={color as string} stagger={0.012} />
          </Sized>
        </div>
      ))}
    </>
  );
};
