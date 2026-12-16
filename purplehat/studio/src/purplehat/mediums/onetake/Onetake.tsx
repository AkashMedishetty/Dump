/**
 * PheMedium_onetake: "We compose experiences." told as one continuous take with no cuts.
 *
 * A stage light's circle is the hole of a delegate badge; the light's strap is the lanyard; the lanyard's print
 * frays into a dashed flight path; the paper plane folds into a cursor; the cursor's trail draws the PhE mark and
 * the browser's three dots drop in as the PhE dots. Flat shapes on warm white, one camera, real (shutter-sampled)
 * motion blur when the camera whips.
 */
import React from "react";
import { AbsoluteFill, Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { EASE, clamp01, lerp, prog, breathe } from "../../../phe/motion";
import { PheLogo, restPose, type DotId } from "../../../phe/Logo";
import { Dot } from "../../../phe/Dot";
import { matchDot } from "../../../phe/Transitions";
import { Label, TextBlock, layoutText, measure, usePheFont } from "../../../phe/Type";
import { TYPE } from "../../../phe/tokens";
import { DRAW, T } from "./timeline";
import {
  BAND_END, BAND_W, CARD, S_LAUNCH, CURSOR, CURSOR_HEADING, DASH, DIM, GLOBE, HOLE, LOGO, PLANE, TAPER, TOOLBAR_H, WINDOW,
  at, bez, camAt, camTransform, cursorAt, resample, rot, sPlane, sTail, setFinal16, strap, strokeProgress, sub, toScreen, type Fmt,
} from "./geom";

const SAND = C.sand; // kraft card / stage backdrop
const G = 2600; // gravity, world units / s^2
/** kraft overprinted on kraft (multiply): pleats and fold lines on the card */
const PLEAT = "#D9D0C1";

// ------------------------------------------------------------------ small helpers

const fall = (f: number, f0: number, fps: number) => (f <= f0 ? 0 : 0.5 * G * ((f - f0) / fps) ** 2);

/** text in world space, rising through its own band (no fades) */
const RiseText: React.FC<{ text: string; x: number; y: number; size: number; weight?: number; tracking?: number; anchor?: "start" | "middle" | "end"; color?: string; t: number; caps?: boolean; id: string }> = ({
  text, x, y, size, weight = 500, tracking = 0, anchor = "start", color = C.violet, t, caps, id,
}) => {
  if (t <= 0) return null;
  const band = size * 1.3;
  const rise = 1 - t;
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <rect x={x - 4000} y={y - size * 1.0} width={8000} height={band} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>
        <text x={x} y={y + rise * band} fontFamily={FONT_STACK} fontWeight={weight} fontSize={size} letterSpacing={`${tracking}em`} textAnchor={anchor} fill={color} style={{ fontKerning: "normal" }}>
          {caps ? text.toUpperCase() : text}
        </text>
      </g>
    </g>
  );
};

/** stroke drawn along its centre line over range [a, b] (0..1) */
const Line: React.FC<{ d: string; a?: number; b: number; w: number; color?: string; cap?: "round" | "butt"; dash?: string; off?: number }> = ({ d, a = 0, b, w, color = C.violet, cap = "round", dash, off }) => {
  if (b - a <= 0.0005) return null;
  const partial = a > 0.0005 || b < 0.9995;
  return (
    <path
      d={d}
      fill="none"
      stroke={color}
      strokeWidth={w}
      strokeLinecap={cap}
      strokeLinejoin="round"
      {...(dash ? { strokeDasharray: dash, strokeDashoffset: off } : partial ? { pathLength: 1, strokeDasharray: `${b - a} 3`, strokeDashoffset: -a } : {})}
    />
  );
};

const rrPath = (x: number, y: number, w: number, h: number, r: number) =>
  `M${x + w / 2} ${y}H${x + w - r}A${r} ${r} 0 0 1 ${x + w} ${y + r}V${y + h - r}A${r} ${r} 0 0 1 ${x + w - r} ${y + h}H${x + r}A${r} ${r} 0 0 1 ${x} ${y + h - r}V${y + r}A${r} ${r} 0 0 1 ${x + r} ${y}Z`;

// ------------------------------------------------------------------ scene pieces

