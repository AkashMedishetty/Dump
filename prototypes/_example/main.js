// Gather — reference piece for the production kit (_kit). 2D canvas, PhE theme by default.
// Attract: a slow constellation of drifting dots. Engage: each person gathers dots into a pill around them,
// each hand holds a small circle of dots. Payoff: with 2+ people the dots assemble into the theme's mark.
import { createPiece, clamp, lerp, ease } from '../_kit/index.js';

const N_MAX = 2800;      // particle budget at quality 1
const SLOTS = 8;         // max simultaneous people
const BG_Z = 0.2;        // dots with z below this stay in the background (never captured)

// particle state (typed arrays: fast + no GC)
const X = new Float32Array(N_MAX), Y = new Float32Array(N_MAX), VX = new Float32Array(N_MAX), VY = new Float32Array(N_MAX);
const Z = new Float32Array(N_MAX), S1 = new Float32Array(N_MAX), S2 = new Float32Array(N_MAX), ACC = new Uint8Array(N_MAX);
const OWN = new Int16Array(N_MAX).fill(-1);            // -1 free, else slot*3 + part (0 pill, 1/2 hands)
const LI = new Int32Array(N_MAX).fill(-1);             // index into logo points
let logo = [], logoCount = 0, nActive = N_MAX, claimCursor = 0;
let slots = [], spriteInk = null, spriteAccent = null, bgCanvas = null;
const gridHead = new Int32Array(64 * 64), gridNext = new Int32Array(N_MAX), linkIdx = new Int32Array(N_MAX);
let voices = {};

function seedParticles(ctx) {
  const { W, H } = ctx, r = ctx.rng;
  for (let i = 0; i < N_MAX; i++) {
    X[i] = r() * W; Y[i] = r() * H; VX[i] = VY[i] = 0;
    Z[i] = Math.pow(r(), 0.8); S1[i] = r(); S2[i] = r(); ACC[i] = r() < 0.09 ? 1 : 0; OWN[i] = -1;
  }
  slots = Array.from({ length: SLOTS }, () => null);
}

function makeSprite(color) {
  const s = 48, c = document.createElement('canvas'); c.width = c.height = s; const g = c.getContext('2d');
  const gr = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  gr.addColorStop(0, color); gr.addColorStop(0.62, color); gr.addColorStop(0.78, color.replace('rgb', 'rgba').replace(')', ',0.35)')); gr.addColorStop(1, color.replace('rgb', 'rgba').replace(')', ',0)'));
  g.fillStyle = gr; g.fillRect(0, 0, s, s); return c;
}
function rebuildLook(ctx) {
  const th = ctx.theme;
  spriteInk = makeSprite(`rgb(${th.rgb('ink').join(',')})`);
  spriteAccent = makeSprite(`rgb(${th.rgb('accent').join(',')})`);
  // background: base colour + two soft fields of the primary colour + vignette, pre-rendered once
  const { W, H, u } = ctx, s = 0.5;
  bgCanvas = bgCanvas || document.createElement('canvas'); bgCanvas.width = Math.ceil(W * s); bgCanvas.height = Math.ceil(H * s);
  const g = bgCanvas.getContext('2d'); g.scale(s, s);
  g.fillStyle = th.colors.bg; g.fillRect(0, 0, W, H);
  const glow = (x, y, r, col, a) => { const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, th.rgba(col, a)); gr.addColorStop(1, th.rgba(col, 0)); g.fillStyle = gr; g.fillRect(0, 0, W, H); };
  glow(W * 0.5, H * 0.46, u * 1.05, 'primary', 0.75);
  glow(W * 0.78, H * 0.92, u * 0.7, 'accent', 0.07);
  const vg = g.createRadialGradient(W / 2, H / 2, u * 0.45, W / 2, H / 2, Math.hypot(W, H) * 0.62);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.38)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
}

