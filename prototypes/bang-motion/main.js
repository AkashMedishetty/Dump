// Cue — a show-control stage opener built on the kit, following Bang Motion's anti-slide rules.
// Holding loop (attract) → operator GO → one continuous camera move through a single world (engage) →
// the accent dot lands as the last dot of the mark (payoff) → the mark folds back into the dot (reset).
// The choreography is data in sequence.js; this file draws it. Everything is a pure function of
// (state, seconds since GO, clock t), so capture, scrubbing and live playback match frame for frame.
import { createPiece, clamp, lerp, ease } from '../_kit/index.js';
import GEOM from '../_kit/brand/logo-geom.js';
import { SEQ, COPY } from './sequence.js';

const E = {
  ...ease,
  linear: (x) => x,
  inQuad: (x) => x * x,
  outQuart: (x) => 1 - Math.pow(1 - x, 4),
  outQuint: (x) => 1 - Math.pow(1 - x, 5),
  inOutQuint: (x) => x < 0.5 ? 16 * x ** 5 : 1 - Math.pow(-2 * x + 2, 5) / 2,
  outBackSoft: (x) => { const c1 = 1.1, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
};
const seg = (s, a, b) => clamp((s - a) / (b - a));
const TAU = Math.PI * 2;
const B = Object.fromEntries(SEQ.beats.map(b => [b.id, b]));
const TS = (id, i) => B[id].text[i].size;   // text sizes (fractions of u) come from sequence.js
const IMPACT = B.three.groundTrigger.at, POP = B.one.groundTrigger.at;
const ORBIT_PERIOD = 18, DROP_A = 0.62;   // the dot leaves the circle at lower right, clear of the label

// ---------------------------------------------------------------- state (reset() restores all of it)
let seqS = 0, prevS = 0, cueT = 0, resetS0 = 0, cuePending = false, blackout = false, blackA = 0;
let L = null;           // layout in output px, rebuilt on resize / theme change
let voices = {};

// ---------------------------------------------------------------- colours
let palCache = null, palKey = null;
function palette(k) {
  const th = k.theme, c = th.colors;
  if (palKey === c && palCache) return palCache;
  const lum = (hex) => { const [r, g, b] = th.rgb(hex).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const contrast = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const pheish = th.name.startsWith('phe'), lightGround = lum(c.bg) > 0.5;
  // the contrasting ground the shockwave opens. PhE: Warm White with violet type; on the light PhE theme
  // the roles swap to projection-safe black with Warm White type. Never a violet ground.
  let paper = c.paper || (pheish ? (lightGround ? '#07060A' : '#F4F1EB') : c.ink);
  let paperInk = c.paperInk || (pheish ? (lightGround ? '#F4F1EB' : '#2A0D6E') : (contrast(c.primary, paper) >= 4.5 ? c.primary : c.bg));
  const night = c.bg, nightInk = c.ink;
  palKey = c;
  return (palCache = { night, nightInk, paper, paperInk, accent: c.accent, muted: c.muted, paperMuted: th.mix(paperInk, paper, 0.38), nightMuted: th.mix(nightInk, night, 0.42) });
}

// ---------------------------------------------------------------- layout
function buildLayout(k) {
  const g = k.ctx, { W, H, u } = k, c = k.theme.copy, th = k.theme;
  const meas = (txt, wt) => { g.font = th.fontCSS(100, wt); return (g.measureText(txt).width - 3.5 * Math.max(0, txt.length - 1)) / 100; };
  g.font = th.fontCSS(100, 700); const cap = g.measureText('H').actualBoundingBoxAscent / 100 || 0.7;
  const P1 = { x: 1.35 * W, y: 0 }, P2 = { x: 1.35 * W, y: 1.25 * H };
  // beat one: the word inside a pill (the PhE "people" shape), drawn by the dot
  const wr1 = meas(c.w1, 700);
  const fs1 = Math.min(TS('one', 0) * u, 0.84 * W / (wr1 + 0.86));
  const R1 = 0.66 * fs1, h1 = Math.max(0, wr1 * fs1 / 2 - 0.35 * R1);
  // beat two: the word inside a circle (the "places" shape)
  const Rc = 0.355 * u;
  const wr2 = meas(c.w2, 700);
  const fs2 = Math.min(TS('two', 0) * u, 1.5 * Rc / wr2);
  // beat three: one line, full width, on the night block
  const wr3 = meas(c.w3, 700);
  const fs3 = Math.min(TS('three', 0) * u, 0.88 * W / wr3);
  const floorY = P2.y + 0.21 * H;
  // reveal: the theme's mark (PhE geometry, a client SVG, or the title itself when there is no logo)
  const lg = th.logo, kind = lg.kind;
  let mark;
  if (kind === 'phe') {
    const Lw = W >= H ? 0.5 * W : 0.72 * W, s = Lw / GEOM.width, Lh = GEOM.height * s;
    const x = P2.x - Lw / 2, y = P2.y - 0.075 * H - Lh / 2;
    const dots = GEOM.parts.filter(p => p.kind === 'dot').map(p => ({ x: x + p.cx * s, y: y + p.cy * s })).sort((a, b) => a.x - b.x);
    mark = { kind, x, y, w: Lw, h: Lh, dots, r: GEOM.rd * s, bottom: y + Lh };
  } else if (kind === 'svg') {
    const asp = lg.aspect || 0.4, Lw = Math.min((W >= H ? 0.42 : 0.62) * W, 0.42 * H / asp), Lh = Lw * asp;
    const x = P2.x - Lw / 2, y = P2.y - 0.075 * H - Lh / 2, r = Math.max(0.014 * u, 0.035 * Lh);
    const yy = y + Lh - r;
    mark = { kind, x, y, w: Lw, h: Lh, dots: [{ x: x - 2.5 * r, y: yy }, { x: x + Lw * 0.5, y: yy }, { x: x + Lw + 2.2 * r, y: yy }], r, bottom: y + Lh };
  } else {
    const wr = meas(c.title, 700), fs = Math.min(0.2 * u, 0.74 * W / (wr + 0.3)), r = 0.085 * fs;
    g.font = th.fontCSS(fs, 700); const w = g.measureText(c.title).width;
    const base = P2.y + cap * fs / 2 - 0.04 * H;
    const x = P2.x - (w + 0.3 * fs) / 2, yy = base - r;
    mark = { kind: 'title', x, y: base - cap * fs, w, h: cap * fs, fs, base, dots: [{ x: x - 3 * r, y: yy }, { x: x + w * 0.5, y: yy }, { x: x + w + 0.16 * fs, y: yy }], r, bottom: base + 0.2 * fs };
  }
  // pre-compute the dots' cumulative path length for the sweep
  const d = mark.dots, seglen = [Math.hypot(d[1].x - d[0].x, d[1].y - d[0].y), Math.hypot(d[2].x - d[1].x, d[2].y - d[1].y)];
  mark.len = seglen[0] + seglen[1]; mark.seglen = seglen;
  L = { cap, P1, P2, fs1, R1, h1, Rc, fs2, fs3, floorY, mark, r0: 0.0135 * u, rS: 0.021 * u, Ro: 0.30 * u };
  L.pillP = 4 * h1 + TAU * R1;
  L.word3 = wordBox(k, c.w3, P2.x, P2.y, fs3, 700);
}

function wordBox(k, text, cx, cy, fs, wt) {
  const g = k.ctx; g.font = k.theme.fontCSS(fs, wt);
  const tr = -0.035 * fs, n = text.length, total = g.measureText(text).width + tr * Math.max(0, n - 1);
  return { x0: cx - total / 2, total, base: cy + L.cap * fs / 2, fs };
}

// ---------------------------------------------------------------- geometry helpers
function pillPt(cx, cy, h, R, t) {
  let d = (((t % 1) + 1) % 1) * (4 * h + TAU * R);
  if (d < h) return [cx + d, cy - R]; d -= h;
  if (d < Math.PI * R) { const a = -Math.PI / 2 + d / R; return [cx + h + Math.cos(a) * R, cy + Math.sin(a) * R]; } d -= Math.PI * R;
  if (d < 2 * h) return [cx + h - d, cy + R]; d -= 2 * h;
  if (d < Math.PI * R) { const a = Math.PI / 2 + d / R; return [cx - h + Math.cos(a) * R, cy + Math.sin(a) * R]; } d -= Math.PI * R;
  return [cx - h + d, cy - R];
}
const bez = (a, c, b, t) => [(1 - t) * (1 - t) * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) * (1 - t) * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]];
const orbitPos = (t) => { const a = t * TAU / ORBIT_PERIOD - Math.PI / 2; return [Math.cos(a) * L.Ro, Math.sin(a) * L.Ro]; };

