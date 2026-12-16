// stage.js — output canvas at a fixed target resolution, letterboxed to the window,
// with corner-pin warp (projective, applied to canvas + UI overlay), kiosk mode and adaptive quality.
// Pieces always draw in OUTPUT pixels (stage.w × stage.h), whatever the window, DPR or render scale.

export const PRESETS = {
  '1080p':    { w: 1920, h: 1080, label: '1920 × 1080 landscape' },
  '4k':       { w: 3840, h: 2160, label: '3840 × 2160 landscape' },
  'portrait': { w: 1080, h: 1920, label: '1080 × 1920 portrait' },
  'floor':    { w: 1920, h: 1080, label: 'Floor 1920 × 1080 (top-down)', floor: true },
};

/** '1080p' | '4k' | 'portrait' | 'floor' | '1536x512' | {w,h,floor} → {key,w,h,floor} */
export function parseOutput(o) {
  if (o && typeof o === 'object') return { key: 'custom', w: o.w | 0, h: o.h | 0, floor: !!o.floor };
  const s = String(o || '1080p').toLowerCase();
  if (PRESETS[s]) return { key: s, ...PRESETS[s], floor: !!PRESETS[s].floor };
  const m = s.match(/^(\d+)\s*[x×]\s*(\d+)$/);
  if (m) return { key: 'custom', w: +m[1], h: +m[2], floor: false };
  return { key: '1080p', ...PRESETS['1080p'], floor: false };
}

// ---- homography helpers (unit square → quad) ----
function sq2quad(q) { // q: [[x0,y0],[x1,y1],[x2,y2],[x3,y3]] for (0,0),(1,0),(1,1),(0,1)
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q;
  const dx1 = x1 - x2, dx2 = x3 - x2, dy1 = y1 - y2, dy2 = y3 - y2;
  const sx = x0 - x1 + x2 - x3, sy = y0 - y1 + y2 - y3;
  let g = 0, h = 0;
  if (Math.abs(sx) > 1e-9 || Math.abs(sy) > 1e-9) {
    const det = dx1 * dy2 - dx2 * dy1 || 1e-9;
    g = (sx * dy2 - dx2 * sy) / det; h = (dx1 * sy - sx * dy1) / det;
  }
  return [x1 - x0 + g * x1, x3 - x0 + h * x3, x0, y1 - y0 + g * y1, y3 - y0 + h * y3, y0, g, h, 1];
}
function inv3(m) {
  const [a, b, c, d, e, f, g, h, i] = m;
  const A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g;
  const det = a * A + b * B + c * C || 1e-12;
  return [A / det, -(b * i - c * h) / det, (b * f - c * e) / det, B / det, (a * i - c * g) / det, -(a * f - c * d) / det, C / det, -(a * h - b * g) / det, (a * e - b * d) / det];
}

/**
 * createStage({ output, renderer:'2d'|'webgl2'|'three'|'none', THREE, antialias, alpha, capture, adaptive, parent })
 */
