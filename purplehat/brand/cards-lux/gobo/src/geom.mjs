// GOBO — single source of truth for the card's production geometry (units: mm, origin = trim top-left, y down).
// Logo geometry is imported read-only from the brand master (logo-geom.js via guidelines/src/lib.mjs): never retraced.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { createRequire } from 'module';
import { C, f2, W, H, DOTS, G } from '../../../guidelines/src/lib.mjs';
import { PERSON, PLACEHOLDER_NOTE } from '../../../guidelines/src/print.mjs';

const require = createRequire(import.meta.url);
const opentype = require('opentype.js');

export const HERE = path.dirname(fileURLToPath(import.meta.url));
export const GOBO = path.resolve(HERE, '..');
export const FONT_FILE = path.resolve(GOBO, '../../fonts/DMSans.ttf');           // brand/fonts/DMSans.ttf (variable; @font-face in HTML)
// Outlines for production come from the static DM Sans 500 instance (opentype.js mis-interpolates some variable glyphs).
export const FONT_500 = path.resolve(GOBO, '../../guidelines/assets/fonts/DMSans-500.ttf');
export { C, PERSON, PLACEHOLDER_NOTE };

// ------------------------------------------------------------------ format
export const TW = 85.60, TH = 53.98, R = 3.18, THICK = 0.6, BLEED = 3;
export const S = 0.14579;                       // mm per master logo unit
export const OX = 7.00, OY = 7.00;              // mark origin (top-left of the logo box)
export const PT = 25.4 / 72;                    // mm per point
export const SAFE = 3;

export const COL = {
  pvd: '#17171A', steel: '#B9BCC1', resin: C.blue, open: C.warm, violet: C.violet, ink: C.ink,
  pms: { resin: 'Pantone 2727 C (Electric Blue #2563EB)', pvd: 'Black PVD (TiCN/DLC), matte-satin', steel: 'Bare 304 stainless (laser-ablated)' },
};

// ------------------------------------------------------------------ cut geometry (from the production outline)
const toMM = ([u, v]) => [OX + u * S, OY + v * S];
function parseOutline(d) {
  return d.split('M').filter(Boolean).map(sub => sub.replace(/Z/g, '').trim().split('L').map(q => q.trim().split(/\s+/).map(Number)));
}
const RAW = parseOutline(G.outline);
const bboxOf = pts => { const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]); return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]; };
const NAMES = ['E-top', 'P', 'h', 'E-bowl', 'dot-P', 'dot-h', 'dot-E'];
export const CUT = RAW.map((pts, i) => { const mm = pts.map(toMM); return { id: NAMES[i], pts: mm, bbox: bboxOf(mm), dot: i >= 4 }; });
export const SLOTS = CUT.filter(c => !c.dot);
export const DOTS_MM = DOTS.map(d => ({ id: d.id, cx: OX + d.cx * S, cy: OY + d.cy * S, r: d.r * S }));
export const MARK_BOX = [OX, OY, OX + W * S, OY + H * S];
export const STROKE_MM = G.w * S;
export const polyD = pts => 'M' + pts.map(p => `${p[0].toFixed(4)} ${p[1].toFixed(4)}`).join('L') + 'Z';
export const mirrorPts = pts => pts.map(([x, y]) => [TW - x, y]);

// ------------------------------------------------------------------ type (outlined DM Sans 500)
const FONT = opentype.parse(fs.readFileSync(FONT_500).buffer);
const PLACEHOLDER = { phone: PERSON.phone, email: PERSON.email };
export const RUNS = {
  front: [
    { key: 'name', str: PERSON.name, x: 7.00, y: 40.40, pt: 9.5, track: 0, anchor: 'start' },
    { key: 'title', str: PERSON.title.toUpperCase(), x: 7.00, y: 44.20, pt: 6.8, track: 0.100, anchor: 'start' },
    { key: 'company', str: 'PurpleHat Events', x: 7.00, y: 48.00, pt: 7.0, track: 0, anchor: 'start' },
    { key: 'phone', str: PLACEHOLDER.phone, x: 78.60, y: 40.40, pt: 7.0, track: 0, anchor: 'end' },
    { key: 'email', str: PLACEHOLDER.email, x: 78.60, y: 44.20, pt: 7.0, track: 0, anchor: 'end' },
    { key: 'web', str: `${PERSON.web} · Hyderabad`, x: 78.60, y: 48.00, pt: 7.0, track: 0, anchor: 'end' },
  ],
  back: [
    { key: 'edition', str: 'No. 001 / 050', x: 78.60, y: 48.00, pt: 6.5, track: 0.02, anchor: 'end' },
  ],
};

