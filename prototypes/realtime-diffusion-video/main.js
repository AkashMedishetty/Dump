// Other Worlds — a live mirror that re-prints you in another world every time you pinch.
// Production engine: FluxRT (FLUX.2-klein-4B, real-time img2img on an RTX 4090/5090) through bridge/phe_fluxrt_bridge.py.
// Fallback engine (no GPU box, bridge down, demo, capture): five print styles rendered in one WebGL2 pass from the
// camera plate (live camera + selfie segmentation, or a synthetic gallery room with people).
// Attract: the empty room tours the worlds. Engage: pinch (or tap) to develop the next world from your fingertips.
// Payoff: after three worlds, a countdown, a shutter, and a 2×2 keepsake of the same moment in four worlds + QR.
import { createPiece, clamp, lerp, ease } from '../_kit/index.js';
import { createRenderer } from './render.js';
import { createPlate } from './plate.js';
import { createBridge } from './bridge.js';

const DECK = (await fetch(new URL('./worlds.json', import.meta.url)).then(r => r.json())).worlds;
const NW = DECK.length;
const NOTES = ['D4', 'F#4', 'A4', 'C#5', 'E5', 'B4'];
const DEMO_PINCH = [5.7, 7.5, 9.3];              // demo / capture: the guest pinches three times
const sstep = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const bump = (t, a, up, hold, down) => t < a - up ? 0 : t < a ? sstep((t - a + up) / up) : t < a + hold ? 1 : 1 - sstep((t - a - hold) / down);

let R = null, plate = null, bridge = null, L = null, voices = {};
const S = {};                                     // piece state (rewound by reset)
function resetState() {
  Object.assign(S, {
    cur: 0, prev: 0, wipe: null, lastChange: -1.6, changes: 0, history: [0], side: 1,
    pinchHeld: new Map(), handsOut: [], people: [], freeze: false, sheet: null, shutterT: -1, flash: 0,
    nameFlip: 0, nameSetAt: -1, tickN: -1, aiPrevAt: -1, shown: 0,
  });
}
resetState();

// ---------- layout (output px) ----------
// live: the mirror as a print with a passe-partout margin and a caption band.
// keepsake: four portrait crops (a contact strip in landscape, 2×2 in portrait) + type + QR.
const CELL_ASPECT = 0.82;
function layout(k) {
  const { W, H, u } = k, land = W >= H;
  const m = Math.round(0.042 * u), band = Math.round((land ? 0.118 : 0.1) * H);
  const frame = [m, m, W - 2 * m, H - m - band];
  const gt = Math.round(0.014 * u);
  let cells, col;
  if (land) {
    const cw = (W - 2 * m - 3 * gt) / 4, ch = cw / CELL_ASPECT;
    cells = [0, 1, 2, 3].map(i => [m + i * (cw + gt), m, cw, ch]);
    const y0 = (m + ch) / H + 0.085;
    col = { cap: [m / W, y0], title: [m / W, y0 + 0.035], qr: [1 - m / W, y0], qrAlign: 'right' };
  } else {
    const cw = (W - 2 * m - gt) / 2, ch = cw / CELL_ASPECT;
    cells = [0, 1, 2, 3].map(i => [m + (i % 2) * (cw + gt), m + Math.floor(i / 2) * (ch + gt), cw, ch]);
    const y0 = (m + 2 * ch + gt) / H + 0.04;
    col = { cap: [m / W, y0], title: [m / W, y0 + 0.025], qr: [1 - m / W, y0], qrAlign: 'right' };
  }
  return { land, m, band, frame, cells, bandY: (H - band / 2 + m * 0.15) / H, col };
}
// the frame window a keepsake cell shows: a portrait crop around the guest
function cropWindow(cx) {
  const f = L.frame, h = f[3] * 0.96, w = Math.min(f[2], h * CELL_ASPECT);
  return [clamp(cx - w / 2, 0, f[2] - w), f[3] * 0.03, w, h];
}

// palette: PhE worlds are printed only in Night / Warm White / Violet (flat); client themes resolve light/dark from bg + ink
function palette(k) {
  const th = k.theme, rgb = (c) => th.rgb(c);
  const lum = (c) => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  let light, dark;
  if (th.name.startsWith('phe')) { light = rgb('#F4F1EB'); dark = rgb('#07060A'); }
  else { const a = rgb(th.colors.bg), b = rgb(th.colors.ink); [light, dark] = lum(a) > lum(b) ? [a, b] : [b, a]; }
  return { bg: rgb(th.colors.bg), ink: rgb(th.colors.ink), light, dark, pri: rgb(th.colors.primary) };
}

