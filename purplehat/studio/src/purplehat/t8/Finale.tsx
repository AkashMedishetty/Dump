import React, { useMemo } from "react";
import { measureText } from "@remotion/layout-utils";
import { F } from "./fonts";
import { NUM } from "./glyph";
import { dotHome } from "./S8";
import { BEAT, C, H, W, cl, inCubic, kick, lerp, mix, outBack, outCubic, outExpo, pr, rng, smoother } from "./theme";

// ── the mark: four petals (from the v6 reveal), petal 2 is the dot's colour
const tilePath = (x: number, y: number, s: number, r: number[]) => {
  const [tl, tr, br, bl] = r;
  return `M ${x + tl} ${y} L ${x + s - tr} ${y} A ${tr} ${tr} 0 0 1 ${x + s} ${y + tr} L ${x + s} ${y + s - br} A ${br} ${br} 0 0 1 ${x + s - br} ${y + s} L ${x + bl} ${y + s} A ${bl} ${bl} 0 0 1 ${x} ${y + s - bl} L ${x} ${y + tl} A ${tl} ${tl} 0 0 1 ${x + tl} ${y} Z`;
};
const A = 118;
const TILES = [
  { sx: -1, sy: -1, r: [A, 0, A, 0] },
  { sx: 1, sy: -1, r: [0, A, 0, A] },
  { sx: 1, sy: 1, r: [A, 0, A, 0] },
  { sx: -1, sy: 1, r: [0, A, 0, A] },
];

const Mark: React.FC<{ cx: number; cy: number; p: number; gap?: number }> = ({ cx, cy, p, gap = 14 }) => (
  <g transform={`translate(${cx} ${cy}) rotate(${45 * cl(p)})`}>
    {TILES.map((tile, i) => {
      const q = outBack(cl(p * 1.25 - i * 0.08), 1.8);
      const g = gap * cl(q);
      const x = tile.sx < 0 ? -A - g / 2 : g / 2;
      const y = tile.sy < 0 ? -A - g / 2 : g / 2;
      return (
        <g key={i} transform={`scale(${cl(q, 0, 1.3)})`}>
          <path d={tilePath(x, y, A, tile.r)} fill={i === 1 ? C.lavender : C.cream} />
        </g>
      );
    })}
  </g>
);

/** pictogram crowd for the doors (silhouettes against the light) */
const Crowd: React.FC<{ t: number }> = ({ t }) => {
  const ppl = useMemo(() => {
    const r = rng(91);
    return Array.from({ length: 46 }, (_, i) => ({
      x: -30 + i * 25 + r() * 10,
      y: 1700 + r() * 140 + (i % 3) * 20,
      s: 1.6 + r() * 0.9,
      ph: r(),
    }));
  }, []);
  const beats = [0, 1, 2, 3].map((k) => kick(t, 0.12 + k * BEAT, 6)).reduce((a, b) => a + b, 0);
  return (
    <g>
      {ppl.map((p, i) => {
        const up = cl(pr(t, 0.12 + p.ph * 0.1, 0.3 + p.ph * 0.1));
        const j = -beats * 30 * (0.5 + p.ph);
        const hy = lerp(14, -40, up);
        return (
          <g key={i} transform={`translate(${p.x} ${p.y + j}) scale(${p.s})`} fill={C.ink}>
            <path d={`M-14 0L-22 ${hy}M14 0L22 ${hy}`} stroke={C.ink} strokeWidth={7} strokeLinecap="round" />
            <rect x={-15} y={-8} width={30} height={60} rx={12} />
            <circle cx={0} cy={-22} r={11} />
          </g>
        );
      })}
    </g>
  );
};

