// SHOW CALL: behind the scenes, told the way a stage manager calls a show.
// A show clock runs in real time; cue rows go STANDBY -> GO on the beat (each GO switches its capsule on);
// the final cue lands the big word; the sheet is put away row by row until only the cue light is left; one line; end card.
// spec: clock {start "HH:MM:SS", left, right}, cues [{q, dept, text, at}], big, line, standbyLead (s)
export default function showcall(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, inout, wobble, spring, bump } = K;
  const gr = K.GROUNDS[spec.ground || 'warm'];
  const bpm = spec.music?.bpm || 120, b = 60 / bpm;
  const cues = spec.cues, N = cues.length, lead = spec.standbyLead ?? 1.0;
  const tLast = cues[N - 1].at;
  const T = { big: tLast, away: tLast + 5 * b, line: tLast + 6 * b };
  T.end = T.line + 6 * b;
  const dur = spec.dur || T.end + 3.9;
  const [hh, mm, ss0] = spec.clock.start.split(':').map(Number), s0 = hh * 3600 + mm * 60 + ss0;
  const clockStr = sec => { sec = Math.floor(sec); const h = Math.floor(sec / 3600) % 24, m = Math.floor(sec / 60) % 60, s = sec % 60; return [h, m, s].map(v => String(v).padStart(2, '0')).join(':'); };
  const dark = gr.bg === C.ink, LIGHT = gr.fg, DIM = dark ? '#5E5677' : '#ADA6BA', ROW = dark ? '#241A40' : '#E9E3D8';
  // layout
  const clockY = 590, clockS = 196, listY0 = 850, rowH = Math.min(128, 640 / N), padX = SAFE.x0;

  // sound
  for (let s = 0; s <= Math.ceil(tLast) + 1; s++) ev.push({ t: s, type: 'tick', v: s <= tLast ? 0.7 : 0.3, f: s % 2 ? 2400 : 3000 });
  cues.forEach((c, i) => {
    ev.push({ t: c.at - lead, type: 'cue', pitch: 'E6', v: 0.45, dur: 0.12 });
    ev.push(i === N - 1 ? { t: c.at, type: 'go', chord: spec.goChord || 'Dmaj9' } : { t: c.at, type: 'cue', pitch: 'A6', v: 0.9, dur: 0.22 });
    if (i < N - 1) ev.push({ t: c.at, type: 'note', inst: 'marimba', pitch: ['D4', 'F#4', 'A4', 'C#5', 'E5', 'F#5', 'A5'][i % 7], v: 0.8 });
  });
  ev.push({ t: T.big - 1.0, type: 'riser', dur: 1.0, v: 0.7 }, { t: T.big - 0.02, type: 'duck', dur: 0.02, to: 0 });
  for (let i = 0; i < N; i++) ev.push({ t: T.big + 0.05 + i * 0.06, type: 'click', v: 0.5 - i * 0.05, pan: 0.3 });
  ev.push({ t: T.line, type: 'chord', name: 'Bm9', inst: 'vibes', dur: 3, v: 0.7 });
  K.endcardEvents(ev, T.end, b);

  // the cue light: a capsule with its person; blinks on standby, switches ON at GO
  function cueLight(g, x, y, t, w = 96, h = 46, on = 0, blink = false) {
    K.pillS(g, x, y, w, h, gr.fg, 3);
    const a = blink ? (Math.floor(t / b) % 2 ? 0.35 : 1) : 1;
    const D = (h - 6) * 0.64, travel = w / 2 - h / 2, px = x - travel + 2 * travel * emph(on);
    K.circle(g, px, y, D / 2, C.blue, a);
  }
  function draw(g, t) {
    const kick = wobble(t - T.big, 5, 0.32) * 12;
    g.save(); g.translate(0, kick);
    // ---- clock
    const away = s => accel(seg(t, T.away + s, T.away + s + 0.45));
    const cIn = seg(t, 0, 0.35), cq = accel(seg(t, T.line - 0.5, T.line - 0.1));
    const now = s0 + Math.min(t, tLast + 0.0001);
    K.rise(g, (spec.clock.left || 'Show clock').toUpperCase(), padX, clockY - clockS * 0.86, { size: 26, weight: 600, ls: 0.14, color: gr.sub }, cIn, cq);
    K.rise(g, (spec.clock.right || '').toUpperCase(), SAFE.x1 - 130, clockY - clockS * 0.86, { size: 26, weight: 600, ls: 0.14, color: gr.sub, align: 'right' }, cIn, cq);
    // digits in fixed slots; the changing digit rolls up
    const str = clockStr(now), prev = clockStr(now - 1), frac = now - Math.floor(now);
    const dw = K.measure(g, '0', clockS, 500, -0.02), cw = K.measure(g, ':', clockS, 500, 0) * 0.9;
    let x = padX;
    g.save(); g.beginPath(); g.rect(0, clockY - clockS * 0.8, W, clockS * 0.95); g.clip();
    for (let i = 0; i < str.length; i++) {
      const ch = str[i], isC = ch === ':', wch = isC ? cw : dw;
      const roll = t < tLast + 0.0001 && t > 0.2 && prev[i] !== ch ? decel(clamp(frac / 0.28)) : 1;
      const col = t >= T.big ? C.blue : LIGHT;
      const yy = clockY + (1 - cIn) * clockS + cq * -clockS;
      if (roll < 1) { K.text(g, prev[i], x + wch / 2, yy - roll * clockS * 0.95, { size: clockS, color: col, align: 'center' }); K.text(g, ch, x + wch / 2, yy + (1 - roll) * clockS * 0.95, { size: clockS, color: col, align: 'center' }); }
      else K.text(g, ch, x + wch / 2, yy, { size: clockS, color: col, align: 'center', weight: 500 });
      x += wch;
    }
    g.restore();
    // cue light, top right of the clock
    const lp = decel(seg(t, 0.1, 0.5)) * (1 - cq);
    if (lp > 0) { g.save(); g.globalAlpha = lp; cueLight(g, SAFE.x1 - 48, clockY - clockS * 0.86 - 9, t, 96, 46, seg(t, T.big - 0.05, T.big + 0.25), t < T.big); g.restore(); }
    // countdown bar: a round-capped stroke that drains to the last cue
    const bp = 1 - clamp(t / tLast), bIn = emph(seg(t, 0.15, 0.7)) * (1 - cq);
    K.line(g, padX, clockY + 52, SAFE.x1, clockY + 52, ROW, 8, bIn);
    if (bp > 0) K.line(g, padX, clockY + 52, lerp(padX, SAFE.x1, bp * bIn), clockY + 52, C.blue, 8, 1);
    // ---- cue rows
    let act = -1; cues.forEach((c, i) => { if (t >= c.at - lead && t < c.at + 0.6) act = i; });
    cues.forEach((c, i) => {
      const y = listY0 + i * rowH, rin = seg(t, 0.25 + i * 0.07, 0.85 + i * 0.07), q = accel(seg(t, T.big + 0.1 + (N - 1 - i) * 0.06, T.big + 0.45 + (N - 1 - i) * 0.06));
      if (rin <= 0 || q >= 1) return;
      const sb = t >= c.at - lead && t < c.at, go = t >= c.at;
      const hlA = act === i ? decel(seg(t, c.at - lead, c.at - lead + 0.2)) * (1 - seg(t, c.at + 0.3, c.at + 0.6)) : 0;
      if (hlA > 0) K.pill(g, W / 2, y - 16, (SAFE.w + 40) * (0.92 + 0.08 * hlA), rowH - 18, ROW, hlA);
      const ox = (1 - decel(rin)) * 60; const oy = -q * 40;
      g.save(); g.globalAlpha = decel(rin) * (1 - q); g.translate(0, oy);
      const tc = go ? LIGHT : sb ? LIGHT : DIM;
      K.text(g, c.q, padX + 6 + ox, y, { size: 32, weight: 600, ls: 0.06, color: go || sb ? C.blue : DIM });
      if (c.dept) K.text(g, c.dept.toUpperCase(), padX + 92 + ox, y - 44, { size: 22, weight: 600, ls: 0.16, color: DIM });
      K.text(g, c.text, padX + 92 + ox, y + (c.dept ? 4 : 0), { size: 54, weight: 500, ls: -0.015, color: tc });
      // status: STANDBY (blinking) / GO with a switch
      const st = go ? 'GO' : sb ? 'STANDBY' : '';
      if (st && !(go && t > c.at + 1.2)) K.text(g, st, SAFE.x1 - 104, y - 2, { size: 24, weight: 600, ls: 0.16, color: go ? C.blue : gr.sub, align: 'right', alpha: sb ? (Math.floor((t - c.at + lead) / (b / 2)) % 2 ? 0.45 : 1) : 1 });
      K.toggle(g, SAFE.x1 - 44, y - 10, 80, 40, emph(seg(t, c.at, c.at + 0.22)), { line: go ? C.blue : DIM, person: C.blue, off: DIM, lw: 3 });
      g.restore();
    });
    g.restore();
    // ---- the big word on the last cue
    const bw = seg(t, T.big + 0.3, T.big + 0.8), bq = seg(t, T.line - 0.5, T.line - 0.1);
    if (bw > 0 && bq < 1) {
      g.save(); g.beginPath(); g.rect(0, 0, W, H); g.clip();
      const sz = spec.bigSize || 230;
      K.rise(g, spec.big, W / 2, listY0 + 260 + sz * 0.1, { size: sz, weight: 500, ls: -0.04, color: C.blue, align: 'center' }, bw, bq);
      g.restore();
    }
    // background rows retract while the big word holds; the line rises
    const lines = [].concat(spec.line);
    lines.forEach((l, i) => K.rise(g, l, W / 2, 900 + i * 100, { size: 88, weight: 500, ls: -0.025, color: LIGHT, align: 'center' }, seg(t, T.line + i * b, T.line + i * b + 0.7), seg(t, T.end - 0.2, T.end + 0.2)));
    // the cue dot left behind after the put-away (it seeds the end card)
    const cd = seg(t, T.line - 0.2, T.line + 0.3);
    if (cd > 0) { K.circle(g, W / 2, 900 + lines.length * 100 + 50, 16 * spring(t - T.line + 0.2, 3, 0.5), C.blue); }
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    K.endcard(g, t, T.end, b, { ox: W / 2, oy: 900 + lines.length * 100 + 50, spec });
  }
  return { dur, draw, cover: cues[Math.min(2, N - 1)].at + 0.3 };
}
