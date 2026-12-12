import React, { useMemo } from "react";
import { glyphBounds } from "./glyph";
import { Poly, chain, ellipseArc, line, quad } from "./geom";
import { C, H, W, inOutCubic, mix, pr, rng } from "./theme";

function twoPath() {
  const b = glyphBounds("2");
  const w = b.x1 - b.x0;
  const h = b.y1 - b.y0;
  const cx = (b.x0 + b.x1) / 2;
  const rx = w * 0.4;
  const ry = h * 0.27;
  const cy = b.y0 + ry + 40;
  const arc = ellipseArc(cx, cy, rx, ry, Math.PI * 1.02, Math.PI * 2.18, 160);
  const end = arc[arc.length - 1];
  const foot = { x: b.x0 + 50, y: b.y1 - 46 };
  const pts = chain(arc, quad(end, { x: cx + w * 0.02, y: b.y0 + h * 0.66 }, foot, 80), line(foot, { x: b.x1 - 30, y: b.y1 - 46 }, 50));
  return new Poly(pts);
}

const RIB = 34; // half width

/** T–2 · corporate & awards: a satin ribbon twists along the 2, then confetti rains. */
export const S2: React.FC<{ t: number }> = ({ t }) => {
  const poly = useMemo(twoPath, []);
  const conf = useMemo(() => {
    const r = rng(22);
    const cols = [C.cream, C.cream, C.lavender, C.ink, "#F0C75E", C.white];
    return Array.from({ length: 260 }, () => {
      const a = -Math.PI / 2 + (r() - 0.5) * 2.6;
      const sp = 900 + r() * 1700;
      return {
        x0: 540 + (r() - 0.5) * 300,
        y0: 900 + (r() - 0.5) * 200,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp,
        w: 10 + r() * 12,
        h: 16 + r() * 16,
        rot: r() * 360,
        spin: (r() - 0.5) * 1400,
        flip: 6 + r() * 14,
        col: cols[Math.floor(r() * cols.length)],
        delay: r() * 0.08,
      };
    });
  }, []);
  const draw = inOutCubic(pr(t, 0.02, 0.86));
  const sMax = draw * poly.len;
  const quads: { d: string; fill: string }[] = [];
  const stepS = 7;
  for (let s = 0; s < sMax - stepS; s += stepS) {
    const a = poly.at(s);
    const b = poly.at(s + stepS);
    const ta = poly.tangent(s);
    const tb = poly.tangent(s + stepS);
    // twist rolls along the ribbon; it relaxes flat once the stroke is complete
    const settle = pr(t, 0.9, 1.4);
    const pa = (s * 0.011 - t * 5) * (1 - settle);
    const pb = ((s + stepS) * 0.011 - t * 5) * (1 - settle);
    const wa = RIB * Math.cos(pa);
    const wb = RIB * Math.cos(pb);
    const front = Math.cos(pa) + Math.cos(pb) > 0;
    const shade = Math.abs(Math.cos(pa));
    const na = { x: -ta.y, y: ta.x };
    const nb = { x: -tb.y, y: tb.x };
    quads.push({
      d: `M${a.x + na.x * wa} ${a.y + na.y * wa}L${b.x + nb.x * wb} ${b.y + nb.y * wb}L${b.x - nb.x * wb} ${b.y - nb.y * wb}L${a.x - na.x * wa} ${a.y - na.y * wa}Z`,
      fill: front ? mix(C.lavender, C.cream, 0.4 + 0.6 * shade) : mix(C.deep, C.lavender, 0.25 + 0.5 * shade),
    });
  }
  const burstT = 0.92;
  const wipe = pr(t, 1.66, 1.875);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <rect width={W} height={H} fill={C.purple} />
      {/* soft light behind the numeral */}
      <defs>
        <radialGradient id="s2glow" cx="50%" cy="46%" r="55%">
          <stop offset="0" stopColor="#7b64ff" />
          <stop offset="1" stopColor={C.purple} />
        </radialGradient>
      </defs>
      <rect width={W} height={H} fill="url(#s2glow)" />
      {/* ribbon shadow then ribbon */}
      <g transform="translate(12 20)" opacity={0.25}>
        {quads.map((q, i) => (
          <path key={i} d={q.d} fill={C.deep} />
        ))}
      </g>
      {quads.map((q, i) => (
        <path key={i} d={q.d} fill={q.fill} stroke={q.fill} strokeWidth={1} />
      ))}
      {/* confetti */}
      {conf.map((c, i) => {
        const tau = t - burstT - c.delay;
        if (tau <= 0) return null;
        const k = 2.6;
        const g = 1500;
        const e = (1 - Math.exp(-k * tau)) / k;
        const x = c.x0 + c.vx * e + Math.sin(tau * 5 + i) * 30 * tau;
        const y = c.y0 + (c.vy - g / k) * e + (g / k) * tau;
        const sx = Math.cos(tau * c.flip);
        return (
          <rect
            key={i}
            x={-c.w / 2}
            y={-c.h / 2}
            width={c.w}
            height={c.h}
            fill={c.col}
            transform={`translate(${x} ${y}) rotate(${c.rot + c.spin * tau}) scale(${sx} 1)`}
          />
        );
      })}
      {/* the cut: cream floods in from where the dot will fall */}
      {wipe > 0 && <circle cx={540} cy={240} r={2400 * wipe * wipe} fill={C.cream} />}
    </svg>
  );
};
