// LAB: event-tech and installation studies, drawn as clean simulations and always labelled "Concept study".
//   floor - an interactive floor seen at an oblique angle: every tile is a capsule switch; visitors (dots) walk on the
//           beat; tiles switch ON under each step and ripple outwards; callouts explain Sense / Think / Answer;
//           two paths meet, a line joins them and the whole floor answers once.
//           spec.layout = 'grid' (default) or 'lanes' (wayfinding: tiles light ahead of each visitor, not behind).
import { caption } from './anatomy.js';
export default function lab(spec, K, ev) {
  const F = { floor, constellation }[spec.sim || 'floor'];
  return F(spec, K, ev);
}

function floor(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, inout, wobble, spring, bump, hash } = K;
  const gr = K.GROUNDS[spec.ground || 'blue'];
  const bpm = spec.music?.bpm || 120, B = K.grid(bpm), b = B.beat;
  const CO = spec.callouts || [], NC = CO.length;
  const T = { line: B(3), c0: B(15), meet: 0, end: 0 };
  T.cs = CO.map((_, i) => T.c0 + i * 4 * b); T.meet = T.c0 + NC * 4 * b; T.final = T.meet + 2 * b; T.end = T.meet + 8 * b;
  const dur = T.end + 3.9;
  const blue = gr.bg === C.blue;
  const OFF = blue ? '#7FA5F5' : gr.rule, RIP = blue ? '#3C73EA' : gr.soft, ONF = blue ? C.warm : C.violet, PER = blue ? C.violet : C.blue, VIS = blue ? C.violet : C.blue;
  // floor grid (floor units, centred on 0,0)
  const cols = spec.cols || 8, rows = spec.rows || 14, tw = 104, th = 48, gx = 124, gy = 76;
  const tiles = []; for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) tiles.push({ x: (i - (cols - 1) / 2) * gx + (j % 2 ? gx / 2 : 0) - gx / 4, y: (j - (rows - 1) / 2) * gy, i, j });
  // camera: an oblique view of the floor plane that slowly turns
  const VC = [540, 800];
  const cam = t => ({ rot: lerp(0.68, 0.84, inout(seg(t, 0, T.end))), sq: 0.54, z: lerp(0.94, 1.04, inout(seg(t, 0, T.end))) + 0.03 * emph(seg(t, T.meet - 0.4, T.meet + 0.6)) });
  const toScreen = (x, y, c) => { const cs = Math.cos(c.rot), sn = Math.sin(c.rot); return [VC[0] + (x * cs - y * sn) * c.z, VC[1] + (x * sn + y * cs) * c.sq * c.z]; };
  // visitors: smooth walks on the beat; v0 and v3 converge to the centre at T.meet
  const R = K.rng(spec.seed || 4);
  const NV = spec.visitors || 5, enter = [0.25, B(3), B(5), B(7), B(10)];
  const vis = Array.from({ length: NV }, (_, k) => {
    const a0 = R() * Math.PI * 2, rr0 = k === 0 ? 330 : 700, P = [[Math.cos(a0) * rr0, Math.sin(a0) * rr0 * 0.8]];
    for (let q = 0; q < 4; q++) P.push([(R() - 0.5) * 700, (R() - 0.5) * 760]);
    if (k === 0) P.push([-70, 0]); if (k === 3) P.push([70, 0]);
    return { k, P, t0: k === 0 ? -0.6 : enter[k] - 0.8, t1: k === 0 || k === 3 ? T.meet : T.end + 2 };
  });
  const catmull = (P, u) => { const n = P.length - 1, f = clamp(u) * n, i = Math.min(n - 1, Math.floor(f)), s = f - i; const p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(n, i + 2)];
    const cr = (a, b2, c, d) => 0.5 * (2 * b2 + (-a + c) * s + (2 * a - 5 * b2 + 4 * c - d) * s * s + (-a + 3 * b2 - 3 * c + d) * s * s * s); return [cr(p0[0], p1[0], p2[0], p3[0]), cr(p0[1], p1[1], p2[1], p3[1])]; };
  const visPos = (v, t) => catmull(v.P, inout(seg(t, v.t0, v.t1)) * 0.85 + seg(t, v.t0, v.t1) * 0.15);
  // steps: on every beat each visitor on the floor triggers the nearest tile
  const steps = [];
  for (const v of vis) for (let n = 0; n * b < dur; n++) { const t = n * b + (v.k % 2 ? b / 2 : 0); if (t < Math.max(0.5, v.t0 + 0.5) || t > Math.min(v.t1, T.end) || (t > T.meet - 0.01 && (v.k === 0 || v.k === 3))) continue;
    const p = visPos(v, t); let best = null, bd = 1e9; for (const tl of tiles) { const d = Math.hypot(tl.x - p[0], tl.y - p[1]); if (d < bd) { bd = d; best = tl; } }
    if (bd < 90) steps.push({ t, tile: best, x: best.x, y: best.y, v: v.k }); }
  const PENT = ['D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6', 'A6'];
  steps.forEach((s, n) => { if (n % (spec.soundEvery || 1) === 0) ev.push({ t: s.t, type: 'pluck', pitch: PENT[(s.tile.i + s.tile.j) % PENT.length], v: 0.55, pan: s.x / 700 }); });
  ev.push({ t: T.line, type: 'chord', name: 'Dmaj7', inst: 'vibes', dur: 2.5, v: 0.5 });
  CO.forEach((c, i) => ev.push({ t: T.cs[i], type: 'click', v: 0.9 }, { t: T.cs[i] + 0.25, type: 'note', inst: 'glock', pitch: ['A5', 'D6', 'F#6'][i % 3], v: 0.7 }));
  ev.push({ t: T.meet - 1.0, type: 'riser', dur: 1.0, v: 0.6 }, { t: T.meet, type: 'hit', chord: 'Dadd9' }, { t: T.meet + 0.4, type: 'ripple', pitch: 'A5', v: 0.8 });
  K.endcardEvents(ev, T.end, b);

  function tileState(tl, t) {
    let on = 0, rip = 0;
    for (const s of steps) {
      const dt = t - s.t; if (dt < 0 || dt > 2.4) continue;
      if (s.tile === tl) on = Math.max(on, decel(clamp(dt / 0.15)) * (1 - accel(seg(dt, 1.3, 1.8))));
      const d = Math.hypot(tl.x - s.x, tl.y - s.y), front = dt * 520; if (d > 10 && Math.abs(d - front) < 70 && dt < 1.1) rip = Math.max(rip, (1 - dt / 1.1));
    }
    // the meeting: one wave across the whole floor
    const dm = t - T.meet; if (dm > 0 && dm < 2.5) { const d = Math.hypot(tl.x, tl.y), fr = dm * 700; if (Math.abs(d - fr) < 90) on = Math.max(on, 1 - Math.abs(d - fr) / 90); }
    return { on, rip };
  }
  function draw(g, t) {
    const c = cam(t), intro = seg(t, 0, 0.9);
    const cs = Math.cos(c.rot), sn = Math.sin(c.rot);
    // tiles, in the floor plane (the canvas transform squashes and turns them)
    g.save(); g.setTransform(cs * c.z, sn * c.sq * c.z, -sn * c.z, cs * c.sq * c.z, VC[0], VC[1]);
    for (const tl of tiles) {
      const d = Math.hypot(tl.x, tl.y), u = decel(seg(t, d / 1400, d / 1400 + 0.5));
      if (u <= 0) continue;
      const s = tileState(tl, t), w = tw * (0.6 + 0.4 * u), h = th * (0.6 + 0.4 * u);
      if (s.rip > 0 && s.on < 0.5) K.pill(g, tl.x, tl.y, w, h, RIP, s.rip);
      if (s.on > 0.02) { K.pill(g, tl.x, tl.y, w, h, ONF, Math.min(1, s.on * 1.4)); K.circle(g, tl.x - w / 2 + h / 2 + (w - h) * s.on, tl.y, h * 0.32, PER, s.on); }
      else { K.pillS(g, tl.x, tl.y, w - 3, h - 3, OFF, 3, u); K.circle(g, tl.x - w / 2 + h / 2, tl.y, h * 0.2, OFF, u); }
    }
    g.restore();
    // tracking overlay (callout "Think"): IDs and thin lines to a sensor
    const thk = NC > 1 ? clamp(seg(t, T.cs[1] + 0.2, T.cs[1] + 0.6) - seg(t, T.meet - 0.4, T.meet)) : 0;
    const sen = NC > 0 ? clamp(seg(t, T.cs[0] + 0.2, T.cs[0] + 0.7) - seg(t, T.meet - 0.4, T.meet)) : 0;
    const sensor = [540, 400];
    if (sen > 0) { K.pill(g, sensor[0], sensor[1], 120 * decel(sen), 34, C.white); K.circle(g, sensor[0] + 35 * decel(sen), sensor[1], 10, C.violet); }
    for (const v of vis) {
      if (t < v.t0 || t > v.t1 + (v.k === 0 || v.k === 3 ? T.end - T.meet + 0.5 : 0)) continue;
      const p = visPos(v, Math.min(t, v.t1)), sp = toScreen(p[0], p[1], c);
      if (sen > 0) K.line(g, sensor[0], sensor[1] + 17, sp[0], sp[1] - 30, C.white, 2, decel(sen), 0.55);
      // bob on the beat
      const ph = ((t + (v.k % 2 ? b / 2 : 0)) / b) % 1, bob = (v.k === 0 || v.k === 3) && t > T.meet ? 0 : Math.abs(Math.sin(Math.PI * ph)) * 10;
      K.circle(g, sp[0], sp[1] - 24 - bob, 25, VIS);
      if (thk > 0) { K.ringS(g, sp[0], sp[1] - 22 - bob, 34 + 4 * Math.sin(t * 6), C.white, 2.5, thk); K.label(g, `P${v.k + 1}`, sp[0] + 44, sp[1] - 40 - bob, { size: 20, color: C.white, alpha: thk }); }
    }
    // the meeting line
    const ml = seg(t, T.meet - 0.5, T.meet);
    if (ml > 0) { const a = toScreen(...visPos(vis[0], T.meet), c), z = toScreen(...visPos(vis[3], T.meet), c); K.line(g, a[0], a[1] - 22, z[0], z[1] - 22, C.white, 6, emph(ml)); }
    // type
    K.rise(g, spec.line, SAFE.x0, 1330, { size: 84, weight: 500, ls: -0.03, color: gr.fg }, seg(t, T.line, T.line + 0.7), seg(t, T.c0 - 0.4, T.c0));
    CO.forEach((cc, i) => caption(g, K, t, cc, T.cs[i] + 0.15, T.cs[i + 1] ?? T.meet, { gr, total: NC, y: 1250 }));
    [].concat(spec.final).forEach((l, i) => K.rise(g, l, SAFE.x0, 1300 + i * 92, { size: 84, weight: 500, ls: -0.03, color: i ? C.warm : gr.fg }, seg(t, T.final + i * b * 0.5, T.final + i * b * 0.5 + 0.7), seg(t, T.end - 0.2, T.end + 0.2)));
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    // honesty marker
    const cp = seg(t, 0.3, 0.9) * (1 - seg(t, T.end, T.end + 0.3));
    if (cp > 0) { g.save(); g.globalAlpha = cp; const w = K.measure(g, 'CONCEPT STUDY', 22, 600, 0.14) + 56; K.pillS(g, SAFE.x0 + w / 2, 338, w, 46, gr.fg, 2.5); K.circle(g, SAFE.x0 + 22, 338, 7, gr.fg); K.label(g, 'Concept study', SAFE.x0 + 38, 346, { size: 22, color: gr.fg }); g.restore(); }
    const mp = toScreen(0, 0, c);
    K.endcard(g, t, T.end, b, { ox: mp[0], oy: mp[1] - 22, spec });
  }
  return { dur, draw, cover: T.final + 1.6 };
}

