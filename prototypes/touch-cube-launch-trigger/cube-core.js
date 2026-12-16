// cube-core.js — the cube's own brain and LED patterns, as a reference implementation.
// The simulator (sim.html) runs this file; firmware/cube_trigger/cube_trigger.ino is a line-for-line port
// (same constants, same state names, same pattern maths), so what you rehearse on the simulator is what the
// real cube's LEDs do.
//
// Layout (default build, see hardware/BOM.md):
//   EDGES  12 aluminium-channel edges × EP pixels (WS2815 12 V, 60/m on a 500 mm cube → 30 px/edge)
//   PADS   N palm pads under the top panel, each with an RING-pixel ring (WS2812B 24-px rings)
//   FLOOR  one LED run from the cube to the LED wall (WS2815, 60/m), FP pixels, pixel 0 at the cube
//
// The cube follows the show screen while it hears from it (STATE messages). If the host goes silent for
// HOST_TIMEOUT s it runs STANDALONE: it judges the hold itself, counts down locally and fires the GO contact
// (only if the ARM key switch is on) — so a crashed show PC never kills the launch.

export const EP = 30, RING = 24, FP = 360, HOST_TIMEOUT = 5;
// cube vertices (unit cube, y up) and the 12 edges in wiring order: bottom loop, v0 up, top loop, v1..v3 up
export const V = [[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5], [-0.5, 1, -0.5], [0.5, 1, -0.5], [0.5, 1, 0.5], [-0.5, 1, 0.5]];
export const EDGES = [[0, 1], [1, 2], [2, 3], [3, 0], [0, 4], [4, 5], [5, 6], [6, 7], [7, 4], [1, 5], [2, 6], [3, 7]];
// the comet route (edge indices; same as the screen's cube comet): bottom loop → up v0 → top loop → back down v0
const ROUTE = [0, 1, 2, 3, 4, 5, 6, 7, 8, -4];

/** palm pad positions on the top face: x across (−0.5..0.5), d from the front edge (0) to the back edge (1), radius */
export function PAD_LAYOUT(n) {
  const L = {
    1: [[0, 0.5]], 2: [[-0.22, 0.5], [0.22, 0.5]], 3: [[0, 0.28], [-0.22, 0.66], [0.22, 0.66]],
    4: [[-0.22, 0.28], [0.22, 0.28], [-0.22, 0.72], [0.22, 0.72]],
    5: [[-0.25, 0.25], [0.25, 0.25], [0, 0.5], [-0.25, 0.75], [0.25, 0.75]],
    6: [[-0.27, 0.3], [0, 0.3], [0.27, 0.3], [-0.27, 0.7], [0, 0.7], [0.27, 0.7]],
  }[n] || [[0, 0.5]];
  return L.map(([x, d]) => ({ x, d, r: n <= 4 ? 0.125 : 0.095 }));
}

const WARM = [255, 196, 140], VIOLET = [86, 34, 255];   // LED-space colours (violet is lifted: #2A0D6E is too dark on LEDs)
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

