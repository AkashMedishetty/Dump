import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, EASE, MONO, rand } from "./theme";
import { Title, titleSize } from "./Title";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const LINES = ["Conferences", "& PCO"];
const PIV = { x: 600, y: 690 };
const CARD = { w: 390, h: 500, top: 26 };
const Q = 21;
const CELL = 9;

const qrOn = (x: number, y: number) => {
  const inF = (fx: number, fy: number) => x >= fx && x < fx + 7 && y >= fy && y < fy + 7;
  const ring = (fx: number, fy: number) => {
    const dx = Math.max(Math.abs(x - fx - 3), Math.abs(y - fy - 3));
    return dx === 3 || dx <= 1;
  };
  if (inF(0, 0)) return ring(0, 0);
  if (inF(14, 0)) return ring(14, 0);
  if (inF(0, 14)) return ring(0, 14);
  return rand(y * Q + x, 51) > 0.52;
};


// CUE 07 — a delegate badge drops in on its lanyard, prints top to bottom, swings, then its
// QR is scanned and it checks in.
export const Cue07: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const size = titleSize(LINES, 250);
  const drop = spring({ frame: f, fps, config: { damping: 14, stiffness: 150, mass: 0.8 } });
  const dy = interpolate(drop, [0, 1], [-1150, 0]);
  const t = Math.max(0, f - 8);
  const swing = 9 * Math.exp(-t / 18) * Math.cos(t * 0.4);
  const print = interpolate(f, [5, 21], [0, 1], { easing: EASE.inOut, ...clamp });
  const scan = interpolate(f, [33, 43], [0, 1], { easing: EASE.inOut, ...clamp });
  const stamp = spring({ frame: f - 44, fps, config: { damping: 10, stiffness: 280, mass: 0.5 } });
  const mono = { fontFamily: MONO, fontWeight: 700, letterSpacing: "0.18em" } as const;
  return (
    <>
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <path
          d={`M690 -60 L${PIV.x - 15} ${PIV.y + dy} M840 -60 L${PIV.x + 15} ${PIV.y + dy}`}
          stroke={C.violet}
          strokeWidth={24}
          fill="none"
        />
      </svg>
      <Title lines={LINES} size={size} top={380} color={C.ink} />
      <div
        style={{
          position: "absolute",
          left: PIV.x - CARD.w / 2,
          top: PIV.y,
          width: CARD.w,
          transformOrigin: `${CARD.w / 2}px 0px`,
          transform: `translateY(${dy}px) rotate(${swing}deg)`,
        }}
      >
        <div style={{ position: "absolute", left: CARD.w / 2 - 22, top: -8, width: 44, height: 40, borderRadius: 8, background: C.ink }} />
        <div
          style={{
            position: "absolute",
            top: CARD.top,
            width: CARD.w,
            height: CARD.h,
            borderRadius: 18,
            background: "#fffdf8",
            boxShadow: "0 34px 70px rgba(23,20,30,0.2), 0 2px 0 rgba(23,20,30,0.08)",
            overflow: "hidden",
          }}
        >
          <div style={{ position: "absolute", left: CARD.w / 2 - 34, top: 18, width: 68, height: 14, borderRadius: 7, background: C.paperDim }} />
          <div style={{ position: "absolute", inset: 0, clipPath: `inset(0 0 ${100 - print * 100}% 0)` }}>
            <div style={{ ...mono, position: "absolute", top: 52, width: "100%", height: 92, background: C.violet, color: C.paper, fontSize: 34, display: "flex", alignItems: "center", justifyContent: "center" }}>
              DELEGATE
            </div>
            <div style={{ ...mono, position: "absolute", top: 164, width: "100%", textAlign: "center", fontSize: 22, color: C.inkSoft }}>
              REG · 0421 · SAMPLE
            </div>
            <svg width={Q * CELL} height={Q * CELL} style={{ position: "absolute", left: (CARD.w - Q * CELL) / 2, top: 206 }}>
              {Array.from({ length: Q * Q }).map((_, k) => {
                const x = k % Q;
                const y = Math.floor(k / Q);
                return qrOn(x, y) ? <rect key={k} x={x * CELL} y={y * CELL} width={CELL} height={CELL} fill={C.ink} /> : null;
              })}
              {scan > 0 && scan < 1 && <rect y={scan * Q * CELL - 2} width={Q * CELL} height={4} fill={C.violet} />}
            </svg>
            <div style={{ ...mono, position: "absolute", top: 432, width: "100%", textAlign: "center", fontSize: 24, color: C.ink }}>
              HALL A · DAY 1
            </div>
          </div>
          {print > 0 && print < 1 && (
            <div style={{ position: "absolute", left: 0, top: print * CARD.h - 2, width: "100%", height: 4, background: C.violet, boxShadow: `0 0 16px ${C.violet}` }} />
          )}
        </div>
        {f >= 44 && (
          <div
            style={{
              ...mono,
              position: "absolute",
              left: 42,
              top: CARD.top + 334,
              padding: "12px 20px",
              border: `4px solid ${C.violet}`,
              borderRadius: 10,
              color: C.violet,
              background: "rgba(255,253,248,0.92)",
              fontSize: 30,
              transform: `rotate(-8deg) scale(${interpolate(stamp, [0, 1], [1.8, 1])})`,
              opacity: Math.min(1, stamp * 1.5),
            }}
          >
            ✓ CHECKED IN
          </div>
        )}
      </div>
    </>
  );
};