export function createStage(opts = {}) {
  const capture = !!opts.capture;
  const kind = opts.renderer || '2d';
  const parent = opts.parent || document.body;
  const listeners = { resize: [], quality: [], warp: [] };
  const emit = (k, ...a) => listeners[k].forEach(f => f(...a));

  // global kiosk-safe page styles
  const st = document.createElement('style');
  st.textContent = `html,body{margin:0;height:100%;overflow:hidden;background:#000;overscroll-behavior:none;user-select:none;-webkit-user-select:none;touch-action:none;-webkit-tap-highlight-color:transparent}
.kit-root{position:fixed;inset:0;overflow:hidden;background:#000;touch-action:none}
.kit-frame{position:absolute;left:0;top:0;transform-origin:0 0;overflow:hidden}
.kit-frame>canvas{position:absolute;left:0;top:0;width:100%;height:100%;display:block}
.kit-overlay{position:absolute;inset:0;pointer-events:none}
.kit-root.kit-nocursor,.kit-root.kit-nocursor *{cursor:none!important}
.kit-handle{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;border:1.5px solid #fff;background:rgba(37,99,235,.35);box-shadow:0 0 0 1px rgba(0,0,0,.5);z-index:40;cursor:grab;touch-action:none}
.kit-handle.sel{background:rgba(37,99,235,.9)}
.kit-handle::after{content:'';position:absolute;left:50%;top:50%;width:4px;height:4px;margin:-2px;border-radius:50%;background:#fff}`;
  document.head.appendChild(st);

  const root = document.createElement('div'); root.className = 'kit-root';
  const frame = document.createElement('div'); frame.className = 'kit-frame';
  const canvas = document.createElement('canvas');
  const overlay = document.createElement('div'); overlay.className = 'kit-overlay';
  frame.append(canvas, overlay); root.append(frame); parent.appendChild(root);

  const stage = {
    root, frame, canvas, overlay, kind, capture,
    w: 1920, h: 1080, floor: false, outputKey: '1080p',
    scale: 1, pxW: 1920, pxH: 1080,          // render scale and backing-store size
    quality: 1, adaptive: opts.adaptive !== false && !capture, adaptiveScale: opts.adaptiveScale !== false,
    frameMs: 16.7, fps: 60, rotation: 0, corners: null, ctx: null, gl: null, renderer: null,
  };

  // ---- contexts ----
  if (kind === '2d') stage.ctx = canvas.getContext('2d', { alpha: !!opts.alpha });
  else if (kind === 'webgl2') stage.gl = canvas.getContext('webgl2', { antialias: opts.antialias !== false, alpha: !!opts.alpha, preserveDrawingBuffer: capture, powerPreference: 'high-performance' });
  else if (kind === 'three') {
    if (!opts.THREE) throw new Error('stage: renderer "three" needs opts.THREE (the three module)');
    stage.renderer = new opts.THREE.WebGLRenderer({ canvas, antialias: opts.antialias !== false, alpha: !!opts.alpha, preserveDrawingBuffer: capture, powerPreference: 'high-performance' });
    stage.gl = stage.renderer.getContext();
  }

  function applyScale() {
    stage.pxW = Math.max(1, Math.round(stage.w * stage.scale)); stage.pxH = Math.max(1, Math.round(stage.h * stage.scale));
    if (stage.renderer) { stage.renderer.setPixelRatio(stage.scale); stage.renderer.setSize(stage.w, stage.h, false); }
    else { canvas.width = stage.pxW; canvas.height = stage.pxH; }
    if (stage.ctx) stage.ctx.setTransform(stage.scale, 0, 0, stage.scale, 0, 0);
  }
  /** Reset the 2D transform to output-pixel space (call at the top of draw if you change it). */
  stage.begin2D = () => { stage.ctx.setTransform(stage.scale, 0, 0, stage.scale, 0, 0); return stage.ctx; };

  stage.setOutput = (o) => {
    const p = parseOutput(o);
    Object.assign(stage, { w: p.w, h: p.h, floor: p.floor, outputKey: p.key });
    frame.style.width = p.w + 'px'; frame.style.height = p.h + 'px';
    applyScale(); layout(); emit('resize', stage.w, stage.h);
  };

  // ---- layout: letterbox + rotation + corner pin, as one CSS matrix3d on the frame ----
  let H = null, Hinv = null;
  function defaultCorners() {
    const ww = innerWidth, wh = innerHeight, rot = ((stage.rotation % 360) + 360) % 360;
    const sideways = rot === 90 || rot === 270;
    const aw = sideways ? stage.h : stage.w, ah = sideways ? stage.w : stage.h;
    const s = Math.min(ww / aw, wh / ah), dw = aw * s, dh = ah * s, x = (ww - dw) / 2, y = (wh - dh) / 2;
    const rect = [[x, y], [x + dw, y], [x + dw, y + dh], [x, y + dh]];
    const k = rot / 90; // rotate which screen corner the output's top-left lands on
    return [0, 1, 2, 3].map(i => rect[(i + k) % 4]).map(([a, b]) => [a / ww, b / wh]);
  }
  function layout() {
    const ww = innerWidth, wh = innerHeight;
    const c = (stage.corners || defaultCorners()).map(([a, b]) => [a * ww, b * wh]);
    const m = sq2quad(c);
    H = [m[0] / stage.w, m[1] / stage.h, m[2], m[3] / stage.w, m[4] / stage.h, m[5], m[6] / stage.w, m[7] / stage.h, m[8]];
    Hinv = inv3(H);
    frame.style.transform = `matrix3d(${H[0]},${H[3]},0,${H[6]},${H[1]},${H[4]},0,${H[7]},0,0,1,0,${H[2]},${H[5]},0,${H[8]})`;
    placeHandles();
  }
  /** window client px → output px (inverse of letterbox/rotation/warp) */
  stage.toOutput = (cx, cy) => {
    const [a, b, c, d, e, f, g, h, i] = Hinv; const z = g * cx + h * cy + i;
    return [(a * cx + b * cy + c) / z, (d * cx + e * cy + f) / z];
  };
  /** output px → window client px */
  stage.toClient = (x, y) => {
    const [a, b, c, d, e, f, g, h, i] = H; const z = g * x + h * y + i;
    return [(a * x + b * y + c) / z, (d * x + e * y + f) / z];
  };
  addEventListener('resize', layout);

  // ---- warp (corner pin) ----
  stage.setRotation = (deg) => { stage.rotation = +deg || 0; stage.corners = null; layout(); emit('warp', stage.corners); };
  stage.setCorners = (c) => { stage.corners = c && c.length === 4 ? c.map(p => [+p[0], +p[1]]) : null; layout(); };
  stage.resetWarp = () => { stage.corners = null; layout(); emit('warp', null); };
  let handles = null, sel = 0;
  function placeHandles() {
    if (!handles) return;
    const c = stage.corners || defaultCorners();
    handles.forEach((el, i) => { el.style.left = c[i][0] * innerWidth + 'px'; el.style.top = c[i][1] * innerHeight + 'px'; el.classList.toggle('sel', i === sel); });
  }
  const onKey = (e) => {
    if (!handles) return;
    const d = (e.shiftKey ? 10 : 1), dx = { ArrowLeft: -d, ArrowRight: d }[e.key] || 0, dy = { ArrowUp: -d, ArrowDown: d }[e.key] || 0;
    if (e.key === 'Tab') { sel = (sel + 1) % 4; placeHandles(); e.preventDefault(); return; }
    if (!dx && !dy) return;
    const c = (stage.corners || defaultCorners()).map(p => p.slice());
    c[sel][0] += dx / innerWidth; c[sel][1] += dy / innerHeight; stage.corners = c; layout(); emit('warp', c); e.preventDefault();
  };
  addEventListener('keydown', onKey);
  /** Show/hide 4 draggable corner handles (operator calibration). Arrow keys nudge (Shift ×10), Tab cycles. */
  stage.editWarp = (on) => {
    if (!on) { handles?.forEach(h => h.remove()); handles = null; grid.style.display = 'none'; return; }
    if (handles) return;
    grid.style.display = 'block';
    handles = [0, 1, 2, 3].map(i => {
      const el = document.createElement('div'); el.className = 'kit-handle'; document.body.appendChild(el);
      el.addEventListener('pointerdown', (e) => {
        e.stopPropagation(); sel = i; el.setPointerCapture(e.pointerId);
        const move = (ev) => {
          const c = (stage.corners || defaultCorners()).map(p => p.slice());
          c[i] = [ev.clientX / innerWidth, ev.clientY / innerHeight]; stage.corners = c; layout();
        };
        const up = () => { el.removeEventListener('pointermove', move); el.removeEventListener('pointerup', up); emit('warp', stage.corners); };
        el.addEventListener('pointermove', move); el.addEventListener('pointerup', up);
      });
      return el;
    });
    placeHandles();
  };
  // calibration grid drawn in output pixels (inside the warped frame)
  const grid = document.createElement('div');
  grid.style.cssText = 'position:absolute;inset:0;display:none;pointer-events:none;z-index:5;background-image:linear-gradient(rgba(255,255,255,.35) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.35) 1px,transparent 1px);background-size:10% 10%;outline:2px solid rgba(37,99,235,.9);outline-offset:-2px';
  frame.appendChild(grid);

  // ---- kiosk ----
  let cursorTimer = 0, cursorForced = false;
  stage.kiosk = { fullscreen: false, hideCursor: true };
  const showCursor = (on) => root.classList.toggle('kit-nocursor', !on);
  stage.showCursor = (on) => { cursorForced = on; showCursor(on || !stage.kiosk.hideCursor); };
  addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('wheel', e => { if (!e.target.closest?.('.kit-panel')) e.preventDefault(); }, { passive: false });
  addEventListener('pointermove', () => {
    if (!stage.kiosk.hideCursor || cursorForced) return;
    showCursor(true); clearTimeout(cursorTimer); cursorTimer = setTimeout(() => !cursorForced && showCursor(false), 2500);
  });
  stage.fullscreen = (on = !document.fullscreenElement) => {
    if (on && !document.fullscreenElement) document.documentElement.requestFullscreen?.().catch(() => {});
    else if (!on && document.fullscreenElement) document.exitFullscreen?.().catch(() => {});
  };
  const gesture = () => { if (stage.kiosk.fullscreen && !capture) stage.fullscreen(true); };
  addEventListener('pointerdown', gesture); addEventListener('keydown', (e) => { if (e.key === 'f' || e.key === 'F') { if (!e.target.closest?.('input,select,textarea')) stage.fullscreen(); } else gesture(); });
  showCursor(!stage.kiosk.hideCursor);

  // ---- adaptive quality ----
  let acc = 0, n = 0, good = 0;
  const SCALES = [[0.75, 1], [0.5, 0.85], [0.25, 0.72], [0, 0.6]];
  stage.setQuality = (q, fixed) => {
    stage.quality = Math.max(0, Math.min(1, q)); if (fixed !== undefined) stage.adaptive = !fixed;
    const s = stage.adaptiveScale && !capture ? SCALES.find(([t]) => stage.quality >= t)[1] : 1;
    const baseScale = opts.maxScale || 1;
    if (Math.abs(s * baseScale - stage.scale) > 1e-3) { stage.scale = s * baseScale; applyScale(); emit('resize', stage.w, stage.h); }
    emit('quality', stage.quality);
  };
  /** called once per presented frame by the clock with the real frame time in ms */
  stage.tick = (ms) => {
    if (!(ms > 0) || ms > 250) return;
    stage.frameMs += (ms - stage.frameMs) * 0.05; stage.fps = 1000 / stage.frameMs;
    if (!stage.adaptive) return;
    acc += ms; n++;
    if (acc < 1000) return;
    const avg = acc / n; acc = 0; n = 0;
    if (avg > 19.5) { good = 0; stage.setQuality(stage.quality - (avg > 28 ? 0.25 : 0.12)); }
    else if (avg < 17.6 && ++good >= 3 && stage.quality < 1) { good = 0; stage.setQuality(stage.quality + 0.06); }
  };

  stage.onResize = (f) => (listeners.resize.push(f), f);
  stage.onQuality = (f) => (listeners.quality.push(f), f);
  stage.onWarp = (f) => (listeners.warp.push(f), f);

  stage.scale = opts.maxScale || 1;
  stage.setOutput(opts.output || '1080p');
  return stage;
}
