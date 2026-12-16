// media.js — three "hands" that replay the same drawing score, each in its medium's own order.
//   ink-wash : pencil construction → washes bloom from where the brush touched → the nib, stroke by stroke
//   riso     : drum 1 (halftone colour) rolls across → drum 2 (line) rolls across, slightly off-register
//   pixel    : flat masses block in → the line, in drawing order → highlight clusters
// Every renderer draws in the unit square: the caller sets translate(x0, y0) + scale(S). p ∈ [0, 1] is the
// film position; p = 1 is the finished still. Flat colour only (no gradients, glows or blur).
import { rasterize } from './doodles.js';

const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
const outCubic = (x) => 1 - Math.pow(1 - x, 3);
const inOut = (x) => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const outBack = (x) => { const c = 1.6; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };

export const MEDIA = {
  'ink-wash': { label: 'Ink & wash', draw: inkWash },
  riso: { label: 'Risograph', draw: riso },
  pixel: { label: 'Pixel grid', draw: pixel },
};

// index + fraction at film-local fraction f of a stroke (follows the hand's recorded timing)
function headAt(s, f) {
  if (f >= 1) return [s.n - 1, 1];
  const tt = s.t0 + (s.t1 - s.t0) * f; let lo = 0, hi = s.n - 1;
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (s.T[m] <= tt) lo = m; else hi = m; }
  const fr = (tt - s.T[lo]) / Math.max(1e-6, s.T[hi] - s.T[lo]);
  return [lo, clamp(fr)];
}
// nib ribbon up to (index i, fraction fr), with a round head
function ribbon(g, s, i, fr, sc = 1) {
  const { X, Y, LX, LY, RX, RY, w } = s, j = Math.min(s.n - 1, i + 1);
  const hx = X[i] + (X[j] - X[i]) * fr, hy = Y[i] + (Y[j] - Y[i]) * fr, hw = (w[i] + (w[j] - w[i]) * fr) * sc;
  const lx = LX[i] + (LX[j] - LX[i]) * fr, ly = LY[i] + (LY[j] - LY[i]) * fr, rx = RX[i] + (RX[j] - RX[i]) * fr, ry = RY[i] + (RY[j] - RY[i]) * fr;
  g.beginPath();
  if (sc === 1) { g.moveTo(LX[0], LY[0]); for (let k = 1; k <= i; k++) g.lineTo(LX[k], LY[k]); g.lineTo(lx, ly); }
  else { for (let k = 0; k <= i; k++) { const px = X[k] + (LX[k] - X[k]) * sc, py = Y[k] + (LY[k] - Y[k]) * sc; k ? g.lineTo(px, py) : g.moveTo(px, py); } g.lineTo(hx + (lx - hx) * sc, hy + (ly - hy) * sc); }
  const a = Math.atan2(ly - hy, lx - hx);
  g.arc(hx, hy, Math.max(hw, 1e-4), a, a - Math.PI, true);
  if (sc === 1) { g.lineTo(rx, ry); for (let k = i; k >= 0; k--) g.lineTo(RX[k], RY[k]); }
  else { g.lineTo(hx + (rx - hx) * sc, hy + (ry - hy) * sc); for (let k = i; k >= 0; k--) g.lineTo(X[k] + (RX[k] - X[k]) * sc, Y[k] + (RY[k] - Y[k]) * sc); }
  const a0 = Math.atan2(LY[0] - Y[0], LX[0] - X[0]);
  g.arc(X[0], Y[0], Math.max(w[0] * sc, 1e-4), a0 + Math.PI, a0, true);
  g.closePath(); g.fill();
}
function washPath(g, s) { const P = s.wash; g.beginPath(); g.moveTo(P[0], P[1]); for (let k = 2; k < P.length; k += 2) g.lineTo(P[k], P[k + 1]); g.closePath(); }

// ---------------------------------------------------------------- ink & wash
function inkWash(g, d, p, C, S, o = {}) {
  const st = d.S, px = 1 / S;
  // 1. pencil construction: quick, light, the whole drawing in order
  const pp = clamp(p / 0.24), ghost = o.pencilGhost !== false;
  const pa = p < 0.62 ? 1 : ghost ? 1 - 0.55 * clamp((p - 0.62) / 0.3) : 1 - clamp((p - 0.62) / 0.3);
  if (pp > 0 && pa > 0.01) {
    g.strokeStyle = C.pencil; g.globalAlpha = C.pencilA * pa; g.lineWidth = Math.max(px * 1.2, 0.0042); g.lineCap = 'round'; g.lineJoin = 'round';
    let budget = pp * d.totalLen; g.beginPath();
    for (const s of st) {
      if (budget <= 0) break;
      const L = Math.min(budget, s.len); budget -= s.len;
      g.moveTo(s.PX[0], s.PY[0]); for (let k = 1; k < s.n && s.C[k] <= L; k++) g.lineTo(s.PX[k], s.PY[k]);
    }
    g.stroke(); g.globalAlpha = 1;
  }
  // 2. washes bloom out from where the brush touched (flat colour, clipped by a growing, ragged disc)
  const pw = clamp((p - 0.18) / 0.32), closed = st.filter(s => s.closed), K = closed.length;
  if (pw > 0 && K) {
    g.fillStyle = C.wash;
    closed.forEach((s, k) => {
      const f = clamp((pw - (k / K) * 0.45) / 0.55); if (f <= 0) return;
      if (f >= 1) { washPath(g, s); g.fill(); return; }
      const R = outCubic(f) * s.washR, cx = s.X[0], cy = s.Y[0], B = s.bloom;
      g.save(); g.beginPath();
      for (let m = 0; m <= B.length; m++) { const a = m / B.length * Math.PI * 2, rr = R * B[m % B.length]; m ? g.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr) : g.moveTo(cx + rr, cy); }
      g.clip(); washPath(g, s); g.fill(); g.restore();
    });
  }
  // 3. the nib, stroke by stroke, at the hand's own pace
  const pi = clamp((p - 0.44) / 0.56);
  if (pi > 0) {
    g.fillStyle = C.ink;
    for (const s of st) {
      if (pi <= s.a) break;
      const f = clamp((pi - s.a) / Math.max(1e-4, s.b - s.a)), [i, fr] = headAt(s, f);
      ribbon(g, s, i, fr);
    }
  }
}

