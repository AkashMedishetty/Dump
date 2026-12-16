// theme.js — PhE (brand kit), PhE light, neutral 'gallery', and client themes from JSON.
// Exposes JS values + CSS vars (--kit-bg/ink/primary/accent/muted/font) and a logo that can be drawn,
// rendered as SVG, or sampled into points (works for the PhE mark and any client SVG).
// The PhE mark is drawn from the brand geometry (brand/logo-geom.js, copied from purplehat/brand) — never retraced.
import GEOM from './brand/logo-geom.js';

const KIT = new URL('./', import.meta.url).href;
export const BRAND = { violet: '#2A0D6E', blue: '#2563EB', white: '#F4F1EB', ink: '#1A1033' };

export const THEMES = {
  phe: { name: 'phe', label: 'PhE (night, projection-safe black)', colors: { bg: '#07060A', ink: BRAND.white, primary: BRAND.violet, accent: BRAND.blue, muted: '#8F87AA' }, font: { family: 'DM Sans' }, logo: { kind: 'phe' }, copy: {} },
  'phe-light': { name: 'phe-light', label: 'PhE (light)', colors: { bg: BRAND.white, ink: BRAND.violet, primary: BRAND.violet, accent: BRAND.blue, muted: '#7D7499' }, font: { family: 'DM Sans' }, logo: { kind: 'phe' }, copy: {} },
  gallery: { name: 'gallery', label: 'Gallery (neutral)', colors: { bg: '#0D0D0E', ink: '#ECEAE6', primary: '#2A2A2C', accent: '#C9B79C', muted: '#7A766F' }, font: { family: 'DM Sans' }, logo: { kind: 'none' }, copy: {} },
};

let dmSans = null;
function loadDMSans() {
  if (!dmSans) {
    const f = new FontFace('DM Sans', `url(${KIT}fonts/DMSans.ttf)`, { weight: '100 1000', style: 'normal' });
    document.fonts.add(f); dmSans = f.load().catch(e => console.warn('[kit/theme] DM Sans failed', e));
  }
  return dmSans;
}

