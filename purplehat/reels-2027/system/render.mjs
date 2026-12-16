#!/usr/bin/env node
// Render a reel from its JSON spec: frames (headless Chromium via Playwright) -> H.264 + code-generated score ->
// loudness-mastered MP4, silent MP4, cover PNG and a contact sheet.
//
//   node system/render.mjs 3                 render week 3 (specs/w03.json) end to end
//   node system/render.mjs 3 --stills 1.2,4  only write review stills (scratch/review/w03_t1.2.png ...)
//   node system/render.mjs 3 --no-video      score + cover + sheet only (reuses nothing; quick)
//   options: --workers 4  --scratch <dir>  --keep-frames
//
// Needs: Node 18+, `playwright` (require('playwright') with Chromium), ffmpeg, python3 with numpy + pillow.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
import { execFileSync, spawnSync } from 'child_process';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const HERE = path.dirname(fileURLToPath(import.meta.url));
const REELS = path.resolve(HERE, '..');           // reels-2027/
const ROOT = path.resolve(REELS, '..');           // purplehat/ (served, so brand/ code and fonts load)
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i < 0 ? d : args[i + 1]; };
const flag = k => args.includes('--' + k);
const wk = args[0];
if (!wk) { console.log('usage: node system/render.mjs <week|spec.json> [--stills t,t] [--workers N] [--no-video]'); process.exit(1); }
const specPath = /\.json$/.test(wk) ? path.resolve(wk) : path.join(REELS, 'specs', `w${String(+wk).padStart(2, '0')}.json`);
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const NN = String(spec.week).padStart(2, '0');
const SCR = path.resolve(opt('scratch', process.env.REEL_SCRATCH || '/tmp/claude-0/s/199845414859/scratchpad/reels'));
const OUT = path.join(REELS, 'out', `w${NN}`);
const base = `PhE-2027-W${NN}-${spec.slug}`;
const FPS = 30;

// ---------------------------------------------------------------- static server rooted at purplehat/
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const url = `http://127.0.0.1:${server.address().port}/reels-2027/system/reel.html?spec=${encodeURIComponent('/' + path.relative(ROOT, specPath))}`;

const browser = await chromium.launch();
async function openPage() {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('[page]', e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.READY || window.ERROR, null, { timeout: 60000 });
  const err = await page.evaluate(() => window.ERROR);
  if (err) throw new Error(err);
  return page;
}
const shot = async (page, t, file) => { await page.evaluate(tt => window.render(tt), t); await page.screenshot({ path: file, type: 'png' }); };

const t0 = Date.now();
const page0 = await openPage();
const { DUR, EV, COVER } = await page0.evaluate(() => ({ DUR: window.DUR, EV: window.EV, COVER: window.COVER }));
const NF = Math.round(DUR * FPS);
console.log(`W${NN} ${spec.title}: ${DUR.toFixed(2)} s, ${NF} frames, ${EV.length} cues`);

// ---------------------------------------------------------------- review stills only
const stills = opt('stills');
if (stills) {
  const dir = path.join(SCR, 'review'); fs.mkdirSync(dir, { recursive: true });
  for (const t of stills.split(',').map(Number)) { const f = path.join(dir, `w${NN}_t${t}.png`); await shot(page0, t, f); console.log(f); }
  await browser.close(); server.close(); process.exit(0);
}

fs.mkdirSync(OUT, { recursive: true });
const work = path.join(SCR, `w${NN}`); fs.rmSync(work, { recursive: true, force: true }); fs.mkdirSync(work, { recursive: true });
fs.writeFileSync(path.join(work, 'events.json'), JSON.stringify({ dur: DUR, ev: EV, spec }, null, 0));

// ---------------------------------------------------------------- cover + contact sheet stills
await shot(page0, COVER, path.join(OUT, `${base}-cover.png`));
const sheetTimes = spec.sheet || Array.from({ length: 12 }, (_, i) => +(((i + 0.5) / 12) * DUR).toFixed(2));
const sheetDir = path.join(work, 'sheet'); fs.mkdirSync(sheetDir);
const sheetFiles = [];
for (const [i, t] of sheetTimes.entries()) { const f = path.join(sheetDir, `s${String(i).padStart(2, '0')}_${t}.png`); await shot(page0, t, f); sheetFiles.push(f); }
execFileSync('python3', [path.join(HERE, 'sheet.py'), path.join(OUT, `${base}-sheet.jpg`), `W${NN} · ${spec.series} · ${spec.title}`, ...sheetFiles], { stdio: 'inherit' });

// ---------------------------------------------------------------- score
const wav = path.join(work, 'score.wav');
execFileSync('python3', [path.join(HERE, 'score.py'), path.join(work, 'events.json'), wav], { stdio: 'inherit' });