/** Lay out one run: DM Sans 500 advances, GPOS kerning, tracking. Returns outlined mm path + bbox. */
export function layoutRun(run) {
  const size = run.pt * PT; const scale = size / FONT.unitsPerEm;
  const opts = { kerning: true };
  const glyphs = FONT.stringToGlyphs(run.str);
  const kt = FONT.position.getKerningTables('latn');
  const xs = []; let x = 0;
  glyphs.forEach((g, i) => {
    xs.push(x);
    x += g.advanceWidth * scale;
    if (i < glyphs.length - 1) x += FONT.position.getKerningValue(kt, g.index, glyphs[i + 1].index) * scale + run.track * size;
  });
  const total = x;
  const x0 = run.anchor === 'end' ? run.x - total : run.anchor === 'middle' ? run.x - total / 2 : run.x;
  let d = ''; let bb = [Infinity, Infinity, -Infinity, -Infinity];
  glyphs.forEach((g, i) => {
    const p = g.getPath(x0 + xs[i], run.y, size, opts, FONT);
    const pd = p.toPathData(4); if (pd) d += pd;
    const b = p.getBoundingBox(); if (isFinite(b.x1) && b.x2 > b.x1) bb = [Math.min(bb[0], b.x1), Math.min(bb[1], b.y1), Math.max(bb[2], b.x2), Math.max(bb[3], b.y2)];
  });
  return { ...run, d, bbox: bb, width: total, x0, size };
}
export const TYPE = { front: RUNS.front.map(r => layoutRun(r)), back: RUNS.back.map(r => layoutRun(r)) };

// ------------------------------------------------------------------ checks
export function checks() {
  const out = [];
  const all = [...TYPE.front.map(t => ({ ...t, side: 'front' })), ...TYPE.back.map(t => ({ ...t, side: 'back' }))];
  for (const t of all) {
    const [x1, y1, x2, y2] = t.bbox;
    const ok = x1 >= SAFE && y1 >= SAFE && x2 <= TW - SAFE && y2 <= TH - SAFE;
    out.push({ what: `${t.side}:${t.key}`, ok, info: `bbox ${x1.toFixed(2)}–${x2.toFixed(2)} × ${y1.toFixed(2)}–${y2.toFixed(2)} mm, ${t.pt} pt` });
  }
  // left/right columns must not collide (min gutter 3 mm)
  for (const [l, r] of [['name', 'phone'], ['title', 'email'], ['company', 'web']]) {
    const L = TYPE.front.find(t => t.key === l), Rr = TYPE.front.find(t => t.key === r);
    const gap = Rr.bbox[0] - L.bbox[2]; out.push({ what: `gutter ${l}/${r}`, ok: gap >= 3, info: `${gap.toFixed(2)} mm` });
  }
  // minimum steel web between cut features (sampled polygon distance)
  const segDist = (p, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1]; const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy); };
  const polyDist = (A, B) => { let m = Infinity; for (const p of A) for (let j = 0; j < B.length; j++) m = Math.min(m, segDist(p, B[j], B[(j + 1) % B.length])); return m; };
  const webs = [];
  for (let i = 0; i < CUT.length; i++) for (let j = i + 1; j < CUT.length; j++) {
    const a = CUT[i], b = CUT[j]; if (a.bbox[2] + 3 < b.bbox[0] || b.bbox[2] + 3 < a.bbox[0] || a.bbox[3] + 3 < b.bbox[1] || b.bbox[3] + 3 < a.bbox[1]) continue;
    webs.push({ a: a.id, b: b.id, d: polyDist(a.pts.filter((_, k) => k % 2 === 0), b.pts) });
  }
  webs.sort((p, q) => p.d - q.d);
  for (const w of webs.slice(0, 4)) out.push({ what: `web ${w.a}↔${w.b}`, ok: w.d >= THICK, info: `${w.d.toFixed(2)} mm (≥ ${THICK} mm = 1× thickness)` });
  // cut-to-edge and type-to-cut clearances
  const mb = MARK_BOX; out.push({ what: 'mark inside safe zone', ok: mb[0] >= SAFE && mb[1] >= SAFE && mb[2] <= TW - SAFE, info: `mark ${mb.map(v => v.toFixed(2)).join(', ')}` });
  const lowestCut = Math.max(...CUT.map(c => c.bbox[3])); const topType = Math.min(...TYPE.front.map(t => t.bbox[1]));
  out.push({ what: 'cut ↔ type clearance', ok: topType - lowestCut >= 3, info: `${(topType - lowestCut).toFixed(2)} mm` });
  out.push({ what: 'stroke slot width', ok: Math.abs(STROKE_MM - 3.5) < 0.01, info: `${STROKE_MM.toFixed(3)} mm` });
  out.push({ what: 'dot aperture', ok: true, info: DOTS_MM.map(d => `${d.id} Ø${(d.r * 2).toFixed(2)} @ (${d.cx.toFixed(2)}, ${d.cy.toFixed(2)})`).join('; ') });
  return out;
}

