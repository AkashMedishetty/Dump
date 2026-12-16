// GOBO — print / production files. Vector PDFs via Playwright (Chromium), plus DXF + SVG for the laser / etch shop.
import fs from 'fs';
import os from 'os';
import path from 'path';
import { createRequire } from 'module';
import { pathToFileURL } from 'url';
import * as g from './geom.mjs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const { TW, TH, BLEED, PLATES, COL, CUT, SLOTS, DOTS_MM, TYPE, FONT_FILE } = g;
const OUT = path.join(g.GOBO, 'print');
const M = 17;                                 // page margin around trim (bleed 3 + crop marks + slug)
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'gobo-print-'));

const fontCSS = `@font-face{font-family:'DM Sans';src:url('${pathToFileURL(FONT_FILE).href}') format('truetype');font-weight:100 1000;font-style:normal}
*{margin:0;padding:0}html,body{background:#fff}svg{display:block}text{font-family:'DM Sans',sans-serif}`;

function cropMarks() {
  const k = 0.12, o = BLEED, L = 5; let s = `<g stroke="#000" stroke-width="${k}" fill="none">`;
  for (const x of [0, TW]) for (const y of [0, TH]) {
    const sx = x === 0 ? -1 : 1, sy = y === 0 ? -1 : 1;
    s += `<line x1="${x + sx * o}" y1="${y}" x2="${x + sx * (o + L)}" y2="${y}"/><line x1="${x}" y1="${y + sy * o}" x2="${x}" y2="${y + sy * (o + L)}"/>`;
  }
  // centre marks
  s += `<line x1="${TW / 2}" y1="${-o}" x2="${TW / 2}" y2="${-o - 3}"/><line x1="${TW / 2}" y1="${TH + o}" x2="${TW / 2}" y2="${TH + o + 3}"/>`;
  s += `<line x1="${-o}" y1="${TH / 2}" x2="${-o - 3}" y2="${TH / 2}"/><line x1="${TW + o}" y1="${TH / 2}" x2="${TW + o + 3}" y2="${TH / 2}"/>`;
  return s + '</g>';
}
const guides = () => `<g fill="none" stroke-width="0.08"><path d="${g.cardPath()}" stroke="#00AEEF" stroke-dasharray="0.6 0.4"/>
  <rect x="${-BLEED}" y="${-BLEED}" width="${TW + 2 * BLEED}" height="${TH + 2 * BLEED}" stroke="#EC008C" stroke-dasharray="0.6 0.4"/>
  <rect x="${g.SAFE}" y="${g.SAFE}" width="${TW - 2 * g.SAFE}" height="${TH - 2 * g.SAFE}" stroke="#00A651" stroke-dasharray="0.3 0.5"/></g>`;

function slug(side, plate) {
  const y1 = TH + BLEED + 7.9, y0 = -BLEED - 9.6;
  const t = (x, y, str, o = '') => `<text x="${x}" y="${y}" font-size="1.7" font-weight="500" fill="#000" ${o}>${str}</text>`;
  return t(-BLEED, y0, `PurpleHat Events · PhE business card “GOBO” · Akash Medishetty, CTO · ${side.toUpperCase()}, viewed from the ${side}`) +
    t(-BLEED, y0 + 2.4, `${plate.file}.pdf`, 'font-weight="400" opacity=".7"') +
    t(-BLEED, y1, plate.title, 'font-size="1.55"') +
    t(-BLEED, y1 + 2.3, 'Trim CR80 85.60 × 53.98 mm r 3.18 · 0.6 mm 304 stainless, brushed grain → , black PVD · bleed 3 · safe 3 · scale 1:1', 'font-size="1.35" font-weight="400" opacity=".75"') +
    t(-BLEED, y1 + 4.4, g.PLACEHOLDER_NOTE, 'font-size="1.35" font-weight="400" opacity=".75"') +
    `<g font-size="1.35" text-anchor="end"><text x="${TW + BLEED}" y="${y1 + 4.4}"><tspan fill="#00AEEF">— trim</tspan>  <tspan fill="#EC008C">— bleed</tspan>  <tspan fill="#00A651">— safe</tspan></text></g>`;
}

