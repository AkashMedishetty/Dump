// Print plates: vector PDFs (Playwright page.pdf, preferCSSPageSize) at 89 x 51 trim + 3 mm bleed, crop marks,
// registration targets and a slug line. Separations: 100 % black = ink / finish.
import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';
import { OUT, FONT_FILE, TW, TH, BLEED, SAFE, CROPS, crop, frontInk, frontSep, backArt, INK, JV_A_UM, JV_B_UM, JV_A_INSET, JV_B_INSET, dotsInTrim } from './design.mjs';

const M = 16;                       // page margin around trim (mm) for marks + slug
const BUILD = path.join(OUT, '.build');
const fontCSS = `@font-face{font-family:'DM Sans';src:url('${pathToFileURL(FONT_FILE).href}') format('truetype');font-weight:100 1000;font-style:normal}`;

function marks() {
  const L = 0.0882; let s = `<g stroke="#000" stroke-width="${L}" fill="none">`;   // 0.25 pt
  const a = BLEED + 0.5, b = BLEED + 6.5;                                        // 6 mm marks, 0.5 mm clear of the bleed
  for (const x of [0, TW]) for (const [y, d] of [[0, -1], [TH, 1]]) s += `<path d="M${x} ${y + d * a}V${y + d * b}"/>`;
  for (const y of [0, TH]) for (const [x, d] of [[0, -1], [TW, 1]]) s += `<path d="M${x + d * a} ${y}H${x + d * b}"/>`;
  const reg = (x, y) => `<circle cx="${x}" cy="${y}" r="1.6"/><circle cx="${x}" cy="${y}" r="0.8"/><path d="M${x - 2.6} ${y}H${x + 2.6}M${x} ${y - 2.6}V${y + 2.6}"/>`;
  s += reg(TW / 2, -M + 4.6) + reg(-M + 4.6, TH / 2) + reg(TW + M - 4.6, TH / 2);
  return s + '</g>';
}
function guides() {   // proof-only overlay: trim + safe (thin, cyan/magenta). Not on separations.
  return `<g fill="none" stroke-width="0.08"><rect x="0" y="0" width="${TW}" height="${TH}" stroke="#E5007E"/>` +
    `<rect x="${SAFE}" y="${SAFE}" width="${TW - 2 * SAFE}" height="${TH - 2 * SAFE}" stroke="#00A0E3" stroke-dasharray="0.6 0.5"/></g>`;
}
function wrapSlug(lines, max = 150) {
  const out = [];
  for (const l of lines) { let cur = ''; for (const part of l.split(' · ')) { const nxt = cur ? cur + ' · ' + part : part; if (nxt.length > max && cur) { out.push(cur); cur = '   ' + part; } else cur = nxt; } out.push(cur); }
  return out;
}
function slug(lines) {
  lines = wrapSlug(lines);
  // below the bottom crop marks (which end at TH + 9.5), never crossing them
  return lines.map((l, i) => `<text x="${-M + 2.5}" y="${TH + 11.4 + i * 1.75}" font-size="1.3" fill="#000" style="font-family:'DM Sans';font-weight:400">${l}</text>`).join('');
}
function pageHTML(art, slugLines, { proof = false } = {}) {
  const pw = TW + 2 * M, ph = TH + 2 * M, cid = 'bleedclip';
  return `<!doctype html><html><head><meta charset="utf-8"><style>${fontCSS}
@page{size:${pw}mm ${ph}mm;margin:0}html,body{margin:0;padding:0}svg{display:block}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="${pw}mm" height="${ph}mm" viewBox="${-M} ${-M} ${pw} ${ph}">
<defs><clipPath id="${cid}"><rect x="${-BLEED}" y="${-BLEED}" width="${TW + 2 * BLEED}" height="${TH + 2 * BLEED}"/></clipPath></defs>
<g clip-path="url(#${cid})">${art}</g>${proof ? guides() : ''}${marks()}${slug(slugLines)}</svg></body></html>`;
}

export async function pdf(browser, html, file) {
  fs.mkdirSync(BUILD, { recursive: true }); fs.mkdirSync(path.dirname(file), { recursive: true });
  const tmp = path.join(BUILD, path.basename(file, '.pdf') + '.html'); fs.writeFileSync(tmp, html);
  const page = await browser.newPage(); await page.goto(pathToFileURL(tmp).href); await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: file, preferCSSPageSize: true, printBackground: true }); await page.close();
  return file;
}

