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

const LOOK = { softRough: 0.74, ccRough: 0.06, sheen: 0.15, baseEnv: 0.35, micro: 0.25, jvA: 0.04, jvB: 0.18, insetA: 0.15, insetB: 0.2, shoulder: 0.26 };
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
    // Hero: one card on honed basalt, inside the pool of one hard, narrow theatrical spot raking low from 10 o'clock
    // (az 245, el 13). A long scrim above and behind the camera's mirror line is what the 40 um gloss reflects: the
    // strokes flash and fall off along the diagonal, the soft-touch field stays dead matte, the dome throws a point.
    const H = JSON.parse(process.env.HERO || '{}');
    const c = card('h-dot', { ry: H.ry ?? -10 }); const f = frontToWorld(56, 30, c);
    return { ...BASE, w: 3000, h: 2000, cards: [c], surface: { ...BASE.surface, tone: H.tone || '#60606a' },
      key: { ...BASE.key, az: H.kaz ?? 245, el: H.kel ?? 13, i: H.ki ?? 3.4, cone: H.cone ?? 0.06, penumbra: 0.95, target: H.kt || [0, 0, -4] },
      fill: { az: H.faz ?? 35, el: H.fel ?? 18, i: H.fi ?? 0.22, color: [0.8, 0.84, 1] },             // faint bounce from the camera side
      env: { ambient: H.amb ?? 0.003, panels: [{ az: 198, el: 47, w: 50, h: 9, i: 40, soft: [4, 2, 0], roll: -35, ...(H.sb || {}) }] },
      camera: { pos: sph([0, 0, 0], H.caz ?? 12, H.cel ?? 50, H.cd ?? 270), target: H.ct || [2, 0, 2], focus: f, fov: H.fov ?? 20, aperture: H.ap ?? 1.4 } };
  },
  // 2. Flat-lay, top-down: front and back side by side
  flatlay: () => ({ ...BASE, w: 3000, h: 2000, backTex: '/tex/back.png',
    cards: [card('h-dot', { x: -47.5, z: 0 }), card('h-dot', { x: 47.5, z: 0, side: 'back' })],
    key: { ...BASE.key, az: 240, el: 24, cone: 0.2, i: 4.4, spread: 14, dist: 1000 },
    fill: { az: 0, el: 70, i: 0.12 },
    env: { ambient: 0.001, panels: [{ az: 262, el: 80, w: 40, h: 8, i: 7, soft: [3, 3, 0], roll: 20 }] },
    camera: { pos: [0, 700, 0.001], target: [0, 0, 0], up: [0, 0, -1], fov: 13.6, aperture: 0 }, occ: 0.5, exposure: 1.12 }),
  // 3. Macro: the dome at 60 degrees from the normal, shallow depth of field
  macro: () => {
    // Macro: the dome seen 60 degrees off its normal (camera elevation 30). The long scrim lies along the camera's mirror
    // line, so the dome bends its reflection into a lens-shaped highlight, and the spot's own hot point sits on the rim.
    const M = JSON.parse(process.env.MACRO || '{}');
    const c = card('h-dot', { ry: -8 }); const f = frontToWorld(70, 40, c, T + 0.18);
    return { ...BASE, w: 2800, h: 2000, cards: [c], frames: 56, surface: { ...BASE.surface, tone: '#2a2a2c', bump: 0.02 },
      key: { ...BASE.key, az: 236, el: 16, cone: 0.06, spread: 3, i: M.ki ?? 4.2, target: [f[0], 0, f[2]] },
      fill: { az: 30, el: 30, i: 0.08 },
      env: { ambient: 0.0015, panels: [
        { az: M.saz ?? 211, el: M.sel ?? 33, w: M.sw ?? 30, h: M.sh ?? 3.5, i: M.si ?? 7, soft: [3, 2, 0], roll: M.sroll ?? -12 },
        { az: M.paz ?? 226, el: M.pel ?? 27, w: 1.6, h: 1.6, i: M.pi ?? 500, soft: [2, 2, 0] }] },
      camera: { pos: sph(f, M.caz ?? 31, M.cel ?? 30, M.cd ?? 88), target: [f[0] - 2.5, f[1], f[2] - 4], focus: f, fov: 15, aperture: M.ap ?? 1.4, near: 2 }, shadowRes: 4096, normalBias: 0.002, bloom: 0.02 };
  },
  // 4. Team system: six crops edge to edge rebuild PhE (top-down), the CTO's card is the bottom-centre one
  system: () => {
    const R = (k => () => { k = (k * 16807) % 2147483647; return k / 2147483647; })(7);
    // row A (the CTO's row) in front, row B behind it; inside a row the cards abut (0.35 mm hand-laid gap)
    const cards = CROPS.map(cr => card(cr.id, { x: cr.col * (TW + 0.35) + (R() - 0.5) * 0.4, z: (cr.set === 'A' ? 1 : -1) * (TH / 2 + 7) + (R() - 0.5) * 0.4, ry: (R() - 0.5) * 0.35 }));
    return { ...BASE, w: 3200, h: 1800, cards, occ: 0.45,
      key: { ...BASE.key, az: 240, el: 22, cone: 0.26, i: 4.6, spread: 14, dist: 1300 },
      fill: { az: 0, el: 70, i: 0.1 },
      env: { ambient: 0.001, panels: [{ az: 262, el: 80, w: 50, h: 8, i: 7, soft: [3, 3, 0], roll: 20 }] },
      camera: { pos: [0, 1250, 0.001], target: [0, 0, 0], up: [0, 0, -1], fov: 11.4, aperture: 0 }, frames: 32 };
  },
  // 5. Interaction: "tilt it under the light". The card, the spot and the scrim stay put; the viewing angle swings
  //    through 12 degrees, so the gloss flash slides along the strokes while the soft-touch field stays dead matte.
  ...Object.fromEntries([['tilt-1', 41], ['tilt-2', 49], ['tilt-3', 57]].map(([n, el]) => [n, () => {
    const h = SHOTS.hero(); return { ...h, w: 2400, h: 1600, frames: 32, camera: { ...h.camera, pos: sph([0, 0, 0], 12, el, 270) } };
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