function platePage(side, plate, withGuides = true) {
  const pw = TW + 2 * M, ph = TH + 2 * M;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${pw}mm" height="${ph}mm" viewBox="${-M} ${-M} ${pw} ${ph}">${plate.svg()}${withGuides ? guides() : ''}${cropMarks()}${slug(side, plate)}</svg>`;
  return { html: `<!doctype html><html><head><meta charset="utf-8"><style>@page{size:${pw}mm ${ph}mm;margin:0}${fontCSS}</style></head><body>${svg}</body></html>`, svg };
}

// ---------------------------------------------------------------- production drawing (A4 landscape, 2:1)
function drawingPage() {
  const k = 2, ox = 24, oy = 34; const A4w = 297, A4h = 210;
  const P = (x, y) => [ox + x * k, oy + y * k];
  const t = (x, y, s, o = {}) => `<text x="${x}" y="${y}" font-size="${o.size || 2.6}" font-weight="${o.w || 400}" fill="${o.fill || '#000'}" text-anchor="${o.a || 'start'}"${o.op ? ` opacity="${o.op}"` : ''}>${s}</text>`;
  const dim = (x1, y1, x2, y2, label, off = 6, vertical = false) => {
    let s = '<g stroke="#000" stroke-width="0.18" fill="none">';
    if (!vertical) { const y = y1 - off; s += `<line x1="${x1}" y1="${y1 - 1}" x2="${x1}" y2="${y - 1.5}"/><line x1="${x2}" y1="${y2 - 1}" x2="${x2}" y2="${y - 1.5}"/><line x1="${x1}" y1="${y}" x2="${x2}" y2="${y}" marker-start="url(#ar)" marker-end="url(#ar)"/>`; s += '</g>' + t((x1 + x2) / 2, y - 1.2, label, { a: 'middle', size: 2.4 }); }
    else { const x = x1 - off; s += `<line x1="${x1 - 1}" y1="${y1}" x2="${x - 1.5}" y2="${y1}"/><line x1="${x2 - 1}" y1="${y2}" x2="${x - 1.5}" y2="${y2}"/><line x1="${x}" y1="${y1}" x2="${x}" y2="${y2}" marker-start="url(#ar)" marker-end="url(#ar)"/>`; s += '</g>' + `<text x="${x - 1.4}" y="${(y1 + y2) / 2}" font-size="2.4" text-anchor="middle" transform="rotate(-90 ${x - 1.4} ${(y1 + y2) / 2})">${label}</text>`; }
    return s;
  };
  let s = `<defs><marker id="ar" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="3" markerHeight="3" orient="auto-start-reverse"><path d="M0 0L6 3L0 6z" fill="#000"/></marker></defs>`;
  s += t(14, 14, 'PhE business card “GOBO” — production drawing, front view, scale 2:1', { size: 4.2, w: 500 });
  s += t(14, 20, 'PurpleHat Events · Akash Medishetty, Chief Technology Officer · all dimensions in mm from trim top-left · ' + g.PLACEHOLDER_NOTE, { size: 2.5, op: 0.7 });
  // card
  s += `<g transform="translate(${ox} ${oy}) scale(${k})">`;
  s += `<path d="${g.cardPath()}" fill="#1b1b1e" stroke="#000" stroke-width="0.1"/>`;
  // grain lines
  for (let y = 1.2; y < TH; y += 1.1) s += `<line x1="0.6" y1="${y}" x2="${TW - 0.6}" y2="${y}" stroke="#fff" stroke-width="0.04" opacity="${0.06 + 0.06 * ((y * 7.3) % 1)}"/>`;
  s += `<path d="${SLOTS.map(c => g.polyD(c.pts)).join('')}" fill="#fff"/>`;
  s += `<path d="${CUT.filter(c => c.dot).map(c => g.polyD(c.pts)).join('')}" fill="${COL.resin}"/>`;
  s += `<path d="${TYPE.front.map(r => r.d).join('')}" fill="${COL.steel}"/>`;
  s += `<path d="${g.cardPath()}" fill="none" stroke="#00AEEF" stroke-width="0.12"/>`;
  s += '</g>';
  // dimensions
  const [x0, y0] = P(0, 0), [x1, y1] = P(TW, TH);
  s += dim(x0, y0, x1, y0, '85.60', 9);
  s += dim(x0, y0, x0, y1, '53.98', 9, true);
  const [mx0] = P(7, 0), [mx1] = P(71, 0);
  s += dim(mx0, y0, mx1, y0, 'mark 64.00  (x 7.00 → 71.00)', 3.5);
  const [, my0] = P(0, 7), [, my1] = P(0, 30.30);
  s += dim(x0, my0, x0, my1, '23.30', 3.5, true);
  // callouts
  const call = (cx, cy, ty, lines) => { const [ax, ay] = P(cx, cy); const tx = 205; let o = `<g stroke="#000" stroke-width="0.18" fill="none"><circle cx="${ax}" cy="${ay}" r="0.9"/><polyline points="${ax + 0.9},${ay} ${tx - 6},${ay} ${tx - 2},${ty - 0.9}"/></g>`; lines.forEach((l, i) => o += t(tx, ty + i * 3.3, l, { size: 2.4, w: i ? 400 : 500 })); return o; };
  const dE = DOTS_MM[2], dh = DOTS_MM[1], dP = DOTS_MM[0];
  s += call(70.9, 8.93, 44, ['CUT slots 3.50 wide, round ends', 'through-etch both sides (or fibre laser + deburr)', 'min. steel web 1.05 (P-dot, E-dot), 1.28 (h-dot)', 'P counter open via 7.2 neck: no drop-outs']);
  s += call(dE.cx + 1.86, dE.cy, 80, ['RESIN aperture ×3, Ø 3.72', `centres (${dP.cx.toFixed(2)}, ${dP.cy.toFixed(2)}) · (${dh.cx.toFixed(2)}, ${dh.cy.toFixed(2)})`, `(${dE.cx.toFixed(2)}, ${dE.cy.toFixed(2)}) · translucent UV resin,`, 'Pantone 2727 C tint, flush both faces, polished']);
  s += call(80.4, 39.2, 108, ['LASER-MARK type: ablate PVD to bright steel', 'DM Sans 500 (outlined) · 9.5 / 6.8 (+100) / 7 pt', 'baselines 40.40 · 44.20 · 48.00', 'left col x 7.00 · right col flush right x 78.60']);
  s += call(TW, TH - 6, 135, ['OUTLINE CR80, r 3.18 (ISO/IEC 7810 ID-1)', 'edges deburred, 0.05 edge break', 'black PVD on all faces and slot walls']);
  // grain arrow
  const [gx, gy] = P(0, TH + 6);
  s += `<g stroke="#000" stroke-width="0.25"><line x1="${gx}" y1="${gy}" x2="${gx + 40}" y2="${gy}" marker-end="url(#ar)"/></g>` + t(gx + 43, gy + 0.9, 'GRAIN: brushed #4 / satin, horizontal, parallel to the 85.60 edge — before PVD', { size: 2.4, w: 500 });
  // order of operations + finish table
  const ops = ['1  Cut blanks from 0.6 mm 304 sheet, grain horizontal (brushed #4 / satin).', '2  Through-etch CUT plate from both faces (photo-chemical) — or fibre-laser cut, then deburr + tumble.', '3  Black PVD (TiCN / DLC, satin black, ~1–2 µm) on all faces and slot walls.', '4  Fibre-laser ablate LASER plate (front type; back edition no.) to bright steel. Register to the cut.', '5  Tape back face, fill RESIN apertures with translucent 2727-tinted UV resin, cure; repeat from back.', '6  Polish resin flush both faces; final QC: light test through slots onto a wall at 4× (see SPEC).'];
  ops.forEach((l, i) => s += t(14, 166 + i * 5.2, l, { size: 2.7 }));
  s += t(14, 160, 'ORDER OF OPERATIONS', { size: 2.6, w: 500 });
  s += t(205, 160, 'COLOUR / MATERIAL', { size: 2.6, w: 500 });
  [['#1b1b1e', 'Black PVD, satin, brushed grain'], [COL.steel, 'Bright 304 steel (laser ablation)'], [COL.resin, 'Resin: Pantone 2727 C, translucent'], ['#ffffff', 'Open (through-cut) — shows surface/light']].forEach(([c, l], i) => s += `<rect x="205" y="${163.5 + i * 5}" width="6" height="3.4" fill="${c}" stroke="#000" stroke-width="0.12"/>` + t(213, 166.3 + i * 5, l, { size: 2.4 }));
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${A4w}mm" height="${A4h}mm" viewBox="0 0 ${A4w} ${A4h}">${s}</svg>`;
  return `<!doctype html><html><head><meta charset="utf-8"><style>@page{size:${A4w}mm ${A4h}mm;margin:0}${fontCSS}</style></head><body>${svg}</body></html>`;
}

