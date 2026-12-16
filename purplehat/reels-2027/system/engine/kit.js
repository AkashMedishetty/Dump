// PhE reel kit: palette, type, shapes, logo, series chrome, end card. Pure functions of time (deterministic).
// Reuses the brand's own code: the PhE mark comes from brand/code/phe-logo.js (never retraced) and the motion curves
// from the hero film (brand/motion-hero/js/ease.js).
import * as L from '../../../brand/code/phe-logo.js';
import { clamp, lerp, seg, emph, decel, accel, inout, outq, bezier, bump, spring, wobble, hash, ss } from '../../../brand/motion-hero/js/ease.js';
export { L, clamp, lerp, seg, emph, decel, accel, inout, outq, bezier, bump, spring, wobble, hash, ss };

export const W = 1080, H = 1920, TAU = Math.PI * 2;
// Reels safe zone: no text in the top 220 px or bottom 420 px; 90 px side margins.
export const SAFE = { x0: 90, x1: 990, y0: 220, y1: 1500, w: 900, h: 1280 };
export const C = {
  violet: '#2A0D6E', blue: '#2563EB', warm: '#F4F1EB', ink: '#1A1033', white: '#FFFFFF',
  // flat tints (never gradients): used for secondary shapes and rules
  sand: '#E7E1D5', sand2: '#D9D2C4', sky: '#DCE6FB', blue2: '#1D4FCC', blue3: '#4A82F0', ink2: '#2A2145', ink3: '#3C3358', ink4: '#8C86A0',
};
// grounds: which colours the mark, type and dots take on each permitted background
export const GROUNDS = {
  warm: { bg: C.warm, fg: C.ink, stroke: C.violet, dot: C.blue, sub: '#6E6880', rule: C.sand2, shape: C.violet, soft: C.sand },
  white: { bg: C.white, fg: C.ink, stroke: C.violet, dot: C.blue, sub: '#6E6880', rule: '#E4E0EA', shape: C.violet, soft: '#F1EEF4' },
  blue: { bg: C.blue, fg: C.white, stroke: C.white, dot: C.violet, sub: '#C9D8FA', rule: '#4F82EE', shape: C.white, soft: C.blue2 },
  ink: { bg: C.ink, fg: C.warm, stroke: C.warm, dot: C.blue, sub: C.ink4, rule: C.ink2, shape: C.warm, soft: C.ink2 },
};

// ------------------------------------------------------------------ type
export const FONT = 'PhE DM Sans';
export async function loadFonts(base) {
  const f = new FontFace(FONT, `url(${base}brand/fonts/DMSans.ttf)`, { weight: '100 1000' });
  document.fonts.add(await f.load());
  await document.fonts.ready;
}
/** set font on ctx. size px, weight, ls = letter-spacing in em */
export function font(g, size, weight = 500, ls = 0) {
  g.font = `${weight} ${size}px "${FONT}"`;
  g.letterSpacing = `${(ls * size).toFixed(2)}px`;
}
export function measure(g, s, size, weight = 500, ls = 0) { font(g, size, weight, ls); return g.measureText(s).width - ls * size; }
/** plain text. align: left|center|right. y is the baseline. */
export function text(g, s, x, y, o = {}) {
  const { size = 40, weight = 500, ls = 0, color = C.ink, align = 'left', alpha = 1 } = o;
  if (alpha <= 0 || !s) return 0;
  font(g, size, weight, ls);
  const w = g.measureText(s).width - ls * size;
  const x0 = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
  g.save(); g.globalAlpha *= alpha; g.fillStyle = color; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText(s, x0, y); g.restore();
  return w;
}
/** caps label (UI / cue style): small, tracked */
export const label = (g, s, x, y, o = {}) => text(g, s.toUpperCase(), x, y, { size: 26, weight: 600, ls: 0.14, ...o });

/**
 * Line reveal: the line rises out of a mask under its own baseline (the house text move).
 * p = 0..1 in, q = 0..1 out (rises away). Returns width.
 */