const hexRgb = (c) => {
  c = String(c).trim();
  if (c[0] === '#') { let h = c.slice(1); if (h.length === 3) h = h.replace(/./g, '$&$&'); const n = parseInt(h.slice(0, 6), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
  const m = c.match(/[\d.]+/g); return m ? m.slice(0, 3).map(Number) : [0, 0, 0];
};

// PhE mark paths
const phePaths = () => GEOM.parts.map(p => ({ dot: p.kind === 'dot', path: new Path2D(p.fill) }));
let pheCache = null;
function pheSVG(color, dotColor) {
  const d = (dot) => GEOM.parts.filter(p => (p.kind === 'dot') === dot).map(p => p.fill).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${GEOM.width} ${GEOM.height}" role="img" aria-label="PurpleHat Events"><path fill="${color}" d="${d(false)}"/><path fill="${dotColor || color}" d="${d(true)}"/></svg>`;
}

/**
 * createTheme(initial = 'phe', { copy }) — initial: theme name, theme object, or URL of a client theme JSON.
 * copy: piece defaults for guest-facing strings (cta, title, payoff…); a client theme's copy overrides them.
 */
export function createTheme(initial = 'phe', { copy = {} } = {}) {
  const subs = [];
  const theme = { name: '', label: '', colors: {}, font: { family: 'DM Sans' }, copy: {}, logo: null, ready: null };
  let img = null, tintCache = new Map();

  theme.rgb = (k) => hexRgb(theme.colors[k] || k);
  theme.rgba = (k, a = 1) => { const [r, g, b] = theme.rgb(k); return `rgba(${r},${g},${b},${a})`; };
  theme.mix = (k1, k2, t) => { const a = theme.rgb(k1), b = theme.rgb(k2); return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(',')})`; };
  theme.fontCSS = (px, weight = 500) => `${weight} ${px}px "${theme.font.family}", "DM Sans", system-ui, sans-serif`;
  theme.onChange = (f) => (subs.push(f), f);

  async function apply(t, base) {
    t = JSON.parse(JSON.stringify(t));
    const res = (u) => u ? new URL(u, base || location.href).href : u;
    theme.name = t.name || 'client'; theme.label = t.label || t.name || 'Client';
    theme.colors = Object.assign({}, THEMES.phe.colors, t.colors || {});
    theme.font = Object.assign({ family: 'DM Sans' }, t.font || {});
    theme.copy = Object.assign({}, copy, t.copy || {});
    theme.def = t;
    const waits = [loadDMSans()];
    if (t.font && t.font.url) {
      const ff = new FontFace(t.font.family, `url(${res(t.font.url)})`, { weight: t.font.weight || '100 1000' });
      document.fonts.add(ff); waits.push(ff.load().catch(e => console.warn('[kit/theme] font failed', e)));
    }
    const lg = t.logo || {};
    img = null; tintCache = new Map();
    if (lg.kind === 'phe' || (!lg.kind && !lg.url && t.name?.startsWith('phe'))) theme.logo = makeLogo('phe');
    else if (lg.url) {
      img = new Image(); img.crossOrigin = 'anonymous'; img.src = res(lg.url);
      waits.push(img.decode().catch(() => console.warn('[kit/theme] logo failed', lg.url)));
      theme.logo = makeLogo('svg', res(lg.url));
    } else theme.logo = makeLogo('none');
    await Promise.all(waits);
    if (img && img.naturalWidth) theme.logo.aspect = img.naturalHeight / img.naturalWidth;
    const r = document.documentElement.style;
    for (const k of Object.keys(theme.colors)) r.setProperty('--kit-' + k, theme.colors[k]);
    r.setProperty('--kit-font', `"${theme.font.family}", "DM Sans", system-ui, sans-serif`);
    subs.forEach(f => f(theme));
    return theme;
  }

  function makeLogo(kind, url) {
    const L = { kind, url, aspect: kind === 'phe' ? GEOM.height / GEOM.width : 0.4 };
    /** draw(ctx, x, y, width, { color, dotColor, alpha, align:'left'|'center' }) — x,y = top-left (or centre with align) */
    L.draw = (ctx, x, y, w, o = {}) => {
      if (kind === 'none') return;
      const h = w * L.aspect; if (o.align === 'center') { x -= w / 2; y -= h / 2; }
      ctx.save(); ctx.globalAlpha *= o.alpha ?? 1;
      if (kind === 'phe') {
        pheCache = pheCache || phePaths();
        ctx.translate(x, y); ctx.scale(w / GEOM.width, w / GEOM.width);
        for (const p of pheCache) { ctx.fillStyle = p.dot ? (o.dotColor || o.color || theme.colors.ink) : (o.color || theme.colors.ink); ctx.fill(p.path); }
      } else if (img && img.naturalWidth) {
        const col = o.color; let src = img;
        if (col) { // tint a cached copy
          const key = col + '|' + Math.round(w);
          if (!tintCache.has(key)) { const c = document.createElement('canvas'); c.width = Math.ceil(w * 2); c.height = Math.ceil(h * 2); const g = c.getContext('2d'); g.drawImage(img, 0, 0, c.width, c.height); g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); tintCache.set(key, c); }
          src = tintCache.get(key);
        }
        ctx.drawImage(src, x, y, w, h);
      }
      ctx.restore();
    };
    /** SVG markup for DOM use (PhE recolourable; client logo as <img>) */
    L.html = (o = {}) => kind === 'phe' ? pheSVG(o.color || theme.colors.ink, o.dotColor) : kind === 'svg' ? `<img src="${url}" alt="" style="width:100%;height:auto;display:block">` : '';
    /**
     * points(n, { seed }) → [{ x, y, accent }] with x in 0..1 and y in 0..aspect (logo width = 1), evenly spread.
     * PhE: accent=true for the three dots. Returns [] for logo kind 'none'.
     */
    L.points = (n, { seed = 7 } = {}) => {
      if (kind === 'none' || n <= 0) return [];
      const R = 900, W = R, H = Math.ceil(R * L.aspect);
      const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { willReadFrequently: true });
      if (kind === 'phe') { pheCache = pheCache || phePaths(); g.scale(W / GEOM.width, W / GEOM.width); for (const p of pheCache) { g.fillStyle = p.dot ? '#00ff00' : '#ff0000'; g.fill(p.path); } }
      else if (img && img.naturalWidth) g.drawImage(img, 0, 0, W, H);
      const d = g.getImageData(0, 0, W, H).data;
      const inside = (x, y) => { x |= 0; y |= 0; if (x < 0 || y < 0 || x >= W || y >= H) return 0; const i = (y * W + x) * 4; return d[i + 3] > 127 ? (d[i + 1] > 127 && d[i] < 127 ? 2 : 1) : 0; };
      let area = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 127) area++;
      let a = (seed >>> 0) || 1; const rnd = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
      // hex lattice whose spacing is tuned so it yields just over n points (then trim the few extra evenly)
      const lattice = (s, jit) => { const o = []; let row = 0; for (let y = s / 2; y < H; y += s * 0.866, row++) for (let x = s / 2 + (row % 2) * s / 2; x < W; x += s) { const px = x + (jit ? (rnd() - 0.5) * s * 0.14 : 0), py = y + (jit ? (rnd() - 0.5) * s * 0.14 : 0), k = inside(px, py); if (k) o.push({ x: px / W, y: py / W, accent: k === 2 }); } return o; };
      let s = Math.sqrt(area / n / 0.866);
      for (let i = 0; i < 8; i++) { const c = lattice(s, false).length; if (c >= n && c < n * 1.03) break; s *= Math.sqrt(c / (n * 1.015)); }
      let out = lattice(s, true);
      if (out.length > n) { const step = out.length / (out.length - n); const drop = new Set(); for (let f = step / 2; f < out.length && drop.size < out.length - n; f += step) drop.add(Math.floor(f)); out = out.filter((_, i) => !drop.has(i)); }
      let guard = 0;
      while (out.length < n && guard++ < n * 50) { const px = rnd() * W, py = rnd() * H, k = inside(px, py); if (k) out.push({ x: px / W, y: py / W, accent: k === 2 }); }
      for (let i = out.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [out[i], out[j]] = [out[j], out[i]]; }
      return out.slice(0, n);
    };
    return L;
  }

  /** set(nameOrObjectOrUrl) → Promise<theme>. Names: 'phe', 'phe-light', 'gallery'. Strings ending in .json are fetched. */
  theme.set = async (t) => {
    if (typeof t === 'string' && THEMES[t]) return apply(THEMES[t]);
    if (typeof t === 'string' && /\.json($|\?)/.test(t)) {
      try { const url = new URL(t, location.href).href; const j = await (await fetch(url)).json(); return apply(j, url); }
      catch (e) { console.warn('[kit/theme] could not load', t, e); return apply(THEMES.phe); }
    }
    if (t && typeof t === 'object') return apply(t);
    return apply(THEMES.phe);
  };
  theme.list = () => Object.values(THEMES).map(t => ({ value: t.name, label: t.label }));
  theme.ready = theme.set(initial);
  return theme;
}
