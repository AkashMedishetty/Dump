// Print plates for "The Switch": vector PDFs via Playwright (Chromium page.pdf, preferCSSPageSize).
// Every plate: trim box + 3 mm bleed, crop marks outside the bleed, registration targets, slug line.
// Ink plates are drawn in their spot colour; every finish separation is 100 % K = finish.
import fs from 'fs';
import path from 'path';
import {
  CARD, PLY, PULL, SLOT, NOTCH, RAIL, INSERT, KNOB, TRACK, MARK, MARK_DOTS, PMS, INK, PLACEHOLDER, OUT, GLUE_BACKOFF,
  P, backArt, insertTrack, insertKnob, fontFaceCSS, f2,
} from './design.mjs';

const K = '#000000';
const HAIR = 0.0882;                        // 0.25 pt
const SLUG = 17;
const B = CARD.bleed;

function cropMarks(w, h) {
  const o = B + 1.5, L = 5; let s = `<g stroke="${K}" stroke-width="${HAIR}" fill="none">`;
  for (const [x, sx] of [[0, -1], [w, 1]]) for (const [y, sy] of [[0, -1], [h, 1]]) s += `<path d="M${f2(x + sx * o)} ${f2(y)}h${f2(sx * L)}M${f2(x)} ${f2(y + sy * o)}v${f2(sy * L)}"/>`;
  return s + '</g>';
}
const reg = (x, y) => `<g stroke="${K}" stroke-width="${HAIR}" fill="none"><circle cx="${f2(x)}" cy="${f2(y)}" r="1.5"/><circle cx="${f2(x)}" cy="${f2(y)}" r="0.75"/><path d="M${f2(x - 2.5)} ${f2(y)}h5M${f2(x)} ${f2(y - 2.5)}v5"/></g>`;
const txt = (x, y, s, o = {}) => `<text x="${f2(x)}" y="${f2(y)}" font-family="'DM Sans'" font-size="${o.size || 1.6}" font-weight="${o.weight || 400}" fill="${o.fill || K}" text-anchor="${o.anchor || 'start'}" letter-spacing="0.03">${String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')}</text>`;
const wrap = (s, n) => { const out = []; let cur = ''; for (const w of s.split(' ')) { if ((cur + ' ' + w).trim().length > n) { out.push(cur.trim()); cur = w; } else cur += ' ' + w; } if (cur.trim()) out.push(cur.trim()); return out; };
const bleedGuide = (w, h) => `<rect x="${-B}" y="${-B}" width="${w + 2 * B}" height="${h + 2 * B}" fill="none" stroke="${K}" stroke-width="${HAIR}" stroke-dasharray="0.7 0.5" opacity="0.6"/>`;
const die = (d, col = K, sw = HAIR * 1.2) => `<path d="${d}" fill="none" stroke="${col}" stroke-width="${sw}" stroke-linejoin="round"/>`;
const swatch = (x, y, col, label) => `<rect x="${f2(x)}" y="${f2(y - 1.6)}" width="2" height="2" fill="${col}" stroke="${K}" stroke-width="0.05"/>${txt(x + 2.6, y, label, { size: 1.45 })}`;

/** One plate page; art is in the plate's own trim coordinates. */
function page({ w = CARD.w, h = CARD.h, ox = 0, oy = 0, code, title, sub, art, view, notes = [], swatches = [], guide = true, padR = 0 }) {
  const PW = w + 2 * SLUG + padR, PH = h + 2 * SLUG;
  const head = [txt(SLUG + 1.5, 5.0, `PhE \u00B7 THE SWITCH \u00B7 ${code} \u00B7 ${title}`, { weight: 500, size: 2.0 }), ...wrap(sub, Math.round((PW - 2 * SLUG) / 1.02)).map((l, i) => txt(SLUG + 1.5, 7.6 + i * 2.05, l, { size: 1.5 }))];
  const foot = [`Trim ${f2(w)} \u00D7 ${f2(h)} mm \u00B7 bleed ${B} mm \u00B7 ${view} \u00B7 crop marks at trim, offset ${B + 1.5} mm`, ...notes].flatMap(n => wrap(n, Math.round((PW - 2 * SLUG) / 1.02)));
  const sw = swatches.map((s, i) => swatch(SLUG + 1.5 + i * 26, PH - 2.2, s[0], s[1])).join('');
  return { w: PW, h: PH, svg: `<svg xmlns="http://www.w3.org/2000/svg" width="${f2(PW)}mm" height="${f2(PH)}mm" viewBox="0 0 ${f2(PW)} ${f2(PH)}">
<g transform="translate(${SLUG - ox} ${SLUG - oy})">${art}${guide ? `<g transform="translate(${ox} ${oy})">${bleedGuide(w, h)}</g>` : ''}</g>
<g transform="translate(${SLUG} ${SLUG})">${cropMarks(w, h)}</g>
${reg(7, PH / 2)}${reg(PW - 7, PH / 2)}
${head.join('')}
${foot.map((l, i) => txt(SLUG + 1.5, PH - SLUG + 5.6 + i * 2.05, l, { size: 1.45 })).join('')}${sw}
</svg>` };
}