/** the stage: truss, fixture, light, lectern, stage front, audience. All drawn on/around the badge card. */
const Stage: React.FC<{ f: number; fps: number; fmt: Fmt; sid: string }> = ({ f, fps, sid }) => {
  const hx = HOLE.x, hy = HOLE.y;
  const lit = isLit(f);
  // truss retracts outward from the centre
  const tr = EASE.exit(clamp01((f - T.trussOff[0]) / (T.trussOff[1] - T.trussOff[0])));
  const TW = 300;
  const trussY = hy - 100;
  const trussEls: React.ReactNode[] = [];
  if (tr < 1) {
    for (const side of [-1, 1]) {
      const inner = hx + side * TW * tr; // retracting inner end
      const outer = hx + side * TW;
      const xa = Math.min(inner, outer), xb = Math.max(inner, outer);
      trussEls.push(<line key={"t1" + side} x1={xa} x2={xb} y1={trussY} y2={trussY} stroke={C.violet} strokeWidth={1.3} />);
      trussEls.push(<line key={"t2" + side} x1={xa} x2={xb} y1={trussY + 7} y2={trussY + 7} stroke={C.violet} strokeWidth={1.3} />);
      // lattice
      let d = "";
      for (let x = hx; side > 0 ? x < outer : x > outer; x += side * 7) {
        const xn = x + side * 7;
        if ((side > 0 && x < inner) || (side < 0 && x > inner)) continue;
        const up = Math.round((x - hx) / 7) % 2 === 0;
        d += `M${x} ${up ? trussY : trussY + 7}L${xn} ${up ? trussY + 7 : trussY}`;
      }
      trussEls.push(<path key={"t3" + side} d={d} stroke={C.violet} strokeWidth={0.8} fill="none" />);
    }
  }
  // cone + spot (white when lit). When the light goes out the circle stays: it is a hole (ground colour).
  const lensY = hy - 74;
  const els: React.ReactNode[] = [];
  if (lit) {
    // beam from the lens to the circle's tangent points, so beam + circle read as one clean shape
    const d0 = hy - lensY + 6, ca = HOLE.r / d0, sa = Math.sqrt(1 - ca * ca);
    const tx = HOLE.r * sa, ty = hy - HOLE.r * ca;
    els.push(<path key="cone" d={`M${hx - 6} ${lensY}L${hx + 6} ${lensY}L${hx + tx} ${ty}L${hx - tx} ${ty}Z`} fill={C.white} />);
  }
  // lectern + mic: sinks away on the strike
  const lecY = fall(f, T.strike, fps);
  const floorY = hy + 52;
  const fascY = fall(f, T.strike + 4, fps);
  // audience: a row of people (circles + shoulders) seen from behind
  const heads: React.ReactNode[] = [];
  const N = 25;
  for (let i = 0; i < N; i++) {
    const x = hx + (i - (N - 1) / 2) * 21 + ((i * 37) % 7) - 3;
    const row = i % 2;
    const by = hy + 96 + row * 9 + ((i * 13) % 3);
    const delay = T.strike + 1 + Math.abs(i - (N - 1) / 2) * 0.55;
    const dy = fall(f, delay, fps);
    if (dy > 400) continue;
    const bob = f < T.strike ? 0.5 * Math.sin(f * 0.21 + i * 1.7) : 0;
    const spin = dy * 0.04 * (i % 2 ? 1 : -1);
    heads.push(
      <g key={i} transform={`translate(${x} ${by + dy + bob}) rotate(${spin})`}>
        <circle cx={0} cy={-15} r={6.6} fill={C.violet} />
        <path d="M-10 12V0A10 10 0 0 1 10 0V12Z" fill={C.violet} transform="translate(0 -4)" />
      </g>,
    );
  }
  // drapes: pleat lines on the backdrop, flown out upward on the strike
  const drapes: React.ReactNode[] = [];
  for (let i = -30; i <= 30; i++) {
    const x = hx + i * 8.2 + ((i * 53) % 5) * 0.6;
    if (Math.abs(x - hx) < 26) continue; // keep the spot clean
    const up = EASE.exit(clamp01((f - (T.strike + 1 + Math.abs(i) * 0.18)) / 9));
    if (up >= 1) continue;
    const y0 = CARD.y, y1 = floorY;
    drapes.push(<line key={"d" + i} x1={x} x2={x} y1={y0} y2={y1 - (y1 - y0) * up} stroke={PLEAT} strokeWidth={i % 3 === 0 ? 1.1 : 0.7} />);
  }
  return (
    <g>
      <g clipPath={`url(#${sid}-card)`}>{drapes}</g>
      {trussEls}
      {els}
      {/* lectern */}
      {lecY < 300 ? (
        <g transform={`translate(0 ${lecY})`}>
          <path d={`M${hx - 15} ${hy + 27}L${hx + 15} ${hy + 27}L${hx + 11} ${floorY}L${hx - 11} ${floorY}Z`} fill={C.violet} />
          <rect x={hx - 15} y={hy + 27} width={30} height={2.4} fill={C.violet} />
          <line x1={hx + 6} y1={hy + 27} x2={hx + 9.5} y2={hy + 17} stroke={C.violet} strokeWidth={1} strokeLinecap="round" />
          <circle cx={hx + 9.9} cy={hy + 15.8} r={1.7} fill={C.violet} />
        </g>
      ) : null}
      {/* stage front */}
      {fascY < 400 ? (
        <g transform={`translate(0 ${fascY})`}>
          <rect x={hx - 400} y={floorY} width={800} height={13} fill={C.violet} />
          <RiseText id={`${sid}-fasc`} text="Events & conferences" caps x={hx} y={floorY + 8.4} size={4.6} tracking={0.22} anchor="middle" color={C.warm} t={1} />
        </g>
      ) : null}
      {heads}
    </g>
  );
};

/** fixture (stage) -> lanyard clip (badge). Returns geometry: top of the body (where the strap attaches). */
function fixture(f: number, fps: number) {
  const hy = HOLE.y;
  const fallU = clamp01((f - T.fixtureFall) / (T.clip - T.fixtureFall));
  let dy = 41 * EASE.drop(fallU);
  if (f > T.clip) dy += -2.6 * Math.exp(-(f - T.clip) / 4) * Math.sin(((f - T.clip) / fps) * 40);
  const m = EASE.travel(clamp01((f - (T.clip - 7)) / 9));
  const top = hy - 89 + dy;
  // release: the clip reels up into the strap's end
  const rel = EASE.anticipate(clamp01((f - T.release) / 9));
  // body: fixture can (trapezoid 14 -> 20 wide, 14 tall) -> clip (12 wide, 22 tall, rounded)
  const wTop = lerp(14, 12, m), wBot = lerp(20, 12, m), h = lerp(14, 22, m) * (1 - rel);
  return { top, wTop, wBot, h, m, rel };
}

