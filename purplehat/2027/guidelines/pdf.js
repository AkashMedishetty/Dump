// node pdf.js <out.pdf>      the book as a PDF, one 1920 x 1080 page per spread, type and logos as vectors
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } }); await p.goto('file://'+__dirname+'/book.html'); await p.evaluate(() => document.fonts.ready); await p.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => console.log('missing', i.src)))));
  await p.pdf({ path: process.argv[2], width: '1920px', height: '1080px', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } }); await b.close(); })();
