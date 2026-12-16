// Doodle Replay — a drawing is stored as a "score" of timed marks and replayed as a film of itself
// being made, in the order an artist in that medium works. Original code for the Idea Library;
// the idea is inspired by alexgreensh/anidoodle (Apache-2.0), no code copied from it.
const W = 1600, H = 1000;                       // sheet space; strokes live here
const qs = new URLSearchParams(location.search);
const DEMO = qs.get('demo') === '1';
const IDLE = +(qs.get('idle') || 3);
const MAXLEN = +(qs.get('maxlen') || 18);       // cap a film at ~18 s (reel friendly)

const PALETTE = ['#2b2d42', '#e4572e', '#f3a712', '#f6d55c', '#9bc53d', '#3f8f6b', '#3a86ff', '#8ecae6', '#ff70a6', '#8e7dbe'];

// ---------------------------------------------------------------- utils
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const easeOut = t => 1 - Math.pow(1 - t, 3);
const easeInOut = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const easeOutBack = t => { const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
function hex2rgb(h) { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
const rgba = (h, a) => { const [r, g, b] = hex2rgb(h); return `rgba(${r},${g},${b},${a})`; };
const lum = h => { const [r, g, b] = hex2rgb(h); return (0.299 * r + 0.587 * g + 0.114 * b) / 255; };
function shade(h, k) { const [r, g, b] = hex2rgb(h); const f = c => Math.round(k < 0 ? c * (1 + k) : c + (255 - c) * k); return `rgb(${f(r)},${f(g)},${f(b)})`; }

// A polyline with cumulative lengths so any mark can be drawn "up to length L".
class Path {
  constructor(pts) {
    this.p = pts; this.L = [0];
    for (let i = 1; i < pts.length; i++) this.L.push(this.L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    this.len = this.L[this.L.length - 1] || 0;
  }
  // index of last full point and the interpolated head at length l
  head(l) {
    const { p, L } = this; if (l >= this.len) return [p.length - 1, p[p.length - 1]];
    let i = 1; while (i < L.length && L[i] < l) i++;
    const f = (l - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]);
    return [i - 1, [lerp(p[i - 1][0], p[i][0], f), lerp(p[i - 1][1], p[i][1], f)]];
  }
  trace(ctx, l) { const [k, h] = this.head(l); ctx.moveTo(this.p[0][0], this.p[0][1]); for (let i = 1; i <= k; i++) ctx.lineTo(this.p[i][0], this.p[i][1]); ctx.lineTo(h[0], h[1]); return h; }
}

// resample to even spacing (keeps timestamps) then one round of Chaikin smoothing
function prepare(stroke) {
  const src = stroke.pts; const out = [src[0]]; const step = 5; let acc = 0;
  for (let i = 1; i < src.length; i++) {
    const a = src[i - 1], b = src[i]; const d = Math.hypot(b[0] - a[0], b[1] - a[1]); if (d === 0) continue;
    let s = step - acc;
    while (s <= d) { const f = s / d; out.push([lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f)]); s += step; }
    acc = (acc + d) % step;
  }
  const last = src[src.length - 1]; if (out.length < 2 || out[out.length - 1] !== last) out.push(last);
  const sm = [out[0]];
  for (let i = 0; i < out.length - 1; i++) { const a = out[i], b = out[i + 1]; sm.push([.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1], .75 * a[2] + .25 * b[2]], [.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1], .25 * a[2] + .75 * b[2]]); }
  sm.push(out[out.length - 1]);
  const path = new Path(sm);
  const d0 = Math.hypot(sm[0][0] - sm[sm.length - 1][0], sm[0][1] - sm[sm.length - 1][1]);
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [x, y] of sm) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  const closed = path.len > 80 && d0 < Math.max(28, path.len * 0.14) && (x1 - x0) > 18 && (y1 - y0) > 18;
  return { path, col: PALETTE[stroke.col] || PALETTE[0], closed, box: [x0, y0, x1, y1] };
}

