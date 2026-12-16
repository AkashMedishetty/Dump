// Open — touch-cube launch trigger, show-screen output.
// The LED wall shows a drawn twin of the physical cube standing on a floor of LED dots. Palms on the real cube
// (or the simulator, touch, keys) light its pads; light runs down the cube edges and out across the floor matrix.
// When every pad is held, the cube counts down 3·2·1 with the lighting desk, then unfolds flat and opens the reveal.
import { createPiece, clamp, lerp, ease, smoothstep } from '../_kit/index.js';
import { createCubeLink } from './cube-link.js';
import { PAD_LAYOUT } from './cube-core.js';

// ---------- world ----------
const G = 0.16, R = 6.4, GN = Math.round(2 * R / G) + 1;          // floor LED matrix: spacing, radius, nodes per row
const NODES = GN * GN;
const NX = new Float32Array(NODES), NZ = new Float32Array(NODES), ND = new Float32Array(NODES), NC = new Float32Array(NODES);
const LIT = new Float32Array(NODES);                                // chase / pulse brightness 0..1, decays
const TAU = Math.PI * 2;
for (let j = 0; j < GN; j++) for (let i = 0; i < GN; i++) {
  const n = j * GN + i, x = -R + i * G, z = -R + j * G;
  NX[n] = x; NZ[n] = z; ND[n] = Math.hypot(x, z); NC[n] = Math.max(Math.abs(x), Math.abs(z));
}
const node = (i, j) => (i < 0 || j < 0 || i >= GN || j >= GN) ? -1 : j * GN + i;
const nodeAt = (x, z) => node(Math.round((x + R) / G), Math.round((z + R) / G));

// ---------- show state ----------
let chases = [], rings = [], runners = [];
let yaw = 0.6, yawV = 0, open = 0, focus = 0, countMix = 0, revealT = -1, lastPhase = '', latched = false, holdT = 0;
let pads = [], padOwner = new Map(), held = 0, prevDown = [];
let cam = null, voices = {}, link = null, video = null;

// ---------- small helpers ----------
const sstep = (a, b, x) => smoothstep(a, b, x);
const wrapAngle = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const nearest = (a, base, step) => base + Math.round((a - base) / step) * step;
const fmt = (s, o) => String(s || '').replace(/\{(\w+)\}/g, (_, k) => o[k] ?? '');

const padLayout = (n) => PAD_LAYOUT(n).map((p, i) => ({ ...p, i, down: false, on: 0, since: -9, ripple: [] }));

// ---------- camera: orbit about a target, pitch from level (0) to top-down (π/2) ----------
function camera(k) {
  const { W, H } = k;
  const pitch = lerp(lerp(0.40, 0.46, focus) + 0.04 * countMix, Math.PI / 2, ease.inOutCubic(open));
  const D = lerp(lerp(5.0, 4.55, focus) + 1.5 * countMix, 6.7, ease.inOutCubic(open));
  const ty = lerp(0.52, 0, ease.inOutCubic(open));
  // the unfolded net is centred on its own middle (it extends one face further on the "front" side)
  const fx = Math.sin(yaw) * 0.5, fz = Math.cos(yaw) * 0.5, o = ease.inOutCubic(open);
  const f = H * 1.42 * (W / H < 1 ? 0.62 : 1);
  const pc = Math.cos(pitch), ps = Math.sin(pitch);
  return { pitch, D, tx: fx * o, ty, tz: fz * o, cx: W / 2, cy: H * lerp(0.53 + 0.17 * countMix, 0.5, o), f, cp: pc, sp: ps, pos: [fx * o, ty + D * ps, fz * o + D * pc] };
}
function proj(c, x, y, z, out) {
  const qx = x - c.tx, qy = y - c.ty, qz = z - c.tz;
  const yc = qy * c.cp - qz * c.sp, zc = qy * c.sp + qz * c.cp, d = c.D - zc;
  out[0] = c.cx + c.f * qx / d; out[1] = c.cy - c.f * yc / d; out[2] = d; return out;
}
// cube-local → world (yaw about the vertical axis)
function rot(lx, ly, lz, out) { const c = Math.cos(yaw), s = Math.sin(yaw); out[0] = lx * c + lz * s; out[1] = ly; out[2] = -lx * s + lz * c; return out; }

// unfold: sides rotate a about their base edges; the top rides on the front face and opens b further
function cubeFaces(a, b) {
  const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(a + b), sb = Math.sin(a + b);
  const side = (fn) => [fn(-0.5, 0), fn(0.5, 0), fn(0.5, 1), fn(-0.5, 1)];
  return {
    bottom: [[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5]],
    front: side((s, h) => [s, h * ca, 0.5 + h * sa]),
    back: side((s, h) => [-s, h * ca, -0.5 - h * sa]),
    right: side((s, h) => [0.5 + h * sa, h * ca, -s]),
    left: side((s, h) => [-0.5 - h * sa, h * ca, s]),
    top: [[-0.5, 0], [0.5, 0], [0.5, 1], [-0.5, 1]].map(([x, d]) => topPt(x, d, ca, sa, cb, sb)),
  };
}
// a point on the top face: x across, d = 0 at the front edge → 1 at the back edge
function topPt(x, d, ca, sa, cb, sb) { return [x, ca + d * sb, 0.5 + sa - d * cb]; }

