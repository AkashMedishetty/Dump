// GOBO — render photoreal mockups headless (three.js in Chromium via Playwright, SwiftShader WebGL2).
// usage: node src/mockups.mjs [--shots hero,flatlay,...] [--preview] [--out <dir>] [--spp N]
import fs from 'fs';
import http from 'http';
import path from 'path';
import { createRequire } from 'module';
import { GOBO, mockupData } from './geom.mjs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

export const SHOTS = {
  hero: { w: 3000, h: 2000, spp: 160, file: 'GOBO-01-hero-projection.png' },
  flatlay: { w: 3000, h: 2000, spp: 96, file: 'GOBO-02-flatlay-front-back.png' },
  detail: { w: 3000, h: 2000, spp: 128, file: 'GOBO-03-detail-basalt.png' },
  macro: { w: 3000, h: 2000, spp: 160, file: 'GOBO-04-macro-edge.png' },
  seq1: { w: 2400, h: 1600, spp: 96, file: 'GOBO-05a-sequence-torch-off.png' },
  seq2: { w: 2400, h: 1600, spp: 128, file: 'GOBO-05b-sequence-torch-on.png' },
  seq3: { w: 2400, h: 1600, spp: 128, file: 'GOBO-05c-sequence-tilt.png' },
};

const MIME = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.html': 'text/html', '.json': 'application/json' };
function serve() {
  const data = JSON.stringify(mockupData());
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (u === '/data.json') { res.writeHead(200, { 'content-type': 'application/json' }); return res.end(data); }
    const f = path.join(GOBO, u.startsWith('/node_modules/') ? u : path.join('src/mockup', u === '/' ? 'index.html' : u));
    if (!f.startsWith(GOBO) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
  });
  return new Promise(r => srv.listen(0, '127.0.0.1', () => r(srv)));
}

export async function renderShots({ shots = Object.keys(SHOTS), preview = false, out = path.join(GOBO, 'mockups'), spp = null } = {}) {
  fs.mkdirSync(out, { recursive: true });
  const srv = await serve(); const port = srv.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const done = [];
  for (const name of shots) {
    const s = SHOTS[name]; const w = preview ? Math.round(s.w / 3) : s.w, h = preview ? Math.round(s.h / 3) : s.h, n = spp || (preview ? 12 : s.spp);
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    page.on('console', m => { const t = m.text(); if (/spp|done|rror|arn/.test(t)) process.stdout.write(`  [${name}] ${t}\n`); });
    page.on('pageerror', e => console.error(`  [${name}] PAGE ERROR`, e.message));
    await page.goto(`http://127.0.0.1:${port}/?shot=${name}&w=${w}&h=${h}&spp=${n}${process.env.GOBO_Q ? "&" + process.env.GOBO_Q : ""}`);
    await page.waitForFunction(() => window.READY === true, null, { timeout: 600000 });
    const url = await page.evaluate(() => window.RENDER());
    const file = path.join(out, preview ? `preview-${name}.png` : s.file);
    fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64')); done.push(file);
    console.log(`  wrote ${file}`); await page.close();
  }
  await browser.close(); srv.close();
  return done;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const a = process.argv.slice(2); const opt = {};
  for (let i = 0; i < a.length; i++) {
    if (a[i] === '--shots') opt.shots = a[++i].split(',');
    else if (a[i] === '--preview') opt.preview = true;
    else if (a[i] === '--out') opt.out = a[++i];
    else if (a[i] === '--spp') opt.spp = +a[++i];
  }
  await renderShots(opt);
}
