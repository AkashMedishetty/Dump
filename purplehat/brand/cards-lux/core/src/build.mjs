// PhE business card "Core" - one command builds everything:
//   node src/build.mjs            plates (print/*.pdf) + all mockups (mockups/*.png)
//   node src/build.mjs plates     plates only
//   node src/build.mjs mockups [hero,macro,...] [--draft]   mockups only (draft = 40 % size, 12 frames)
import { createRequire } from 'module';
import { renderPlates } from './plates.mjs';
import { renderShots, SHOTS } from './shots.mjs';
import { typeReport, MARK, HOLES, NFC } from './design.mjs';

const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

const args = process.argv.slice(2); const draft = args.includes('--draft');
const what = args.find(a => !a.startsWith('--')) || 'all';
const only = args.filter(a => !a.startsWith('--'))[1];
const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const t0 = Date.now();
try {
  console.log(`Mark: x ${MARK.x.toFixed(2)}-${(MARK.x + MARK.w).toFixed(2)}, y ${MARK.y.toFixed(2)}-${(MARK.y + MARK.h).toFixed(2)}, s ${MARK.s.toFixed(5)}, stroke ${MARK.sw.toFixed(2)} mm`);
  console.log('Holes: ' + HOLES.map(h => `${h.id} (${h.x.toFixed(2)}, ${h.y.toFixed(2)}) Ø${(2 * h.r).toFixed(2)}`).join(' | '));
  console.log(`NFC (back view): (${NFC.xb}, ${NFC.yb}) Ø${NFC.d}\n` + typeReport());
  if (what === 'all' || what === 'plates') console.log('plates:', (await renderPlates(browser)).join(', '));
  if (what === 'all' || what === 'mockups') {
    const names = only ? only.split(',') : Object.keys(SHOTS);
    await renderShots(browser, names, draft ? { scale: 0.4, frames: 12 } : {});
  }
} finally { await browser.close(); }
console.log(`done in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
