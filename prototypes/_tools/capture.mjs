// node prototypes/_tools/capture.mjs <id> [--dur 15] [--w 1920 --h 1080] [--fps 30] [--poster 11] [--keep] [--frames-dir DIR]
// Renders the showcase film of a kit piece deterministically:
//   serves prototypes/, opens <id>/index.html?capture=1&demo=1 in headless Chromium, waits for window.READY,
//   steps window.render(t) per frame, screenshots each frame, then writes into prototypes/<id>/:
//   showcase.mp4 (H.264, yuv420p, faststart, ≤ 6 MB), poster.jpg (full-res frame at window.POSTER_T), preview.png (1280x720).
import http from 'http'; import fs from 'fs'; import path from 'path'; import os from 'os'; import { execFileSync } from 'child_process'; import { createRequire } from 'module';
const req = createRequire(import.meta.url); let chromium;
try { ({ chromium } = req('playwright')); } catch { ({ chromium } = req('/opt/node-tools/node_modules/playwright')); }
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const argv = process.argv.slice(2); const id = argv.find(a => !a.startsWith('--') && !/^\d/.test(a));
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : d; };
const flag = (k) => argv.includes('--' + k);
if (!id) { console.error('usage: capture.mjs <id> [--dur 15] [--w 1920 --h 1080] [--fps 30] [--poster T] [--keep]'); process.exit(2); }
const FPS = +opt('fps', 30), MAX_MB = +opt('max-mb', 6);
const SCRATCH = process.env.CAPTURE_DIR || (fs.existsSync('/tmp/claude-0/s/199845414859/scratchpad') ? '/tmp/claude-0/s/199845414859/scratchpad/capture' : path.join(os.tmpdir(), 'kit-capture'));
const FR = opt('frames-dir', path.join(SCRATCH, id));
const OUT = path.join(ROOT, id);

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.glsl': 'text/plain', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.task': 'application/octet-stream' };
const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0);
const port = srv.address().port;
const t0 = Date.now(); const log = (...a) => console.log(`[capture ${((Date.now() - t0) / 1000).toFixed(1)}s]`, ...a);

const b = await chromium.launch({ args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--hide-scrollbars', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
const errs = [];
async function open(w, h, extra = '') {
  const ctx = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, permissions: ['camera', 'microphone'] });
  const pg = await ctx.newPage();
  pg.setDefaultTimeout(0);
  pg.on('pageerror', e => errs.push('pageerror: ' + e.message));
  pg.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await pg.goto(`http://localhost:${port}/${id}/index.html?capture=1&demo=1${extra}`);
  await pg.waitForFunction(() => window.READY === true || window.READY === 1, null, { timeout: 180000, polling: 100 });
  return { ctx, pg };
}
try {
  // pick the film size: explicit --w/--h, else the piece's output fitted inside 1920x1080 (landscape) or 1080x1920 (portrait)
  let W = +opt('w', 0), H = +opt('h', 0), outParam = '';
  let { ctx, pg } = await open(W || 1920, H || 1080, W && H ? `&output=${W}x${H}` : '');
  if (!(W && H)) {
    const o = await pg.evaluate(() => window.KIT_OUTPUT || { w: 1920, h: 1080 });
    const box = o.w >= o.h ? [1920, 1080] : [1080, 1920], s = Math.min(1, box[0] / o.w, box[1] / o.h);
    W = Math.round(o.w * s / 2) * 2; H = Math.round(o.h * s / 2) * 2;
    if (W !== o.w || H !== o.h) outParam = `&output=${W}x${H}`;
    if (outParam || W !== 1920 || H !== 1080) { await ctx.close(); ({ ctx, pg } = await open(W, H, outParam)); }
  }
  const DUR = +opt('dur', 0) || await pg.evaluate(() => +window.DUR || 15);
  const POSTER_T = +opt('poster', NaN) || await pg.evaluate((d) => +window.POSTER_T || d * 0.66, DUR);
  const N = Math.round(DUR * FPS), posterIdx = Math.min(N - 1, Math.round(POSTER_T * FPS));
  log(`${id}: ${W}x${H}, ${DUR}s @ ${FPS}fps = ${N} frames, poster t=${POSTER_T}s → ${FR}`);
  fs.rmSync(FR, { recursive: true, force: true }); fs.mkdirSync(FR, { recursive: true });
  const cdp = await ctx.newCDPSession(pg);
  let slow = 0;
  for (let i = 0; i < N; i++) {
    const t = i / FPS, s0 = Date.now();
    await pg.evaluate(async (t) => { await window.render(t); await new Promise(r => requestAnimationFrame(() => r())); }, t);
    const shot = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 94, captureBeyondViewport: false });
    fs.writeFileSync(path.join(FR, `f_${String(i).padStart(5, '0')}.jpg`), Buffer.from(shot.data, 'base64'));
    if (i === posterIdx) { const p = await cdp.send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(FR, 'poster.png'), Buffer.from(p.data, 'base64')); }
    const ms = Date.now() - s0; if (ms > 2000) slow++;
    if (i % 60 === 0 || i === N - 1) log(`frame ${i + 1}/${N} (${ms} ms/frame${slow ? `, ${slow} slow` : ''})`);
    if (errs.length) throw new Error('page errors during capture:\n' + errs.join('\n'));
  }
  await ctx.close();
  // encode: lower quality until it fits the size budget
  const mp4 = path.join(OUT, 'showcase.mp4'), target = MAX_MB * 1e6 * 0.94;
  const enc = (crf, preset) => { execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(FR, 'f_%05d.jpg'), '-c:v', 'libx264', '-preset', preset, '-crf', String(crf), '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', mp4]); return fs.statSync(mp4).size; };
  // probe once fast, predict the CRF that fits (size roughly halves every +6 CRF), then encode properly
  let crf = +opt('crf', 18), size = enc(crf, 'veryfast');
  log(`probe crf ${crf}: ${(size / 1e6).toFixed(2)} MB`);
  if (size > target) crf = Math.min(40, Math.ceil(crf + 6 * Math.log2(size * 0.88 / target)));
  for (let i = 0; i < 4; i++) { size = enc(crf, 'slow'); log(`encoded crf ${crf}: ${(size / 1e6).toFixed(2)} MB`); if (size <= MAX_MB * 1e6 || crf >= 40) break; crf += 2; }
  if (size > MAX_MB * 1e6) { // last resort: bitrate cap
    const kbps = Math.floor(MAX_MB * 8e3 / DUR * 0.92);
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(FR, 'f_%05d.jpg'), '-c:v', 'libx264', '-preset', 'slow', '-b:v', kbps + 'k', '-maxrate', kbps + 'k', '-bufsize', 2 * kbps + 'k', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4]);
    size = fs.statSync(mp4).size; log(`encoded at ${kbps} kbps: ${(size / 1e6).toFixed(2)} MB`);
  }
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(FR, 'poster.png'), '-q:v', '2', path.join(OUT, 'poster.jpg')]);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', path.join(FR, 'poster.png'), '-vf', 'scale=1280:720:force_original_aspect_ratio=decrease:flags=lanczos,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=black', path.join(OUT, 'preview.png')]);
  if (!flag('keep')) fs.rmSync(FR, { recursive: true, force: true });
  log(`done → ${path.relative(process.cwd(), mp4)} (${(size / 1e6).toFixed(2)} MB), poster.jpg, preview.png${flag('keep') ? `; frames kept in ${FR}` : ''}`);
  await b.close(); srv.close(); process.exit(0);
} catch (e) {
  console.error('[capture] FAILED:', e.message || e); await b.close().catch(() => {}); srv.close(); process.exit(1);
}
