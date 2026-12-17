/**
 * Walkie Decoder: the drawn world. A flat walkie-talkie (the hero prop), the crew member who holds it, and the
 * ballroom of calm delegates the camera pulls back to. World coordinates equal screen px at the final framing
 * (camera zoom 1); the composition moves a camera over them.
 *
 * Flat colour only (PhE kit): violet + tints on Warm White, the walkie LED is the one Electric Blue dot.
 */
import React from "react";
import { C } from "../../../phe/tokens";
import { Stroke } from "../../../phe/Stroke";
import { clamp01 } from "../../../phe/motion";

// ------------------------------------------------------------------ walkie (units: body 52 x 100, origin = body centre)

export const WALKIE = {
  led: { x: 14, y: -37, r: 5.5 },
  tip: { x: -15, y: -97 },
  top: -98,
  bottom: 50,
  halfW: 26,
} as const;

/** where the crew member holds the walkie (world px) and its scale there */
export const HELD = { x: 300, y: 1160, k: 1.2 } as const;

const arc = (cx: number, cy: number, r: number, a0: number, a1: number) => {
  const p = (a: number) => `${cx + r * Math.cos(a)} ${cy + r * Math.sin(a)}`;
  return `M${p(a0)}A${r} ${r} 0 0 1 ${p(a1)}`;
};

export interface WalkieProps {
  x: number;
  y: number;
  k: number;
  /** LED lit (Electric Blue) or dim */
  led: boolean;
  /** hide the LED dot (it has left as the hero dot) */
  ledGone?: boolean;
  /** PTT press squash 0..1 */
  press?: number;
  /** transmit arcs progress 0..1 (draw on, then draw off) */
  arcs?: number;
  /** tilt in degrees about the body bottom */
  tilt?: number;
}

export const Walkie: React.FC<WalkieProps> = ({ x, y, k, led, ledGone, press = 0, arcs = 0, tilt = 0 }) => {
  const sy = 1 - 0.08 * press, sx = 1 + 0.05 * press;
  const arcEls: React.ReactNode[] = [];
  if (arcs > 0 && arcs < 1) {
    [0, 1, 2].forEach((i) => {
      const a = clamp01((arcs - i * 0.12) / 0.45);
      const b = clamp01((arcs - 0.35 - i * 0.12) / 0.5);
      if (a <= b) return;
      const r = 17 + i * 13;
      const { x: tx, y: ty } = WALKIE.tip;
      // right fan and left fan, drawn from the middle outwards
      arcEls.push(
        <Stroke key={`r${i}`} d={arc(tx, ty, r, -0.95, 0.95)} range={[0.5 - a / 2 + b / 2, 0.5 + a / 2 - b / 2]} width={4.2} color={C.violet} />,
        <Stroke key={`l${i}`} d={arc(tx, ty, r, Math.PI - 0.95, Math.PI + 0.95)} range={[0.5 - a / 2 + b / 2, 0.5 + a / 2 - b / 2]} width={4.2} color={C.violet} />,
      );
    });
  }
  return (
    <g transform={`translate(${x} ${y}) scale(${k}) rotate(${tilt} 0 ${WALKIE.bottom})`}>
      <g transform={`translate(0 ${WALKIE.bottom}) scale(${sx} ${sy}) translate(0 ${-WALKIE.bottom})`}>
        {arcEls}
        {/* antenna + knob */}
        <rect x={-21} y={-98} width={12} height={54} rx={6} fill={C.violet} />
        <rect x={6} y={-60} width={14} height={14} rx={3.5} fill={C.violet} />
        {/* PTT on the left side */}
        <rect x={-31} y={-24} width={8} height={30} rx={3} fill={C.violet} />
        {/* body */}
        <rect x={-26} y={-50} width={52} height={100} rx={12} fill={C.violet} />
        {/* grille */}
        {[-36, -28, -20, -12].map((gy) => (
          <line key={gy} x1={-16} y1={gy} x2={4} y2={gy} stroke={C.warm} strokeWidth={3.6} strokeLinecap="round" />
        ))}
        {/* display */}
        <rect x={-16} y={-2} width={32} height={18} rx={3.5} fill={C.violet100} />
        <rect x={-11} y={4} width={12} height={6} rx={2} fill={C.violet400} />
        {/* keypad */}
        {[0, 1].map((r) =>
          [0, 1, 2].map((c) => <rect key={`${r}${c}`} x={-15 + c * 11} y={24 + r * 10} width={8} height={6} rx={2} fill={C.violet400} />),
        )}
        {/* LED */}
        {ledGone ? <circle cx={WALKIE.led.x} cy={WALKIE.led.y} r={WALKIE.led.r} fill={C.violet400} /> : <circle cx={WALKIE.led.x} cy={WALKIE.led.y} r={WALKIE.led.r} fill={led ? C.blue : C.violet400} />}
      </g>
    </g>
  );
};