export function rise(g, s, x, y, o = {}, p = 1, q = 0) {
  const { size = 40, align = 'left', mask = true } = o;
  if (p <= 0 || q >= 1) return 0;
  const e = decel(clamp(p)), f = accel(clamp(q));
  const dy = (1 - e) * size * 1.05 - f * size * 1.05;
  g.save();
  if (mask) { g.beginPath(); g.rect(-10, y - size * 1.05, W + 20, size * 1.32); g.clip(); }
  const w = text(g, s, x, y + dy, o);
  g.restore();
  return w;
}
/** per-character rise with stagger (st = seconds between chars, relative to p's 0..1 over dur) */
export function riseChars(g, s, x, y, o = {}, t = 0, t0 = 0, dur = 0.6, st = 0.03, q = 0) {
  const { size = 40, weight = 500, ls = 0, align = 'left' } = o;
  font(g, size, weight, ls);
  const total = g.measureText(s).width - ls * size;
  let x0 = align === 'center' ? x - total / 2 : align === 'right' ? x - total : x;
  for (let i = 0; i < s.length; i++) {
    const pre = g.measureText(s.slice(0, i)).width;
    const p = seg(t, t0 + i * st, t0 + i * st + dur);
    rise(g, s[i], x0 + pre, y, { ...o, align: 'left' }, p, q);
    font(g, size, weight, ls);
  }
  return total;
}
/** wrap words to a width; returns lines */
export function wrap(g, s, maxW, size, weight = 500, ls = 0) {
  font(g, size, weight, ls);
  const out = []; let line = '';
  for (const w of s.split(' ')) { const tryL = line ? line + ' ' + w : w; if (g.measureText(tryL).width > maxW && line) { out.push(line); line = w; } else line = tryL; }
  if (line) out.push(line);
  return out;
}

// ------------------------------------------------------------------ shapes (flat)
export function circle(g, x, y, r, col, a = 1) { if (r <= 0 || a <= 0) return; g.save(); g.globalAlpha *= a; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fillStyle = col; g.fill(); g.restore(); }
export function ringS(g, x, y, r, col, lw, a = 1) { if (r <= 0 || a <= 0) return; g.save(); g.globalAlpha *= a; g.beginPath(); g.arc(x, y, r, 0, TAU); g.strokeStyle = col; g.lineWidth = lw; g.stroke(); g.restore(); }
export function pillPath(g, x, y, w, h) { w = Math.max(w, 0.01); h = Math.max(h, 0.01); g.beginPath(); g.roundRect(x - w / 2, y - h / 2, w, h, Math.min(w, h) / 2); }
export function pill(g, x, y, w, h, col, a = 1) { if (a <= 0) return; g.save(); g.globalAlpha *= a; pillPath(g, x, y, w, h); g.fillStyle = col; g.fill(); g.restore(); }
export function pillS(g, x, y, w, h, col, lw, a = 1) { if (a <= 0) return; g.save(); g.globalAlpha *= a; pillPath(g, x, y, w, h); g.strokeStyle = col; g.lineWidth = lw; g.stroke(); g.restore(); }
/** round-capped stroke from (x0,y0) to (x1,y1), drawn to fraction p */
export function line(g, x0, y0, x1, y1, col, lw, p = 1, a = 1) {
  if (p <= 0 || a <= 0) return; g.save(); g.globalAlpha *= a; g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round';
  g.beginPath(); g.moveTo(x0, y0); g.lineTo(lerp(x0, x1, p), lerp(y0, y1, p)); g.stroke(); g.restore();
}
/** stroke along points, drawn from fraction a to b */
export function polyline(g, pts, col, lw, a = 0, b = 1) {
  if (b - a <= 1e-4) return;
  const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const Lt = cum[cum.length - 1], s0 = a * Lt, s1 = b * Lt;
  const at = s => { let k = 1; while (k < pts.length - 1 && cum[k] < s) k++; const f = clamp((s - cum[k - 1]) / Math.max(1e-6, cum[k] - cum[k - 1])); return [lerp(pts[k - 1][0], pts[k][0], f), lerp(pts[k - 1][1], pts[k][1], f), k]; };
  const A = at(s0), B = at(s1);
  g.save(); g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(A[0], A[1]);
  for (let k = A[2]; k < B[2]; k++) g.lineTo(pts[k][0], pts[k][1]);
  g.lineTo(B[0], B[1]); g.stroke(); g.restore();
}
/** a squash-and-stretch dot: sx/sy about its ground contact (y = contact point when ground=true) */
export function blob(g, x, y, r, col, sx = 1, sy = 1, ground = false, rot = 0) {
  if (r <= 0) return; g.save(); g.translate(x, y); g.rotate(rot); g.scale(sx, sy);
  g.beginPath(); g.arc(0, ground ? -r : 0, r, 0, TAU); g.fillStyle = col; g.fill(); g.restore();
}
/** capsule switch (place + person). on = 0..1 (person travels left -> right and turns blue) */
export function toggle(g, x, y, w, h, on, o = {}) {
  const { line: lc = C.violet, fill = null, onFill = null, person = C.blue, off = null, lw = Math.max(2, h * 0.07), a = 1 } = o;
  if (a <= 0 || h < 6 || w < 6) return;
  g.save(); g.globalAlpha *= a;
  const e = clamp(on);
  if (fill || onFill) { pillPath(g, x, y, w, h); g.fillStyle = onFill && e > 0.5 ? onFill : fill || 'transparent'; if (fill || e > 0.5) g.fill(); }
  if (lc) { pillPath(g, x, y, w - lw, h - lw); g.strokeStyle = lc; g.lineWidth = lw; g.stroke(); }
  const inner = h - lw * 2, D = inner * 0.64, travel = w / 2 - h / 2;
  const px = x - travel + 2 * travel * e;
  if (e > 0.02 || !off) circle(g, px, y, D / 2, e > 0.02 ? person : off);
  else { g.beginPath(); g.arc(px, y, Math.max(0.5, D / 2 - lw / 2), 0, TAU); g.strokeStyle = off; g.lineWidth = lw; g.stroke(); }
  g.restore();
}

