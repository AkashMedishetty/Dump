// sim.js — software twin of the physical cube for rehearsals and pitches.
// Runs cube-core.js (the same brain + LED patterns as the firmware), draws every LED pixel, and talks to the
// show screen over BroadcastChannel (same browser) or the show bridge (?bridge=ws://host:8790/ws).
import { createCube, V, EDGES, EP, RING, FP, PAD_LAYOUT } from './cube-core.js';

const q = new URLSearchParams(location.search);
const PADS = +(q.get('pads') || 4);
const cube = createCube({ pads: PADS, holdS: +(q.get('hold') || 1), countFrom: +(q.get('count') || 3), countStep: +(q.get('step') || 1) });
const layout = PAD_LAYOUT(PADS);
const cv = document.getElementById('c'), g = cv.getContext('2d'), hud = document.getElementById('hud');
let W = 0, H = 0, DPR = 1, yaw = 0.62, hostOn = true, latched = new Set(), pointerPads = new Map(), keysDown = new Set(), contactFlash = 0;

// ---------- links ----------
const bc = new BroadcastChannel('touch-cube');
const announce = () => { bc.postMessage({ t: 'hello', role: 'cube-sim', pads: PADS }); for (let i = 0; i < PADS; i++) if (cube.down[i]) bc.postMessage({ t: 'pad', i, down: true }); };
bc.onmessage = (e) => { const m = e.data || {}; if (!hostOn) return; if (m.t === 'state') cube.host(m.s, m.n); else if (m.t === 'screen') announce(); };
announce();
addEventListener('beforeunload', () => bc.postMessage({ t: 'bye' }));
let ws = null;
if (q.get('bridge')) { const open = () => { ws = new WebSocket(q.get('bridge')); ws.onopen = () => ws.send(JSON.stringify({ t: 'hello', role: 'cube-sim', pads: PADS })); ws.onmessage = (e) => { const m = JSON.parse(e.data); if (hostOn && m.t === 'state') cube.host(m.s, m.n); }; ws.onclose = () => setTimeout(open, 3000); }; open(); }

// ---------- input ----------
const sync = () => { for (let i = 0; i < PADS; i++) cube.setPad(i, latched.has(i) || keysDown.has(i) || [...pointerPads.values()].includes(i)); };
let drag = null;
cv.addEventListener('pointerdown', (e) => {
  const i = hitPad(e.clientX, e.clientY);
  if (i >= 0) { if (e.shiftKey) { latched.has(i) ? latched.delete(i) : latched.add(i); } else pointerPads.set(e.pointerId, i); sync(); }
  else drag = { x: e.clientX, yaw };
  cv.setPointerCapture(e.pointerId);
});
cv.addEventListener('pointermove', (e) => { if (drag) yaw = drag.yaw + (e.clientX - drag.x) * 0.006; });
const up = (e) => { pointerPads.delete(e.pointerId); drag = null; sync(); };
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
addEventListener('keydown', (e) => { const i = +e.key - 1; if (i >= 0 && i < PADS && !e.repeat) { keysDown.add(i); sync(); } });
addEventListener('keyup', (e) => { const i = +e.key - 1; if (i >= 0) { keysDown.delete(i); sync(); } });
const btn = (id, fn) => document.getElementById(id).addEventListener('click', (e) => { fn(e.currentTarget); });
btn('all', (b) => { const on = latched.size < PADS; latched = on ? new Set([...Array(PADS).keys()]) : new Set(); b.classList.toggle('on', on); sync(); });
btn('host', (b) => { hostOn = !hostOn; b.classList.toggle('on', hostOn); });
btn('arm', (b) => { cube.armKey = !cube.armKey; b.classList.toggle('on', cube.armKey); });
btn('release', () => { latched.clear(); keysDown.clear(); pointerPads.clear(); document.getElementById('all').classList.remove('on'); sync(); });