function changeWorld(k, next, ox, oy, cause) {
  const t = k.t;
  if (S.wipe && t - S.wipe.t0 < 0.45) return false;     // let a develop get going before the next one
  next = ((next % NW) + NW) % NW; if (next === S.cur) return false;
  const ai = aiOn(k);
  if (ai && bridge.frame) { R.upload('aiPrev', bridge.frame); }
  S.prev = S.cur; S.cur = next;
  const f = L.frame, far = Math.max(...[[f[0], f[1]], [f[0] + f[2], f[1]], [f[0], f[1] + f[3]], [f[0] + f[2], f[1] + f[3]]].map(([x, y]) => Math.hypot(x - ox, y - oy)));
  const delay = ai ? clamp((bridge.status?.latency ?? 0.25) + 0.08, 0, 0.6) : 0;
  S.wipe = { t0: t + delay, ox, oy, far, dur: lerp(0.9, 1.35, far / (k.u * 1.9)), ai, done: false };
  S.lastChange = t; S.nameSetAt = t + delay + 0.25;
  if (cause !== 'tour') { S.changes++; S.history.push(next); }
  if (ai) bridge.setWorld(DECK[next].id);
  voices.pluck?.play(NOTES[next % NOTES.length], '8n', 0.55);
  voices.swish?.play(null, 0.7, 0.5);
  return true;
}
const aiOn = (k) => !k.capture && k.params.engine !== 'shader' && bridge?.live();

function sheetWorlds() {
  const seen = []; for (let i = S.history.length - 1; i >= 0 && seen.length < 4; i--) if (!seen.includes(S.history[i])) seen.unshift(S.history[i]);
  for (let w = 0; seen.length < Math.min(4, NW); w++) if (!seen.includes(w)) seen.unshift(w);
  return seen;
}

