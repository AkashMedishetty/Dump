// PhE business card "The Switch" - every outline, print field and type line, in millimetres.
// Coordinates: FRONT VIEW of the sleeve (violet ply up), origin at trim top-left, x right, y down.
// The PhE mark is never retraced: strokes come from markInner() and dot centres from DOTS, read-only
// from brand/guidelines/src/lib.mjs (master geometry brand/logo-geom.js).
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
export const FONT_VAR = path.join(BRAND, 'fonts/DMSans.ttf');                                   // @font-face in the PDFs
const FONT_STATIC = w => path.join(BRAND, `guidelines/assets/fonts/DMSans-${w}.ttf`);          // static instances, for outlining (renderer)
export { C, f2 };

// ------------------------------------------------------------------ sleeve, plies, mechanism
export const CARD = { w: 89, h: 51, bleed: 3, safe: 3 };
// Stack (bottom -> top when the card lies face up): back ply, rails (with the insert in their channel), front ply.
export const PLY = { front: 0.43, rails: 0.55, back: 0.45, insert: 0.43 };
PLY.total = PLY.front + PLY.rails + PLY.back;                    // 1.43 (+ glue film ~ 1.45)
export const PULL = 9.0;                                         // OFF -> ON travel
export const SLOT = { x0: 64, x1: 80, y0: 36, y1: 43, r: 3.5 };  // capsule window in the front ply
SLOT.cy = (SLOT.y0 + SLOT.y1) / 2;                               // 39.5
export const NOTCH = { cx: 89, cy: 25.5, r: 5 };                 // thumb notch through both plies
export const RAIL = { stop: 3, wide: 3.0, narrow: 3.7, step: 20, det: [[6.0, 7.5], [15.0, 16.5]], detDepth: 0.5 };
export const INSERT = { len: 86, head: 8, headH: 44.4, bodyH: 43.0, x0: RAIL.stop, bump: { u0: 3.0, u1: 4.5, h: 0.4 } };
INSERT.headY0 = (CARD.h - INSERT.headH) / 2;                     // 3.30
INSERT.bodyY0 = (CARD.h - INSERT.bodyH) / 2;                     // 4.00
// Print on the insert, in INSERT coordinates (u = sleeve x - 3 when OFF; y = sleeve y).
export const KNOB = { u: 64.5, y: 39.5, d: 5.2 };                // OFF (67.50, 39.50) -> ON (76.50, 39.50)
export const TRACK = { u0: 68, u1: 77, y0: 34, y1: 45 };         // OFF x 71-80 -> ON x 80-89

export const PERSON = { name: 'Akash Medishetty', title: 'Chief Technology Officer', phone: '+91 00000 00000', email: 'hello@purplehat.events', web: 'purplehat.events', city: 'Hyderabad' };
export const PLACEHOLDER = 'PLACEHOLDER contact details (phone, email) - confirm before plate-making';
export const PMS = { violet: 'PANTONE 2685 C', blue: 'PANTONE 2727 C', ink: 'PANTONE 5255 C' };
export const INK = { violet: '#2A0D6E', blue: C.blue, night: C.ink, warm: C.warm };

