import React, { useMemo } from "react";
import { glyphPoints } from "./glyph";
import { C, H, W, cl, kick, mix, outBack, pr, rng } from "./theme";

const STEP = 62;
const S = 54; // cabinet face
const DEPTH = 46;
const OX = 0.62; // oblique extrusion direction (up-right)
const OY = -0.48;

/** T–7 · production: LED cabinets rise out of the floor as voxels and light up together as one screen. */
export const S7: React.FC<{ t: number }> = ({ t }) => {
  const cells = useMemo(() => {
    const pts = glyphPoints("7", STEP, { inset: 14, offset: [8, 0] });
    const r = rng(77);
    // draw order: bottom rows first, left to right, so nearer faces overlap correctly
    return pts
      .map((p) => ({ ...p, d: r() }))
      .sort((a, b) => (b.row - a.row) * 1000 + (a.col - b.col));
  }, []);
  const minRow = Math.min(...cells.map((c) => c.row));
  const maxRow = Math.max(...cells.map((c) => c.row));
  const power = pr(t, 0.62, 0.95); // the scan that powers the screen on, top to bottom
  const flash = kick(t, 1.405, 10) + kick(t, 1.64, 14) * 0.6;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id="s7floor" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={C.ink} />
          <stop offset="1" stopColor="#0d0920" />
        </linearGradient>
      </defs>
      <rect width={W} height={H} fill="url(#s7floor)" />
      {/* floor grid in perspective under the screen */}
      <g stroke={C.purple} strokeOpacity={0.35 * pr(t, 0, 0.3)} strokeWidth={1.5}>
        {Array.from({ length: 13 }, (_, i) => {
          const y = 1430 + i * i * 6;
          return <line key={`h${i}`} x1={0} y1={y} x2={W} y2={y} />;
        })}
        {Array.from({ length: 21 }, (_, i) => {
          const x = -540 + i * 108;
          return <line key={`v${i}`} x1={540 + (x - 540) * 0.25} y1={1430} x2={x} y2={H} />;
        })}
      </g>
      {cells.map((c, i) => {
        const delay = (c.row - minRow) * 0.022 + (c.col % 3) * 0.012 + c.d * 0.05;
        const up = outBack(pr(t, 0.05 + delay, 0.38 + delay), 1.9);
        if (up <= 0.001) return null;
        const x = c.x - S / 2;
        const y = c.y - S / 2 + (1 - cl(up)) * 140;
        const d = DEPTH * cl(up);
        const dx = d * OX;
        const dy = d * OY;
        // LED content: one image across the whole numeral — a diagonal light band sweeping, then a white test flash
        const rowF = (c.row - minRow) / Math.max(1, maxRow - minRow);
        const lit = cl((power * 1.25 - rowF) * 6);
        const band = 0.5 + 0.5 * Math.sin((c.x + c.y) * 0.012 - t * 9);
        const face = mix("#241a4d", mix(C.purple, C.lavender, band * 0.85), lit);
        const hot = cl(flash);
        return (
          <g key={i} opacity={cl(up * 3)}>
            {/* top face */}
            <polygon points={`${x},${y} ${x + dx},${y + dy} ${x + S + dx},${y + dy} ${x + S},${y}`} fill={mix("#3b2d7a", C.lavender, hot * 0.6)} />
            {/* side face */}
            <polygon points={`${x + S},${y} ${x + S + dx},${y + dy} ${x + S + dx},${y + S + dy} ${x + S},${y + S}`} fill={mix("#150f30", C.purple, hot * 0.4)} />
            {/* front face: the LED module */}
            <rect x={x} y={y} width={S} height={S} fill={mix(face, "#ffffff", hot * 0.85)} />
            {/* 3×3 pixel grid lines on the module */}
            <path
              d={`M${x + S / 3} ${y}V${y + S}M${x + (2 * S) / 3} ${y}V${y + S}M${x} ${y + S / 3}H${x + S}M${x} ${y + (2 * S) / 3}H${x + S}`}
              stroke="#0d0920"
              strokeOpacity={0.35}
              strokeWidth={2}
            />
            {/* the power-on scanline */}
            {lit > 0.01 && lit < 0.99 && <rect x={x} y={y} width={S} height={S} fill={C.white} opacity={(1 - lit) * 0.9} />}
          </g>
        );
      })}
      {/* bloom over the screen when it flashes */}
      <rect width={W} height={H} fill={C.lavender} opacity={cl(flash) * 0.18} style={{ mixBlendMode: "screen" }} />
      {/* the hard cut to the next bar is a full white frame */}
      <rect width={W} height={H} fill={C.white} opacity={pr(t, 1.8, 1.875)} />
    </svg>
  );
};