// ---------- floor light ----------
function spawnChase(k, x, z, dir, o = {}) {
  const n = nodeAt(x, z); if (n < 0) return;
  chases.push({ i: n % GN, j: (n / GN) | 0, di: dir[0], dj: dir[1], p: 0, v: o.v ?? 15, life: o.life ?? (34 + (k.rng() * 30) | 0), turn: o.turn ?? 0.12, amp: o.amp ?? 1 });
}
function burst(k, count, o = {}) {
  for (let n = 0; n < count; n++) {
    const a = (n / count) * TAU + k.rng() * 0.3;
    const dx = Math.cos(a), dz = Math.sin(a);
    const dir = Math.abs(dx) > Math.abs(dz) ? [Math.sign(dx), 0] : [0, Math.sign(dz)];
    spawnChase(k, dx * 0.62, dz * 0.62, dir, o);
  }
}
function updateFloor(k, dt, t) {
  const decay = Math.exp(-dt * 3.2);
  for (let n = 0; n < NODES; n++) LIT[n] *= decay;
  // LED shimmer: a few random pixels breathe in the idle floor
  const tw = Math.floor(18 * dt * 60 * (0.4 + 0.6 * k.states.mix.attract));
  for (let s = 0; s < tw; s++) { const n = (k.rng() * NODES) | 0; if (ND[n] > 0.9) LIT[n] = Math.max(LIT[n], 0.22 + 0.2 * k.rng()); }
  for (let c = chases.length - 1; c >= 0; c--) {
    const ch = chases[c];
    ch.p += ch.v * dt;
    while (ch.p >= 1) {
      ch.p -= 1; ch.i += ch.di; ch.j += ch.dj; ch.life--;
      const n = node(ch.i, ch.j);
      if (n < 0 || ND[n] > R - 0.3 || ch.life <= 0) { chases.splice(c, 1); break; }
      LIT[n] = Math.max(LIT[n], ch.amp);
      if (k.rng() < ch.turn) { const s = k.rng() < 0.5 ? 1 : -1; [ch.di, ch.dj] = ch.di ? [0, s] : [s, 0]; }
    }
  }
  for (let r = rings.length - 1; r >= 0; r--) {
    const rg = rings[r], front = (t - rg.t0) * rg.v;
    if (front - rg.w > R) { rings.splice(r, 1); continue; }
    const lo = front - rg.w, hi = front + rg.w;
    for (let n = 0; n < NODES; n++) {
      const d = rg.square ? NC[n] : ND[n]; if (d < lo || d > hi) continue;
      const v = rg.amp * (1 - Math.abs(d - front) / rg.w);
      if (v > LIT[n]) LIT[n] = v;
    }
  }
}

