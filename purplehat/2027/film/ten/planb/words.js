// "Plan B is a plan." Few words, set like good subtitles; the pill counts down to the rain while nobody hurries.
const FS = 84, STAY = '', GAP = '';
function cap(t, a, b, lines, y0 = 1400, px = 84, col = RED, step = 3.2, cx = 540) {
  const o = 1 - smooth(ramp(t, b - 5, b)); if (t < a || o <= 0) return; g.save(); g.font = px + 'px S'; g.fillStyle = col; let k = 0;
  lines.forEach((l, j) => { const w = g.measureText(l).width, y = y0 - (lines.length - 1 - j) * px * 1.16; let x = cx - w / 2; l.split(' ').forEach(s => { const u = out3(ramp(t, a + k * step, a + 6 + k * step)); k++; g.globalAlpha = o * u; g.fillText(s, x, y + 26 * (1 - u)); x += g.measureText(s + ' ').width }) }); g.restore() }
const act = {
  p01_drop(t) { cap(t, 26, 52, ['Hm.'], 500, 112, RED, 3.2, 792) },
  p02_look(t) { cap(t, 56, 83, ['Plan B.'], 640, 104) },
  p03_march(t) { cap(t, 8, 62, ['Plan B'], 1300, 96); cap(t, 26, 62, ['is a plan.'], 1410, 96) },
  p04_door(t) { cap(t, 52, 82, ['Nobody got wet.'], 1490) },
  p05_mat(t) { cap(t, 6, 40, ['Almost nobody.'], 1470) },
  p06_mark(t) { const f = t + 560, z = 676, o = 1 - smooth(ramp(f, z - 6, z)); g.save(); g.globalAlpha = o; say('PurpleHat Events', 'S', 74, 1040, f, 594, z); say('We compose experiences.', 'M', 50, 1112, f, 600, z); g.restore(); cta(t - 54, ['Who has', 'your plan B?'], { y: 418, yb: 1330, at: 12, press: 30, out: z - 614 }) },
};
function over(f, s, t) {
  if (f < 3 || f > 560) return; const k = back(ramp(f, 3, 11), 1.6) * (1 - smooth(ramp(f, 553, 559))), wet = f >= 392, inn = f >= 540; g.font = PF;
  if (inn) { const h = 'Inside since 1 min'; pill(g.measureText(h).width, k * (1 + .07 * kick(f, 540, 3) * cos((f - 540) * .8)), BLU, (x, y) => g.fillText(h, x, y)); return }
  if (wet) { const h = 'Rain'; pill(g.measureText(h).width, k * (1 + .12 * kick(f, 392, 3) * cos((f - 392) * .8)), BLU, (x, y) => g.fillText(h, x, y)); return }
  const v = f < 140 ? 20 : Math.max(1, 20 - 19 * ramp(f, 140, 388)), n = Math.ceil(v - 1e-6), u = f < 140 ? 0 : smooth(ramp(n - v, .55, 1)), a = 'Rain in ', b = ' min', D = g.measureText('0').width, wa = g.measureText(a).width, W1 = q => g.measureText(String(q)).width, wd = mix(W1(n), W1(Math.max(1, n - 1)), u);
  pill(wa + wd + g.measureText(b).width, k, BLU, (x, y) => { g.fillText(a, x, y); const num = (q, dy) => { const s = String(q); g.fillText(s, x + wa + (wd - g.measureText(s).width) / 2, y + dy) }; num(n, -PH * .8 * u); if (u > 0) num(n - 1, PH * .8 * (1 - u)); g.fillText(b, x + wa + wd, y) }) }
