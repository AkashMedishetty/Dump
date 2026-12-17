/**
 * The PhE mark as cut lines: the master centre lines (src/phe/brand/phe-logo.js GEOMETRY, never retraced) sampled
 * along their length, so a knife can travel along each stroke and its two lips can fold away behind it. When every
 * lip is folded through 90° the opening is exactly the master stroke (width 24, round caps); the film then draws the
 * master Path2D itself, so the resolved mark is the master geometry, scaled uniformly.
 */
import { GEOMETRY } from "../../../phe/brand/phe-logo.js";

export type P2 = [number, number];
export interface Sample { p: P2; n: P2; s: number }
export interface StrokeLine { id: string; d: string; pts: Sample[]; len: number }

/** absolute M/L/A path (the master uses only these) -> polyline, ~step units apart */
function flatten(d: string, step: number): P2[] {
  const tok = d.match(/[MLA]|-?\d*\.?\d+(?:e-?\d+)?/g)!;
  const out: P2[] = [];
  let i = 0, cur: P2 = [0, 0], cmd = "M";
  const num = () => parseFloat(tok[i++]);
  while (i < tok.length) {
    if (/[MLA]/.test(tok[i])) cmd = tok[i++];
    if (cmd === "M") {
      cur = [num(), num()];
      out.push(cur);
      cmd = "L";
    } else if (cmd === "L") {
      const to: P2 = [num(), num()];
      const L = Math.hypot(to[0] - cur[0], to[1] - cur[1]), n = Math.max(1, Math.ceil(L / step));
      for (let k = 1; k <= n; k++) out.push([cur[0] + ((to[0] - cur[0]) * k) / n, cur[1] + ((to[1] - cur[1]) * k) / n]);
      cur = to;
    } else {
      const rx = num(), ry = num();
      num();
      const large = num(), sweep = num();
      const to: P2 = [num(), num()];
      // endpoint -> centre parameterisation (circles only: rx == ry in the master)
      const r = (rx + ry) / 2;
      const mx = (cur[0] + to[0]) / 2, my = (cur[1] + to[1]) / 2;
      const dx = to[0] - cur[0], dy = to[1] - cur[1], q = Math.hypot(dx, dy);
      const h = Math.sqrt(Math.max(0, r * r - (q / 2) ** 2));
      const sgn = large === sweep ? -1 : 1;
      const cx = mx + (sgn * h * -dy) / q, cy = my + (sgn * h * dx) / q;
      let a0 = Math.atan2(cur[1] - cy, cur[0] - cx), a1 = Math.atan2(to[1] - cy, to[0] - cx);
      let da = a1 - a0;
      if (sweep && da < 0) da += Math.PI * 2;
      if (!sweep && da > 0) da -= Math.PI * 2;
      const n = Math.max(2, Math.ceil((Math.abs(da) * r) / step));
      for (let k = 1; k <= n; k++) {
        const a = a0 + (da * k) / n;
        out.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
      }
      cur = to;
      void a1;
    }
  }
  return out;
}

let cache: StrokeLine[] | null = null;
export function strokeLines(): StrokeLine[] {
  if (cache) return cache;
  cache = GEOMETRY.strokes.map((st: { id: string; d: string }) => {
    const raw = flatten(st.d, 1.2);
    const pts: Sample[] = [];
    let s = 0;
    for (let i = 0; i < raw.length; i++) {
      if (i > 0) s += Math.hypot(raw[i][0] - raw[i - 1][0], raw[i][1] - raw[i - 1][1]);
      const a = raw[Math.max(0, i - 1)], b = raw[Math.min(raw.length - 1, i + 1)];
      const tx = b[0] - a[0], ty = b[1] - a[1], tl = Math.hypot(tx, ty) || 1;
      pts.push({ p: raw[i], n: [-ty / tl, tx / tl], s });
    }
    return { id: st.id, d: st.d, pts, len: s };
  });
  return cache;
}

export const MARK = {
  w: GEOMETRY.w as number, // 24
  rd: GEOMETRY.rd as number, // 12.75
  dots: GEOMETRY.dots as Array<{ id: "P" | "h" | "E"; x: number; y: number; r: number }>,
  width: GEOMETRY.width as number,
  height: GEOMETRY.height as number,
};
