import React from "react";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { FONT, K, backOut, expoOut, lerp, pr, quartInOut } from "./theme";

const B = { x: 90, y: 400, w: 900, lab: 210, row: 96 };
const T0 = B.x + B.lab;
const T1 = B.x + B.w - 20;
const HOURS = ["16:00", "17:00", "18:00", "19:00", "20:00"];
const TRACKS = [
  { name: "Load-in", a: 0.0, b: 0.34, c: K.ink },
  { name: "Crew call", a: 0.22, b: 0.46, c: "#8C6BFF" },
  { name: "Registration", a: 0.4, b: 0.78, c: K.violet },
  { name: "Doors", a: 0.62, b: 0.7, c: K.marigold },
  { name: "Plenary", a: 0.74, b: 1.0, c: K.violet },
];
const PLAY = { a: 0.6, b: 1.58 };
const head = (t: number) => quartInOut(pr(t, PLAY.a, PLAY.b));
const hx = (u: number) => lerp(T0, T1, u);

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const u = head(t);
  const board = expoOut(pr(t, 0.05, 0.5));
  const go = backOut(pr(t, 1.58, 1.84), 2.2);
  return (
    <>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 50% at 50% 35%, #FFFFFF 0%, #F4F1EC 70%)" }} />
      <div
        style={{
          position: "absolute",
          left: B.x - 30,
          top: B.y - 90,
          width: B.w + 60,
          height: 150 + TRACKS.length * B.row,
          borderRadius: 34,
          background: K.white,
          boxShadow: "0 40px 90px rgba(14,11,26,0.12), 0 6px 20px rgba(14,11,26,0.06)",
          transform: `translateY(${(1 - board) * 120}px) scale(${lerp(0.94, 1, board)})`,
          opacity: board,
        }}
      />
      {HOURS.map((h, k) => {
        const x = lerp(T0, T1, k / (HOURS.length - 1));
        const o = expoOut(pr(t, 0.12 + k * 0.04, 0.5 + k * 0.04));
        return (
          <React.Fragment key={h}>
            <div style={{ position: "absolute", left: x - 40, width: 80, top: B.y - 58, textAlign: "center", fontFamily: FONT, fontWeight: 600, fontSize: 20, color: "#8A839C", opacity: o }}>{h}</div>
            <div style={{ position: "absolute", left: x, top: B.y - 22, width: 2, height: TRACKS.length * B.row + 10, background: "#EDE9F4", opacity: o }} />
          </React.Fragment>
        );
      })}
      {TRACKS.map((tr, k) => {
        const y = B.y + k * B.row;
        const grow = expoOut(pr(t, 0.2 + k * 0.07, 0.66 + k * 0.07));
        const x0 = hx(tr.a);
        const x1 = hx(tr.b);
        const passed = u >= tr.b - 0.001;
        const live = u >= tr.a && u < tr.b;
        const check = backOut(pr(t, PLAY.a + (PLAY.b - PLAY.a) * tr.b, PLAY.a + (PLAY.b - PLAY.a) * tr.b + 0.2), 2.4);
        return (
          <React.Fragment key={tr.name}>
            <div style={{ position: "absolute", left: B.x, top: y + 18, fontFamily: FONT, fontWeight: 600, fontSize: 26, color: K.ink, opacity: expoOut(pr(t, 0.18 + k * 0.07, 0.6 + k * 0.07)) }}>{tr.name}</div>
            <div
              style={{
                position: "absolute",
                left: x0,
                top: y + 12,
                width: Math.max(12, (x1 - x0) * grow),
                height: 50,
                borderRadius: 25,
                background: tr.c,
                opacity: passed ? 0.45 : 1,
                boxShadow: live ? `0 0 0 6px rgba(90,45,230,0.18)` : "none",
                transform: `scale(${live ? 1.04 : 1})`,
                transformOrigin: "0% 50%",
              }}
            />
            {passed && (
              <div style={{ position: "absolute", left: x1 - 44, top: y + 17, width: 40, height: 40, borderRadius: 20, background: K.white, color: K.violet, fontFamily: FONT, fontWeight: 700, fontSize: 26, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${check})` }}>
                ✓
              </div>
            )}
          </React.Fragment>
        );
      })}
      {/* the playhead the dot rides */}
      {t > PLAY.a - 0.1 && (
        <div style={{ position: "absolute", left: hx(u) - 1.5, top: B.y - 22, width: 3, height: TRACKS.length * B.row + 16, background: K.violet, opacity: expoOut(pr(t, PLAY.a - 0.1, PLAY.a + 0.1)) }} />
      )}
      <div
        style={{
          position: "absolute",
          left: hx(1) - 130,
          top: B.y + TRACKS.length * B.row + 22,
          width: 140,
          height: 64,
          borderRadius: 32,
          background: K.violet,
          color: K.paper,
          fontFamily: FONT,
          fontWeight: 700,
          fontSize: 32,
          letterSpacing: "0.1em",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          transform: `scale(${go})`,
          boxShadow: "0 16px 40px rgba(90,45,230,0.35)",
        }}
      >
        GO
      </div>
    </>
  );
};

export const W06: WorldDef = {
  n: 6,
  bg: K.paper,
  title: ["Event", "management"],
  sub: "Planning · vendors · crew · show-calling",
  color: K.ink,
  subColor: "#5b5470",
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: PLAY.a, x: T0, y: B.y - 40, r: 18, hop: 260 },
    { t: PLAY.b, x: T1, y: B.y - 40, r: 18, ease: (x) => x },
    { t: 1.86, x: hx(1) - 60, y: B.y + TRACKS.length * B.row + 22 - 26, r: 20, hop: 120 },
    { t: 2.0, x: hx(1) - 60, y: B.y + TRACKS.length * B.row + 22 - 26, r: 20 },
  ],
  landings: [PLAY.a, 1.86],
  dot: (t, b) => (t >= PLAY.a && t <= PLAY.b ? { ...b, x: hx(head(t)), y: B.y - 40, r: 18, glow: 0.4 } : b),
  Scene,
};
