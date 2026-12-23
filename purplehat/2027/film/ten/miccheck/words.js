// "Mic check." Captions: who speaks stands in a small pill, the words come as they are said. Top left: which hall this is.
const FS = 84, STAY = '', GAP = '';
const YB = 1400;
function cap(t, a, b, who, lines, FS = 84, LH = FS * 1.12) {      // lines: [[[word, frame], ...], ...]; from frame a until b
  if (t < a || t >= b) return; const out = smooth(ramp(t, b - 3, b)), n = lines.length, y0 = YB - (n - 1) * LH; g.save(); g.globalAlpha = 1 - out;
  g.font = '36px S'; const w = g.measureText(who).width, k = back(ramp(t, a, a + 4), 1.6), py = y0 - 158; g.save(); g.translate(90, py + 30); g.scale(k, k); g.fillStyle = BLU; g.beginPath(); g.roundRect(0, -30, w + 48, 60, 30); g.fill(); g.fillStyle = WHI; g.globalCompositeOperation = 'source-over'; g.fillText(who, 24, 12); g.restore();
  lines.forEach((L, i) => { let x = 90; g.font = FS + 'px S'; const sp = g.measureText(' ').width; L.forEach(([s, f]) => { g.font = FS + 'px S'; const u = ramp(t, f - .5, f + 3), w = g.measureText(s).width; if (u > 0) { const e = back(u, 2.2); g.save(); g.translate(x + w / 2, y0 + i * LH + 16 * (1 - e)); g.scale(.86 + .14 * e, .86 + .14 * e); g.globalAlpha *= clamp(u * 2); g.fillStyle = RED; g.fillText(s, -w / 2, 0); g.restore() } x += w + sp }) }); g.restore() }
const act = {
  m01_tap(t) { cap(t, 29, 60, 'Crew', [[['Mic', 30], ['check.', 40]]]) },
  m02_one(t) { cap(t, 1, 29, 'Crew', [[['One.', 1]]]) },
  m03_two(t) { cap(t, 0, 34, 'Crew', [[['Two.', 0]]]) },
  m04_dhol(t) { cap(t, 0, 27, 'Crew', [[['Check.', 0]]]) },
  m05_haze(t) { cap(t, 0, 99, 'Crew', [[['Check,', 0]], [['check.', 30]]]) },
  m05b_garland(t) { cap(t + 30, 0, 60, 'Crew', [[['Check,', 0]], [['check.', 30]]]) },
  m07_hush(t) { cap(t, 6, 29, 'Delegate', [[['Sorry…', 6]]]); cap(t, 30, 99, 'Delegate', [[['is', 30], ['this', 35]], [['Hall', 41], ['B?', 48]]]) },
  m08_turn(t) { cap(t + 60, 30, 65, 'Delegate', [[['is', 30], ['this', 35]], [['Hall', 41], ['B?', 48]]]); cap(t, 16, 60, 'Crew', [[['Hall', 17], ['B', 22], ['is', 27]], [['ready', 32], ['too.', 41]]], 72) },
  m10_through(t) {                       // the wall of light, while the lens stands still: the same places as in the 3D set. Then the question; the mark and the name are the answer
    if (t < 68 || t >= 166) return; const o = t <= 90 ? t : 90 + (t - 90) * 36 / 76, K = 1920 / (2 * 1060.5 * .72), XS = [-10.5, -8.44, -6.47, -4.59, -2.8, -1.09, .53, 2.06, 3.51, 4.87, 6.14], i = Math.min(9, Math.floor((o - 66) / 6)), x = 540 - K * mix(XS[i], XS[i + 1], (o - 66 - 6 * i) / 6), Y = z => 960 - (z - 128) * K;
    const u = smooth(ramp(t, 82, 92)) * (1 - smooth(ramp(t, 154, 164))), k = mix(1, .70, u);
    mark(99, x, mix(Y(592), 474, u), 440 * K / 439 * k, WHI); [['PurpleHat Events', 'S', 520.8, 1.247, 405.4, 632], ['We compose experiences.', 'M', 562.2, -.45, 338.3, 706]].forEach(([s, f, w, dx, z, y]) => { g.font = '100px ' + f; const q = 100 * w * K / g.measureText(s).width; g.font = q + 'px ' + f; g.fillStyle = WHI; g.fillText(s, x + dx * K - w * K / 2, mix(Y(z), y, u)) });
    cta(t - 86, ['Who checks', 'your mic?'], { y: 254, px: 70, cx: x, yb: 1216, at: 18, press: 34, out: 72, col: WHI }) },
};
const HALLS = [[0, 'Hall A, 8.55 am'], [560, 'Hall B, 8.55 am'], [600, 'Hall C'], [609, 'Hall D'], [620, 'Hall E'], [630, 'Hall F'], [641, 'Hall G']];
function over(f, s, t) {
  if (f < 6 || f >= 654) return; let i = 0; while (i + 1 < HALLS.length && f >= HALLS[i + 1][0]) i++; const [a, n] = HALLS[i], k = back(ramp(f, 6, 12), 1.6) * (1 - smooth(ramp(f, 647, 653))) * (a > 0 ? 1 + .12 * kick(f, a, 2.2) : 1); g.font = PF; pill(g.measureText(n).width, k, BLU, (x, y) => g.fillText(n, x, y)) }
