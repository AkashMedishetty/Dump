// node ui/shot.js <page.html> <out.png> <width> <height> [scale] [hash]   a page as a picture
const { chromium } = require('playwright'); const [, , page, out, w, h, s, hash] = process.argv, path = require('path');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +(s || 1) }); await p.goto('file://' + path.resolve(page) + (hash ? '#' + hash : '')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150); await p.screenshot({ path: out, omitBackground: true }); await b.close() })()
