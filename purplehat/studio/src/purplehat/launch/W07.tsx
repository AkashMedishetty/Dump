import React from "react";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { FONT, K, SHADOW, backOut, expoIn, expoInOut, expoOut, lerp, pr, rand } from "./theme";

const PR = { x: 270, y: 330, w: 540, h: 130 };
const CARD = { w: 380, h: 500 };
const PIV = { x: 540, y: 560 };
const QRS = 190;
const QR_C = { x: PIV.x, y: PIV.y + 60 + 130 + QRS / 2 };
const SCAN = 1.1;

const qr = (k: number) => {
  const x = k % 21;
  const y = Math.floor(k / 21);
  const f = (fx: number, fy: number) => x >= fx && x < fx + 7 && y >= fy && y < fy + 7;
  const ring = (fx: number, fy: number) => Math.max(Math.abs(x - fx - 3), Math.abs(y - fy - 3)) !== 2;
  return f(0, 0) ? ring(0, 0) : f(14, 0) ? ring(14, 0) : f(0, 14) ? ring(0, 14) : rand(k, 17) > 0.5;
};

const Badge: React.FC<{ print: number; scan: number; ok: number }> = ({ print, scan, ok }) => (
  <div style={{ position: "relative", width: CARD.w, height: CARD.h, borderRadius: 22, background: K.white, boxShadow: SHADOW, overflow: "hidden" }}>
    <div style={{ position: "absolute", left: CARD.w / 2 - 36, top: 18, width: 72, height: 14, borderRadius: 7, background: "#E4DEEF" }} />
    <div style={{ position: "absolute", inset: 0, clipPath: `inset(0 0 ${100 - print * 100}% 0)` }}>
      <div style={{ position: "absolute", top: 50, left: 0, right: 0, height: 96, background: `linear-gradient(120deg, #7B55FF, ${K.violet})`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FONT, fontWeight: 700, fontSize: 36, letterSpacing: "0.16em", color: K.paper }}>
        DELEGATE
      </div>
      <div style={{ position: "absolute", top: 160, width: "100%", textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 20, letterSpacing: "0.1em", color: "#7A7390" }}>SAMPLE · HALL A · DAY 1</div>
      <svg width={QRS} height={QRS} viewBox="0 0 21 21" style={{ position: "absolute", left: (CARD.w - QRS) / 2, top: 200 }}>
        {Array.from({ length: 441 }).map((_, k) => (qr(k) ? <rect key={k} x={k % 21} y={Math.floor(k / 21)} width={1} height={1} fill={K.ink} /> : null))}
        {scan > 0 && scan < 1 && <rect y={scan * 21 - 0.4} width={21} height={0.8} fill={K.violet} />}
      </svg>
      <div style={{ position: "absolute", top: 420, width: "100%", textAlign: "center", fontFamily: FONT, fontWeight: 700, fontSize: 24, color: K.ink }}>Conference 2026</div>
    </div>
    {print > 0 && print < 1 && <div style={{ position: "absolute", left: 0, right: 0, top: print * CARD.h - 3, height: 6, background: K.violet, boxShadow: `0 0 18px ${K.violet}` }} />}
    {ok > 0 && (
      <div style={{ position: "absolute", left: 40, right: 40, top: 300, height: 76, borderRadius: 38, background: K.violet, color: K.paper, fontFamily: FONT, fontWeight: 700, fontSize: 28, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${ok}) rotate(-4deg)`, boxShadow: "0 18px 40px rgba(90,45,230,0.4)" }}>
        ✓ Checked in
      </div>
    )}
  </div>
);

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const printerIn = expoOut(pr(t, 0.02, 0.36));
  const printerOut = expoIn(pr(t, 0.8, 1.05));
  const out = expoInOut(pr(t, 0.3, 0.78));
  const print = pr(t, 0.3, 0.78);
  const lan = backOut(pr(t, 0.7, 0.95), 1.2);
  const tt = Math.max(0, t - 0.8);
  const swing = t < 0.8 ? 0 : 7 * Math.exp(-tt / 0.5) * Math.sin(tt * 7.5);
  const scan = pr(t, SCAN, SCAN + 0.3);
  const ok = backOut(pr(t, SCAN + 0.32, SCAN + 0.55), 2.2);
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 60% at 50% 40%, #E6DDFF 0%, ${K.lilac} 70%)` }} />
      {/* delegates' badges drifting in depth */}
      {Array.from({ length: 7 }).map((_, i) => {
        const z = 0.35 + rand(i, 3) * 0.4;
        const y = 1500 - ((t * 160 * z + rand(i, 5) * 1400) % 1500);
        return (
          <div key={i} style={{ position: "absolute", left: 40 + rand(i, 7) * 900, top: y, width: CARD.w * z, height: CARD.h * z, borderRadius: 22 * z, background: K.white, opacity: 0.45, filter: `blur(${(1 - z) * 10}px)`, transform: `rotate(${(rand(i, 9) - 0.5) * 30}deg)` }}>
            <div style={{ position: "absolute", top: 50 * z, left: 0, right: 0, height: 96 * z, background: K.violet, opacity: 0.8 }} />
          </div>
        );
      })}
      {/* lanyard */}
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <path d={`M470 ${-40 - (1 - lan) * 900} L${PIV.x - 16} ${PIV.y + 4 - (1 - lan) * 900} M610 ${-40 - (1 - lan) * 900} L${PIV.x + 16} ${PIV.y + 4 - (1 - lan) * 900}`} stroke={K.violet} strokeWidth={26} fill="none" />
      </svg>
      <div style={{ position: "absolute", left: PIV.x - CARD.w / 2, top: PIV.y + 22, transformOrigin: `${CARD.w / 2}px -22px`, transform: `translateY(${lerp(-CARD.h + 40, 0, out)}px) rotate(${swing}deg)` }}>
        <div style={{ position: "absolute", left: CARD.w / 2 - 24, top: -30, width: 48, height: 44, borderRadius: 10, background: K.ink, opacity: lan }} />
        <Badge print={print} scan={scan} ok={ok} />
      </div>
      {/* the printer the badge comes out of */}
      <div
        style={{
          position: "absolute",
          left: PR.x,
          top: PR.y - (1 - printerIn) * 500 - printerOut * 700,
          width: PR.w,
          height: PR.h,
          borderRadius: 34,
          background: `linear-gradient(180deg, #2A2342, ${K.ink})`,
          boxShadow: "0 30px 60px rgba(14,11,26,0.35)",
        }}
      >
        <div style={{ position: "absolute", left: 60, right: 60, bottom: 26, height: 12, borderRadius: 6, background: "#05030B" }} />
        <div style={{ position: "absolute", left: 40, top: 34, fontFamily: FONT, fontWeight: 600, fontSize: 22, letterSpacing: "0.12em", color: "#9C94B8" }}>BADGE · PRINT</div>
      </div>
    </>
  );
};

export const W07: WorldDef = {
  n: 7,
  bg: K.lilac,
  title: ["Conferences", "& PCO"],
  sub: "Registration · badging · abstracts · programmes",
  color: K.ink,
  subColor: "#4A3F73",
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: 0.36, x: PR.x + PR.w - 60, y: PR.y + 48, r: 14, hop: 180 },
    { t: 0.8, x: PR.x + PR.w - 60, y: PR.y + 48, r: 14 },
    { t: SCAN, x: QR_C.x + 150, y: QR_C.y - 40, r: 22, hop: 200 },
    { t: 1.84, x: QR_C.x + 150, y: QR_C.y - 40, r: 22 },
    { t: 2.0, x: QR_C.x + 150, y: QR_C.y - 40, r: 22 },
  ],
  landings: [0.36, SCAN],
  dot: (t, b) => (t > 0.36 && t < 0.8 ? { ...b, r: 14 * (1 + 0.25 * Math.round((Math.sin(t * 40) + 1) / 2)), color: K.violet, glow: 0.8 } : b),
  Scene,
};
