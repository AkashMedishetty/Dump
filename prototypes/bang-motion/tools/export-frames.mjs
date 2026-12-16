// Frame-exact MP4 export: node prototypes/bang-motion/tools/export-frames.mjs [fps=30] [ratio=16x9|9x16] [out=bang-motion.mp4]
// Opens the page with ?clean=1 (no autoplay), calls window.__bm.seek(t) per frame, screenshots, then ffmpeg.
// Needs playwright (npm i -D playwright && npx playwright install chromium) and ffmpeg on PATH.
import http from 'http'; import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process';
import { createRequire } from 'module';
const req = createRequire(import.meta.url);
let chromium; try { ({ chromium } = req('playwright')); } catch { ({ chromium } = req('/opt/node-tools/node_modules/playwright')); }

const arg = Object.fromEntries(process.argv.slice(2).map(a => a.split('=')));
const fps = +(arg.fps || 30), ratio = arg.ratio || '16x9', out = arg.out || `bang-motion-${ratio}.mp4`;
const [W, H] = ratio === '9x16' ? [1080, 1920] : [1920, 1080];
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const FR = fs.mkdtempSync(path.join(process.cwd(), 'frames-'));
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css' };
const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0);
const b = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'] });
const pg = await b.newPage({ viewport: { width: W, height: H } });
await pg.goto(`http://localhost:${srv.address().port}/bang-motion/index.html?clean=1&ratio=${ratio}`);
await pg.waitForFunction(() => window.__bm);
const D = await pg.evaluate(() => window.__bm.duration), N = Math.round(D * fps);
for (let f = 0; f < N; f++) {
  await pg.evaluate(t => window.__bm.seek(t), f / fps);
  await pg.screenshot({ path: path.join(FR, String(f).padStart(5, '0') + '.png') });
  if (f % fps === 0) process.stdout.write(`\r${f}/${N}`);
}
await b.close(); srv.close();
execFileSync('ffmpeg', ['-y', '-framerate', String(fps), '-i', path.join(FR, '%05d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', out], { stdio: 'inherit' });
console.log('\nwrote', out, '(frames kept in', FR + ')');