function camAt(s, k) {
  const K = SEQ.camera, { W, H } = k;
  let x = K[0][1], y = K[0][2], z = K[0][3], r = 0;
  if (s > K[0][0]) {
    let done = true;
    for (let i = 1; i < K.length; i++) {
      const a = K[i - 1], b = K[i];
      if (s <= b[0]) { const p = seg(s, a[0], b[0]), e = (E[b[4]] || E.inOutSine)(p); x = lerp(a[1], b[1], e); y = lerp(a[2], b[2], e); z = lerp(a[3], b[3], e); r = (b[5] || 0) * Math.sin(Math.PI * e); done = false; break; }
    }
    if (done) { const b = K[K.length - 1]; x = b[1]; y = b[2]; z = b[3]; }
  }
  return { x: x * W, y: y * H, z, r };
}

// the persistent subject: world position, radius and squash at sequence time s
function dotAt(s) {
  const { P1, P2, R1, h1, Rc, floorY, mark, word3 } = L;
  const pillEnd = 1 + (h1 + Math.PI * R1 / 2) / L.pillP;      // ends on the pill's right extreme
  let x, y, r = L.rS, sx = 1, sy = 1;
  const O0 = orbitPos(cueT);
  if (s < 0.8) { const e = E.inOutCubic(seg(s, 0, 0.8)); x = lerp(O0[0], 0, e); y = lerp(O0[1], 0, e); r = lerp(L.r0, L.rS, e); }
  else if (s < 1.5) { x = 0; y = 0; }
  else if (s < 2.1) { const e = E.inOutCubic(seg(s, 1.5, 2.1)); x = 0; y = lerp(0, -R1, e); }
  else if (s < 3.95) { const e = E.inOutSine(seg(s, 2.1, 3.95)); [x, y] = pillPt(0, 0, h1, R1, e * pillEnd); }
  else if (s < 4.55) { [x, y] = pillPt(0, 0, h1, R1, pillEnd); y += Math.sin(seg(s, 3.95, 4.55) * Math.PI) * -0.01 * R1; }
  else if (s < 5.3) { const e = E.inOutCubic(seg(s, 4.55, 5.3)); const a = pillPt(0, 0, h1, R1, pillEnd), b = [P1.x, P1.y - Rc]; [x, y] = bez(a, [(a[0] + b[0]) / 2, -0.62 * Rc - R1], b, e); }
  else if (s < 7.5) {
    const a1 = E.inOutSine(seg(s, 5.3, 6.55)) * TAU, a2 = E.inOutSine(seg(s, 6.55, 7.5)) * (Math.PI - DROP_A);
    const a = -Math.PI / 2 + a1 + a2; x = P1.x + Math.cos(a) * Rc; y = P1.y + Math.sin(a) * Rc;
  }
  else if (s < IMPACT) { const e = E.inQuad(seg(s, 7.5, IMPACT)); x = P1.x + Math.cos(Math.PI / 2 - DROP_A) * Rc; y = lerp(P1.y + Math.sin(Math.PI / 2 - DROP_A) * Rc, floorY - L.rS, e); }
  else if (s < 8.55) {
    const p = seg(s, IMPACT, 8.55); x = P1.x + Math.cos(Math.PI / 2 - DROP_A) * Rc; y = floorY - L.rS - 0.07 * L.Ro * 4 * p * (1 - p) * 2.2;
    const sq = Math.max(0, 1 - seg(s, IMPACT, IMPACT + 0.12)) ; sx = 1 + 0.35 * sq; sy = 1 - 0.3 * sq;
  }
  else if (s < 9.0) { const e = E.inOutCubic(seg(s, 8.55, 9.0)); const uy = word3.base + 0.2 * word3.fs; x = lerp(P1.x + Math.cos(Math.PI / 2 - DROP_A) * Rc, word3.x0 - 0.6 * L.rS, e); y = lerp(floorY - L.rS, uy, e); }
  else if (s < 10.65) { const e = E.inOutSine(seg(s, 9.0, 10.0)); const uy = word3.base + 0.2 * word3.fs; x = lerp(word3.x0 - 0.6 * L.rS, word3.x0 + word3.total + 0.9 * L.rS, e); y = uy; }
  else if (s < 11.2) {
    const e = E.inOutCubic(seg(s, 10.65, 11.2)); const a = [word3.x0 + word3.total + 0.9 * L.rS, word3.base + 0.2 * word3.fs], b = [mark.dots[0].x, mark.dots[0].y];
    [x, y] = bez(a, [lerp(a[0], b[0], 0.5), Math.min(a[1], b[1]) - 0.25 * L.Ro], b, e); r = lerp(L.rS, mark.r, e);
  }
  else {
    const e = E.inOutSine(seg(s, 11.2, SEQ.landAt)), d = mark.dots, dist = e * mark.len;
    if (dist <= mark.seglen[0]) { const q = dist / mark.seglen[0]; x = lerp(d[0].x, d[1].x, q); y = lerp(d[0].y, d[1].y, q); }
    else { const q = (dist - mark.seglen[0]) / mark.seglen[1]; x = lerp(d[1].x, d[2].x, q); y = lerp(d[1].y, d[2].y, q); }
    r = mark.r;
    const land = seg(s, SEQ.landAt, SEQ.landAt + 0.5); if (land > 0 && land < 1) { const b = Math.sin(land * Math.PI) * (1 - land) * 0.5; sx = 1 + b; sy = 1 + b; }
  }
  return { x, y, r, sx, sy };
}