// ------------------------------------------------------------------ art builders
const clip = (id, d) => `<clipPath id="${id}"><path d="${d}" clip-rule="evenodd"/></clipPath>`;
/** Composite front proof: violet ply with the insert visible through the slot (and the notch). */
function frontComposite(pull) {
  const dx = INSERT.x0 + pull;
  return `<defs>${clip('ins', P.insert(dx))}${clip('slotc', P.slot())}</defs>
<rect x="${-B}" y="${-B}" width="${CARD.w + 2 * B}" height="${CARD.h + 2 * B}" fill="#ffffff"/>
<path d="${P.insert(dx)}" fill="${INK.warm}"/>
<g clip-path="url(#ins)"><g transform="translate(${dx} 0)">${insertTrack()}${insertKnob()}</g></g>
<path d="${P.ply()} ${P.slot()}" fill="${INK.violet}" fill-rule="evenodd"/>
<path d="${P.ply()} ${P.slot()}" fill="none" stroke="#000" stroke-width="${HAIR}" stroke-dasharray="0.6 0.4" opacity="0.55"/>`;
}
function backComposite() {
  return `<rect x="${-B}" y="${-B}" width="${CARD.w + 2 * B}" height="${CARD.h + 2 * B}" fill="#ffffff"/>
<path d="${P.plyBack()}" fill="${INK.warm}"/>${backArt(INK.violet, true)}
<path d="${P.plyBack()}" fill="none" stroke="#000" stroke-width="${HAIR}" stroke-dasharray="0.6 0.4" opacity="0.55"/>`;
}
const IW = INSERT.len, IH = INSERT.headH, IOY = INSERT.headY0;   // insert trim frame: u 0-86, y 3.30-47.70