export function createCube({ pads = 4, holdS = 1.0, countFrom = 3, countStep = 1.0, brightness = 0.85 } = {}) {
  const c = {
    pads, holdS, countFrom, countStep, brightness, armKey: true,
    state: 'ATTRACT', n: 0, since: 0, t: 0, hostSeen: -99, standalone: false,
    down: new Array(8).fill(false), downT: new Array(8).fill(-9),
    edge: new Float32Array(12 * EP * 3), ring: new Float32Array(8 * RING * 3), floor: new Float32Array(FP * 3),
    comets: [],                       // floor comets: { x (px), v (px/s), a }
    out: [],                          // outgoing messages for the host: ['PAD', i, 0|1] / ['GO']
    contact: 0,                       // GO dry-contact remaining on-time (s)
  };
  const held = () => { let h = 0; for (let i = 0; i < c.pads; i++) if (c.down[i]) h++; return h; };
  const go = (s, n = 0) => { if (c.state !== s || c.n !== n) { c.state = s; c.n = n; c.since = c.t; onEnter(s, n); } };
  function onEnter(s, n) {
    if (s === 'GO') { for (let i = 0; i < 6; i++) c.comets.push({ x: -i * 26, v: 900, a: 1 }); if (c.armKey) c.contact = 0.5; c.out.push(['GO']); }
    if (s === 'COUNT') c.comets.push({ x: 0, v: 520, a: 1 });
  }

  /** a palm sensor changed (from MPR121, or a click in the simulator) */
  c.setPad = (i, d) => {
    if (i >= c.pads || c.down[i] === d) return;
    c.down[i] = d; if (d) c.downT[i] = c.t; c.out.push(['PAD', i, d ? 1 : 0]);
    if (d) for (let k = 0; k < 2; k++) c.comets.push({ x: -k * 14, v: 380, a: 0.9 });
  };
  /** STATE message from the show screen */
  c.host = (s, n = 0) => { c.hostSeen = c.t; c.standalone = false; if (s === 'PING') return; go(s, +n || 0); };

  c.update = (dt) => {
    c.t += dt; const t = c.t, h = held(), st = t - c.since;
    c.contact = Math.max(0, c.contact - dt);
    // ---- standalone brain (host silent) ----
    c.standalone = t - c.hostSeen > HOST_TIMEOUT;
    if (c.standalone) {
      const all = h >= c.pads;
      if (c.state === 'ATTRACT' || c.state === 'STANDBY' || c.state === 'RESET') { if (h > 0) go('ENGAGE', h); else if (c.state === 'RESET' && st > 2) go('ATTRACT'); }
      else if (c.state === 'ENGAGE') { if (all) go('HOLD'); else if (h === 0) go('ATTRACT'); else c.n = h; }
      else if (c.state === 'HOLD') { if (!all) go('ENGAGE', h); else if (st >= c.holdS) go('COUNT', c.countFrom); }
      else if (c.state === 'COUNT') { if (st >= c.countStep) c.n > 1 ? go('COUNT', c.n - 1) : go('GO'); }
      else if (c.state === 'GO') { if (st >= 2.4) go('REVEAL'); }
      else if (c.state === 'REVEAL') { if (st >= 12 && h === 0) go('RESET'); }
    }
    // ---- floor comets (launch from the cube while palms are on it) ----
    if ((c.state === 'ENGAGE' || c.state === 'HOLD') && h > 0 && Math.floor(t * 3 * h) !== Math.floor((t - dt) * 3 * h)) c.comets.push({ x: 0, v: 360, a: 0.75 });
    for (const m of c.comets) m.x += m.v * dt;
    c.comets = c.comets.filter(m => m.x < FP + 40);
    render(h, st);
  };

  function put(buf, i, col, a) { a = clamp(a) * c.brightness; buf[i * 3] = col[0] * a; buf[i * 3 + 1] = col[1] * a; buf[i * 3 + 2] = col[2] * a; }

  function render(h, st) {
    const t = c.t, S = c.state, frac = c.pads ? h / c.pads : 0;
    // comet head position along the route (in edges), like the screen
    const speed = S === 'COUNT' ? 10 / c.countStep : S === 'ATTRACT' || S === 'STANDBY' ? 1.6 : 3.2;
    const head = (t * speed) % ROUTE.length;
    for (let e = 0; e < 12; e++) {
      const [a, b] = EDGES[e], A = V[a], B = V[b], vertical = A[1] !== B[1];
      for (let p = 0; p < EP; p++) {
        const f = (p + 0.5) / EP, y = A[1] + (B[1] - A[1]) * f;
        let v = 0;
        if (S === 'STANDBY') v = 0.04;
        else if (S === 'ATTRACT') v = 0.06 + 0.16 * (0.5 + 0.5 * Math.sin(t * Math.PI / 2));
        else if (S === 'ENGAGE' || S === 'HOLD') { v = 0.18; if (vertical && y <= frac * (0.25 + 0.75 * frac) + 0.001) v = 1; if (S === 'HOLD' && y === 1) v = Math.max(v, topFill(e, f, clamp(st / c.holdS))); }
        else if (S === 'COUNT') v = 0.25 + 0.75 * Math.exp(-st * 4);
        else if (S === 'GO') v = st < 0.4 ? ((st * 10 | 0) % 2 ? 0.05 : 1) : 0.6 + 0.4 * Math.exp(-(st - 0.4) * 2);
        else if (S === 'REVEAL') v = 0.55 + 0.06 * Math.sin(t * 1.3 + e);
        else if (S === 'RESET') v = 0.55 * (1 - sstep(0, 2, st)) + 0.06;
        // comet along the route
        if (S !== 'STANDBY' && S !== 'REVEAL' && S !== 'GO') {
          for (let r = 0; r < ROUTE.length; r++) {
            const re = ROUTE[r], ee = Math.abs(re);
            if (ee !== e) continue;
            const pos = r + (re < 0 ? 1 - f : f), d = ((head - pos) % ROUTE.length + ROUTE.length) % ROUTE.length;
            if (d < 0.9) v = Math.max(v, 1 - d / 0.9);
          }
        }
        put(c.edge, e * EP + p, WARM, v);
      }
    }
    // pad rings
    for (let i = 0; i < 8; i++) for (let p = 0; p < RING; p++) {
      let v = 0, col = WARM;
      if (i < c.pads) {
        const ang = p / RING;
        if (c.down[i]) { v = 1; const ripple = ((t - c.downT[i]) % 0.75) / 0.75; v = 0.7 + 0.3 * Math.cos((ang - ripple) * Math.PI * 2); }
        else if (S === 'STANDBY') { v = 0.05; col = VIOLET; }
        else if (S === 'ATTRACT' || S === 'ENGAGE' || S === 'HOLD') { col = VIOLET; const d = ((ang - t * 0.5 - i * 0.25) % 1 + 1) % 1; v = 0.12 + 0.6 * Math.max(0, 1 - d / 0.18); }
        else v = S === 'GO' || S === 'COUNT' ? 1 : 0.4;
      }
      put(c.ring, i * RING + p, col, v);
    }
    // floor run: base level + comets; during the count it fills toward the screen
    for (let p = 0; p < FP; p++) {
      let v = S === 'REVEAL' ? 0.15 + 0.12 * (0.5 + 0.5 * Math.sin(t * 1.2 - p * 0.02)) : S === 'STANDBY' ? 0 : 0.03;
      if (S === 'COUNT') { const fill = (c.countFrom - c.n + clamp(st / c.countStep)) / (c.countFrom + 1); if (p / FP < fill) v = Math.max(v, 0.35); }
      if (S === 'GO' && st > 0.5) v = Math.max(v, 0.4 * (1 - sstep(0.5, 2.4, st)) + 0.15);
      for (const m of c.comets) { const d = m.x - p; if (d >= 0 && d < 22) v = Math.max(v, m.a * (1 - d / 22)); }
      put(c.floor, p, WARM, v);
    }
  }
  // the top loop fills edge by edge while everyone holds
  function topFill(e, f, k) { const order = [5, 6, 7, 8], i = order.indexOf(e); if (i < 0) return 0; return k * 4 > i + f ? 1 : 0; }

  c.drain = () => { const o = c.out; c.out = []; return o; };
  return c;
}