const head = 'PurpleHat Events · Business card “Stage Crop” · 89 × 51 mm trim, 3 mm bleed · square corners';
export function plateList(c = crop('h-dot')) {
  const id = c.id, dots = dotsInTrim(c).length;
  const L = [
    { f: `${id}/01-front-ink.pdf`, art: frontInk(c), proof: false, slug: [`${head} · crop ${c.name}`, `01 FRONT · INK (composite) · field ${INK.night.name} ${INK.night.pms} | strokes ${INK.warm.name} ${INK.warm.cmyk} on coated white | dot ${INK.blue.name} ${INK.blue.pms} · HP Indigo (IndiChrome) or offset 3 spots`] },
    { f: `${id}/02-front-sep-night-ink.pdf`, art: frontSep.night(c), slug: [`${head} · crop ${c.name}`, `02 FRONT · SEPARATION ${INK.night.name} ${INK.night.pms} · 100% black = ink · strokes and dot knock out · light colour spreads 0.08 mm under the field (trap)`] },
    { f: `${id}/03-front-sep-warm-white.pdf`, art: frontSep.warm(c), slug: [`${head} · crop ${c.name}`, `03 FRONT · SEPARATION ${INK.warm.name} tint ${INK.warm.cmyk} (or paper white + 1 hit opaque white on Indigo) · 100% black = ink`] },
    ...(dots ? [{ f: `${id}/04-front-sep-electric-blue.pdf`, art: frontSep.blue(c), slug: [`${head} · crop ${c.name}`, `04 FRONT · SEPARATION ${INK.blue.name} ${INK.blue.pms} · 100% black = ink`] }] : []),
    { f: `${id}/05-front-LAM-soft-touch.pdf`, art: frontSep.lam(c), slug: [`${head} · crop ${c.name}`, `05 FRONT · FINISH LAM · soft-touch (velvet) matte film, full bleed, applied after print and before JETvarnish · 100% black = laminate`] },
    { f: `${id}/06-front-JV-A-stroke-gloss-${JV_A_UM}um.pdf`, art: frontSep.jvA(c), slug: [`${head} · crop ${c.name}`, `06 FRONT · FINISH JV-A · MGI JETvarnish 3D clear gloss ${JV_A_UM} µm on the strokes, inset ${JV_A_INSET} mm each side · 100% black = varnish`] },
    ...(dots ? [{ f: `${id}/07-front-JV-B-dot-dome-${JV_B_UM}um.pdf`, art: frontSep.jvB(c), slug: [`${head} · crop ${c.name}`, `07 FRONT · FINISH JV-B · MGI JETvarnish 3D clear dome ${JV_B_UM} µm on the dot, inset ${JV_B_INSET} mm · second pass after JV-A · 100% black = varnish`] }] : []),
  ];
  return L;
}
export function backPlates() {
  return [
    { f: 'back/08-back-ink.pdf', art: backArt(), slug: [`${head} · BACK (all crops)`, `08 BACK · INK (composite) · ${INK.violet.name} ${INK.violet.pms} mark + type | one dot (the holder's) ${INK.blue.name} ${INK.blue.pms} · uncoated Warm White 350 gsm · PLACEHOLDER contacts`] },
    { f: 'back/09-back-sep-violet.pdf', art: backArt({ sep: 'violet' }), slug: [`${head} · BACK`, `09 BACK · SEPARATION ${INK.violet.name} ${INK.violet.pms} · 100% black = ink · text is live DM Sans 500/400 (Satoshi on final) · min 7 pt`] },
    { f: 'back/10-back-sep-electric-blue.pdf', art: backArt({ sep: 'blue' }), slug: [`${head} · BACK`, `10 BACK · SEPARATION ${INK.blue.name} ${INK.blue.pms} · the holder's dot only (dot-h for the CTO card) · 100% black = ink`] },
    { f: 'back/11-trim-and-mount.pdf', art: `<rect x="0" y="0" width="${TW}" height="${TH}" fill="none" stroke="#000" stroke-width="0.1"/>` +
        `<text x="${TW / 2}" y="${TH / 2 - 1.2}" font-size="2.1" text-anchor="middle" style="font-family:'DM Sans'">TRIM 89.00 × 51.00 · square corners · guillotine after mounting</text>` +
        `<text x="${TW / 2}" y="${TH / 2 + 2.6}" font-size="1.6" text-anchor="middle" style="font-family:'DM Sans'">Mount the front ply (400 gsm, embellished) to the back ply (350 gsm)</text>` +
        `<text x="${TW / 2}" y="${TH / 2 + 4.8}" font-size="1.6" text-anchor="middle" style="font-family:'DM Sans'">with full-coverage adhesive; register on the crop marks ±0.3 mm</text>`,
      slug: [`${head}`, `11 MOUNT + TRIM · 0.1 mm black line = trim (not printed) · finished thickness ≈ 1.0 mm`] },
  ];
}
/** proof sheet (composite with trim/safe guides) */
export const proofs = () => [
  { f: 'proof-front-h-dot.pdf', art: frontInk(crop('h-dot')), proof: true, slug: [`${head}`, 'PROOF · front composite · magenta = trim · cyan dashed = 3 mm safe · not for plate-making'] },
  { f: 'proof-back.pdf', art: backArt(), proof: true, slug: [`${head}`, 'PROOF · back composite · magenta = trim · cyan dashed = 3 mm safe · PLACEHOLDER contact details'] },
];

