// PhE social kit 2027 — layout primitives + slide templates.
// Brand primitives are imported read-only from brand/guidelines/src (never modified, never retraced).
import path from 'path';
import { fileURLToPath } from 'url';
import { C, mark, markInner, W as LW, H as LH, rng, f2, icon } from '../../brand/guidelines/src/lib.mjs';
import { PATTERNS } from '../../brand/guidelines/src/patterns.mjs';
import { ripple } from '../../brand/guidelines/src/print.mjs';
import { capsule } from '../../brand/guidelines/src/capsule.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const ROOT = path.resolve(HERE, '..');
export const PH = path.resolve(HERE, '../../brand');
const FONT = 'file://' + path.resolve(HERE, '../../brand/fonts/DMSans.ttf');
const PHOTO_DIR = path.resolve(HERE, '../../studio/public/purplehat/showreel');
export const photoURL = n => 'file://' + path.join(PHOTO_DIR, n + '.jpg');
export { C };

export const SITE = 'purplehatevents.in';
export const SIZES = {
  portrait: [1080, 1350], square: [1080, 1080], story: [1080, 1920],
  li: [1200, 1500], liland: [1200, 627],
};

// ------------------------------------------------------------------ text helpers
const escH = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
/** Rich text: "|" = line break, trailing "." becomes the brand's blue full stop, *x* = blue, _x_ = muted. */
export function rt(s, o = {}) {
  let h = escH(s);
  h = h.replace(/\*([^*]+)\*/g, '<span class="bl">$1</span>').replace(/_([^_]+)_/g, '<span class="mu">$1</span>');
  if (o.stop !== false) h = h.replace(/\.(\s*)$/, '<i class="stop"></i>$1').replace(/\.\|/g, '<i class="stop"></i>|');
  return h.split('|').join('<br>');
}

