#!/usr/bin/env node
// export.mjs — render the opener for a client brief and a delivery format, frame-exact.
// Same deterministic contract as prototypes/_tools/capture.mjs (window.render(t)), plus a theme/brief and
// any output size, so one brief gives the stage master, the reel and the stills.
//
//   node prototypes/bang-motion/tools/export.mjs [--theme briefs/aurora-launch.json] [--output 1080p|4k|portrait|WxH]
//        [--out exports/name.mp4] [--fps 30|50|60] [--dur 19] [--crf 16] [--still 17.2] [--speed 1]
//
// Needs Node, playwright (Chromium) and ffmpeg. Films are silent: sound cues are played live by the piece.
// Outputs go to prototypes/bang-motion/exports/ by default (git-ignored size: keep masters out of the repo).
import http from 'http'; import fs from 'fs'; import path from 'path'; import os from 'os';
import { execFileSync } from 'child_process'; import { createRequire } from 'module';
const req = createRequire(import.meta.url); let chromium;
try { ({ chromium } = req('playwright')); } catch { ({ chromium } = req('/opt/node-tools/node_modules/playwright')); }

const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : d; };
const PIECE = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const ROOT = path.resolve(PIECE, '..');
const PRESETS = { '1080p': [1920, 1080], '4k': [3840, 2160], portrait: [1080, 1920], reel: [1080, 1920], square: [1080, 1080], floor: [1920, 1080] };
const outArg = opt('output', '1080p');
const [W, H] = PRESETS[outArg] || outArg.split(/x/i).map(Number);
if (!W || !H) { console.error('bad --output', outArg); process.exit(2); }
const theme = opt('theme', ''), fps = +opt('fps', 30), crf = opt('crf', '16'), still = opt('still', ''), speed = opt('speed', '');
const tag = (theme ? path.basename(theme, '.json') : 'phe') + `-${W}x${H}`;
const out = path.resolve(opt('out', path.join(PIECE, 'exports', still ? `${tag}-${still}s.png` : `${tag}.mp4`)));
fs.mkdirSync(path.dirname(out), { recursive: true });

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0);
const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--hide-scrollbars'] });
const errs = [];
try {
  const pg = await (await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 })).newPage();
  pg.setDefaultTimeout(0);
  pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const themeRel = theme && fs.existsSync(path.resolve(theme)) ? path.relative(PIECE, path.resolve(theme)) : theme;
  const themeQ = theme ? `&theme=${encodeURIComponent(themeRel)}` : '';
  await pg.goto(`http://localhost:${srv.address().port}/bang-motion/index.html?capture=1&demo=1&output=${W}x${H}${themeQ}`);
  await pg.waitForFunction(() => window.READY === true, null, { timeout: 180000 });
  if (speed) await pg.evaluate((v) => { window.KIT.params.speed = +v; }, speed);
  const grab = async (t, file, type) => { await pg.evaluate(async (t) => { await window.render(t); await new Promise(r => requestAnimationFrame(r)); }, t); await pg.screenshot({ path: file, type, ...(type === 'jpeg' ? { quality: 95 } : {}) }); };
  if (still) { await grab(+still, out, 'png'); console.log('still →', out); }
  else {
    const dur = +opt('dur', 0) || await pg.evaluate(() => window.DUR), N = Math.round(dur * fps);
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'opener-'));
    for (let i = 0; i < N; i++) { await grab(i / fps, path.join(dir, `f_${String(i).padStart(5, '0')}.jpg`), 'jpeg'); if (i % fps === 0) process.stdout.write(`\r${tag}: ${i}/${N} frames`); }
    process.stdout.write('\n');
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(dir, 'f_%05d.jpg'), '-c:v', 'libx264', '-preset', 'slow', '-crf', crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' });
    fs.rmSync(dir, { recursive: true, force: true });
    console.log(`film → ${out} (${(fs.statSync(out).size / 1e6).toFixed(1)} MB)`);
  }
} finally { await b.close(); srv.close(); }
if (errs.length) { console.error('page errors:\n' + errs.join('\n')); process.exit(1); }
