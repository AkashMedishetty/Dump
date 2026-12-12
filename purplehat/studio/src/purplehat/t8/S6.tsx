import React, { useMemo } from "react";
import { F } from "./fonts";
import { glyphBounds } from "./glyph";
import { Poly, chain, ellipseArc, quad } from "./geom";
import { C, H, W, inExpo, inOutCubic, kick, lerp, outBack, pr, rng } from "./theme";

/** The 6: a tail sweeping from top-right down the left, into a full bowl. */
export function sixPath() {
  const b = glyphBounds("6");
  const w = b.x1 - b.x0;
  const h = b.y1 - b.y0;
  const cx = (b.x0 + b.x1) / 2;
  const rx = w * 0.43;
  const ry = h * 0.3;
  const cy = b.y1 - ry - 34;
  const left = { x: cx - rx, y: cy };
  const top = { x: b.x0 + w * 0.8, y: b.y0 + 40 };
  const pts = chain(
    quad(top, { x: b.x0 + w * 0.06, y: b.y0 + h * 0.02 }, left, 90),
    ellipseArc(cx, cy, rx, ry, Math.PI, Math.PI - 2 * Math.PI - 0.25, 260),
  );
  return { poly: new Poly(pts), bowl: { cx, cy, rx, ry }, bounds: b };
}

/** A QR-like matrix (seeded) with three finder squares. */
export const qrModules = (() => {
  const r = rng(42);
  const n = 21;
  const g: boolean[][] = Array.from({ length: n }, () => Array.from({ length: n }, () => r() > 0.52));
  const finder = (ox: number, oy: number) => {
    for (let y = 0; y < 7; y++)
      for (let x = 0; x < 7; x++) g[oy + y][ox + x] = x === 0 || y === 0 || x === 6 || y === 6 || (x >= 2 && x <= 4 && y >= 2 && y <= 4);
    for (let i = 0; i < 8; i++) {
      if (oy + 7 < n && ox + i < n) g[oy + 7][ox + i] = false;
      if (ox + 7 < n && oy + i < n) g[oy + i][ox + 7] = false;
    }
  };
  finder(0, 0);
  finder(14, 0);
  finder(0, 14);
  return g;
})();

export const BADGE = { w: 300, h: 420 };
/** the QR's centre inside the badge (badge-local, origin at the clip) */
export const QR_LOCAL = { x: 0, y: 290, size: 168 };

export const Badge: React.FC<{ t: number }> = ({ t }) => {
  const { w, h } = BADGE;
  const cell = QR_LOCAL.size / 21;
  const blink = 0.5 + 0.5 * Math.sin(t * 22);
  return (
    <g>
      {/* clip */}
      <rect x={-22} y={-8} width={44} height={46} rx={8} fill="#b9b6c2" stroke="#8e8b98" strokeWidth={2} />
      <rect x={-10} y={-34} width={20} height={34} rx={6} fill="none" stroke="#9c99a6" strokeWidth={6} />
      {/* card */}
      <rect x={-w / 2} y={34} width={w} height={h} rx={22} fill={C.cream} />
      <rect x={-w / 2} y={34} width={w} height={h} rx={22} fill="none" stroke={C.ink} strokeOpacity={0.12} strokeWidth={2} />
      <path d={`M${-w / 2} ${56}a22 22 0 0 1 22 -22h${w - 44}a22 22 0 0 1 22 22v${74}h${-w}z`} fill={C.purple} />
      <rect x={-w / 2 + 40} y={60} width={26} height={8} rx={4} fill={C.cream} opacity={0.5} />
      <text x={0} y={112} textAnchor="middle" fontFamily={F.mono} fontWeight={700} fontSize={30} fill={C.cream} letterSpacing={4}>
        DELEGATE
      </text>
      <text x={0} y={168} textAnchor="middle" fontFamily={F.num} fontWeight={800} fontSize={34} fill={C.ink}>
        DOORS 08:00
      </text>
      <text x={0} y={198} textAnchor="middle" fontFamily={F.mono} fontSize={17} fill={C.ink} opacity={0.6}>
        HALL A · ROW 5 · SEAT 8
      </text>
      <g transform={`translate(${QR_LOCAL.x - QR_LOCAL.size / 2} ${QR_LOCAL.y - QR_LOCAL.size / 2})`}>
        {qrModules.map((row, y) =>
          row.map((on, x) => (on ? <rect key={`${x}-${y}`} x={x * cell} y={y * cell} width={cell + 0.4} height={cell + 0.4} fill={C.ink} /> : null)),
        )}
      </g>
      {/* scan beam over the QR while it's being read */}
      {t > 1.15 && t < 1.55 && (
        <rect
          x={-QR_LOCAL.size / 2 - 10}
          y={QR_LOCAL.y - QR_LOCAL.size / 2 + QR_LOCAL.size * pr(t, 1.15, 1.5)}
          width={QR_LOCAL.size + 20}
          height={5}
          fill={C.purple}
          opacity={0.6 + 0.4 * blink}
        />
      )}
    </g>
  );
};

