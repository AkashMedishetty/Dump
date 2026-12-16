// Mockup shot list for "The Switch". World units are millimetres; the table is y = 0.
// A card lying face up at (x, z) with yaw ry has design (front view) point (dx, dy) at frontToWorld(dx, dy, c).
import fs from 'fs';
import path from 'path';
import http from 'http';
import { execFileSync } from 'child_process';
import { OUT, PLY, PULL, geometryForRenderer, backArt, insertTrack, insertKnob, INK } from './design.mjs';

const T = PLY.total;
export function frontToWorld(dx, dy, c = {}, y = T) {
  const lx = dx - 44.5, lz = dy - 25.5; const a = (c.ry || 0) * Math.PI / 180;
  return [(c.x || 0) + lx * Math.cos(a) + lz * Math.sin(a), (c.y || 0) + y, (c.z || 0) - lx * Math.sin(a) + lz * Math.cos(a)];
}
const SLOTC = [72, 39.5];
const art = {
  insert: pxmm => ({ rect: [58, 30, 24, 18], pxmm, A: insertTrack('#fff'), B: insertKnob('#fff') }),
  back: pxmm => ({ rect: [0, 0, 89, 51], pxmm, A: backArt('#fff', true), lp: backArt('#fff', true) }),
};
// Night Ink linen, soft top-left softbox, small cool kicker from the right for the cut edges
const BASE = {
  surface: process.env.SURF || 'linen', surfaceColor: process.env.SURFC || '#1c1727', exposure: 0.85, envI: 0.18, contact: 0.65,
  key: { az: 222, el: 36, i: 9, spread: 8, aspect: 1.5, dist: 650, cone: 0.20, penumbra: 1 },
  fill: { i: 0.22, minEl: 25 }, kick: { az: 8, el: 10, i: 2.4, spread: 2.5 },
  frames: 48, shadowBox: 110, vignette: 0.28, violetSpec: 0.32, violetRough: 0.8,
};

export const SHOTS = {
  // 1. Hero: closed, OFF, three-quarter, slot nearest the lens
  hero: () => {
    const c = { x: 0, z: 0, ry: -20, side: 'front', pull: 0 };
    const f = frontToWorld(...SLOTC, c);
    return { ...BASE, w: 3000, h: 2000, cards: [c], art: { insert: art.insert(60) },
      key: { ...BASE.key, az: 238, el: 24, i: 12, cone: 0.24 },
      camera: { pos: [56, 118, 276], target: [7, 0, -1], focus: f, fov: 14.5, aperture: 2.4 }, frames: 80, shadowBox: 150, violetSpec: 0.24 };
  },
  // 2. Flat-lay: front (OFF) and back, straight down
  flatlay: () => ({ ...BASE, w: 3000, h: 2000, key: { ...BASE.key, el: 32, spread: 10, cone: 0.42, i: 9 }, kick: { ...BASE.kick, i: 1.2 }, fill: { i: 0.3, minEl: 30 },
    cards: [{ x: -49, z: 0, ry: 0, side: 'front' }, { x: 49, z: 0, ry: 0, side: 'back' }], art: { insert: art.insert(40), back: art.back(40) },
    camera: { pos: [0, 720, 0.001], target: [0, 0, 0], up: [0, 0, -1], fov: 12, aperture: 0 }, frames: 40, shadowBox: 130 }),
  // 3. Macro: the slot at 45 deg - violet cut wall, the blue circle below it
  macro: () => {
    const c = { x: 0, z: 0, ry: -8, side: 'front', pull: 0 };
    const f = frontToWorld(69.0, 37.2, c, T - 0.25);           // focus on the slot's upper wall, just right of the knob
    return { ...BASE, w: 2800, h: 2000, cards: [c], art: { insert: art.insert(240) }, key: { ...BASE.key, el: 34, spread: 7 }, kick: { ...BASE.kick, i: 3.2, el: 14 },
      camera: { pos: [f[0] + 24, f[1] + 34, f[2] + 48], target: [f[0] + 1.2, f[1], f[2] + 1.0], focus: f, fov: 13.5, aperture: 0.3, near: 2 }, shadowBox: 18, shadowRes: 4096, normalBias: 0.002, frames: 72 };
  },
  // 4. Mechanism sequence: same camera, OFF -> half -> ON
  ...Object.fromEntries([['seq-1-off', 0], ['seq-2-half', PULL / 2], ['seq-3-on', PULL]].map(([n, pull]) => [n, () => {
    const c = { x: 0, z: 0, ry: -12, side: 'front', pull };
    const f = frontToWorld(80, 36, c);
    return { ...BASE, w: 2400, h: 1600, cards: [c], art: { insert: art.insert(70) },
      camera: { pos: [f[0] + 40, 112, f[2] + 150], target: [f[0] - 13, 0, f[2] - 17], focus: f, fov: 22, aperture: 1.4 }, frames: 48, shadowBox: 70 };
  }])),
};

