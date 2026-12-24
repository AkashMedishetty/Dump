// "The first sip." Few words, and they behave like the light: they come from one side as if the sun crept over them, they stand still, they go out.
const FS = 80, STAY = '.', GAP = ' ', YL = 1440;
const mid = (s, px = FS, cx = 540) => cx - wid(s, X(px)) / 2;
// letter i of n at time t: in from frame a, out from frame b
const sun = (t, i, a, b, k = 1.1) => { const u = smooth(ramp(t, a + i * k, a + 9 + i * k)), o = smooth(ramp(t, b + i * .3, b + 7 + i * .3)); if (u <= 0 || o >= 1) return null; return { a: u * (1 - o), dy: 14 * (1 - u), dx: -10 * (1 - u) } };
const line = (s, t, a, b, px = FS, y = YL, cx = 540, k = 1.1) => word(s, mid(s, px, cx), y, px, i => sun(t, i, a, b, k));
const act = {
  r01_date(t) { line('One minute to sunset.', t, 1, 47, 76, YL, 540, .7) },
  r02_table(t) { line('300 glasses.', t, 5, 50, 92); line('Everything is ready.', t, 66, 114, 80, YL, 540, .8) },
  r03_wait(t) { line('Nobody takes a sip.', t, 8, 43, 80, YL, 540, .7) },
  r04_now(t) { const s = 'Now.', px = 168, x = 540 - wid(s, X(px)) / 2 + 190; word(s, x, YL, px, i => { const u = out5(ramp(t, -1, 5)), o = smooth(ramp(t, 24, 31)); return o >= 1 ? null : { a: clamp(u * 2) * (1 - o), sx: 1 + .10 * (1 - u), sy: 1 + .10 * (1 - u), py: 1 } }) },
  r05_mark(t) {
    const OUT = 158; cta(t - 84, ['Who sets', 'your iftar table?'], { y: 442, px: 80, yb: 1408, at: 16, press: 44, out: OUT - 84 + 8 }); line('Ramzan Mubarak', t, 40, OUT, 84, 1130, 540, .8);
    const fade = (s, f, y, a) => { g.save(); g.font = f; const w = g.measureText(s).width; g.fillStyle = RED; for (let i = 0; i < s.length; i++) { const p = sun(t, i, a, OUT, .45); if (!p) continue; g.globalAlpha = p.a; g.fillText(s[i], 540 - w / 2 + g.measureText(s.slice(0, i)).width, y + p.dy) } g.restore() }; fade('PurpleHat Events', '56px X', 1222, 52); fade('We compose experiences.', '40px S', 1282, 60) },
  r06_open() { },
};
// the pill counts the minute down: every five seconds, at the end every one; in the silence it is gone; then it says what time it is
const T5 = [[0, 60], [18, 55], [36, 50], [54, 45], [72, 40], [90, 35], [108, 30], [126, 25], [144, 20], [160, 15], [176, 10], [190, 5], [202, 4], [213, 3], [224, 2], [234, 1]];
function over(f, s) {
  if (f < 246) { const k = f < 2 ? 1 : 1 - smooth(ramp(f, 241, 246)); let n = 0; while (n < T5.length - 1 && f >= T5[n + 1][0]) n++; const [b, v] = T5[n], u = n ? smooth(ramp(f, b, b + 4)) : 1, L = 'Sunset in ', R = v === 1 ? ' second' : ' seconds'; g.font = PF; const M = q => g.measureText(q).width, pv = n ? T5[n - 1][1] : v, wn = mix(M(String(pv)), M(String(v)), u), wr = mix(M(pv === 1 ? ' second' : ' seconds'), M(R), u), wl = g.measureText(L).width, D = PH * .9; pill(wl + wn + wr, k, BLU, (x, y) => { g.fillText(L, x, y); const c = q => x + wl + (wn - g.measureText(q).width) / 2; if (u < 1) g.fillText(T5[n - 1][1], c(String(T5[n - 1][1])), y - D * u); g.fillText(v, c(String(v)), y + D * (1 - u)); g.fillText(R, x + wl + wn, y) }) }
  else if (f >= 262 && f < 352) { const k = back(ramp(f, 262, 269), 1.3) * (1 - smooth(ramp(f, 344, 351))); g.font = PF; pill(g.measureText('Iftar').width, k, BLU, (x, y) => g.fillText('Iftar', x, y)) }
  else if (f >= 502) { const k = back(ramp(f, 502, 509), 1.2); g.font = PF; const L = 'Sunset in ', wn = g.measureText('60').width, wl = g.measureText(L).width; pill(wl + wn + g.measureText(' seconds').width, k, BLU, (x, y) => { g.fillText(L, x, y); g.fillText('60', x + wl, y); g.fillText(' seconds', x + wl + wn, y) }) }
}
