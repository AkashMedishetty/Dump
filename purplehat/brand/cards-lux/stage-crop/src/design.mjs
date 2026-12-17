// Stage Crop — all card geometry in millimetres, derived from the master mark (brand/logo-geom.js) via
// guidelines/src/lib.mjs. Nothing here retraces the logo: every crop is the master geometry under a scale + offset.
import path from 'path';
import { fileURLToPath } from 'url';
import { markInner, arcCentre, C, T, f2, W, H, DOTS, G, esc } from '../../../guidelines/src/lib.mjs';

export const OUT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const BRAND = path.resolve(OUT, '..', '..');
export const FONT_FILE = path.join(BRAND, 'fonts', 'DMSans.ttf');
export { C, W, H, G, DOTS };

// ------------------------------------------------------------------ card
export const TW = 89, TH = 51, BLEED = 3, SAFE = 3;
export const PLY = { front: 0.52, back: 0.44, total: 1.0 };           // 400 gsm coated + 350 gsm uncoated, mounted

// Placeholders — mirrors PERSON in guidelines/src/print.mjs. Replace before print.
export const PERSON = { name: 'Akash Medishetty', title: 'Chief Technology Officer', company: 'PurpleHat Events', phone: '+91 00000 00000', email: 'hello@purplehat.events', web: 'purplehat.events', city: 'Hyderabad' };

// Print colour intent (screen values are the brand hex values)
export const INK = {
  night: { hex: C.ink, name: 'Night Ink', pms: 'Pantone 5255 C', cmyk: 'C78 M84 Y30 K58 (rich, Indigo)' },
  warm: { hex: C.warm, name: 'Warm White', pms: 'paper + C2 M3 Y7 K0 tint', cmyk: 'C2 M3 Y7 K0' },
  blue: { hex: C.blue, name: 'Electric Blue', pms: 'Pantone 2727 C', cmyk: 'C82 M58 Y0 K0' },
  violet: { hex: C.violet, name: 'Violet', pms: 'Pantone 2685 C', cmyk: 'C96 M100 Y14 K18' },
  paper: { hex: '#EFEBE3', name: 'Warm White uncoated 350 gsm' },
};

// ------------------------------------------------------------------ the crop system
// Master scale 0.400 mm per logo unit (stroke 24 u -> 9.60 mm). The CTO card puts the dot-h centre at (70, 40).
export const S = 0.4;
const dh = DOTS.find(d => d.id === 'dot-h');
export const BASE_OFF = { x: 70 - dh.cx * S, y: 40 - dh.cy * S };       // (-40.496, -18.836)
// The team set: six named crops, EXACTLY one dot each. The mark has three dots, so a single edge-to-edge row of three
// cards is the most that can tile with one dot per card. The set is therefore two rows ("phases") of three:
//   Row A (the CTO's row): the cards abut at L = -89, 0, 89 with the dot on y 40, so the h ascender runs off the top.
//   Row B: the same word reframed: the cards abut at L = -62, 27, 116 and sit 16 mm lower on the mark (dots on y 24),
//          so the seams fall in new places and the bottom of every card is open Night Ink, the "stage floor".
// Each row laid edge to edge rebuilds the whole PhE. L / T = the card's top-left corner in CTO-card millimetres.
export const CROPS = [
  { id: 'p-stem', name: 'P · Stem', set: 'A', col: -1, L: -89, T: 0 },
  { id: 'h-dot', name: 'h · Arch (CTO)', set: 'A', col: 0, L: 0, T: 0, holder: PERSON.name },
  { id: 'e-bowl', name: 'E · Bowl', set: 'A', col: 1, L: 89, T: 0 },
  { id: 'p-bowl', name: 'P · Bowl', set: 'B', col: -1, L: -62, T: 16 },
  { id: 'h-shoulder', name: 'h · Shoulder', set: 'B', col: 0, L: 27, T: 16 },
  { id: 'e-stop', name: 'E · Full stop', set: 'B', col: 1, L: 116, T: 16 },
];
export const crop = id => CROPS.find(c => c.id === id);
/** Offset (mm) that maps logo units to card mm for a crop: card = unit * S + off */
export const cropOff = c => ({ x: BASE_OFF.x - c.L, y: BASE_OFF.y - c.T });