// ------------------------------------------------------------------ SVG plates (inner content, mm units, front-view or back-view coords)
export const cardPath = (x = 0, y = 0, w = TW, h = TH, r = R) =>
  `M${x + r} ${y}H${x + w - r}A${r} ${r} 0 0 1 ${x + w} ${y + r}V${y + h - r}A${r} ${r} 0 0 1 ${x + w - r} ${y + h}H${x + r}A${r} ${r} 0 0 1 ${x} ${y + h - r}V${y + r}A${r} ${r} 0 0 1 ${x + r} ${y}Z`;

const mirrorG = s => `<g transform="translate(${TW} 0) scale(-1 1)">${s}</g>`;
const slotsD = () => SLOTS.map(c => polyD(c.pts)).join('');
const dotsD = () => CUT.filter(c => c.dot).map(c => polyD(c.pts)).join('');
const typeD = side => TYPE[side].map(t => t.d).join('');

export const PLATES = {
  front: [
    { id: 'COMPOSITE', file: 'GOBO-front-00-composite-proof', title: 'Composite proof (visual only — no ink on this job)', svg: () => compositeFront() },
    { id: 'CUT', file: 'GOBO-front-01-CUT-through-etch', title: 'CUT · through-etch / fibre-laser · strokes + 3 dot apertures · 100% K = remove metal', svg: () => `<path d="${slotsD()}${dotsD()}" fill="#000"/>` },
    { id: 'RESIN', file: 'GOBO-front-02-RESIN-dots', title: 'RESIN · translucent Electric Blue UV resin (tint to Pantone 2727 C), flush both faces · 100% K = fill', svg: () => `<path d="${dotsD()}" fill="#000"/>` },
    { id: 'LASER', file: 'GOBO-front-03-LASER-ablate-type', title: 'LASER-MARK · fibre-laser ablation through PVD to bright steel · 100% K = ablate', svg: () => `<path d="${typeD('front')}" fill="#000"/>` },
    { id: 'OUTLINE', file: 'GOBO-front-04-OUTLINE-CR80', title: 'OUTLINE · CR80 85.60 × 53.98 mm, r 3.18 · cut line (hairline, 100% K)', svg: () => `<path d="${cardPath()}" fill="none" stroke="#000" stroke-width="0.1"/>` },
  ],
  back: [
    { id: 'COMPOSITE', file: 'GOBO-back-00-composite-proof', title: 'Composite proof, back (visual only) · through-cut reads mirrored, as on any gobo', svg: () => compositeBack() },
    { id: 'CUT', file: 'GOBO-back-01-CUT-reference-mirrored', title: 'CUT · back-view reference only (same through-cut as front plate, mirrored) · do not cut twice', svg: () => mirrorG(`<path d="${slotsD()}${dotsD()}" fill="#000"/>`) },
    { id: 'LASER', file: 'GOBO-back-03-LASER-edition', title: 'LASER-MARK, back · edition number through PVD · 100% K = ablate · number 001–050 variable', svg: () => `<path d="${typeD('back')}" fill="#000"/>` },
    { id: 'OUTLINE', file: 'GOBO-back-04-OUTLINE-CR80', title: 'OUTLINE · CR80 85.60 × 53.98 mm, r 3.18 · cut line (hairline, 100% K)', svg: () => `<path d="${cardPath()}" fill="none" stroke="#000" stroke-width="0.1"/>` },
  ],
};

function compositeFront() {
  const b = BLEED;
  return `<defs><clipPath id="cpf"><path d="${cardPath()}"/></clipPath></defs>
  <rect x="${-b}" y="${-b}" width="${TW + 2 * b}" height="${TH + 2 * b}" fill="${COL.open}"/>
  <g clip-path="url(#cpf)"><path d="${cardPath(-1, -1, TW + 2, TH + 2, 0)}${slotsD()}${dotsD()}" fill="${COL.pvd}" fill-rule="evenodd"/>
  <path d="${dotsD()}" fill="${COL.resin}"/><path d="${typeD('front')}" fill="${COL.steel}"/></g>`;
}
function compositeBack() {
  const b = BLEED;
  return `<defs><clipPath id="cpb"><path d="${cardPath()}"/></clipPath></defs>
  <rect x="${-b}" y="${-b}" width="${TW + 2 * b}" height="${TH + 2 * b}" fill="${COL.open}"/>
  <g clip-path="url(#cpb)">${mirrorG(`<path d="${cardPath(-1, -1, TW + 2, TH + 2, 0)}${slotsD()}${dotsD()}" fill="${COL.pvd}" fill-rule="evenodd"/><path d="${dotsD()}" fill="${COL.resin}"/>`)}
  <path d="${typeD('back')}" fill="${COL.steel}"/></g>`;
}