// ------------------------------------------------------------------ CSS
function css(w, h) {
  return `@font-face{font-family:'DMS';src:url('${FONT}');font-weight:100 1000}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:${w}px;height:${h}px;overflow:hidden}
body{font-family:'DMS',sans-serif;font-weight:500;color:${C.violet};-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision;font-variant-numeric:tabular-nums;position:relative}
.a{position:absolute}
.stop{display:inline-block;width:.18em;height:.18em;border-radius:50%;background:${C.blue};margin-left:.045em;vertical-align:baseline}
.bl{color:${C.blue}}.mu{color:${C.v400}}
.on-blue .bl{color:${C.warm}} .on-blue .stop{background:${C.warm}}
.lbl{font-size:22px;letter-spacing:.16em;text-transform:uppercase;font-weight:500;line-height:1}
.xl{font-size:178px;letter-spacing:-.055em;line-height:.88}
.d1{font-size:132px;letter-spacing:-.048em;line-height:.92}
.d2{font-size:100px;letter-spacing:-.042em;line-height:.96}
.d3{font-size:76px;letter-spacing:-.034em;line-height:1.0}
.d4{font-size:58px;letter-spacing:-.026em;line-height:1.06}
.b1{font-size:38px;letter-spacing:-.012em;line-height:1.3;font-weight:400}
.b2{font-size:31px;letter-spacing:-.006em;line-height:1.38;font-weight:400}
.b3{font-size:26px;letter-spacing:0;line-height:1.4;font-weight:400}
.ink{color:${C.ink}} .g{color:${C.g500}}
.rule{height:2px;background:${C.sand}}
.ph{background-size:cover;background-repeat:no-repeat}
svg{display:block}`;
}
export function page(w, h, bg, inner, extraCSS = '') {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css(w, h)}${extraCSS}</style></head><body style="background:${bg}">${inner}</body></html>`;
}

// ------------------------------------------------------------------ marks & chrome
export const logo = (x, y, width, o = {}) => `<div class="a" style="left:${x}px;top:${y}px">${mark({ width, color: o.color || C.violet, dot: o.dot || C.blue })}</div>`;
export const logoH = width => width * LH / LW;

/** Page indicator: n dots, the current one stretched into a capsule (the brand's place + person). */
export function pager(n, i, o = {}) {
  const col = o.color || C.violet, act = o.active || C.blue, d = 12, gap = 10, cw = 40;
  let s = '', x = 0;
  for (let k = 0; k < n; k++) {
    if (k === i) { s += `<rect x="${x}" y="0" width="${cw}" height="${d}" rx="${d / 2}" fill="${act}"/>`; x += cw + gap; }
    else { s += `<circle cx="${x + d / 2}" cy="${d / 2}" r="${d / 2 - 1.2}" fill="none" stroke="${col}" stroke-width="2.2"/>`; x += d + gap; }
  }
  return { svg: `<svg width="${x - gap}" height="${d}" viewBox="0 0 ${x - gap} ${d}">${s}</svg>`, w: x - gap };
}

/** Running header. left = series label, right = pager or text. */
export function header(S, o = {}) {
  const M = S.M, col = o.color || C.violet, y = o.y ?? 72;
  let s = `<div class="a lbl" style="left:${M}px;top:${y}px;color:${col};display:flex;align-items:center;gap:16px"><svg width="14" height="14"><circle cx="7" cy="7" r="7" fill="${o.dot || C.blue}"/></svg>${escH(o.left || '')}</div>`;
  if (o.n > 1) { const p = pager(o.n, o.i, { color: col, active: o.dot || C.blue }); s += `<div class="a" style="right:${M}px;top:${y + 5}px">${p.svg}</div>`; }
  else if (o.right) s += `<div class="a lbl" style="right:${M}px;top:${y}px;color:${col}">${escH(o.right)}</div>`;
  return s;
}
export function footer(S, o = {}) {
  const M = S.M, col = o.color || C.violet, y = S.h - (o.bottom ?? 72);
  const mw = o.mw || 118; let s = logo(M, y - logoH(mw), mw, { color: col, dot: o.dot || C.blue });
  const right = o.right ?? SITE;
  if (right) s += `<div class="a b3" style="right:${M}px;top:${y - 30}px;color:${col};font-weight:500;letter-spacing:.01em">${escH(right)}</div>`;
  return s;
}
/** "Swipe" capsule: a pill with a person dot carrying an arrow. */
export function swipe(x, y, o = {}) {
  const col = o.color || C.violet, w = 176, h = 56;
  return `<div class="a" style="left:${x}px;top:${y}px"><svg width="${w}" height="${h}"><rect x="1.5" y="1.5" width="${w - 3}" height="${h - 3}" rx="${(h - 3) / 2}" fill="none" stroke="${col}" stroke-width="2.4"/>
  <text x="28" y="36" font-family="DMS" font-size="22" font-weight="500" letter-spacing="3.5" fill="${col}">SWIPE</text>
  <circle cx="${w - h / 2}" cy="${h / 2}" r="${h / 2 - 8}" fill="${C.blue}"/><path d="M${w - h / 2 - 9} ${h / 2}h18m-7-7 7 7-7 7" stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>`;
}

// ------------------------------------------------------------------ art
const PAT = Object.fromEntries(PATTERNS.map(([n, fn]) => [n, fn]));
/** A brand pattern (designed on 1123×794) cropped into a box. vb = [x,y,w,h] in pattern units. */
export function pat(name, x, y, w, h, vb, o = {}) {
  const v = vb || [0, 0, 1123, 1123 * h / w];
  return `<div class="a" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;overflow:hidden;${o.radius ? `border-radius:${o.radius}px;` : ''}"><svg width="${w}" height="${h}" viewBox="${v.join(' ')}" preserveAspectRatio="xMidYMid slice">${PAT[name]()}</svg></div>`;
}
export const svgBox = (x, y, w, h, inner, vb, clip = false) => `<div class="a" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;${clip ? 'overflow:hidden;' : ''}"><svg width="${w}" height="${h}" viewBox="${vb || `0 0 ${w} ${h}`}" overflow="${clip ? 'hidden' : 'visible'}">${inner}</svg></div>`;
export const markSvg = (o = {}) => markInner({ color: o.color || C.violet, dot: o.dot || C.blue, ...o });
export const LOGO = { w: LW, h: LH };

/** Photo in a frame: shape = rect | capsule | arch | circle. pos = CSS background-position. */
export function photo(name, x, y, w, h, o = {}) {
  const shape = o.shape || 'rect', r = shape === 'capL' ? `${h / 2}px 0 0 ${h / 2}px` : shape === 'capsule' ? Math.min(w, h) / 2 : shape === 'circle' ? w / 2 : shape === 'arch' ? `${w / 2}px ${w / 2}px 0 0` : (o.r ?? 0);
  const br = typeof r === 'number' ? r + 'px' : r;
  return `<div class="a ph" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${br};background-image:url('${photoURL(name)}');background-position:${o.pos || 'center'};${o.zoom ? `background-size:${o.zoom};` : ''}"></div>`;
}