// ---------- the piece ----------
createPiece({
  id: 'touch-cube-launch-trigger',
  title: 'Open — touch-cube launch trigger',
  output: '1080p',
  renderer: '2d',
  inputs: ['pointer'],                 // phones: panel → Input → Phone controllers (relay); the cube arrives via cube-link.js
  copy: {
    eyebrow: 'PurpleHat Events presents', event: 'Launch night', date: 'Tonight · Main stage',
    cta: 'Place your palms on the cube', progress: '{n} of {N} palms', hold: 'Hold still',
    revealEyebrow: 'Now open', payoff: 'People + places = experiences',
  },
  states: { idle: 12, payoffHold: 1.0, payoffDur: 13, cooldown: 3, resetDur: 2.4, fade: 1.0 },
  capture: { dur: 20, poster: 8.75 },
  demo: { script: [[0, 0], [2.6, 1], [3.7, 2], [4.7, 3], [5.6, 4], [19.6, 0]] },
  params: {
    pads: { label: 'Palm pads on the cube', value: 4, min: 1, max: 6, step: 1, section: 'Cube' },
    armed: { label: 'Armed (accepts the trigger)', value: true, section: 'Cube' },
    holdTime: { label: 'Hold to trigger', value: 1.0, min: 0.2, max: 4, step: 0.1, format: v => v.toFixed(1) + ' s', section: 'Cube' },
    bridge: { label: 'Show bridge URL', type: 'text', value: '', placeholder: 'ws://show-pc:8790/ws', section: 'Cube' },
    countFrom: { label: 'Count from', value: 3, min: 0, max: 10, step: 1, section: 'Show' },
    countStep: { label: 'Count interval', value: 1.0, min: 0.5, max: 2, step: 0.05, format: v => v.toFixed(2) + ' s', section: 'Show' },
    revealHold: { label: 'Hold reveal', value: 10, min: 0, max: 120, step: 1, format: v => v ? v + ' s' : 'until reset (R)', section: 'Show' },
    revealVideo: { label: 'Reveal film (URL, optional)', type: 'text', value: '', placeholder: 'media/reveal.mp4', section: 'Show' },
    chaseRate: { label: 'Floor chases per palm', value: 4, min: 0, max: 8, step: 0.5, section: 'Look' },
    shimmer: { label: 'Idle LED shimmer', value: true, section: 'Look' },
    rotate: { label: 'Idle rotation', value: 0.12, min: 0, max: 0.5, step: 0.01, section: 'Look' },
  },
  presence: (k) => held > 0,
  payoff: (k) => k.params.armed && !latched && held >= k.params.pads,

  setup(k) {
    pads = padLayout(k.params.pads);
    const applyDur = () => k.states.set('payoffDur', k.params.countFrom * k.params.countStep + (k.params.revealHold || 1e6));
    applyDur();
    k.states.set('payoffHold', k.params.holdTime);
    k.panel.on('countFrom', applyDur); k.panel.on('countStep', applyDur); k.panel.on('revealHold', applyDur);
    k.panel.on('holdTime', (v) => k.states.set('payoffHold', v));
    k.panel.on('armed', (v) => { if (k.states.state === 'attract') sendState(k, v ? 'ATTRACT' : 'STANDBY'); });
    k.panel.on('pads', (v) => { pads = padLayout(v); padOwner.clear(); });

    // hardware link (USB serial / show bridge / simulator tab)
    link = createCubeLink({ pads: k.params.pads, bridgeUrl: k.params.bridge, capture: k.capture,
      onCmd: (c) => { if (c.c === 'go') k.states.trigger(); else if (c.c === 'reset') k.states.go('reset'); else if (c.c === 'arm') k.params.armed = !!c.v; } });
    k.panel.on('bridge', (v) => link.setBridge(v));
    k.panel.status(() => `<span><i>${k.stage.fps.toFixed(0)}</i> fps · q <i>${k.stage.quality.toFixed(2)}</i> · ${k.stage.pxW}×${k.stage.pxH}</span><span>state <i>${k.states.state}</i> · <i>${held}/${k.params.pads}</i> palms · ${k.params.armed ? '<i>ARMED</i>' : 'disarmed'}</span><span>cube: usb <i>${link.status.serial}</i> · bridge <i>${link.status.bridge}</i>${link.status.sim ? ' · <i>simulator</i>' : ''}${link.status.fw ? ' · fw ' + link.status.fw : ''}</span>`);
    k.panel.button('cube.usb', '', 'Connect cube (USB)…', () => link.connectSerial(), 'Cube');
    k.panel.button('cube.sim', '', 'Open cube simulator', () => open_('sim.html'), 'Cube');
    k.panel.button('cube.go', '', 'GO now (Space)', () => k.states.trigger(), 'Cube');
    k.panel.button('cube.reset', '', 'Reset to standby (R)', () => k.states.go('reset'), 'Cube');
    k.panel.hint('Cube', 'Keys: 1–6 hold pads · Space GO · R reset · A arm/disarm. The bridge relays the Ethernet cube and fires lighting/laser/media cues.');
    k.input.on('key', (e) => {
      const key = e.key.toLowerCase();
      if (key === ' ') { e.preventDefault?.(); k.states.trigger(); }
      else if (key === 'r') k.states.go('reset');
      else if (key === 'a') k.params.armed = !k.params.armed;
    });

    // reveal film (optional): plays full-frame once the cube has opened
    const loadVideo = (url) => {
      if (video) { video.pause(); video = null; }
      if (!url || k.capture) return;
      video = Object.assign(document.createElement('video'), { src: url, muted: false, playsInline: true, preload: 'auto', loop: false });
      video.onerror = () => { console.warn('[cube] reveal film failed to load', url); video = null; };
    };
    loadVideo(k.params.revealVideo); k.panel.on('revealVideo', loadVideo);

    // sound
    voices.pluck = k.audio.voice('pluck', null, { reverb: 0.3 });
    voices.hit = k.audio.voice('membrane', null, { reverb: 0.25, volume: -4 });
    voices.bell = k.audio.voice('bell', null, { reverb: 0.55 });
    voices.pad = k.audio.voice('pad', null, { reverb: 0.6, volume: -6 });

    // guest type (all from theme copy, so a client JSON replaces it)
    const c = k.theme.copy;
    k.eyebrow = k.ui.caption(c.eyebrow, { at: [0.055, 0.085], align: 'left', size: 0.0165, fade: 0.45 });
    k.title = k.ui.title(c.event, { at: [0.055, 0.135], align: 'left', valign: 'top', size: 0.062, fade: 0.45 });
    k.date = k.ui.caption(c.date, { at: [0.055, 0.235], align: 'left', size: 0.0165, color: 'ink', fade: 0.45 });
    k.cta = k.ui.prompt(c.cta, { at: [0.5, 0.905], fade: 0.45 });
    k.mark = k.ui.logo({ width: 0.07, at: [0.945, 0.925] });
    k.rEyebrow = k.ui.caption(c.revealEyebrow, { at: [0.5, 0.265], size: 0.022, color: 'muted' });
    k.rLine = k.ui.caption(c.payoff, { at: [0.5, 0.74], size: 0.026, color: 'ink', tracking: 0.12 });
    k.rTitle = k.ui.title(c.event, { at: [0.5, 0.5], size: 0.12 });   // used when the theme has no logo
    k.theme.onChange(() => { const c = k.theme.copy; k.eyebrow.set(c.eyebrow); k.title.set(c.event); k.date.set(c.date); k.rEyebrow.set(c.revealEyebrow); k.rLine.set(c.payoff); k.rTitle.set(c.event); });
    reset(k);
  },
  reset(k) { reset(k); },

  onState(s, prev, k) {
    if (s === 'payoff') { latched = true; revealT = -1; lastPhase = ''; }
    if (s === 'reset') { cue(k, 'reset'); sendState(k, 'RESET'); if (video) { video.pause(); video.currentTime = 0; } }
    if (s === 'attract') { cue(k, 'attract'); sendState(k, k.params.armed ? 'ATTRACT' : 'STANDBY'); }
    if (s === 'engage' && prev === 'attract') { cue(k, 'first-palm'); }
  },

  update(dt, t, k) {
    const { states, params, input } = k;
    const st = states.state, tp = states.time;

    // ---- pads: hardware/sim link OR keys OR people (touch, phones, synthetic demo) ----
    if (pads.length !== params.pads) pads = padLayout(params.pads);
    const seen = new Set();
    for (const p of input.people) {
      if ((p.presence ?? 1) < 0.6) continue;
      seen.add(p.id);
      if (!padOwner.has(p.id)) { const used = new Set(padOwner.values()); const free = pads.findIndex(pd => !used.has(pd.i)); if (free >= 0) padOwner.set(p.id, free); }
    }
    for (const id of [...padOwner.keys()]) if (!seen.has(id)) padOwner.delete(id);
    const owned = new Set(padOwner.values());
    held = 0;
    for (const pd of pads) {
      const down = owned.has(pd.i) || !!link?.pads[pd.i] || input.keys.has(String(pd.i + 1));
      if (down && !pd.down) onPalm(k, pd, t);
      if (!down && pd.down) cue(k, 'palm-off', pd.i);
      pd.down = down; if (down) held++;
      pd.on += ((down ? 1 : 0) - pd.on) * Math.min(1, dt * 9);
      if (down && t - (pd.lastRipple ?? -9) > 0.75) { pd.ripple.push(t); pd.lastRipple = t; }
      pd.ripple = pd.ripple.filter(r0 => t - r0 < 1.6);
      if (down && params.chaseRate > 0 && st !== 'payoff' && k.rng() < params.chaseRate * dt) launchFromPad(k, pd, 0.9);
    }
    if (held === 0) latched = false;
    const all = held >= params.pads && params.armed && !latched;
    holdT = all && st !== 'payoff' ? holdT + dt : 0;
    if (all && holdT > 0 && holdT - dt <= 0) { cue(k, 'all-palms'); sendState(k, 'HOLD'); }

    // ---- show timeline inside the payoff: count → GO → open → reveal ----
    const step = params.countStep, nCount = params.countFrom, tGo = nCount * step;
    let phase = st;
    if (st === 'payoff') {
      if (tp < tGo) {
        const n = nCount - Math.floor(tp / step);
        phase = 'count' + n;
        if (phase !== lastPhase) { cue(k, 'count', n); sendState(k, 'COUNT', n); onCount(k, n, t); }
      } else {
        phase = 'go';
        if (lastPhase.startsWith('count') || lastPhase === '') { cue(k, 'go'); sendState(k, 'GO'); onGo(k, t); }
        if (tp - tGo > 2.4 && revealT < 0) { revealT = t; cue(k, 'reveal'); sendState(k, 'REVEAL'); if (video) { video.currentTime = 0; video.play().catch(() => {}); } }
      }
      lastPhase = phase;
    }
    const r = st === 'payoff' ? tp - tGo : -1;                  // seconds since GO (negative before)
    if (revealT >= 0 && st === 'payoff') { const rv = t - revealT; if (rv > 1.2 && Math.floor((rv - 1.2) / 2.6) !== Math.floor((rv - 1.2 - dt) / 2.6)) rings.push({ t0: t, v: 3.2, w: 0.45, amp: 0.55, square: true }); }

    // ---- camera + cube motion ----
    const counting = st === 'payoff' && r < 0;
    const wantOpen = st === 'payoff' && r >= 0 ? 1 : 0;
    open = wantOpen ? clamp(open + dt / 1.7) : clamp(open - dt / 2.0);
    focus += ((st === 'attract' ? 0 : 1) - focus) * Math.min(1, dt * 1.6);
    countMix += ((counting ? 1 : 0) - countMix) * Math.min(1, dt * 3);
    if (open > 0 || wantOpen) { const tg = nearest(yaw, Math.PI / 2, Math.PI); yaw += (tg - yaw) * Math.min(1, dt * 3.2); yawV = 0; }
    else if (st === 'attract' && focus < 0.5) { yawV += (params.rotate - yawV) * Math.min(1, dt * 0.8); yaw += yawV * dt; }
    else { const tg = nearest(yaw, Math.PI / 4 + 0.2, Math.PI / 2); yawV *= Math.exp(-dt * 3); yaw += yawV * dt + (tg - yaw) * Math.min(1, dt * 1.8); }
    yaw = wrapAngle(yaw);

    if (!k.capture && Math.floor(t) !== Math.floor(t - dt)) link?.send({ t: 'state', s: lastState.s, n: lastState.n });   // 1 Hz host heartbeat
    if (params.shimmer || st !== 'attract') updateFloor(k, dt, t);
    for (let i = runners.length - 1; i >= 0; i--) { const rn = runners[i]; rn.p += dt / rn.dur; if (rn.p >= 1) { runners.splice(i, 1); const [wx, , wz] = rot(rn.base[0], 0, rn.base[2], [0, 0, 0]); const L = Math.hypot(wx, wz) || 1; const dx = wx / L, dz = wz / L; spawnChase(k, wx * 1.15, wz * 1.15, Math.abs(dx) > Math.abs(dz) ? [Math.sign(dx), 0] : [0, Math.sign(dz)], { amp: rn.amp }); } }

    // ---- type ----
    const c = k.theme.copy, pre = st !== 'payoff' && st !== 'reset';
    k.eyebrow.show(pre && open < 0.05); k.title.show(pre && open < 0.05); k.date.show(pre && open < 0.05);
    k.mark.show(pre && open < 0.05 && k.theme.logo.kind !== 'none');
    if (st === 'engage') k.cta.set(all ? c.hold : fmt(c.progress, { n: held, N: params.pads }));
    else k.cta.set(c.cta);
    k.cta.show(params.armed && (st === 'attract' || st === 'engage'));
    const rv = revealT >= 0 && st === 'payoff' ? t - revealT : -1;
    const logoLess = k.theme.logo.kind === 'none';
    const filmUp = video && video.readyState >= 2 && rv >= 0;
    k.rEyebrow.show(rv > 0.5 && !filmUp); k.rLine.show(rv > 1.3 && !filmUp); k.rTitle.show(logoLess && rv > 0.3 && !filmUp);
  },

  draw(k, t) {
    const g = k.ctx, { W, H, u, theme, states } = k;
    const su = u / 1080, ink = theme.colors.ink, bg = theme.colors.bg;
    cam = camera(k);
    g.globalAlpha = 1; g.fillStyle = bg; g.fillRect(0, 0, W, H);
    const P = [0, 0, 0], Q = [0, 0, 0];

    // ---- floor LED matrix (dots in alpha buckets → few fills) ----
    const NB = 14, paths = Array.from({ length: NB }, () => new Path2D());
    const rv = revealT >= 0 && states.state === 'payoff' ? t - revealT : -1;
    const dim = 1 - 0.72 * sstep(0, 1.2, rv);                        // the floor steps back behind the reveal
    for (let n = 0; n < NODES; n++) {
      const d = ND[n]; if (d > R) continue;
      proj(cam, NX[n], 0, NZ[n], P);
      if (P[2] <= 0.2) continue;
      const fade = sstep(R, R - 1.4, d);
      const lit = LIT[n];
      const a = (0.13 + 0.87 * lit) * fade * dim;
      if (a < 0.02) continue;
      const pitch = G * cam.f / P[2];
      const s = Math.max(1.1 * su, pitch * (0.15 + 0.11 * lit));
      if (P[0] < -s || P[0] > W + s || P[1] < -s || P[1] > H + s) continue;
      paths[Math.min(NB - 1, Math.round(a * (NB - 1)))].rect(P[0] - s / 2, P[1] - s / 2, s, s);
    }
    g.fillStyle = ink;
    for (let b = 1; b < NB; b++) { g.globalAlpha = b / (NB - 1); g.fill(paths[b]); }
    g.globalAlpha = 1;

    // ---- cube (opaque faces painted far → near) ----
    const o = open, a = ease.inOutCubic(clamp(o * 1.25)) * Math.PI / 2, b = ease.inOutCubic(clamp(o * 1.25 - 0.25)) * Math.PI / 2;
    const F = cubeFaces(a, b);
    const r = states.state === 'payoff' ? states.time - k.params.countFrom * k.params.countStep : -1;
    const netOut = sstep(2.2, 3.3, r);                                 // the opened net expands away to make room
    const netScale = 1 + 5.5 * ease.inOutCubic(netOut), netA = 1 - sstep(2.5, 3.3, r);
    if (netA > 0.003) {
      const scr = (pt) => { rot(pt[0], pt[1], pt[2], Q); proj(cam, Q[0], Q[1], Q[2], P); const cx = cam.cx, cy = cam.cy; return [cx + (P[0] - cx) * netScale, cy + (P[1] - cy) * netScale, P[2]]; };
      const faces = Object.entries(F).map(([name, q]) => {
        const s = q.map(scr), w = q.map(p => rot(p[0], p[1], p[2], [0, 0, 0]));
        const c = [0, 1, 2].map(i => (w[0][i] + w[1][i] + w[2][i] + w[3][i]) / 4);
        const e1 = [0, 1, 2].map(i => w[1][i] - w[0][i]), e2 = [0, 1, 2].map(i => w[3][i] - w[0][i]);
        let n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
        const out = (c[0]) * n[0] + (c[1] - 0.5) * n[1] + (c[2]) * n[2]; if (out < 0) n = n.map(v => -v);
        const facing = n[0] * (cam.pos[0] - c[0]) + n[1] * (cam.pos[1] - c[1]) + n[2] * (cam.pos[2] - c[2]) > 0;
        return { name, s, facing, depth: s.reduce((m, p) => m + p[2], 0) / 4 };
      });
      faces.sort((A, B) => (A.name === 'bottom' ? -1 : B.name === 'bottom' ? 1 : (A.facing - B.facing) || (B.depth - A.depth)));
      const facing = Object.fromEntries(faces.map(f => [f.name, f.facing]));
      const edgeVis = (A, B) => { const e = 1e-6, adj = [];
        if (Math.abs(A[0] - B[0]) < e && Math.abs(Math.abs(A[0]) - 0.5) < e) adj.push(A[0] > 0 ? 'right' : 'left');
        if (Math.abs(A[1] - B[1]) < e) adj.push(A[1] > 0.5 ? 'top' : 'bottom');
        if (Math.abs(A[2] - B[2]) < e && Math.abs(Math.abs(A[2]) - 0.5) < e) adj.push(A[2] > 0 ? 'front' : 'back');
        return adj.some(n => facing[n]); };
      const lw = Math.max(1.4, 2.1 * su);
      const engageGlow = clamp(focus);
      const fillFrac = clamp(held / Math.max(1, k.params.pads));
      const flash = (name, idx) => r > 1.5 ? sstep(0, 0.035, r - 1.55 - idx * 0.07) * (1 - sstep(0.09, 0.26, r - 1.55 - idx * 0.07)) : 0;
      const order = ['bottom', 'left', 'back', 'right', 'front', 'top'];
      for (const fc of faces) {
        const s = fc.s;
        // flat shade by orientation (screen-space winding gives the facing)
        const ax = s[1][0] - s[0][0], ay = s[1][1] - s[0][1], bx = s[3][0] - s[0][0], by = s[3][1] - s[0][1];
        const area = ax * by - ay * bx;
        const shade = fc.name === 'top' ? 0.085 : fc.name === 'bottom' ? 0.05 : 0.035 + 0.03 * Math.abs(Math.sin(yaw + (fc.name === 'left' || fc.name === 'right' ? Math.PI / 2 : 0)));
        const fl = flash(fc.name, order.indexOf(fc.name));
        g.globalAlpha = netA * (1 - sstep(2.15, 2.45, r));
        g.beginPath(); g.moveTo(s[0][0], s[0][1]); for (let i = 1; i < 4; i++) g.lineTo(s[i][0], s[i][1]); g.closePath();
        g.fillStyle = theme.mix('bg', 'ink', lerp(shade, 0.92, fl)); if (g.globalAlpha > 0.003) g.fill();
        g.lineJoin = 'round'; g.lineWidth = lw; g.strokeStyle = ink;
        g.globalAlpha = netA * lerp(0.62, 1, engageGlow) * (1 - 0.6 * netOut) * (area === 0 ? 0 : 1); g.stroke();
      }
      // LED edges: progress fill up the four vertical edges + a comet circling the cube (folded only)
      const folded = 1 - sstep(0, 0.25, o);
      if (folded > 0.01) {
        const V = (x, y, z) => scr([x, y, z]);
        const corners = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];
        g.lineCap = 'round'; g.strokeStyle = ink; g.lineWidth = lw * 2.3;
        const fillY = states.state === 'payoff' ? 1 : ease.outCubic(fillFrac) * (0.25 + 0.75 * fillFrac);
        const holdP = clamp(holdT / k.params.holdTime);
        g.globalAlpha = folded * netA;
        if (fillY > 0.01) for (const [x, z] of corners) { if (!edgeVis([x, 0, z], [x, 1, z])) continue; const A = V(x, 0, z), B = V(x, Math.min(1, fillY), z); g.beginPath(); g.moveTo(A[0], A[1]); g.lineTo(B[0], B[1]); g.stroke(); }
        if (holdP > 0 || states.state === 'payoff') { // the top ring closes while everyone holds
          const per = states.state === 'payoff' ? 1 : holdP; g.beginPath();
          for (let e = 0; e <= 4 * per + 1e-6; e += 0.05) { const ee = Math.min(e, 4 * per), i = Math.floor(ee) % 4, f = ee - Math.floor(ee), c0 = corners[i], c1 = corners[(i + 1) % 4]; const pt = V(lerp(c0[0], c1[0], f), 1, lerp(c0[1], c1[1], f)); e === 0 ? g.moveTo(pt[0], pt[1]) : g.lineTo(pt[0], pt[1]); }
          g.stroke();
        }
        // comet: bottom square → up → top square → down, repeats (the LED chase inside the real cube's edges)
        const path = [[-0.5, 0, -0.5], [0.5, 0, -0.5], [0.5, 0, 0.5], [-0.5, 0, 0.5], [-0.5, 0, -0.5], [-0.5, 1, -0.5], [0.5, 1, -0.5], [0.5, 1, 0.5], [-0.5, 1, 0.5], [-0.5, 1, -0.5], [-0.5, 0, -0.5]];
        const speed = states.state === 'payoff' ? 10 / k.params.countStep : lerp(1.6, 3.2, engageGlow);
        const head = (t * speed) % 10, len = 0.9;
        g.lineWidth = lw * 2.3; g.globalAlpha = folded * netA * (0.85 - 0.25 * fillFrac); g.beginPath();
        for (let s = Math.max(0, head - len), first = true; s <= head; s += 0.04) { const i = Math.floor(s) % 10, f = s - Math.floor(s); const A = path[i], B = path[i + 1]; if (!edgeVis(A, B)) { first = true; continue; } const pt = V(lerp(A[0], B[0], f), lerp(A[1], B[1], f), lerp(A[2], B[2], f)); first ? g.moveTo(pt[0], pt[1]) : g.lineTo(pt[0], pt[1]); first = false; }
        g.stroke(); g.lineCap = 'butt';
      }
      // pads on the top face (projected circles), ripples clipped to the face
      const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(a + b), sb = Math.sin(a + b);
      const tp = (x, d) => scr(topPt(x, d, ca, sa, cb, sb));
      const top = F.top.map(scr);
      g.save(); g.beginPath(); g.moveTo(top[0][0], top[0][1]); for (let i = 1; i < 4; i++) g.lineTo(top[i][0], top[i][1]); g.closePath(); g.clip();
      const circle = (pd, rr) => { g.beginPath(); for (let i = 0; i <= 40; i++) { const th = i / 40 * TAU; const pt = tp(pd.x + Math.cos(th) * rr, pd.d + Math.sin(th) * rr); i ? g.lineTo(pt[0], pt[1]) : g.moveTo(pt[0], pt[1]); } g.closePath(); };
      for (const pd of pads) {
        for (const r0 of pd.ripple) { const q = (t - r0) / 1.6; circle(pd, pd.r * (1 + q * 2.2)); g.globalAlpha = netA * 0.55 * (1 - q) * (1 - q); g.lineWidth = lw * 0.8; g.strokeStyle = ink; g.stroke(); }
        circle(pd, pd.r); g.globalAlpha = netA * (0.5 + 0.5 * pd.on); g.lineWidth = lw; g.strokeStyle = ink; g.stroke();
        if (pd.on > 0.01) { circle(pd, pd.r * (0.25 + 0.75 * ease.outCubic(pd.on))); g.globalAlpha = netA * pd.on; g.fillStyle = ink; g.fill(); }
        else { circle(pd, pd.r * 0.16); g.globalAlpha = netA * 0.6; g.fillStyle = ink; g.fill(); }
      }
      g.restore();
      // edge runners: palm → nearest top corner → down the edge (light travelling to the floor)
      g.lineCap = 'round'; g.strokeStyle = ink; g.lineWidth = lw * 2.3;
      for (const rn of runners) {
        if (o > 0.05) break;
        const pts = rn.path, total = rn.lens[rn.lens.length - 1], h = ease.inOutSine(rn.p) * total, tl = 0.32;
        g.globalAlpha = netA * (1 - sstep(0.85, 1, rn.p)); g.beginPath(); let first = true;
        for (let s = Math.max(0, h - tl); s <= h; s += 0.03) { let i = 0; while (i < rn.lens.length - 2 && rn.lens[i + 1] < s) i++; const f = (s - rn.lens[i]) / (rn.lens[i + 1] - rn.lens[i] || 1); const A = pts[i], B = pts[i + 1]; if (!edgeVis(A, B)) { first = true; continue; } const pt = V3(lerp(A[0], B[0], f), lerp(A[1], B[1], f), lerp(A[2], B[2], f)); first ? g.moveTo(pt[0], pt[1]) : g.lineTo(pt[0], pt[1]); first = false; }
        g.stroke();
      }
      g.lineCap = 'butt';
      function V3(x, y, z) { return scr([x, y, z]); }
    }
    g.globalAlpha = 1;

    // ---- countdown numerals ----
    if (states.state === 'payoff' && r < 0.35) {
      const step = k.params.countStep, tp = states.time, n = k.params.countFrom - Math.floor(tp / step);
      const ph = (tp % step) / step;
      if (n >= 1) {
        const inA = sstep(0, 0.08, ph), outA = 1 - sstep(0.88, 1, ph);
        const sc = 1.05 - 0.05 * ease.outCubic(ph);
        g.save(); g.translate(W / 2, H * 0.3); g.scale(sc, sc);
        g.font = theme.fontCSS(H * 0.42, 600); g.textAlign = 'center'; g.textBaseline = 'middle';
        // knock the numeral out of the scene with a flat ground-coloured backing so it reads at 5 m
        g.globalAlpha = inA * outA; g.fillStyle = ink; g.fillText(String(n), 0, H * 0.02);
        g.restore();
      }
    }

    // ---- reveal: the mark (or the client's film) ----
    if (rv >= 0) {
      const filmUp = video && video.readyState >= 2;
      if (filmUp) {
        const vw = video.videoWidth, vh = video.videoHeight, s = Math.max(W / vw, H / vh);
        g.globalAlpha = sstep(0, 0.6, rv); g.drawImage(video, (W - vw * s) / 2, (H - vh * s) / 2, vw * s, vh * s); g.globalAlpha = 1;
      } else if (theme.logo.kind !== 'none') {
        const lw = Math.min(W * 0.3, H * 0.5 / (theme.logo.aspect || 0.4)), lh = lw * (theme.logo.aspect || 0.4);
        const wipe = ease.inOutCubic(sstep(0, 1.0, rv));
        g.save(); g.beginPath(); g.rect(W / 2 - lw * 0.52 * wipe, 0, lw * 1.04 * wipe, H); g.clip();
        theme.logo.draw(g, W / 2, H * 0.5, lw, { align: 'center', color: ink, dotColor: theme.colors.accent, alpha: 1 });
        g.restore();
        // the wipe's leading edges are two thin rules, like the cube's last two edges sliding apart
        if (wipe < 1) { g.globalAlpha = 1 - wipe; g.fillStyle = ink; const ww = Math.max(1.5, 2 * su); g.fillRect(W / 2 - lw * 0.52 * wipe - ww / 2, H * 0.5 - lh * 0.75, ww, lh * 1.5); g.fillRect(W / 2 + lw * 0.52 * wipe - ww / 2, H * 0.5 - lh * 0.75, ww, lh * 1.5); g.globalAlpha = 1; }
      }
    }
  },
});

