// Print plates for "Core": vector PDFs (Playwright / Chromium print) with 3 mm bleed, crop marks,
// registration targets and a slug line. Ink plates are drawn in the spot colour; every finish
// separation is 100 % black = finish.
import fs from 'fs';
import path from 'path';
import { C, f2 } from '../../../guidelines/src/lib.mjs';
import { CARD, PLY, MARK, HOLES, NFC, PMS, PLACEHOLDER, OUT, FONT_VAR, frontStrokes, backType, punchHoles, nfcFront, dieLine, trimPath, fontFaceCSS } from './design.mjs';

const SLUG = 16;                            // trim offset on the page
const PW = CARD.w + 2 * SLUG, PH = CARD.h + 2 * SLUG;
const K = '#000000';
const HAIR = 0.09;                          // 0.25 pt

function cropMarks(ox, oy, w, h, col = K) {
  const o = CARD.bleed + 1, L = 6; let s = `<g stroke="${col}" stroke-width="${HAIR}" fill="none">`;
  for (const [x, sx] of [[ox, -1], [ox + w, 1]]) for (const [y, sy] of [[oy, -1], [oy + h, 1]]) {
    s += `<path d="M${f2(x + sx * o)} ${f2(y)}h${f2(sx * L)}M${f2(x)} ${f2(y + sy * o)}v${f2(sy * L)}"/>`;
  }
  return s + '</g>';
}
function regTarget(x, y, col = K) {
  return `<g stroke="${col}" stroke-width="${HAIR}" fill="none"><circle cx="${f2(x)}" cy="${f2(y)}" r="1.6"/><circle cx="${f2(x)}" cy="${f2(y)}" r="0.8"/><path d="M${f2(x - 2.6)} ${f2(y)}h5.2M${f2(x)} ${f2(y - 2.6)}v5.2"/></g>`;
}
const slugText = (x, y, s, o = {}) => `<text x="${f2(x)}" y="${f2(y)}" font-family="'DM Sans'" font-size="${o.size || 1.9}" font-weight="${o.weight || 400}" fill="${o.fill || K}" text-anchor="${o.anchor || 'start'}" letter-spacing="0.04">${s}</text>`;

const wrap = (s, n) => { const out = []; let cur = ''; for (const w of s.split(' ')) { if ((cur + ' ' + w).trim().length > n) { out.push(cur.trim()); cur = w; } else cur += ' ' + w; } if (cur.trim()) out.push(cur.trim()); return out; };
/** One plate page. art is drawn in card coords (0..89, 0..51). */
function platePage({ title, sub, art, col = K, view = 'FRONT VIEW (face ply)', bleedGuide = false, notes = [] }) {
  const ox = SLUG, oy = SLUG;
  const guide = bleedGuide ? `<rect x="${-CARD.bleed}" y="${-CARD.bleed}" width="${CARD.w + 2 * CARD.bleed}" height="${CARD.h + 2 * CARD.bleed}" fill="none" stroke="${K}" stroke-width="${HAIR}" stroke-dasharray="0.8 0.6"/>` : '';
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${PW}mm" height="${PH}mm" viewBox="0 0 ${PW} ${PH}">
<g transform="translate(${ox} ${oy})">${art}${guide}</g>
${cropMarks(ox, oy, CARD.w, CARD.h, col === K ? K : K)}
${regTarget(6.5, PH / 2)}${regTarget(PW - 6.5, PH / 2)}
${slugText(ox + 2, 4.2, `PhE \u00B7 CORE \u00B7 ${title}`, { weight: 500, size: 2.0 })}
${wrap(sub, 98).map((l, i) => slugText(ox + 2, 6.7 + i * 2.15, l, { size: 1.6 })).join('')}
${[`Trim ${CARD.w} \u00D7 ${CARD.h} mm \u00B7 corner r ${CARD.r.toFixed(2)} \u00B7 bleed ${CARD.bleed} mm \u00B7 ${view}`, ...notes.flatMap(n => wrap(n, 98))].map((l, i) => slugText(ox + 2, PH - 10.4 + i * 2.15, l, { size: 1.6 })).join('')}
</svg>`;
}

function htmlDoc(pages, w = PW, h = PH) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${fontFaceCSS('file://' + FONT_VAR)}
@page{size:${w}mm ${h}mm;margin:0}html,body{margin:0;padding:0}svg{display:block;page-break-after:always;break-after:page}svg:last-child{break-after:auto}</style></head><body>${pages.join('\n')}</body></html>`;
}