// Hand-built art pieces (all flat, brand shapes only)
export const ART = {
  /** One capsule with its person, at any size. */
  capsule: (w, h, o = {}) => { const sw = o.sw ?? 6, ox = o.ox ?? sw; return capsule(ox, sw, w - ox - sw, h - 2 * sw, { line: o.line ?? C.violet, fill: o.fill ?? 'none', state: o.state ?? 'on', sw, person: o.person }); },
  ripple: (w, h, o = {}) => `<rect width="${w}" height="${h}" fill="${o.bg || C.warm}"/>` + ripple(w, h, { dx: w * (o.fx ?? 0.62), dy: h * (o.fy ?? 0.5), n: o.n ?? 26, r: o.r ?? 34, w0: o.w0 ?? 1.3, dw: o.dw ?? 0.09 }),
  /** Muggu (Sankranti floor art): a pulli grid of dots with capsule loops woven around them. */
  muggu(w, h, o = {}) {
    const n = o.n ?? 7, step = Math.min(w, h) / (n + 1), cx = w / 2, cy = h / 2, sw = o.sw ?? step * 0.085;
    let s = '', d = '';
    const pts = [];
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const u = i - (n - 1) / 2, v = j - (n - 1) / 2; if (Math.abs(u) + Math.abs(v) > (n - 1) / 2) continue;
      const x = cx + (u - v) * step * 0.72, y = cy + (u + v) * step * 0.72; pts.push([x, y, u, v]);
    }
    const L = step * 1.02 * 1.414, T = step * 0.62;
    for (const [x, y, u, v] of pts) {
      // diagonal capsules around each dot, alternating direction: the woven loops of a sikku kolam, simplified
      const a = (Math.round(u + v) % 2 === 0) ? 0 : 90;
      s += `<rect x="${f2(x - L / 2)}" y="${f2(y - T / 2)}" width="${f2(L)}" height="${f2(T)}" rx="${f2(T / 2)}" transform="rotate(${a} ${f2(x)} ${f2(y)})"/>`;
      const centre = u === 0 && v === 0;
      d += `<circle cx="${f2(x)}" cy="${f2(y)}" r="${f2(step * (centre ? 0.13 : 0.085))}" fill="${centre ? C.blue : (o.dot || C.violet)}"/>`;
    }
    const R = step * ((n - 1) / 2) * 1.02 + T;
    const ring = `<rect x="${f2(cx - R * 0.74)}" y="${f2(cy - R * 0.74)}" width="${f2(R * 1.48)}" height="${f2(R * 1.48)}" rx="${f2(R * 0.3)}" transform="rotate(45 ${cx} ${cy})"/>`;
    return `<g fill="none" stroke="${o.color || C.violet}" stroke-width="${f2(sw)}">${s}${o.ring === false ? '' : ring}</g>${d}`;
  },
  /** Cue light: a lamp (dot) with concentric capsule rings — STANDBY / GO. */
  cue(w, h, o = {}) {
    const cx = w * (o.fx ?? 0.5), cy = h * (o.fy ?? 0.5), r = o.r ?? Math.min(w, h) * 0.08; let s = '';
    for (let i = 1; i <= (o.n ?? 6); i++) s += `<circle cx="${f2(cx)}" cy="${f2(cy)}" r="${f2(r + i * r * 0.9)}" fill="none" stroke="${o.color || C.violet}" stroke-width="${i === 1 ? 4 : 3}" opacity="${(1 - i * 0.09).toFixed(2)}"/>`;
    return s + `<circle cx="${f2(cx)}" cy="${f2(cy)}" r="${f2(r)}" fill="${o.on === false ? 'none' : C.blue}" stroke="${o.on === false ? C.blue : 'none'}" stroke-width="6"/>`;
  },
  /** Field of toggles that switch on along a diagonal (progress, momentum). k = share switched on. */
  toggles(w, h, o = {}) {
    const R = rng(o.seed ?? 3), cw = o.cw ?? 150, ch = cw * 0.44, gx = cw * 0.22, gy = ch * 0.62, k = o.k ?? 0.5, col = o.color || C.violet; let s = '';
    for (let j = 0, y = o.y0 ?? 0; y < h + ch; j++, y += ch + gy) for (let x = (j % 2) * (cw + gx) / 2 - cw * 0.5; x < w + cw; x += cw + gx) {
      const on = o.all ? true : (x / w + y / h) / 2 + (R() - 0.5) * 0.25 < k;
      s += capsule(x, y, cw, ch, { line: col, sw: o.sw ?? 3, state: on ? 1 : 0, person: on ? C.blue : 'none', fill: o.fill || 'none' });
    }
    return s;
  },
  /** Constellation of people (dots) joined to places (capsules) — custom size. */
  net(w, h, o = {}) {
    const R = rng(o.seed ?? 14), P = [], nx = o.nx ?? 7, ny = o.ny ?? 8, col = o.color || C.violet; let s = '';
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) P.push([(i + 0.5 + (R() - 0.5) * 0.8) * w / nx, (j + 0.5 + (R() - 0.5) * 0.8) * h / ny, R() < 0.12 ? 'place' : R() < 0.16 ? 'blue' : 'dot']);
    const lim = (o.lim ?? 1.45) * w / nx;
    for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const d = Math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]); if (d < lim) s += `<line x1="${f2(P[i][0])}" y1="${f2(P[i][1])}" x2="${f2(P[j][0])}" y2="${f2(P[j][1])}" stroke="${col}" stroke-width="${(2.2 * (1 - d / lim) + 0.6).toFixed(2)}" stroke-opacity=".5"/>`; }
    const u = (o.u ?? 1);
    for (const [x, y, k] of P) s += k === 'place' ? `<rect x="${f2(x - 40 * u)}" y="${f2(y - 17 * u)}" width="${f2(80 * u)}" height="${f2(34 * u)}" rx="${f2(17 * u)}" fill="${o.bg || C.warm}" stroke="${col}" stroke-width="3"/><circle cx="${f2(x + 23 * u)}" cy="${f2(y)}" r="${f2(10 * u)}" fill="${C.blue}"/>` : `<circle cx="${f2(x)}" cy="${f2(y)}" r="${f2((k === 'blue' ? 12 : 7) * u)}" fill="${k === 'blue' ? C.blue : col}"/>`;
    return s;
  },
  /** Lanes on Electric Blue (flat): people and places moving. */
  lanes(w, h, o = {}) {
    const R = rng(o.seed ?? 21), lh = o.lh ?? 64; let s = `<rect width="${w}" height="${h}" fill="${C.blue}"/>`;
    for (let j = 0, y = lh * 0.7; y < h + lh; j++, y += lh + lh * 0.5) {
      let x = -R() * 180;
      while (x < w + 60) {
        const k = R();
        if (k < 0.45) { const L = lh * (1.6 + R() * 2.4); s += `<rect x="${f2(x)}" y="${f2(y - lh / 2)}" width="${f2(L)}" height="${lh}" rx="${lh / 2}" fill="${j % 3 === 1 ? C.warm : '#FFFFFF'}"/>`; x += L + lh * 0.45; }
        else if (k < 0.78) { s += `<circle cx="${f2(x + lh / 2)}" cy="${f2(y)}" r="${lh / 2}" fill="${R() < 0.3 ? C.violet : '#FFFFFF'}"/>`; x += lh + lh * 0.45; }
        else { const L = lh * 2.6; s += `<rect x="${f2(x + 2)}" y="${f2(y - lh / 2 + 2)}" width="${f2(L - 4)}" height="${lh - 4}" rx="${(lh - 4) / 2}" fill="none" stroke="#FFFFFF" stroke-width="4"/><circle cx="${f2(x + L - lh / 2)}" cy="${f2(y)}" r="${f2(lh * 0.3)}" fill="${C.violet}"/>`; x += L + lh * 0.45; }
      }
    }
    return s;
  },
  /** Halftone capsule at any size. */
  halftone(w, h, o = {}) {
    const st = o.st ?? 24, cx = w / 2, cy = h / 2, ch = o.ch ?? h * 0.6, cw = o.cw ?? w * 0.86; let s = '';
    const sdf = (x, y) => { const hx = Math.max(Math.abs(x - cx) - (cw - ch) / 2, 0), hy = y - cy; return Math.hypot(hx, hy) - ch / 2; };
    for (let y = st / 2; y < h; y += st) for (let x = st / 2; x < w; x += st) {
      const d = sdf(x, y), r = d < 0 ? Math.max(1.2, st * 0.39 * Math.min(1, -d / 60) * (0.55 + 0.45 * Math.cos(d / 26) ** 2)) : Math.max(0, st * 0.15 - d / 40);
      if (r > 0.4) s += `<circle cx="${f2(x)}" cy="${f2(y)}" r="${f2(r)}" fill="${o.color || C.violet}"/>`;
    }
    return s + `<circle cx="${f2(cx + cw / 2 - ch / 2)}" cy="${f2(cy)}" r="${f2(ch * 0.3)}" fill="${C.blue}"/>`;
  },
  /** Stroke · gap · dot score on a light ground (the logo's rhythm). */
  score(w, h, o = {}) {
    const R = rng(o.seed ?? 9), sw = o.sw ?? 18, gap = sw * 1.33, rr = sw * 0.53, col = o.color || C.violet; let s = '';
    for (let y = sw * 1.6; y < h; y += sw * 3.2) { let x = -20 - R() * 160;
      while (x < w + 40) { const L = sw * (4 + R() * 16); s += `<line x1="${f2(x)}" y1="${f2(y)}" x2="${f2(x + L)}" y2="${f2(y)}" stroke="${col}" stroke-width="${sw}" stroke-linecap="round"/>`;
        s += `<circle cx="${f2(x + L + gap + rr)}" cy="${f2(y)}" r="${f2(rr)}" fill="${R() < 0.25 ? C.blue : col}"/>`; x += L + gap + 2 * rr + sw * 2.4 + R() * sw * 3; } }
    return s;
  },
  /** Strings of dot-lamps (festive nights): catenary strings with hanging dots. */
  lamps(w, h, o = {}) {
    const R = rng(o.seed ?? 8), col = o.color || C.violet; let s = '';
    const n = o.n ?? 6;
    for (let i = 0; i < n; i++) {
      const y0 = h * (0.05 + i * 0.9 / n), sag = h * (0.06 + R() * 0.05), x0 = -40, x1 = w + 40;
      const yAt = t => y0 + sag * 4 * t * (1 - t);
      s += `<path d="M${x0} ${f2(y0)} Q${f2(w / 2)} ${f2(y0 + sag * 2)} ${x1} ${f2(y0)}" fill="none" stroke="${col}" stroke-width="3" stroke-linecap="round"/>`;
      const m = 9 + Math.floor(R() * 4);
      for (let k = 1; k < m; k++) { const t = k / m + (R() - 0.5) * 0.02, x = x0 + (x1 - x0) * t, y = yAt(t), dl = 18 + R() * 26, r = 10 + R() * 6;
        s += `<line x1="${f2(x)}" y1="${f2(y)}" x2="${f2(x)}" y2="${f2(y + dl)}" stroke="${col}" stroke-width="2.4"/><circle cx="${f2(x)}" cy="${f2(y + dl + r)}" r="${f2(r)}" fill="${R() < 0.3 ? C.blue : col}"/>`; }
    }
    return s;
  },
  /** Big mark cropped as a supergraphic (master geometry). */
  super(w, h, o = {}) { const k = o.scale ?? (w * 1.5 / LW); return `<g transform="translate(${f2(o.x ?? -w * 0.2)} ${f2(o.y ?? -h * 0.05)}) scale(${k.toFixed(4)})">${markInner({ color: o.color || C.violet, dot: o.dot || C.blue })}</g>`; },
  /** Orbit on a light ground. */
  orbit(w, h, o = {}) {
    const R = rng(o.seed ?? 31), cx = w * (o.fx ?? 0.5), cy = h * (o.fy ?? 0.5), col = o.color || C.violet; let s = '';
    const n = o.n ?? 9, r0 = o.r0 ?? 70, dr = o.dr ?? 52;
    for (let i = 1; i <= n; i++) { const r = r0 + i * dr; s += `<circle cx="${f2(cx)}" cy="${f2(cy)}" r="${f2(r)}" fill="none" stroke="${col}" stroke-width="${i % 3 === 0 ? 2.6 : 1.3}" stroke-opacity="${i % 3 === 0 ? 1 : 0.55}"/>`;
      const m = 2 + Math.floor(R() * 3); for (let k = 0; k < m; k++) { const a = R() * Math.PI * 2; s += `<circle cx="${f2(cx + Math.cos(a) * r)}" cy="${f2(cy + Math.sin(a) * r)}" r="${i % 4 === 0 ? 10 : 6.5}" fill="${R() < 0.3 ? C.blue : col}"/>`; } }
    const cw = r0 * 2.1, ch = r0 * 0.9;
    return s + `<rect x="${f2(cx - cw / 2)}" y="${f2(cy - ch / 2)}" width="${f2(cw)}" height="${f2(ch)}" rx="${f2(ch / 2)}" fill="${o.bg || C.warm}" stroke="${col}" stroke-width="4"/><circle cx="${f2(cx + cw / 2 - ch / 2)}" cy="${f2(cy)}" r="${f2(ch * 0.32)}" fill="${C.blue}"/>`;
  },
};
export const art = (name, x, y, w, h, o = {}) => svgBox(x, y, w, h, ART[name](w, h, o), null, o.clip !== false);
export { icon, escH };