// ---------- projection ----------
const cam = { pitch: 0.5, D: 6.4, ty: 0.55 };
function P(x, y, z) {
  const c = Math.cos(yaw), s = Math.sin(yaw), wx = x * c + z * s, wz = -x * s + z * c;
  const cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch), qy = y - cam.ty;
  const yc = qy * cp - wz * sp, zc = qy * sp + wz * cp, d = cam.D - zc, f = Math.min(W, H * 1.6) * 0.95;
  return [W * 0.42 + f * wx / d, H * 0.56 - f * yc / d, d, f / d];
}
const topPt = (x, d) => [x, 1, 0.5 - d];
function hitPad(cx, cy) { for (let i = 0; i < PADS; i++) { const L = layout[i], p = P(...topPt(L.x, L.d)); if (Math.hypot(cx - p[0], cy - p[1]) < L.r * p[3] * 1.25) return i; } return -1; }

// floor run: from the cube's +x face to the LED wall base, then the wall itself
const RUN0 = [0.62, 0, 0], RUN1 = [3.4, 0, 0];
const WALL = [[3.4, 0.15, -1.7], [3.4, 0.15, 1.7], [3.4, 2.1, 1.7], [3.4, 2.1, -1.7]];

// ---------- draw ----------
function resize() { DPR = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight; cv.width = W * DPR; cv.height = H * DPR; }
addEventListener('resize', resize); resize();
const rgb = (buf, i, a = 1) => { const r = buf[i * 3], gg = buf[i * 3 + 1], b = buf[i * 3 + 2]; const m = Math.max(r, gg, b); if (m < 6) return `rgba(244,241,235,${0.07 * a})`; return `rgba(${r | 0},${gg | 0},${b | 0},${a})`; };
const faceDefs = { bottom: [0, 1, 2, 3], top: [4, 5, 6, 7], front: [3, 2, 6, 7], back: [1, 0, 4, 5], right: [2, 1, 5, 6], left: [0, 3, 7, 4] };
function draw() {
  g.setTransform(DPR, 0, 0, DPR, 0, 0);
  g.fillStyle = '#07060A'; g.fillRect(0, 0, W, H);
  // floor grid (sparse) for orientation
  g.fillStyle = 'rgba(244,241,235,0.10)';
  for (let x = -3; x <= 4.5; x += 0.25) for (let z = -3; z <= 3; z += 0.25) { const p = P(x, 0, z); g.fillRect(p[0] - 1, p[1] - 1, 2, 2); }
  // LED wall (shows the state the screen is in)
  const w = WALL.map(p => P(...p));
  g.beginPath(); w.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath();
  g.fillStyle = '#0E0D12'; g.fill(); g.strokeStyle = 'rgba(244,241,235,0.35)'; g.lineWidth = 1.2; g.stroke();
  const wc = P(3.4, 1.12, 0);
  g.fillStyle = 'rgba(244,241,235,0.55)'; g.font = '500 12px DM Sans'; g.textAlign = 'center';
  g.fillText('LED WALL', wc[0], wc[1] - 10); g.font = '600 20px DM Sans'; g.fillStyle = '#F4F1EB';
  g.fillText(cube.state === 'COUNT' ? String(cube.n) : cube.state === 'REVEAL' || cube.state === 'GO' ? 'Reveal' : '', wc[0], wc[1] + 18);
  // floor run pixels
  for (let i = 0; i < FP; i += 2) { const f = i / (FP - 1), p = P(RUN0[0] + (RUN1[0] - RUN0[0]) * f, 0.01, 0); const s = Math.max(1.5, p[3] * 0.022); g.fillStyle = rgb(cube.floor, i); g.fillRect(p[0] - s / 2, p[1] - s / 2, s, s); }
  // cube: hidden-edge pixels, then frosted faces, then visible pixels
  const proj = V.map(v => P(...v));
  const camPos = (() => { const c = Math.cos(yaw), s = Math.sin(yaw); const y = cam.ty + cam.D * Math.sin(cam.pitch), zw = cam.D * Math.cos(cam.pitch); return [-zw * s, y, zw * c]; })();
  const facing = {};
  for (const [n, idx] of Object.entries(faceDefs)) { const c = [0, 1, 2].map(k => idx.reduce((m, i) => m + V[i][k], 0) / 4); const nn = [c[0], c[1] - 0.5, c[2]]; facing[n] = nn[0] * (camPos[0] - c[0]) + nn[1] * (camPos[1] - c[1]) + nn[2] * (camPos[2] - c[2]) > 0; }
  const edgeFaces = (a, b) => Object.entries(faceDefs).filter(([, idx]) => idx.includes(a) && idx.includes(b)).map(([n]) => n);
  const drawEdge = (e, alpha) => { const [a, b] = EDGES[e]; for (let p = 0; p < EP; p++) { const f = (p + 0.5) / EP, A = V[a], B = V[b]; const pt = P(A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f, A[2] + (B[2] - A[2]) * f); const s = Math.max(2, pt[3] * 0.03); g.fillStyle = rgb(cube.edge, e * EP + p, alpha); g.fillRect(pt[0] - s / 2, pt[1] - s / 2, s, s); } };
  const vis = EDGES.map(([a, b]) => edgeFaces(a, b).some(n => facing[n]));
  EDGES.forEach((_, e) => { if (!vis[e]) drawEdge(e, 0.35); });
  for (const [n, idx] of Object.entries(faceDefs)) { if (!facing[n]) continue; g.beginPath(); idx.forEach((i, k) => k ? g.lineTo(proj[i][0], proj[i][1]) : g.moveTo(proj[i][0], proj[i][1])); g.closePath(); g.fillStyle = n === 'top' ? 'rgba(30,28,36,0.86)' : 'rgba(20,19,25,0.86)'; g.fill(); }
  EDGES.forEach((_, e) => { if (vis[e]) drawEdge(e, 1); });
  // pads: printed palm target + LED ring
  for (let i = 0; i < PADS; i++) {
    const L = layout[i];
    g.beginPath(); for (let k = 0; k <= 32; k++) { const a = k / 32 * Math.PI * 2, p = P(...topPt(L.x + Math.cos(a) * L.r * 0.7, L.d + Math.sin(a) * L.r * 0.7)); k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); }
    g.fillStyle = cube.down[i] ? 'rgba(244,241,235,0.9)' : 'rgba(244,241,235,0.08)'; g.fill();
    for (let p = 0; p < RING; p++) { const a = p / RING * Math.PI * 2, pt = P(...topPt(L.x + Math.cos(a) * L.r, L.d + Math.sin(a) * L.r)); const s = Math.max(2, pt[3] * 0.022); g.fillStyle = rgb(cube.ring, i * RING + p); g.fillRect(pt[0] - s / 2, pt[1] - s / 2, s, s); }
    const c = P(...topPt(L.x, L.d)); g.fillStyle = cube.down[i] ? '#07060A' : 'rgba(244,241,235,0.6)'; g.font = '600 12px DM Sans'; g.textAlign = 'center'; g.fillText(String(i + 1), c[0], c[1] + 4);
  }
  // HUD
  const host = !hostOn ? '<span class="warn">unplugged</span>' : cube.standalone ? '<span class="warn">silent → standalone</span>' : 'connected';
  hud.innerHTML = `<b>Cube simulator</b><i>State</i>${cube.state}${cube.state === 'COUNT' || cube.state === 'ENGAGE' ? ' ' + cube.n : ''}<br><i>Host</i>${host}<br><i>Palms</i>${cube.down.slice(0, PADS).filter(Boolean).length} of ${PADS}<br><i>Arm key</i>${cube.armKey ? 'on' : 'off'}<br><i>GO contact</i>${contactFlash > 0 ? '<span class="go">CLOSED</span>' : 'open'}`;
}

let last = performance.now();
function loop(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  cube.update(dt);
  for (const m of cube.drain()) {
    if (m[0] === 'PAD') { bc.postMessage({ t: 'pad', i: m[1], down: !!m[2] }); if (ws?.readyState === 1) ws.send(JSON.stringify({ t: 'pad', i: m[1], down: !!m[2] })); }
  }
  contactFlash = cube.contact;
  draw();
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