// ------------------------------------------------------------------ static server for the WebGL page
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json' };
function startServer() {
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(req.url.split('?')[0]); let f = null;
    if (u.startsWith('/three/')) f = path.join(OUT, 'node_modules/three', u.slice(7));
    else if (u.startsWith('/scene/')) f = path.join(OUT, 'src/scene', u.slice(7));
    if (!f || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
  });
  return new Promise(r => srv.listen(0, '127.0.0.1', () => r({ srv, url: `http://127.0.0.1:${srv.address().port}` })));
}
async function renderCfg(browser, url, cfg, file, log) {
  const page = await browser.newPage();
  page.on('console', m => { if (!/frame \d+\//.test(m.text()) || /frame 1\//.test(m.text())) log(`  [${path.basename(file)}] ${m.text()}`); });
  page.on('pageerror', e => log(`  [${path.basename(file)}] ERROR ${e.message}`));
  await page.goto(url + '/scene/index.html'); await page.waitForFunction(() => window.__ready === true);
  const data = await page.evaluate(c => window.renderShot(c), cfg);
  fs.writeFileSync(file, Buffer.from(data.split(',')[1], 'base64')); await page.close();
}

export async function renderShots(browser, names, { scale = 1, frames = null, dir = path.join(OUT, 'mockups'), log = console.log } = {}) {
  fs.mkdirSync(dir, { recursive: true });
  const { srv, url } = await startServer(); const geom = geometryForRenderer(); const out = [];
  try {
    for (const name of names) {
      const cfg = { ...SHOTS[name](), geom };
      cfg.w = Math.round(cfg.w * scale); cfg.h = Math.round(cfg.h * scale); if (frames) cfg.frames = frames;
      const f = path.join(dir, `the-switch-${name}.png`); const t = Date.now();
      await renderCfg(browser, url, cfg, f, log); out.push(f); log(`mockup ${f} (${((Date.now() - t) / 1000).toFixed(0)} s)`);
    }
  } finally { srv.close(); }
  return out;
}

// 3-second reel loop (4:5): hold OFF, pull to ON with a detent ease, hold ON, push back. Rendered frames -> mp4.
export async function renderLoop(browser, { scale = 1, frames = 12, fps = 24, dir = path.join(OUT, 'mockups'), log = console.log } = {}) {
  const tmp = path.join(dir, '.loop'); fs.mkdirSync(tmp, { recursive: true });
  const { srv, url } = await startServer(); const geom = geometryForRenderer();
  const n = Math.round(3 * fps);
  const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  const pullAt = k => { const t = k / n; if (t < 0.22) return 0; if (t < 0.42) return PULL * ease((t - 0.22) / 0.20); if (t < 0.72) return PULL; if (t < 0.92) return PULL * (1 - ease((t - 0.72) / 0.20)); return 0; };
  try {
    for (let k = 0; k < n; k++) {
      const c = { x: 0, z: 0, ry: -14, side: 'front', pull: pullAt(k) };
      const f = frontToWorld(78, 33, c);
      const cfg = { ...BASE, geom, w: Math.round(1080 * scale), h: Math.round(1350 * scale), cards: [c], art: { insert: art.insert(60) }, frames,
        camera: { pos: [f[0] + 30, 150, f[2] + 128], target: [f[0] - 8, 0, f[2] - 4], focus: frontToWorld(72, 39.5, { ...c, pull: 0 }), fov: 24, aperture: 1.1 }, shadowBox: 70, grain: 0.8 };
      await renderCfg(browser, url, cfg, path.join(tmp, `f${String(k).padStart(3, '0')}.png`), () => {});
      if (k % 6 === 0) log(`loop frame ${k + 1}/${n}`);
    }
  } finally { srv.close(); }
  const mp4 = path.join(dir, 'the-switch-loop.mp4');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(tmp, 'f%03d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-movflags', '+faststart', mp4]);
  fs.rmSync(tmp, { recursive: true, force: true }); log(`loop ${mp4}`);
  return mp4;
}