// ------------------------------------------------------------------ plate list
export function plateJobs() {
  const nf = nfcFront();
  const jobs = [];
  jobs.push({
    file: 'core-01-PUNCH-face-ply.pdf',
    pages: [platePage({
      title: 'PLATE 1 · PUNCH (face ply only)', sub: `3 × Ø${(HOLES[0].r * 2).toFixed(2)} mm round steel punch through the 0.45 mm face ply. Do not punch core or back ply. 100% K = cut.`,
      art: punchHoles(K),
      notes: [`Centres (mm from trim top-left): ${HOLES.map(hh => `${hh.x.toFixed(2)}, ${hh.y.toFixed(2)}`).join('  ·  ')}.  Tolerance ±0.10 mm. Punch FIRST; pin-register all later plates to these holes.`],
    })],
  });
  jobs.push({
    file: 'core-02-LP-FRONT-2685C.pdf',
    pages: [platePage({
      title: `PLATE 2 · LP-FRONT · ${PMS.violet}`, sub: `Deep-impression letterpress, photopolymer plate (KF95 / 152 Shore D or equivalent). Strokes only: ${MARK.sw.toFixed(2)} mm monoline, round caps. Impression 0.25-0.35 mm.`,
      art: frontStrokes(C.violet), notes: ['Spot colour shown as screen preview. Make plate from all artwork at 100%. Dots are NOT printed: they are the punched holes (plate 1).'],
    }),
    platePage({ title: `PLATE 2 · LP-FRONT · plate film (100% K)`, sub: 'Same artwork as page 1, as black for plate exposure (right-reading, emulsion per platemaker).', art: frontStrokes(K) })],
  });
  jobs.push({
    file: 'core-03-LP-BACK-2685C.pdf',
    pages: [platePage({
      title: `PLATE 3 · LP-BACK · ${PMS.violet}`, sub: 'Letterpress, medium impression (0.15-0.20 mm) on the back ply. Type outlined: DM Sans 500 / 400 (Satoshi Medium when licensed).',
      art: backType(C.violet), view: 'BACK VIEW (back ply)', notes: [PLACEHOLDER + '.'],
    }),
    platePage({ title: 'PLATE 3 · LP-BACK · plate film (100% K)', sub: 'Same artwork as page 1 in black for plate exposure.', art: backType(K), view: 'BACK VIEW (back ply)' })],
  });
  // adhesive maps (front view). Glue everywhere except a 0.6 mm dry ring round each hole (no squeeze-out into the wells)
  const glueFace = `<defs><mask id="gm"><rect x="-3" y="-3" width="${CARD.w + 6}" height="${CARD.h + 6}" fill="#fff"/>${HOLES.map(hh => `<circle cx="${f2(hh.x)}" cy="${f2(hh.y)}" r="${(hh.r + 0.6).toFixed(3)}" fill="#000"/>`).join('')}</mask></defs><rect x="-3" y="-3" width="${CARD.w + 6}" height="${CARD.h + 6}" fill="${K}" mask="url(#gm)"/>`;
  const glueBack = `<defs><mask id="gb"><rect x="-3" y="-3" width="${CARD.w + 6}" height="${CARD.h + 6}" fill="#fff"/><circle cx="${f2(nf.x)}" cy="${f2(nf.y)}" r="${(NFC.recess / 2).toFixed(2)}" fill="#000"/></mask></defs><rect x="-3" y="-3" width="${CARD.w + 6}" height="${CARD.h + 6}" fill="${K}" mask="url(#gb)"/>`;
  jobs.push({
    file: 'core-04-MOUNT-adhesive.pdf',
    pages: [
      platePage({ title: 'PLATE 4a · MOUNT · face ply ↔ core', sub: 'Adhesive map (100% K = adhesive). Mount untrimmed sheets, then trim. 0.6 mm dry ring round each well so no glue shows on the blue floor.', art: glueFace, bleedGuide: true }),
      platePage({ title: 'PLATE 4b · MOUNT · core ↔ back ply (with optional NFC)', sub: `Adhesive map. White disc = NFC pocket Ø${NFC.recess} mm die-cut in the core, NTAG213 Ø${NFC.d} mm wet inlay seated in it (only if NFC is ordered; otherwise full coverage).`, art: glueBack, bleedGuide: true }),
    ],
  });
  const keep = NFC.recess / 2 + NFC.keep;
  jobs.push({
    file: 'core-05-NFC-recess-core.pdf',
    pages: [platePage({
      title: 'PLATE 5 · NFC POCKET (optional) · core ply die', sub: `Ø${NFC.recess} mm through-cut in the 0.35 mm core. Dashed ring = Ø${(2 * keep).toFixed(1)} mm keep-out: no impression on either face inside it.`,
      art: `<circle cx="${f2(nf.x)}" cy="${f2(nf.y)}" r="${(NFC.recess / 2).toFixed(2)}" fill="${K}"/><circle cx="${f2(nf.x)}" cy="${f2(nf.y)}" r="${keep.toFixed(2)}" fill="none" stroke="${K}" stroke-width="${HAIR}" stroke-dasharray="0.8 0.6"/>${dieLine(K, HAIR)}`,
      view: 'FRONT VIEW (core ply)', notes: [`Front-view centre ${nf.x.toFixed(2)}, ${nf.y.toFixed(2)} mm (= back-view ${NFC.xb.toFixed(1)}, ${NFC.yb.toFixed(1)}). Hairline = trim, for position only. Laminate AFTER both faces are printed.`],
    })],
  });
  jobs.push({
    file: 'core-06-TRIM-die-r110.pdf',
    pages: [platePage({
      title: 'PLATE 6 · TRIM / CORNER', sub: `Cutting die 89 × 51 mm, four corners r ${CARD.r.toFixed(2)} mm (= stroke cap radius). Cut the mounted ${PLY.total.toFixed(2)} mm triplex in one hit; sharp rule, no burnish, no edge paint.`,
      art: dieLine(K, 0.15), bleedGuide: true, notes: ['Dashed = bleed edge (3 mm), not a cut. Edge must show three clean plies: white / blue / white.'],
    })],
  });
  // composite proof
  const proofCard = (inner, ox, label) => `<g transform="translate(${ox} 20)"><path d="${trimPath()}" fill="${C.warm}" stroke="#bbb" stroke-width="0.08"/>${inner}${slugText(0, -4, label, { weight: 500, size: 2.2 })}</g>`;
  const holesBlue = HOLES.map(hh => `<circle cx="${f2(hh.x)}" cy="${f2(hh.y)}" r="${f2(hh.r)}" fill="${C.blue}"/>`).join('');
  const nfcGhost = `<circle cx="${f2(NFC.xb)}" cy="${f2(NFC.yb)}" r="${NFC.d / 2}" fill="none" stroke="${C.g400}" stroke-width="0.12" stroke-dasharray="0.6 0.6"/>`;
  const proofSVG = `<svg xmlns="http://www.w3.org/2000/svg" width="230mm" height="100mm" viewBox="0 0 230 100">
${proofCard(frontStrokes(C.violet) + holesBlue, 20, 'FRONT · face ply: LP strokes 2685 C + 3 punched wells to the 2727 C core')}
${proofCard(backType(C.violet) + nfcGhost, 121, 'BACK · back ply: LP type 2685 C · dashed = optional NFC (invisible)')}
${slugText(20, 84, `Composite proof, 1:1. Triplex ${PLY.face} + ${PLY.core} + ${PLY.back} = ${PLY.total.toFixed(2)} mm. Blue in this proof = the core showing through, never ink.`, { size: 2 })}
${slugText(20, 88, PLACEHOLDER + '.', { size: 2 })}</svg>`;
  jobs.push({ file: 'core-00-PROOF-composite.pdf', pages: [proofSVG], w: 230, h: 100 });

  // SRA3 punch imposition, 21-up, with the two pin-register holes in the gripper margin
  const SW_ = 320, SH_ = 450, cw = CARD.w + 6, ch = CARD.h + 6, cols = 3, rows = 7;
  const mx = (SW_ - cols * cw) / 2, my = (SH_ - rows * ch) / 2 + 6;
  let sheet = '';
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x = mx + c * cw + 3, y = my + r * ch + 3;
    sheet += `<g transform="translate(${f2(x)} ${f2(y)})">${punchHoles(K)}<path d="${trimPath()}" fill="none" stroke="#999" stroke-width="0.12"/></g>`;
  }
  const pins = [[60, 14], [SW_ - 60, 14]];
  const sheetSVG = `<svg xmlns="http://www.w3.org/2000/svg" width="${SW_}mm" height="${SH_}mm" viewBox="0 0 ${SW_} ${SH_}">${sheet}
${pins.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="2" fill="${K}"/>`).join('')}
${slugText(mx, 8, 'PhE · CORE · SRA3 320 × 450 · PUNCH imposition, 21-up (3 × 7), face ply. Black = punched. Grey = trim (position only).', { size: 3, weight: 500 })}
${slugText(mx, 24, 'Two Ø4 mm pin-register holes (gripper edge) are punched in the same hit. LP-FRONT, LP-BACK and mounting all register to these pins.', { size: 2.6 })}
${slugText(mx, SH_ - 8, 'Cards 89 × 51 on a 95 × 57 pitch (3 mm bleed each side). Core and back sheets carry the pin holes only. LP-BACK is imposed on the same 3 \u00D7 7 grid, in back view.', { size: 2.6 })}</svg>`;
  jobs.push({ file: 'core-07-SRA3-punch-imposition.pdf', pages: [sheetSVG], w: SW_, h: SH_ });
  return jobs;
}

export async function renderPlates(browser) {
  const dir = path.join(OUT, 'print'); fs.mkdirSync(dir, { recursive: true });
  const tmp = path.join(OUT, 'print/.src'); fs.mkdirSync(tmp, { recursive: true });
  const ctx = await browser.newContext(); const out = [];
  for (const j of plateJobs()) {
    const html = htmlDoc(j.pages, j.w || PW, j.h || PH);
    const hp = path.join(tmp, j.file.replace('.pdf', '.html')); fs.writeFileSync(hp, html);
    const p = await ctx.newPage(); await p.goto('file://' + hp); await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(dir, j.file), printBackground: true, preferCSSPageSize: true });
    await p.close(); out.push(j.file);
  }
  await ctx.close(); return out;
}