// constellation: delegates (dots) pick interests, drift towards the people who share them, and the room draws the lines.
function constellation(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, inout, spring } = K;
  const gr = K.GROUNDS[spec.ground || 'white'];
  const bpm = spec.music?.bpm || 120, B = K.grid(bpm), b = B.beat;
  const CO = spec.callouts || [], NC = CO.length;
  const T = { line: B(2), c0: B(8) }; T.cs = CO.map((_, i) => T.c0 + i * 5 * b); T.meet = T.c0 + NC * 5 * b; T.end = T.meet + 6 * b;
  const dur = T.end + 3.9, blue = gr.bg === C.blue;
  const GC = blue ? [C.white, C.violet, C.warm] : [C.blue, C.violet, '#9B93AE'];
  const zones = (spec.zones || ['Group A', 'Group B', 'Group C']).map((n, i) => ({ n, x: [310, 750, 420][i], y: [520, 760, 1010][i] }));
  const R = K.rng(spec.seed || 12), NP = spec.people || 42;
  const P = Array.from({ length: NP }, (_, k) => { const gI = k % 3, a = R() * 6.28, d = 40 + R() * 120; return { gI, x0: 110 + R() * 860, y0: 380 + R() * 800, tx: zones[gI].x + Math.cos(a) * d * 1.3, ty: zones[gI].y + Math.sin(a) * d * 0.75, ph: R() * 6.28, tc: T.cs[0] + R() * 1.8 }; });
  const pos = (p, t) => { const m = emph(seg(t, (T.cs[1] ?? T.c0) - 0.2 + (p.ph % 1) * 0.6, (T.cs[1] ?? T.c0) + 1.6 + (p.ph % 1) * 0.6)); return [lerp(p.x0, p.tx, m) + 10 * Math.sin(t * 0.9 + p.ph), lerp(p.y0, p.ty, m) + 8 * Math.cos(t * 1.1 + p.ph)]; };
  P.forEach((p, k) => { if (k % 3 === 0) ev.push({ t: p.tc, type: 'pluck', pitch: ['D5', 'F#5', 'A5'][p.gI], v: 0.5, pan: (p.x0 - 540) / 600 }); });
  ev.push({ t: 0.5, type: 'pluck', pitch: 'A5', v: 0.8 }, { t: T.line, type: 'chord', name: 'Dmaj7', inst: 'vibes', dur: 2.5, v: 0.5 });
  CO.forEach((c, i) => ev.push({ t: T.cs[i], type: 'click', v: 0.9 }));
  ev.push({ t: T.meet, type: 'hit', chord: 'Dadd9' }); K.endcardEvents(ev, T.end, b);
  function draw(g, t) {
    const lk = seg(t, (T.cs[2] ?? T.meet) - 0.2, (T.cs[2] ?? T.meet) + 1.2);
    // zones
    zones.forEach((z, i) => { const zp = seg(t, (T.cs[1] ?? T.c0) + 1.0 + i * 0.12, (T.cs[1] ?? T.c0) + 1.6 + i * 0.12); if (zp <= 0) return; K.rise(g, z.n.toUpperCase(), z.x, z.y + 148, { size: 22, weight: 600, ls: 0.14, color: gr.fg, align: 'center' }, zp, seg(t, T.end - 0.2, T.end + 0.2)); });
    // lines between people with the same interest
    const pp = P.map(p => pos(p, t));
    if (lk > 0) for (let i = 0; i < NP; i++) for (let j = i + 1; j < NP; j++) { if (P[i].gI !== P[j].gI) continue; const d = Math.hypot(pp[i][0] - pp[j][0], pp[i][1] - pp[j][1]); if (d < 190) K.line(g, pp[i][0], pp[i][1], pp[j][0], pp[j][1], GC[P[i].gI], 2.5 * (1 - d / 190) + 0.5, decel(lk), 0.8); }
    // the hook pair
    const hk = seg(t, 0.4, 0.9) * (1 - seg(t, T.c0, T.c0 + 0.4)); if (hk > 0) K.line(g, pp[0][0], pp[0][1], pp[3][0], pp[3][1], C.blue, 4, decel(hk));
    P.forEach((p, k) => { const ap = decel(seg(t, k * 0.01, k * 0.01 + 0.4)), ch = seg(t, p.tc, p.tc + 0.25); K.circle(g, pp[k][0], pp[k][1], 14 * ap, ch > 0.5 ? GC[p.gI] : (blue ? '#7FA5F5' : '#C9C3D3')); if (ch > 0 && ch < 1) K.ringS(g, pp[k][0], pp[k][1], 14 + 26 * ch, GC[p.gI], 3, 1 - ch); });
    const mp = seg(t, T.meet, T.meet + 1.2); if (mp > 0 && mp < 1) zones.forEach(z => K.ringS(g, z.x, z.y, 60 + 260 * decel(mp), GC[0], 4 * (1 - mp), 1 - mp));
    K.rise(g, spec.line, SAFE.x0, 1330, { size: 84, weight: 500, ls: -0.03, color: gr.fg }, seg(t, T.line, T.line + 0.7), seg(t, T.c0 - 0.4, T.c0));
    CO.forEach((cc, i) => caption(g, K, t, cc, T.cs[i] + 0.15, T.cs[i + 1] ?? T.meet, { gr, total: NC, y: 1250 }));
    [].concat(spec.final || []).forEach((l, i) => K.rise(g, l, SAFE.x0, 1300 + i * 92, { size: 84, weight: 500, ls: -0.03, color: gr.fg }, seg(t, T.meet + 0.3 + i * b * 0.5, T.meet + 0.9 + i * b * 0.5), seg(t, T.end - 0.2, T.end + 0.2)));
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    const cp = seg(t, 0.3, 0.9) * (1 - seg(t, T.end, T.end + 0.3));
    if (cp > 0) { g.save(); g.globalAlpha = cp; const w = K.measure(g, 'CONCEPT STUDY', 22, 600, 0.14) + 56; K.pillS(g, SAFE.x0 + w / 2, 338, w, 46, gr.fg, 2.5); K.circle(g, SAFE.x0 + 22, 338, 7, gr.fg); K.label(g, 'Concept study', SAFE.x0 + 38, 346, { size: 22, color: gr.fg }); g.restore(); }
    K.endcard(g, t, T.end, b, { ox: zones[0].x, oy: zones[0].y, spec });
  }
  return { dur, draw, cover: T.meet + 1.5 };
}