// ------------------------------------------------------------------ crew member

/** the arm + hand that holds the walkie. `dy` (world px) slides it in from below for the grab. */
export const CrewArm: React.FC<{ dy: number; front: boolean }> = ({ dy, front }) => {
  const { x, y } = HELD;
  if (!front) {
    return (
      <g transform={`translate(0 ${dy})`}>
        <path d={`M238 1108 L236 1318 L${x - 4} ${y + 66}`} fill="none" stroke={C.violet400} strokeWidth={50} strokeLinecap="round" strokeLinejoin="round" />
        <rect x={x - 34} y={y + 8} width={68} height={62} rx={26} fill={C.violet200} />
      </g>
    );
  }
  // fingers wrap the body on the right, the thumb rests on the PTT
  return (
    <g transform={`translate(0 ${dy})`}>
      {[0, 1, 2].map((i) => (
        <rect key={i} x={x + 14} y={y + 6 + i * 19} width={40} height={17} rx={8.5} fill={C.violet200} />
      ))}
      <rect x={x - 54} y={y - 14} width={36} height={18} rx={9} fill={C.violet200} />
    </g>
  );
};

export const CrewBody: React.FC<{ frame: number }> = ({ frame }) => {
  const hx = 172, hy = 986, r = 62;
  const sweat = 2 * Math.sin(frame / 5);
  return (
    <g>
      {/* torso: crew blacks, cropped by the frame */}
      <path d="M58 1960 L58 1150 Q58 1078 140 1074 L214 1074 Q290 1078 292 1150 L292 1960 Z" fill={C.violet} />
      <rect x={hx - 20} y={hy + 40} width={40} height={44} rx={10} fill={C.violet200} />
      {/* head */}
      <circle cx={hx} cy={hy} r={r} fill={C.violet200} />
      {/* worried brow + eye + mouth, looking into the room */}
      <path d={`M${hx + 18} ${hy - 22} L${hx + 44} ${hy - 30}`} stroke={C.violet} strokeWidth={6} strokeLinecap="round" />
      <path d={`M${hx + 32} ${hy - 10} L${hx + 32} ${hy + 2}`} stroke={C.violet} strokeWidth={7} strokeLinecap="round" />
      <path d={`M${hx + 26} ${hy + 30} L${hx + 46} ${hy + 28}`} stroke={C.violet} strokeWidth={6} strokeLinecap="round" />
      {/* headset: band, ear cup, mic boom */}
      <path d={arc(hx, hy, r + 7, Math.PI * 1.02, Math.PI * 1.98)} fill="none" stroke={C.violet} strokeWidth={11} strokeLinecap="round" />
      <rect x={hx - 78} y={hy - 18} width={30} height={46} rx={13} fill={C.violet} />
      <path d={`M${hx - 60} ${hy + 20} Q${hx - 40} ${hy + 58} ${hx + 18} ${hy + 46}`} fill="none" stroke={C.violet} strokeWidth={6} strokeLinecap="round" />
      {/* one bead of sweat */}
      <path d={`M${hx + 58} ${hy - 58 + sweat} q 9 14 0 20 q -9 -6 0 -20 Z`} fill={C.violet400} />
    </g>
  );
};