// ---------------------------------------------------------------- drawing helpers
function word(g, k, text, cx, cy, fs, wt, color, anim, track = -0.035) {
  g.font = k.theme.fontCSS(fs, wt);
  const n = text.length, tr = track * fs;
  const total = g.measureText(text).width + tr * Math.max(0, n - 1);
  const x0 = cx - total / 2, base = cy + L.cap * fs / 2;
  g.save();
  g.beginPath(); g.rect(x0 - fs, base - L.cap * fs - 0.34 * fs, total + 2 * fs, L.cap * fs + 0.62 * fs); g.clip();
  g.fillStyle = color; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  for (let i = 0; i < n; i++) {
    const ch = text[i]; if (ch === ' ') continue;
    const a = anim(i, n); if (!a) continue;
    const xi = x0 + g.measureText(text.slice(0, i)).width + tr * i;
    g.fillText(ch, xi + (a.dx || 0) * fs, base + (a.dy || 0) * fs);
  }
  g.restore();
  return { x0, total, base };
}
// letters rise into a masked line, then (optionally) leave upwards
const riseIn = (s, t0, st, t1 = Infinity, st1 = 0.025) => (i) => {
  const p = seg(s, t0 + i * st, t0 + i * st + 0.6); if (p <= 0) return null;
  const q = seg(s, t1 + i * st1, t1 + i * st1 + 0.42); if (q >= 1) return null;
  return { dy: (1 - E.outQuint(p)) * 1.15 - E.inOutCubic(q) * 1.2 };
};
const slideIn = (s, t0, st, t1 = Infinity) => (i, n) => {
  const p = seg(s, t0 + (n - i) * st * 0.3, t0 + 0.75 + (n - i) * st * 0.3); if (p <= 0) return null;
  const q = seg(s, t1 + i * 0.022, t1 + i * 0.022 + 0.42); if (q >= 1) return null;
  return { dx: (1 - E.outExpo(p)) * (2.2 + i * 0.12), dy: -E.inOutCubic(q) * 1.2 };
};
function label(g, k, text, cx, cy, fs, color, a, rise) {
  if (a <= 0) return;
  g.save(); g.globalAlpha *= a; g.font = k.theme.fontCSS(fs, 500); g.fillStyle = color; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(text, cx, cy + (1 - rise) * 0.45 * fs); g.restore();
}
function strokePath(g, fn, p0, p1, n) {
  if (p1 <= p0) return;
  g.beginPath();
  for (let i = 0; i <= n; i++) { const [x, y] = fn(lerp(p0, p1, i / n)); i ? g.lineTo(x, y) : g.moveTo(x, y); }
  g.stroke();
}