// ------------------------------------------------------------------ logo
const G = L.GEOMETRY;
export const MARK_W = G.width, MARK_H = G.height;
export const DOTS = Object.fromEntries(G.dots.map(d => [d.id, d]));
/** custom pose helper: everything drawn, dots at rest; override what you need */
export const restPose = () => L.restPose();
/** draw the mark (or a lockup) centred at (cx, cy) with width w px. Returns { k, x, y } (px per unit, top-left). */
export function mark(g, cx, cy, w, o = {}) {
  const layout = o.layout || 'mark', vb = L.viewBox(layout, 0), k = w / vb[2];
  const x = cx - w / 2, y = cy - (vb[3] * k) / 2;
  L.drawCanvas(g, { layout, x, y, scale: k, color: o.color || C.violet, dotColor: o.dot || C.blue, pose: o.pose || L.restPose() });
  return { k, x, y };
}
/** canvas position (px) of a dot of the mark drawn by mark() with the same args */
export function dotPos(id, cx, cy, w, layout = 'mark') {
  const vb = L.viewBox(layout, 0), k = w / vb[2], d = DOTS[id];
  return [cx - w / 2 + (d.x - vb[0]) * k, cy - (vb[3] * k) / 2 + (d.y - vb[1]) * k, d.r * k];
}

// ------------------------------------------------------------------ series chrome (top safe edge)
/** series label at top-left + issue number at top-right. p = 0..1 in, q = 0..1 out */
export function chrome(g, spec, gr, p = 1, q = 0) {
  if (p <= 0 || q >= 1) return;
  const y = SAFE.y0 + 56, a = clamp(p * 1.4) * (1 - clamp(q));
  const e = decel(clamp(p));
  g.save(); g.globalAlpha *= a;
  circle(g, SAFE.x0 + 9, y - 9, 9 * e, gr.dot === C.violet && gr.bg === C.blue ? C.white : C.blue);
  label(g, spec.series, SAFE.x0 + 32, y, { color: gr.fg, size: 25 });
  label(g, `Nº ${String(spec.week).padStart(2, '0')} · 2027`, SAFE.x1, y, { color: gr.sub, size: 25, align: 'right' });
  g.restore();
}
/** guides overlay (?guides=1): safe zone and the 3:4 grid crop */
export function guides(g) {
  g.save(); g.fillStyle = 'rgba(255,0,80,0.18)'; g.fillRect(0, 0, W, SAFE.y0); g.fillRect(0, SAFE.y1, W, H - SAFE.y1);
  g.fillRect(0, SAFE.y0, SAFE.x0, SAFE.y1 - SAFE.y0); g.fillRect(SAFE.x1, SAFE.y0, W - SAFE.x1, SAFE.y1 - SAFE.y0);
  g.strokeStyle = 'rgba(0,160,80,0.8)'; g.lineWidth = 3; g.strokeRect(0, (H - 1440) / 2, W, 1440); g.restore();
}