/** T–6 · conferences: a lanyard snakes into a 6, a badge drops on its clip and swings to rest in the bowl. */
export const S6: React.FC<{ t: number }> = ({ t }) => {
  const { poly, bowl } = useMemo(sixPath, []);
  const draw = inOutCubic(pr(t, 0.02, 0.78));
  const s = draw * poly.len;
  const head = poly.at(s);
  // badge: hangs from the inside top of the bowl
  const clip = { x: bowl.cx, y: bowl.cy - bowl.ry + 22 };
  const drop = outBack(pr(t, 0.5, 0.92), 1.4);
  const bx = clip.x;
  const by = lerp(-560, clip.y, drop);
  const swing = t > 0.92 ? 16 * Math.exp(-(t - 0.92) * 2.6) * Math.cos((t - 0.92) * 9.5) : lerp(-24, 16, pr(t, 0.6, 0.92));
  // zoom into the QR for the cut to the seat map
  const z = inExpo(pr(t, 1.6, 1.875));
  const qrWorld = { x: bx, y: by + QR_LOCAL.y };
  const scale = lerp(1, 15, z);
  const scroll = -t * 180;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <path id="lan6" d={poly.d(0, poly.len)} />
        <mask id="lan6mask">
          <path d={poly.d(0, s)} stroke="#fff" strokeWidth={78} fill="none" strokeLinecap="butt" strokeLinejoin="round" />
        </mask>
      </defs>
      <rect width={W} height={H} fill={C.lavender} />
      <g transform={`translate(${qrWorld.x} ${qrWorld.y}) scale(${scale}) translate(${-qrWorld.x} ${-qrWorld.y})`}>
        {/* soft shadow under the lanyard */}
        <path d={poly.d(0, s)} fill="none" stroke={C.deep} strokeOpacity={0.18} strokeWidth={72} strokeLinejoin="round" transform="translate(10 16)" />
        {/* the strap: deep edge, purple face, printed repeating text */}
        <path d={poly.d(0, s)} fill="none" stroke={C.deep} strokeWidth={76} strokeLinejoin="round" />
        <path d={poly.d(0, s)} fill="none" stroke={C.purple} strokeWidth={62} strokeLinejoin="round" />
        <g mask="url(#lan6mask)">
          <text fontFamily={F.mono} fontWeight={700} fontSize={26} fill={C.cream} letterSpacing={3} dy={9}>
            <textPath href="#lan6" startOffset={scroll}>
              {"PURPLEHAT • DELEGATE • DOORS 08:00 • ".repeat(14)}
            </textPath>
          </text>
        </g>
        {/* the leading end, stitched */}
        {draw > 0 && draw < 1 && <circle cx={head.x} cy={head.y} r={34} fill={C.deep} />}
        {/* the badge */}
        {drop > 0 && (
          <g transform={`translate(${bx} ${by}) rotate(${swing})`}>
            <Badge t={t} />
          </g>
        )}
      </g>
      {/* QR modules fill the frame → the seat map: fade to cream at the very end */}
      <rect width={W} height={H} fill={C.cream} opacity={pr(t, 1.82, 1.875)} />
      {kick(t, 1.405, 12) > 0.01 && <rect width={W} height={H} fill={C.white} opacity={kick(t, 1.405, 12) * 0.25} />}
    </svg>
  );
};
