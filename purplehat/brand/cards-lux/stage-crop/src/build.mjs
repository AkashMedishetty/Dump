// Stage Crop build:  node src/build.mjs [plates|mockups|all] [shot,shot] [--draft] [--scale=0.5] [--frames=16] [--out=dir]
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node22/lib/node_modules/playwright')); }
import { buildPlates } from './plates.mjs';

const args = process.argv.slice(2);
const what = args.find(a => ['plates', 'mockups', 'all'].includes(a)) || 'all';
const opt = k => { const a = args.find(a => a.startsWith(`--${k}=`)); return a ? a.split('=')[1] : null; };
const draft = args.includes('--draft');
const names = args.find(a => !a.startsWith('--') && !['plates', 'mockups', 'all'].includes(a));

const t0 = Date.now();
const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--use-angle=swiftshader'] });
try {
  if (what !== 'mockups') await buildPlates(browser);
  if (what !== 'plates') {
    const { renderShots, SHOTS } = await import('./shots.mjs');
    await renderShots(browser, names ? names.split(',') : Object.keys(SHOTS), {
      scale: +(opt('scale') || (draft ? 0.4 : 1)), frames: opt('frames') ? +opt('frames') : (draft ? 8 : null), dir: opt('out') || undefined,
    });
  }
} finally { await browser.close(); }
console.log(`done in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
