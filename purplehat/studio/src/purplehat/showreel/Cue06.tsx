import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { C, EASE, MONO } from "./theme";
import { Title } from "./Title";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const P = { l: 90, r: 990, t: 790, b: 1230 };
const OUTLINE = `M490 ${P.b} H${P.l} V${P.t} H${P.r} V${P.b} H590`;
const OUT_LEN = 400 + 440 + 900 + 440 + 400;
const ROWS_Y = [940, 1022, 1104];
const COLS_X = [170, 294, 418, 666, 790, 914]; // the centre aisle stays open
const STAGE = { x: 330, y: 812, w: 420, h: 58 };
const AISLE = { x: 540, from: 1222, to: STAGE.y + STAGE.h + 12 };

// CUE 06 — the plan before the show: the hall draws, the stage and eighteen rounds snap in,
// the guest flow draws up the aisle, and the crew calls the stage.
export const Cue06: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const draw = interpolate(f, [0, 10], [0, 1], { easing: EASE.inOut, ...clamp });
  const stage = spring({ frame: f - 8, fps, config: { damping: 13, stiffness: 300, mass: 0.5 } });
  const flow = interpolate(f, [24, 33], [0, 1], { easing: EASE.inOut, ...clamp });
  const walk = interpolate(f, [34, 46], [0, 1], { easing: EASE.inOut, ...clamp });
  const called = f >= 46 && f < 50;
  const ring = interpolate(f, [46, 58], [0, 1], { easing: EASE.out, ...clamp });
  const flowLen = AISLE.from - AISLE.to;
  const label = { fontFamily: MONO, fontWeight: 700, fontSize: 20, letterSpacing: "0.14em" } as const;
  return (
    <>
      <Title lines={["Event"]} size={250} top={380} color={C.ink} />
      <Title lines={["management"]} size={136} top={380 + 0.88 * 250} color={C.ink} />
      <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <path d={OUTLINE} stroke={C.ink} strokeWidth={4} fill="none" strokeDasharray={OUT_LEN} strokeDashoffset={OUT_LEN * (1 - draw)} />
        <g transform={`translate(${STAGE.x + STAGE.w / 2} ${STAGE.y + STAGE.h / 2}) scale(${stage}) translate(${-STAGE.w / 2} ${-STAGE.h / 2})`}>
          <rect width={STAGE.w} height={STAGE.h} fill={called ? C.violet : C.ink} />
          <text x={STAGE.w / 2} y={37} textAnchor="middle" fill={C.paper} style={label}>
            STAGE
          </text>
        </g>
        {ROWS_Y.map((y, r) =>
          COLS_X.map((x, c) => {
            const k = r * COLS_X.length + c;
            const s = spring({ frame: f - 11 - k * 0.8, fps, config: { damping: 12, stiffness: 320, mass: 0.4 } });
            return (
              <g key={k} transform={`translate(${x} ${y}) scale(${s})`}>
                <circle r={24} stroke={C.ink} strokeWidth={3} fill="none" />
                {Array.from({ length: 6 }).map((_, j) => (
                  <circle key={j} cx={36 * Math.cos((j * Math.PI) / 3)} cy={36 * Math.sin((j * Math.PI) / 3)} r={5} fill={C.ink} />
                ))}
              </g>
            );
          }),
        )}
        <g opacity={interpolate(f, [20, 26], [0, 1], clamp)}>
          <rect x={742} y={1164} width={96} height={42} stroke={C.ink} strokeWidth={3} fill="none" />
          <text x={790} y={1192} textAnchor="middle" fill={C.ink} style={label}>
            FOH
          </text>
          <path d={`M522 ${P.b - 6} L540 ${P.b - 24} L558 ${P.b - 6}`} stroke={C.ink} strokeWidth={3} fill="none" />
        </g>
        <line
          x1={AISLE.x}
          y1={AISLE.from}
          x2={AISLE.x}
          y2={AISLE.to}
          stroke={C.violet}
          strokeWidth={5}
          strokeDasharray={flowLen}
          strokeDashoffset={flowLen * (1 - flow)}
        />
        {walk > 0 && <circle cx={AISLE.x} cy={AISLE.from - flowLen * walk} r={13} fill={C.violet} stroke={C.paper} strokeWidth={4} />}
        {ring > 0 && ring < 1 && (
          <rect
            x={STAGE.x - 30 * ring}
            y={STAGE.y - 30 * ring}
            width={STAGE.w + 60 * ring}
            height={STAGE.h + 60 * ring}
            stroke={C.violet}
            strokeWidth={4 * (1 - ring)}
            fill="none"
          />
        )}
      </svg>
    </>
  );
};