// the theme's mark as dot targets (works for the PhE mark and any client SVG)
function buildLogo(ctx) {
  let n = 0; for (let i = 0; i < nActive; i++) LI[i] = Z[i] >= BG_Z ? n++ : -1;
  logoCount = n;
  logo = ctx.theme.logo.points(n, { seed: 11 });
  if (!logo.length) { // theme without a logo: gather into one big pill instead
    logo = Array.from({ length: n }, (_, i) => { const a = (i / n) * Math.PI * 2, rr = 0.5 + 0.5 * Math.sqrt((i * 0.618) % 1); return { x: 0.5 + Math.cos(a) * 0.5 * rr, y: 0.2 + Math.sin(a) * 0.2 * rr, accent: false }; });
    ctx.theme.logo.aspect = ctx.theme.logo.aspect || 0.4;
  }
}

// a pill (capsule) perimeter point: centre, angle, half-length of the straight part, radius, param 0..1
function pill(cx, cy, ang, h, R, t) {
  const straight = 2 * h, arc = Math.PI * R, P = 2 * straight + 2 * arc;
  let d = ((t % 1) + 1) % 1 * P, lx, ly;
  if (d < straight) { lx = R; ly = -h + d; }
  else if ((d -= straight) < arc) { const a = d / R; lx = Math.cos(a) * R; ly = h + Math.sin(a) * R; }
  else if ((d -= arc) < straight) { lx = -R; ly = h - d; }
  else { d -= straight; const a = Math.PI + d / R; lx = Math.cos(a) * R; ly = -h + Math.sin(a) * R; }
  const c = Math.cos(ang), s = Math.sin(ang);
  return [cx + lx * c - ly * s, cy + lx * s + ly * c];
}

function syncSlots(ctx, dt) {
  const { input, u } = ctx, seen = new Set();
  for (const p of input.people) {
    let k = slots.findIndex(s => s && s.id === p.id);
    if (k < 0) {
      k = slots.findIndex(s => !s); if (k < 0) continue;
      slots[k] = { id: p.id, x: p.x, y: p.y, ang: 0, R: 0, h: 0, hands: [], str: 0, count: [0, 0, 0] };
      voices.pluck?.play(['G4', 'B4', 'D5', 'G5', 'B5', 'D6', 'G6', 'B6'][k], '8n', 0.6);
    }
    const s = slots[k]; seen.add(k);
    const R = clamp(p.r * 0.82, 0.05 * u, 0.12 * u);
    const hx = p.hands.length ? p.hands.reduce((a, h) => a + h.x, 0) / p.hands.length : p.x;
    const k1 = Math.min(1, dt * 6);
    s.x += (p.x - s.x) * k1; s.y += (p.y - s.y) * k1;
    s.ang += (clamp((hx - p.x) / u * 1.2, -0.35, 0.35) - s.ang) * Math.min(1, dt * 2);
    s.R = R; s.h = R * 1.45; s.str = p.presence ?? 1;
    s.hands = p.hands.slice(0, 2).map((h, i) => { const o = s.hands[i] || { x: h.x, y: h.y }; return { x: o.x + (h.x - o.x) * Math.min(1, dt * 10), y: o.y + (h.y - o.y) * Math.min(1, dt * 10) }; });
  }
  for (let k = 0; k < SLOTS; k++) if (slots[k] && !seen.has(k)) { // person left: exhale their dots
    for (let i = 0; i < nActive; i++) if (OWN[i] >= 0 && (OWN[i] / 3 | 0) === k) { OWN[i] = -1; const s = slots[k]; const dx = X[i] - s.x, dy = Y[i] - s.y, d = Math.hypot(dx, dy) || 1; VX[i] += dx / d * 0.12 * u; VY[i] += dy / d * 0.12 * u; }
    slots[k] = null;
  }
}

function claim(ctx) {
  const { u } = ctx, qs = nActive / N_MAX, quota = [Math.round(420 * qs), Math.round(60 * qs), Math.round(60 * qs)], Rc = 0.4 * u;
  const batch = Math.ceil(nActive / 6);
  for (let n = 0; n < batch; n++) {
    const i = claimCursor = (claimCursor + 1) % nActive;
    if (OWN[i] >= 0 || Z[i] < BG_Z) continue;
    let best = -1, bd = Rc * Rc;
    for (let k = 0; k < SLOTS; k++) {
      const s = slots[k]; if (!s || s.str < 0.3) continue;
      const parts = [[s.x, s.y], ...s.hands.map(h => [h.x, h.y])];
      for (let p = 0; p < parts.length; p++) {
        if (s.count[p] >= quota[p]) continue;
        const dx = X[i] - parts[p][0], dy = Y[i] - parts[p][1], d = dx * dx + dy * dy;
        if (d < bd) { bd = d; best = k * 3 + p; }
      }
    }
    if (best >= 0) { OWN[i] = best; slots[best / 3 | 0].count[best % 3]++; }
  }
}

