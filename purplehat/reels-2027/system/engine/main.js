// Reel runtime: loads a JSON spec, builds its template, exposes the render contract.
import * as K from './kit.js';

const q = new URLSearchParams(location.search);
const specUrl = q.get('spec');
const cv = document.getElementById('c'), out = cv.getContext('2d');
const off = document.createElement('canvas'); off.width = K.W; off.height = K.H;
const g = off.getContext('2d');

async function boot() {
  const base = new URL('../../', location.href).href; // purplehat/ root
  await K.loadFonts(base);
  const spec = await (await fetch(specUrl, { cache: 'no-store' })).json();
  const mod = await import(`../templates/${spec.template}.js`);
  const ev = [];
  const reel = mod.default(spec, K, ev);
  const blurN = Math.max(1, q.get('blur') ? +q.get('blur') : spec.blur ?? 3), shutter = (spec.shutter ?? 0.5) / 30;
  const guides = q.get('guides') === '1';
  function draw(ctx, t) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
    ctx.fillStyle = K.GROUNDS[spec.ground]?.bg || K.C.warm; ctx.fillRect(0, 0, K.W, K.H);
    reel.draw(ctx, t);
  }
  // motion blur: average blurN sub-frames across the shutter (flat colour in, flat colour out: no soft glow)
  window.render = (t) => {
    if (blurN <= 1) { draw(out, t); }
    else {
      for (let k = 0; k < blurN; k++) {
        const tt = t + shutter * (k / (blurN - 1) - 0.5);
        draw(g, Math.max(0, Math.min(reel.dur - 1e-4, tt)));
        out.globalAlpha = 1 / (k + 1); out.drawImage(off, 0, 0); out.globalAlpha = 1;
      }
    }
    if (guides) K.guides(out);
  };
  ev.sort((a, b) => a.t - b.t);
  window.DUR = reel.dur; window.EV = ev; window.SPEC = spec; window.COVER = spec.cover ?? reel.cover ?? reel.dur * 0.4;
  if (q.get('t')) window.render(+q.get('t'));
  else if (q.get('play') === '1') {
    document.body.classList.add('play');
    const t0 = performance.now();
    const loop = () => { window.render(((performance.now() - t0) / 1000) % reel.dur); requestAnimationFrame(loop); };
    loop();
  } else window.render(0);
  window.READY = true;
}
boot().catch(e => { console.error(e); window.ERROR = String(e && e.stack || e); });