export async function buildPrint() {
  fs.mkdirSync(path.join(OUT, 'cnc'), { recursive: true });
  const browser = await chromium.launch(); const page = await browser.newPage();
  const files = [];
  const pdf = async (html, file) => {
    const hp = path.join(TMP, file + '.html'); fs.writeFileSync(hp, html);
    await page.goto(pathToFileURL(hp).href); await page.evaluate(() => document.fonts.ready);
    const out = path.join(OUT, file + '.pdf'); await page.pdf({ path: out, preferCSSPageSize: true, printBackground: true }); files.push(out);
  };
  for (const side of ['front', 'back']) for (const plate of PLATES[side]) await pdf(platePage(side, plate).html, plate.file);
  await pdf(drawingPage(), 'GOBO-05-NOTE-production-drawing-A4');
  // preview PNGs of plates (for review / the QA loop)
  const prevDir = path.join(OUT, 'preview'); fs.mkdirSync(prevDir, { recursive: true });
  for (const side of ['front', 'back']) for (const plate of PLATES[side]) {
    const { svg } = platePage(side, plate); const hp = path.join(TMP, 'pv.html');
    fs.writeFileSync(hp, `<!doctype html><html><head><style>${fontCSS}</style></head><body>${svg.replace(/width="[\d.]+mm" height="[\d.]+mm"/, 'width="1380" height="982"')}</body></html>`);
    await page.setViewportSize({ width: 1380, height: 982 }); await page.goto(pathToFileURL(hp).href); await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(prevDir, plate.file + '.png') });
  }
  {
    const hp = path.join(TMP, 'dw.html'); fs.writeFileSync(hp, drawingPage().replace(/width="297mm" height="210mm"/, 'width="2376" height="1680"'));
    await page.setViewportSize({ width: 2376, height: 1680 }); await page.goto(pathToFileURL(hp).href); await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(prevDir, 'GOBO-05-NOTE-production-drawing-A4.png') });
  }
  await browser.close();

  // CNC exchange files: DXF (mm, R12 polylines) + mm SVG
  const typePolys = TYPE.front.flatMap(r => g.flattenPath(r.d, 6));
  const editionPolys = TYPE.back.flatMap(r => g.flattenPath(r.d, 6));
  fs.writeFileSync(path.join(OUT, 'cnc', 'GOBO-front-CUT+OUTLINE.dxf'), g.dxf({ OUTLINE: [g.cardOutlinePts()], CUT: SLOTS.map(c => c.pts), RESIN: CUT.filter(c => c.dot).map(c => c.pts) }));
  fs.writeFileSync(path.join(OUT, 'cnc', 'GOBO-front-LASER-type.dxf'), g.dxf({ OUTLINE: [g.cardOutlinePts()], LASER: typePolys }));
  fs.writeFileSync(path.join(OUT, 'cnc', 'GOBO-back-LASER-edition.dxf'), g.dxf({ OUTLINE: [g.cardOutlinePts()], LASER: editionPolys }));
  const mmSvg = (inner) => `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="${TW}mm" height="${TH}mm" viewBox="0 0 ${TW} ${TH}">${inner}</svg>\n`;
  fs.writeFileSync(path.join(OUT, 'cnc', 'GOBO-front-all-layers.svg'), mmSvg(
    `<g id="OUTLINE"><path d="${g.cardPath()}" fill="none" stroke="#000" stroke-width="0.05"/></g>` +
    `<g id="CUT"><path d="${SLOTS.map(c => g.polyD(c.pts)).join('')}" fill="#FF0000"/></g>` +
    `<g id="RESIN"><path d="${CUT.filter(c => c.dot).map(c => g.polyD(c.pts)).join('')}" fill="#0000FF"/></g>` +
    `<g id="LASER"><path d="${TYPE.front.map(r => r.d).join('')}" fill="#00A651"/></g>`));
  fs.writeFileSync(path.join(OUT, 'cnc', 'GOBO-back-LASER-edition.svg'), mmSvg(`<g id="OUTLINE"><path d="${g.cardPath()}" fill="none" stroke="#000" stroke-width="0.05"/></g><g id="LASER"><path d="${TYPE.back.map(r => r.d).join('')}" fill="#00A651"/></g>`));
  fs.rmSync(TMP, { recursive: true, force: true });
  return files;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const files = await buildPrint(); console.log(files.map(f => path.relative(g.GOBO, f)).join('\n'));
}