/** team system overview: the six crops as two edge-to-edge rows (each rebuilds PhE), labelled (proof, not a plate) */
export function teamOverviewHTML() {
  const rowGap = 16, pw = 3 * TW + 40, ph = 2 * TH + rowGap + 52; let art = '';
  for (const c of CROPS) {
    const x = 20 + (c.col + 1) * TW, y = 22 + (c.set === 'A' ? 0 : TH + rowGap), id = 'tc' + c.id;
    art += `<defs><clipPath id="${id}"><rect width="${TW}" height="${TH}"/></clipPath></defs><g transform="translate(${x} ${y})"><g clip-path="url(#${id})">${frontInk(c)}</g>` +
      `<rect width="${TW}" height="${TH}" fill="none" stroke="#fff" stroke-width="0.25"/>` +
      `<text x="1" y="${TH + 4}" font-size="2.4" style="font-family:'DM Sans';font-weight:500">${c.name}${c.holder ? ' · ' + c.holder : ''}</text>` +
      `<text x="${TW - 1}" y="${TH + 4}" font-size="1.9" text-anchor="end" fill="#666" style="font-family:'DM Sans'">print/${c.id === 'h-dot' ? '' : 'team/'}${c.id}/ · ${dotsInTrim(c).length} dot</text></g>`;
  }
  art += `<text x="20" y="10" font-size="3.6" style="font-family:'DM Sans';font-weight:500">Stage Crop · team set · six crops of the master mark at 0.400 mm/unit, exactly one dot each</text>`;
  art += `<text x="20" y="15.5" font-size="2.2" fill="#444" style="font-family:'DM Sans'">Row A (dot on y 40) and row B (dot on y 24, seams shifted 27 mm): each row of three, laid edge to edge, rebuilds the whole PhE.</text>`;
  art += `<text x="20" y="${ph - 6}" font-size="2.2" fill="#444" style="font-family:'DM Sans'">Each crop = logo-geom.js × 0.4 + offset (design.mjs → CROPS). The back is shared; the holder's own dot is the blue one on the back mark.</text>`;
  return `<!doctype html><html><head><meta charset="utf-8"><style>${fontCSS}@page{size:${pw}mm ${ph}mm;margin:0}html,body{margin:0}svg{display:block}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="${pw}mm" height="${ph}mm" viewBox="0 0 ${pw} ${ph}"><rect width="${pw}" height="${ph}" fill="#fff"/>${art}</svg></body></html>`;
}

export async function buildPlates(browser, { log = console.log, team = true } = {}) {
  const dir = path.join(OUT, 'print'); const files = [];
  for (const c of CROPS) { const n = dotsInTrim(c).length; if (n !== 1) throw new Error(`crop ${c.id} has ${n} dots in trim (must be exactly 1)`); }
  fs.rmSync(dir, { recursive: true, force: true });           // stale crops never survive a rebuild
  const list = [...plateList(), ...backPlates(), ...proofs(), ...(team ? CROPS.filter(c => c.id !== 'h-dot').flatMap(c => plateList(c).map(p => ({ ...p, f: 'team/' + p.f }))) : [])];
  for (const p of list) { const f = path.join(dir, p.f); await pdf(browser, pageHTML(p.art, p.slug, { proof: p.proof }), f); files.push(f); }
  if (team) files.push(await pdf(browser, teamOverviewHTML(), path.join(dir, 'team', '00-team-system-overview.pdf')));
  log(`plates: ${files.length} PDFs in ${dir}`);
  return files;
}

/** PNG of an art fragment over the bleed area (for renderer textures / previews). */
export async function artPNG(browser, art, file, pxmm = 30, { bleed = 0 } = {}) {
  const w = TW + 2 * bleed, h = TH + 2 * bleed;
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>${fontCSS}html,body{margin:0;background:transparent}svg{display:block}</style></head><body>
<svg xmlns="http://www.w3.org/2000/svg" width="${w * pxmm}" height="${h * pxmm}" viewBox="${-bleed} ${-bleed} ${w} ${h}">${art}</svg></body></html>`;
  fs.mkdirSync(BUILD, { recursive: true }); const tmp = path.join(BUILD, path.basename(file, '.png') + '.html'); fs.writeFileSync(tmp, html);
  const page = await browser.newPage({ viewport: { width: Math.ceil(w * pxmm), height: Math.ceil(h * pxmm) } });
  await page.goto(pathToFileURL(tmp).href); await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: file, omitBackground: true }); await page.close(); return file;
}