// ------------------------------------------------------------------ CNC exchange files (DXF R12 polylines, mm, y up)
export function dxf(layers) {
  // layers: {NAME: [[x,y]...][]}  — closed polylines, coordinates in front-view mm (converted to y-up)
  let s = '0\nSECTION\n2\nHEADER\n9\n$INSUNITS\n70\n4\n9\n$MEASUREMENT\n70\n1\n0\nENDSEC\n0\nSECTION\n2\nTABLES\n0\nTABLE\n2\nLAYER\n70\n' + Object.keys(layers).length + '\n';
  const colors = { CUT: 1, RESIN: 5, LASER: 3, OUTLINE: 7 };
  for (const L of Object.keys(layers)) s += `0\nLAYER\n2\n${L}\n70\n0\n62\n${colors[L] || 7}\n6\nCONTINUOUS\n`;
  s += '0\nENDTAB\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n';
  for (const [L, polys] of Object.entries(layers)) for (const pts of polys) {
    s += `0\nPOLYLINE\n8\n${L}\n66\n1\n70\n1\n`;
    for (const [x, y] of pts) s += `0\nVERTEX\n8\n${L}\n10\n${x.toFixed(4)}\n20\n${(TH - y).toFixed(4)}\n30\n0.0\n`;
    s += '0\nSEQEND\n';
  }
  return s + '0\nENDSEC\n0\nEOF\n';
}
export function cardOutlinePts(n = 24) {
  const pts = []; const cs = [[TW - R, R, -90], [TW - R, TH - R, 0], [R, TH - R, 90], [R, R, 180]];
  for (const [cx, cy, a0] of cs) for (let i = 0; i <= n; i++) { const a = (a0 + 90 * i / n) * Math.PI / 180; pts.push([cx + R * Math.cos(a), cy + R * Math.sin(a)]); }
  return pts;
}
/** flatten an SVG path made of M/L/Q/C/Z (opentype output) to polylines */
export function flattenPath(d, seg = 8) {
  const polys = []; let cur = []; let x = 0, y = 0, sx = 0, sy = 0;
  const tok = d.match(/[MLQCZ]|-?[\d.]+(?:e-?\d+)?/gi); let i = 0; let cmd = '';
  const num = () => +tok[i++];
  while (i < tok.length) {
    if (/[MLQCZ]/i.test(tok[i])) cmd = tok[i++];
    if (cmd === 'M') { if (cur.length) polys.push(cur); x = num(); y = num(); sx = x; sy = y; cur = [[x, y]]; cmd = 'L'; }
    else if (cmd === 'L') { x = num(); y = num(); cur.push([x, y]); }
    else if (cmd === 'Q') { const x1 = num(), y1 = num(), x2 = num(), y2 = num(); for (let k = 1; k <= seg; k++) { const t = k / seg, u = 1 - t; cur.push([u * u * x + 2 * u * t * x1 + t * t * x2, u * u * y + 2 * u * t * y1 + t * t * y2]); } x = x2; y = y2; }
    else if (cmd === 'C') { const x1 = num(), y1 = num(), x2 = num(), y2 = num(), x3 = num(), y3 = num(); for (let k = 1; k <= seg; k++) { const t = k / seg, u = 1 - t; cur.push([u * u * u * x + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t * t * t * x3, u * u * u * y + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t * t * t * y3]); } x = x3; y = y3; }
    else if (cmd === 'Z') { if (cur.length) polys.push(cur); cur = []; x = sx; y = sy; }
    else i++;
  }
  if (cur.length) polys.push(cur);
  return polys;
}

// data handed to the 3D mockup renderer
export function mockupData() {
  return {
    TW, TH, R, THICK, S, OX, OY, STROKE_MM,
    cut: CUT.map(c => ({ id: c.id, dot: c.dot, pts: c.pts })),
    dots: DOTS_MM,
    typeFront: typeD('front'), typeBack: typeD('back'),
    col: { pvd: COL.pvd, steel: COL.steel, resin: COL.resin, warm: C.warm, violet: C.violet, ink: C.ink },
  };
}
