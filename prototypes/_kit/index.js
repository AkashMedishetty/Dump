// index.js — re-exports + createPiece(), which wires stage, clock, input, states, theme, panel, ui and audio
// and exposes the capture contract (window.DUR, window.POSTER_T, window.render(t), window.READY).
export { createStage, parseOutput, PRESETS } from './stage.js';
export { createClock, rng } from './clock.js';
export { createInput, createSynthetic, MODELS } from './input.js';
export { createStates, STATES } from './states.js';
export { createTheme, THEMES, BRAND } from './theme.js';
export { createPanel } from './panel.js';
export { createAudio } from './audio.js';
export { createUI } from './ui.js';
import { createStage, PRESETS } from './stage.js';
import { createClock, rng } from './clock.js';
import { createInput } from './input.js';
import { createStates } from './states.js';
import { createTheme, THEMES } from './theme.js';
import { createPanel } from './panel.js';
import { createAudio } from './audio.js';
import { createUI } from './ui.js';

// easing helpers pieces commonly need
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
export const lerp = (a, b, t) => a + (b - a) * t;
export const smoothstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const ease = {
  inOutCubic: (x) => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2,
  outCubic: (x) => 1 - Math.pow(1 - x, 3),
  outExpo: (x) => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x),
  inOutSine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
  outBack: (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
};

/**
 * createPiece(def) → Promise<ctx>
 * def: { id, title, output, renderer:'2d'|'webgl2'|'three'|'none', THREE, inputs:[...], params:{...}, copy:{...},
 *        theme, states:{...}, payoff(ctx)→bool, presence(ctx)→bool, demo:{script,seed}, capture:{dur,poster},
 *        audio:true, setup(ctx), update(dt,t,ctx), draw(ctx,t), onState(state,prev,ctx), resize(w,h,ctx), reset(ctx) }
 */