// ------------------------------------------------------------------ the end card (shared by every reel)
// A Warm White circle grows from (ox, oy) to fill the frame, the mark draws itself, its three dots land on three beats,
// the wordmark rises and the tagline follows. Every reel ends on the same card: that is what makes it one series.
export const TAGLINE = 'Events for a more connected tomorrow.';
export function endcardEvents(ev, t0, beat) {
  ev.push({ t: t0, type: 'wipe', dur: 0.55 });
  const td = 0.35;
  ev.push({ t: t0 + td, type: 'draw', dur: 0.75 });
  for (let i = 0; i < 3; i++) ev.push({ t: t0 + td + 0.75 + i * beat / 2, type: 'land', i });
  ev.push({ t: t0 + td + 0.75 + 1.5 * beat, type: 'word' });
  ev.push({ t: t0 + td + 0.75 + 2.2 * beat, type: 'tag' });
}
export function endcard(g, t, t0, beat, o = {}) {
  const { ox = W / 2, oy = H / 2, from = null, cta = '', spec = null } = o;
  const tl = t - t0; if (tl < 0) return;
  const R = Math.hypot(Math.max(ox, W - ox), Math.max(oy, H - oy));
  const pw = decel(seg(tl, 0, 0.6));
  if (pw < 1) { circle(g, ox, oy, R * pw, C.warm); if (pw <= 0) return; g.save(); g.beginPath(); g.arc(ox, oy, R * pw, 0, TAU); g.clip(); }
  else { g.fillStyle = C.warm; g.fillRect(0, 0, W, H); }
  const cx = W / 2, cy = 860, mw = 700, layout = 'primary';
  // custom choreography on the brand pose: strokes draw (0.5-1.25 s), dots land on half-beats, word rises
  const td = 0.35, tdots = td + 0.75, ps = L.restPose();
  const S = { P: [0, 0.42], 'h-stem': [0.18, 0.5], 'h-arch': [0.34, 0.64], 'E-top': [0.44, 0.7], 'E-bowl': [0.52, 0.75] };
  for (const [id, [a, b]] of Object.entries(S)) ps.strokes[id] = [0, emph(seg(tl, td + a, td + b))];
  L.DOT_IDS.forEach((id, i) => { ps.dots[id] = L.drop(tl - (tdots + i * beat / 2), { H: 300, h1: 34 }); });
  const wu = seg(tl, tdots + 1.5 * beat - 0.1, tdots + 1.5 * beat + 0.5);
  ps.word = { y: 46 * (1 - decel(wu)), o: clamp(wu * 1.6) };
  mark(g, cx, cy, mw, { layout, pose: ps });
  const tg = seg(tl, tdots + 2.2 * beat, tdots + 2.2 * beat + 0.7);
  rise(g, TAGLINE, cx, cy + 250, { size: 38, color: '#5A5370', align: 'center' }, tg);
  if (cta) rise(g, cta, cx, SAFE.y1 - 40, { size: 30, color: C.violet, align: 'center', weight: 600 }, seg(tl, tdots + 2.6 * beat, tdots + 2.6 * beat + 0.7));
  if (spec) chrome(g, spec, GROUNDS.warm, seg(tl, 0.3, 0.9));
  if (pw < 1) g.restore();
}

// ------------------------------------------------------------------ timing helpers
/** beat grid: B(n) = start + n * beat */
export const grid = (bpm, start = 0) => { const b = 60 / bpm; const f = n => start + n * b; f.beat = b; return f; };
/** keyframes: [[t, v, ease], ...] */
export function keys(t, ks) {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) { const [t0, v0] = ks[i - 1], [t1, v1, e = inout] = ks[i]; return lerp(v0, v1, e((t - t0) / (t1 - t0))); }
  return ks[ks.length - 1][1];
}
/** seeded rng (mulberry32) */
export function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