// ---------------------------------------------------------------- layers
function drawHolding(g, k, t, a, ringP = 1) {
  if (a <= 0) return;
  const { W, H, u, params } = k, pal = palette(k), cx = W / 2, cy = H / 2;
  g.save(); g.globalAlpha = a;
  if (params.grid) holdingGrid(g, k, t, pal);
  // ghost title marquee: outline type drifting through the frame
  if (params.ghost) {
    const txt = k.theme.copy.ghost || k.theme.copy.title, fs = 0.46 * u;
    g.font = k.theme.fontCSS(fs, 700); const w = g.measureText(txt).width + 0.6 * fs;
    const off = ((t * 0.024 * W) % w + w) % w;
    g.lineWidth = Math.max(1.2, 0.0017 * u); g.strokeStyle = pal.nightInk; g.globalAlpha = a * 0.13; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    for (let x = -off; x < W; x += w) g.strokeText(txt, x, cy + L.cap * fs / 2);
    g.globalAlpha = a;
  }
  // orbit ring (the "places" circle), drawn as a hairline
  if (ringP > 0) {
    g.strokeStyle = pal.nightInk; g.globalAlpha = a * 0.42; g.lineWidth = Math.max(1.5, 0.0019 * u);
    const a0 = t * TAU / ORBIT_PERIOD - Math.PI / 2;
    g.beginPath(); g.arc(cx, cy, L.Ro, a0, a0 - TAU * ringP, true); g.stroke();
    // four quiet ticks at the compass points: the clock face of the show
    g.globalAlpha = a * 0.6;
    for (let i = 0; i < 4; i++) { const an = i * Math.PI / 2, r1 = L.Ro + 0.018 * u, r2 = L.Ro + 0.034 * u; g.beginPath(); g.moveTo(cx + Math.cos(an) * r1, cy + Math.sin(an) * r1); g.lineTo(cx + Math.cos(an) * r2, cy + Math.sin(an) * r2); g.stroke(); }
  }
  g.restore();
}
function holdingGrid(g, k, t, pal) {
  const { W, H, u } = k, sp = 0.055 * u / Math.max(0.55, Math.sqrt(k.quality)), base = Math.max(1, 1.25 * u / 1080);
  g.fillStyle = pal.muted; const a0 = g.globalAlpha; g.globalAlpha = a0 * 0.55;
  for (let y = sp / 2; y < H; y += sp) for (let x = sp / 2; x < W; x += sp) {
    const w = 0.5 + 0.5 * Math.sin(x * 0.0032 + y * 0.0021 - t * 0.55);
    const r = base * (0.55 + 1.1 * w * w);
    g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  g.globalAlpha = a0;
}
function worldGrid(g, k, cam, t, a) {
  if (a <= 0 || !k.params.grid) return;
  const { W, H, u } = k, pal = palette(k), sp = 0.075 * u / Math.max(0.55, Math.sqrt(k.quality)), par = 0.55;
  const ox = -cam.x * par, oy = -cam.y * par, z = 1 + (cam.z - 1) * par;
  const spz = sp * z, x0 = ((W / 2 + ox * z) % spz + spz) % spz, y0 = ((H / 2 + oy * z) % spz + spz) % spz;
  const base = Math.max(1, 1.3 * u / 1080);
  g.save(); g.fillStyle = pal.muted; g.globalAlpha = 0.34 * a;
  for (let y = y0 - spz; y < H + spz; y += spz) for (let x = x0 - spz; x < W + spz; x += spz) {
    const w = 0.5 + 0.5 * Math.sin((x - ox) * 0.003 + (y - oy) * 0.002 - t * 0.6);
    const r = base * (0.6 + 0.9 * w);
    g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  g.restore();
}

function drawSequence(g, k, t, s, outro) {
  const { W, H, u } = k, pal = palette(k), c = k.theme.copy, { P1, P2, R1, h1, Rc, floorY, mark, word3 } = L;
  const cam = camAt(s, k);
  // living camera: a slow breath on top of the authored moves
  const br = seg(s, 0, 1.2);
  cam.x += br * Math.sin(t * 0.37) * 0.004 * u; cam.y += br * Math.sin(t * 0.29 + 1) * 0.003 * u; cam.r += br * Math.sin(t * 0.23) * 0.0015;
  const toWorld = () => { g.translate(W / 2, H / 2); g.scale(cam.z, cam.z); g.rotate(cam.r); g.translate(-cam.x, -cam.y); };
  const lw = Math.max(2, 0.0062 * u);

  // grounds: night, the paper disc opened by the shockwave, the night block slammed up by the impact
  g.fillStyle = pal.night; g.fillRect(0, 0, W, H);
  g.save(); toWorld();
  const big = 6 * Math.max(W, H);
  if (s >= POP && s < IMPACT + 0.7) {
    const p = seg(s, POP, POP + 1.25), Rp = E.outQuart(p) * big * 0.45;
    g.fillStyle = pal.paper; g.beginPath(); g.arc(0, 0, Rp, 0, TAU); g.fill();
    if (p < 1) { g.strokeStyle = pal.nightInk; g.globalAlpha = 1 - E.inQuad(p); g.lineWidth = lw * 0.7; g.beginPath(); g.arc(0, 0, Rp + 0.03 * u + p * 0.05 * u, 0, TAU); g.stroke(); g.globalAlpha = 1; }
  }
  // floor line the dot falls onto
  if (s >= 7.55 && s < IMPACT + 0.5) {
    const p = E.outCubic(seg(s, 7.55, 8.05)), hw = p * 0.62 * W;
    g.strokeStyle = pal.paperInk; g.lineWidth = Math.max(1.5, 0.0024 * u); g.beginPath(); g.moveTo(P1.x - hw, floorY); g.lineTo(P1.x + hw, floorY); g.stroke();
  }
  if (s >= IMPACT) {
    const yb = lerp(floorY, P2.y - 1.2 * H, E.outExpo(seg(s, IMPACT, IMPACT + 0.5)));
    g.fillStyle = pal.night; g.fillRect(P1.x - big, yb, 2 * big, big);
  }
  g.restore();
  worldGrid(g, k, cam, t, seg(s, 0.9, 1.9) * (1 - (outro ? seg(outro, 0, 0.6) : 0)));

  g.save(); toWorld();
  // ---- beat one: the pill, drawn by the dot, around the first word
  if (s >= 1.5 && s < 5.9) {
    const pillEnd = 1 + (h1 + Math.PI * R1 / 2) / L.pillP;
    const p = Math.min(1, E.inOutSine(seg(s, 2.1, 3.95)) * pillEnd);
    g.strokeStyle = pal.paperInk; g.lineWidth = lw; g.lineCap = 'round';
    strokePath(g, (q) => pillPt(0, 0, h1, R1, q), 0, p, Math.ceil(220 * p) + 2);
    word(g, k, c.w1, 0, 0, L.fs1, 700, pal.paperInk, riseIn(s, 1.95, 0.055));
    label(g, k, c.l1, 0, R1 + 0.085 * u, TS('one', 1) * u, pal.paperMuted, seg(s, 3.0, 3.5), E.outCubic(seg(s, 3.0, 3.6)));
  }
  // ---- beat two: the circle, drawn by the dot, with the second word inside
  if (s >= 5.0 && s < 8.9) {
    const a1 = E.inOutSine(seg(s, 5.3, 6.55)) * TAU;
    g.strokeStyle = pal.paperInk; g.lineWidth = lw; g.lineCap = 'round';
    if (a1 > 0) { g.beginPath(); g.arc(P1.x, P1.y, Rc, -Math.PI / 2, -Math.PI / 2 + a1); g.stroke(); }
    word(g, k, c.w2, P1.x, P1.y, L.fs2, 700, pal.paperInk, riseIn(s, 5.55, 0.05));
    label(g, k, c.l2, P1.x, P1.y + Rc + 0.062 * u, TS('two', 1) * u, pal.paperMuted, seg(s, 6.4, 6.9), E.outCubic(seg(s, 6.4, 7.0)));
  }
  // ---- beat three: the line on the night block, underlined by the dot
  if (s >= IMPACT && s < 11.4) {
    word(g, k, c.w3, P2.x, P2.y, L.fs3, 700, pal.nightInk, slideIn(s, IMPACT + 0.08, 0.02, 10.55));
    const uy = word3.base + 0.2 * word3.fs, ux1 = lerp(word3.x0, word3.x0 + word3.total, E.inOutSine(seg(s, 9.0, 10.0)));
    const ux0 = lerp(word3.x0, word3.x0 + word3.total, E.inOutCubic(seg(s, 10.55, 11.05)));
    if (ux1 > ux0 && s >= 9.0) { g.strokeStyle = pal.nightInk; g.lineWidth = Math.max(1.5, 0.0036 * u); g.lineCap = 'round'; g.beginPath(); g.moveTo(ux0, uy); g.lineTo(ux1, uy); g.stroke(); }
    label(g, k, c.l3, P2.x, uy + 0.085 * u, TS('three', 1) * u, pal.nightMuted, seg(s, 9.4, 9.9) * (1 - seg(s, 10.45, 10.75)), E.outCubic(seg(s, 9.4, 10.0)));
  }
  // ---- reveal: the dot sweeps the mark into being and lands as its last dot
  let dot = s < 0 ? null : dotAt(s);
  if (s >= 10.9) {
    let sweepR = s < SEQ.landAt ? dot.x + dot.r * 1.05 : mark.x + mark.w + 10 * mark.r;
    let sweepL = mark.x - 4 * mark.r;
    if (outro) { const e = E.inOutCubic(seg(outro, 0.15, 0.95)); sweepL = lerp(sweepL, mark.dots[2].x - mark.r * 1.1, e); }
    if (sweepR > sweepL) {
      g.save(); g.beginPath(); g.rect(sweepL, mark.y - 0.5 * mark.h, sweepR - sweepL, mark.h * 2); g.clip();
      if (mark.kind === 'title') { g.font = k.theme.fontCSS(mark.fs, 700); g.fillStyle = pal.nightInk; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText(c.title, mark.x, mark.base); }
      else if (mark.kind === 'phe') drawPheMark(g, mark.x, mark.y, mark.w, pal.nightInk, pal.accent);
      else k.theme.logo.draw(g, mark.x, mark.y, mark.w, { color: pal.nightInk, dotColor: pal.accent });
      g.restore();
    }
    const ty = mark.bottom + 0.105 * u;
    if (mark.kind !== 'title') word(g, k, c.title, P2.x, ty, TS('reveal', 0) * u, 650, pal.nightInk, riseIn(s, SEQ.landAt - 0.1, 0.028, outro ? resetS0 : Infinity, 0.018), -0.012);
    const ma = seg(s, SEQ.landAt + 0.45, SEQ.landAt + 0.95) * (outro ? 1 - seg(outro, 0, 0.35) : 1);
    label(g, k, c.meta, P2.x, (mark.kind === 'title' ? mark.bottom + 0.06 * u : ty + 0.072 * u), TS('reveal', 1) * u, pal.nightMuted, ma, E.outCubic(seg(s, SEQ.landAt + 0.45, SEQ.landAt + 1.05)));
  }
  // ---- the subject's trail and the subject
  if (k.params.trail && s > 0.05 && !outro) {
    const n = Math.round(lerp(12, 30, k.quality)), span = 0.42;
    g.lineCap = 'round';
    let prev = dotAt(Math.max(0, s - span));
    for (let i = 1; i <= n; i++) {
      const si = Math.max(0, s - span + span * i / n), cur = dotAt(si), f = i / n;
      const onPaper = si >= POP + 0.25 && si < IMPACT;
      g.strokeStyle = onPaper ? pal.paperInk : pal.nightInk; g.globalAlpha = f * 0.55; g.lineWidth = Math.max(1, lw * 0.75 * f);
      g.beginPath(); g.moveTo(prev.x, prev.y); g.lineTo(cur.x, cur.y); g.stroke(); prev = cur;
    }
    g.globalAlpha = 1;
  }
  g.restore();
  return { cam, dot, toWorld };
}

// the PhE mark from the master geometry (same data as theme.logo), with a hairline stroke in the fill colour
// so the abutting stroke shapes don't show anti-aliasing seams when the mark is projected large
let pheParts = null;
function drawPheMark(g, x, y, w, color, dotColor) {
  pheParts = pheParts || GEOM.parts.map(p => ({ dot: p.kind === 'dot', path: new Path2D(p.fill) }));
  const sc = w / GEOM.width;
  g.save(); g.translate(x, y); g.scale(sc, sc); g.lineJoin = 'round'; g.lineWidth = 0.9 / sc;
  for (const p of pheParts) { g.fillStyle = g.strokeStyle = p.dot ? dotColor : color; g.fill(p.path); if (!p.dot) g.stroke(p.path); }
  g.restore();
}

function drawDot(g, x, y, r, sx, sy, color) {
  g.fillStyle = color; g.beginPath(); g.ellipse(x, y, r * sx, r * sy, 0, 0, TAU); g.fill();
}

// ---------------------------------------------------------------- piece
createPiece({
  id: 'bang-motion',
  title: 'Cue — stage opener',
  output: '1080p',
  renderer: '2d',
  inputs: ['pointer'],                  // phones: enable Input → Phone controllers in the panel (relay in _kit/relay)
  copy: COPY,
  states: { idle: 30, payoffHold: 1e9, payoffDur: 6, cooldown: 0, resetDur: 2.4, fade: 0.6 },
  capture: { dur: 19, poster: 17.2 },
  demo: { script: [[0, 0], [2.6, 1], [6, 0]] },
  params: {
    mode: { label: 'Mode', value: 'stage', options: [{ value: 'stage', label: 'Stage: wait for GO' }, { value: 'loop', label: 'Loop: booth / foyer ident' }] },
    loopHold: { label: 'Loop: holding before auto-GO', value: 8, min: 2, max: 120, step: 1, format: v => v + 's' },
    speed: { label: 'Sequence speed', value: 1, min: 0.7, max: 1.4, step: 0.05 },
    revealHold: { label: 'Hold the mark for', value: 6, min: 2, max: 60, step: 1, format: v => v + 's' },
    holdUntilGo: { label: 'Stage: hold mark until next GO', value: false },
    ghost: { label: 'Holding: ghost title', value: true },
    grid: { label: 'Living dot grid', value: true },
    trail: { label: 'Dot trail', value: true },
    sfx: { label: 'Sound cues', value: true },
  },
  presence: (k) => k.states.state === 'engage',

  setup(k) {
    buildLayout(k);
    k.theme.onChange(() => buildLayout(k));
    voices.membrane = k.audio.voice('membrane', null, { reverb: 0.25 });
    voices.noise = k.audio.voice('noise', null, { reverb: 0.4 });
    voices.pluck = k.audio.voice('pluck', null, { reverb: 0.35 });
    voices.bell = k.audio.voice('bell', null, { reverb: 0.55 });
    voices.pad = k.audio.voice('pad', null, { reverb: 0.6 });
    // GO cues: presentation clicker / keyboard, tap or click, a phone on the relay, the panel button, demo people
    const cue = () => { cuePending = true; };
    addEventListener('keydown', (e) => {
      if (e.target.closest?.('input,select,textarea') || k.panel.isOpen) return;
      if ([' ', 'Enter', 'PageDown', 'ArrowRight', 'ArrowDown'].includes(e.key)) { cue(); e.preventDefault(); }
      if (e.key === 'b' || e.key === 'B' || e.key === '.') blackout = !blackout;   // clickers send B or . for "blank screen"
    });
    k.input.on('tap', cue);
    k.input.on('enter', (p) => { if (p.synthetic || p.kind === 'phone') cue(); });
    k.panel.button('go', '', 'GO (Space / clicker)', cue, 'Piece');
    k.panel.button('blank', '', 'Blackout on/off (B)', () => { blackout = !blackout; }, 'Piece');
    k.panel.hint('Piece', 'GO: Space, Enter, Page Down or → (presentation clickers), a tap, or a phone on the relay. B or . blanks the screen. In Stage mode the mark holds for the set time, or until the next GO.');
    // guest type for the holding loop (DOM, corner-pinned with the picture)
    k.hold = k.ui.caption(k.theme.copy.holding, { at: [0.055, 0.915], align: 'left', size: 0.028, color: 'muted' });
    k.mark = k.ui.logo({ width: 0.085, at: [0.945, 0.935] });
  },
  resize(w, h, k) { buildLayout(k); },
  onState(s, prev, k) { if (s === 'reset') resetS0 = seqS; },
  reset(k) { seqS = prevS = resetS0 = 0; cueT = 0; cuePending = false; blackout = false; blackA = 0; },

  update(dt, t, k) {
    const st = k.states, P = k.params;
    if (P.mode === 'loop' && st.state === 'attract' && st.time >= P.loopHold) cuePending = true;
    if (cuePending) {
      cuePending = false;
      if (st.state === 'attract' || (st.state === 'reset' && st.time > 1.8)) {
        seqS = prevS = 0; cueT = t;
        st.set('payoffDur', P.holdUntilGo && P.mode === 'stage' ? 1e9 : (SEQ.landAt - SEQ.revealAt) / P.speed + P.revealHold);
        st.go('engage');
      } else if (st.state === 'payoff' && st.time > 1.5) st.go('reset');
    }
    prevS = seqS;
    if (st.state !== 'attract') seqS += dt * P.speed;
    if (st.state === 'engage' && seqS >= SEQ.revealAt) st.go('payoff');
    if (P.sfx && k.audio.unlocked && seqS > prevS) for (const e of SEQ.sfx) if (prevS < e.at && seqS >= e.at) voices[e.voice]?.play(e.note || 'C4', e.dur || '4n', e.vel);
    blackA += ((blackout ? 1 : 0) - blackA) * Math.min(1, dt * 6);
    const holding = st.state === 'attract' || (st.state === 'reset' && st.time > 1.6);
    k.hold.set(k.theme.copy.holding); k.hold.show(holding && !blackout);
    k.mark.show(holding && !blackout && k.theme.logo.kind !== 'none');
  },

  draw(k, t) {
    const g = k.ctx, { W, H } = k, st = k.states, pal = palette(k);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.lineCap = 'round';
    g.fillStyle = pal.night; g.fillRect(0, 0, W, H);
    const cx = W / 2, cy = H / 2;
    if (st.state === 'attract') {
      drawHolding(g, k, t, 1);
      const [ox, oy] = orbitPos(t); drawDot(g, cx + ox, cy + oy, L.r0, 1, 1, pal.accent);
    } else if (st.state === 'engage' || st.state === 'payoff') {
      const s = seqS;
      const { dot, toWorld } = drawSequence(g, k, t, s, 0);
      // the holding layer folds into the dot during the cue
      if (s < 1.0) { const f = 1 - E.inOutCubic(seg(s, 0, 0.9)); g.save(); drawHoldingFold(g, k, t, f); g.restore(); }
      g.save(); toWorld(); drawDot(g, dot.x, dot.y, dot.r * (s > 0.8 && s < 1.25 ? (s < 1.0 ? 1 - 0.25 * E.inQuad(seg(s, 0.8, 1.0)) : 0.75 + 0.25 * E.outBackSoft(seg(s, 1.0, 1.25))) : 1), dot.sx, dot.sy, pal.accent); g.restore();
    } else if (st.state === 'reset') {
      const r = st.time, s = seqS;
      const { cam, dot } = drawSequence(g, k, t, s, Math.max(1e-3, r));
      // where the landed dot is on screen
      const sxp = cx + ((dot.x - cam.x) * Math.cos(cam.r) - (dot.y - cam.y) * Math.sin(cam.r)) * cam.z;
      const syp = cy + ((dot.x - cam.x) * Math.sin(cam.r) + (dot.y - cam.y) * Math.cos(cam.r)) * cam.z;
      if (r > 0.9) { g.fillStyle = pal.night; g.globalAlpha = seg(r, 0.9, 1.05); g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
      drawHolding(g, k, t, seg(r, 1.0, 2.2), E.inOutCubic(seg(r, 1.2, 2.4)));
      const e = E.inOutCubic(seg(r, 0.95, 2.1)), [ox, oy] = orbitPos(t);
      drawDot(g, lerp(sxp, cx + ox, e), lerp(syp, cy + oy, e), lerp(dot.r * cam.z, L.r0, e), 1, 1, pal.accent);
    }
    if (blackA > 0.002) { g.globalAlpha = blackA; g.fillStyle = pal.night; g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
  },
});

// during the cue the holding ring contracts into the dot and the ghost type slides away
function drawHoldingFold(g, k, t, f) {
  if (f <= 0) return;
  const { W, H, u, params } = k, pal = palette(k), cx = W / 2, cy = H / 2;
  g.globalAlpha = f;
  if (params.grid) holdingGrid(g, k, t, pal);
  if (params.ghost) {
    const txt = k.theme.copy.ghost || k.theme.copy.title, fs = 0.46 * u;
    g.font = k.theme.fontCSS(fs, 700); const w = g.measureText(txt).width + 0.6 * fs;
    const off = ((t * 0.024 * W) % w + w) % w + (1 - f) * (1 - f) * 0.9 * W;
    g.lineWidth = Math.max(1.2, 0.0017 * u); g.strokeStyle = pal.nightInk; g.globalAlpha = f * 0.13; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    for (let x = -off; x < W + w; x += w) g.strokeText(txt, x, cy + L.cap * fs / 2);
  }
  const R = L.Ro * f; g.globalAlpha = Math.min(1, f * 1.4) * 0.42;
  g.strokeStyle = pal.nightInk; g.lineWidth = Math.max(1.5, 0.0019 * u);
  if (R > 1) { g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.stroke(); }
  g.globalAlpha = 1;
}