export async function createPiece(def) {
  const q = new URLSearchParams(location.search);
  const capture = q.has('capture');
  const demoQ = q.has('demo') || capture;
  const seed = +(q.get('seed') || def.seed || 1);
  const id = def.id || location.pathname.split('/').filter(Boolean).slice(-2, -1)[0] || 'piece';
  document.title = document.title || def.title || id;

  // ---------- operator panel + kit settings ----------
  const panel = createPanel({ id, title: def.title || id });
  const outOpts = [...Object.entries(PRESETS).map(([k, p]) => ({ value: k, label: p.label })), { value: 'custom', label: 'Custom (LED map)' }];
  const defOut = def.output || '1080p';
  const isPreset = typeof defOut === 'string' && PRESETS[defOut];
  const [cw, ch] = isPreset ? [PRESETS[defOut].w, PRESETS[defOut].h] : typeof defOut === 'object' ? [defOut.w, defOut.h] : String(defOut).split(/x|×/i).map(Number);
  panel.add('kit.output', { section: 'Output', label: 'Output', value: isPreset ? defOut : 'custom', options: outOpts });
  panel.add('kit.w', { section: 'Output', label: 'Width px', type: 'text', value: String(cw || 1920) });
  panel.add('kit.h', { section: 'Output', label: 'Height px', type: 'text', value: String(ch || 1080) });
  panel.add('kit.rotation', { section: 'Output', label: 'Rotation', value: 0, options: [{ value: 0, label: '0°' }, { value: 90, label: '90°' }, { value: 180, label: '180°' }, { value: 270, label: '270°' }] });
  panel.add('kit.adaptive', { section: 'Output', label: 'Adaptive quality', value: true });
  panel.add('kit.fullscreen', { section: 'Output', label: 'Kiosk fullscreen', value: false });
  panel.add('kit.cursor', { section: 'Output', label: 'Hide cursor', value: true });
  const sources = def.inputs || ['pointer'];
  const camOn = sources.some(s => ['hands', 'pose', 'segment'].includes(s));
  panel.add('kit.input', { section: 'Input', label: 'Source', value: 'auto', options: [{ value: 'auto', label: camOn ? 'Auto (camera → touch)' : 'Auto (touch / mouse)' }, ...(camOn ? [{ value: 'camera', label: 'Camera only' }] : []), { value: 'pointer', label: 'Touch / mouse only' }, { value: 'demo', label: 'Demo (synthetic)' }] });
  if (camOn) {
    panel.add('kit.camera', { section: 'Input', label: 'Camera', value: '', options: [{ value: '', label: 'Default camera' }], free: true });
    panel.add('kit.mirror', { section: 'Input', label: 'Mirror', value: true });
    panel.add('kit.sensitivity', { section: 'Input', label: 'Sensitivity', value: 0.5, min: 0, max: 1 });
  }
  panel.add('kit.demoIdle', { section: 'Input', label: 'Auto demo after', value: 0, min: 0, max: 300, step: 5, format: v => v ? v + 's' : 'off' });
  panel.add('kit.phone', { section: 'Input', label: 'Phone controllers', value: sources.includes('phone') });
  panel.add('kit.phoneUrl', { section: 'Input', label: 'Relay URL', type: 'text', value: '', placeholder: 'ws://this-host:8787/ws' });
  if (sources.includes('mic') || def.mic) panel.add('kit.micGain', { section: 'Input', label: 'Mic gain', value: 1, min: 0, max: 4 });
  panel.add('kit.warpEdit', { section: 'Calibration', label: 'Corner pin', value: false });
  panel.add('warp', { type: 'hidden', value: null });
  if (camOn) for (const [k, l, v] of [['roiX', 'Camera ROI x', 0], ['roiY', 'Camera ROI y', 0], ['roiW', 'Camera ROI w', 1], ['roiH', 'Camera ROI h', 1]]) panel.add('kit.' + k, { section: 'Calibration', label: l, value: v, min: 0, max: 1, step: 0.01 });
  const themeOpts = () => [...Object.values(THEMES).map(t => ({ value: t.name, label: t.label })), ...(panel.get('kit.clientTheme') ? [{ value: 'client', label: (panel.get('kit.clientTheme').label || 'Client') + ' (client)' }] : [])];
  panel.add('kit.clientTheme', { type: 'hidden', value: null });
  panel.add('kit.theme', { section: 'Experience', label: 'Theme', value: def.theme || 'phe', options: themeOpts(), free: true });
  panel.add('kit.idle', { section: 'Experience', label: 'Idle timeout', value: def.states?.idle ?? 20, min: 5, max: 180, step: 1, format: v => v + 's' });
  panel.add('kit.volume', { section: 'Experience', label: 'Volume', value: 0.8, min: 0, max: 1 });

  // ---------- modules ----------
  const qTheme = q.get('theme');
  const themeSel = qTheme || panel.get('kit.theme');
  const theme = createTheme(themeSel === 'client' && panel.get('kit.clientTheme') ? panel.get('kit.clientTheme') : themeSel, { copy: def.copy || {} });
  const outputArg = q.get('output') || (panel.get('kit.output') === 'custom' ? `${panel.get('kit.w')}x${panel.get('kit.h')}` : panel.get('kit.output'));
  const stage = createStage({ output: outputArg, renderer: def.renderer || '2d', THREE: def.THREE, capture, antialias: def.antialias, alpha: def.alpha, maxScale: def.maxScale });
  const clock = createClock({ capture, seed, step: def.step });
  clock.onFrameTime = stage.tick;
  stage.adaptive = !capture && panel.get('kit.adaptive');
  stage.kiosk.fullscreen = panel.get('kit.fullscreen'); stage.kiosk.hideCursor = panel.get('kit.cursor'); stage.showCursor(false);
  if (panel.get('kit.rotation')) stage.setRotation(panel.get('kit.rotation'));
  if (panel.get('warp')) stage.setCorners(panel.get('warp'));
  const D = def.capture?.dur ?? 16;
  const input = createInput({
    stage, sources, mode: demoQ ? 'demo' : panel.get('kit.input'),
    demo: { script: def.demo?.script || [[0, 0], [0.2 * D, 1], [0.45 * D, 2], [0.88 * D, 0]], period: capture ? 0 : (def.demo?.period ?? D + 4), seed },
    settings: { mirror: panel.get('kit.mirror') ?? true, sensitivity: panel.get('kit.sensitivity') ?? 0.5, camera: panel.get('kit.camera') || '', demoIdle: panel.get('kit.demoIdle'), phone: panel.get('kit.phone'), phoneUrl: panel.get('kit.phoneUrl'), micGain: panel.get('kit.micGain') ?? 1, roi: [panel.get('kit.roiX') ?? 0, panel.get('kit.roiY') ?? 0, panel.get('kit.roiW') ?? 1, panel.get('kit.roiH') ?? 1] },
  });
  const states = createStates({ ...(def.states || {}), idle: panel.get('kit.idle') });
  const ui = createUI({ stage, theme });
  const audio = createAudio({ enabled: def.audio !== false && !capture, volume: panel.get('kit.volume') });

  // ---------- piece params ----------
  const params = {};
  for (const [k, spec0] of Object.entries(def.params || {})) {
    const spec = typeof spec0 === 'object' && spec0 !== null && !Array.isArray(spec0) ? spec0 : { value: spec0 };
    panel.add(k, { section: spec.section || 'Piece', ...spec });
    Object.defineProperty(params, k, { get: () => panel.get(k), set: (v) => panel.set(k, v), enumerable: true });
  }

  const ctx = {
    def, id, capture, demo: demoQ, seed, stage, canvas: stage.canvas, ctx: stage.ctx, gl: stage.gl, renderer: stage.renderer,
    clock, input, states, theme, ui, panel, params, audio, rng: rng(seed),
    get W() { return stage.w; }, get H() { return stage.h; }, get u() { return Math.min(stage.w, stage.h); },
    get quality() { return stage.quality; }, get t() { return clock.t; },
  };

  // ---------- panel wiring ----------
  const applyOutput = () => stage.setOutput(panel.get('kit.output') === 'custom' ? `${parseInt(panel.get('kit.w')) || 1920}x${parseInt(panel.get('kit.h')) || 1080}` : panel.get('kit.output'));
  const showCustom = () => { const c = panel.get('kit.output') === 'custom'; panel.show('kit.w', c); panel.show('kit.h', c); };
  showCustom();
  panel.on('kit.output', () => { showCustom(); applyOutput(); });
  panel.on('kit.w', applyOutput); panel.on('kit.h', applyOutput);
  panel.on('kit.rotation', (v) => { stage.setRotation(v); panel.set('warp', null); });
  panel.on('kit.adaptive', (v) => { stage.adaptive = v; if (!v) stage.setQuality(1); });
  panel.on('kit.fullscreen', (v) => { stage.kiosk.fullscreen = v; if (v) stage.fullscreen(true); });
  panel.on('kit.cursor', (v) => { stage.kiosk.hideCursor = v; });
  panel.on('kit.input', (v) => input.setMode(v));
  for (const k of ['camera', 'mirror', 'sensitivity', 'demoIdle', 'phone', 'phoneUrl', 'micGain']) panel.on('kit.' + k, (v) => input.set(k, v));
  panel.on('*', (v, k) => { if (/^kit\.roi/.test(k)) input.settings.roi = ['X', 'Y', 'W', 'H'].map(a => panel.get('kit.roi' + a)); });
  panel.on('kit.warpEdit', (v) => stage.editWarp(v && panel.isOpen));
  stage.onWarp((c) => panel.set('warp', c, { silent: true }));
  panel.button('kit.resetWarp', '', 'Reset corner pin', () => { stage.resetWarp(); panel.set('warp', null, { silent: true }); }, 'Calibration');
  panel.on('kit.theme', (v) => theme.set(v === 'client' ? panel.get('kit.clientTheme') : v));
  panel.button('kit.loadTheme', '', 'Load client theme JSON…', () => {
    const f = Object.assign(document.createElement('input'), { type: 'file', accept: '.json,application/json' });
    f.onchange = async () => { try { const j = JSON.parse(await f.files[0].text()); panel.set('kit.clientTheme', j, { silent: true }); panel.setOptions('kit.theme', themeOpts()); panel.set('kit.theme', 'client'); } catch (e) { console.warn('[kit] bad theme JSON', e); } };
    f.click();
  }, 'Experience');
  panel.on('kit.idle', (v) => states.set('idle', v));
  panel.on('kit.volume', (v) => audio.setVolume(v));
  panel.button('kit.payoff', '', 'Trigger payoff now', () => states.trigger(), 'Experience');
  panel.button('kit.fs', '', 'Fullscreen (F)', () => stage.fullscreen(), 'Output');
  input.on('cameras', (list) => panel.setOptions('kit.camera', [{ value: '', label: 'Default camera' }, ...list.map(c => ({ value: c.id, label: c.label }))]));
  panel.onOpen((open) => { stage.showCursor(open); stage.editWarp(open && panel.get('kit.warpEdit')); });

  // live camera preview with ROI + detections (operator only)
  if (camOn) {
    const pv = document.createElement('canvas'); pv.width = 280; pv.height = 158;
    pv.style.cssText = 'width:100%;margin-top:8px;border-radius:8px;background:#0b0a10;display:block';
    panel.mount('Calibration', pv);
    const g = pv.getContext('2d');
    setInterval(() => {
      if (!panel.isOpen) return;
      g.fillStyle = '#0b0a10'; g.fillRect(0, 0, pv.width, pv.height);
      const v = input.video;
      if (v && v.readyState >= 2) { g.save(); if (input.settings.mirror) { g.translate(pv.width, 0); g.scale(-1, 1); } g.globalAlpha = 0.85; g.drawImage(v, 0, 0, pv.width, pv.height); g.restore(); const [x, y, w, h] = input.settings.roi; g.strokeStyle = '#2563EB'; g.lineWidth = 1.5; g.strokeRect((input.settings.mirror ? 1 - x - w : x) * pv.width, y * pv.height, w * pv.width, h * pv.height); }
      else { g.fillStyle = '#6F6985'; g.font = '500 11px DM Sans, sans-serif'; g.textAlign = 'center'; g.fillText('Camera: ' + input.status.camera, pv.width / 2, pv.height / 2 + 4); }
      g.fillStyle = '#F4F1EB'; for (const p of input.points) { g.beginPath(); g.arc(p.x / stage.w * pv.width, p.y / stage.h * pv.height, 3, 0, 7); g.fill(); }
    }, 100);
  }
  panel.hint('Experience', 'C toggles this panel · triple-tap top-left on touch screens · F fullscreen · Esc closes. Corner pin: drag handles, arrows nudge (Shift ×10), Tab next corner.');
  panel.status(() => {
    const cam = input.status.camera !== 'off' ? ` · camera <i>${input.status.camera}</i>` : '';
    return `<span><i>${stage.fps.toFixed(0)}</i> fps</span><span>quality <i>${stage.quality.toFixed(2)}</i></span><span>${stage.pxW}×${stage.pxH}</span><span>state <i>${states.state}</i></span><span>input <i>${input.source}</i> · ${input.people.length} people${cam}</span>`;
  });

  // ---------- loop ----------
  states.on((s, prev) => def.onState?.(s, prev, ctx));
  stage.onResize((w, h) => def.resize?.(w, h, ctx));
  clock.onRewind(() => { input.reset(); states.reset(); ctx.rng = rng(seed); def.reset?.(ctx); });
  clock.add({
    order: 0,
    update(dt, t) {
      input.update(dt, t);
      const present = def.presence ? def.presence(ctx) : input.present;
      states.update(dt, { present, payoff: def.payoff ? !!def.payoff(ctx) : false });
      def.update?.(dt, t, ctx);
      ui.update(dt, t);
    },
    draw(t) { if (stage.ctx) stage.begin2D(); def.draw?.(ctx, t); },
  });

  await theme.ready;
  await document.fonts.ready;
  await def.setup?.(ctx);

  window.KIT = ctx;
  window.KIT_OUTPUT = { w: stage.w, h: stage.h };
  window.DUR = D;
  window.POSTER_T = def.capture?.poster ?? D * 0.66;
  window.render = (t) => clock.renderAt(t);
  if (!capture) { input.start(); clock.start(); }
  window.READY = true;
  return ctx;
}