const Fixture: React.FC<{ f: number; fps: number }> = ({ f, fps }) => {
  const hx = HOLE.x;
  const g = fixture(f, fps);
  if (g.h < 0.5) return null;
  const lit = isLit(f);
  const y0 = g.top, y1 = g.top + g.h;
  const rr = Math.min(3 + 3 * g.m, g.h / 2);
  const body = `M${hx - g.wTop / 2 + rr * 0.3} ${y0}L${hx + g.wTop / 2 - rr * 0.3} ${y0}Q${hx + g.wTop / 2} ${y0} ${hx + g.wTop / 2} ${y0 + rr * 0.5}L${hx + g.wBot / 2} ${y1 - rr}Q${hx + g.wBot / 2} ${y1} ${hx + g.wBot / 2 - rr} ${y1}L${hx - g.wBot / 2 + rr} ${y1}Q${hx - g.wBot / 2} ${y1} ${hx - g.wBot / 2} ${y1 - rr}L${hx - g.wTop / 2} ${y0 + rr * 0.5}Q${hx - g.wTop / 2} ${y0} ${hx - g.wTop / 2 + rr * 0.3} ${y0}Z`;
  const yk = 1 - g.m;
  const ringOn = clamp01((f - (T.clip - 2)) / 4);
  const ringOff = EASE.exit(clamp01((f - (T.release - 4)) / 6));
  return (
    <g>
      {yk > 0.02 ? <path d={`M${hx - 13 * yk} ${y0 + 9}V${y0 - 2}H${hx + 13 * yk}V${y0 + 9}`} stroke={C.violet} strokeWidth={1.4} fill="none" strokeLinejoin="round" /> : null}
      <path d={body} fill={C.violet} />
      {g.m < 0.5 ? <rect x={hx - g.wBot / 2 + 2} y={y1 - 1.6} width={g.wBot - 4} height={1.6} fill={lit ? C.white : C.violet400} /> : null}
      {g.m > 0.5 && g.h > 12 ? <rect x={hx - 2} y={y0 + 5} width={4} height={g.h - 11} rx={2} fill={SAND} /> : null}
      {ringOn > 0 && ringOff < 1 ? <Line d={`M${hx} ${y1}A13 13 0 1 0 ${hx + 0.01} ${y1}`} a={ringOff} b={EASE.arrive(ringOn)} w={2.8} /> : null}
    </g>
  );
};

const isLit = (f: number) => f >= T.lightOn && !(f >= T.lightOn + 2 && f < T.lightOn + 3) && f < T.lightOff;

/**
 * The lanyard band (violet strap with warm-white print). Once the plane launches it runs up the strap and the band
 * frays behind it: the print bars widen until they cut the band into the dashes of the flight path.
 */
const Lanyard: React.FC<{ f: number; fps: number }> = ({ f, fps }) => {
  const hx = HOLE.x;
  const g = fixture(f, fps);
  const bottomY = g.top + 1;
  const up = EASE.arrive(clamp01((f - T.strapUp[0]) / (T.strapUp[1] - T.strapUp[0])));
  const topS = lerp(2580 - (HOLE.y - 100 + 7), BAND_END, up);
  const sP = f >= T.launch ? sPlane(f) : -1e9; // plane nose
  const fray = (s: number) => (sP < -1e8 ? 0 : clamp01((sP - 18 - s) / TAPER)); // 0 = band, 1 = dash
  const topY = 2580 - topS;
  const botS = 2580 - bottomY;
  const s0 = Math.max(botS, sP < -1e8 ? botS : sP - 18 - TAPER);
  if (topS - s0 <= 0) return null;
  const pts: Array<[number, number]> = [];
  for (let s = s0; s <= topS; s += 2) pts.push([2580 - s, lerp(BAND_W, DASH.w, EASE.travel(fray(s)))]);
  pts.push([topY, lerp(BAND_W, DASH.w, EASE.travel(fray(topS)))]);
  const d = "M" + pts.map(([y, w]) => `${(hx - w / 2).toFixed(2)} ${y.toFixed(2)}`).join("L") + "L" + [...pts].reverse().map(([y, w]) => `${(hx + w / 2).toFixed(2)} ${y.toFixed(2)}`).join("L") + "Z";
  const els: React.ReactNode[] = [<path key="band" d={d} fill={C.violet} />];
  const stS = Math.max(s0, sP < -1e8 ? s0 : sP - 18);
  if (topS - stS > 1) for (const sx of [-1, 1]) els.push(<line key={"st" + sx} x1={hx + sx * (BAND_W / 2 - 2.4)} x2={hx + sx * (BAND_W / 2 - 2.4)} y1={2580 - stS} y2={topY} stroke={C.warm} strokeWidth={0.6} strokeDasharray="2.2 1.6" />);
  for (let k = 0; k < 40; k++) {
    const a = k * DASH.period + 16, b = a + 14;
    if (b < s0 || a > topS) continue;
    const ya = 2580 - Math.min(b, topS), yb = 2580 - Math.max(a, s0);
    const u = EASE.travel(fray((a + b) / 2));
    const bw = lerp(BAND_W, DASH.w, u);
    const pw = lerp(3.2, bw + 0.8, u);
    const inset = lerp(3.5, -0.4, u);
    els.push(<rect key={"p" + k} x={hx - pw / 2} y={ya + inset} width={pw} height={Math.max(0, yb - ya - 2 * inset)} rx={lerp(1.6, 0, u)} fill={C.warm} />);
  }
  return <g>{els}</g>;
};

