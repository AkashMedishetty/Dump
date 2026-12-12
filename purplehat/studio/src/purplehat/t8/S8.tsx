import React, { useMemo } from "react";
import { F } from "./fonts";
import { NUM, glyphBounds } from "./glyph";
import { Poly, chain, ellipseArc } from "./geom";
import { C, H, W, cl, inOutCubic, kick, lerp, outBack, outCubic, pr, spring } from "./theme";

/** The 8 path: two stacked ellipses touching at the waist, traced from the waist (upper loop first). */
export function eightPath() {
  const b = glyphBounds("8");
  const w = b.x1 - b.x0;
  const h = b.y1 - b.y0;
  const cx = (b.x0 + b.x1) / 2;
  const waist = b.y0 + h * 0.47;
  const up = { rx: w * 0.36, ry: (waist - b.y0) / 2 - 18 };
  const lo = { rx: w * 0.42, ry: (b.y1 - waist) / 2 - 22 };
  const cyU = waist - up.ry;
  const cyL = waist + lo.ry;
  const pts = chain(
    ellipseArc(cx, cyU, up.rx, up.ry, Math.PI / 2, Math.PI / 2 - 2 * Math.PI, 220),
    ellipseArc(cx, cyL, lo.rx, lo.ry, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI, 240),
  );
  return { poly: new Poly(pts), start: { x: cx, y: waist }, bounds: b };
}

/** Where the dot rests at frame 0 (and where the loop lands). */
export const dotHome = () => eightPath().start;

/** T–8 · design & branding: the dot draws the 8 on a construction grid, then it snaps into the heavy numeral. */
export const S8: React.FC<{ t: number }> = ({ t }) => {
  const { poly, start, bounds } = useMemo(eightPath, []);
  const trace = inOutCubic(pr(t, 0.12, 0.88));
  const s = trace * poly.len;
  const dot = trace <= 0 ? start : trace >= 1 ? start : poly.at(s);
  const snap = spring(t - 0.86, 2.4, 0.38);
  const lineFade = 1 - pr(t, 0.88, 1.02);
  const grid = 0.3 * pr(t, 0, 0.25);
  const bw = bounds.x1 - bounds.x0;
  const bh = bounds.y1 - bounds.y0;
  const box = outCubic(pr(t, 0.98, 1.3));
  const breathe = 1 + 0.008 * Math.sin(t * 6) * pr(t, 1.1, 1.3);
  // anchor squares (with bezier handles) pop as the dot passes them
  const anchors = [0.0, 0.125, 0.25, 0.375, 0.5, 0.6, 0.72, 0.85].map((f) => {
    const p = poly.at(f * poly.len);
    const tg = poly.tangent(f * poly.len);
    return { p, tg, on: outBack(pr(trace, f, f + 0.06), 2.6) };
  });
  const dotR = 30 * (1 + 0.5 * kick(t, 0.88, 12)) * (1 - pr(t, 0.9, 1.0) * 0.999);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      {/* construction grid + crosshair guides through the dot */}
      <g opacity={grid} stroke={C.purple} strokeWidth={1}>
        {Array.from({ length: 19 }, (_, i) => (
          <line key={`v${i}`} x1={i * 60} y1={0} x2={i * 60} y2={H} />
        ))}
        {Array.from({ length: 33 }, (_, i) => (
          <line key={`h${i}`} x1={0} y1={i * 60} x2={W} y2={i * 60} />
        ))}
      </g>
      <g opacity={lineFade * 0.7} stroke={C.purple} strokeWidth={1.5} strokeDasharray="6 8">
        <line x1={0} y1={dot.y} x2={W} y2={dot.y} />
        <line x1={dot.x} y1={0} x2={dot.x} y2={H} />
      </g>
      {/* the traced stroke */}
      <path d={poly.d(0, s)} fill="none" stroke={C.ink} strokeWidth={26} strokeLinecap="round" strokeLinejoin="round" opacity={lineFade} />
      {anchors.map((a, i) =>
        a.on > 0.01 ? (
          <g key={i} opacity={lineFade} transform={`translate(${a.p.x} ${a.p.y}) scale(${a.on})`}>
            <line x1={-a.tg.x * 70} y1={-a.tg.y * 70} x2={a.tg.x * 70} y2={a.tg.y * 70} stroke={C.purple} strokeWidth={2} />
            <circle cx={-a.tg.x * 70} cy={-a.tg.y * 70} r={6} fill={C.cream} stroke={C.purple} strokeWidth={2} />
            <circle cx={a.tg.x * 70} cy={a.tg.y * 70} r={6} fill={C.cream} stroke={C.purple} strokeWidth={2} />
            <rect x={-9} y={-9} width={18} height={18} fill={C.cream} stroke={C.purple} strokeWidth={2.5} />
          </g>
        ) : null,
      )}
      {/* the snap: the heavy numeral */}
      {t > 0.84 && (
        <g transform={`translate(${NUM.cx} ${NUM.cy}) scale(${lerp(0.9, 1, cl(snap, 0, 1.2)) * breathe}) translate(${-NUM.cx} ${-NUM.cy})`}>
          <text
            x={NUM.cx}
            y={NUM.cy}
            textAnchor="middle"
            dominantBaseline="central"
            fontFamily={F.num}
            fontWeight={900}
            fontSize={NUM.size}
            fill={C.purple}
            opacity={cl(snap * 1.6)}
          >
            8
          </text>
        </g>
      )}
      {/* bounding box with handles + dimensions */}
      {box > 0 && (
        <g opacity={box}>
          <rect
            x={bounds.x0 - 24}
            y={bounds.y0 - 24}
            width={(bw + 48) * box}
            height={bh + 48}
            fill="none"
            stroke={C.purple}
            strokeWidth={2}
          />
          {[
            [0, 0],
            [0.5, 0],
            [1, 0],
            [0, 0.5],
            [1, 0.5],
            [0, 1],
            [0.5, 1],
            [1, 1],
          ].map(([fx, fy], i) => (
            <rect
              key={i}
              x={bounds.x0 - 24 + (bw + 48) * fx * box - 8}
              y={bounds.y0 - 24 + (bh + 48) * fy - 8}
              width={16}
              height={16}
              fill={C.cream}
              stroke={C.purple}
              strokeWidth={2.5}
            />
          ))}
          <text x={bounds.x0 - 24} y={bounds.y0 - 44} fontFamily={F.mono} fontSize={22} fill={C.purple}>
            {`W ${Math.round(bw * box)}  H ${Math.round(bh)}  · UNBOUNDED 900`}
          </text>
        </g>
      )}
      {/* the dot */}
      {dotR > 0.5 && <circle cx={dot.x} cy={dot.y} r={dotR} fill={C.purple} />}
    </svg>
  );
};
