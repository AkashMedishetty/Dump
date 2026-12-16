// MOMENTS: Hyderabad's calendar told with the brand device. spec.motif picks the motion idea:
//   year   - a cue dot is called (STANDBY -> GO) and each bounce stamps one character of spec.big (e.g. "2027", "2 June")
//   kites  - the three dots fly as kites on round-capped strings; one string is cut; the free dot lands as the E dot
//   lamps  - strings of dot-lamps light on the beat across the frame (Ramzan, Diwali, Bonalu, season's greetings)
//   splash - dots burst into flat full-frame circle wipes in the three brand colours (Holi)
//   set    - N named dots drop into one capsule and settle together (Ugadi's six tastes, Bathukamma rings)
export default function moment(spec, K, ev) {
  const M = MOTIFS[spec.motif];
  if (!M) throw new Error('moment: unknown motif ' + spec.motif);
  return M(spec, K, ev);
}

// ====================================================================================== year
function year(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, wobble, spring, bump } = K;
  const gr = K.GROUNDS[spec.ground || 'warm'];
  const bpm = spec.music?.bpm || 120, B = K.grid(bpm, 0), b = B.beat;
  const big = spec.big || '2027', S = spec.bigSize || 360;
  const lines = spec.lines || ['Fifty-two Fridays.', 'Every one called.'];
  const T = { blink: [B(1), B(2)], go: B(3), land0: B(4), period: B(4 + big.length), lines: B(5 + big.length), exit: B(Math.max(16, 11 + big.length)), end: B(Math.max(17, 12 + big.length)) };
  const dur = spec.dur || T.end + 6;
  // layout: the characters + a full stop (the cue dot), centred
  const cv = document.createElement('canvas').getContext('2d');
  const chars = [...big], cw = chars.map(c => K.measure(cv, c, S, 500, -0.04));
  const gap = S * -0.04, rDot = S * 0.085, total = cw.reduce((a, c) => a + c + gap, 0) + rDot * 2.1;
  const baseY = 1060, x0 = W / 2 - total / 2;
  const cx = []; { let x = x0; for (const w of cw) { cx.push(x + w / 2); x += w + gap; } cx.push(x + rDot * 1.05); }
  const contact = cx.map((x, i) => [x, i < chars.length ? baseY + 40 : baseY - rDot]);  // dot lands on the floor under each glyph, then as the full stop
  const start = [W / 2, 640];
  // sound
  T.blink.forEach(t => ev.push({ t, type: 'tick', v: 0.8, f: 2200 }));
  ev.push({ t: T.go, type: 'cue', pitch: 'A6' }, { t: T.go, type: 'whoosh', dur: 0.4, v: 0.5 });
  const PIT = ['D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6'];
  chars.forEach((c, i) => ev.push({ t: B(4 + i), type: 'stamp', pitch: PIT[i % PIT.length], pan: (i - 1.5) * 0.2 }));
  ev.push({ t: T.period, type: 'hit', chord: 'Dadd9' });
  lines.forEach((l, i) => ev.push({ t: T.lines + i * b, type: 'click', v: 0.6 }));
  ev.push({ t: T.exit, type: 'whoosh', dur: 0.5, up: false, v: 0.4 }, { t: T.exit + 0.75, type: 'pop', v: 0.7 });
  K.endcardEvents(ev, T.end, b);

  // the dot's path: hop from start to each contact on the beat
  const hops = [[T.go, start, contact[0], 260]];
  for (let i = 1; i < contact.length; i++) hops.push([B(3 + i), contact[i - 1], contact[i], i === contact.length - 1 ? 170 : 150]);
  function dotState(t) {
    if (t < T.go) { // standby: blink (ring <-> solid) with a small anticipation before GO
      const on = (t >= T.blink[0] && t < T.blink[0] + b * 0.5) || (t >= T.blink[1] && t < T.blink[1] + b * 0.5) || t < 0.25;
      const pre = seg(t, T.go - 0.16, T.go); const q = bump(pre) * 0.22;
      return { x: start[0], y: start[1], sx: 1 + q, sy: 1 - q, solid: on || t > T.blink[1] + b * 0.5, r: 30 };
    }
    for (const [ta, a, z, apex] of hops) {
      const tb = ta + b;
      if (t < tb) { const m = K.L.hop(t, ta, tb, a[0], a[1], z[0], z[1], apex); const st = Math.min(0.25, Math.abs(m.vy) / 5200); return { x: m.x, y: m.y, sx: 1 - st * 0.5, sy: 1 + st, r: lerp(30, rDot, seg(t, T.go, T.land0)) }; }
    }
    const last = contact[contact.length - 1];
    const dt = t - T.period; const w = wobble(dt, 4.5, 0.32) * 0.28;
    if (t < T.exit + 0.6) return { x: last[0], y: last[1], sx: 1 + w, sy: 1 - w, r: rDot, ground: true };
    // exit: a hop straight up and out of frame (three come back down on the end card)
    const u = seg(t, T.exit + 0.6, T.exit + 1.2); return { x: last[0], y: last[1] - accel(u) * 1500, sx: 1 - 0.25 * u, sy: 1 + 0.5 * u, r: rDot, ground: true };
  }
  const squashAt = (t) => { // squash at each contact
    for (let i = 0; i < contact.length; i++) { const tc = B(4 + i), dt = t - tc; if (dt > -0.04 && dt < 0.12) return Math.sin(Math.PI * clamp((dt + 0.04) / 0.16)) * (i < chars.length ? 0.35 : 0.45); }
    return 0;
  };

  function draw(g, t) {
    const gy = 0, push = 1 + 0.035 * seg(t, T.land0, T.exit);
    let kick = 0; for (let i = 0; i <= chars.length; i++) kick += wobble(t - B(4 + i), 5, 0.35) * (i === chars.length ? 10 : 6);
    g.save(); g.translate(W / 2, 980); g.scale(push, push); g.translate(-W / 2, -980 + kick);
    // floor rule: draws across at GO, retracts at exit
    const fl = emph(seg(t, T.go, T.land0)), fr = accel(seg(t, T.exit, T.exit + 0.5));
    if (fl > fr) K.line(g, lerp(SAFE.x0, SAFE.x1, fr), baseY + 40 + 2, lerp(SAFE.x0, SAFE.x1, fl), baseY + 40 + 2, gr.rule, 4);
    // glyphs: stamped up from behind the floor on contact, with a spring overshoot; leave downwards at exit
    chars.forEach((c, i) => {
      const tc = B(4 + i); if (t < tc) return;
      const sp = spring(t - tc, 3.2, 0.5, 6), q = accel(seg(t, T.exit + i * 0.07, T.exit + i * 0.07 + 0.4));
      const y = baseY + (1 - sp) * S * 0.95 + q * S * 1.05;
      g.save(); g.beginPath(); g.rect(0, 0, W, baseY + 34); g.clip();
      K.text(g, c, cx[i], y, { size: S, weight: 500, ls: -0.04, color: spec.bigColor ? C[spec.bigColor] : gr.stroke, align: 'center' });
      g.restore();
    });
    // the cue dot
    const d = dotState(t), sq = squashAt(t);
    if (t < T.go + 0.8) for (const tb of [0, ...T.blink, T.go]) { const u = seg(t, tb, tb + 0.7); if (u > 0 && u < 1) K.ringS(g, start[0], start[1], 30 + 46 * decel(u), C.blue, 4 * (1 - u), 1 - u); }
    if (d.solid === false) K.ringS(g, d.x, d.y, d.r - 3, C.blue, 6);
    else if (d.ground) K.blob(g, d.x, d.y + d.r, d.r, C.blue, d.sx + sq * 0.8, d.sy - sq, true);
    else K.blob(g, d.x, d.y, d.r, C.blue, (d.sx || 1) + sq * 0.8, (d.sy || 1) - sq);
    g.restore();
    // standby / GO label under the cue dot (flips on the GO beat)
    const lab = t < T.go ? (spec.standby || 'Standby') : 'Go';
    K.rise(g, (lab + (t < T.go ? ' · ' + (spec.standbyTag || big) : '')).toUpperCase(), W / 2, start[1] + 150, { size: 30, weight: 600, ls: 0.18, color: t < T.go ? gr.fg : C.blue, align: 'center' },
      t < T.go ? seg(t, 0, 0.5) : seg(t, T.go, T.go + 0.25), t < T.go ? 0 : seg(t, T.go + 1.4, T.go + 1.8));
    // lines under the year
    lines.forEach((l, i) => K.rise(g, l, W / 2, baseY + 200 + i * 84, { size: 62, weight: 500, ls: -0.02, color: i ? gr.fg : gr.fg, align: 'center' },
      seg(t, T.lines + i * b, T.lines + i * b + 0.7), seg(t, T.exit - 0.1 + i * 0.06, T.exit + 0.35 + i * 0.06)));
    // 52 Fridays: a row of dots under the lines, this week's in blue
    const nT = spec.ticks ?? 52;
    if (nT) {
      const y = baseY + 200 + lines.length * 84 + 40, sp = SAFE.w / nT, t1 = T.lines + lines.length * b;
      for (let i = 0; i < nT; i++) {
        const u = decel(seg(t, t1 + i * 0.018, t1 + i * 0.018 + 0.3)), q = accel(seg(t, T.exit + 0.1 + (nT - i) * 0.006, T.exit + 0.4 + (nT - i) * 0.006));
        K.circle(g, SAFE.x0 + sp * (i + 0.5), y - 18 * (1 - u) + 30 * q, (i === 0 ? 7.5 : 5) * u * (1 - q), i === 0 ? C.blue : gr.stroke);
      }
    }
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    K.endcard(g, t, T.end, b, { ox: W / 2, oy: 0, spec });
  }
  if (spec.ticks ?? 52) for (let i = 0; i < (spec.ticks ?? 52); i += 2) ev.push({ t: T.lines + lines.length * b + i * 0.018, type: 'tick', v: 0.25 + 0.25 * (i === 0), f: 3200 + i * 20 });
  return { dur, draw, cover: T.lines + 2.4 };
}