// ------------------------------------------------------------------ the badge, and how it folds into a paper plane

type Pt = [number, number];
const mixHex = (a: string, b: string, u: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return "#" + pa.map((v, i) => Math.round(lerp(v, pb[i], u)).toString(16).padStart(2, "0")).join("");
};
const ptsD = (p: Pt[]) => "M" + p.map(([x, y]) => `${x.toFixed(2)} ${y.toFixed(2)}`).join("L") + "Z";
/** orthographic projection of a point rotating theta about the fold line through a, b */
function foldPt(p: Pt, a: Pt, b: Pt, theta: number): Pt {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy);
  const ux = dx / l, uy = dy / l;
  const t = (p[0] - a[0]) * ux + (p[1] - a[1]) * uy;
  const fx = a[0] + ux * t, fy = a[1] + uy * t;
  const c = Math.cos(theta);
  return [fx + (p[0] - fx) * c, fy + (p[1] - fy) * c];
}

const CX = CARD.x + CARD.w / 2;
const NOSE: Pt = [CX, CARD.y];
const LC: Pt = [CARD.x, CARD.y + CARD.w / 2], RC: Pt = [CARD.x + CARD.w, CARD.y + CARD.w / 2];
const TL: Pt = [CARD.x, CARD.y], TR: Pt = [CARD.x + CARD.w, CARD.y];
const BL: Pt = [CARD.x, CARD.y + CARD.h], BR: Pt = [CARD.x + CARD.w, CARD.y + CARD.h];
const DART_HEADING = -Math.PI / 2;

/** the dart in world coordinates (nose on the strap) for the morph target */
const dartAt = (nose: Pt, a: number, k = 1): Pt[] => PLANE.map((p) => rot([p[0] * k, p[1] * k], a)).map(([x, y]) => [x + nose[0], y + nose[1]] as Pt);

const Badge: React.FC<{ f: number; fps: number; sid: string }> = ({ f, sid }) => {
  const t = (start: number, dur = 13) => prog(f, start, dur, "enter") * (1 - prog(f, T.release - 6, 9, "exit"));
  const stripe = EASE.arrive(clamp01((f - (T.badgeText + 2)) / 14)) * (1 - EASE.exit(clamp01((f - (T.release - 6)) / 10)));
  const lit = isLit(f);
  if (f >= T.dart[0]) return null; // from here the Flyer draws the folding plane
  const thL = Math.PI * EASE.travel(clamp01((f - T.foldL[0]) / (T.foldL[1] - T.foldL[0])));
  const thR = Math.PI * EASE.travel(clamp01((f - T.foldR[0]) / (T.foldR[1] - T.foldR[0])));
  const folding = thL > 0 || thR > 0;
  const sh = (f < T.pull[0] ? 0 : EASE.arrive(clamp01((f - T.pull[0]) / 20))) * (1 - EASE.travel(clamp01((f - T.release) / 6)));
  // base card: corners that are folding are cut away along their fold lines (clipped to the rounded card)
  const baseD = folding ? ptsD([LC, ...(thL > 0 ? [] : [TL]), NOSE, ...(thR > 0 ? [] : [TR]), RC, BR, BL]) : rrPath(CARD.x, CARD.y, CARD.w, CARD.h, CARD.r);
  const flap = (corner: Pt, a: Pt, b: Pt, th: number) => {
    if (th <= 0) return null;
    const p = foldPt(corner, a, b, th);
    return <path d={ptsD([a, p, b])} fill={Math.cos(th) > 0 ? SAND : C.white} stroke={Math.cos(th) > 0 ? "none" : C.violet} strokeWidth={1.2} strokeLinejoin="round" />;
  };
  return (
    <g>
      <defs>
        <filter id={`${sid}-fib`} x={CARD.x - 20} y={CARD.y - 20} width={CARD.w + 40} height={CARD.h + 40} filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse">
          <feTurbulence type="fractalNoise" baseFrequency="1.3 0.22" numOctaves={2} seed={7} result="n" />
          <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 18 -11.6" result="a" />
          <feComposite in="SourceGraphic" in2="a" operator="in" />
        </filter>
        <clipPath id={`${sid}-card`}>
          <path d={rrPath(CARD.x, CARD.y, CARD.w, CARD.h, CARD.r)} />
        </clipPath>
      </defs>
      {sh > 0.05 ? <path d={rrPath(CARD.x + 9 * sh, CARD.y + 13 * sh, CARD.w, CARD.h, CARD.r)} fill={PLEAT} /> : null}
      <path d={baseD} fill={SAND} clipPath={`url(#${sid}-card)`} />
      <path d={baseD} fill={PLEAT} clipPath={`url(#${sid}-card)`} filter={`url(#${sid}-fib)`} />
      {!folding || (thL < Math.PI / 2 && thR < Math.PI / 2) ? <circle cx={HOLE.x} cy={HOLE.y} r={HOLE.r} fill={lit ? C.white : C.warm} /> : null}
      {stripe > 0 ? (
        <g clipPath={`url(#${sid}-card)`}>
          <rect x={CARD.x} y={CARD.y + CARD.h - 74} width={CARD.w * stripe} height={74} fill={C.blue} />
        </g>
      ) : null}
      <RiseText id={`${sid}-b0`} text="MBSE Summit" x={CX} y={2770} size={40} tracking={-0.025} anchor="middle" t={t(T.badgeText)} />
      <RiseText id={`${sid}-b1`} text="2025" x={CX} y={2818} size={40} tracking={-0.025} anchor="middle" t={t(T.badgeText + 3)} />
      <RiseText id={`${sid}-b2`} text="INCOSE India · PCCOE Pune" x={CX} y={2876} size={12.5} weight={500} tracking={0.14} caps anchor="middle" t={t(T.badgeText + 7)} />
      <RiseText id={`${sid}-b3`} text="Delegate" x={CX} y={CARD.y + CARD.h - 31} size={15} weight={500} tracking={0.32} caps anchor="middle" color={C.warm} t={t(T.badgeText + 10)} />
      {flap(TL, NOSE, LC, thL)}
      {flap(TR, NOSE, RC, thR)}
      {folding ? <line x1={CX} y1={CARD.y} x2={CX} y2={CARD.y + CARD.w / 2} stroke={C.violet} strokeWidth={thL > 2.8 && thR > 2.8 ? 1.2 : 0} /> : null}
    </g>
  );
};

