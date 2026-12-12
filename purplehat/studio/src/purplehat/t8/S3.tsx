import React, { useMemo } from "react";
import { glyphPoints, NUM } from "./glyph";
import { C, H, W, cl, kick, lerp, outCubic, pr, rng } from "./theme";

const STEP = 40;

/** one pictogram person: head, shoulders, arms (down / up / phone) */
const Person: React.FC<{ x: number; y: number; s: number; arms: number; phone: boolean; flash: number; ink: string }> = ({ x, y, s, arms, phone, flash, ink }) => {
  const armUp = arms; // 0 down → 1 raised
  const ax = 15;
  const handY = lerp(10, -34, armUp);
  const handX = lerp(19, 22, armUp);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={26} rx={14} ry={3.5} fill={C.ink} opacity={0.12} />
      <path d={`M${-ax} ${-2}L${-handX} ${handY}`} stroke={ink} strokeWidth={6.5} strokeLinecap="round" />
      <path d={`M${ax} ${-2}L${handX} ${handY}`} stroke={ink} strokeWidth={6.5} strokeLinecap="round" />
      <rect x={-14} y={-8} width={28} height={33} rx={11} fill={ink} />
      <circle cx={0} cy={-19} r={9.5} fill={ink} />
      {phone && armUp > 0.5 && (
        <>
          <rect x={handX - 4} y={handY - 14} width={9} height={14} rx={2} fill={C.ink} />
          {flash > 0.02 && <circle cx={handX} cy={handY - 8} r={6 + 26 * flash} fill={C.white} opacity={flash} />}
        </>
      )}
    </g>
  );
};

/** T–3 · brand activations: a riso-print crowd runs in, packs into a 3, cheers on the beat, phones flash. */
export const S3: React.FC<{ t: number }> = ({ t }) => {
  const crowd = useMemo(() => {
    const pts = glyphPoints("3", STEP, { jitter: 7, seed: 3, inset: 8 });
    const r = rng(33);
    return pts.map((p) => {
      const fromLeft = p.x < NUM.cx ? r() < 0.8 : r() < 0.2;
      return {
        ...p,
        x0: fromLeft ? -60 - r() * 300 : W + 60 + r() * 300,
        delay: r() * 0.28,
        s: 0.92 + r() * 0.2,
        phone: r() < 0.22,
        ink: r() < 0.72 ? C.purple : C.ink,
        jump: r() * 0.08,
        ph: r() * Math.PI * 2,
      };
    });
  }, []);
  const cheer1 = kick(t, 1.17, 5);
  const cheer2 = kick(t, 1.41, 5);
  const wipe = pr(t, 1.66, 1.875);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <pattern id="halftone" width={9} height={9} patternUnits="userSpaceOnUse" patternTransform="rotate(22)">
          <circle cx={4.5} cy={4.5} r={1.6} fill={C.purple} />
        </pattern>
        <filter id="riso">
          <feTurbulence type="fractalNoise" baseFrequency={0.9} numOctaves={2} seed={3} />
          <feColorMatrix values="0 0 0 0 0.15  0 0 0 0 0.1  0 0 0 0 0.3  0 0 0 0.06 0" />
          <feComposite in2="SourceGraphic" operator="in" />
        </filter>
      </defs>
      <rect width={W} height={H} fill={C.paper} />
      <rect width={W} height={H} fill="url(#halftone)" opacity={0.08} />
      {/* misregistered second ink: the whole crowd offset by a few pixels in lavender, multiplied */}
      {[
        { dx: 5, dy: 3, op: 0.55, lav: true },
        { dx: 0, dy: 0, op: 1, lav: false },
      ].map((layer, li) => (
        <g key={li} transform={`translate(${layer.dx} ${layer.dy})`} opacity={layer.op} style={{ mixBlendMode: "multiply" }}>
          {crowd.map((p, i) => {
            const run = outCubic(pr(t, 0.02 + p.delay, 0.62 + p.delay));
            const x = lerp(p.x0, p.x, run);
            const moving = run < 0.98;
            const bob = moving ? -Math.abs(Math.sin(t * 22 + p.ph)) * 10 : 0;
            const jump = -(cheer1 + cheer2) * 26 * (0.6 + p.jump * 5);
            const arms = cl(pr(t, 1.1 + p.jump, 1.2 + p.jump) * 1.2) * (1 - pr(t, 1.75, 1.87) * 0.5);
            const flash = p.phone ? kick(t, 1.41 + p.jump * 2, 9) : 0;
            return (
              <Person key={i} x={x} y={p.y + bob + jump} s={p.s} arms={arms} phone={p.phone} flash={layer.lav ? 0 : flash} ink={layer.lav ? C.lavender : p.ink} />
            );
          })}
        </g>
      ))}
      <rect width={W} height={H} filter="url(#riso)" opacity={0.6} />
      {/* the cut: purple floods out from the middle of the 3 */}
      {wipe > 0 && <circle cx={NUM.cx} cy={NUM.cy} r={2400 * wipe * wipe} fill={C.purple} />}
    </svg>
  );
};