const MOTIFS = { year };
export { MOTIFS };

// ====================================================================================== kites
function kites(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, inout, wobble, spring, bump } = K;
  const gr = K.GROUNDS[spec.ground || 'blue'];
  const bpm = spec.music?.bpm || 100, B = K.grid(bpm), b = B.beat;
  const T = { l1: B(2), l2: B(3), cross0: B(8), cut: B(10), greet: B(13), land: B(16), end: B(16) };
  const dur = spec.dur || T.end + 4;
  const KITE = C.warm, FAR = '#7FA3F3', STR = '#C9D8FA';
  const anchors = [[150, 2060], [560, 2060], [930, 2060]];
  const home = [[300, 600], [575, 455], [800, 690]];
  const R = K.rng(23);
  const far = Array.from({ length: 16 }, (_, i) => ({ x: 60 + R() * 960, y: 330 + R() * 820, r: 3 + R() * 5.5, ph: R() * 6.28, w: 0.5 + R() * 0.7, t0: 0.3 + R() * 3, lean: (R() - 0.5) * 260 }));
  // the three kites: climb on GO, sway; kite 3 sweeps left across kite 2's string; kite 2 is cut and falls like a leaf
  function kitePos(i, t) {
    const h = home[i], a = anchors[i];
    const up = decel(seg(t, 0.05 + i * 0.12, 1.3 + i * 0.12));
    let x = lerp(a[0] + (h[0] - a[0]) * 0.4, h[0], up), y = lerp(1500, h[1], up);
    x += 34 * Math.sin(t * 1.3 + i * 2.1) + 14 * Math.sin(t * 2.9 + i); y += 22 * Math.sin(t * 1.7 + i * 1.3);
    if (i === 2) { const u = inout(seg(t, T.cross0, T.cut + 0.9)); x = lerp(x, 430, u); y = lerp(y, 780, u); }
    if (i === 1 && t > T.cut) {  // falling leaf toward the landing point
      const f = seg(t, T.cut, T.land), dt = t - T.cut, x0 = h[0] + 34 * Math.sin(T.cut * 1.3 + 2.1), y0 = h[1] + 22 * Math.sin(T.cut * 1.7 + 1.3);
      return [lerp(x0, LAND[0], inout(f)) + 110 * Math.sin(dt * 2.4) * (1 - f), lerp(y0, LAND[1], K.ss(f)) - 30 * Math.abs(Math.sin(dt * 2.4)) * (1 - f)];
    }
    return [x, y];
  }
  const LAND = [540, 1120];
  // a kite: a rounded diamond (a square capsule turned 45 degrees); optional dot at its heart
  function kite(g, x, y, r, col, dot, rot = 0) {
    if (r <= 0) return; g.save(); g.translate(x, y); g.rotate(rot); g.scale(0.82, 1.08); g.rotate(Math.PI / 4);
    g.beginPath(); g.roundRect(-r * 0.7, -r * 0.7, r * 1.4, r * 1.4, r * 0.22); g.fillStyle = col; g.fill(); g.restore();
    if (dot) K.circle(g, x, y, r * 0.26, dot);
  }
  function stringPath(g, a, k, sag, col, lw) {
    g.save(); g.strokeStyle = col; g.lineWidth = lw; g.lineCap = 'round'; g.beginPath(); g.moveTo(a[0], a[1]);
    g.quadraticCurveTo((a[0] + k[0]) / 2 + sag, (a[1] + k[1]) / 2 + Math.abs(sag) * 0.4, k[0], k[1]); g.stroke(); g.restore();
  }
  ev.push({ t: 0.05, type: 'whoosh', dur: 0.9, v: 0.6 });
  [0, 1, 2].forEach(i => ev.push({ t: 0.9 + i * 0.12, type: 'string', f: [147, 196, 247][i], pan: (i - 1) * 0.5 }));
  ev.push({ t: T.l1, type: 'bell', pitch: 'A5', v: 0.6 }, { t: T.l2, type: 'bell', pitch: 'D6', v: 0.6 });
  ev.push({ t: T.cross0, type: 'wind', dur: 2.5, v: 0.8 }, { t: T.cut, type: 'snap', v: 1 }, { t: T.cut, type: 'string', f: 330, v: 0.9 });
  for (let k = 0; k < 5; k++) ev.push({ t: T.cut + 0.3 + k * 0.75, type: 'note', inst: 'glock', pitch: ['A6', 'F#6', 'E6', 'D6', 'A5'][k], v: 0.5 - k * 0.06 });
  ev.push({ t: T.greet, type: 'chord', name: 'Dmaj9', inst: 'vibes', dur: 3 });
  K.endcardEvents(ev, T.end, b);

  function draw(g, t) {
    // distant kites
    for (const f of far) {
      const u = decel(seg(t, f.t0, f.t0 + 1.4)); if (u <= 0) continue;
      const x = f.x + 16 * Math.sin(t * f.w + f.ph), y = f.y + (1 - u) * 120 + 9 * Math.sin(t * f.w * 1.4 + f.ph);
      K.line(g, x, y, x + f.lean * 0.25, y + 150 + f.r * 14, FAR, 1.4);
      kite(g, x, y, f.r * 3.2 * u, FAR, null, 0.25 * Math.sin(t * f.w + f.ph));
    }
    // the three
    for (let i = 0; i < 3; i++) {
      const k = kitePos(i, t), a = anchors[i], sag = -60 + 30 * Math.sin(t * 0.9 + i);
      if (i === 1 && t > T.cut) { // slack string falling away
        const dt = t - T.cut, top = [k[0] * 0 + kitePos(1, T.cut)[0] + dt * 60, kitePos(1, T.cut)[1] + 0.5 * 1900 * dt * dt + 240 * dt];
        if (top[1] < 2100) stringPath(g, a, [lerp(top[0], a[0], 0.1), top[1]], 180 * Math.min(1, dt * 2), STR, 4);
      } else stringPath(g, a, k, sag, STR, 4);
      const r = 62 * spring(t - (0.45 + i * 0.12), 2.5, 0.5);
      const pv = kitePos(i, t - 0.05), vx = (k[0] - pv[0]) / 0.05, rot = clamp(vx / 900, -0.5, 0.5) + 0.12 * Math.sin(t * 1.9 + i * 1.7) + (i === 1 && t > T.cut ? 0.6 * Math.sin((t - T.cut) * 2.4) : 0);
      // tail: three dots trailing below the kite
      for (let j = 1; j <= 3; j++) { const p = kitePos(i, t - j * 0.11); K.circle(g, p[0] + Math.sin(rot) * (r * 1.1 + j * 30) * 0.5, p[1] + r * 1.15 + j * 30, (11 - j * 2.2) * clamp(r / 62), i === 1 ? C.violet : KITE); }
      kite(g, k[0], k[1], r, KITE, i === 1 ? C.violet : null, rot);
    }
    // cut flash: a ring at the crossing
    const cu = seg(t, T.cut, T.cut + 0.6);
    if (cu > 0 && cu < 1) K.ringS(g, 568, 1135, 16 + 80 * decel(cu), C.white, 5 * (1 - cu));
    // type
    const sz = 104;
    K.rise(g, spec.lines[0], SAFE.x0, 1290, { size: sz, weight: 500, ls: -0.035, color: C.white }, seg(t, T.l1, T.l1 + 0.7), seg(t, T.cut - 0.3, T.cut + 0.1));
    K.rise(g, spec.lines[1], SAFE.x0, 1290 + sz * 1.04, { size: sz, weight: 500, ls: -0.035, color: C.warm }, seg(t, T.l2, T.l2 + 0.7), seg(t, T.cut - 0.25, T.cut + 0.15));
    [].concat(spec.greet).forEach((l, i) => K.rise(g, l, SAFE.x0, 1300 + i * 92, { size: 88, weight: 500, ls: -0.03, color: i ? C.warm : C.white }, seg(t, T.greet + i * b * 0.5, T.greet + i * b * 0.5 + 0.7), seg(t, T.end - 0.2, T.end + 0.2)));
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    K.endcard(g, t, T.end, b, { ox: LAND[0], oy: LAND[1], spec });
  }
  return { dur, draw, cover: T.l2 + 1.6 };
}
MOTIFS.kites = kites;