/** globe: a kraft disc, meridians + parallels drawn along their centre lines, slowly turning */
const Globe: React.FC<{ f: number }> = ({ f }) => {
  const { x, y, r } = GLOBE;
  const p = (i: number) => EASE.draw(clamp01((f - T.globe[0] - 4 - i * 3) / (T.globe[1] - T.globe[0] - 18)));
  const disc = EASE.overshoot(clamp01((f - T.globe[0]) / 12));
  const spin = ((f - T.globe[0]) / 30) * 0.3;
  const mer = [0, 1, 2].map((k) => {
    const ph = spin + (k * Math.PI) / 3;
    const rx = Math.abs(Math.cos(ph)) * r * 0.9;
    return `M${x} ${y - r}A${rx.toFixed(2)} ${r} 0 0 ${Math.cos(ph) > 0 ? 1 : 0} ${x} ${y + r}`;
  });
  const par = [-0.5, 0, 0.5].map((k) => {
    const yy = y + k * r, hw = Math.sqrt(r * r - (k * r) ** 2);
    return `M${x - hw} ${yy}H${x + hw}`;
  });
  return (
    <g>
      {disc > 0 ? <circle cx={x} cy={y} r={r * disc} fill={SAND} /> : null}
      {mer.map((d, i) => <Line key={"m" + i} d={d} b={p(1 + i)} w={3.2} />)}
      {par.map((d, i) => <Line key={"p" + i} d={d} b={p(3 + i)} w={3.2} />)}
      <Line d={`M${x} ${y - r}A${r} ${r} 0 1 1 ${x - 0.01} ${y - r}`} b={p(0)} w={5.2} />
    </g>
  );
};

/** paper: white with a violet ink outline and crease, and a flat kraft shadow on the ground */
const Paper: React.FC<{ pts: Pt[]; crease?: [Pt, Pt] | null; fill?: string; line?: number; shadow?: Pt }> = ({ pts, crease, fill = C.white, line = 2.4, shadow }) => (
  <g>
    {shadow && (shadow[0] !== 0 || shadow[1] !== 0) ? <path d={ptsD(pts.map(([x, y]) => [x + shadow[0], y + shadow[1]] as Pt))} fill={PLEAT} /> : null}
    <path d={ptsD(pts)} fill={fill} stroke={C.violet} strokeWidth={line} strokeLinejoin="round" />
    {crease ? <line x1={crease[0][0]} y1={crease[0][1]} x2={crease[1][0]} y2={crease[1][1]} stroke={C.violet} strokeWidth={line * 0.8} strokeLinecap="round" /> : null}
  </g>
);