// ------------------------------------------------------------------ plate list
export function plateJobs() {
  const J = [];
  const add = (file, pg) => J.push({ file, pg });
  add('the-switch-01-FRONT-composite-OFF.pdf', page({ code: '01', title: 'FRONT COMPOSITE \u00B7 OFF (proof, not a plate)', view: 'FRONT VIEW',
    sub: `Front ply = through-dyed violet 350 gsm matched to ${PMS.violet}. NO INK on the front ply: colour shown for position only. Seen through the 16 \u00D7 7 capsule slot: insert print, OFF position.`,
    art: frontComposite(0),
    notes: [`Slot x ${SLOT.x0}-${SLOT.x1}, y ${SLOT.y0}-${SLOT.y1}, r ${SLOT.r}. Knob \u00D8${KNOB.d} centred (${(INSERT.x0 + KNOB.u).toFixed(2)}, ${KNOB.y.toFixed(2)}). Night Ink track x ${INSERT.x0 + TRACK.u0}-${INSERT.x0 + TRACK.u1}. Thumb notch r ${NOTCH.r} at (${NOTCH.cx}, ${NOTCH.cy}).`],
    swatches: [[INK.violet, `stock \u2248 ${PMS.violet}`], [INK.night, PMS.ink], [INK.blue, PMS.blue], [INK.warm, 'Warm White stock']] }));
  add('the-switch-02-FRONT-composite-ON.pdf', page({ code: '02', title: 'FRONT COMPOSITE \u00B7 ON (proof, not a plate)', view: 'FRONT VIEW', padR: 0,
    sub: `Insert pulled ${PULL.toFixed(2)} mm: it protrudes past the mouth to x ${CARD.w + PULL}. Knob at (${(INSERT.x0 + KNOB.u + PULL).toFixed(2)}, ${KNOB.y.toFixed(2)}); the Night Ink field now sits at x ${INSERT.x0 + TRACK.u0 + PULL}-${INSERT.x0 + TRACK.u1 + PULL}, hidden under the front ply.`,
    art: frontComposite(PULL),
    notes: [`Head stops on the rail step at x ${RAIL.step}.00 (head x ${INSERT.x0 + PULL}-${INSERT.x0 + PULL + INSERT.head}). Detent clicks at OFF and ON.`],
    swatches: [[INK.violet, `stock \u2248 ${PMS.violet}`], [INK.night, PMS.ink], [INK.blue, PMS.blue], [INK.warm, 'Warm White stock']] }));
  add('the-switch-03-BACK-composite.pdf', page({ code: '03', title: `BACK PLY COMPOSITE \u00B7 ${PMS.violet} letterpress`, view: 'BACK VIEW (mouth and notch on the LEFT)',
    sub: `Warm White cotton 350 gsm. One colour: ${PMS.violet} letterpress (mark + type). Type DM Sans 500/400 (stand-in for Satoshi). ${PLACEHOLDER}.`,
    art: backComposite(),
    notes: [`Mark s ${MARK.s} = ${MARK.w.toFixed(2)} mm wide at x ${MARK.x}-${(MARK.x + MARK.w).toFixed(2)}, y ${MARK.y}-${(MARK.y + MARK.h).toFixed(2)}; dots \u00D8${MARK_DOTS[0].d.toFixed(2)}. Safe zone 3 mm respected (nearest ink 7.00 mm from trim; 9 mm from the notch).`],
    swatches: [[INK.violet, PMS.violet], [INK.warm, 'Warm White cotton']] }));
  add('the-switch-04-DIE-FRONT.pdf', page({ code: '04', title: 'DIE \u00B7 FRONT PLY (100% K = cut)', view: 'FRONT VIEW',
    sub: 'Steel-rule cut: outline (square corners), capsule slot 16.00 \u00D7 7.00 r 3.50, thumb notch r 5.00. Cut from the face side so the roll-over edge faces up. No creases.',
    art: die(P.ply()) + die(P.slot()), notes: ['Tolerance \u00B1 0.10 mm on slot position relative to the outline. Slot ends are the registration reference for the insert print.'] }));
  add('the-switch-05-DIE-BACK.pdf', page({ code: '05', title: 'DIE \u00B7 BACK PLY (100% K = cut)', view: 'BACK VIEW (printed side up)',
    sub: 'Steel-rule cut after letterpress: outline (square corners) + thumb notch r 5.00 at back-view (0, 25.5). Register the die to the letterpress sheet marks.',
    art: die(P.plyBack()), notes: ['Back ply is printed BEFORE die-cutting and assembly.'] }));
  add('the-switch-06-DIE-RAILS.pdf', page({ code: '06', title: `DIE \u00B7 RAILS (${PLY.rails} mm board, 100% K = cut)`, view: 'FRONT VIEW',
    sub: `One U-shaped piece: stop rail x 0-${RAIL.stop}; top/bottom rails ${RAIL.wide.toFixed(2)} wide for x ${RAIL.stop}-${RAIL.step}, ${RAIL.narrow.toFixed(2)} wide for x ${RAIL.step}-89. Detent notches ${RAIL.detDepth} deep at x ${RAIL.det.map(d => d.join('-')).join(' and ')} (top rail only).`,
    art: die(P.rails()) + `<g stroke="${K}" stroke-width="${HAIR * 0.6}" fill="none" stroke-dasharray="0.4 0.4"><path d="M${RAIL.step} 0V51"/></g>` + txt(RAIL.step + 0.8, 25.5, 'step x 20.00', { size: 1.3 }) + txt(6.75, 6.2, 'OFF', { size: 1.2, anchor: 'middle' }) + txt(15.75, 6.2, 'ON', { size: 1.2, anchor: 'middle' }),
    notes: ['Channel 45.00 (x 3-20) and 43.60 (x 20-89). Detent notches r 0.81 arcs: if the steel rule cannot hold the radius, laser-cut the rails. Tolerance \u00B1 0.05 mm on channel widths.'] }));
  add('the-switch-07-DIE-INSERT.pdf', page({ w: IW, h: IH, oy: IOY, code: '07', title: 'DIE \u00B7 INSERT (100% K = cut)', view: 'INSERT VIEW, printed side up (head on the left)',
    sub: `Warm White 350 gsm (\u2248 ${PLY.insert} mm). 86.00 long; head 8.00 \u00D7 44.40, body 43.00 tall; 0.40 \u00D7 1.50 mm detent bump on the head's top edge (insert u 3.0-4.5). Trim box = head height; the bump stands 0.40 above it.`,
    art: die(P.insert()), notes: ['Grain LONG (parallel to the pull) so the insert stays flat. Cut after printing, registered to the print.'] }));
  add('the-switch-08-PRINT-INSERT-composite.pdf', page({ w: IW, h: IH, oy: IOY, code: '08', title: `INSERT PRINT \u00B7 ${PMS.ink} + ${PMS.blue}`, view: 'INSERT VIEW',
    sub: `Two spots, offset or screen (or HP Indigo with Pantone-matched inks). Night Ink field u ${TRACK.u0}-${TRACK.u1}, y ${TRACK.y0}-${TRACK.y1}; Electric Blue knob \u00D8${KNOB.d} at (${KNOB.u}, ${KNOB.y}). Rest of the insert unprinted.`,
    art: `<path d="${P.insert()}" fill="${INK.warm}"/>${insertTrack()}${insertKnob()}` + die(P.insert(), K, HAIR) ,
    notes: ['Fields do not touch (0.90 mm gap): no trap. CMYK fallback (brand book): 5255 C = C85 M90 Y40 K60; 2727 C = C82 M58 Y0 K0. Print-to-die registration \u00B1 0.20 mm.'],
    swatches: [[INK.night, PMS.ink], [INK.blue, PMS.blue], [INK.warm, 'Warm White stock']] }));
  add('the-switch-09-PRINT-INSERT-5255C.pdf', page({ w: IW, h: IH, oy: IOY, code: '09', title: `SEPARATION \u00B7 ${PMS.ink} (100% K = ink)`, view: 'INSERT VIEW',
    sub: 'Night Ink track field, solid 100 %. Field extends 2 mm past the slot top and bottom so the slot never shows paper above or below it.',
    art: insertTrack(K) + die(P.insert(), K, HAIR * 0.6).replace('stroke=', 'stroke-dasharray="0.6 0.4" stroke='), notes: ['Dashed line = insert die, for position only (do not image).'] }));
  add('the-switch-10-PRINT-INSERT-2727C.pdf', page({ w: IW, h: IH, oy: IOY, code: '10', title: `SEPARATION \u00B7 ${PMS.blue} (100% K = ink)`, view: 'INSERT VIEW',
    sub: `Electric Blue knob, solid 100 %, \u00D8${KNOB.d} at (${KNOB.u}, ${KNOB.y}). Opaque: double hit if needed so the blue reads clean on Warm White.`,
    art: insertKnob(K) + die(P.insert(), K, HAIR * 0.6).replace('stroke=', 'stroke-dasharray="0.6 0.4" stroke='), notes: ['Dashed line = insert die, for position only (do not image).'] }));
  add('the-switch-11-LP-BACK-2685C.pdf', page({ code: '11', title: `LETTERPRESS \u00B7 BACK PLY \u00B7 ${PMS.violet} (100% K = ink)`, view: 'BACK VIEW, right-reading (platemaker flips for the photopolymer)',
    sub: 'One photopolymer plate: whole PhE mark (strokes + three dots) and all type. Light-to-medium impression, max bite 0.10 mm: the reverse of this ply is the inside of the sleeve and the insert slides over it.',
    art: backArt(K, true) + die(P.plyBack(), K, HAIR * 0.6).replace('stroke=', 'stroke-dasharray="0.6 0.4" stroke='),
    notes: [`Min line: mark stroke ${MARK.sw.toFixed(2)} mm; type 6.5 pt caps at 500 weight. ${PLACEHOLDER}. Dashed = die, position only.`] }));
  const glue = `<path d="${P.glue()}" fill="${K}"/>` + die(P.rails(), K, HAIR * 0.6).replace('stroke=', 'stroke-dasharray="0.6 0.4" stroke=') + die(P.ply(), K, HAIR * 0.6).replace('stroke=', 'stroke-dasharray="0.3 0.5" stroke=');
  add('the-switch-12-GLUE-MAP.pdf', page({ code: '12', title: 'GLUE MAP (100% K = adhesive)', view: 'FRONT VIEW (same footprint on both rail faces)',
    sub: `Adhesive on the rails only, both faces: rails to the front ply and rails to the back ply. Held back ${GLUE_BACKOFF} mm from every channel edge and clear of the detent notches. The insert is FREE: no glue, no tape on it.`,
    art: glue, notes: ['Use a thin, non-migrating film adhesive or a PVA with minimal squeeze; 3M 467MP transfer tape die-cut to this shape is ideal for prototypes. Dashed = rail die / sleeve outline.'] }));
  return J;
}

