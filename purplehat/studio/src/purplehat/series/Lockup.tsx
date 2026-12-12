import React from "react";

/** The PurpleHat lockup (v6 geometry: four petals, one lilac accent; "PurpleHat Events." in Avenir Next, the dot as
 *  the full stop; purplehatevents.in). Each film animates its own way INTO it; this draws the resting state plus a
 *  shared settle (p: 0 → 1). */
export const LK = { violet: "#5A2DE6", lilac: "#D4C7FF", paper: "#F4F1EC", ink: "#17112B" };
const AV = '"Avenir Next", Avenir, "Helvetica Neue", sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';
const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const backOut = (x: number, s = 2.2) => 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);

const tilePath = (x: number, y: number, s: number, r: number[]) => {
  const [tl, tr, br, bl] = r.map((v) => Math.max(0, Math.min(s, v)));
  return `M ${x + tl} ${y} L ${x + s - tr} ${y} A ${tr} ${tr} 0 0 1 ${x + s} ${y + tr} L ${x + s} ${y + s - br} A ${br} ${br} 0 0 1 ${x + s - br} ${y + s} L ${x + bl} ${y + s} A ${bl} ${bl} 0 0 1 ${x} ${y + s - bl} L ${x} ${y + tl} A ${tl} ${tl} 0 0 1 ${x + tl} ${y} Z`;
};
const TILES = [
  { sx: -1, sy: -1, outer: 0, inner: 2 },
  { sx: 1, sy: -1, outer: 1, inner: 3 },
  { sx: 1, sy: 1, outer: 2, inner: 0 },
  { sx: -1, sy: 1, outer: 3, inner: 1 },
];

export const Petals: React.FC<{ size: number; color: string; accent: string; spread?: number; rot?: number }> = ({ size, color, accent, spread = 1, rot = 45 }) => {
  const a = size * 0.36;
  const gap = size * 0.04 * spread;
  return (
    <svg width={size} height={size} viewBox={`${-size / 2} ${-size / 2} ${size} ${size}`} style={{ overflow: "visible" }}>
      <g transform={`rotate(${rot})`}>
        {TILES.map((tl, i) => {
          const r = [0, 0, 0, 0];
          r[tl.outer] = a;
          r[tl.inner] = a;
          return <path key={i} d={tilePath(tl.sx < 0 ? -a - gap / 2 : gap / 2, tl.sy < 0 ? -a - gap / 2 : gap / 2, a, r)} fill={i === 1 ? accent : color} />;
        })}
      </g>
    </svg>
  );
};

/** the lockup at rest, revealed by p (0–1): mark settles, the wordmark rises letter by letter, the dot lands, URL */
export const Lockup: React.FC<{ p: number; W: number; H: number; dark?: boolean; tagline?: string; markOnly?: boolean; mark?: React.ReactNode }> = ({ p, W, H, dark, tagline, markOnly, mark }) => {
  const portrait = H > W;
  const fs = portrait ? W * 0.105 : W * 0.06;
  const ink = dark ? LK.paper : LK.ink;
  const ev = dark ? LK.lilac : LK.violet;
  const word = "PurpleHat";
  const word2 = "Events";
  const m = backOut(pr(p, 0, 0.35));
  const dot = backOut(pr(p, 0.62, 0.8), 3);
  const url = expoOut(pr(p, 0.75, 1));
  const letter = (ch: string, i: number, base: number, weight: number, color: string) => {
    const a = expoOut(pr(p, base + i * 0.025, base + i * 0.025 + 0.25));
    return (
      <span key={i + ch + base} style={{ display: "inline-block", transform: `translateY(${(1 - a) * fs * 0.9}px)`, opacity: a, fontWeight: weight, color }}>
        {ch}
      </span>
    );
  };
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: fs * 0.5 }}>
      {mark ? (
        <div style={{ width: fs * 2.2, height: fs * 2.2, display: "flex", alignItems: "center", justifyContent: "center" }}>{mark}</div>
      ) : (
        <div style={{ transform: `scale(${Math.max(0, m)})` }}>
          <Petals size={fs * 2.2} color={dark ? LK.paper : LK.violet} accent={dark ? LK.lilac : LK.lilac} />
        </div>
      )}
      {!markOnly && (
        <div style={{ overflow: "hidden", fontFamily: AV, fontSize: fs, letterSpacing: -fs * 0.02, lineHeight: 1.15, display: "flex", alignItems: "baseline", paddingBottom: fs * 0.1 }}>
          {[...word].map((c, i) => letter(c, i, 0.3, 700, ink))}
          <span style={{ width: fs * 0.25 }} />
          {[...word2].map((c, i) => letter(c, i, 0.42, 400, ev))}
          <span style={{ display: "inline-block", width: fs * 0.17, height: fs * 0.17, borderRadius: fs, background: dark ? LK.lilac : LK.violet, marginLeft: fs * 0.05, transform: `scale(${Math.max(0, dot)})` }} />
        </div>
      )}
      {!markOnly && (
        <div style={{ fontFamily: MONO, fontSize: portrait ? 24 : 20, letterSpacing: 4, color: ink, opacity: url * 0.8, transform: `translateY(${(1 - url) * 12}px)`, textAlign: "center" }}>
          {tagline ? `${tagline} · ` : ""}PURPLEHATEVENTS.IN
        </div>
      )}
    </div>
  );
};