/** badge -> dart (fold morph) -> flying plane -> cursor */
const Flyer: React.FC<{ f: number; fmt: Fmt }> = ({ f, fmt }) => {
  if (f < T.dart[0]) return null;
  const P = strap();
  const N = 72;
  const nose0: Pt = [NOSE[0], NOSE[1]];
  if (f < T.launch) {
    // the folded pentagon squeezes into the dart: outline morph, kraft -> white, the two flaps become the wings
    const u = EASE.travel(clamp01((f - T.dart[0]) / (T.dart[1] - T.dart[0])));
    // vertex-to-vertex: nose->nose, fold corners->wingtips, bottom corners->inner trailing edge, bottom middle->tail notch
    const A: Pt[] = [NOSE, LC, BL, [CX, CARD.y + CARD.h], BR, RC];
    const dip = 7 * Math.sin(Math.PI * clamp01((f - 149) / 8)); // anticipation: crouch before the launch
    const B = dartAt([nose0[0], nose0[1] + dip], DART_HEADING);
    const pts = A.map((p, i) => [lerp(p[0], B[i][0], u), lerp(p[1], B[i][1], u)] as Pt);
    const tail = lerp(CARD.y + CARD.w / 2, nose0[1] + 38 * 1.45, u);
    const flapL: Pt[] = [NOSE, [lerp(LC[0], nose0[0] - 3.5 * 1.45, u), lerp(LC[1], nose0[1] + 33 * 1.45, u)], [CX, tail]];
    const flapR: Pt[] = [NOSE, [lerp(RC[0], nose0[0] + 3.5 * 1.45, u), lerp(RC[1], nose0[1] + 33 * 1.45, u)], [CX, tail]];
    return (
      <g>
        <Paper pts={pts} fill={mixHex(SAND, C.white, EASE.travel(clamp01((u - 0.35) / 0.55)))} line={lerp(0, 2.4, u)} crease={u > 0.2 ? [NOSE, [CX, tail]] : null} />
        {u < 0.8 ? (
          <g>
            <path d={ptsD(flapL)} fill={C.white} stroke={C.violet} strokeWidth={1.2} strokeLinejoin="round" />
            <path d={ptsD(flapR)} fill={C.white} stroke={C.violet} strokeWidth={1.2} strokeLinejoin="round" />
          </g>
        ) : null}
      </g>
    );
  }
  if (f < T.fold[0]) {
    const s = sPlane(f);
    const q = at(P, s);
    let x = q.x, y = q.y, a = q.a;
    if (f > T.land) {
      x -= 8 * EASE.arrive(clamp01((f - T.land) / 8));
      a = Math.PI;
    }
    const fl = clamp01((f - T.launch) / (T.land - T.launch));
    const alt = 30 * Math.sin(Math.PI * Math.min(1, fl * 1.15)) * clamp01((f - T.launch) / 10);
    const bank = f > T.land ? 1 : 0.9 + 0.1 * Math.cos(f * 0.35);
    const pts = PLANE.map((p) => rot([p[0], p[1] * bank], a)).map(([px, py]) => [px + x, py + y] as Pt);
    const cr = rot([-38 * 1.45, 0], a);
    return <Paper pts={pts} crease={[[x, y], [x + cr[0], y + cr[1]]]} shadow={[alt * 0.3, alt * 0.55]} />;
  }
  const cs = cursorAt(f, fmt);
  if (cs.scale <= 0.01) return null;
  const u = EASE.travel(clamp01((f - T.fold[0]) / (T.fold[1] - T.fold[0])));
  const ang = lerp(Math.PI, CURSOR_HEADING + 2 * Math.PI, u);
  const plane = resample(PLANE, N);
  const cur = resample(CURSOR.map((p) => rot(p, -CURSOR_HEADING)), N);
  const pts = plane.map((p, i) => rot([lerp(p[0], cur[i][0], u), lerp(p[1], cur[i][1], u)], ang)).map(([px, py]) => [px * cs.scale + cs.x, py * cs.scale + cs.y] as Pt);
  const cr = rot([-38 * 1.45 * (1 - u), 0], ang);
  const press = cs.scale < 1 && cs.scale > 0.85;
  return <Paper pts={pts} crease={u < 0.95 ? [[cs.x, cs.y], [cs.x + cr[0] * cs.scale, cs.y + cr[1] * cs.scale]] : null} line={lerp(2.4, 3.0, u)} shadow={press ? [0, 0] : [2.5 * u, 4 * u]} />;
};

/** the cursor's pen-up trail: short dashes behind it */
const CursorTrail: React.FC<{ f: number; fmt: Fmt }> = ({ f, fmt }) => {
  if (f < T.fold[1]) return null;
  const segs: string[] = [];
  let cur = "";
  for (let k = 14; k >= 0; k--) {
    const ff = f - k * 0.6;
    const c = cursorAt(ff, fmt);
    if (c.pen || c.scale <= 0.01 || ff < T.fold[1]) {
      if (cur) segs.push(cur);
      cur = "";
      continue;
    }
    cur += `${cur ? "L" : "M"}${c.x.toFixed(1)} ${c.y.toFixed(1)}`;
  }
  if (cur) segs.push(cur);
  return <g>{segs.map((d, i) => <path key={i} d={d} fill="none" stroke={C.violet} strokeWidth={3.4} strokeDasharray="7 9" strokeLinecap="round" />)}</g>;
};

/** browser window: frame + toolbar + URL typed; draws on, draws off */
const Browser: React.FC<{ f: number; fmt: Fmt; sid: string }> = ({ f, fmt }) => {
  const Wd = WINDOW[fmt];
  const on = EASE.draw(clamp01((f - T.window[0]) / (T.window[1] - T.window[0])));
  const off = EASE.exit(clamp01((f - T.windowOff[0]) / (T.windowOff[1] - T.windowOff[0])));
  if (on <= 0 || off >= 1) return null;
  const ty = Wd.y + TOOLBAR_H;
  const bar = EASE.draw(clamp01((f - T.window[0] - 10) / 16));
  const pill = { x: Wd.x + 170, y: Wd.y + 18, w: Math.min(620, Wd.w - 350), h: 36 };
  const pillOn = EASE.draw(clamp01((f - T.window[0] - 14) / 14));
  const url = "purplehatevents.in";
  const nChars = Math.floor(clamp01((f - T.url[0]) / (T.url[1] - T.url[0])) * url.length + 0.0001);
  const caret = f >= T.url[0] - 6 && f < T.windowOff[0] && Math.floor(f / 8) % 2 === 0;
  const textW = measure(url.slice(0, nChars), { size: 22, lh: 28, weight: 400, tracking: 0.01 });
  const pillOff = EASE.exit(clamp01((f - T.windowOff[0]) / 14));
  return (
    <g>
      <Line d={rrPath(Wd.x, Wd.y, Wd.w, Wd.h, 30)} a={off} b={on} w={4.4} />
      <Line d={`M${Wd.x} ${ty}H${Wd.x + Wd.w}`} a={off} b={bar} w={3} />
      {pillOn > 0 && pillOff < 1 ? (
        <g>
          <Line d={rrPath(pill.x, pill.y, pill.w, pill.h, 18)} a={pillOff} b={pillOn} w={2.6} />
          {pillOff < 0.3 ? (
            <text x={pill.x + 26} y={pill.y + 25.5} fontFamily={FONT_STACK} fontSize={22} fontWeight={400} letterSpacing="0.01em" fill={C.violet}>
              {url.slice(0, nChars)}
            </text>
          ) : null}
          {caret && pillOff < 0.3 ? <rect x={pill.x + 28 + textW} y={pill.y + 8} width={2.2} height={21} fill={C.violet} /> : null}
        </g>
      ) : null}
    </g>
  );
};