/** DROP (16.875) — the doors burst open on the drop. */
export const Doors: React.FC<{ t: number }> = ({ t }) => {
  const open = outBack(pr(t, 0.06, 0.42), 1.15);
  const ang = lerp(0, 1.32, cl(open, 0, 1.1)); // radians each leaf swings outward
  const shake = kick(t, 0.06, 7) * 22 + (kick(t, BEAT, 9) + kick(t, BEAT * 2, 9) + kick(t, BEAT * 3, 9)) * 7;
  const sx = Math.sin(t * 91) * shake;
  const sy = Math.cos(t * 77) * shake;
  const wash = pr(t, 1.55, 1.875);
  const conf = useMemo(() => {
    const r = rng(17);
    const cols = [C.cream, C.lavender, C.purple, C.ink, "#F0C75E"];
    return Array.from({ length: 140 }, () => ({ x: r() * W, d: r() * 1.2, v: 380 + r() * 420, w: 10 + r() * 12, h: 14 + r() * 16, sp: (r() - 0.5) * 900, fl: 5 + r() * 9, c: cols[Math.floor(r() * cols.length)] }));
  }, []);
  const door = (side: -1 | 1) => {
    // hinge at the outer edge; the inner edge swings toward camera and out of frame
    const hingeX = side < 0 ? 40 : W - 40;
    const leafW = W / 2 - 40;
    const c = Math.cos(ang);
    const s = Math.sin(ang);
    const innerX = hingeX - side * leafW * c;
    const grow = 1 + s * 0.55; // the inner edge is nearer the camera: taller
    const top0 = 160;
    const bot0 = 1780;
    const mid = (top0 + bot0) / 2;
    const it = mid - (mid - top0) * grow;
    const ib = mid + (bot0 - mid) * grow;
    const pts = `${hingeX},${top0} ${innerX},${it} ${innerX},${ib} ${hingeX},${bot0}`;
    const handleX = lerp(hingeX, innerX, 0.86);
    return (
      <g>
        <polygon points={pts} fill={mix(C.ink2, "#0b0818", s)} />
        <polygon points={pts} fill="none" stroke={C.purple} strokeWidth={6} />
        <line x1={handleX} y1={lerp(mid - 120, mid - 120 * grow, 1)} x2={handleX} y2={lerp(mid + 120, mid + 120 * grow, 1)} stroke="#d9c38a" strokeWidth={14 * (1 - s * 0.3)} strokeLinecap="round" />
      </g>
    );
  };
  const rays = 22;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="dlight" cx="50%" cy="45%" r="62%">
          <stop offset={0} stopColor={C.white} />
          <stop offset={0.35} stopColor="#efeaff" />
          <stop offset={0.75} stopColor={C.lavender} />
          <stop offset={1} stopColor={C.purple} />
        </radialGradient>
      </defs>
      <g transform={`translate(${sx} ${sy})`}>
        {/* the light beyond the doors */}
        <rect x={-60} y={-60} width={W + 120} height={H + 120} fill="url(#dlight)" />
        {/* god rays */}
        <g transform={`translate(${NUM.cx} ${860}) rotate(${t * 12})`} opacity={0.5 * open}>
          {Array.from({ length: rays }, (_, i) => {
            const a = (i / rays) * Math.PI * 2;
            const w = 0.05 + (i % 3) * 0.02;
            return (
              <path
                key={i}
                d={`M0 0L${Math.cos(a - w) * 2200} ${Math.sin(a - w) * 2200}L${Math.cos(a + w) * 2200} ${Math.sin(a + w) * 2200}Z`}
                fill={i % 2 ? C.white : C.lavender}
                opacity={0.55}
              />
            );
          })}
        </g>
        {/* everything that counted down comes back: beams from the top corners */}
        {[-1, 1].map((sd) => {
          const hx = sd < 0 ? 120 : W - 120;
          const tx = NUM.cx + Math.sin(t * 4 + (sd > 0 ? 2 : 0)) * 380;
          return (
            <polygon key={sd} points={`${hx - 12},0 ${hx + 12},0 ${tx + 120},${1500} ${tx - 120},${1500}`} fill={C.purple} opacity={0.22 * open} style={{ mixBlendMode: "multiply" }} />
          );
        })}
        <Crowd t={t} />
        {/* confetti falling through the light */}
        {conf.map((c, i) => {
          const tau = t - 0.2 - c.d * 0.4;
          if (tau <= 0) return null;
          const y = -40 + c.v * tau;
          const x = c.x + Math.sin(tau * 3 + i) * 40;
          return <rect key={i} x={-c.w / 2} y={-c.h / 2} width={c.w} height={c.h} fill={c.c} transform={`translate(${x} ${y}) rotate(${c.sp * tau}) scale(${Math.cos(tau * c.fl)} 1)`} />;
        })}
        {/* the doors, swinging out on the drop */}
        {ang < 1.5 && (
          <>
            {/* frame */}
            <rect x={0} y={0} width={W} height={160} fill={C.ink} opacity={1 - open * 0.9} />
            {door(-1)}
            {door(1)}
            {/* the gap of light before they move */}
            {open < 0.05 && <rect x={536} y={160} width={8} height={1620} fill={C.white} />}
          </>
        )}
        {/* the word, slammed on the drop */}
        {t > 0.1 && t < 1.2 && (
          <text
            x={NUM.cx}
            y={900}
            textAnchor="middle"
            dominantBaseline="central"
            fontFamily={F.num}
            fontWeight={900}
            fontSize={150}
            fill={C.ink}
            opacity={(1 - pr(t, 0.95, 1.2)) * cl(pr(t, 0.1, 0.16) * 3)}
            transform={`translate(${NUM.cx} 900) scale(${lerp(1.5, 1, outExpo(pr(t, 0.1, 0.3)))}) translate(${-NUM.cx} -900)`}
          >
            OPEN.
          </text>
        )}
      </g>
      {/* the light condenses to purple for the lockup */}
      <rect width={W} height={H} fill={C.purple} opacity={smoother(wash)} />
      <rect width={W} height={H} fill={C.white} opacity={1 - pr(t, 0, 0.08)} />
    </svg>
  );
};

