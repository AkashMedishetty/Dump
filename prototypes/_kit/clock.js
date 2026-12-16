// clock.js — the single loop. Real-time mode (rAF, clamped variable dt) and deterministic capture mode
// (fixed-step simulation driven by window.render(t)). Pieces register { update(dt,t), draw(t) }.

/** Small seeded PRNG (mulberry32). rng() → [0,1). */
export function rng(seed = 1) {
  let a = (seed >>> 0) || 1;
  return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

/**
 * createClock({ capture, step, maxDt, seed })
 *  capture: fixed-step mode; Math.random is replaced by a seeded PRNG so runs are reproducible.
 */
export function createClock(opts = {}) {
  const capture = !!opts.capture, step = opts.step || 1 / 60, maxDt = opts.maxDt || 1 / 20;
  const subs = [], rewinders = [];
  if (capture) Math.random = rng(opts.seed || 1);
  const clock = { t: 0, dt: 0, frame: 0, capture, step, running: false, paused: false, speed: 1 };

  /** add({ update(dt,t), draw(t), order }) → remove(). Lower order runs first. */
  clock.add = (s) => { s.order = s.order || 0; subs.push(s); subs.sort((a, b) => a.order - b.order); return () => subs.splice(subs.indexOf(s), 1); };
  clock.onRewind = (f) => rewinders.push(f);

  function update(dt) {
    clock.dt = dt; clock.t += dt;
    for (const s of subs) s.update && s.update(dt, clock.t);
  }
  function draw() {
    clock.frame++;
    for (const s of subs) s.draw && s.draw(clock.t);
  }

  let last = 0, raf = 0;
  function loop(now) {
    raf = requestAnimationFrame(loop);
    const ms = last ? now - last : 16.7; last = now;
    clock.onFrameTime?.(ms);
    if (!clock.paused) update(Math.min(maxDt, ms / 1000) * clock.speed);
    draw();
  }
  clock.start = () => { if (capture || clock.running) return; clock.running = true; last = 0; raf = requestAnimationFrame(loop); };
  clock.stop = () => { clock.running = false; cancelAnimationFrame(raf); };

  /** Deterministic: simulate in fixed steps from the current time up to t (rewinding to 0 if t is earlier), then draw once. */
  clock.renderAt = (t) => {
    if (clock.running) clock.stop();
    if (t + 1e-9 < clock.t) {
      clock.t = 0; clock.frame = 0;
      if (capture) Math.random = rng(opts.seed || 1);
      rewinders.forEach(f => f());
    }
    let guard = 0;
    while (clock.t + step * 0.5 <= t && guard++ < 1e6) update(step);
    draw();
  };
  return clock;
}