// shared: greeting lines + end card for the simple motifs
function greetBlock(g, K, t, spec, gr, T, b, y0 = 1260) {
  [].concat(spec.greet || []).forEach((l, i) => K.rise(g, l, K.SAFE.x0, y0 + i * 100, { size: 92, weight: 500, ls: -0.03, color: i ? (gr.bg === K.C.blue ? K.C.warm : K.C.violet) : gr.fg },
    K.seg(t, T.greet + i * b * 0.5, T.greet + i * b * 0.5 + 0.7), K.seg(t, T.end - 0.2, T.end + 0.2)));
  if (spec.sub) K.rise(g, spec.sub, K.SAFE.x0, y0 + [].concat(spec.greet || []).length * 100 + 10, { size: 38, color: gr.sub }, K.seg(t, T.greet + 0.5, T.greet + 1.1), K.seg(t, T.end - 0.2, T.end + 0.2));
}

// ====================================================================================== lamps
// strings of lamps (dots hanging from round-capped strokes) light one by one on 16ths, in waves
function lamps(spec, K, ev) {
  const { C, W, SAFE, seg, clamp, lerp, decel, emph, spring } = K;
  const gr = K.GROUNDS[spec.ground || 'warm'];
  const bpm = spec.music?.bpm || 96, B = K.grid(bpm), b = B.beat;
  const NSt = spec.strings || 3, per = spec.lampsPer || 9;
  const T = { light: B(1), greet: B(10), end: B(17) }; const dur = spec.dur || T.end + 3.9;
  const ON = gr.bg === C.blue ? C.warm : C.blue, OFF = gr.rule, WIRE = gr.bg === C.blue ? '#7FA5F5' : C.sand2;
  const strings = Array.from({ length: NSt }, (_, s) => ({ y: 470 + s * 190, sag: 70 + s * 18, x0: -40, x1: W + 40, ph: s * 0.7 }));
  const lampsL = []; strings.forEach((st, s) => { for (let k = 0; k < per; k++) { const u = (k + 0.5) / per; lampsL.push({ s, u, t: T.light + (s * per + k) * b / 4 * (spec.fast ? 0.5 : 1) * (s % 2 ? 1 : 1) }); } });
  const at = (st, u, t) => { const x = lerp(st.x0, st.x1, u), y = st.y + st.sag * 4 * u * (1 - u) + 6 * Math.sin(t * 1.3 + st.ph + u * 3); return [x, y]; };
  lampsL.forEach((l, k) => { if (k % 2 === 0) ev.push({ t: l.t, type: 'note', inst: k % 4 ? 'glock' : 'vibes', pitch: ['D6', 'E6', 'F#6', 'A6', 'B6'][k % 5], v: 0.5 }); });
  ev.push({ t: T.greet, type: 'chord', name: 'Dmaj9', inst: 'vibes', dur: 3, v: 0.8 }); K.endcardEvents(ev, T.end, b);
  function draw(g, t) {
    strings.forEach(st => { const p = emph(seg(t, 0, 0.9)); g.save(); g.strokeStyle = WIRE; g.lineWidth = 3; g.lineCap = 'round'; g.beginPath(); for (let k = 0; k <= 40; k++) { const u = k / 40 * p, q = at(st, u, t); k ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); } g.stroke(); g.restore(); });
    for (const l of lampsL) { const q = at(strings[l.s], l.u, t), y = q[1] + 34, on = seg(t, l.t, l.t + 0.12), ap = seg(t, l.u * 0.6, l.u * 0.6 + 0.4);
      if (ap <= 0) continue; K.line(g, q[0], q[1], q[0], y - 16, WIRE, 3, decel(ap));
      if (on > 0) { K.circle(g, q[0], y, 17 * spring(t - l.t, 3, 0.45), ON); const r = seg(t, l.t, l.t + 0.8); if (r < 1) K.ringS(g, q[0], y, 17 + 40 * decel(r), ON, 3 * (1 - r), 1 - r); }
      else K.ringS(g, q[0], y, 14 * decel(ap), OFF, 3); }
    greetBlock(g, K, t, spec, gr, T, b);
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    const last = lampsL[lampsL.length - 1], lq = at(strings[last.s], last.u, t);
    K.endcard(g, t, T.end, b, { ox: W / 2, oy: 900, spec });
  }
  return { dur, draw, cover: T.greet + 1.6 };
}
MOTIFS.lamps = lamps;