createPiece({
  id: 'realtime-diffusion-video',
  title: 'Other Worlds',
  output: '1080p',
  renderer: 'webgl2',
  antialias: false,
  inputs: ['hands', 'segment', 'pointer'],
  copy: {
    cta: 'Step into another world', ctaPinch: 'Pinch to change worlds', ctaLast: 'One more world', ctaHold: 'Hold still',
    world: 'World', payoff: 'Four worlds.\nOne you.', keepCap: 'Your keepsake', keep: 'Scan to keep it',
  },
  states: { idle: 15, payoffHold: 0.15, payoffDur: 9.2, cooldown: 8, resetDur: 2, engageAfter: 0.15 },
  capture: { dur: 20, poster: 15.6 },
  demo: { script: [[0, 0], [3.0, 1], [20, 1]], period: 26 },
  params: {
    engine: { label: 'Engine', value: 'auto', options: [{ value: 'auto', label: 'Auto: FluxRT, print styles if absent' }, { value: 'fluxrt', label: 'FluxRT bridge' }, { value: 'shader', label: 'Print styles only (no GPU)' }] },
    bridgeUrl: { label: 'Bridge URL (blank = off)', type: 'text', value: '' },
    tourEvery: { label: 'Attract tour every', value: 3, min: 1.5, max: 12, step: 0.5, format: v => v + 's' },
    autoAdvance: { label: 'Engage auto-advance', value: 12, min: 0, max: 40, step: 1, format: v => v ? v + 's' : 'off' },
    keepAfter: { label: 'Keepsake after N worlds', value: 3, min: 1, max: 8, step: 1 },
    countdown: { label: 'Countdown', value: 2.4, min: 1, max: 5, step: 0.1, format: v => v.toFixed(1) + 's' },
    pinchOn: { label: 'Pinch threshold', value: 0.78, min: 0.5, max: 0.95, step: 0.01 },
    cursors: { label: 'Hand cursors', value: true },
  },
  payoff: (k) => k.states.state === 'engage' && S.changes >= k.params.keepAfter && k.t - S.lastChange > 0.9 && k.input.present,

  setup(k) {
    R = createRenderer(k.gl);
    plate = createPlate();
    bridge = createBridge();
    // the bridge is only dialled when an operator has set its URL (panel, or ?bridge=ws://gpu-pc:8765); never in demo / capture
    const qb = new URLSearchParams(location.search).get('bridge');
    if (qb) k.params.bridgeUrl = qb;
    const wantBridge = () => !k.demo && k.params.engine !== 'shader' && !!k.params.bridgeUrl;
    bridge.enable(wantBridge(), k.params.bridgeUrl);
    k.panel.on('engine', () => bridge.enable(wantBridge(), k.params.bridgeUrl));
    k.panel.on('bridgeUrl', (v) => bridge.enable(wantBridge(), v));
    bridge.on('sheet', (bmp) => { R.upload('sheet', bmp); if (S.sheet) S.sheet.aiReady = k.t; });
    // a real QR (PNG from the bridge) replaces the placeholder for this keepsake; restored on the next payoff
    bridge.on('keepsake', (m) => { if (m.qr && k.qr) k.qr.el.firstChild.innerHTML = `<img src="${m.qr}" alt="" style="display:block;width:100%;height:100%;image-rendering:pixelated">`; });
    // operator status for the bridge (panel only)
    const st = document.createElement('div'); st.style.cssText = 'font:500 11px/1.5 DM Sans,sans-serif;color:#8F87AA;margin-top:8px';
    k.panel.mount('Piece', st);
    setInterval(() => { if (!k.panel.isOpen) return; const s = bridge.status, h = bridge.hello; st.innerHTML = `Bridge <b style="color:#F4F1EB">${bridge.state}</b>${h ? ` · ${h.engine} ${h.width}×${h.height}` : ''}${s ? ` · ${(+s.fps).toFixed(0)} fps · ${Math.round(s.latency * 1000)} ms · ${s.gpu_mb ? (s.gpu_mb / 1024).toFixed(1) + ' GB' : ''}` : ''}<br>Showing <b style="color:#F4F1EB">${aiOn(k) ? 'FluxRT' : 'print styles'}</b> · plate ${plate.source}`; }, 500);
    k.panel.hint('Piece', 'Run bridge/phe_fluxrt_bridge.py on the GPU PC (see README). Arrow keys change worlds; K takes a keepsake now.');

    voices.pluck = k.audio.voice('pluck', null, { reverb: 0.35 });
    voices.swish = k.audio.voice('noise', { envelope: { attack: 0.18, decay: 0.55, sustain: 0 } }, { reverb: 0.3 });
    voices.bell = k.audio.voice('bell', null, { reverb: 0.5 });
    voices.tick = k.audio.voice('pluck', null, { reverb: 0.15 });

    L = layout(k);
    plate.resize(L.frame[2], L.frame[3]);
    const c = k.theme.copy, bx = L.m / k.W;
    k.cap = k.ui.caption('', { at: [bx, L.bandY - 0.024], align: 'left', size: 0.0155 });
    k.names = [0, 1].map(() => k.ui.text('', { at: [bx, L.bandY + 0.016], align: 'left', size: 0.034, weight: 500, tracking: -0.015, fade: 0.3 }));
    k.names[0].set(DECK[0].name);
    k.cta = k.ui.prompt(c.cta, { at: [0.5, L.bandY], size: 0.021 });
    k.mark = k.ui.logo({ width: L.land ? 0.068 : 0.15, at: [1 - L.m / k.W, L.bandY], align: 'right', valign: 'middle' });
    k.sTitle = k.ui.title(c.payoff, { at: L.col.title, align: 'left', valign: 'top', size: 0.074 });
    k.sCap = k.ui.caption(c.keepCap, { at: L.col.cap, align: 'left', valign: 'top', size: 0.016 });
    k.qr = k.ui.qr({ at: L.col.qr, align: L.col.qrAlign, valign: 'top', size: 0.15, label: c.keep });
    fixQR(k);
    k.cellCaps = L.cells.map(r => k.ui.caption('', { at: [r[0] / k.W, (r[1] + r[3]) / k.H + 0.022], align: 'left', size: 0.0145 }));
    k.qrHTML = k.qr.el.firstChild.innerHTML;
    k.input.on('tap', (p) => { if (k.states.state !== 'payoff' && inFrame(p.x, p.y)) changeWorld(k, S.cur + 1, p.x, p.y, 'tap'); });
    k.input.on('key', (e) => {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const f = L.frame; changeWorld(k, S.cur + (e.key === 'ArrowRight' ? 1 : -1), e.key === 'ArrowRight' ? f[0] : f[0] + f[2], f[1] + f[3] / 2, 'key'); }
      if (e.key === 'k' || e.key === 'K') k.states.trigger();
    });
    k.theme.onChange(() => relayout(k));
  },

  resize(w, h, k) { relayout(k); },
  reset(k) { resetState(); plate.reset(); k.names.forEach((n, i) => { n.set(i ? '' : DECK[0].name); n.opacity = 0; }); },

  onState(s, prev, k) {
    if (s === 'payoff') { S.shutterT = -1; S.tickN = -1; S.sheet = null; if (k.qrHTML) k.qr.el.firstChild.innerHTML = k.qrHTML; }
    if (prev === 'payoff') { S.freeze = false; S.sheet = null; S.changes = 0; S.history = [S.cur]; }
    if (s === 'engage' && prev !== 'payoff') { S.changes = 0; S.history = [S.cur]; }
  },

  update(dt, t, k) {
    const { input, states, params, W, H, u } = k, st = states.state, f = L.frame;
    // ---- who is in the plate, and where are their hands (output px) ----
    const camLive = !k.demo && input.status.camera === 'live' && input.video && input.source !== 'demo';
    const hands = [];
    if (camLive) {
      for (const p of input.points) if (p.kind === 'hand') hands.push({ id: p.id, x: p.x, y: p.y, pinch: p.pinch ?? (p.down ? 1 : 0), a: 1 });
      S.people = [];
    } else {
      const period = k.capture ? 0 : 26, tau = period ? t % period : t;
      const k2p = plate.w / f[2];
      S.people = input.people.filter(p => p.synthetic).map(p => ({
        id: p.id, x: (p.x - f[0]) * k2p, presence: p.presence ?? 1,
        arms: [{ raise: 0, pinch: 0 }, { raise: bump(tau, 5.15, 0.55, 4.35, 0.7), pinch: Math.max(...DEMO_PINCH.map(a => bump(tau, a, 0.22, 0.16, 0.26))) }],
      }));
      plate.step(S.people, dt);
      for (const h of plate.hands(S.people)) if (h.raise > 0.25) hands.push({ id: h.id, x: f[0] + h.x / k2p, y: f[1] + h.y / k2p, pinch: h.pinch, a: sstep((h.raise - 0.25) / 0.4) * h.presence });
    }
    for (const p of input.points) if ((p.kind === 'mouse' || p.kind === 'touch') && !p.synthetic && inFrame(p.x, p.y)) hands.push({ id: p.id, x: p.x, y: p.y, pinch: p.down ? 1 : 0, a: 1, ptr: true });
    S.handsOut = hands;

    // ---- pinch → develop the next world from the fingertips ----
    if (st !== 'payoff') for (const h of hands) {
      if (h.ptr) continue;                              // pointers change worlds on tap
      const was = S.pinchHeld.get(h.id) || false;
      const on = was ? h.pinch > params.pinchOn - 0.3 : h.pinch > params.pinchOn;
      if (on && !was) changeWorld(k, S.cur + 1, h.x, h.y, 'pinch');
      S.pinchHeld.set(h.id, on);
    }
    // ---- attract tour + gentle auto-advance while engaged ----
    const tourEvery = params.tourEvery;
    if ((st === 'attract' || st === 'reset') && t - S.lastChange > tourEvery) { S.side = -S.side; changeWorld(k, S.cur + 1, S.side < 0 ? f[0] : f[0] + f[2], f[1] + f[3] * 0.55, 'tour'); }
    if (st === 'engage' && params.autoAdvance > 0 && t - S.lastChange > params.autoAdvance && states.time > params.autoAdvance) changeWorld(k, S.cur + 1, f[0] + f[2] / 2, f[1] + f[3], 'tour');
    if (S.wipe && !S.wipe.done && t - S.wipe.t0 > S.wipe.dur + 0.3) { S.wipe.done = true; S.prev = S.cur; }

    // ---- payoff: countdown → shutter → keepsake sheet → back to the mirror ----
    const CD = params.countdown, PD = states.cfg.payoffDur;
    if (st === 'payoff') {
      const tp = states.time;
      const tick = Math.floor(tp / (CD / 3));
      if (tp < CD && tick !== S.tickN) { S.tickN = tick; voices.tick?.play(tick < 2 ? 'A5' : 'D6', '32n', 0.45); }
      if (tp >= CD && S.shutterT < 0) {
        S.shutterT = t; S.freeze = true; drawPlate(k);              // the keepsake is exactly this instant
        const worlds = sheetWorlds();
        const who = S.people[0] ? S.people[0].x / plate.w * f[2] : (k.input.people[0] ? k.input.people[0].x - f[0] : f[2] / 2);
        S.sheet = { worlds, curSlot: worlds.indexOf(S.cur), ai: aiOn(k), aiReady: -1, crop: cropWindow(who) };
        if (S.sheet.ai) { if (bridge.frame) R.upload('aiPrev', bridge.frame); bridge.requestKeepsake(worlds.map(w => DECK[w].id)); }
        voices.swish?.play(null, '16n', 1);
        ['D5', 'F#5', 'A5', 'D6'].forEach((n, i) => voices.bell?.play(n, '2n', 0.4, k.audio.Tone ? k.audio.Tone.now() + 1.1 + i * 0.12 : undefined));
      }
    }
    S.flash = S.shutterT >= 0 ? Math.max(0, 1 - (t - S.shutterT) / 0.22) * (t - S.shutterT < 0.5 ? 1 : 0) : 0;

    // ---- guest type ----
    const c = k.theme.copy, pay = st === 'payoff', tp = states.time, inSheet = pay && tp > CD + 1.7 && tp < PD - 1.25;
    if (t >= S.nameSetAt && S.nameSetAt >= 0) {
      S.nameSetAt = -1; S.nameFlip ^= 1; S.shown = S.cur;
      k.names[S.nameFlip].set(DECK[S.cur].name);
    }
    const showBand = !(pay && tp > CD + 0.2 && tp < PD - 0.6);
    k.names.forEach((n, i) => n.show(showBand && i === S.nameFlip && !!n.text, { delay: 0.32 }));
    k.cap.set(`${c.world} ${String(S.shown + 1).padStart(2, '0')} / ${String(NW).padStart(2, '0')}`); k.cap.show(showBand);
    // contact-strip captions under each cell
    k.cellCaps.forEach((it, i) => {
      const w = S.sheet?.worlds[i];
      if (w !== undefined) it.set(`${String(i + 1).padStart(2, '0')}  ${DECK[w].name}`);
      it.show(inSheet && w !== undefined, { delay: 0.12 * i });
    });
    let cta = c.cta;
    if (st === 'engage') cta = S.changes === 0 ? c.ctaPinch : S.changes < params.keepAfter ? (params.keepAfter - S.changes === 1 ? c.ctaLast : c.ctaPinch) : c.ctaPinch;
    if (pay) cta = c.ctaHold;
    k.cta.set(cta); k.cta.show(!pay || tp < CD);
    k.sTitle.set(c.payoff); k.sTitle.show(inSheet);
    k.sCap.set(c.keepCap); k.sCap.show(inSheet, { delay: 0.15 });
    k.qr.show(inSheet, { delay: 0.35 });
    k.mark.show(k.theme.logo.kind !== 'none');
  },

  draw(k, t) {
    const { W, H, u, states, params, stage } = k, f = L.frame, st = states.state;
    // ---- plate (frozen during the keepsake) ----
    if (!S.freeze) { drawPlate(k); if (bridge.state === 'live') bridge.send(plate.lum); }
    const ai = aiOn(k);
    if (ai && bridge.frame && bridge.frame !== S.lastAI) { R.upload('ai', bridge.frame); S.lastAI = bridge.frame; }
    const styleOf = (w) => ai ? 9 : DECK[w].style;

    // ---- live cell with the develop front ----
    let cells;
    const wp = S.wipe;
    const liveCell = (rect) => {
      if (!wp || wp.done) return { rect, a: styleOf(S.cur), b: styleOf(S.cur) };
      const p = clamp((t - wp.t0) / wp.dur), r = ease.inOutSine(p) * (wp.far + 0.12 * u);
      return { rect, a: wp.ai && ai ? 10 : styleOf(S.prev), b: styleOf(S.cur), wipe: [wp.ox, wp.oy, r, 0.075 * u] };
    };
    const CD = params.countdown, PD = states.cfg.payoffDur, tp = states.time;
    if (st === 'payoff' && S.sheet) {
      const sh = S.sheet, ts = tp - CD;
      const grow = ease.inOutCubic(sstep((ts - 0.3) / 1.05) * (1 - sstep((tp - (PD - 1.0)) / 0.85)));
      const tgt = L.cells[sh.curSlot], full = [0, 0, f[2], f[3]];
      const rect = f.map((v, i) => lerp(v, tgt[i], grow)), src = full.map((v, i) => lerp(v, sh.crop[i], grow));
      const aiSheet = sh.ai && sh.aiReady >= 0;
      const curStyle = sh.ai ? (aiSheet ? 11 + sh.curSlot : 10) : DECK[S.cur].style;
      cells = [{ rect, src, a: curStyle, b: curStyle }];
      let order = 0;
      sh.worlds.forEach((w, slot) => {
        if (slot === sh.curSlot) return;
        const r = L.cells[slot], cx = r[0] + r[2] / 2, cy = r[1] + r[3] / 2, diag = Math.hypot(r[2], r[3]) / 2;
        const start = sh.ai ? (aiSheet ? Math.max(1.1, sh.aiReady - S.shutterT) : 99) : 1.1;
        const k2 = order++;
        const pin = sstep((ts - start - k2 * 0.22) / 0.95), pout = sstep((tp - (PD - 1.3) - k2 * 0.06) / 0.6);
        const rad = (pin * (1 - pout)) * (diag + 0.1 * u);
        if (rad <= 0) return;
        cells.push({ rect: r, src: sh.crop, a: -1, b: sh.ai ? 11 + slot : DECK[w].style, wipe: [cx, cy, rad, 0.06 * u] });
      });
    } else cells = [liveCell(f)];

    // ---- hand cursors ----
    const hands = [];
    if (params.cursors && st !== 'payoff') for (const h of S.handsOut) hands.push([h.x, h.y, clamp(h.pinch), clamp(h.a)]);
    const count = st === 'payoff' && tp < CD + 0.3 ? [clamp(tp / CD), 1 - sstep((tp - CD) / 0.3)] : [0, 0];
    R.draw({ pxW: stage.pxW, pxH: stage.pxH, scale: stage.scale, S: u / 1080, t, frame: f, cells, plate: [plate.w, plate.h], colors: palette(k), hands, handR: 0.026 * u, count, flash: S.flash });
  },
});