// ------------------------------------------------------------------ ballroom

const ROWS = [
  { y: 884, r: 21 },
  { y: 990, r: 26 },
  { y: 1110, r: 32 },
  { y: 1252, r: 39 },
  { y: 1418, r: 47 },
];
const LAMPS = [520, 730, 940];

/** delegate: calm, eyes closed in a smile, lit */
const Delegate: React.FC<{ x: number; y: number; r: number; body: string; badge: boolean; bob: number }> = ({ x, y, r, body, badge, bob }) => {
  const sw = Math.max(2.4, r * 0.11);
  const yy = y + bob;
  return (
    <g>
      <rect x={x - 1.3 * r} y={yy + 1.05 * r} width={2.6 * r} height={3 * r} rx={1.15 * r} fill={body} />
      {badge ? <rect x={x + 0.3 * r} y={yy + 1.7 * r} width={0.5 * r} height={0.62 * r} rx={0.08 * r} fill={C.white} /> : null}
      <circle cx={x} cy={yy} r={r} fill={C.violet200} />
      <path d={arc(x - 0.36 * r, yy + 0.02 * r, 0.17 * r, Math.PI, Math.PI * 2)} fill="none" stroke={C.violet} strokeWidth={sw} strokeLinecap="round" />
      <path d={arc(x + 0.36 * r, yy + 0.02 * r, 0.17 * r, Math.PI, Math.PI * 2)} fill="none" stroke={C.violet} strokeWidth={sw} strokeLinecap="round" />
      <path d={arc(x, yy + 0.22 * r, 0.32 * r, 0.15 * Math.PI, 0.85 * Math.PI)} fill="none" stroke={C.violet} strokeWidth={sw} strokeLinecap="round" />
    </g>
  );
};

export const Ballroom: React.FC<{ frame: number; lamps: number }> = ({ frame, lamps }) => {
  const els: React.ReactNode[] = [];
  ROWS.forEach((row, ri) => {
    const step = row.r * 3.05;
    const x0 = 420 + (ri % 2) * step * 0.5;
    let i = 0;
    for (let x = x0; x < 1080 + row.r * 2; x += step, i++) {
      const body = (i + ri) % 3 === 1 ? C.violet : C.violet400;
      const bob = 1.6 * Math.sin(frame / 22 + i * 1.3 + ri * 0.7);
      els.push(<Delegate key={`${ri}-${i}`} x={x} y={row.y} r={row.r} body={body} badge={(i + ri * 2) % 3 === 0} bob={bob} />);
    }
    // the table in front of this row
    const ty = row.y + 2.25 * row.r;
    els.push(<rect key={`t${ri}`} x={380} y={ty} width={760} height={0.78 * row.r} fill={C.white} />);
    els.push(<line key={`tl${ri}`} x1={380} y1={ty} x2={1140} y2={ty} stroke={C.violet} strokeWidth={Math.max(3, row.r * 0.1)} />);
  });
  return (
    <g>
      {/* light: truss, lamps and flat white beams onto the room */}
      {LAMPS.map((lx, i) => {
        const on = clamp01(lamps * 3 - i);
        if (on <= 0) return null;
        const spread = 170 * on;
        return <path key={`b${i}`} d={`M${lx - 12} 690 L${lx + 12} 690 L${lx + spread} 1560 L${lx - spread} 1560 Z`} fill={C.white} />;
      })}
      <line x1={390} y1={656} x2={1100} y2={656} stroke={C.violet} strokeWidth={7} strokeLinecap="round" />
      {LAMPS.map((lx) => (
        <path key={`l${lx}`} d={`M${lx - 18} 660 L${lx + 18} 660 L${lx + 12} 690 L${lx - 12} 690 Z`} fill={C.violet} />
      ))}
      {els}
    </g>
  );
};
