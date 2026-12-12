export type P = { x: number; y: number };

/** A polyline with arc-length parameterisation: point/tangent at distance s, and the SVG path up to s. */
export class Poly {
  readonly pts: P[];
  readonly cum: number[];
  readonly len: number;
  constructor(pts: P[]) {
    this.pts = pts;
    this.cum = [0];
    for (let i = 1; i < pts.length; i++) this.cum.push(this.cum[i - 1] + Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y));
    this.len = this.cum[this.cum.length - 1];
  }
  private seg(s: number) {
    const d = Math.max(0, Math.min(this.len, s));
    let lo = 0;
    let hi = this.cum.length - 1;
    while (hi - lo > 1) {
      const m = (lo + hi) >> 1;
      if (this.cum[m] <= d) lo = m;
      else hi = m;
    }
    const span = this.cum[hi] - this.cum[lo] || 1;
    return { i: lo, f: (d - this.cum[lo]) / span };
  }
  at(s: number): P {
    const { i, f } = this.seg(s);
    const a = this.pts[i];
    const b = this.pts[Math.min(i + 1, this.pts.length - 1)];
    return { x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f };
  }
  tangent(s: number): P {
    const { i } = this.seg(s);
    const a = this.pts[i];
    const b = this.pts[Math.min(i + 1, this.pts.length - 1)];
    const l = Math.hypot(b.x - a.x, b.y - a.y) || 1;
    return { x: (b.x - a.x) / l, y: (b.y - a.y) / l };
  }
  /** SVG path data from s0 to s1 */
  d(s0 = 0, s1 = this.len) {
    if (s1 <= s0) return "";
    const a = this.seg(s0);
    const b = this.seg(s1);
    const p0 = this.at(s0);
    let out = `M${p0.x.toFixed(1)} ${p0.y.toFixed(1)}`;
    for (let i = a.i + 1; i <= b.i; i++) out += `L${this.pts[i].x.toFixed(1)} ${this.pts[i].y.toFixed(1)}`;
    const p1 = this.at(s1);
    out += `L${p1.x.toFixed(1)} ${p1.y.toFixed(1)}`;
    return out;
  }
}

export const ellipseArc = (cx: number, cy: number, rx: number, ry: number, a0: number, a1: number, n = 120): P[] =>
  Array.from({ length: n + 1 }, (_, i) => {
    const a = a0 + ((a1 - a0) * i) / n;
    return { x: cx + rx * Math.cos(a), y: cy + ry * Math.sin(a) };
  });

export const quad = (p0: P, c: P, p1: P, n = 60): P[] =>
  Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    const u = 1 - t;
    return { x: u * u * p0.x + 2 * u * t * c.x + t * t * p1.x, y: u * u * p0.y + 2 * u * t * c.y + t * t * p1.y };
  });

export const line = (a: P, b: P, n = 40): P[] =>
  Array.from({ length: n + 1 }, (_, i) => ({ x: a.x + ((b.x - a.x) * i) / n, y: a.y + ((b.y - a.y) * i) / n }));

/** join point lists without duplicating the shared end point */
export const chain = (...parts: P[][]) => parts.reduce<P[]>((acc, p, i) => acc.concat(i === 0 ? p : p.slice(1)), []);
