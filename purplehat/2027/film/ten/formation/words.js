// "2 June." The date is written by the sun, not here. Here: the time of the day, one caption, and the end.
const FS = 150, STAY = '', GAP = '';
const cap = (s, face, px, y, t, a, b) => { const n = s.length; g.save(); g.font = px + 'px ' + face; const w = g.measureText(s).width; let x = 540 - w / 2; for (let i = 0; i < n; i++) { const u = ramp(t, a + i * .55, a + i * .55 + 7), o = 1 - smooth(ramp(t, b - 7 + i * .1, b + i * .1)); g.globalAlpha = Math.max(0, smooth(u) * o); g.fillStyle = RED; g.fillText(s[i], x + g.measureText(s.slice(0, i)).width, y + 16 * (1 - out3(u))) } g.restore() };
const act = {
  f01_rock() {},
  f02_shadow(t) { cap('Wait for it.', 'S', 84, 1392, t, 16, 74) },
  f03_date() {},
  f04_mark(t) { const f = t + 288, e = 488;
    cap('PurpleHat Events', 'S', 62, 1106, f, 376, e); cap('We compose experiences.', 'M', 43, 1164, f, 386, e);
    cap('Telangana Formation Day', 'S', 58, 582, f, 398, e); cap('Proudly from Hyderabad.', 'M', 43, 642, f, 408, e);
    cta(f - 424, ['Who puts on', 'your big day?'], { y: 1250, px: 64, yb: 1450, at: 22, press: 40, out: 64 }) },
};
const CK = [[0, 342], [30, 344], [96, 366], [110, 370], [208, 504], [264, 505], [330, 715], [350, 742], [404, 1050], [440, 1124], [486, 1258], [511, 1782]];
const clock = f => { for (let i = 1; i < CK.length; i++) if (f <= CK[i][0]) return mix(CK[i - 1][1], CK[i][1], ramp(f, CK[i - 1][0], CK[i][0])); return 342 };
function over(f) {
  g.font = PF; const m = Math.floor(clock(f) + .001) % 1440, h = Math.floor(m / 60), S = (h % 12 || 12) + ':' + String(m % 60).padStart(2, '0'), P = h < 12 ? ' am' : ' pm', D = Math.max(...'0123456789'.split('').map(d => g.measureText(d).width)), cw = g.measureText(':').width, W0 = (S.length - 1) * D + cw, W1 = Math.max(g.measureText(' am').width, g.measureText(' pm').width);
  pill(W0 + W1, 1, f < 166 || f > 499 ? IND : BLU, (x, y) => { let q = x; for (const c of S) { const w = c === ':' ? cw : D; g.fillText(c, q + (w - g.measureText(c).width) / 2, c === ':' ? y - 2 : y); q += w } g.fillText(P, q, y) });
}