/** toolbar dots: outline circles in the browser; they fill and hop down to become the PhE dots */
function toolbarDot(i: number, fmt: Fmt) {
  const Wd = WINDOW[fmt];
  return { x: Wd.x + 46 + i * 34, y: Wd.y + TOOLBAR_H / 2, r: 9.5 };
}

// ------------------------------------------------------------------ the frame

export const OnetakeFrame: React.FC<{ f: number; fmt: Fmt; sid: string; mb?: { std: number; deg: number } | null }> = ({ f, fmt, sid, mb }) => {
  const fps = 30;
  const P = strap();
  const L = LOGO();
  const { W, H } = DIM[fmt];
  // ---- dashed flight path (trail of the plane), tail retracts so only the orbit remains
  const head = f >= T.launch ? sPlane(f) - 18 : S_LAUNCH;
  const tail = Math.max(S_LAUNCH, Math.min(head, sTail(f)));
  const trailD = sub(P, tail, head);
  // ---- scroll (website)
  const scroll = 1150 * bez(0.55, 0, 0.3, 1)(clamp01((f - T.scroll[0]) / (T.scroll[1] - T.scroll[0])));
  const Wd = WINDOW[fmt];
  const pageClip = f >= T.press - 4;
  // ---- logo
  const sp = strokeProgress(f);
  const pose = restPose();
  for (const id of Object.keys(pose.strokes)) pose.strokes[id as keyof typeof pose.strokes] = [0, sp[id] ?? 0];
  const wu = clamp01((f - T.word) / 16);
  pose.word = { y: 46 * (1 - EASE.arrive(wu)), o: wu > 0 ? 1 : 0 };
  const showLogo = f >= DRAW[1].f[0];
  // ---- the three dots: toolbar -> logo
  const ids: DotId[] = ["P", "h", "E"];
  const dots = ids.map((id, i) => {
    const a = toolbarDot(i, fmt), b = L.dot(id);
    const land = T.dots[i];
    const m = matchDot(f, fps, a, b, land - T.dotHop, land, 46);
    const fill = clamp01((f - (land - T.dotHop - 5)) / 5);
    let k = 1;
    const idle = T.dots[2] + 30 + i * 8;
    if (f > idle) k = breathe(f - idle, 2.4 * fps, 0.07);
    return { m, fill, k, show: f >= T.window[0] + 16 + i * 3, pop: EASE.overshoot(clamp01((f - (T.window[0] + 16 + i * 3)) / 9)) };
  });
  // ---- end type
  const fmt16 = fmt === "16x9";
  const tagX = fmt16 ? 820 : L.x + 0.75 * L.k;
  const tagB = fmt16 ? 616 : 1112;
  const tag = layoutText(["We compose", "experiences."], "h2", tagX, tagB);
  const urlB = fmt16 ? 704 + 88 + 8 : 1440;
  // labels in world space, placed where they read inside the safe zones of each format
  const miceLab = fmt16 ? { x: 925, y: 840, size: 22 } : { x: 90, y: 1262, size: 30 };
  const webLab = fmt16 ? { x: Wd.x + Wd.w - 40, y: Wd.y + 45, size: 20, anchor: "end" as const } : { x: 90, y: 1408, size: 30, anchor: "start" as const };
  const labT = (start: number, end: number) => prog(f, start, 14, "enter") * (1 - prog(f, end, 10, "exit"));

  return (
    <AbsoluteFill style={{ background: C.warm }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <clipPath id={`${sid}-page`}>
            <rect x={Wd.x + 2} y={Wd.y + TOOLBAR_H + 1.5} width={Wd.w - 4} height={Wd.h - TOOLBAR_H - 4} rx={26} />
          </clipPath>
          {mb ? (
            <filter id={`${sid}-mb`} x={-W} y={-H} width={3 * W} height={3 * H} filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB">
              <feGaussianBlur stdDeviation={`${mb.std.toFixed(2)} 0`} />
            </filter>
          ) : null}
        </defs>
        {/* directional motion blur: rotate into the direction of travel, blur along x only, rotate back */}
        <g transform={mb ? `rotate(${mb.deg.toFixed(3)} ${W / 2} ${H / 2})` : undefined} filter={mb ? `url(#${sid}-mb)` : undefined}>
        <g transform={mb ? `rotate(${(-mb.deg).toFixed(3)} ${W / 2} ${H / 2})` : undefined}>
        {mb ? <rect x={-W} y={-H} width={3 * W} height={3 * H} fill={C.warm} /> : null}
        <g transform={camTransform(f, fmt)}>
          {/* ---------------- badge world (stage lives on the badge) */}
          {f < T.window[0] ? (
            <g transform={`rotate(${f > T.clip && f < T.release ? 2.4 * Math.exp(-(f - T.clip) / 20) * Math.sin(((f - T.clip) * 2 * Math.PI) / 30) : 0} ${HOLE.x} ${HOLE.y - 12})`}>
              <Badge f={f} fps={fps} sid={sid} />
              {f < T.pull[1] ? <Stage f={f} fps={fps} fmt={fmt} sid={sid} /> : null}
            </g>
          ) : null}
          {f < T.window[0] ? <Lanyard f={f} fps={fps} /> : null}
          {f < T.window[0] ? <Fixture f={f} fps={fps} /> : null}
          {/* ---------------- page content (scrolls away inside the browser) */}
          <g clipPath={pageClip ? `url(#${sid}-page)` : undefined}>
            <g transform={`translate(0 ${-scroll})`}>
              {f >= T.globe[0] && scroll < 1140 ? <Globe f={f} /> : null}
              {trailD && scroll < 1140 ? <path d={trailD} fill="none" stroke={C.violet} strokeWidth={DASH.w} strokeLinecap="round" strokeDasharray={`${DASH.on} ${DASH.period - DASH.on}`} strokeDashoffset={-(tail - 2.3)} /> : null}
              <RiseText id={`${sid}-mice`} text="MICE · travel & stays" caps x={miceLab.x} y={miceLab.y} size={miceLab.size} tracking={0.2} t={labT(T.miceLabel, 9999)} />
            </g>
          </g>
          {/* ---------------- browser */}
          <Browser f={f} fmt={fmt} sid={sid} />
          {f >= T.window[0] ? <RiseText id={`${sid}-web`} text="Websites & apps" caps x={webLab.x} y={webLab.y} size={webLab.size} tracking={0.2} anchor={webLab.anchor} t={labT(T.webLabel, fmt === "9x16" ? T.draw0 - 8 : T.windowOff[0] - 4)} /> : null}
          {/* ---------------- the mark */}
          {showLogo ? <PheLogo place={L} pose={pose} hideDots={["P", "h", "E"]} /> : null}
          {dots.map((d, i) =>
            d.show ? (
              <g key={i}>
                {d.fill < 1 ? (
                  <circle cx={toolbarDot(i, fmt).x} cy={toolbarDot(i, fmt).y} r={toolbarDot(i, fmt).r * d.pop - 1.3} fill="none" stroke={C.violet} strokeWidth={2.6} />
                ) : null}
                {d.fill > 0 ? <Dot x={d.m.x} y={d.m.y} r={d.m.r * (d.fill < 1 ? d.fill : 1)} xf={{ ...d.m.xf, sx: d.m.xf.sx * d.k, sy: d.m.xf.sy * d.k }} color={C.blue} /> : null}
              </g>
            ) : null,
          )}
          {/* ---------------- end type */}
          <TextBlock layout={tag} frame={f} color={C.violet} reveal={{ start: T.tag, stagger: 4, dur: 14, by: "line" }} />
          <Label text="purplehatevents.in" x={tagX} baseline={urlB} frame={f} reveal={{ start: T.urlEnd, dur: 12 }} />
          {/* ---------------- plane / cursor on top */}
          <CursorTrail f={f} fmt={fmt} />
          <Flyer f={f} fmt={fmt} />
        </g>
        </g>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ motion blur (shutter-sampled, only when things move fast)

/** screen-space velocity of the world under the frame's centre over a 180-degree shutter (half a frame) */
function motionBlur(f: number, fmt: Fmt) {
  const { W, H } = DIM[fmt];
  const c = camAt(f, fmt);
  let best = { len: 0, deg: 0 };
  // sample a few points so a zoom or roll registers too; take the dominant translation
  let sx = 0, sy = 0;
  const pts = [[0.5, 0.5], [0.3, 0.35], [0.7, 0.65], [0.3, 0.65], [0.7, 0.35]];
  for (const [px, py] of pts) {
    const wx = c.x + (px * W - W / 2) / c.z, wy = c.y + (py * H - H / 2) / c.z;
    const a = toScreen(f, fmt, wx, wy), b = toScreen(f - 0.5, fmt, wx, wy);
    sx += a.x - b.x;
    sy += a.y - b.y;
  }
  sx /= pts.length;
  sy /= pts.length;
  const len = Math.hypot(sx, sy);
  best = { len, deg: (Math.atan2(sy, sx) * 180) / Math.PI };
  if (best.len < 2.5) return null;
  return { std: Math.min(28, best.len * 0.33), deg: best.deg };
}

export const PheMediumOnetake: React.FC<{ fmt?: Fmt; muted?: boolean; blur?: boolean }> = ({ fmt = "9x16", muted = false, blur = true }) => {
  const frame = useCurrentFrame();
  useVideoConfig();
  const ready = usePheFont();
  if (!ready) return <AbsoluteFill style={{ background: C.warm }} />;
  if (fmt === "16x9") {
    const tag = layoutText(["We compose", "experiences."], "h2", 820, 616);
    setFinal16({ x: (90 + 820 + Math.max(...tag.lineWidths)) / 2, y: 731, z: 1.28, r: 0 });
  }
  const mb = blur ? motionBlur(frame, fmt) : null;
  return (
    <AbsoluteFill>
      <OnetakeFrame f={frame} fmt={fmt} sid="s0" mb={mb} />
      {muted ? null : <Html5Audio src={staticFile("phe/mediums/onetake.wav")} />}
    </AbsoluteFill>
  );
};

export const ONETAKE_FRAMES = T.end;
export { TYPE };
