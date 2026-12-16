// Mockup shot list for "Stage Crop". World units: mm, table at y = 0. Azimuth 0 = camera side (+z), 90 = right,
// 180 = far side, 270 = left; "10 o'clock" seen from the camera is az 240.
import fs from 'fs';
import path from 'path';
import http from 'http';
import { OUT, TW, TH, CROPS, crop, segments, backArt, PLY } from './design.mjs';
import { artPNG } from './plates.mjs';

const T = PLY.total;
const seg = id => segments(crop(id));
export function frontToWorld(dx, dy, c = {}, y = T) {
  const lx = dx - TW / 2, lz = dy - TH / 2; const a = (c.ry || 0) * Math.PI / 180;
  return [(c.x || 0) + lx * Math.cos(a) + lz * Math.sin(a), (c.y || 0) + y, (c.z || 0) - lx * Math.sin(a) + lz * Math.cos(a)];
}
const sph = (target, az, el, d) => { const a = az * Math.PI / 180, e = el * Math.PI / 180; return [target[0] + Math.sin(a) * Math.cos(e) * d, target[1] + Math.sin(e) * d, target[2] + Math.cos(a) * Math.cos(e) * d]; };

const LOOK = { softRough: 0.74, ccRough: 0.06, sheen: 0.15, baseEnv: 0.35, micro: 0.25, jvA: 0.04, jvB: 0.18, insetA: 0.15, insetB: 0.2, shoulder: 0.09 };
const BASE = {
  look: LOOK, thickness: T, surface: { tone: '#38383b', repeatMM: 140, rough: 1.0, env: 0.03, bump: 0.05 },
  key: { az: 240, el: 14, i: 4.2, dist: 900, cone: 0.085, penumbra: 0.8, spread: 6, color: [1, 0.93, 0.84] },
  fill: { az: 20, el: 40, i: 0.05 },
  env: { ambient: 0.001, panels: [] }, exposure: 1.0, frames: 40, vignette: 0.35, bloom: 0.015, bloomThr: 3, grain: 1.6, occ: 0.6,
};
const card = (id, o = {}) => ({ seg: seg(id), side: 'front', x: 0, z: 0, ry: 0, ...o });
// the "flash" is the reflection of a narrow lit strip (the spot's haze / a scrim) at the mirror angle of the camera
const strip = (az, el, o = {}) => ({ az, el, w: 90, h: 1.6, i: 110, ...o });