// ====================================================================================== splash
// dots fly in and burst into flat, full-frame circles in the brand colours (never violet as a ground)
function splash(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, spring } = K;
  const bpm = spec.music?.bpm || 120, B = K.grid(bpm), b = B.beat;
  const cols = (spec.colors || ['blue', 'warm', 'white', 'blue', 'warm', 'blue']).map(c => C[c]);
  const N = cols.length, T = { s0: B(1), greet: B(1 + N * 2) + 0.1, end: 0 }; T.end = T.greet + 7 * b; const dur = spec.dur || T.end + 3.9;
  const R = K.rng(9), pts = cols.map(() => [200 + R() * 680, 500 + R() * 800]);
  const bursts = cols.map((c, i) => ({ c, t: T.s0 + i * 2 * b, p: pts[i] }));
  bursts.forEach((s, i) => ev.push({ t: s.t - 0.35, type: 'whoosh', dur: 0.35, v: 0.3 }, { t: s.t, type: 'pop', v: 1 }, { t: s.t, type: 'stamp', pitch: ['D4', 'F#4', 'A4', 'B4', 'D5', 'E5'][i % 6], v: 0.7 }));
  ev.push({ t: T.greet, type: 'hit', chord: 'Dadd9' }); K.endcardEvents(ev, T.end, b);
  const groundAt = t => { let c = C.warm; for (const s of bursts) if (t >= s.t + 0.5) c = s.c; return c; };
  function draw(g, t) {
    const gcol = groundAt(t); g.fillStyle = gcol; g.fillRect(0, 0, W, H);
    for (const s of bursts) {
      const fly = seg(t, s.t - 0.35, s.t), grow = seg(t, s.t, s.t + 0.5);
      if (fly > 0 && grow < 1) { if (grow <= 0) K.circle(g, lerp(s.p[0], s.p[0], fly), lerp(H + 60, s.p[1], decel(fly)), 26, s.c === gcol ? C.violet : s.c);
        else K.circle(g, s.p[0], s.p[1], 26 + 2300 * accel(grow) * 0.5 + 1800 * decel(grow) * 0.5, s.c); }
    }
    const gr = gcol === C.blue ? K.GROUNDS.blue : gcol === C.white ? K.GROUNDS.white : K.GROUNDS.warm;
    greetBlock(g, K, t, spec, gr, T, b, 1100);
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    K.endcard(g, t, T.end, b, { ox: W / 2, oy: H / 2, spec });
  }
  return { dur, draw, cover: T.greet + 1.4 };
}
MOTIFS.splash = splash;

