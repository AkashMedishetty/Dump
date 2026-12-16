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
  const T = { blink: [B(1), B(2)], go: B(3), land0: B(4), period: B(4 + big.length), lines: B(5 + big.length), exit: B(16), end: B(17) };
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
