// Mockup shot list for "Core". Every value is in millimetres (world units) / degrees.
import fs from 'fs';
import path from 'path';
import { HOLES, PLY, OUT } from './design.mjs';
import { startServer } from './server.mjs';

const T = PLY.total;
const holes = HOLES.map(h => ({ x: h.x, y: h.y, r: h.r }));
// design (front view, y down) -> world for a front-up card at (cx, cz) with rotation ry (deg)
export function frontToWorld(dx, dy, c = {}) {
  const lx = dx - 44.5, lz = dy - 25.5; const a = (c.ry || 0) * Math.PI / 180;
  return [(c.x || 0) + lx * Math.cos(a) + lz * Math.sin(a), (c.y || 0) + T, (c.z || 0) - lx * Math.sin(a) + lz * Math.cos(a)];
}
const fan = (n, o) => Array.from({ length: n }, (_, i) => ({ x: o.x + i * (o.dx || 0), z: o.z + i * (o.dz || 0), y: i * T, ry: o.ry + i * (o.dry || 0), side: i === n - 1 ? (o.top || 'front') : 'front' }));

const BASE = { holes, surface: 'stone', exposure: 1.0, envI: 0.38, key: { az: 196, el: 18, i: 8.5, spread: 3.2, aspect: 1.8 }, fill: { i: 1.25, minEl: 22 }, frames: 48 };

export const SHOTS = {
  hero: () => {
    const hero = { x: -4, z: 14, ry: 18, side: 'front' };
    const stack = fan(7, { x: 46, z: -92, ry: -14, dry: 4.5, dx: 0.8, dz: -0.6 });
    return { ...BASE, w: 3000, h: 2000, cards: [hero, ...stack],
      camera: { pos: [13.6, 156, 303.5], target: [8, 0, -22], focus: frontToWorld(30, 36, hero), fov: 16, aperture: 2.3 }, frames: 128, key: { ...BASE.key, az: 150, el: 17, dist: 560, cone: 0.42, i: 10 }, fill: { i: 0.8, minEl: 22 }, envI: 0.24, exposure: 0.8,
      shadowBox: 150, art: { front: { rect: [0, 0, 89, 51], pxmm: 44 } } };
  },
  flatlay: () => ({ ...BASE, w: 3000, h: 2000, key: { ...BASE.key, az: 168, el: 26, i: 8.5, dist: 650, cone: 0.5 }, fill: { i: 0.8, minEl: 25 }, envI: 0.24, exposure: 0.8,
    cards: [{ x: -48, z: 0, ry: 0, side: 'front' }, { x: 48, z: 0, ry: 0, side: 'back' }],
    camera: { pos: [0, 760, 0.001], target: [0, 0, 0], up: [0, 0, -1], fov: 13.2, aperture: 0 }, shadowBox: 140, frames: 40,
    art: { front: { rect: [0, 0, 89, 51], pxmm: 44 }, back: { rect: [0, 0, 89, 51], pxmm: 44 } } }),
  macro: () => {
    const c = { x: 0, z: 0, ry: 0, side: 'front' };
    const f = frontToWorld(32.0, 41.2, c);
    return { ...BASE, w: 2400, h: 2400, key: { ...BASE.key, az: 166, el: 15, i: 9.0, spread: 4 }, cards: [c],
      camera: { pos: [f[0], f[1] + 41, f[2] + 29], target: f, fov: 12.5, aperture: 0.35, near: 2 }, shadowBox: 16, lightDist: 200, frames: 72, shadowRes: 4096, normalBias: 0.004,
      art: { front: { rect: [21, 33, 20, 13], pxmm: 260 } } };
  },
  edge: () => {
    // edge study: the card turned 30 deg, eye almost level with it, so the long edge recedes as a white/blue/white seam
    const c = { x: 0, z: 0, ry: -24, side: 'front' };
    const near = frontToWorld(72, 51, c), mid = frontToWorld(44.5, 51, c); near[1] = mid[1] = 0.62;
    return { ...BASE, w: 3000, h: 1560, surface: 'paper', bg: '#9d958b', sweep: { z0: -90, R: 180 }, envI: 0.3, exposure: 0.85,
      key: { az: 150, el: 22, i: 8.5, spread: 5, aspect: 1.6, dist: 520, cone: 0.5 }, fill: { i: 0.9, minEl: 20 }, cards: [c],
      camera: { pos: [mid[0] + 20, 12, mid[2] + 185], target: [mid[0] + 8, 1.6, mid[2]], focus: near, fov: 17, aperture: 1.0, near: 2 }, frames: 64, shadowBox: 90, lightDist: 400,
      art: { front: { rect: [0, 0, 89, 51], pxmm: 30 } } };
  },
  // interaction sequence: squared stack -> slide spread -> corner fan. Same camera + light in all three frames.
  ...Object.fromEntries([0, 1, 2].map(k => [`fan-${k + 1}`, () => {
    const n = 8, P = [-58, 26];                      // pivot = bottom-left corner of the stack (world x, z)
    const cards = Array.from({ length: n }, (_, i) => {
      if (k === 0) return { x: P[0] + 44.5 + [0, 0.3, -0.2, 0.15, -0.25, 0.2, -0.1, 0][i], z: P[1] - 25.5 + [0, -0.2, 0.25, 0, 0.15, -0.3, 0.1, 0][i], y: i * T, ry: [0, 0.4, -0.3, 0.2, -0.5, 0.3, -0.2, 0][i], side: 'front' };
      if (k === 1) return { x: P[0] + 44.5 + i * 3.2, z: P[1] - 25.5 - i * 0.6, y: i * T, ry: -i * 0.35, side: 'front' };
      const a = (n - 1 - i) * 6.5 * Math.PI / 180, dx = 44.5, dz = -25.5;   // top card stays square, the rest fan out under it
      return { x: P[0] + dx * Math.cos(a) + dz * Math.sin(a), z: P[1] - dx * Math.sin(a) + dz * Math.cos(a), y: i * T, ry: (n - 1 - i) * 6.5, side: 'front' };
    });
    return { ...BASE, w: 2400, h: 1600, cards, key: { ...BASE.key, az: 160, el: 19, dist: 560, cone: 0.45, i: 10 }, fill: { i: 0.8, minEl: 22 }, envI: 0.24, exposure: 0.8,
      camera: { pos: [24, 150, 236], target: [-12, 4, -12], focus: [-14, 8, 4], fov: 22, aperture: 2.2 }, shadowBox: 130, frames: 48,
      art: { front: { rect: [0, 0, 89, 51], pxmm: 34 } } };
  }])),
};

export async function renderShots(browser, names, { scale = 1, frames = null, dir = path.join(OUT, 'mockups'), log = console.log } = {}) {
  fs.mkdirSync(dir, { recursive: true });
  const { srv, url } = await startServer(); const out = [];
  try {
    for (const name of names) {
      const cfg = SHOTS[name]();
      cfg.w = Math.round(cfg.w * scale); cfg.h = Math.round(cfg.h * scale); if (frames) cfg.frames = frames;
      const page = await browser.newPage();
      page.on('console', m => log(`  [${name}] ${m.text()}`)); page.on('pageerror', e => log(`  [${name}] ERROR ${e.message}`));
      await page.goto(url + '/scene/index.html'); await page.waitForFunction(() => window.__ready === true);
      const data = await page.evaluate(c => window.renderShot(c), cfg);
      const f = path.join(dir, `core-${name}.png`); fs.writeFileSync(f, Buffer.from(data.split(',')[1], 'base64'));
      await page.close(); out.push(f); log(`mockup ${f}`);
    }
  } finally { srv.close(); }
  return out;
}
