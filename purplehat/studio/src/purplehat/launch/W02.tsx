import React from "react";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { FONT, K, SHADOW, backOut, expoInOut, expoOut, lerp, pr, rand } from "./theme";

const PH = { x: 560, y: 330, w: 360, h: 740 };
const BTN = { x: PH.x + 34, y: PH.y + 590, w: PH.w - 68, h: 84 };
const TAP = { t: 0.95, x: BTN.x + BTN.w / 2, y: BTN.y + BTN.h / 2 };
const CHART = { x: 190, y: 560, w: 330, h: 190 };
const CLICK = { t: 1.46, x: CHART.x + 250, y: CHART.y + 40 };

const ui = (t: number, k: number) => {
  const p = expoOut(pr(t, 0.34 + k * 0.06, 0.8 + k * 0.06));
  return { opacity: p, transform: `translateY(${(1 - p) * 46}px)` };
};
const QR: React.FC<{ s: number }> = ({ s }) => (
  <svg width={s} height={s} viewBox="0 0 21 21">
    {Array.from({ length: 441 }).map((_, k) => {
      const x = k % 21;
      const y = Math.floor(k / 21);
      const f = (fx: number, fy: number) => x >= fx && x < fx + 7 && y >= fy && y < fy + 7;
      const ring = (fx: number, fy: number) => Math.max(Math.abs(x - fx - 3), Math.abs(y - fy - 3)) !== 2;
      const on = f(0, 0) ? ring(0, 0) : f(14, 0) ? ring(14, 0) : f(0, 14) ? ring(0, 14) : rand(k, 9) > 0.5;
      return on ? <rect key={k} x={x} y={y} width={1} height={1} fill={K.ink} /> : null;
    })}
  </svg>
);

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const rise = expoOut(pr(t, 0.04, 0.62));
  const win = expoOut(pr(t, 0.16, 0.7));
  const tapped = t >= TAP.t;
  const press = tapped ? 1 - 0.06 * Math.exp(-(t - TAP.t) / 0.06) : 1;
  const ripple = pr(t, TAP.t, TAP.t + 0.45);
  const pass = expoInOut(pr(t, TAP.t + 0.05, TAP.t + 0.5));
  const bars = (k: number) => backOut(pr(t, CLICK.t + k * 0.04, CLICK.t + 0.3 + k * 0.04), 1.4);
  const drift = Math.sin(t * 2.2) * 6;
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 85% 18%, #7B55FF 0%, transparent 55%)` }} />
      <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(244,241,236,0.1) 2px, transparent 2px)", backgroundSize: "36px 36px", opacity: 0.7 }} />
      {/* the browser, one layer back */}
      <div style={{ position: "absolute", inset: 0, perspective: 1600 }}>
        <div
          style={{
            position: "absolute",
            left: 120,
            top: 430,
            width: 560,
            height: 420,
            borderRadius: 24,
            background: K.paper,
            boxShadow: SHADOW,
            overflow: "hidden",
            transformOrigin: "0% 50%",
            transform: `translate(${(1 - win) * -700}px, ${drift * 0.5}px) rotateY(${lerp(28, 9, win)}deg) scale(0.94)`,
          }}
        >
          <div style={{ height: 44, background: "#E6E0F5", display: "flex", alignItems: "center", gap: 10, paddingLeft: 18 }}>
            {[0, 1, 2].map((i) => (
              <div key={i} style={{ width: 13, height: 13, borderRadius: 7, background: i === 0 ? K.violet : "#B9ADE0" }} />
            ))}
            <div style={{ marginLeft: 20, height: 20, width: 260, borderRadius: 10, background: K.paper }} />
          </div>
          <div style={{ position: "absolute", left: 30, top: 70, fontFamily: FONT, fontWeight: 700, fontSize: 30, color: K.ink }}>Registrations</div>
          <div style={{ position: "absolute", left: 30, top: 110, fontFamily: FONT, fontWeight: 700, fontSize: 64, color: K.violet }}>
            {Math.round(lerp(812, 1206, expoOut(pr(t, CLICK.t, CLICK.t + 0.4))))}
          </div>
          {Array.from({ length: 9 }).map((_, k) => {
            const h = (60 + rand(k, 21) * 120 + k * 8) * bars(k);
            return (
              <div key={k} style={{ position: "absolute", left: 30 + k * 56, bottom: 30, width: 38, height: h, borderRadius: 8, background: k === 8 ? K.violet : "#C9BDF2" }} />
            );
          })}
        </div>
      </div>
      {/* the phone, in front */}
      <div style={{ position: "absolute", inset: 0, perspective: 1400 }}>
        <div
          style={{
            position: "absolute",
            left: PH.x,
            top: PH.y,
            width: PH.w,
            height: PH.h,
            borderRadius: 64,
            background: K.ink,
            boxShadow: "0 60px 120px rgba(14,11,26,0.45)",
            transform: `translateY(${(1 - rise) * 1100 + drift}px) rotateX(${(1 - rise) * 30}deg) rotateZ(${(1 - rise) * -8}deg)`,
          }}
        >
          <div style={{ position: "absolute", inset: 14, borderRadius: 50, background: K.paper, overflow: "hidden" }}>
            <div style={{ position: "absolute", left: 128, top: 12, width: 76, height: 22, borderRadius: 11, background: K.ink }} />
            <div style={{ position: "absolute", left: 24, top: 60, right: 24, ...ui(t, 0), fontFamily: FONT, fontWeight: 700, fontSize: 30, color: K.ink }}>
              The Summit
            </div>
            <div style={{ position: "absolute", left: 24, top: 108, right: 24, height: 180, borderRadius: 24, background: `linear-gradient(135deg, #7B55FF, ${K.violet} 60%, #3E1FB8)`, ...ui(t, 1) }}>
              <div style={{ position: "absolute", right: 22, bottom: 18, fontFamily: FONT, fontWeight: 700, fontSize: 64, color: K.paper }}>P</div>
            </div>
            {[0, 1, 2].map((i) => (
              <div key={i} style={{ position: "absolute", left: 24, top: 312 + i * 30, height: 14, width: 250 - i * 60, borderRadius: 7, background: "#CFC8DE", ...ui(t, 2 + i) }} />
            ))}
            <div style={{ position: "absolute", left: 24, top: 420, display: "flex", gap: 10, ...ui(t, 5) }}>
              {["Day 1", "Day 2", "Workshops"].map((c, i) => (
                <div key={c} style={{ padding: "10px 16px", borderRadius: 20, fontFamily: FONT, fontWeight: 600, fontSize: 18, background: i === 0 ? K.ink : "#E6E0F5", color: i === 0 ? K.paper : K.ink }}>{c}</div>
              ))}
            </div>
            {/* the pass that slides up after the tap */}
            <div style={{ position: "absolute", left: 24, right: 24, top: lerp(740, 150, pass), height: 400, borderRadius: 28, background: K.white, boxShadow: SHADOW, display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 30 }}>
              <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 26, color: K.violet }}>You're in.</div>
              <div style={{ marginTop: 18 }}>
                <QR s={200} />
              </div>
              <div style={{ marginTop: 16, fontFamily: FONT, fontWeight: 600, fontSize: 18, color: "#6B6480", letterSpacing: "0.06em" }}>SAMPLE PASS · HALL A</div>
            </div>
            <div
              style={{
                position: "absolute",
                left: BTN.x - PH.x - 14,
                top: BTN.y - PH.y - 14,
                width: BTN.w,
                height: BTN.h,
                borderRadius: 42,
                background: tapped ? K.ink : K.violet,
                color: K.paper,
                fontFamily: FONT,
                fontWeight: 700,
                fontSize: 28,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                transform: `scale(${press})`,
                opacity: ui(t, 6).opacity,
              }}
            >
              {tapped ? "✓ Registered" : "Register"}
            </div>
          </div>
        </div>
      </div>
      {ripple > 0 && ripple < 1 && (
        <div
          style={{
            position: "absolute",
            left: TAP.x - 160 * expoOut(ripple),
            top: TAP.y - 160 * expoOut(ripple),
            width: 320 * expoOut(ripple),
            height: 320 * expoOut(ripple),
            borderRadius: "50%",
            border: `4px solid ${K.lilac}`,
            opacity: 1 - ripple,
          }}
        />
      )}
    </>
  );
};

export const W02: WorldDef = {
  n: 2,
  bg: K.violet,
  title: ["Websites, apps", "& software"],
  titleSize: 100,
  sub: "Registration · check-in · custom platforms",
  color: K.paper,
  subColor: K.lilac,
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: 0.5, x: TAP.x, y: TAP.y - 150, r: 22, hop: 200 },
    { t: TAP.t, x: TAP.x, y: TAP.y, r: 18, hop: 60 },
    { t: CLICK.t, x: CLICK.x, y: CLICK.y, r: 20, hop: 280 },
    { t: 1.85, x: 350, y: 770, r: 24, hop: 160 },
    { t: 2.0, x: 350, y: 770, r: 24 },
  ],
  landings: [0.5, TAP.t, CLICK.t, 1.85],
  Scene,
};