createPiece({
  id: '_example',
  title: 'Gather',
  output: '1080p',
  renderer: '2d',
  inputs: ['pose', 'pointer'],
  mic: true,
  copy: { cta: 'Step in', ctaMore: 'Bring someone in', payoff: 'People + places = experiences' },
  states: { idle: 20, payoffHold: 0.6, payoffDur: 5.6, cooldown: 6, resetDur: 2.5 },
  capture: { dur: 16, poster: 11.4 },
  demo: { script: [[0, 0], [3.2, 1], [7.0, 2], [14.2, 0]] },
  params: {
    density: { label: 'Density', value: 1, min: 0.3, max: 1, step: 0.05 },
    drift: { label: 'Drift speed', value: 1, min: 0, max: 3 },
    links: { label: 'Constellation', value: true },
    accentShare: { label: 'Accent dots', value: 0.09, min: 0, max: 0.3 },
    micShimmer: { label: 'Mic shimmer', value: false },
  },
  // payoff when two or more people are properly in the space
  payoff: (k) => k.input.people.filter(p => (p.presence ?? 1) > 0.6).length >= 2,

  setup(k) {
    seedParticles(k); rebuildLook(k); buildLogo(k);
    k.theme.onChange(() => { rebuildLook(k); buildLogo(k); });
    k.panel.on('micShimmer', (on) => on && k.input.enable('mic'));
    if (k.params.micShimmer) k.input.enable('mic');
    k.panel.on('accentShare', (v) => { for (let i = 0; i < N_MAX; i++) ACC[i] = S2[i] < v ? 1 : 0; });
    voices.pluck = k.audio.voice('pluck', null, { reverb: 0.35 });
    voices.bell = k.audio.voice('bell', null, { reverb: 0.5 });
    voices.pad = k.audio.voice('pad', null, { reverb: 0.6 });
    // guest-facing type
    k.cta = k.ui.prompt(k.theme.copy.cta, { at: [0.5, 0.9] });
    k.tag = k.ui.caption(k.theme.copy.payoff, { at: [0.5, 0.75], size: 0.019 });
    k.mark = k.ui.logo({ width: 0.075, at: [0.955, 0.93] });
  },

  resize(w, h, k) { rebuildLook(k); buildLogo(k); },
  reset(k) { seedParticles(k); buildLogo(k); claimCursor = 0; },

  onState(s, prev, k) {
    if (s === 'payoff') {
      buildLogo(k);
      ['G4', 'B4', 'D5', 'G5'].forEach((n, i) => voices.bell?.play(n, '2n', 0.5, k.audio.Tone ? k.audio.Tone.now() + i * 0.16 : undefined));
      voices.pad?.play(['G3', 'D4', 'B4'], 4, 0.35);
    }
  },

  update(dt, t, k) {
    const { W, H, u, states, params, input } = k;
    // adaptive quality → active particle count (frozen at 1 in capture)
    const want = Math.floor(N_MAX * params.density * lerp(0.45, 1, k.quality));
    if (Math.abs(want - nActive) > N_MAX * 0.04) { for (let i = want; i < nActive; i++) if (OWN[i] >= 0) { const s = slots[OWN[i] / 3 | 0]; if (s) s.count[OWN[i] % 3]--; OWN[i] = -1; } nActive = want; buildLogo(k); }

    syncSlots(k, dt);
    if (states.state !== 'payoff') claim(k);

    const pay = states.state === 'payoff', tp = states.time, PD = states.cfg.payoffDur;
    const LW = W > H ? W * 0.5 : W * 0.8, LA = k.theme.logo.aspect || 0.4;
    const lx0 = W / 2 - LW / 2, ly0 = H * 0.45 - LW * LA / 2;
    const sp = (u / 1080) * 16 * params.drift, mic = input.mic.on ? input.mic.level : 0;
    const tw = t * 0.06;
    for (let i = 0; i < nActive; i++) {
      let x = X[i], y = Y[i], vx = VX[i], vy = VY[i], z = Z[i], ax, ay;
      // free drift: a slow, layered flow field (parallax by depth)
      const fx = Math.sin(y * 0.0021 + tw + z * 3.1) + 0.55 * Math.sin((x + y) * 0.0012 - tw * 0.8 + S1[i]);
      const fy = Math.cos(x * 0.0018 - tw * 1.1 + z * 2.3) + 0.55 * Math.cos((x - y) * 0.0011 + tw * 0.7);
      const s = sp * (0.35 + 0.65 * z) * (1 + mic * 2);
      ax = (fx * s - vx) * 1.4; ay = (fy * s - vy) * 1.4;
      const o = OWN[i];
      if (o >= 0) {
        const sl = slots[o / 3 | 0];
        if (sl) {
          let tx, ty;
          if (o % 3 === 0) {
            const th = (u / 1080) * 9;
            [tx, ty] = pill(sl.x, sl.y, sl.ang, sl.h * (1 + 0.03 * Math.sin(t * 1.3 + o)), sl.R, S1[i] + t * 0.012);
            const rad = (S2[i] - 0.5) * th * 1.5 + Math.sin(t * 2 + S1[i] * 40) * th * 0.25; // a little thickness, alive
            const cx = tx - sl.x, cy = ty - sl.y, cl = Math.hypot(cx, cy) || 1; tx += cx / cl * rad; ty += cy / cl * rad;
          } else {
            const hd = sl.hands[(o % 3) - 1];
            if (hd) { const a = S1[i] * 6.2832 + t * 0.7, rr = 0.036 * u * (0.82 + 0.36 * S2[i]); tx = hd.x + Math.cos(a) * rr; ty = hd.y + Math.sin(a) * rr; }
            else { tx = x; ty = y; }
          }
          const K = 22 * sl.str, C = 6.5;
          ax = (tx - x) * K - vx * C; ay = (ty - y) * K - vy * C;
        }
      }
      // payoff: everyone (except the deep background) assembles into the mark, sweeping left → right
      const li = LI[i];
      if (pay && li >= 0 && li < logo.length) {
        const L = logo[li], lx = lx0 + L.x * LW, ly = ly0 + L.y * LW;
        const nx = L.x, d = 0.1 + nx * 0.75 + S1[i] * 0.35;
        const arrive = ease.inOutCubic(clamp((tp - d) / 1.1));
        const leave = ease.inOutCubic(clamp((tp - (PD - 1.5) - (1 - nx) * 0.35 - S2[i] * 0.2) / 1.0));
        const b = arrive * (1 - leave);
        if (b > 0) {
          const breathe = 1 + 0.006 * Math.sin(t * 1.6);
          const gx = W / 2 + (lx - W / 2) * breathe, gy = H * 0.45 + (ly - H * 0.45) * breathe;
          ax = lerp(ax, (gx - x) * 30 - vx * 9.5, b); ay = lerp(ay, (gy - y) * 30 - vy * 9.5, b);
        }
      }
      vx += ax * dt; vy += ay * dt; x += vx * dt; y += vy * dt;
      const m = 30; // wrap free dots around the edges
      if (o < 0) { if (x < -m) x += W + 2 * m; else if (x > W + m) x -= W + 2 * m; if (y < -m) y += H + 2 * m; else if (y > H + m) y -= H + 2 * m; }
      X[i] = x; Y[i] = y; VX[i] = vx; VY[i] = vy;
    }

    // type: prompts follow the state machine
    const n = input.people.length;
    const copy = k.theme.copy;
    k.cta.set(states.state === 'engage' && n === 1 ? copy.ctaMore : copy.cta);
    k.cta.show(states.state === 'attract' || (states.state === 'engage' && n < 2) || states.state === 'reset');
    k.tag.set(copy.payoff); k.tag.show(pay && tp > 1.6 && tp < PD - 1.2);
    k.mark.show(!pay && k.theme.logo.kind !== 'none');
  },

  draw(k, t) {
    const g = k.ctx, { W, H, u, states, params } = k;
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    g.drawImage(bgCanvas, 0, 0, W, H);
    const pay = states.mix.payoff;
    // payoff: a soft bloom of the primary colour behind the mark
    if (pay > 0.01) {
      const gr = g.createRadialGradient(W / 2, H * 0.45, 0, W / 2, H * 0.45, u * 0.75);
      gr.addColorStop(0, k.theme.rgba('accent', 0.16 * pay)); gr.addColorStop(1, k.theme.rgba('accent', 0));
      g.fillStyle = gr; g.fillRect(0, 0, W, H);
    }
    // constellation links between nearby free foreground dots (spatial hash)
    const linkW = 1 - pay * 0.9 - states.mix.engage * 0.35;
    if (params.links && k.quality > 0.25 && linkW > 0.02) {
      const D = 0.085 * u, D2 = D * D, cs = D, gw = Math.min(64, Math.ceil(W / cs)), gh = Math.min(64, Math.ceil(H / cs));
      gridHead.fill(-1); let m = 0;
      const lim = Math.min(nActive, Math.floor(1100 * k.quality));
      for (let i = 0; i < lim; i++) {
        if (OWN[i] >= 0 || Z[i] < 0.45) continue;
        const cx = Math.floor(X[i] / cs), cy = Math.floor(Y[i] / cs); if (cx < 0 || cy < 0 || cx >= gw || cy >= gh) continue;
        const c = cy * 64 + cx; gridNext[i] = gridHead[c]; gridHead[c] = i; linkIdx[m++] = i;
      }
      const buckets = [new Path2D(), new Path2D(), new Path2D()];
      for (let n = 0; n < m; n++) {
        const i = linkIdx[n], cx = Math.floor(X[i] / cs), cy = Math.floor(Y[i] / cs);
        for (let oy = 0; oy <= 1; oy++) for (let ox = -1; ox <= 1; ox++) {
          if (oy === 0 && ox < 0) continue;
          const nx = cx + ox, ny = cy + oy; if (nx < 0 || nx >= gw || ny >= gh) continue;
          for (let j = gridHead[ny * 64 + nx]; j >= 0; j = gridNext[j]) {
            if (oy === 0 && ox === 0 && j <= i) continue;
            const dx = X[j] - X[i], dy = Y[j] - Y[i], d2 = dx * dx + dy * dy;
            if (d2 > D2) continue;
            const b = d2 < D2 * 0.2 ? 2 : d2 < D2 * 0.5 ? 1 : 0;
            buckets[b].moveTo(X[i], Y[i]); buckets[b].lineTo(X[j], Y[j]);
          }
        }
      }
      g.lineWidth = Math.max(0.75, u / 1080 * 1.1); g.strokeStyle = k.theme.colors.ink;
      [0.05, 0.1, 0.17].forEach((a, b) => { g.globalAlpha = a * linkW; g.stroke(buckets[b]); });
    }
    // dots
    const su = u / 1080, mic = k.input.mic.on && params.micShimmer ? k.input.mic.level : 0;
    const inLogo = states.state === 'payoff' && states.time > 0.6;
    for (let i = 0; i < nActive; i++) {
      const z = Z[i];
      let r = (1.1 + 2.5 * z * z) * su, a = 0.22 + 0.7 * z;
      const o = OWN[i];
      if (o >= 0) { r *= 1.08; a = Math.min(1, a + 0.2); }
      let acc = ACC[i];
      const li = LI[i];
      if (inLogo && li >= 0 && li < logo.length) { acc = logo[li].accent ? 1 : 0; a = lerp(a, 0.95, pay); r = lerp(r, 2.5 * su, pay); }
      if (mic) r *= 1 + mic * 0.6 * S2[i];
      g.globalAlpha = a;
      const R = r * 1.35;
      g.drawImage(acc ? spriteAccent : spriteInk, X[i] - R, Y[i] - R, R * 2, R * 2);
    }
    g.globalAlpha = 1;
  },
});