// ---------- show events ----------
function reset(k) {
  chases = []; rings = []; runners = []; LIT.fill(0);
  yaw = 0.6; yawV = 0; open = 0; focus = 0; countMix = 0; revealT = -1; lastPhase = ''; latched = false; holdT = 0; held = 0;
  padOwner.clear(); pads = padLayout(k.params.pads);
}
function onPalm(k, pd, t) {
  pd.since = t; pd.ripple.push(t); pd.lastRipple = t;
  voices.pluck?.play(['E4', 'G#4', 'B4', 'E5', 'G#5', 'B5'][pd.i % 6], '8n', 0.55);
  cue(k, 'palm', pd.i); sendState(k, 'ENGAGE', held + 1);
  launchFromPad(k, pd, 1);
}
function launchFromPad(k, pd, amp) {
  // pad → nearest top corner → down that vertical edge; on arrival a chase leaves across the floor
  const cx = pd.x < 0 ? -0.5 : 0.5, cz = (0.5 - pd.d) < 0 ? -0.5 : 0.5;
  const path = [[pd.x, 1, 0.5 - pd.d], [cx, 1, cz], [cx, 0, cz]];
  const lens = [0]; for (let i = 1; i < path.length; i++) lens.push(lens[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1], path[i][2] - path[i - 1][2]));
  if (runners.length < 24) runners.push({ path, lens, p: 0, dur: 0.55, base: [cx, 0, cz], amp });
}
function onCount(k, n, t) {
  rings.push({ t0: t, v: 7.5, w: 0.5, amp: 0.85, square: true });
  burst(k, 16, { v: 22, life: 60, turn: 0.06 });
  voices.hit?.play('C2', '8n', 0.9);
  voices.bell?.play(['B5', 'G#5', 'E5', 'B4', 'G#4', 'E4', 'B3', 'G#3', 'E3', 'B2'][Math.max(0, 3 - n) % 10] || 'E5', '4n', 0.4);
}
function onGo(k, t) {
  rings.push({ t0: t + 0.05, v: 5.5, w: 0.9, amp: 1, square: true });
  rings.push({ t0: t + 0.55, v: 4.2, w: 0.6, amp: 0.7, square: true });
  rings.push({ t0: t + 1.9, v: 6, w: 0.7, amp: 0.9, square: true });
  burst(k, 40, { v: 26, life: 80, turn: 0.05 });
  voices.hit?.play('C1', '2n', 1);
  const T = k.audio.Tone; ['E4', 'G#4', 'B4', 'E5', 'G#5'].forEach((n, i) => voices.bell?.play(n, '2n', 0.5, T ? T.now() + 0.4 + i * 0.09 : undefined));
  voices.pad?.play(['E3', 'B3', 'G#4', 'E4'], 6, 0.35);
}
function cue(k, name, n) {
  if (k.capture) return;
  link?.send({ t: 'cue', name: name === 'count' ? 'count' + n : name, n });
}
let lastState = { s: 'ATTRACT', n: undefined };
function sendState(k, s, n) { lastState = { s, n }; if (!k.capture) link?.send({ t: 'state', s, n }); }
function open_(url) { window.open(url, 'touch-cube-sim', 'width=900,height=720'); }