if (!flag('no-video')) {
  // -------------------------------------------------------------- frames (parallel pages)
  const frames = path.join(work, 'frames'); fs.mkdirSync(frames);
  const N = +opt('workers', 4);
  const pages = [page0, ...(await Promise.all(Array.from({ length: N - 1 }, openPage)))];
  let next = 0, done = 0;
  await Promise.all(pages.map(async page => {
    while (next < NF) {
      const i = next++;
      await shot(page, i / FPS, path.join(frames, `f${String(i).padStart(5, '0')}.png`));
      if (++done % 60 === 0) process.stdout.write(`\r  frames ${done}/${NF}`);
    }
  }));
  console.log(`\r  frames ${NF}/${NF} in ${((Date.now() - t0) / 1000).toFixed(0)} s`);

  // -------------------------------------------------------------- encode: picture, loudness-mastered sound, mux
  const silent = path.join(OUT, `${base}-silent.mp4`), full = path.join(OUT, `${base}.mp4`);
  const ff = (...a) => { const r = spawnSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...a], { encoding: 'utf8' }); if (r.status) throw new Error(r.stderr); return r.stderr; };
  ff('-framerate', String(FPS), '-i', path.join(frames, 'f%05d.png'), '-c:v', 'libx264', '-preset', 'slow', '-crf', String(spec.crf ?? 18),
     '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-tune', 'animation', '-movflags', '+faststart', '-r', String(FPS), silent);
  // two-pass loudnorm to -14 LUFS integrated, true peak -1.2 dB
  const LN = 'loudnorm=I=-14:TP=-1.5:LRA=11';
  const r1 = spawnSync('ffmpeg', ['-hide_banner', '-i', wav, '-af', LN + ':print_format=json', '-f', 'null', '-'], { encoding: 'utf8' });
  const m = JSON.parse(r1.stderr.slice(r1.stderr.lastIndexOf('{'), r1.stderr.lastIndexOf('}') + 1));
  const ln2 = `${LN}:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true`;
  const aac = path.join(work, 'score.m4a'), ln = path.join(work, 'score-ln.wav');
  ff('-i', wav, '-af', ln2 + ',aresample=48000', '-c:a', 'pcm_s24le', ln);
  // correction pass: measure the encoded result (integrated loudness + true peak) and trim gain / ceiling until it is
  // within 0.3 LU of -14 LUFS with true peak at or below -1.2 dBTP
  const meas = f => { const e = spawnSync('ffmpeg', ['-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' }).stderr; const S = e.slice(e.lastIndexOf('Summary'));
    return { I: +/I:\s+(-?[\d.]+) LUFS/.exec(S)[1], TP: +/Peak:\s+(-?[\d.]+) dBFS/.exec(S)[1] }; };
  let gain = 0, ceil = -2.0, r;
  for (let k = 0; k < 6; k++) {
    ff('-i', ln, '-af', `volume=${gain.toFixed(2)}dB,alimiter=limit=${Math.pow(10, ceil / 20).toFixed(4)}:attack=1:release=60:level=disabled,aresample=48000`, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', aac);
    r = meas(aac);
    const okI = Math.abs(r.I + 14) <= 0.3, okT = r.TP <= -1.2;
    if (okI && okT) break;
    if (!okT) ceil -= Math.max(0.3, r.TP + 1.25);
    if (!okI) gain += -14 - r.I;
  }
  console.log(`  master: gain ${gain.toFixed(2)} dB, ceiling ${ceil.toFixed(2)} dB -> ${r.I} LUFS, TP ${r.TP} dBTP`);
  ff('-i', silent, '-i', aac, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', full);
  const chk = spawnSync('ffmpeg', ['-hide_banner', '-i', full, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' }).stderr;
  const I = /I:\s+(-?[\d.]+) LUFS/.exec(chk.slice(chk.lastIndexOf('Summary')))?.[1], TP = /Peak:\s+(-?[\d.]+) dBFS/.exec(chk.slice(chk.lastIndexOf('Summary')))?.[1];
  const mb = f => (fs.statSync(f).size / 1e6).toFixed(1) + ' MB';
  console.log(`  ${path.relative(REELS, full)} ${mb(full)} · ${I} LUFS · TP ${TP} dBFS\n  ${path.relative(REELS, silent)} ${mb(silent)}`);
  if (!flag('keep-frames')) fs.rmSync(frames, { recursive: true, force: true });
}
await browser.close(); server.close();
console.log(`done in ${((Date.now() - t0) / 1000).toFixed(0)} s -> ${path.relative(REELS, OUT)}/`);