// ---------------------------------------------------------------- risograph
const patCache = new Map();
function halftone(g, color, pitch) {
  const key = color + pitch; let c = patCache.get(key);
  if (!c) {
    const n = Math.max(3, Math.round(pitch)); c = document.createElement('canvas'); c.width = c.height = n * 2; const h = c.getContext('2d');
    h.fillStyle = color; const r = n * 0.36;
    for (const [x, y] of [[n * 0.5, n * 0.5], [n * 1.5, n * 1.5]]) { h.beginPath(); h.arc(x, y, r, 0, 7); h.fill(); }
    patCache.set(key, c); if (patCache.size > 40) patCache.delete(patCache.keys().next().value);
  }
  const pat = g.createPattern(c, 'repeat'); return pat;
}
function riso(g, d, p, C, S) {
  const st = d.S, px = 1 / S;
  const sw1 = inOut(clamp(p / 0.44)), sw2 = inOut(clamp((p - 0.48) / 0.44));
  const e1 = -0.04 + 1.08 * sw1, e2 = -0.04 + 1.08 * sw2;
  const mode = C.light ? 'multiply' : 'source-over';
  // drum 1: colour (halftone in the masses, solid along the line)
  if (sw1 > 0) {
    g.save(); g.beginPath(); g.rect(-0.2, -0.2, e1 + 0.2, 1.4); g.clip(); g.translate(-0.006, 0.005);
    g.globalCompositeOperation = mode;
    const pat = halftone(g, C.wash2, Math.max(4, S / 70)); pat.setTransform(new DOMMatrix().scale(px));
    g.fillStyle = pat;
    for (const s of st) if (s.closed) { washPath(g, s); g.fill(); }
    g.fillStyle = C.wash2; for (const s of st) ribbon(g, s, s.n - 1, 1, 2.1);
    g.restore();
  }
  // drum 2: the line, a hair off-register
  if (sw2 > 0) {
    g.save(); g.beginPath(); g.rect(-0.2, -0.2, e2 + 0.2, 1.4); g.clip(); g.translate(0.006, -0.004);
    g.globalCompositeOperation = mode; g.fillStyle = C.ink;
    for (const s of st) ribbon(g, s, s.n - 1, 1);
    g.restore();
  }
  // the roller's edge while a drum is passing
  const edge = sw1 > 0 && sw1 < 1 ? e1 : sw2 > 0 && sw2 < 1 ? e2 : null;
  if (edge !== null) { const bb = d.bb || [0, 0, 1, 1]; g.fillStyle = C.pencil; g.globalAlpha = 0.55; g.fillRect(edge, bb[1] - 0.04, Math.max(px * 1.5, 0.002), bb[3] - bb[1] + 0.08); g.globalAlpha = 1; }
}

// ---------------------------------------------------------------- pixel grid
function pixel(g, d, p, C, S, o = {}) {
  const P = rasterize(d, o.grid || 30), G = P.G, c = 1 / G, seam = 0.6 / S, cols = [C.wash, C.ink, C.hi];
  for (let n = 0; n < P.list.length; n++) {
    const k = P.list[n], a = P.at[k]; if (a > p) break;
    const q = clamp((p - a) / 0.05), sc = p >= 1 ? 1 : outBack(q);
    const gx = k % G, gy = (k / G) | 0, z = c * sc;
    g.fillStyle = cols[P.cell[k]];
    g.fillRect(gx * c + (c - z) / 2, gy * c + (c - z) / 2, z + seam, z + seam);
  }
}

// colours for a theme: ink line, pencil, wash, riso drum colour, pixel highlight
export function mediaColors(theme) {
  const [r, g, b] = theme.rgb('bg'), light = (0.299 * r + 0.587 * g + 0.114 * b) / 255 > 0.5;
  const phe = String(theme.name).startsWith('phe');
  let wash, wash2;
  if (phe) { wash = light ? theme.mix('primary', 'bg', 0.84) : theme.mix('ink', 'bg', 0.8); wash2 = light ? theme.mix('primary', 'bg', 0.62) : theme.mix('ink', 'bg', 0.62); }
  else { wash = theme.mix('accent', 'bg', light ? 0.55 : 0.45); wash2 = theme.mix('accent', 'bg', light ? 0.25 : 0.2); }
  return { light, ink: theme.colors.ink, pencil: theme.colors.muted, pencilA: light ? 0.5 : 0.55, wash, wash2, hi: theme.mix(wash, 'bg', 0.55), bg: theme.colors.bg };
}