// ------------------------------------------------------------------ analytic segments (for the renderer's SDF)
// Parses the master centre-lines into line and arc segments in card mm, plus the dots. Used by the WebGL shader so the
// mockups stay vector-sharp at macro distance — same numbers as the PDF plates.
export function segments(c) {
  const o = cropOff(c), lines = [], arcs = [], dots = [];
  const X = u => u * S + o.x, Y = u => u * S + o.y;
  for (const p of G.parts.filter(p => p.kind === 'stroke')) {
    const re = /([ML])([\d.]+) ([\d.]+)|A([\d.]+) ([\d.]+) [\d.]+ (\d) (\d) ([\d.]+) ([\d.]+)/g; let m, cx = 0, cy = 0;
    while ((m = re.exec(p.line))) {
      if (m[1] === 'M') { cx = +m[2]; cy = +m[3]; continue; }
      if (m[1] === 'L') { lines.push([X(cx), Y(cy), X(+m[2]), Y(+m[3])]); cx = +m[2]; cy = +m[3]; continue; }
      const r = +m[4], large = +m[6], sweep = +m[7], x = +m[8], y = +m[9];
      const [ox, oy] = arcCentre(cx, cy, x, y, r, large, sweep);
      // mid-direction of the arc: rotate start vector by half the sweep
      const a0 = Math.atan2(cy - oy, cx - ox), a1 = Math.atan2(y - oy, x - ox);
      let sw = a1 - a0; if (sweep) { while (sw < 0) sw += 2 * Math.PI; } else { while (sw > 0) sw -= 2 * Math.PI; }
      const am = a0 + sw / 2;
      arcs.push({ c: [X(ox), Y(oy)], r: r * S, mid: [Math.cos(am), Math.sin(am)], half: Math.abs(sw) / 2, ends: [X(cx), Y(cy), X(x), Y(y)] });
      cx = x; cy = y;
    }
  }
  for (const d of DOTS) dots.push([X(d.cx), Y(d.cy), d.r * S, d.id]);
  return { lines, arcs, dots, halfW: G.w * S / 2 };
}
/** dots whose disc falls inside the trim */
export const dotsInTrim = c => segments(c).dots.filter(([x, y, r]) => x + r > 0 && x - r < TW && y + r > 0 && y - r < TH);

// ------------------------------------------------------------------ plate artwork (SVG fragments in card mm)
const markAt = (c, o = {}) => { const off = cropOff(c); return `<g transform="translate(${off.x.toFixed(4)} ${off.y.toFixed(4)}) scale(${S})">${markInner(o)}</g>`; };
const bleedRect = fill => `<rect x="${-BLEED}" y="${-BLEED}" width="${TW + 2 * BLEED}" height="${TH + 2 * BLEED}" fill="${fill}"/>`;

export const JV_A_INSET = 0.15, JV_B_INSET = 0.20;
export const JV_A_UM = 40, JV_B_UM = 180;

/** front composite ink: Night Ink field, Warm White strokes, Electric Blue dot(s) */
export function frontInk(c, { night = INK.night.hex, warm = INK.warm.hex, blue = INK.blue.hex } = {}) {
  return bleedRect(night) + markAt(c, { color: warm, dot: blue });
}
/** front separations (100% black = ink/finish) */
export const frontSep = {
  night: c => bleedRect('#000') + markAt(c, { color: '#fff', dot: '#fff' }),
  warm: c => markAt(c, { color: '#000', hideDots: true }),
  blue: c => markAt(c, { color: 'none', dot: '#000', sw: 0 }),
  lam: () => bleedRect('#000'),
  jvA: c => markAt(c, { color: '#000', hideDots: true, sw: G.w - 2 * JV_A_INSET / S }),
  jvB: c => markAt(c, { color: 'none', sw: 0, dot: '#000', dotScale: (G.rd * S - JV_B_INSET) / (G.rd * S) }),
};

// ------------------------------------------------------------------ back
export const BACK = {
  markS: 0.05923, markX: 56, markY: 7,
  name: { x: 7, y: 12.6, pt: 9.5 }, title: { y: 16.8, pt: 6.8, track: 0.1 },
  contacts: { ys: [33.4, 37.0, 40.6, 44.2], pt: 7 },
  accentDot: 'dot-h',            // the holder's own dot is the only blue on the back ("you are here")
};
export const PT = 0.352778;   // mm per point
export function backArt({ violet = INK.violet.hex, blue = INK.blue.hex, paper = INK.paper.hex, sep = null } = {}) {
  const B = BACK, P = PERSON;
  const col = sep ? '#000' : violet;
  let s = sep === 'blue' ? '' : (sep ? '' : bleedRect(paper));
  const pc = sep === 'violet' ? { [B.accentDot]: 'none' } : sep === 'blue' ? {} : { [B.accentDot]: blue };
  if (sep === 'blue') {
    const d = DOTS.find(d => d.id === B.accentDot);
    return `<circle cx="${f2(B.markX + d.cx * B.markS)}" cy="${f2(B.markY + d.cy * B.markS)}" r="${(d.r * B.markS).toFixed(4)}" fill="#000"/>`;
  }
  s += `<g transform="translate(${B.markX} ${B.markY}) scale(${B.markS})">${markInner({ color: col, partColors: pc })}</g>`;
  const t = (x, y, str, pt, o = {}) => `<text x="${f2(x)}" y="${f2(y)}" font-size="${(pt * PT).toFixed(4)}" font-weight="${o.w || 400}" fill="${col}" letter-spacing="${((o.track || 0) * pt * PT).toFixed(4)}" style="font-family:'DM Sans';font-optical-sizing:auto">${esc(str)}</text>`;
  s += t(B.name.x, B.name.y, P.name, B.name.pt, { w: 500, track: -0.012 });
  s += t(B.name.x, B.title.y, P.title.toUpperCase(), B.title.pt, { w: 500, track: B.title.track });
  const lines = [[P.company, 500], [P.phone, 400], [P.email, 400], [`${P.web} · ${P.city}`, 400]];
  lines.forEach(([str, w], i) => { s += t(B.name.x, B.contacts.ys[i], str, B.contacts.pt, { w, track: 0.005 }); });
  return s;
}
