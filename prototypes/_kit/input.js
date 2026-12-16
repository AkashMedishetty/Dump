// input.js — unified input in OUTPUT pixels: pointers (multi-touch/mouse/pen), keyboard, camera + MediaPipe
// (hands, pose, selfie segmentation; lazy-loaded), microphone, phone controllers (WebSocket relay) and a
// seeded SYNTHETIC generator (scripted people with hands) for ?demo=1, attract loops and capture.
//
// Everything a piece usually needs:
//   input.people  [{ id, x, y, r, hands:[point], kind, synthetic, presence, age }]
//   input.points  [{ id, x, y, vx, vy, down, kind, personId, synthetic, age, pinch?, tip?, landmarks? }]
//   input.present (bool), input.activity (0..1), input.source ('camera'|'pointer'|'demo'|'phone')
//   input.mic { level, bands[16], beat }, input.video, input.mask, input.drawVideo(ctx), input.drawMask(ctx)
//   input.on('enter'|'leave'|'tap'|'key'|'phone'|'camera', fn)

const LIB = new URL('../_lib/', import.meta.url).href;
export const MODELS = {
  hands: 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task',
  pose: 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task',
  segment: 'https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite',
};

const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const sstep = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const ease = (x) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const hash = (i, s) => { let h = Math.imul(i + 1, 374761393) ^ Math.imul(s + 7, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };

// ---------------------------------------------------------------------------------------------
// Synthetic people. Pure function of time (same t → same output), so capture is reproducible.
// script: [[t, count], ...] — from time t on, `count` people are present. Loops every `period` s.
// ---------------------------------------------------------------------------------------------
export function createSynthetic({ seed = 1, script, period = 0, floor = false } = {}) {
  const sc = (script || [[0, 0], [3, 1], [7, 2], [13, 0]]).slice().sort((a, b) => a[0] - b[0]);
  const T = 1.6; // enter/exit duration
  const countAt = (t) => { let n = 0; for (const [k, c] of sc) if (t >= k) n = c; return n; };
  const smoothCount = (t) => { let n = sc[0] && sc[0][0] <= 0 ? sc[0][1] : 0, prev = n; for (const [k, c] of sc) { if (k <= 0) { prev = c; continue; } n += (c - prev) * sstep((t - k) / T); prev = c; } return n; };
  // last time person i entered / left at or before t
  function span(i, t) {
    let enter = -Infinity, exit = -Infinity, prev = 0;
    for (const [k, c] of sc) { if (k > t) break; if (prev <= i && c > i) enter = k; if (prev > i && c <= i) exit = k; prev = c; }
    return { enter, exit, on: countAt(t) > i };
  }
  const maxN = Math.max(...sc.map(s => s[1]), 0);
  /** people(t, W, H) → array of { id, x, y, r, presence, hands:[{x,y,down,pinch}] } */
  return function people(t, W, H) {
    if (period > 0) t = ((t % period) + period) % period;
    const u = Math.min(W, H), ns = smoothCount(t), out = [];
    for (let i = 0; i < maxN; i++) {
      const sp = span(i, t);
      let p; // 0 = off-stage, 1 = at home
      if (sp.on) p = ease((t - sp.enter) / T);
      else { if (sp.exit === -Infinity || t - sp.exit > T) continue; p = 1 - ease((t - sp.exit) / T); if (sp.enter > sp.exit) continue; }
      if (p <= 0.001) continue;
      const ph = hash(i, seed) * 6.283, ph2 = hash(i + 9, seed) * 6.283;
      const gap = Math.min(0.27, 0.8 / Math.max(1, ns));
      let hx = 0.5 + (i - (Math.max(ns, i + 1) - 1) / 2) * gap;
      hx += 0.03 * Math.sin(t * 0.37 + ph) + 0.018 * Math.sin(t * 0.71 + ph2);
      const side = hx < 0.5 || (hx === 0.5 && i % 2 === 0) ? -1 : 1;
      const off = side < 0 ? -0.15 : 1.15;
      const nx = off + (hx - off) * p;
      let ny = floor ? 0.5 + 0.22 * Math.sin(t * 0.21 + ph) : 0.6 + 0.012 * Math.sin(t * 0.9 + ph);
      const x = nx * W, y = ny * H, r = 0.11 * u;
      // gestures: alternating raises/waves and wide reaches
      const g1 = sstep(Math.sin(t * 0.85 + ph) * 1.6 - 0.2), g2 = sstep(Math.sin(t * 0.63 + ph2 + 2) * 1.6 - 0.3);
      const reach = sstep(Math.sin(t * 0.41 + ph * 1.3) * 1.4);
      const wave = Math.sin(t * 6.5 + ph) * 0.045;
      const hand = (s, raise, w) => ({
        x: x + u * s * (0.13 + 0.12 * reach - 0.03 * raise) + u * w * raise,
        y: y + u * (0.1 - 0.34 * raise - 0.05 * reach + 0.015 * Math.sin(t * 1.3 + ph + s)),
        down: raise > 0.5, pinch: raise,
      });
      out.push({ id: 's' + i, x, y, r, presence: p, hands: [hand(-1, g1, 0), hand(1, g2, wave)] });
    }
    return out;
  };
}

// simple nearest-neighbour tracker giving detections stable ids + smoothing
function makeTracker(prefix, maxDist) {
  let tracks = [], next = 1;
  return function (dets, smooth) {
    const used = new Set(), out = [];
    for (const d of dets) {
      let best = null, bd = maxDist();
      for (const tr of tracks) { if (used.has(tr)) continue; const dd = Math.hypot(tr.x - d.x, tr.y - d.y); if (dd < bd) { bd = dd; best = tr; } }
      if (best) {
        used.add(best);
        const nx = best.x + (d.x - best.x) * smooth, ny = best.y + (d.y - best.y) * smooth;
        Object.assign(best, d, { vx: (nx - best.x) * 30, vy: (ny - best.y) * 30, x: nx, y: ny, miss: 0 }); out.push(best);
      } else { const tr = { ...d, id: prefix + (next++), vx: 0, vy: 0, miss: 0, born: performance.now() }; used.add(tr); out.push(tr); }
    }
    for (const tr of tracks) if (!used.has(tr) && ++tr.miss < 6) out.push(tr); // keep briefly through dropouts
    tracks = out;
    return out.filter(t => t.miss === 0 || t.miss < 6);
  };
}

/**
 * createInput({ stage, sources:['pointer','hands','pose','segment','mic','phone'], mode:'auto'|'camera'|'pointer'|'demo',
 *               demo:{ script, period, seed }, settings })
 */
export function createInput(opts = {}) {
  const stage = opts.stage;
  const want = new Set(opts.sources || ['pointer']);
  const S = Object.assign({ mirror: true, sensitivity: 0.5, roi: [0, 0, 1, 1], camera: '', demoIdle: 0, micGain: 1, phone: false, phoneUrl: '' }, opts.settings || {});
  const ev = {};
  const emit = (k, v) => (ev[k] || []).forEach(f => f(v));
  const input = {
    people: [], points: [], present: false, activity: 0, source: 'pointer', mode: opts.mode || 'auto',
    keys: new Set(), mic: { level: 0, bands: new Float32Array(16), beat: false, on: false },
    status: { camera: 'off', models: {} }, cameras: [], video: null, mask: null, settings: S,
    on(k, f) { (ev[k] = ev[k] || []).push(f); return f; },
  };
  const camWanted = () => ['hands', 'pose', 'segment'].some(k => want.has(k));

  // ---------------- synthetic ----------------
  const demoOpts = opts.demo || {};
  let synth = createSynthetic({ seed: demoOpts.seed || 1, script: demoOpts.script, period: demoOpts.period || 0, floor: stage.floor });
  input.setScript = (script, period = 0) => { synth = createSynthetic({ seed: demoOpts.seed || 1, script, period, floor: stage.floor }); };
  input.synthetic = (t) => synth(t, stage.w, stage.h);
  const handKind = want.has('hands') ? 'hand' : want.has('pose') ? 'wrist' : 'touch';

  // ---------------- pointer ----------------
  const ptrs = new Map();
  const root = stage.root;
  const toOut = (e) => stage.toOutput(e.clientX, e.clientY);
  root.addEventListener('pointerdown', (e) => {
    const [x, y] = toOut(e);
    ptrs.set(e.pointerId, { id: 'p' + e.pointerId, x, y, vx: 0, vy: 0, down: true, kind: e.pointerType === 'mouse' ? 'mouse' : 'touch', t0: performance.now(), x0: x, y0: y, last: performance.now() });
    try { root.setPointerCapture(e.pointerId); } catch {}
  });
  root.addEventListener('pointermove', (e) => {
    const [x, y] = toOut(e); let p = ptrs.get(e.pointerId);
    if (!p) { if (e.pointerType !== 'mouse') return; p = { id: 'p' + e.pointerId, x, y, vx: 0, vy: 0, down: false, kind: 'mouse', x0: x, y0: y }; ptrs.set(e.pointerId, p); }
    p.x = x; p.y = y; p.last = performance.now(); p.down = e.buttons > 0 || e.pointerType !== 'mouse';
  });
  const up = (e) => {
    const p = ptrs.get(e.pointerId); if (!p) return;
    if (p.t0 && performance.now() - p.t0 < 350 && Math.hypot(p.x - p.x0, p.y - p.y0) < 24) emit('tap', { x: p.x, y: p.y, kind: p.kind });
    if (p.kind === 'mouse') { p.down = false; p.t0 = 0; } else ptrs.delete(e.pointerId);
  };
  root.addEventListener('pointerup', up); root.addEventListener('pointercancel', up);
  root.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') ptrs.delete(e.pointerId); });

  // ---------------- keyboard ----------------
  addEventListener('keydown', (e) => { if (e.target.closest?.('input,select,textarea')) return; input.keys.add(e.key); emit('key', e); });
  addEventListener('keyup', (e) => input.keys.delete(e.key));

  // ---------------- camera + MediaPipe (lazy) ----------------
  let vision = null, fileset = null, models = {}, stream = null, lastVT = -1, stallT = 0, retryTimer = 0, cam = { hands: [], people: [], ok: false };
  const handTrack = makeTracker('h', () => 0.18 * stage.w), poseTrack = makeTracker('b', () => 0.25 * stage.w);
  async function loadModels() {
    if (!vision) vision = await import(LIB + 'mediapipe/vision_bundle.mjs');
    if (!fileset) fileset = await vision.FilesetResolver.forVisionTasks(LIB + 'mediapipe/wasm');
    const make = async (key, Cls, o) => {
      if (models[key] || !want.has(key)) return;
      input.status.models[key] = 'loading';
      for (const delegate of ['GPU', 'CPU']) {
        try { models[key] = await Cls.createFromOptions(fileset, { baseOptions: { modelAssetPath: MODELS[key], delegate }, runningMode: 'VIDEO', ...o }); input.status.models[key] = 'ready'; return; }
        catch (err) { if (delegate === 'CPU') { input.status.models[key] = 'failed'; console.warn('[kit/input] model failed', key, err); } }
      }
    };
    const conf = 0.65 - 0.35 * S.sensitivity;
    await make('hands', vision.HandLandmarker, { numHands: 4, minHandDetectionConfidence: conf, minHandPresenceConfidence: conf, minTrackingConfidence: conf });
    await make('pose', vision.PoseLandmarker, { numPoses: 4, minPoseDetectionConfidence: conf, minPosePresenceConfidence: conf, minTrackingConfidence: conf });
    await make('segment', vision.ImageSegmenter, { outputConfidenceMasks: true, outputCategoryMask: false });
  }
  function setCam(s) { if (input.status.camera !== s) { input.status.camera = s; emit('camera', s); } }
  async function startCamera() {
    if (!camWanted() || input.mode === 'pointer' || input.mode === 'demo' || !navigator.mediaDevices?.getUserMedia) return;
    stopCamera(); setCam('starting');
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: { deviceId: S.camera ? { exact: S.camera } : undefined, width: { ideal: 1280 }, height: { ideal: 720 }, frameRate: { ideal: 30 } }, audio: false });
      const v = input.video || Object.assign(document.createElement('video'), { muted: true, playsInline: true, autoplay: true });
      v.srcObject = stream; input.video = v; await v.play().catch(() => {});
      stream.getVideoTracks().forEach(tr => tr.addEventListener('ended', () => lost('ended')));
      input.cameras = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput').map(d => ({ id: d.deviceId, label: d.label || 'Camera' }));
      emit('cameras', input.cameras);
      setCam('live'); stallT = 0;
      loadModels().catch(err => console.warn('[kit/input] mediapipe unavailable', err));
    } catch (err) {
      setCam(err && err.name === 'NotAllowedError' ? 'denied' : 'lost');
      console.warn('[kit/input] camera unavailable, falling back to pointer/attract:', err && err.name);
      scheduleRetry();
    }
  }
  function stopCamera() { stream?.getTracks().forEach(t => t.stop()); stream = null; cam = { hands: [], people: [], ok: false }; }
  function lost(why) { console.warn('[kit/input] camera lost:', why); stopCamera(); setCam('lost'); scheduleRetry(); }
  function scheduleRetry() { clearTimeout(retryTimer); if (input.status.camera !== 'denied') retryTimer = setTimeout(startCamera, 4000); }
  navigator.mediaDevices?.addEventListener?.('devicechange', () => { if (input.status.camera !== 'live') startCamera(); });
  input.restartCamera = startCamera;

  // camera-normalised (u,v) → output px with ROI + mirror
  const camToOut = (u, v) => {
    const [rx, ry, rw, rh] = S.roi; let x = (u - rx) / rw, y = (v - ry) / rh;
    if (S.mirror) x = 1 - x; return [x * stage.w, y * stage.h];
  };
  let maskCanvas = null, maskCtx = null, maskImg = null;
  function detect() {
    const v = input.video;
    if (!stream || !v || v.readyState < 2) return;
    if (v.currentTime === lastVT) { if ((stallT += 1 / 60) > 3) lost('stalled'); return; }
    lastVT = v.currentTime; stallT = 0;
    const now = performance.now(), smooth = 0.35 + 0.45 * S.sensitivity;
    try {
      if (models.hands) {
        const r = models.hands.detectForVideo(v, now);
        const dets = (r.landmarks || []).map((lm, i) => {
          const pts = lm.map(p => camToOut(p.x, p.y));
          const palm = [0, 5, 9, 13, 17].reduce((a, k) => [a[0] + pts[k][0] / 5, a[1] + pts[k][1] / 5], [0, 0]);
          const span = Math.hypot(pts[5][0] - pts[17][0], pts[5][1] - pts[17][1]) || 1;
          const pinch = clamp(1 - (Math.hypot(pts[4][0] - pts[8][0], pts[4][1] - pts[8][1]) / span - 0.25) / 0.6);
          return { x: palm[0], y: palm[1], tip: { x: pts[8][0], y: pts[8][1] }, pinch, down: pinch > 0.7, landmarks: pts, handedness: r.handedness?.[i]?.[0]?.categoryName };
        });
        cam.hands = handTrack(dets, smooth);
      }
      if (models.pose) {
        const r = models.pose.detectForVideo(v, now);
        const dets = (r.landmarks || []).map(lm => {
          const P = (k) => camToOut(lm[k].x, lm[k].y), vis = (k) => lm[k].visibility ?? 1;
          const ls = P(11), rs = P(12), lh = P(23), rh = P(24);
          const cx = (ls[0] + rs[0] + lh[0] + rh[0]) / 4, cy = (ls[1] + rs[1] + lh[1] + rh[1]) / 4;
          const r0 = Math.hypot(ls[0] - rs[0], ls[1] - rs[1]) * 0.9 + 0.04 * Math.min(stage.w, stage.h);
          const wr = [15, 16].filter(k => vis(k) > 0.4).map(k => { const [x, y] = P(k); return { x, y, down: y < cy - r0 * 0.6 }; });
          return { x: cx, y: cy, r: r0, wrists: wr, landmarks: lm.map(p => camToOut(p.x, p.y)) };
        });
        cam.people = poseTrack(dets, smooth);
      }
      if (models.segment) {
        models.segment.segmentForVideo(v, now, (res) => {
          const m = res.confidenceMasks?.[0]; if (!m) return;
          const w = m.width, h = m.height, data = m.getAsFloat32Array();
          if (!maskCanvas || maskCanvas.width !== w) { maskCanvas = Object.assign(document.createElement('canvas'), { width: w, height: h }); maskCtx = maskCanvas.getContext('2d'); maskImg = maskCtx.createImageData(w, h); }
          const d = maskImg.data; for (let i = 0; i < data.length; i++) { d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = 255; d[i * 4 + 3] = data[i] * 255; }
          maskCtx.putImageData(maskImg, 0, 0); input.mask = maskCanvas; input.maskMirror = true;
        });
      }
      cam.ok = true;
    } catch (err) { console.warn('[kit/input] detect error', err); }
  }

  // synthetic silhouettes for segmentation pieces in demo/capture
  function synthMask(people) {
    const w = 320, h = Math.round(320 * stage.h / stage.w);
    if (!maskCanvas || maskCanvas.width !== w || maskCanvas.height !== h) { maskCanvas = Object.assign(document.createElement('canvas'), { width: w, height: h }); maskCtx = maskCanvas.getContext('2d'); }
    const c = maskCtx, k = w / stage.w; c.clearRect(0, 0, w, h); c.fillStyle = '#fff'; c.lineCap = 'round';
    for (const p of people) {
      const r = p.r * k; c.globalAlpha = p.presence;
      c.beginPath(); c.arc(p.x * k, (p.y - p.r * 1.55) * k, r * 0.42, 0, 7); c.fill();
      c.lineWidth = r * 1.05; c.beginPath(); c.moveTo(p.x * k, (p.y - p.r * 0.8) * k); c.lineTo(p.x * k, (p.y + p.r * 2.5) * k); c.stroke();
      c.lineWidth = r * 0.32; for (const hd of p.hands) { c.beginPath(); c.moveTo((p.x + Math.sign(hd.x - p.x) * r * 0.35 / k) * k, (p.y - p.r * 0.6) * k); c.lineTo(hd.x * k, hd.y * k); c.stroke(); }
    }
    c.globalAlpha = 1; input.mask = maskCanvas; input.maskMirror = false;
  }

  /** draw the camera image mapped to output px (ROI + mirror applied). */
  input.drawVideo = (ctx, alpha = 1) => {
    const v = input.video; if (!v || v.readyState < 2) return false;
    const [rx, ry, rw, rh] = S.roi, vw = v.videoWidth, vh = v.videoHeight;
    ctx.save(); ctx.globalAlpha = alpha;
    if (S.mirror) { ctx.translate(stage.w, 0); ctx.scale(-1, 1); }
    ctx.drawImage(v, rx * vw, ry * vh, rw * vw, rh * vh, 0, 0, stage.w, stage.h); ctx.restore(); return true;
  };
  /** draw the person mask (white, alpha = confidence) mapped to output px. */
  input.drawMask = (ctx) => {
    const m = input.mask; if (!m) return false;
    ctx.save();
    if (input.maskMirror) { const [rx, ry, rw, rh] = S.roi; if (S.mirror) { ctx.translate(stage.w, 0); ctx.scale(-1, 1); } ctx.drawImage(m, rx * m.width, ry * m.height, rw * m.width, rh * m.height, 0, 0, stage.w, stage.h); }
    else ctx.drawImage(m, 0, 0, stage.w, stage.h);
    ctx.restore(); return true;
  };

  // ---------------- microphone (lazy) ----------------
  let an = null, fbuf = null, tbuf = null, avg = 0, beatCool = 0;
  input.enableMic = async () => {
    if (an || input.mode === 'demo') { input.mic.on = true; return; }
    try {
      const s = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } });
      const ac = new (window.AudioContext || window.webkitAudioContext)();
      const resume = () => ac.resume(); addEventListener('pointerdown', resume, { once: true }); addEventListener('keydown', resume, { once: true });
      an = ac.createAnalyser(); an.fftSize = 1024; an.smoothingTimeConstant = 0.6; ac.createMediaStreamSource(s).connect(an);
      fbuf = new Float32Array(an.frequencyBinCount); tbuf = new Float32Array(an.fftSize); input.mic.on = true; input.mic.sampleRate = ac.sampleRate;
    } catch (err) { console.warn('[kit/input] microphone unavailable', err && err.name); input.mic.on = false; }
  };
  function micUpdate(dt, t, synthetic) {
    const m = input.mic;
    if (synthetic) {
      const beat = Math.exp(-((t * 2) % 1) * 7), sw = 0.5 + 0.5 * Math.sin(t * 0.7);
      m.level = clamp(0.15 + 0.45 * beat * sw + 0.05 * Math.sin(t * 13));
      for (let i = 0; i < 16; i++) m.bands[i] = clamp((i < 3 ? beat : 0.3 * sw) * (1 - i / 20) + 0.08 * Math.sin(t * (3 + i) + i));
      m.beat = ((t * 2) % 1) < dt * 2; return;
    }
    if (!an) return;
    an.getFloatTimeDomainData(tbuf); let sum = 0; for (const v of tbuf) sum += v * v;
    const lvl = clamp(Math.sqrt(sum / tbuf.length) * 4 * S.micGain);
    m.level += (lvl - m.level) * (lvl > m.level ? 0.5 : 0.12);
    an.getFloatFrequencyData(fbuf);
    const N = fbuf.length;
    for (let i = 0; i < 16; i++) {
      const a = Math.floor(Math.pow(N, i / 16)), b = Math.max(a + 1, Math.floor(Math.pow(N, (i + 1) / 16)));
      let s = 0; for (let k = a; k < b; k++) s += fbuf[k]; s /= (b - a);
      m.bands[i] = clamp((s + 90) / 70 * S.micGain);
    }
    avg += (m.level - avg) * 0.02; beatCool -= dt;
    m.beat = beatCool <= 0 && m.level > avg * 1.5 + 0.04; if (m.beat) beatCool = 0.18;
  }

  // ---------------- phone controllers (optional relay) ----------------
  const phones = new Map(); let ws = null, wsDelay = 1000;
  function connectPhone() {
    if (!S.phone || input.mode === 'demo' || ws) return;
    const url = S.phoneUrl || `ws://${location.hostname || 'localhost'}:8787/ws`;
    try { ws = new WebSocket(url); } catch { return; }
    ws.onopen = () => { wsDelay = 1000; ws.send(JSON.stringify({ t: 'hello', role: 'screen' })); input.status.phone = 'connected'; };
    ws.onmessage = (e) => {
      let m; try { m = JSON.parse(e.data); } catch { return; }
      if (m.t === 'p') { // pointer from a phone: x,y normalised 0..1
        const prev = phones.get(m.id); phones.set(m.id, { id: 'ph' + m.id, x: clamp(m.x) * stage.w, y: clamp(m.y) * stage.h, down: !!m.down, kind: 'phone', last: performance.now(), lastDown: m.down ? performance.now() : prev?.lastDown || 0, color: m.color });
      } else if (m.t === 'bye') phones.delete(m.id);
      emit('phone', m);
    };
    ws.onclose = () => { ws = null; input.status.phone = 'offline'; if (S.phone) setTimeout(connectPhone, wsDelay = Math.min(wsDelay * 2, 15000)); };
  }
  input.sendPhone = (msg) => ws && ws.readyState === 1 && ws.send(JSON.stringify(msg));

  // ---------------- settings ----------------
  input.set = (k, v) => {
    S[k] = v;
    if (k === 'camera') startCamera();
    if (k === 'phone') { if (v) connectPhone(); else { ws?.close(); ws = null; phones.clear(); } }
  };
  input.setMode = (m) => {
    input.mode = m;
    if (m === 'demo' || m === 'pointer') { stopCamera(); setCam('off'); } else if (input.status.camera !== 'live') startCamera();
    if (m === 'demo') { ws?.close(); }
  };
  input.enable = (src) => { want.add(src); if (src === 'mic') return input.enableMic(); if (src === 'phone') { S.phone = true; connectPhone(); } else startCamera(); };
  input.start = () => { if (input.mode !== 'demo') { startCamera(); connectPhone(); if (want.has('mic')) input.enableMic(); } };

  // ---------------- merge (called every simulation step) ----------------
  let known = new Map(), lastReal = -1e9, demoT0 = 0;
  input.update = (dt, t) => {
    const now = performance.now();
    const people = [], points = [];
    // camera
    if (stream && input.mode !== 'pointer' && input.mode !== 'demo') detect();
    const camLive = input.status.camera === 'live' && cam.ok;
    if (camLive) {
      for (const b of cam.people) {
        const hands = b.wrists.map((w, i) => ({ id: b.id + 'w' + i, x: w.x, y: w.y, vx: 0, vy: 0, down: w.down, kind: 'wrist', personId: b.id }));
        people.push({ id: b.id, x: b.x, y: b.y, r: b.r, hands, kind: 'body', presence: 1, landmarks: b.landmarks });
        points.push(...hands);
      }
      for (const h of cam.hands) {
        const pt = { id: h.id, x: h.x, y: h.y, vx: h.vx, vy: h.vy, down: h.down, pinch: h.pinch, tip: h.tip, landmarks: h.landmarks, kind: 'hand' };
        points.push(pt);
        if (!cam.people.length) { // no pose model: pair hands into people
          const mate = people.find(p => p.kind === 'hands' && p.hands.length < 2 && Math.hypot(p.x - h.x, p.y - h.y) < 0.3 * stage.w);
          if (mate) { mate.hands.push(pt); mate.x = (mate.x + h.x) / 2; pt.personId = mate.id; }
          else { people.push({ id: 'ph' + h.id, x: h.x, y: h.y, r: 0.12 * Math.min(stage.w, stage.h), hands: [pt], kind: 'hands', presence: 1 }); pt.personId = 'ph' + h.id; }
        }
      }
    }
    // pointers
    if (input.mode !== 'camera') {
      for (const p of ptrs.values()) {
        if (p.kind === 'mouse' && now - p.last > 2500) continue;
        p.vx = (p.x - (p.px ?? p.x)) / Math.max(dt, 1e-3); p.vy = (p.y - (p.py ?? p.y)) / Math.max(dt, 1e-3); p.px = p.x; p.py = p.y;
        const pt = { id: p.id, x: p.x, y: p.y, vx: p.vx, vy: p.vy, down: p.down, kind: p.kind, personId: p.id };
        points.push(pt); people.push({ id: p.id, x: p.x, y: p.y, r: 0.09 * Math.min(stage.w, stage.h), hands: [pt], kind: p.kind, presence: 1 });
      }
    }
    // phones
    for (const p of phones.values()) {
      if (now - p.last > 8000) { phones.delete(p.id.slice(2)); continue; }
      if (!p.down && now - p.lastDown > 3000) continue; // connected but idle phones are not 'present'
      const pt = { ...p, vx: 0, vy: 0, personId: p.id }; points.push(pt);
      people.push({ id: p.id, x: p.x, y: p.y, r: 0.09 * Math.min(stage.w, stage.h), hands: [pt], kind: 'phone', presence: 1 });
    }
    const real = people.length > 0;
    if (real) lastReal = t;
    // synthetic: demo mode, or auto-demo after demoIdle seconds without real input
    let synthOn = input.mode === 'demo';
    if (!synthOn && S.demoIdle > 0 && input.mode === 'auto' && !real && t - lastReal > S.demoIdle) { if (!demoT0) demoT0 = t; synthOn = true; } else if (real) demoT0 = 0;
    if (synthOn) {
      const st = input.mode === 'demo' ? t : t - demoT0;
      for (const sp of synth(st, stage.w, stage.h)) {
        const hands = sp.hands.map((h, i) => ({ id: sp.id + 'h' + i, x: h.x, y: h.y, vx: 0, vy: 0, down: h.down, pinch: h.pinch, kind: handKind, personId: sp.id, synthetic: true }));
        for (const h of hands) { const pr = known.get(h.id); if (pr) { h.vx = (h.x - pr.x) / Math.max(dt, 1e-3); h.vy = (h.y - pr.y) / Math.max(dt, 1e-3); } }
        const person = { id: sp.id, x: sp.x, y: sp.y, r: sp.r, hands, kind: handKind === 'touch' ? 'touch' : 'body', presence: sp.presence, synthetic: true };
        people.push(person);
        if (handKind === 'touch') points.push({ ...hands[1], down: true, kind: 'touch' }); else points.push(...hands);
      }
      if (want.has('segment')) synthMask(people.filter(p => p.synthetic));
    }
    micUpdate(dt, t, synthOn || input.mode === 'demo');
    input.source = synthOn && !real ? 'demo' : camLive && (cam.people.length || cam.hands.length) ? 'camera' : phones.size ? 'phone' : 'pointer';
    // enter / leave + age
    const next = new Map();
    for (const p of people) { const k = known.get(p.id); p.age = k ? k.age + dt : 0; next.set(p.id, p); if (!k) emit('enter', p); }
    for (const pt of points) { const k = known.get(pt.id); pt.age = k ? k.age + dt : 0; next.set(pt.id, pt); }
    for (const [id, p] of known) if (!next.has(id) && p.hands) emit('leave', p);
    known = next;
    input.people = people; input.points = points; input.present = people.length > 0;
    input.activity += ((input.present ? 1 : 0) - input.activity) * Math.min(1, dt * (input.present ? 3 : 0.8));
  };
  input.reset = () => { known = new Map(); lastReal = -1e9; demoT0 = 0; input.activity = 0; input.people = []; input.points = []; };
  return input;
}
