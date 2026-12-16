// FIELD NOTES / LOGBOOK: real events as the delegate badges their guests wore. Only names, places and dates that
// are confirmed; no invented numbers. A badge prints out of a printer slot on each bar, its lanyard snaps, it swings;
// the next one prints in front; the stack fans out; one line; end card.
// spec.badges = [{name, lines: [..], date}], spec.role (badge label), spec.line
export default function logbook(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, inout, wobble, spring, bump } = K;
  const gr = K.GROUNDS[spec.ground || 'warm'];
  const bpm = spec.music?.bpm || 100, B = K.grid(bpm), b = B.beat;
  const BD = spec.badges, N = BD.length, per = spec.per || 4;
  const T = { b0: 0.15, fan: 0, line: 0, end: 0 };
  T.bs = BD.map((_, i) => T.b0 + i * per * b); T.fan = T.b0 + N * per * b; T.line = T.fan + 2 * b; T.end = T.line + 5 * b;
  const dur = T.end + 3.9;
  const SLOT = 372, PR = 1.3;      // printer slot y, print time (s)
  const BW = 600, BH = 830;
  ev.push({ t: 0, type: 'sub', pitch: 'D1', dur: 1.2, v: 0.5 });
  T.bs.forEach((t, i) => { ev.push({ t, type: 'print', dur: PR, v: 0.9 }, { t: t + PR, type: 'lanyard', v: 1 }, { t: t + PR, type: 'chord', name: ['Dmaj7', 'Bm9', 'Gmaj7', 'Asus4', 'Dmaj9', 'Em9'][i % 6], inst: 'piano', dur: 2.5, v: 0.8, strum: 0.03 }); });
  ev.push({ t: T.fan, type: 'whoosh', dur: 0.6, v: 0.4 }, { t: T.line, type: 'chord', name: 'Dmaj9', inst: 'vibes', dur: 3, v: 0.7 });
  K.endcardEvents(ev, T.end, b);

  const cv = document.createElement('canvas').getContext('2d');
  const wrapped = BD.map(bd => K.wrap(cv, bd.name, BW - 90, 76, 500, -0.03));
  function badge(g, i) { // local coords: (0,0) = lanyard hole; the card hangs below it
    const bd = BD[i];
    g.save(); g.beginPath(); g.roundRect(-BW / 2, 0, BW, BH, 40); g.fillStyle = C.white; g.fill(); g.strokeStyle = C.sand2; g.lineWidth = 2; g.stroke();
    K.pill(g, 0, 44, 96, 20, gr.bg); K.pillS(g, 0, 44, 96, 20, C.sand2, 2);
    K.mark(g, -BW / 2 + 45 + 66, 120, 132, {});
    K.label(g, spec.role || 'Delegate', BW / 2 - 45, 130, { size: 22, color: C.blue, align: 'right' });
    K.line(g, -BW / 2 + 45, 172, BW / 2 - 45, 172, C.sand2, 2);
    const ln = wrapped[i];
    ln.forEach((l, k) => K.text(g, l, -BW / 2 + 45, 270 + k * 80, { size: 76, weight: 500, ls: -0.03, color: C.ink }));
    let y = 270 + ln.length * 80 + 10;
    (bd.lines || []).forEach((l, k) => { K.text(g, l, -BW / 2 + 45, y + k * 46, { size: 34, weight: 500, color: '#5A5370' }); });
    if (bd.date) K.label(g, bd.date, -BW / 2 + 45, BH - 150, { size: 24, color: C.violet });
    // the logo's rhythm as the badge's footer: stroke, gap, dot
    let x = -BW / 2 + 52; const L = [110, 44, 140, 36]; L.forEach((l, k) => { K.line(g, x, BH - 80, x + l, BH - 80, C.violet, 16); K.circle(g, x + l + 26, BH - 80, 9, k === i % 4 ? C.blue : C.violet); x += l + 62; });
    g.restore();
  }
  // pose of badge i at time t: [x, y, rot, scale]
  function pose(i, t) {
    const t0 = T.bs[i], pr = seg(t, t0, t0 + PR), dt = t - (t0 + PR);
    let x = W / 2, y = SLOT - BH * (1 - inout(pr)) + 30, r = 0, s = 1;
    if (dt > 0) { r = 0.07 * Math.exp(-dt * 1.6) * Math.sin(dt * 5.2) * (i % 2 ? 1 : -1); y += 18 * (1 - Math.exp(-dt * 6)) + 8 * Math.exp(-dt * 3) * Math.sin(dt * 9); }
    // pushed back into the stack by each later badge
    for (let j = i + 1; j < N; j++) { const u = emph(seg(t, T.bs[j] - 0.05, T.bs[j] + 0.5)); x += 34 * u * (i % 2 ? -1 : 1) * 0.9; y += 22 * u; r += 0.045 * u * (i % 2 ? -1 : 1); s *= 1 - 0.05 * u; }
    // fan
    const f = emph(seg(t, T.fan + i * 0.05, T.fan + 0.8 + i * 0.05));
    if (f > 0) { const fx = W / 2 + (i - (N - 1) / 2) * 200, fy = 520 + Math.abs(i - (N - 1) / 2) * 34, fr = (i - (N - 1) / 2) * 0.12;
      x = lerp(x, fx, f); y = lerp(y, fy, f); r = lerp(r, fr, f); s = lerp(s, 0.5, f); }
    return [x, y, r, s];
  }
  function draw(g, t) {
    const fanned = t >= T.fan;
    // printer: a violet capsule with a status dot
    const pin = decel(seg(t, 0, 0.35)), pout = 0;
    // badges (back to front)
    for (let i = 0; i < N; i++) {
      if (t < T.bs[i]) continue;
      const [x, y, r, s] = pose(i, t), dt = t - (T.bs[i] + PR);
      g.save();
      if (dt < 0.02) { g.beginPath(); g.rect(0, SLOT, W, H); g.clip(); }
      g.translate(x, y); g.rotate(r); g.scale(s, s);
      // lanyard: two straps up from the hole, drawn once the badge is out
      const ly = decel(seg(t, T.bs[i] + PR - 0.05, T.bs[i] + PR + 0.35));
      if (ly > 0) { const top = -(y - SLOT + 8) / s; K.line(g, -14, 40, -70, top, C.blue, 16, ly); K.line(g, 14, 40, 70, top, C.blue, 16, ly); }
      badge(g, i);
      g.restore();
    }
    if (pout < 1) {
      g.save(); g.translate(0, -pout * 260 + (1 - pin) * -200);
      K.pill(g, W / 2, SLOT - 8, 680, 64, C.violet);
      const printing = T.bs.some(t0 => t >= t0 && t < t0 + PR);
      K.circle(g, W / 2 + 300, SLOT - 8, 12, printing && Math.floor(t * 8) % 2 ? C.white : C.blue);
      K.line(g, W / 2 - 280, SLOT - 8, W / 2 - 280 + 420 * (printing ? 1 : 0.0001), SLOT - 8, '#4A2DA0', 6);
      g.restore();
    }
    // counter while printing
    const ci = T.bs.reduce((a, t0, i) => (t >= t0 ? i : a), 0);
    K.rise(g, `${String(ci + 1).padStart(2, '0')} / ${String(N).padStart(2, '0')}`, SAFE.x1, 1440, { size: 28, weight: 600, ls: 0.14, color: gr.sub, align: 'right' }, seg(t, 0.2, 0.6), seg(t, T.fan - 0.2, T.fan + 0.1));
    K.rise(g, (spec.kicker || 'Logbook'), SAFE.x0, 1440, { size: 28, weight: 600, ls: 0.14, color: C.blue }, seg(t, 0.2, 0.6), seg(t, T.fan - 0.2, T.fan + 0.1));
    [].concat(spec.line).forEach((l, i) => K.rise(g, l, W / 2, 1110 + i * 100, { size: 92, weight: 500, ls: -0.03, color: i ? C.violet : gr.fg, align: 'center' }, seg(t, T.line + i * b, T.line + i * b + 0.7), seg(t, T.end - 0.2, T.end + 0.2)));
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    K.endcard(g, t, T.end, b, { ox: W / 2, oy: 700, spec });
  }
  return { dur, draw, cover: T.fan + 2.2 };
}