export const SHOTS = {
  // 1. Hero: one card, three-quarter, a hard narrow spot raking low from 10 o'clock; the gloss strokes flash in a band,
  //    the soft-touch stays dead matte, the dome's rounded edge throws a specular point.
  hero: () => {
    const c = card('h-dot', { ry: -12 }); const f = frontToWorld(58, 32, c);
    return { ...BASE, w: 3000, h: 2000, cards: [c],
      key: { ...BASE.key, az: 250, el: 14, target: [4, 0, 4] },
      env: { ambient: 0.001, panels: [strip(196, 35)] },
      camera: { pos: sph([0, 0, 0], 16, 34, 238), target: [3, 0, 4], focus: f, fov: 20, aperture: 1.6 } };
  },
  // 2. Flat-lay, top-down: front and back side by side
  flatlay: () => ({ ...BASE, w: 3000, h: 2000, backTex: '/tex/back.png',
    cards: [card('h-dot', { x: -47.5, z: 0 }), card('h-dot', { x: 47.5, z: 0, side: 'back' })],
    key: { ...BASE.key, az: 240, el: 24, cone: 0.2, i: 4.4, spread: 14, dist: 1000 },
    fill: { az: 0, el: 70, i: 0.12 },
    env: { ambient: 0.001, panels: [strip(270, 84.6, { w: 120, h: 1.2, i: 90 })] },
    camera: { pos: [0, 700, 0.001], target: [0, 0, 0], up: [0, 0, -1], fov: 13.6, aperture: 0 }, occ: 0.5 }),
  // 3. Macro: the dome at 60 degrees from the normal, shallow depth of field
  macro: () => {
    const c = card('h-dot', { ry: -8 }); const f = frontToWorld(70, 40, c, T + 0.18);
    return { ...BASE, w: 2800, h: 2000, cards: [c], frames: 56, surface: { ...BASE.surface, tone: '#2a2a2c', bump: 0.02 },
      key: { ...BASE.key, az: 236, el: 16, cone: 0.06, spread: 3, target: [f[0], 0, f[2]] },
      fill: { az: 30, el: 30, i: 0.08 },
      env: { ambient: 0.0015, panels: [strip(211, 32.2, { w: 60, h: 1.2, i: 60 })] },
      camera: { pos: sph(f, 31, 30, 88), target: [f[0] - 2.5, f[1], f[2] - 4], focus: f, fov: 15, aperture: 1.4, near: 2 }, shadowRes: 4096, normalBias: 0.002, bloom: 0.02 };
  },
  // 4. Team system: six crops edge to edge rebuild PhE (top-down), the CTO's card is the bottom-centre one
  system: () => {
    const R = (k => () => { k = (k * 16807) % 2147483647; return k / 2147483647; })(7);
    const cards = CROPS.map(cr => card(cr.id, { x: cr.col * (TW + 0.6) + (R() - 0.5) * 0.5, z: (cr.row + 0.5) * (TH + 0.6) + (R() - 0.5) * 0.5, ry: (R() - 0.5) * 0.4 }));
    return { ...BASE, w: 3200, h: 1800, cards, occ: 0.45,
      key: { ...BASE.key, az: 240, el: 22, cone: 0.26, i: 4.6, spread: 14, dist: 1300 },
      fill: { az: 0, el: 70, i: 0.1 },
      env: { ambient: 0.001, panels: [strip(270, 84.2, { w: 140, h: 1.0, i: 80 })] },
      camera: { pos: [0, 1250, 0.001], target: [0, 0, 0], up: [0, 0, -1], fov: 11.4, aperture: 0 }, frames: 32 };
  },
  // 5. Interaction: tilt it under the light — the card, the spot and the strip stay put, the viewing angle changes
  ...Object.fromEntries([['tilt-1', 28.5], ['tilt-2', 33.5], ['tilt-3', 38.5]].map(([n, el]) => [n, () => {
    const c = card('h-dot', { ry: -12 }); const f = frontToWorld(58, 32, c);
    return { ...BASE, w: 2400, h: 1600, cards: [c], frames: 32,
      key: { ...BASE.key, az: 250, el: 14, target: [4, 0, 4] },
      env: { ambient: 0.001, panels: [strip(196, 34, { h: 2.4, i: 90 })] },
      camera: { pos: sph([0, 0, 0], 16, el, 250), target: [3, 0, 4], focus: f, fov: 20, aperture: 1.2 } };
  }])),
};

// ------------------------------------------------------------------ static server for the WebGL page
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.png': 'image/png' };
function startServer(texDir) {
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(req.url.split('?')[0]); let f = null;
    if (u.startsWith('/three/')) f = path.join(OUT, 'node_modules/three', u.slice(7));
    else if (u.startsWith('/scene/')) f = path.join(OUT, 'src/scene', u.slice(7));
    else if (u.startsWith('/tex/')) f = path.join(texDir, u.slice(5));
    if (!f || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
  });
  return new Promise(r => srv.listen(0, '127.0.0.1', () => r({ srv, url: `http://127.0.0.1:${srv.address().port}` })));
}

export async function renderShots(browser, names, { scale = 1, frames = null, dir = path.join(OUT, 'mockups'), log = console.log, glBrowser = null } = {}) {
  fs.mkdirSync(dir, { recursive: true });
  const texDir = path.join(OUT, '.build', 'tex'); fs.mkdirSync(texDir, { recursive: true });
  const backPng = path.join(texDir, 'back.png'); if (!fs.existsSync(backPng) || process.env.RETEX) await artPNG(browser, backArt(), backPng, 36);
  const { srv, url } = await startServer(texDir); const out = [];
  const gl = glBrowser || browser;
  try {
    for (const name of names) {
      if (!SHOTS[name]) throw new Error('unknown shot ' + name);
      const cfg = SHOTS[name](); cfg.w = Math.round(cfg.w * scale); cfg.h = Math.round(cfg.h * scale); if (frames) cfg.frames = frames;
      const file = path.join(dir, `stage-crop-${name}.png`); const t = Date.now();
      const page = await gl.newPage({ viewport: { width: 800, height: 600 } });
      page.on('console', m => log(`  [${name}] ${m.text()}`)); page.on('pageerror', e => log(`  [${name}] ERROR ${e.message}`));
      await page.goto(url + '/scene/index.html'); await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });
      const data = await page.evaluate(c => window.renderShot(c), cfg);
      fs.writeFileSync(file, Buffer.from(data.split(',')[1], 'base64')); await page.close();
      out.push(file); log(`mockup ${file} (${((Date.now() - t) / 1000).toFixed(0)} s)`);
    }
  } finally { srv.close(); }
  return out;
}