// ====================================================================================== set
// N named dots drop, one per beat, into one capsule and settle together
function set(spec, K, ev) {
  const { C, W, SAFE, seg, clamp, lerp, decel, emph, spring, wobble } = K;
  const gr = K.GROUNDS[spec.ground || 'warm'];
  const bpm = spec.music?.bpm || 100, B = K.grid(bpm), b = B.beat;
  const names = spec.items, N = names.length;
  const T = { d0: B(1), greet: B(2 + N + 2), end: 0 }; T.end = T.greet + 7 * b; const dur = spec.dur || T.end + 3.9;
  const cw = 860, ch = 210, cx = W / 2, cy = 820, r = Math.min(48, (cw - ch * 0.4) / N / 2.4);
  const slot = i => [cx - cw / 2 + ch * 0.5 + (cw - ch) * (i / Math.max(1, N - 1)), cy];
  names.forEach((n, i) => ev.push({ t: T.d0 + i * b, type: 'bounce', pitch: ['D5', 'E5', 'F#5', 'A5', 'B5', 'D6', 'E6', 'F#6'][i % 8], v: 0.9 }));
  ev.push({ t: T.d0 + N * b + 0.3, type: 'click', v: 0.8 }, { t: T.greet, type: 'chord', name: 'Dmaj9', inst: 'vibes', dur: 3, v: 0.8 }); K.endcardEvents(ev, T.end, b);
  function draw(g, t) {
    const cp = spring(t - 0.05, 2.4, 0.6), settle = emph(seg(t, T.d0 + N * b, T.d0 + N * b + 0.5));
    K.pillS(g, cx, cy, cw * cp, ch * clamp(cp * 1.2), gr.stroke, 8);
    names.forEach((n, i) => {
      const td = T.d0 + i * b, [x, y] = slot(i); if (t < td - 0.45) return;
      const d = K.L.drop(t - td, { H: 420, h1: 40 }), sx = d.sx, sy = d.sy;
      K.blob(g, x, y + r + d.y, r, i === N - 1 ? (gr.bg === C.blue ? C.white : C.blue) : (gr.bg === C.blue ? C.warm : C.violet), sx, sy, true);
      K.rise(g, n.toUpperCase(), x, cy - ch / 2 - 40 - (i % 2) * 40, { size: 24, weight: 600, ls: 0.14, color: gr.fg, align: 'center' }, seg(t, td, td + 0.4), seg(t, T.end - 0.2, T.end + 0.2));
    });
    if (settle > 0) K.circle(g, cx + cw / 2 - ch / 2, cy, 0);
    [].concat(spec.lines || []).forEach((l, i) => K.rise(g, l, SAFE.x0, 1090 + i * 96, { size: 88, weight: 500, ls: -0.03, color: gr.fg }, seg(t, T.d0 + N * b + 0.4 + i * b * 0.5, T.d0 + N * b + 1.0 + i * b * 0.5), seg(t, T.greet - 0.3, T.greet)));
    greetBlock(g, K, t, spec, gr, T, b, 1150);
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    K.endcard(g, t, T.end, b, { ox: cx, oy: cy, spec });
  }
  return { dur, draw, cover: T.d0 + N * b + 1.2 };
}
MOTIFS.set = set;
