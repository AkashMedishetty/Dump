// Glue: fit the stage, build the ONE master timeline, run the clock, debug scrub, export hook.
import { Timeline, Layer, splitChars } from './timeline.js';
import { createScene, state as S } from './scene.js';

const Q = new URLSearchParams(location.search);
const PORTRAIT = Q.get('ratio') === '9x16';
const W = PORTRAIT ? 1080 : 1920, H = PORTRAIT ? 1920 : 1080;
const U = PORTRAIT ? .72 : 1;           // type/offset unit
const D = 18;                            // loop length in seconds
const $ = id => document.getElementById(id);
const root = document.documentElement.style;
root.setProperty('--W', W + 'px'); root.setProperty('--H', H + 'px'); root.setProperty('--u', U);

// ---------- layers ----------
const world = { s: 1, x: 0, y: 0, rot: 0 };
const w1 = splitChars($('w1'), { o: 0, y: 90 * U, blur: 16 });
const w1box = new Layer($('w1'));
const w2 = splitChars($('w2'), { o: 0, s: 1.35, blur: 12 });
const w2box = new Layer($('w2'));
const num = new Layer($('num'), { o: 0, x: 900 * U, blur: 40 });
const numLabel = new Layer($('numLabel'), { o: 0, y: 20 });
const counter = { v: 0 };
const field = new Layer($('field'), { sx: 0, o: 1 });
const g1 = new Layer($('g1'), { x: 1500 * U, o: 0 });
const g2 = new Layer($('g2'), { x: -1500 * U, o: 0 });
const endLabel = new Layer($('endLabel'), { o: 0, y: 24 });
const endTitle = splitChars($('endTitle'), { o: 0, y: 60 * U, blur: 10 });
const leak = new Layer($('leak'), { o: 0 });
const pal = { hue: 300 };
const layers = [...w1, w1box, ...w2, w2box, num, numLabel, field, g1, g2, endLabel, ...endTitle, leak];

// ---------- the master timeline (absolute seconds, the ONLY place time is written) ----------
const tl = new Timeline(D);
Object.assign(S, { camZ: 30, open: 0, glow: 0, pts: 0, zoom: 1, form: 0, flow: 0 });
tl.to(S, { flow: 260 }, 0, D, 'linear');

// 0 — open: shapes bloom, camera drifts in, the first line rises into the world
tl.mark(0, 'open')
  .to(S, { glow: 1 }, 0, 1.2, 'out2')
  .to(S, { open: 1 }, .2, 2.8, 'out3')
  .to(S, { pts: 1 }, .6, 2, 'out2')
  .to(S, { camZ: 20 }, 0, 3.5, 'inOut2')
  .stagger(w1, { o: 1, y: 0, blur: 0 }, .55, .9, .045, 'out3');

// 3.5 — push-through: the camera flies THROUGH the words (no section fade), light leak hides the cut
tl.mark(3.5, 'push')
  .to(world, { s: 3.4 }, 3.45, .8, 'inExpo')
  .to(w1box, { blur: 26, o: 0 }, 3.75, .5, 'in2')
  .to(S, { camZ: 8, zoom: 2.6 }, 3.45, .8, 'inExpo')
  .to(leak, { o: .95 }, 3.95, .22, 'out2').to(leak, { o: 0 }, 4.25, .7, 'out2')
  .to(world, { s: 1.06 }, 4.25, .001, 'linear').to(world, { s: 1 }, 4.26, 3, 'out3')
  .to(S, { zoom: 1.25 }, 4.25, .001, 'linear').to(S, { zoom: 1 }, 4.26, 3, 'out3')
  .to(S, { camZ: 17 }, 4.25, 3, 'out3');

// 4.3 — the stream gathers into a ring; the second line lives inside it
tl.mark(4.3, 'gather')
  .to(S, { form: 1 }, 4.1, 2.4, 'inOut3')
  .stagger(w2, { o: 1, s: 1, blur: 0 }, 5.0, .8, .04, 'out3');

// 7.3 — whip to a living number; the ring becomes one moving body
tl.mark(7.3, 'number')
  .to(w2box, { x: -1100 * U, blur: 40, o: 0 }, 7.3, .5, 'inExpo')
  .to(world, { rot: -1.2 }, 7.3, .5, 'inExpo').to(world, { rot: 0 }, 7.8, 1.2, 'out3')
  .to(S, { camX: 5 }, 7.3, .5, 'inExpo').to(S, { camX: 0 }, 7.8, 2.6, 'out3')
  .to(num, { x: 0, blur: 0, o: 1 }, 7.6, .7, 'outExpo')
  .to(counter, { v: 10000 }, 7.65, 2.7, 'out3')
  .to(numLabel, { o: 1, y: 0 }, 8.3, .7, 'out3')
  .to(S, { form: 2 }, 7.4, 2.6, 'inOut3')
  .to(S, { camZ: 22 }, 7.6, 3, 'inOut2');

// 10.9 — colour change WITH a visible trigger: a shockwave from the body's centre
tl.mark(10.9, 'shock')
  .to(S, { ring: 1 }, 10.9, 1.1, 'out2')
  .to(S, { burst: 1 }, 10.9, .3, 'out3').to(S, { burst: 0 }, 11.2, 1.4, 'out3')
  .to(S, { hueA: .52, hueB: .93, hueBase: .66 }, 10.95, .45, 'out2')
  .to(pal, { hue: 190 }, 10.95, .45, 'out2')
  .to(num, { s: 1.4, blur: 30, o: 0 }, 10.9, .35, 'in2')
  .to(numLabel, { o: 0 }, 10.9, .25, 'in2');