function drawPlate(k) {
  const camLive = !k.demo && k.input.status.camera === 'live' && k.input.video && k.input.source !== 'demo';
  if (!(camLive && plate.camera(k.input, L.frame))) plate.scene(S.people);
  R.upload('lum', plate.lum); R.upload('mask', plate.mask);
}
function inFrame(x, y) { const f = L.frame; return x >= f[0] && y >= f[1] && x <= f[0] + f[2] && y <= f[1] + f[3]; }
function relayout(k) {
  if (!k.cap) return;
  L = layout(k); plate.resize(L.frame[2], L.frame[3]);
  const bx = L.m / k.W;
  k.cap.move([bx, L.bandY - 0.024]); k.names.forEach(n => n.move([bx, L.bandY + 0.016])); k.cta.move([0.5, L.bandY]);
  k.mark.move([1 - L.m / k.W, L.bandY]);
  k.sTitle.move(L.col.title); k.sCap.move(L.col.cap); k.qr.move(L.col.qr); fixQR(k);
  k.cellCaps.forEach((it, i) => { const r = L.cells[i]; it.move([r[0] / k.W, (r[1] + r[3]) / k.H + 0.022]); });
}
// the kit's QR block sizes its font from o.size; give it a definite width so it aligns to the margin and the label never wraps
function fixQR(k) {
  const el = k.qr.el, w = 0.15 * k.u * 1.14;
  el.style.whiteSpace = 'normal'; el.style.textAlign = 'center'; el.style.width = w + 'px'; el.style.fontSize = '16px';
  el.firstChild.style.width = el.firstChild.style.height = (0.15 * k.u) + 'px';
  el.lastElementChild.style.whiteSpace = 'nowrap';
}