// ---------------------------------------------------------------- paper
function makeGrain(seed, base, fiber, dots, size = 512) {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'); const R = rng(seed);
  g.fillStyle = base; g.fillRect(0, 0, size, size);
  for (let i = 0; i < dots; i++) { const v = R() < .5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},${R() * .05})`; g.fillRect(R() * size, R() * size, 1 + R() * 1.5, 1 + R() * 1.5); }
  g.lineCap = 'round';
  for (let i = 0; i < fiber; i++) { const x = R() * size, y = R() * size, a = R() * Math.PI * 2, l = 6 + R() * 26; g.strokeStyle = `rgba(90,70,40,${.025 + R() * .05})`; g.lineWidth = .5 + R() * .7; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + 1) * l * .5, y + Math.sin(a + 1) * l * .5, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  return c;
}

// ---------------------------------------------------------------- styles
// Each style turns prepared strokes into an ordered list of marks:
//   { phase, dur, gap, draw(ctx, p) }  — draw is pure in p (0..1), so p=1 is the finished mark.
const STYLES = {};

// 1. Pencil & watercolour: pencil underdrawing -> washes light to dark -> nib line
STYLES.wash = {
  name: 'Pencil & watercolour', dark: false,
  grain: () => makeGrain(7, '#f5f0e4', 900, 9000),
  background(g, w, h) { g.fillStyle = g.createPattern(this._grain || (this._grain = this.grain()), 'repeat'); g.fillRect(0, 0, w, h); vignette(g, w, h, 'rgba(120,95,60,.16)'); },
  build(S, R) {
    const m = [];
    for (const s of S) {
      const path = s.path, seed = R() * 1e9 | 0;
      m.push({ phase: 'pencil underdrawing', dur: clamp(path.len / 700, .18, 1.3), gap: .05 + R() * .12, draw: (g, p) => pencil(g, path, p, seed) });
    }
    m[m.length - 1].gap = .7;
    const area = s => s.closed ? (s.box[2] - s.box[0]) * (s.box[3] - s.box[1]) : 0;
    const washes = [...S].sort((a, b) => (area(b) > 60000) - (area(a) > 60000) || lum(b.col) - lum(a.col)); // big grounds first, then light to dark
    for (const s of washes) {
      const w = s.closed ? washBlob(s, R) : washBand(s, R);
      m.push({ phase: 'washes, light to dark', dur: clamp(s.path.len / 520, .35, 1.8), gap: .1 + R() * .15, draw: w });
    }
    m[m.length - 1].gap = .6;
    for (const s of S) {
      const path = s.path, col = shade(s.col, -.45 - (1 - lum(s.col)) * .2);
      m.push({ phase: 'nib line', dur: clamp(path.len / 900, .15, 1), gap: .04 + R() * .08, draw: (g, p) => nib(g, path, p, col, 2.4) });
    }
    return m;
  },
  preview(g, path, col) { g.strokeStyle = 'rgba(50,48,58,.7)'; g.lineWidth = 1.6; g.beginPath(); path.trace(g, path.len); g.stroke(); }
};

function pencil(g, path, p, seed) {
  const R = rng(seed); const l = path.len * easeInOut(p);
  g.lineCap = 'round'; g.lineJoin = 'round';
  g.strokeStyle = 'rgba(52,50,62,.55)'; g.lineWidth = 1.5; g.beginPath(); path.trace(g, l); g.stroke();
  g.save(); g.translate((R() - .5) * 1.6, (R() - .5) * 1.6); g.strokeStyle = 'rgba(52,50,62,.22)'; g.lineWidth = .9; g.beginPath(); path.trace(g, l * (.92 + R() * .08)); g.stroke(); g.restore();
}

function nib(g, path, p, col, w) {
  const l = path.len * easeInOut(p); const [k, h] = path.head(l); const pts = path.p; const n = path.p.length;
  g.strokeStyle = col; g.lineCap = 'round';
  for (let i = 1; i <= k + 1 && i < n; i++) {
    const a = pts[i - 1], b = i <= k ? pts[i] : h; const s = path.L[i - 1] / Math.max(1, path.len);
    g.lineWidth = w * (.35 + .65 * Math.pow(Math.sin(Math.PI * clamp(s * 1.05 + .02)), .6)); g.globalAlpha = .82;
    g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke();
  }
  g.globalAlpha = 1;
}

function washBlob(s, R) {
  const pts = s.path.p; const cx = (s.box[0] + s.box[2]) / 2, cy = (s.box[1] + s.box[3]) / 2;
  const off = [(R() - .5) * 8, (R() - .5) * 8];                // washes never quite fill the pencil line
  const layers = []; const dark = 1 - lum(s.col);
  for (let k = 0; k < 6; k++) {
    const ph = R() * 10, amp = 2 + R() * 4;
    layers.push(pts.filter((_, i) => i % 2 === 0).map(([x, y], i) => {
      const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy) || 1; const wob = Math.sin(i * .21 + ph) * amp + (R() - .5) * 3.5;
      const shrink = .96 + R() * .03; return [cx + dx * shrink + dx / d * wob + off[0], cy + dy * shrink + dy / d * wob + off[1]];
    }));
  }
  const o = pts[0]; let maxR = 0; for (const [x, y] of pts) maxR = Math.max(maxR, Math.hypot(x - o[0], y - o[1])); maxR += 30;
  const a = .1 - dark * .035; const big = (s.box[2] - s.box[0]) * (s.box[3] - s.box[1]) > 60000;
  return (g, p) => {
    g.save(); if (p < 1) { g.beginPath(); g.arc(o[0], o[1], maxR * easeOut(p), 0, Math.PI * 2); g.clip(); }
    g.globalCompositeOperation = big ? 'multiply' : 'source-over';
    for (const L of layers) { g.fillStyle = rgba(s.col, a); g.beginPath(); L.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill(); }
    g.strokeStyle = rgba(s.col, .22); g.lineWidth = 1.6; g.beginPath(); layers[0].forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.stroke();
    g.restore();
  };
}

function washBand(s, R) {
  const path = s.path; const bands = [];
  for (let k = 0; k < 5; k++) { const ox = (R() - .5) * 5, oy = (R() - .5) * 5; bands.push({ ox, oy, w: 12 + R() * 12 }); }
  const a = .11 - (1 - lum(s.col)) * .04;
  return (g, p) => {
    g.save(); g.globalCompositeOperation = 'multiply'; g.lineCap = 'round'; g.lineJoin = 'round';
    const l = path.len * easeOut(p);
    for (const b of bands) { g.save(); g.translate(b.ox, b.oy); g.strokeStyle = rgba(s.col, a); g.lineWidth = b.w; g.beginPath(); path.trace(g, l); g.stroke(); g.restore(); }
    g.restore();
  };
}

function vignette(g, w, h, col) { const r = g.createRadialGradient(w / 2, h / 2, Math.min(w, h) * .35, w / 2, h / 2, Math.max(w, h) * .75); r.addColorStop(0, 'rgba(0,0,0,0)'); r.addColorStop(1, col); g.fillStyle = r; g.fillRect(0, 0, w, h); }

// 2. Pixel art: line art -> flat colour -> highlights, cells pop onto a fixed grid
const CELL = 16;
const PICO = ['#1d2b53', '#7e2553', '#008751', '#ab5236', '#5f574f', '#c2c3c7', '#fff1e8', '#ff004d', '#ffa300', '#ffec27', '#00e436', '#29adff', '#83769c', '#ff77a8', '#ffccaa', '#000000'];
const PICO_DARK = { '#ff004d': '#7e2553', '#ffa300': '#ab5236', '#ffec27': '#ffa300', '#00e436': '#008751', '#29adff': '#1d2b53', '#ff77a8': '#7e2553', '#83769c': '#5f574f', '#c2c3c7': '#83769c', '#fff1e8': '#c2c3c7', '#008751': '#1d2b53', '#ab5236': '#5f574f', '#000000': '#000000', '#5f574f': '#000000', '#7e2553': '#000000', '#1d2b53': '#000000', '#ffccaa': '#ab5236' };
const PICO_LIGHT = { '#ff004d': '#ff77a8', '#ffa300': '#ffec27', '#ffec27': '#fff1e8', '#00e436': '#ffec27', '#29adff': '#c2c3c7', '#ff77a8': '#ffccaa', '#83769c': '#c2c3c7', '#008751': '#00e436', '#ab5236': '#ffa300', '#7e2553': '#ff77a8', '#1d2b53': '#29adff', '#5f574f': '#83769c', '#c2c3c7': '#fff1e8', '#fff1e8': '#fff1e8', '#000000': '#5f574f', '#ffccaa': '#fff1e8' };
const TO_PICO = { '#2b2d42': '#c2c3c7', '#e4572e': '#ff004d', '#f3a712': '#ffa300', '#f6d55c': '#ffec27', '#9bc53d': '#00e436', '#3f8f6b': '#008751', '#3a86ff': '#29adff', '#8ecae6': '#fff1e8', '#ff70a6': '#ff77a8', '#8e7dbe': '#83769c' };
function nearestPico(h) { return TO_PICO[h] || '#fff1e8'; }
STYLES.pixel = {
  name: 'Pixel art', dark: true,
  background(g, w, h, T) {
    g.fillStyle = '#141a33'; g.fillRect(0, 0, w, h);
    g.save(); g.setTransform(T.a, 0, 0, T.a, T.x, T.y); g.strokeStyle = 'rgba(120,140,220,.07)'; g.lineWidth = 1 / T.a;
    g.beginPath(); for (let x = 0; x <= W; x += CELL) { g.moveTo(x, 0); g.lineTo(x, H); } for (let y = 0; y <= H; y += CELL) { g.moveTo(0, y); g.lineTo(W, y); } g.stroke(); g.restore();
    vignette(g, w, h, 'rgba(0,0,0,.45)');
  },
  build(S, R) {
    const m = []; const fills = []; const outlines = [];
    S.forEach((s, si) => {
      const base = nearestPico(s.col); const outline = s.closed ? (PICO_DARK[base] || '#000000') : base;
      const cells = []; const seen = new Set(); let prev = null;
      for (const [x, y] of s.path.p) {
        const c = [Math.floor(x / CELL), Math.floor(y / CELL)];
        if (prev) { // bresenham between cells so lines stay 1-cell connected
          let [x0, y0] = prev; const [x1, y1] = c; const dx = Math.abs(x1 - x0), dy = -Math.abs(y1 - y0), sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1; let e = dx + dy;
          while (true) { const k = x0 + ',' + y0; if (!seen.has(k)) { seen.add(k); cells.push([x0, y0]); } if (x0 === x1 && y0 === y1) break; const e2 = 2 * e; if (e2 >= dy) { e += dy; x0 += sx; } if (e2 <= dx) { e += dx; y0 += sy; } }
        } else { seen.add(c.join()); cells.push(c); }
        prev = c;
      }
      outlines.push({ i: si, cells });
      m.push({ phase: 'line art', dur: clamp(cells.length * .02, .15, 1.2), gap: .05 + R() * .08, draw: pixelCells(cells.map(c => [...c, outline])) });
      if (s.closed) {
        const poly = s.path.p; const inner = []; const hl = [];
        for (let cy = Math.floor(s.box[1] / CELL); cy <= Math.floor(s.box[3] / CELL); cy++) for (let cx = Math.floor(s.box[0] / CELL); cx <= Math.floor(s.box[2] / CELL); cx++) {
          if (seen.has(cx + ',' + cy)) continue; if (!inPoly((cx + .5) * CELL, (cy + .5) * CELL, poly)) continue; inner.push([cx, cy, base]);
        }
        const innerSet = new Set(inner.map(c => c[0] + ',' + c[1]));
        for (const [cx, cy] of inner) if (!innerSet.has(cx + ',' + (cy - 1)) && innerSet.has(cx + ',' + (cy + 1))) hl.push([cx, cy, PICO_LIGHT[base] || '#fff1e8']);
        fills.push({ i: si, inner, hl });
      }
    });
    m[m.length - 1].gap = .5;
    // painter's order: a later stroke owns a cell, so earlier fills and highlights skip it
    const owner = new Map(); for (const o of outlines) for (const [x, y] of o.cells) owner.set(x + ',' + y, o.i); for (const f of fills) for (const [x, y] of f.inner) { const key = x + ',' + y; if (!(owner.get(key) > f.i)) owner.set(key, f.i); }
    for (const o of outlines) for (const [x, y] of o.cells) { const key = x + ',' + y; if (owner.get(key) < o.i) owner.set(key, o.i); }
    const mine = (f, arr) => arr.filter(([x, y]) => owner.get(x + ',' + y) === f.i);
    for (const f of fills) { const c = mine(f, f.inner); if (c.length) m.push({ phase: 'flat colour', dur: clamp(c.length * .006, .2, 1.1), gap: .06, draw: pixelCells(c, .5) }); }
    if (m.length) m[m.length - 1].gap = .4;
    for (const f of fills) { const c = mine(f, f.hl); if (c.length) m.push({ phase: 'highlights', dur: clamp(c.length * .03, .12, .6), gap: .04, draw: pixelCells(c) }); }
    return m;
  },
  preview(g, path, col) { g.strokeStyle = nearestPico(col); g.lineWidth = CELL * .6; g.lineCap = 'square'; g.beginPath(); path.trace(g, path.len); g.stroke(); }
};
function inPoly(x, y, p) { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) { if (((p[i][1] > y) !== (p[j][1] > y)) && (x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0])) c = !c; } return c; }
function pixelCells(cells, pop = 2.5) {
  const n = cells.length;
  return (g, p) => {
    for (let i = 0; i < n; i++) {
      const ti = i / n * .9; const k = p >= 1 ? 1 : clamp((p - ti) / (.1 * pop / 2.5 + .02)); if (k <= 0) break;
      const s = (p >= 1 ? 1 : easeOutBack(k)) * (CELL - 1); const [cx, cy, col] = cells[i];
      g.fillStyle = col; g.fillRect((cx + .5) * CELL - s / 2, (cy + .5) * CELL - s / 2, s, s);
    }
  };
}

// 3. Sumi-e: one loaded brush; width from speed, bristles run dry, the seal lands last
STYLES.sumi = {
  name: 'Sumi-e ink', dark: false,
  grain: () => makeGrain(11, '#efe5cf', 2600, 6000),
  background(g, w, h) { g.fillStyle = g.createPattern(this._grain || (this._grain = this.grain()), 'repeat'); g.fillRect(0, 0, w, h); vignette(g, w, h, 'rgba(110,80,40,.2)'); },
  build(S, R) {
    const m = [];
    const ordered = [...S].sort((a, b) => lum(b.col) - lum(a.col)); // pale ink first, black last
    let bx0 = 1e9, by1 = 0, bx1 = 0;
    for (const s of ordered) {
      const tone = clamp(.12 + (1 - lum(s.col)) * .9, .18, .95);
      m.push({ phase: tone > .6 ? 'dark ink' : 'pale ink', dur: clamp(s.path.len / 650, .25, 1.6), gap: .12 + R() * .2, draw: brush(s, R, tone) });
      bx0 = Math.min(bx0, s.box[0]); bx1 = Math.max(bx1, s.box[2]); by1 = Math.max(by1, s.box[3]);
    }
    const sx = clamp(bx1 + 40, 120, W - 110), sy = clamp(by1 - 70, 120, H - 110);
    m[m.length - 1].gap = .5;
    m.push({ phase: 'seal', dur: .45, gap: 0, draw: seal(sx, sy, 62, R() * 1e9 | 0) });
    return m;
  },
  preview(g, path) { g.strokeStyle = 'rgba(20,18,16,.8)'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); path.trace(g, path.len); g.stroke(); }
};
function brush(s, R, tone) {
  const pts = s.path.p, n = pts.length; const base = 9 + R() * 8 + (1 - lum(s.col)) * 8;
  // speed from timestamps: slow = heavy
  const sp = pts.map((p, i) => { const a = pts[Math.max(0, i - 2)], b = pts[Math.min(n - 1, i + 2)]; const dt = Math.max(1e-3, b[2] - a[2]); return Math.hypot(b[0] - a[0], b[1] - a[1]) / dt; });
  const sorted = [...sp].sort((a, b) => a - b); const med = sorted[sorted.length >> 1] || 1;
  const wid = pts.map((p, i) => { const s01 = s.path.L[i] / Math.max(1, s.path.len); const press = Math.pow(Math.sin(Math.PI * clamp(s01 * .96 + .04)), .45); const v = clamp(1.25 - .5 * sp[i] / med, .45, 1.25); return base * press * v; });
  const nrm = pts.map((p, i) => { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)]; const dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1; return [-dy / d, dx / d]; });
  const NB = 11; const bristles = []; for (let k = 0; k < NB; k++) bristles.push({ o: (k / (NB - 1) - .5) * 2 * (.85 + R() * .2), dry: .55 + R() * .9, seed: R() * 1e9 | 0 });
  const ink = `rgba(18,16,14,`;
  const rib = (g, k, scale, alpha) => {
    g.fillStyle = ink + alpha * tone + ')'; g.beginPath();
    for (let i = 0; i <= k; i++) g.lineTo(pts[i][0] + nrm[i][0] * wid[i] * scale, pts[i][1] + nrm[i][1] * wid[i] * scale);
    for (let i = k; i >= 0; i--) g.lineTo(pts[i][0] - nrm[i][0] * wid[i] * scale, pts[i][1] - nrm[i][1] * wid[i] * scale);
    g.closePath(); g.fill();
  };
  return (g, p) => {
    const k = Math.max(1, Math.floor((n - 1) * clamp(p)));
    g.save(); g.globalCompositeOperation = 'multiply';
    rib(g, k, .75, .07); rib(g, k, .5, .38);
    g.lineCap = 'round';
    for (const b of bristles) {
      const Rb = rng(b.seed); g.lineWidth = Math.max(.8, base / NB * 1.7);
      let open = false, chunk = 0;
      for (let i = 1; i <= k; i++) {
        const s01 = s.path.L[i] / Math.max(1, s.path.len); const load = clamp(1 - s01 * b.dry * .9 + .15);
        const dryGap = Rb() > load * 1.35;
        if (i % 6 === 1 || dryGap) { if (open) { g.stroke(); open = false; } if (dryGap) continue; g.strokeStyle = ink + (load * .55 * tone) + ')'; g.beginPath(); const q = pts[i - 1]; g.moveTo(q[0] + nrm[i - 1][0] * wid[i - 1] * .5 * b.o, q[1] + nrm[i - 1][1] * wid[i - 1] * .5 * b.o); open = true; }
        const q = pts[i]; g.lineTo(q[0] + nrm[i][0] * wid[i] * .5 * b.o, q[1] + nrm[i][1] * wid[i] * .5 * b.o); chunk++;
      }
      if (open) g.stroke();
    }
    g.restore();
  };
}
function seal(x, y, s, seed) {
  const R = rng(seed); const cuts = []; for (let i = 0; i < 7; i++) { const vertical = R() < .5; const a = R() * .7 + .15, b = R() * .7 + .15, c = R() * .5 + .3; cuts.push(vertical ? [a, b - c / 2, a, b + c / 2] : [a - c / 2, b, a + c / 2, b]); }
  const edge = []; for (let i = 0; i < 24; i++) edge.push((R() - .5) * 2.2);
  return (g, p) => {
    const k = easeOut(clamp(p)); const sc = 1.6 - .6 * k; g.save(); g.translate(x, y); g.scale(sc, sc); g.rotate((1 - k) * .3 - .04); g.globalAlpha = k * .92;
    g.fillStyle = '#b7271d'; g.beginPath();
    for (let i = 0; i < 24; i++) { const side = i / 6 | 0, f = (i % 6) / 6; const e = edge[i]; const P = [[-s / 2 + f * s, -s / 2 + e], [s / 2 + e, -s / 2 + f * s], [s / 2 - f * s, s / 2 + e], [-s / 2 + e, s / 2 - f * s]][side]; g.lineTo(P[0], P[1]); }
    g.closePath(); g.fill();
    g.strokeStyle = '#f1e6cf'; g.lineWidth = 5; g.lineCap = 'square';
    for (const [a, b, c, d] of cuts) { g.beginPath(); g.moveTo(-s / 2 + a * s * .8 + s * .1, -s / 2 + b * s * .8 + s * .1); g.lineTo(-s / 2 + c * s * .8 + s * .1, -s / 2 + d * s * .8 + s * .1); g.stroke(); }
    g.restore();
  };
}

// 4. Neon: glow tubes for projection walls; a spark rides the pen tip
STYLES.neon = {
  name: 'Neon wall', dark: true,
  background(g, w, h) {
    g.fillStyle = '#0a0812'; g.fillRect(0, 0, w, h);
    const r = g.createRadialGradient(w * .5, h * .45, 0, w * .5, h * .45, Math.max(w, h) * .7); r.addColorStop(0, 'rgba(70,40,120,.35)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);
    g.fillStyle = g.createPattern(this._grain || (this._grain = makeBricks()), 'repeat'); g.fillRect(0, 0, w, h);
  },
  build(S, R) {
    return S.map(s => { const col = neonCol(s.col); return { phase: 'light it up', dur: clamp(s.path.len / 1100, .15, 1.2), gap: .05 + R() * .1, draw: (g, p) => neon(g, s.path, p, col) }; });
  },
  preview(g, path, col) { neon(g, path, 1, neonCol(col)); }
};
function neonCol(h) { return lum(h) < .3 ? '#c9b8ff' : shade(h, .15); }
function makeBricks() { const c = document.createElement('canvas'); c.width = 240; c.height = 120; const g = c.getContext('2d'); g.strokeStyle = 'rgba(255,255,255,.025)'; g.lineWidth = 2; for (let r = 0; r < 4; r++) { const y = r * 30; g.beginPath(); g.moveTo(0, y); g.lineTo(240, y); g.stroke(); for (let x = (r % 2) * 40; x < 240; x += 80) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 30); g.stroke(); } } return c; }
function neon(g, path, p, col) {
  const l = path.len * easeInOut(clamp(p));
  g.save(); g.globalCompositeOperation = 'lighter'; g.lineCap = 'round'; g.lineJoin = 'round';
  g.shadowColor = col; g.shadowBlur = 28; g.strokeStyle = rgba2(col, .22); g.lineWidth = 16; g.beginPath(); let h = path.trace(g, l); g.stroke();
  g.shadowBlur = 10; g.strokeStyle = rgba2(col, .75); g.lineWidth = 6; g.beginPath(); path.trace(g, l); g.stroke();
  g.shadowBlur = 0; g.strokeStyle = 'rgba(255,255,255,.85)'; g.lineWidth = 1.8; g.beginPath(); path.trace(g, l); g.stroke();
  if (p < 1) { const r = g.createRadialGradient(h[0], h[1], 0, h[0], h[1], 34); r.addColorStop(0, 'rgba(255,255,255,.95)'); r.addColorStop(.25, rgba2(col, .6)); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.beginPath(); g.arc(h[0], h[1], 34, 0, Math.PI * 2); g.fill(); }
  g.restore();
}
function rgba2(c, a) { if (c[0] === '#') return rgba(c, a); return c.replace('rgb(', 'rgba(').replace(')', `,${a})`); }

const ORDER = ['wash', 'pixel', 'sumi', 'neon'];

// ---------------------------------------------------------------- sample doodle (deterministic)
function sampleDoodle(seed = 3) {
  const R = rng(seed); const out = [];
  const add = (pts, col) => {
    // wobble like a hand and give it a hand's pace: slow at the ends, fast in the middle
    const ph = R() * 9, amp = 1.2 + R() * 1.6; let L = 0; const n = pts.length; const lens = [0];
    for (let i = 1; i < n; i++) { L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); lens.push(L); }
    let t = 0; const res = [];
    for (let i = 0; i < n; i++) { const s = lens[i] / (L || 1); if (i) t += (lens[i] - lens[i - 1]) / (300 + 900 * Math.sin(Math.PI * s)); res.push([pts[i][0] + Math.sin(i * .17 + ph) * amp, pts[i][1] + Math.cos(i * .13 + ph) * amp, t]); }
    out.push({ pts: res, col });
  };
  const circle = (cx, cy, rx, ry, a0 = -Math.PI / 2, turns = 1.04, f = r => 1) => { const p = []; for (let i = 0; i <= 90; i++) { const a = a0 + i / 90 * Math.PI * 2 * turns; p.push([cx + Math.cos(a) * rx * f(a), cy + Math.sin(a) * ry * f(a)]); } return p; };
  const curve = (pts, n = 40) => { const p = []; for (let s = 0; s < pts.length - 1; s++) for (let i = 0; i < n; i++) { const t = i / n; const a = pts[Math.max(0, s - 1)], b = pts[s], c = pts[s + 1], d = pts[Math.min(pts.length - 1, s + 2)]; p.push([cr(a[0], b[0], c[0], d[0], t), cr(a[1], b[1], c[1], d[1], t)]); } p.push(pts[pts.length - 1]); return p; };
  const cr = (a, b, c, d, t) => .5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t * t * t);
  const rect = (x0, y0, x1, y1) => curve([[x0, y0], [x1, y0 + 2], [x1 - 1, y1], [x0 + 2, y1 - 1], [x0, y0 + 3]], 18);
  // sky
  add(circle(1270, 220, 92, 92), 3);
  for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2 + .2; add([[1270 + Math.cos(a) * 124, 220 + Math.sin(a) * 124], [1270 + Math.cos(a) * 170, 220 + Math.sin(a) * 170]].flatMap((p, j, arr) => j ? Array.from({ length: 10 }, (_, k) => [lerp(arr[0][0], p[0], (k + 1) / 10), lerp(arr[0][1], p[1], (k + 1) / 10)]) : [p]), 2); }
  add(circle(430, 210, 150, 62, Math.PI, 1.03, a => 1 + .22 * Math.abs(Math.sin(a * 3.5))), 7);
  // hills
  add(curve([[-260, 660], [-30, 640], [300, 520], [700, 600], [1050, 500], [1400, 560], [1640, 520], [1860, 540], [1860, 1120], [-260, 1120], [-260, 665]], 30), 5);
  add(curve([[-260, 850], [-30, 820], [400, 700], [900, 780], [1300, 720], [1640, 760], [1860, 780], [1860, 1120], [-260, 1120], [-260, 855]], 30), 4);
  // house
  add(rect(1000, 470, 1210, 640), 1);
  add(curve([[980, 474], [1105, 372], [1230, 474], [985, 476]], 24), 9);
  add(rect(1030, 505, 1078, 553), 7);
  add(rect(1124, 560, 1170, 640), 0);
  // flowers
  const fl = [[300, 900, 160, 8], [470, 930, 210, 1], [640, 905, 150, 9]];
  for (const [x, y, h, c] of fl) {
    add(curve([[x, y], [x - 12, y - h * .5], [x + 6, y - h]], 30), 5);
    add(curve([[x - 6, y - h * .35], [x - 60, y - h * .5], [x - 92, y - h * .3], [x - 50, y - h * .22], [x - 6, y - h * .33]], 14), 4);
    const cx = x + 6, cy = y - h - 46;
    for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2 + .3; add(circle(cx + Math.cos(a) * 34, cy + Math.sin(a) * 34, 26, 17, a + Math.PI / 2, 1.04).map(([px, py]) => { const dx = px - (cx + Math.cos(a) * 34), dy = py - (cy + Math.sin(a) * 34); return [cx + Math.cos(a) * 34 + dx * Math.cos(a) - dy * Math.sin(a) * 1, cy + Math.sin(a) * 34 + dx * Math.sin(a) + dy * Math.cos(a)]; }), c); }
    add(circle(cx, cy, 20, 20), 2);
  }
  // birds
  for (const [x, y, s] of [[640, 300, 1], [730, 250, .8], [790, 330, .7]]) add(curve([[x - 34 * s, y - 10 * s], [x - 14 * s, y - 16 * s], [x, y], [x + 16 * s, y - 18 * s], [x + 38 * s, y - 8 * s]], 10), 0);
  return out;
}

// ---------------------------------------------------------------- app
const cvs = document.getElementById('c'); const ctx = cvs.getContext('2d');
const committed = document.createElement('canvas'); const cctx = committed.getContext('2d');
const $ = id => document.getElementById(id);
let dpr = 1, T = { a: 1, x: 0, y: 0 }; // sheet -> device pixels
let styleKey = ORDER.includes(qs.get('style')) ? qs.get('style') : 'wash';
let strokes = [], score = null, marks = [], total = 0, t = 0, k = 0, lastT = -1, dirty = true;
let mode = 'draw', playing = false, curStroke = null, lastInput = performance.now(), colIdx = 0, rec = null, loops = 0;

function resize() {
  dpr = Math.min(2, window.devicePixelRatio || 1); cvs.width = committed.width = Math.round(innerWidth * dpr); cvs.height = committed.height = Math.round(innerHeight * dpr);
  const a = Math.min(cvs.width / W, cvs.height / H) * .94; T = { a, x: (cvs.width - W * a) / 2, y: (cvs.height - H * a) / 2 }; dirty = true;
}
addEventListener('resize', resize); resize();

function rebuild() {
  const st = STYLES[styleKey]; const R = rng(1234 + strokes.length * 7);
  const S = strokes.filter(s => s.pts.length > 1).map(prepare);
  marks = S.length ? st.build(S, R) : [];
  let sum = 0; for (const m of marks) sum += m.dur + m.gap; const f = sum > MAXLEN ? MAXLEN / sum : 1;
  let time = .5; for (const m of marks) { m.dur = Math.max(.06, m.dur * f); m.gap *= f; m.start = time; m.end = time + m.dur; time = m.end + m.gap; }
  total = time + 2.2; dirty = true;
  document.body.classList.toggle('dark', st.dark); $('styleName').textContent = st.name;
}

function resetCommitted() { cctx.setTransform(1, 0, 0, 1, 0, 0); STYLES[styleKey].background(cctx, committed.width, committed.height, T); k = 0; dirty = false; }
function sheet(g) { g.setTransform(T.a, 0, 0, T.a, T.x, T.y); }

function render() {
  if (dirty || t < lastT) resetCommitted();
  while (k < marks.length && marks[k].end <= t) { cctx.save(); sheet(cctx); marks[k].draw(cctx, 1); cctx.restore(); k++; }
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(committed, 0, 0);
  let phase = '';
  if (k < marks.length && marks[k].start < t) { ctx.save(); sheet(ctx); marks[k].draw(ctx, (t - marks[k].start) / marks[k].dur); ctx.restore(); phase = marks[k].phase; }
  else if (k < marks.length && k > 0) phase = marks[k - 1].phase;
  if (curStroke && curStroke.pts.length > 1) { ctx.save(); sheet(ctx); const pr = prepare(curStroke); STYLES[styleKey].preview(ctx, pr.path, pr.col); ctx.restore(); }
  lastT = t;
  $('phase').textContent = mode === 'replay' ? (t >= (marks.at(-1)?.end ?? 0) ? 'finished' : phase) : (strokes.length ? '' : 'draw something');
  $('scrub').value = total ? Math.round(t / total * 1000) : 0; $('time').textContent = t.toFixed(1) + 's';
}

let prev = performance.now();
function frame(now) {
  const dt = Math.min(.05, (now - prev) / 1000); prev = now;
  if (mode === 'replay' && playing) {
    t += dt;
    if (t >= total) {
      if (rec) stopRec();
      if (DEMO) { loops++; styleKey = ORDER[(ORDER.indexOf(styleKey) + 1) % ORDER.length]; rebuild(); t = 0; }
      else { t = total; playing = false; setMode('draw'); }
    }
  }
  if (mode === 'draw' && !DEMO && strokes.length && !curStroke && (now - lastInput) / 1000 > IDLE && !shownFinal) { shownFinal = true; replay(); }
  render(); syncButtons(); requestAnimationFrame(frame);
}
let shownFinal = true;

function setMode(m) { mode = m; if (m === 'draw') { t = total; } }
function replay() { if (!marks.length) return; mode = 'replay'; t = 0; playing = true; }
function syncButtons() {
  document.querySelector('[data-act=draw]').classList.toggle('on', mode === 'draw');
  const pb = document.querySelector('[data-act=play]'); pb.classList.toggle('on', mode === 'replay' && playing); pb.textContent = mode === 'replay' && playing ? 'Pause' : 'Replay';
  document.querySelector('[data-act=rec]').classList.toggle('on', !!rec);
}

// input
function toSheet(e) { const x = (e.clientX * dpr - T.x) / T.a, y = (e.clientY * dpr - T.y) / T.a; return [x, y, performance.now() / 1000]; }
cvs.addEventListener('pointerdown', e => {
  if (rec) return; cvs.setPointerCapture(e.pointerId); lastInput = performance.now();
  if (mode !== 'draw') { setMode('draw'); playing = false; }
  curStroke = { pts: [toSheet(e)], col: colIdx };
});
cvs.addEventListener('pointermove', e => { if (!curStroke) return; lastInput = performance.now(); const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [e]; for (const ev of evs) curStroke.pts.push(toSheet(ev)); });
const end = () => { if (!curStroke) return; if (curStroke.pts.length > 2) { strokes.push(curStroke); rebuild(); t = total; shownFinal = false; } curStroke = null; lastInput = performance.now(); };
cvs.addEventListener('pointerup', end); cvs.addEventListener('pointercancel', end);

function act(a) {
  if (a === 'draw') { setMode('draw'); playing = false; }
  if (a === 'play') { if (mode === 'replay') { playing = !playing; if (t >= total) t = 0; } else replay(); }
  if (a === 'style') { styleKey = ORDER[(ORDER.indexOf(styleKey) + 1) % ORDER.length]; rebuild(); if (mode === 'draw') t = total; }
  if (a === 'sample') { strokes = sampleDoodle(3 + (Date.now() & 7) * 0); rebuild(); replay(); }
  if (a === 'clear') { strokes = []; rebuild(); setMode('draw'); playing = false; }
  if (a === 'undo') { strokes.pop(); rebuild(); setMode('draw'); }
  if (a === 'rec') { rec ? stopRec() : startRec(); }
  if (a === 'help') $('help').hidden = !$('help').hidden;
  if (a === 'full') { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.(); }
}
document.addEventListener('click', e => { const b = e.target.closest('[data-act]'); if (b) act(b.dataset.act); });
$('scrub').addEventListener('input', e => { if (mode !== 'replay') mode = 'replay'; playing = false; t = e.target.value / 1000 * total; });
addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT') return;
  const m = { d: 'draw', ' ': 'play', s: 'sample', c: 'clear', z: 'undo', r: 'rec', h: 'help', f: 'full' }[e.key.toLowerCase()];
  if (m) { e.preventDefault(); act(m); }
  if ('1234'.includes(e.key) && e.key !== '') { styleKey = ORDER[+e.key - 1]; rebuild(); if (mode === 'draw') t = total; }
});

// swatches
const sw = $('swatches');
PALETTE.forEach((c, i) => { const b = document.createElement('button'); b.style.background = c; b.title = c; b.onclick = () => { colIdx = i; [...sw.children].forEach((x, j) => x.classList.toggle('on', j === i)); }; sw.appendChild(b); });
sw.children[0].classList.add('on');

// recording: the canvas itself, from frame 0, as WebM
function startRec() {
  if (!marks.length || !window.MediaRecorder) return;
  const stream = cvs.captureStream(60); const mime = ['video/webm;codecs=vp9', 'video/webm'].find(m => MediaRecorder.isTypeSupported(m));
  const chunks = []; rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 12e6 });
  rec.ondataavailable = e => e.data.size && chunks.push(e.data);
  rec.onstop = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(chunks, { type: 'video/webm' })); a.download = `doodle-${styleKey}.webm`; a.click(); };
  rec.start(); mode = 'replay'; t = 0; playing = true;
}
function stopRec() { if (rec) { rec.stop(); rec = null; } }

// boot
if (DEMO) { document.querySelectorAll('.hud').forEach(h => h.classList.toggle('hidden', qs.get('hud') === '0')); strokes = sampleDoodle(3); rebuild(); mode = 'replay'; playing = true; t = Math.max(0, total * .8 - 4.6); }
else { rebuild(); if (qs.get('sample') !== '0') { strokes = sampleDoodle(3); rebuild(); replay(); } }
requestAnimationFrame(frame);