// ------------------------------------------------------------------ outline primitive
// An outline is a list of ops: ['M',x,y] ['L',x,y] ['A',cx,cy,r,a0,a1] (degrees, y-down, a1>a0 = clockwise on screen) ['Z'].
// The same list gives exact SVG arcs for the plates and sampled polygons for the 3D renderer.
const rad = a => a * Math.PI / 180;
export function toPath(ops, tx = v => v) {
  let d = '';
  for (const o of ops) {
    if (o[0] === 'M' || o[0] === 'L') { const [x, y] = tx([o[1], o[2]]); d += `${o[0]}${x.toFixed(4)} ${y.toFixed(4)}`; }
    else if (o[0] === 'A') {
      const [, cx, cy, r, a0, a1] = o; const [ex, ey] = tx([cx + r * Math.cos(rad(a1)), cy + r * Math.sin(rad(a1))]);
      const mirrored = tx([1, 0])[0] < tx([0, 0])[0];
      let sweep = a1 > a0 ? 1 : 0; if (mirrored) sweep = 1 - sweep;
      d += `A${r} ${r} 0 ${Math.abs(a1 - a0) > 180 ? 1 : 0} ${sweep} ${ex.toFixed(4)} ${ey.toFixed(4)}`;
    } else d += 'Z';
  }
  return d;
}
export function toPoints(ops, step = 0.08) {
  const pts = [];
  for (const o of ops) {
    if (o[0] === 'M' || o[0] === 'L') pts.push([o[1], o[2]]);
    else if (o[0] === 'A') {
      const [, cx, cy, r, a0, a1] = o; const n = Math.max(4, Math.ceil(Math.abs(rad(a1 - a0)) * r / step));
      for (let i = 1; i <= n; i++) { const a = rad(a0 + (a1 - a0) * i / n); pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
    }
  }
  // drop a duplicated closing point
  const a = pts[0], b = pts[pts.length - 1]; if (Math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-6) pts.pop();
  return pts;
}
const mirrorX = ([x, y]) => [CARD.w - x, y];

// Sleeve ply outline (front view): rectangle with the thumb notch bitten out of the right edge.
export const plyOutline = () => [
  ['M', 0, 0], ['L', CARD.w, 0], ['L', CARD.w, NOTCH.cy - NOTCH.r],
  ['A', NOTCH.cx, NOTCH.cy, NOTCH.r, -90, -270],
  ['L', CARD.w, CARD.h], ['L', 0, CARD.h], ['Z'],
];
// Capsule slot (front ply only).
export const slotOutline = () => {
  const { x0, x1, y0, y1, r, cy } = SLOT;
  return [['M', x0 + r, y0], ['L', x1 - r, y0], ['A', x1 - r, cy, r, -90, 90], ['L', x0 + r, y1], ['A', x0 + r, cy, r, 90, 270], ['Z']];
};
// Detent notch / bump: a circular segment of chord c and sagitta s.
function segArc(cx, yEdge, c, s, dir) {           // dir -1: dips toward smaller y (into the rail / bump up)
  const r = (c * c / 4 + s * s) / (2 * s); const ccy = yEdge + dir * (s - r);
  const aL = Math.atan2(yEdge - ccy, -c / 2) * 180 / Math.PI, aR = Math.atan2(yEdge - ccy, c / 2) * 180 / Math.PI;
  return { r, ccy, aL, aR };
}
// Rails: one U-shaped piece (left stop + top + bottom), channel open to the mouth (x = 89).
export const railOutline = () => {
  const ops = [['M', 0, 0], ['L', CARD.w, 0], ['L', CARD.w, RAIL.narrow], ['L', RAIL.step, RAIL.narrow], ['L', RAIL.step, RAIL.wide]];
  for (const [a, b] of [...RAIL.det].reverse()) {             // walking right -> left along the top rail's inner edge
    const { r, ccy, aL, aR } = segArc((a + b) / 2, RAIL.wide, b - a, RAIL.detDepth, -1);
    ops.push(['L', b, RAIL.wide], ['A', (a + b) / 2, ccy, r, aR, aL]);
  }
  ops.push(['L', RAIL.stop, RAIL.wide], ['L', RAIL.stop, CARD.h - RAIL.wide], ['L', RAIL.step, CARD.h - RAIL.wide], ['L', RAIL.step, CARD.h - RAIL.narrow],
    ['L', CARD.w, CARD.h - RAIL.narrow], ['L', CARD.w, CARD.h], ['L', 0, CARD.h], ['Z']);
  return ops;
};
// Insert, in insert coordinates (u, y). Head at the closed end, bump on the head's top edge.
export const insertOutline = () => {
  const { len, head, headY0, bodyY0, bump } = INSERT; const hy1 = CARD.h - headY0, by1 = CARD.h - bodyY0;
  const { r, ccy, aL, aR } = segArc((bump.u0 + bump.u1) / 2, headY0, bump.u1 - bump.u0, bump.h, -1);
  return [['M', 0, headY0], ['L', bump.u0, headY0], ['A', (bump.u0 + bump.u1) / 2, ccy, r, aL, aR], ['L', head, headY0], ['L', head, bodyY0],
    ['L', len, bodyY0], ['L', len, by1], ['L', head, by1], ['L', head, hy1], ['L', 0, hy1], ['Z']];
};
export const railOps = railOutline;
export const insertOps = insertOutline;

// Glue: rails get adhesive on both faces, held back 0.6 mm from every channel edge (squeeze-out) and 1 mm around the detents.
export const GLUE_BACKOFF = 0.6;
export const glueOutline = () => {
  const g = GLUE_BACKOFF, d0 = RAIL.det[0][0] - 1, d1 = RAIL.det[1][1] + 1, w = RAIL.wide - g, n = RAIL.narrow - g;
  return [['M', 0, 0], ['L', CARD.w, 0], ['L', CARD.w, n], ['L', RAIL.step - g, n], ['L', RAIL.step - g, w], ['L', d1, w], ['L', d1, RAIL.wide - RAIL.detDepth - 0.6], ['L', d0, RAIL.wide - RAIL.detDepth - 0.6], ['L', d0, w],
    ['L', RAIL.stop - g, w], ['L', RAIL.stop - g, CARD.h - w], ['L', RAIL.step - g, CARD.h - w], ['L', RAIL.step - g, CARD.h - n], ['L', CARD.w, CARD.h - n], ['L', CARD.w, CARD.h], ['L', 0, CARD.h], ['Z']];
};

// ------------------------------------------------------------------ mark (back ply, BACK VIEW coordinates)
export const MARK = { x: 54, y: 7, s: 0.06378 };
MARK.w = W * MARK.s; MARK.h = H * MARK.s; MARK.sw = G.w * MARK.s;
export const MARK_DOTS = DOTS.map(d => ({ id: d.id, x: MARK.x + d.cx * MARK.s, y: MARK.y + d.cy * MARK.s, d: 2 * d.r * MARK.s }));
export function markSVG(color = INK.violet) {
  return `<g transform="translate(${MARK.x} ${MARK.y}) scale(${MARK.s})">${markInner({ color })}</g>`;
}

// ------------------------------------------------------------------ type
const PT = 25.4 / 72;
export const TYPE_X = 14;
export const BACK_TYPE = [
  { s: PERSON.name, y: 12.60, pt: 9.5, weight: 500, tracking: -8, role: 'name' },
  { s: PERSON.title, y: 16.80, pt: 6.8, weight: 500, tracking: 100, caps: true, role: 'title' },
  { s: 'PurpleHat Events', y: 33.40, pt: 7, weight: 500, tracking: 0, role: 'company' },
  { s: PERSON.phone, y: 37.00, pt: 7, weight: 400, tracking: 10, role: 'contact' },
  { s: PERSON.email, y: 40.60, pt: 7, weight: 400, tracking: 0, role: 'contact' },
  { s: `${PERSON.web} \u00B7 ${PERSON.city}`, y: 44.20, pt: 7, weight: 400, tracking: 0, role: 'contact' },
];
const fonts = {};
const font = w => (fonts[w] ||= opentype.loadSync(FONT_STATIC(w)));
/** Outline a line (opentype.js, kerning on). tracking in 1/1000 em. Returns {d, width} in mm. */
export function textPath(str, x, y, { pt = 7, weight = 400, tracking = 0, caps = false } = {}) {
  const f = font(weight); const size = pt * PT; const k = size / f.unitsPerEm;
  if (caps) str = str.toUpperCase();
  const glyphs = f.stringToGlyphs(str); let cx = x; let d = '';
  glyphs.forEach((g, i) => {
    d += g.getPath(cx, y, size).toPathData(4);
    let adv = g.advanceWidth;
    if (i < glyphs.length - 1) adv += f.getKerningValue(g, glyphs[i + 1]) + tracking * f.unitsPerEm / 1000;
    cx += adv * k;
  });
  return { d, width: cx - x };
}
/** Live text (for the PDFs, DM Sans via @font-face). */
export function liveText(color = INK.violet) {
  return BACK_TYPE.map(t => `<text x="${TYPE_X}" y="${t.y}" font-family="'DM Sans'" font-size="${(t.pt * PT).toFixed(4)}" font-weight="${t.weight}" letter-spacing="${(t.tracking / 1000 * t.pt * PT).toFixed(4)}" fill="${color}" style="font-kerning:normal;font-variation-settings:'wght' ${t.weight}">${(t.caps ? t.s.toUpperCase() : t.s).replace(/&/g, '&amp;')}</text>`).join('');
}
export function outlinedText(color = INK.violet) {
  return `<g fill="${color}">${BACK_TYPE.map(t => `<path d="${textPath(t.s, TYPE_X, t.y, t).d}"/>`).join('')}</g>`;
}
/** LP-BACK artwork (back view). outlined=true for the renderer's height field. */
export function backArt(color = INK.violet, outlined = false) { return markSVG(color) + (outlined ? outlinedText(color) : liveText(color)); }

// ------------------------------------------------------------------ insert print (insert coordinates)
export function insertTrack(color = INK.night) { return `<rect x="${TRACK.u0}" y="${TRACK.y0}" width="${TRACK.u1 - TRACK.u0}" height="${TRACK.y1 - TRACK.y0}" fill="${color}"/>`; }
export function insertKnob(color = INK.blue) { return `<circle cx="${KNOB.u}" cy="${KNOB.y}" r="${KNOB.d / 2}" fill="${color}"/>`; }

// ------------------------------------------------------------------ paths in the views the plates use
export const P = {
  ply: () => toPath(plyOutline()),
  plyBack: () => toPath(plyOutline(), mirrorX),
  slot: () => toPath(slotOutline()),
  rails: () => toPath(railOps()),
  insert: (dx = 0) => toPath(insertOps(), ([u, y]) => [u + dx, y]),
  glue: () => toPath(glueOutline()),
  glueBack: () => toPath(glueOutline(), mirrorX),
};
/** Polygons for the renderer (front-view mm, y down). */
export function geometryForRenderer() {
  return {
    card: CARD, ply: PLY, pull: PULL, insertX0: INSERT.x0, insertLen: INSERT.len,
    plyOutline: toPoints(plyOutline()), slot: toPoints(slotOutline(), 0.04), rails: toPoints(railOps(), 0.04), insert: toPoints(insertOps(), 0.04),
    knob: KNOB, track: TRACK, slotBox: SLOT, notch: NOTCH,
  };
}

/** QA log: numbers the spec quotes, recomputed from the geometry. */
export function report() {
  const L = [];
  L.push(`Mark s ${MARK.s} -> ${MARK.w.toFixed(2)} x ${MARK.h.toFixed(2)} mm at x ${MARK.x.toFixed(2)}-${(MARK.x + MARK.w).toFixed(2)}, y ${MARK.y.toFixed(2)}-${(MARK.y + MARK.h).toFixed(2)}, stroke ${MARK.sw.toFixed(3)} mm`);
  L.push('Dots ' + MARK_DOTS.map(d => `${d.id} (${d.x.toFixed(2)}, ${d.y.toFixed(2)}) Ø${d.d.toFixed(2)}`).join(' | '));
  for (const t of BACK_TYPE) L.push(`${(t.caps ? t.s.toUpperCase() : t.s).padEnd(30)} ${String(t.pt).padStart(4)} pt w${t.weight} trk ${t.tracking}  x ${TYPE_X.toFixed(2)}-${(TYPE_X + textPath(t.s, TYPE_X, t.y, t).width).toFixed(2)}  baseline ${t.y.toFixed(2)}`);
  L.push(`Knob OFF (${(INSERT.x0 + KNOB.u).toFixed(2)}, ${KNOB.y}) ON (${(INSERT.x0 + KNOB.u + PULL).toFixed(2)}, ${KNOB.y}) Ø${KNOB.d}; track OFF x ${INSERT.x0 + TRACK.u0}-${INSERT.x0 + TRACK.u1} ON x ${INSERT.x0 + TRACK.u0 + PULL}-${INSERT.x0 + TRACK.u1 + PULL}`);
  L.push(`Insert OFF x ${INSERT.x0}-${INSERT.x0 + INSERT.len}, head y ${INSERT.headY0.toFixed(2)}-${(CARD.h - INSERT.headY0).toFixed(2)}, body y ${INSERT.bodyY0}-${CARD.h - INSERT.bodyY0}; head ON x ${INSERT.x0 + PULL}-${INSERT.x0 + PULL + INSERT.head} (step at ${RAIL.step})`);
  L.push(`Stack ${PLY.front} + ${PLY.rails} + ${PLY.back} = ${PLY.total.toFixed(2)} mm; insert ${PLY.insert} in a ${PLY.rails} channel`);
  return L.join('\n');
}
export function fontFaceCSS() { return `@font-face{font-family:'DM Sans';src:url('file://${FONT_VAR}') format('truetype');font-weight:100 1000;font-style:normal}`; }
export function fontDataURL() { return 'data:font/ttf;base64,' + fs.readFileSync(FONT_VAR).toString('base64'); }