// ------------------------------------------------------------------ assembly drawing (A4 landscape)
function assemblySheet() {
  const PW = 297, PH = 210; const k = 1.35;          // drawing scale 1.35 : 1
  const plan = (ox, oy, pull, label) => {
    const dx = INSERT.x0 + pull;
    return `<g transform="translate(${ox} ${oy}) scale(${k})">
<path d="${P.ply()}" fill="${INK.violet}" fill-opacity="0.08" stroke="${INK.violet}" stroke-width="0.12"/>
<path d="${P.rails()}" fill="${INK.violet}" fill-opacity="0.28" stroke="${INK.violet}" stroke-width="0.1"/>
<path d="${P.insert(dx)}" fill="${INK.warm}" fill-opacity="0.85" stroke="#6e6a7a" stroke-width="0.1"/>
<g transform="translate(${dx} 0)">${insertTrack()}${insertKnob()}</g>
<path d="${P.slot()}" fill="none" stroke="${K}" stroke-width="0.16"/>
<path d="${P.ply()}" fill="none" stroke="${K}" stroke-width="0.14"/>
</g>${txt(ox, oy - 3, label, { size: 3.0, weight: 500 })}`;
  };
  const dim = (x1, y1, x2, y2, s, o = {}) => `<g stroke="${K}" stroke-width="0.12"><path d="M${f2(x1)} ${f2(y1)}L${f2(x2)} ${f2(y2)}"/><path d="M${f2(x1)} ${f2(y1 - 1)}v2M${f2(x2)} ${f2(y2 - 1)}v2"/></g>${txt((x1 + x2) / 2, y1 - 1.4, s, { size: 2.2, anchor: 'middle' })}`;
  const ox1 = 14, oy1 = 30, ox2 = 150, oy2 = 30;
  // section through the slot (x 60-89 region, y = 39.5), exaggerated thickness x 8
  const sx = 14, sy = 150, sk = 2.6, tk = 5;
  const layer = (x0, x1, z0, z1, fill, stroke = 'none') => `<rect x="${f2(sx + x0 * sk)}" y="${f2(sy - z1 * sk * tk)}" width="${f2((x1 - x0) * sk)}" height="${f2((z1 - z0) * sk * tk)}" fill="${fill}" stroke="${stroke}" stroke-width="0.12"/>`;
  const zb = PLY.back, zr = PLY.back + PLY.rails;
  let sec = '';
  const X0 = 50, X1 = 92;   // section from x = 50 to 92 (mouth at 89)
  const L = (a, b, z0, z1, f) => layer(a - X0, b - X0, z0, z1, f);
  sec += L(X0, 89, 0, zb, '#E8E2D7');                                           // back ply
  sec += L(X0, SLOT.x0, zr, zr + PLY.front, INK.violet) + L(SLOT.x1, 89, zr, zr + PLY.front, INK.violet);   // front ply cut at the slot
  const ins = (pull) => L(X0, INSERT.x0 + INSERT.len + pull, zb, zb + PLY.insert, '#F4F1EB');
  sec += ins(0);
  sec += `<rect x="${f2(sx + (INSERT.x0 + TRACK.u0 - X0) * sk)}" y="${f2(sy - (zb + PLY.insert) * sk * tk - 0.8)}" width="${f2((TRACK.u1 - TRACK.u0) * sk)}" height="0.8" fill="${INK.night}"/>`;
  sec += `<rect x="${f2(sx + (INSERT.x0 + KNOB.u - KNOB.d / 2 - X0) * sk)}" y="${f2(sy - (zb + PLY.insert) * sk * tk - 0.8)}" width="${f2(KNOB.d * sk)}" height="0.8" fill="${INK.blue}"/>`;
  sec += [['back ply 0.45', PLY.back / 2], ['insert 0.43 (free)', zb + PLY.insert / 2], ['front ply 0.43', zr + PLY.front / 2]].map(([l, z]) => txt(sx + (X1 - X0) * sk + 3, sy - z * sk * tk + 0.8, l, { size: 2 })).join('');
  sec += [`SECTION A-A through the slot (y 39.50), OFF, x 50-92 (mouth at x 89). Thickness exaggerated \u00D7${tk}.`, `Front ply ${PLY.front} \u00B7 channel ${PLY.rails} (rails sit outside this section) \u00B7 insert ${PLY.insert} \u00B7 back ply ${PLY.back}`, `= ${PLY.total.toFixed(2)} mm + glue film \u2248 1.45 mm.`].map((l, i) => txt(sx, sy + 7 + i * 3.4, l, { size: 2.2 })).join('');
  sec += dim(sx + (SLOT.x0 - X0) * sk, sy - PLY.total * sk * tk - 5, sx + (SLOT.x1 - X0) * sk, sy - PLY.total * sk * tk - 5, 'slot 16.00');
  const notes = [
    'ORDER OF WORK', '1  Letterpress the back-ply sheet (2685 C), let cure 24 h.', '2  Print the insert sheet: 5255 C field, then 2727 C knob.', '3  Die-cut: front ply (outline + slot + notch), back ply (outline + notch), rails (U piece), insert.',
    '4  Laminate transfer adhesive to both rail faces (glue map), kiss-cut with the rail die.', '5  Jig 1: back ply printed side DOWN, rails on top, registered on the stop rail and the outline.', '6  Drop the insert into the channel, head against the stop rail (OFF).',
    '7  Jig 2: front ply on top, slot over the knob; press 2 s. Check: knob concentric in the left cap \u00B1 0.30.', '8  Cycle each set OFF/ON 5 \u00D7: two clicks, no drag, no white sliver above or below the dark field.',
  ];
  const nb = notes.map((n, i) => txt(150, 122 + i * 4.6, n, { size: i ? 2.3 : 2.6, weight: i ? 400 : 500 })).join('');
  return { w: PW, h: PH, svg: `<svg xmlns="http://www.w3.org/2000/svg" width="${PW}mm" height="${PH}mm" viewBox="0 0 ${PW} ${PH}">
${txt(14, 12, 'PhE \u00B7 THE SWITCH \u00B7 13 \u00B7 MECHANISM + ASSEMBLY DRAWING', { size: 3.4, weight: 500 })}
${txt(14, 17, 'Plan views at 1.35 : 1, front view, layers ghosted (violet = front ply outline, mid violet = rails, Warm White = insert). Dimensions in mm from trim top-left.', { size: 2.3 })}
${plan(ox1, oy1, 0, 'OFF \u00B7 insert home against the stop rail')}${plan(ox2, oy2, PULL, `ON \u00B7 pulled ${PULL.toFixed(2)} mm, head on the rail step`)}
${dim(ox2 + 89 * k, oy2 + 51 * k + 6, ox2 + 98 * k, oy2 + 51 * k + 6, '9.00')}
${dim(ox1 + 64 * k, oy1 + 51 * k + 6, ox1 + 80 * k, oy1 + 51 * k + 6, 'slot 64.00-80.00')}
${sec}${nb}
${txt(14, 204, 'All values from src/design.mjs. Tolerances: die \u00B1 0.10, rail channel \u00B1 0.05, print-to-die \u00B1 0.20, slot-to-knob after assembly \u00B1 0.30 (absorbed by the 0.90 mm clearance in the slot caps).', { size: 2.1 })}
</svg>` };
}

function htmlDoc(pg) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${fontFaceCSS()}
@page{size:${f2(pg.w)}mm ${f2(pg.h)}mm;margin:0}html,body{margin:0;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}svg{display:block}</style></head><body>${pg.svg}</body></html>`;
}

export async function renderPlates(browser, dir = path.join(OUT, 'print')) {
  fs.mkdirSync(dir, { recursive: true });
  const jobs = plateJobs(); jobs.push({ file: 'the-switch-13-ASSEMBLY-drawing.pdf', pg: assemblySheet() });
  const src = path.join(dir, '.src'); fs.mkdirSync(src, { recursive: true });
  const page = await browser.newPage(); const out = [];
  for (const j of jobs) {
    const html = htmlDoc(j.pg); const hf = path.join(src, j.file.replace('.pdf', '.html')); fs.writeFileSync(hf, html);
    await page.goto('file://' + hf); await page.evaluate(() => document.fonts.ready);
    await page.pdf({ path: path.join(dir, j.file), preferCSSPageSize: true, printBackground: true });
    out.push(j.file);
  }
  await page.close();
  return out;
}