// 11.35 — poster colour-block: field slams in, giant cropped words cross the frame
tl.mark(11.35, 'slam')
  .to(field, { sx: 1 }, 11.35, .35, 'outExpo')
  .to(g1, { o: 1 }, 11.44, .01, 'linear').to(g2, { o: 1 }, 11.69, .01, 'linear')
  .to(g1, { x: -60 * U }, 11.45, .55, 'outExpo').to(g1, { x: -330 * U }, 12, 2.7, 'linear')
  .to(g2, { x: 60 * U }, 11.7, .55, 'outExpo').to(g2, { x: 330 * U }, 12.25, 2.45, 'linear')
  .to(world, { s: 1.07 }, 11.4, 3.3, 'linear')
  .to(S, { pts: .35 }, 11.35, .3, 'out2');

// 14.7 — wipe out, back to the persistent subject; end title inside the ring
tl.mark(14.7, 'end')
  .to(g1, { y: -500 * U, blur: 30, o: 0 }, 14.65, .45, 'inExpo')
  .to(g2, { y: 500 * U, blur: 30, o: 0 }, 14.7, .45, 'inExpo')
  .to(field, { sx: 0 }, 14.8, .45, 'inExpo')
  .to(world, { s: 1 }, 14.8, 1.5, 'out3')
  .to(S, { pts: 1, form: 1 }, 14.8, 1.6, 'inOut3')
  .to(S, { camZ: 19 }, 14.8, 2, 'out3')
  .stagger(endTitle, { o: 1, y: 0, blur: 0 }, 15.15, .8, .035, 'out3')
  .to(endLabel, { o: 1, y: 0 }, 15.7, .8, 'out3');

// 17.3 — loop seam: everything returns to its t=0 values under a light leak
tl.mark(17.3, 'loop')
  .to(leak, { o: .8 }, 17.25, .35, 'in2').to(leak, { o: 0 }, 17.6, .4, 'out2')
  .stagger(endTitle, { o: 0, blur: 12 }, 17.3, .3, .01, 'in2')
  .to(endLabel, { o: 0 }, 17.3, .3, 'in2')
  .to(S, { pts: 0, glow: 0, open: 0 }, 17.3, .6, 'in2')
  .to(S, { camZ: 30, form: 0, ring: 0 }, 17.6, .35, 'linear')
  .to(S, { hueA: .83, hueB: .07, hueBase: .72 }, 17.4, .5, 'linear')
  .to(pal, { hue: 300 }, 17.4, .5, 'linear');

tl.onSeek(t => {
  // breathing drift: the camera is never perfectly still
  const bx = Math.sin(t * .7) * 6 * U, by = Math.cos(t * .53) * 4 * U;
  $('world').style.transform = `translate(${world.x + bx}px,${world.y + by}px) rotate(${world.rot}deg) scale(${world.s})`;
  $('num').textContent = Math.round(counter.v).toLocaleString('en-US');
  root.setProperty('--hue', pal.hue.toFixed(1));
  for (const l of layers) l.apply();
});

// ---------- stage fit + renderer ----------
const gl = createScene($('gl'), W, H);
function fit() {
  const f = Math.min(innerWidth / W, innerHeight / H);
  root.setProperty('--fit', f);
  const dpr = Math.min(devicePixelRatio || 1, 2);
  gl.resize(Math.round(W * f * dpr), Math.round(H * f * dpr));
}
addEventListener('resize', fit); fit();

// ---------- clock ----------
const DEBUG = Q.has('debug'), CLEAN = Q.has('clean'), DEMO = Q.has('demo');
// ?demo=1 starts late in the film (end title inside the ring) so previews land on a strong frame
let playing = !CLEAN, base = performance.now(), held = Q.has('t') ? +Q.get('t') : DEMO ? 11.4 : 0;
if (Q.has('t')) playing = false;
const now = () => (playing ? ((performance.now() - base) / 1000) % D : held);
function seek(t) { held = ((t % D) + D) % D; base = performance.now() - held * 1000; tl.seek(held); gl.render(held); }

// ---------- debug scrub ----------
const dbg = $('debug'), scrub = $('scrub');
dbg.hidden = !DEBUG;
tl.marks.forEach((m, i) => { const s = document.createElement('span'); s.style.left = (m.t / D * 100) + '%'; s.style.top = (i % 2 ? -12 : 0) + 'px'; s.textContent = m.label; $('marks').appendChild(s); });
scrub.addEventListener('input', () => { playing = false; $('pp').textContent = '▶'; seek(+scrub.value); });
$('pp').addEventListener('click', toggle);
function toggle() { if (playing) { held = now(); playing = false; } else { base = performance.now() - held * 1000; playing = true; } $('pp').textContent = playing ? '❚❚' : '▶'; }

addEventListener('keydown', e => {
  if (e.code === 'Space') { e.preventDefault(); toggle(); }
  else if (e.key === 'r' || e.key === 'R') { seek(0); playing = true; }
  else if (e.key === 'd' || e.key === 'D') dbg.hidden = !dbg.hidden;
  else if (e.key === 'f' || e.key === 'F') (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => {});
  else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { playing = false; seek(held + (e.key === 'ArrowRight' ? 1 : -1) / 30); }
});
addEventListener('dblclick', () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => {}));

const hint = $('hint');
if (CLEAN || DEMO) hint.remove(); else setTimeout(() => (hint.style.opacity = 0), 4000);

// export hook (tools/export-frames.mjs): window.__bm.seek(t) renders an exact frame
window.__bm = { duration: D, seek: t => { playing = false; seek(t); }, marks: tl.marks };

function loop() {
  const t = now();
  tl.seek(t); gl.render(t);
  if (!dbg.hidden) { scrub.value = t; $('clock').textContent = t.toFixed(2) + ' s'; }
  requestAnimationFrame(loop);
}
seek(held); loop();
