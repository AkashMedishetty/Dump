// Render slides to PNG with Playwright (chromium, global install).
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
import { page } from './kit.mjs';
import { T } from './templates.mjs';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
export const SCRATCH = process.env.SCRATCH || '/tmp/claude-0/s/199845414859/scratchpad/content/html';

// canvas = the size the template is designed on; out = the PNG size
export const CANVAS = {
  portrait: { w: 1080, h: 1350, M: 80, out: [1080, 1350] },
  square: { w: 1080, h: 1080, M: 80, out: [1080, 1080] },
  story: { w: 1080, h: 1920, M: 90, out: [1080, 1920] },
  li: { w: 1080, h: 1350, M: 80, out: [1200, 1500] },
  land: { w: 1200, h: 627, M: 64, out: [1200, 627] },
};

export function slideHTML(slide, canvas, ctx) {
  const S = { ...CANVAS[canvas] };
  const fn = T[slide.t]; if (!fn) throw new Error('no template ' + slide.t);
  const r = fn(slide, S, ctx);
  return page(S.w, S.h, r.bg, `<div class="${r.cls || ''}" style="position:absolute;inset:0">${r.html}</div>`);
}

/** jobs: [{ html, canvas, out }] */
export async function renderJobs(jobs, conc = 4) {
  fs.mkdirSync(SCRATCH, { recursive: true });
  const browser = await chromium.launch();
  const ctxs = {};
  const getCtx = async canvas => {
    if (ctxs[canvas]) return ctxs[canvas];
    const S = CANVAS[canvas];
    return (ctxs[canvas] = await browser.newContext({ viewport: { width: S.w, height: S.h }, deviceScaleFactor: S.out[0] / S.w }));
  };
  let idx = 0;
  const worker = async () => {
    const pages = {};
    while (idx < jobs.length) {
      const j = jobs[idx++];
      const c = await getCtx(j.canvas);
      const pg = pages[j.canvas] || (pages[j.canvas] = await c.newPage());
      const f = path.join(SCRATCH, path.basename(j.out).replace(/\.png$/, '.html'));
      fs.writeFileSync(f, j.html);
      await pg.goto('file://' + f);
      await pg.evaluate(() => document.fonts.ready);
      await pg.waitForTimeout(30);
      fs.mkdirSync(path.dirname(j.out), { recursive: true });
      await pg.screenshot({ path: j.out, type: 'png' });
    }
  };
  await Promise.all(Array.from({ length: conc }, worker));
  await browser.close();
}