/** LOCK (18.75) + LOOP (20.625): the mark blooms from the dot, the wordmark rises with the dot as its full stop;
 *  then it all collapses back to the dot, which lands where the 8 starts — the first frame again. */
export const Lockup: React.FC<{ t: number }> = ({ t }) => {
  // t runs 0 → 3.75 (two bars)
  const home = useMemo(dotHome, []);
  const L = t; // lockup clock
  const bloom = pr(L, 0.12, 0.62);
  const word = "PurpleHat";
  const word2 = "Events";
  const lay = useMemo(() => {
    const m = (text: string, size: number, weight: string) => measureText({ text, fontFamily: F.num, fontSize: size, fontWeight: weight }).width;
    const fit = (text: string, weight: string) => Math.min(150, (900 / m(text, 100, weight)) * 100);
    const s1 = fit(word, "800");
    const s2 = Math.min(s1, fit(word2 + ".", "400") * 0.82);
    const w1 = m(word, s1, "800");
    const w2 = m(word2, s2, "400");
    const x1 = 540 - w1 / 2;
    const x2 = 540 - (w2 + s2 * 0.3) / 2;
    const xs = (text: string, size: number, weight: string, x0: number) => [...text].map((_, k) => x0 + m(text.slice(0, k), size, weight));
    return { s1, s2, a: xs(word, s1, "800", x1), b: xs(word2, s2, "400", x2), period: { x: x2 + w2 + s2 * 0.16, y: 1150 - s2 * 0.09 } };
  }, []);
  const collapse = pr(L, 1.875, 2.35); // petals fold back, words fall
  const fall = (i: number) => inCubic(pr(L, 1.95 + i * 0.025, 2.45 + i * 0.025));
  // the period dot: lockup position → home
  const per = lay.period;
  const travel = smoother(pr(L, 2.2, 2.85));
  const dx = lerp(per.x, home.x, travel);
  const dy = lerp(per.y, home.y, travel) - Math.sin(Math.PI * travel) * 260;
  const dr = lerp(lay.s2 * 0.09, 30, travel);
  const dotCol = mix(C.lavender, C.purple, pr(L, 2.4, 2.8));
  const creamWipe = smoother(pr(L, 2.5, 3.05));
  const markP = bloom * (1 - outCubic(collapse));
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <rect width={W} height={H} fill={C.purple} />
      {creamWipe > 0 && <circle cx={dx} cy={dy} r={2300 * creamWipe} fill={C.cream} />}
      {markP > 0.001 && <Mark cx={540} cy={660} p={markP} />}
      {/* the crosshair guides of frame one come back so the loop is seamless */}
      {L > 3.35 && (
        <g opacity={0.7 * pr(L, 3.35, 3.7)} stroke={C.purple} strokeWidth={1.5} strokeDasharray="6 8">
          <line x1={0} y1={home.y} x2={W} y2={home.y} />
          <line x1={home.x} y1={0} x2={home.x} y2={H} />
        </g>
      )}
      <g fontFamily={F.num} fontWeight={800}>
        {[...word].map((ch, i) => {
          const rise = outExpo(pr(L, 0.45 + i * 0.035, 1.1 + i * 0.035));
          const f = fall(i);
          return (
            <text key={i} x={lay.a[i]} y={1000 + (1 - rise) * 140 + f * 1100} fontSize={lay.s1} fill={C.cream} opacity={rise} transform={`rotate(${f * (i % 2 ? 40 : -30)} ${lay.a[i]} ${1000 + f * 1100})`}>
              {ch}
            </text>
          );
        })}
        {[...word2].map((ch, i) => {
          const rise = outExpo(pr(L, 0.7 + i * 0.035, 1.3 + i * 0.035));
          const f = fall(i + 9);
          return (
            <text key={i} x={lay.b[i]} y={1150 + (1 - rise) * 140 + f * 1100} fontSize={lay.s2} fill={C.lavender} opacity={rise} fontWeight={400}>
              {ch}
            </text>
          );
        })}
      </g>
      <text x={540} y={1300} textAnchor="middle" fontFamily={F.serif} fontStyle="italic" fontSize={64} fill={C.cream} opacity={pr(L, 0.85, 1.15) * (1 - pr(L, 1.9, 2.1))}>
        We compose experiences.
      </text>
      <text x={540} y={1760} textAnchor="middle" fontFamily={F.mono} fontSize={26} letterSpacing={4} fill={C.cream} opacity={0.75 * pr(L, 1.2, 1.5) * (1 - pr(L, 1.9, 2.05))}>
        PURPLEHATEVENTS.IN
      </text>
      {/* the full stop — the dot from frame one */}
      {L > 0.9 && <circle cx={L < 2.2 ? per.x : dx} cy={L < 2.2 ? per.y : dy} r={(L < 1.2 ? outBack(pr(L, 0.9, 1.2), 3) : 1) * (L < 2.2 ? lay.s2 * 0.09 : dr)} fill={L < 2.4 ? C.lavender : dotCol} />}
    </svg>
  );
};
