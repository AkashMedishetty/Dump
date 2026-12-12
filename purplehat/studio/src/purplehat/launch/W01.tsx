import React from "react";
import { getLength, getPointAtLength } from "@remotion/paths";
import { AbsoluteFill } from "remotion";
import type { WorldDef } from "./World";
import { K, SHADOW, backOut, cl, expoInOut, expoOut, lerp, mixHex, pr, quartInOut } from "./theme";

const P_OUT = "M340 1040 L340 380 L580 380 C720 380 800 470 800 590 C800 710 720 800 580 800 L480 800 L480 1040 Z";
const P_IN = "M480 500 L570 500 C630 500 660 540 660 590 C660 640 630 680 570 680 L480 680 Z";
const LEN = getLength(P_OUT);
const LEN_IN = getLength(P_IN);
const DRAW = { a: 0.3, b: 1.0 };
const ANCHORS: [number, number][] = [[340, 1040], [340, 380], [580, 380], [800, 590], [580, 800], [480, 800], [480, 1040]];
const HANDLES: [number, number, number, number][] = [[580, 380, 720, 380], [800, 470, 800, 710], [580, 800, 720, 800]];
const u = (t: number) => quartInOut(pr(t, DRAW.a, DRAW.b));

const Card: React.FC<{ p: number; dx: number; dy: number; rot: number; w: number; h: number; bg: string; children?: React.ReactNode }> = ({
  p,
  dx,
  dy,
  rot,
  w,
  h,
  bg,
  children,
}) => (
  <div
    style={{
      position: "absolute",
      left: 570 - w / 2,
      top: 700 - h / 2,
      width: w,
      height: h,
      borderRadius: 18,
      background: bg,
      boxShadow: SHADOW,
      opacity: cl(p * 3),
      transform: `translate(${dx * p}px, ${dy * p}px) rotate(${rot * p}deg) scale(${lerp(0.55, 1, p)})`,
      overflow: "hidden",
    }}
  >
    {children}
  </div>
);
const Bars: React.FC<{ c: string; y: number }> = ({ c, y }) => (
  <>
    {[0, 1, 2].map((i) => (
      <div key={i} style={{ position: "absolute", left: 22, top: y + i * 20, height: 8, width: 150 - i * 40, borderRadius: 4, background: c, opacity: 0.7 }} />
    ))}
  </>
);

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const d = u(t);
  const fill = expoOut(pr(t, 1.0, 1.35));
  const fan = (k: number) => backOut(pr(t, 1.18 + k * 0.07, 1.62 + k * 0.07), 1.3);
  const handlesOut = 1 - expoInOut(pr(t, 1.2, 1.42));
  const tilt = expoInOut(pr(t, 1.05, 1.7));
  const sw = [K.violet, K.ink, K.marigold];
  const layer = (z: number): React.CSSProperties => ({ position: "absolute", inset: 0, transform: `translateZ(${z}px)` });
  return (
    <>
      <AbsoluteFill style={{ perspective: 1500, perspectiveOrigin: "570px 700px" }}>
        <AbsoluteFill
          style={{
            transformStyle: "preserve-3d",
            transformOrigin: "570px 700px",
            transform: `rotateX(${38 * tilt}deg) rotateZ(${-16 * tilt}deg) scale(${1 - 0.1 * tilt})`,
          }}
        >
          <AbsoluteFill
            style={{
              backgroundImage: `linear-gradient(rgba(90,45,230,0.09) 2px, transparent 2px), linear-gradient(90deg, rgba(90,45,230,0.09) 2px, transparent 2px)`,
              backgroundSize: "60px 60px",
              backgroundPosition: `${t * 10}px ${t * 6}px`,
              transform: "scale(2.2)",
            }}
          />
          {/* the extruded body: stacked copies of the letter, darker with depth */}
          {Array.from({ length: 16 }).map((_, i) => (
            <svg key={i} width={1080} height={1920} style={layer(-(16 - i) * 3.2 * tilt)}>
              <path d={`${P_OUT} ${P_IN}`} fill={mixHex(K.deep, "#2A1478", i / 16)} fillRule="evenodd" opacity={tilt > 0.01 ? 1 : 0} />
            </svg>
          ))}
          <svg width={1080} height={1920} style={layer(0)}>
            <defs>
              <clipPath id="phl-w1-fill">
                <circle cx={340} cy={1040} r={900 * fill} />
              </clipPath>
              <linearGradient id="phl-w1-face" x1="340" y1="380" x2="800" y2="1040" gradientUnits="userSpaceOnUse">
                <stop offset="0" stopColor="#7B55FF" />
                <stop offset="1" stopColor={K.violet} />
              </linearGradient>
            </defs>
            <path d={`${P_OUT} ${P_IN}`} fill="url(#phl-w1-face)" fillRule="evenodd" clipPath="url(#phl-w1-fill)" />
            <path d={P_OUT} stroke={K.violet} strokeWidth={4} fill="none" strokeDasharray={LEN} strokeDashoffset={LEN * (1 - d)} strokeLinejoin="round" />
            <path d={P_IN} stroke={K.violet} strokeWidth={4} fill="none" strokeDasharray={LEN_IN} strokeDashoffset={LEN_IN * (1 - quartInOut(pr(t, 0.55, 1.0)))} />
            <g opacity={handlesOut}>
              {HANDLES.map(([x1, y1, x2, y2], k) => {
                const on = expoOut(pr(t, 0.45 + k * 0.16, 0.7 + k * 0.16));
                return (
                  <g key={k} opacity={on}>
                    <line x1={x1} y1={y1} x2={lerp(x1, x2, on)} y2={lerp(y1, y2, on)} stroke={K.ink} strokeWidth={2} />
                    <circle cx={lerp(x1, x2, on)} cy={lerp(y1, y2, on)} r={9} fill={K.paper} stroke={K.ink} strokeWidth={2.5} />
                  </g>
                );
              })}
              {ANCHORS.map(([x, y], k) => {
                const s = backOut(pr(t, 0.3 + k * 0.1, 0.52 + k * 0.1), 2);
                return (
                  <rect key={k} x={x - 11} y={y - 11} width={22} height={22} fill={K.paper} stroke={K.violet} strokeWidth={3.5} style={{ transformBox: "fill-box", transformOrigin: "center", transform: `scale(${s})` }} />
                );
              })}
            </g>
          </svg>
          <div style={layer(90 * tilt + 20)}>
            <Card p={fan(0)} dx={-250} dy={290} rot={-14} w={300} h={180} bg={K.white}>
              <div style={{ position: "absolute", left: 22, top: 22, width: 34, height: 44, borderRadius: 6, background: K.violet }} />
              <Bars c={K.ink} y={112} />
            </Card>
          </div>
          <div style={layer(170 * tilt + 20)}>
            <Card p={fan(1)} dx={270} dy={250} rot={11} w={230} h={330} bg={K.lilac}>
              <div style={{ position: "absolute", left: 24, top: 26, fontSize: 150, fontWeight: 700, lineHeight: 1, color: K.violet, fontFamily: "Avenir Next" }}>P</div>
              <Bars c={K.violet} y={262} />
            </Card>
          </div>
          <div style={layer(250 * tilt + 20)}>
            <Card p={fan(2)} dx={260} dy={-190} rot={15} w={180} h={250} bg={K.violet}>
              <div style={{ position: "absolute", left: 70, top: 16, width: 40, height: 10, borderRadius: 5, background: K.paper, opacity: 0.8 }} />
              <Bars c={K.paper} y={170} />
            </Card>
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
      {sw.map((c, k) => {
        const s = backOut(pr(t, 1.36 + k * 0.06, 1.66 + k * 0.06), 2.2);
        return <div key={k} style={{ position: "absolute", left: 174, top: 486 + k * 84, width: 52, height: 52, borderRadius: 26, background: c, transform: `scale(${s})`, boxShadow: "0 10px 24px rgba(14,11,26,0.18)" }} />;
      })}
    </>
  );
};

export const W01: WorldDef = {
  n: 1,
  bg: K.paper,
  title: ["Design", "& branding"],
  sub: "Identity · key art · print · wayfinding",
  color: K.ink,
  subColor: "#5b5470",
  keys: (s) => [
    { t: 0, x: s.x, y: s.y, r: s.r },
    { t: DRAW.a, x: 340, y: 1040, r: 15, hop: 150 },
    { t: DRAW.b, x: 340, y: 1040, r: 15 },
    { t: 1.46, x: 200, y: 400, r: 26, hop: 240 },
    { t: 1.84, x: 410, y: 930, r: 24, hop: 300 },
    { t: 2.0, x: 410, y: 930, r: 24 },
  ],
  landings: [0.3, 1.46, 1.84],
  dot: (t, b) => {
    if (t < DRAW.a || t > DRAW.b) return b;
    const p = getPointAtLength(P_OUT, LEN * u(t));
    return p ? { x: p.x, y: p.y, r: 15, glow: 0.4 } : b;
  },
  Scene,
};
