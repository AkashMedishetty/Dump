// PhE business card "The Switch" - one command builds everything:
//   node src/build.mjs                                  plates (print/*.pdf) + all mockups (mockups/*.png)
//   node src/build.mjs plates                           plates only
//   node src/build.mjs mockups [hero,macro,...] [--draft]   mockups only (draft = 40 % size, few frames)
//   node src/build.mjs board                           sequence board from the three seq frames
//   node src/build.mjs loop [--draft]                   3 s reel loop (mockups/the-switch-loop.mp4, needs ffmpeg)
import { createRequire } from 'module';
import { renderPlates } from './plates.mjs';
import { report } from './design.mjs';

const require = createRequire(import.meta.url);
let chromium; try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node22/lib/node_modules/playwright')); }

const args = process.argv.slice(2); const draft = args.includes('--draft');
const pos = args.filter(a => !a.startsWith('--')); const what = pos[0] || 'all'; const only = pos[1];
const outArg = args.find(a => a.startsWith('--out=')); const outDir = outArg ? outArg.slice(6) : null;
const browser = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--use-angle=swiftshader'] });
const t0 = Date.now();
try {
  console.log(report());
  if (what === 'all' || what === 'plates') console.log('plates:', (await renderPlates(browser)).join(', '));
  if (what === 'all' || what === 'mockups') {
    const { renderShots, SHOTS } = await import('./shots.mjs');
    const names = only ? only.split(',') : Object.keys(SHOTS).filter(n => !n.startsWith('_'));
    const num = k => { const a = args.find(x => x.startsWith(`--${k}=`)); return a ? +a.split('=')[1] : null; };
    const { renderSequenceBoard } = await import('./shots.mjs');
    await renderShots(browser, names, { ...(draft ? { scale: 0.4, frames: 10 } : {}), ...(num('scale') ? { scale: num('scale') } : {}), ...(num('frames') ? { frames: num('frames') } : {}), ...(outDir ? { dir: outDir } : {}) });
    if (names.some(n => n.startsWith('seq'))) await renderSequenceBoard(browser, outDir ? { dir: outDir } : {});
  }
  if (what === 'board') { const { renderSequenceBoard } = await import('./shots.mjs'); await renderSequenceBoard(browser); }
  if (what === 'all' || what === 'loop') {
    const { renderLoop } = await import('./shots.mjs');
    await renderLoop(browser, draft ? { scale: 0.5, frames: 6, fps: 15 } : {});
  }
} finally { await browser.close(); }
console.log(`done in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
