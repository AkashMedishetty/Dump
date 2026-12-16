// node prototypes/_tools/check.mjs <id> [waitMs] [query]
// Serves prototypes/ on a local port, opens <id>/index.html in headless Chromium with a fake camera/mic,
// waits, saves prototypes/<id>/preview.png (1280x720) and prints console errors. Exit 1 on errors.
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module';
const req = createRequire(import.meta.url); let chromium;
try { ({ chromium } = req('playwright')); } catch { ({ chromium } = req('/opt/node-tools/node_modules/playwright')); }
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const [id, wait = '4000', query = ''] = process.argv.slice(2);
if (!id) { console.error('usage: check.mjs <id> [waitMs] [query]'); process.exit(2); }
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.glsl': 'text/plain', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.ttf': 'font/ttf', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0);
const port = srv.address().port;
const b = await chromium.launch({ args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, permissions: ['camera', 'microphone'] });
const pg = await ctx.newPage(); const errs = [];
pg.on('pageerror', e => errs.push('pageerror: ' + e.message));
pg.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
pg.on('requestfailed', r => errs.push('requestfailed: ' + r.url() + ' ' + (r.failure() || {}).errorText));
await pg.goto(`http://localhost:${port}/${id}/index.html${query ? '?' + query : ''}`);
await pg.waitForTimeout(+wait);
await pg.screenshot({ path: path.join(ROOT, id, 'preview.png') });
await b.close(); srv.close();
console.log(errs.length ? 'ERRORS\n' + errs.join('\n') : 'OK no console errors'); process.exit(errs.length ? 1 : 0);
