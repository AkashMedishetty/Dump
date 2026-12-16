// PhE business card "Core" - geometry + plate artwork, all in millimetres.
// The PhE mark is NEVER retraced: strokes come from markInner() and dot centres from DOTS,
// both read-only from the master geometry in brand/guidelines/src/lib.mjs (logo-geom.js).
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
import { fileURLToPath } from 'url';
import { markInner, C, f2, W, H, DOTS, G } from '../../../guidelines/src/lib.mjs';

const require = createRequire(import.meta.url);
const opentype = require('opentype.js');

export const HERE = path.dirname(fileURLToPath(import.meta.url));
export const OUT = path.resolve(HERE, '..');
export const BRAND = path.resolve(HERE, '../../..');
export const FONT_VAR = path.join(BRAND, 'fonts/DMSans.ttf');           // @font-face (previews)
const FONT_STATIC = w => path.join(BRAND, `guidelines/assets/fonts/DMSans-${w}.ttf`); // static instances of the same file, for outlining

// ------------------------------------------------------------------ card
export const CARD = { w: 89, h: 51, r: 1.10, bleed: 3, safe: 3 };
export const PLY = { face: 0.45, core: 0.35, back: 0.45 };          // mm, triplex ~1.25
PLY.total = PLY.face + PLY.core + PLY.back;

// Mark: 40.00 mm wide at x 7.00, bottom of strokes on the 7 mm bottom margin (y 44.00).
export const MARK = { x: 7, w: 40 };
MARK.s = MARK.w / W;                       // 0.09112 mm per logo unit
MARK.h = H * MARK.s;                       // 14.56
MARK.y = CARD.h - 7 - MARK.h;              // 29.44
MARK.sw = G.w * MARK.s;                    // stroke 2.19 mm
export const HOLES = DOTS.map(d => ({ id: d.id, x: MARK.x + d.cx * MARK.s, y: MARK.y + d.cy * MARK.s, r: d.r * MARK.s }));

// NFC (optional): concept placed it at back (66.0, 25.5). A Ø15 + 1.5 keep-out there would sit
// 3.6 mm under the front mark's impression zone (mirrored to front x 23, y 18-33 vs mark top 29.44),
// so it is moved up to back (66.0, 17.0): fully clear of every bite on both faces.
export const NFC = { xb: 66.0, yb: 17.0, d: 15, recess: 15.6, keep: 1.5 };

export const PERSON = { name: 'Akash Medishetty', title: 'Chief Technology Officer', phone: '+91 00000 00000', email: 'hello@purplehat.events', web: 'purplehat.events', city: 'Hyderabad' };
export const PLACEHOLDER = 'PLACEHOLDER contact details (phone, email) - confirm before plate-making';

export const PMS = { violet: 'PANTONE 2685 C', blue: 'PANTONE 2727 C' };

// ------------------------------------------------------------------ type (outlined with opentype.js -> pure vector plates)
const fonts = {};
const font = w => (fonts[w] ||= opentype.loadSync(FONT_STATIC(w)));
const PT = 25.4 / 72;
/** Outline a line of text. size in pt, tracking in 1/1000 em. Returns {d, width} in mm. */
export function textPath(str, x, y, { pt = 7, weight = 400, tracking = 0, caps = false } = {}) {
  const f = font(weight); const size = pt * PT; const k = size / f.unitsPerEm;
  if (caps) str = str.toUpperCase();
  const glyphs = f.stringToGlyphs(str); let cx = x; let d = '';
  glyphs.forEach((g, i) => {
    d += g.getPath(cx, y, size).toPathData(3);
    let adv = g.advanceWidth;
    if (i < glyphs.length - 1) adv += f.getKerningValue(g, glyphs[i + 1]) + tracking;
    cx += adv * k;
  });
  return { d, width: cx - x };
}
export const BACK_TYPE = [
  { s: PERSON.name, y: 12.60, pt: 9.5, weight: 500, tracking: -5 },
  { s: PERSON.title, y: 16.80, pt: 6.8, weight: 500, tracking: 100, caps: true },
  { s: 'PurpleHat Events', y: 33.40, pt: 7, weight: 500, tracking: 0 },
  { s: PERSON.phone, y: 37.00, pt: 7, weight: 400, tracking: 10 },
  { s: PERSON.email, y: 40.60, pt: 7, weight: 400, tracking: 0 },
  { s: `${PERSON.web} · ${PERSON.city}`, y: 44.20, pt: 7, weight: 400, tracking: 0 },
];

// ------------------------------------------------------------------ artwork (inner SVG, card coords, y down)
const ROUNDRECT = (x, y, w, h, r) => `M${f2(x + r)} ${f2(y)}H${f2(x + w - r)}A${r} ${r} 0 0 1 ${f2(x + w)} ${f2(y + r)}V${f2(y + h - r)}A${r} ${r} 0 0 1 ${f2(x + w - r)} ${f2(y + h)}H${f2(x + r)}A${r} ${r} 0 0 1 ${f2(x)} ${f2(y + h - r)}V${f2(y + r)}A${r} ${r} 0 0 1 ${f2(x + r)} ${f2(y)}Z`;
export const trimPath = () => ROUNDRECT(0, 0, CARD.w, CARD.h, CARD.r);
const circ = (x, y, r) => `M${(x - r).toFixed(3)} ${y.toFixed(3)}a${r.toFixed(3)} ${r.toFixed(3)} 0 1 0 ${(2 * r).toFixed(3)} 0a${r.toFixed(3)} ${r.toFixed(3)} 0 1 0 ${(-2 * r).toFixed(3)} 0Z`;

/** LP-FRONT: the five PhE strokes only (dots are holes, never ink). */
export function frontStrokes(color = C.violet) {
  return `<g transform="translate(${MARK.x} ${MARK.y.toFixed(4)}) scale(${MARK.s.toFixed(6)})">${markInner({ color, hideDots: true })}</g>`;
}
/** LP-BACK: outlined type. */
export function backType(color = C.violet) {
  return `<g fill="${color}">${BACK_TYPE.map(t => `<path d="${textPath(t.s, 7, t.y, t).d}"/>`).join('')}</g>`;
}
/** PUNCH: three dot holes, face ply only (front view). */
export function punchHoles(color = '#000') { return `<path fill="${color}" d="${HOLES.map(h => circ(h.x, h.y, h.r)).join('')}"/>`; }
/** NFC in FRONT-view coordinates (mirror of back). */
export const nfcFront = () => ({ x: CARD.w - NFC.xb, y: NFC.yb });
export function dieLine(color = '#000', sw = 0.1) { return `<path d="${trimPath()}" fill="none" stroke="${color}" stroke-width="${sw}"/>`; }

/** Text widths for the QA log. */
export function typeReport() {
  return BACK_TYPE.map(t => `${t.s.padEnd(34)} ${String(t.pt).padStart(4)} pt  w${t.weight}  x 7.00-${(7 + textPath(t.s, 7, t.y, t).width).toFixed(2)}  baseline ${t.y.toFixed(2)}`).join('\n');
}

/** Font face CSS (variable DM Sans from brand/fonts). */
export function fontFaceCSS(rel) {
  return `@font-face{font-family:'DM Sans';src:url('${rel}') format('truetype');font-weight:100 1000;font-style:normal}`;
}
export function fontDataURL() { return 'data:font/ttf;base64,' + fs.readFileSync(FONT_VAR).toString('base64'); }
