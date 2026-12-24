// "Who should you meet?" Every word hangs from a nail of its own and swings until it is still, like the badges.
const FS = 112, STAY = '', GAP = '', act = {}, L1 = 'Concept study', L2 = ' · Experiential tech';
function hung(lines, f, a, b, o = {}) {
  const { px = FS, y0 = 1440, lh = 1.12, st = 3.2, no = 0 } = o; if (f < a || f >= b) return; let k = 0;
  lines.forEach((l, j) => { let x = 90; const y = y0 - (lines.length - 1 - j) * px * lh; l.split(' ').forEach(w => { const d = f - a - k * st, e = f - (b - 6) - k * .3, W = wid(w, X(px)); if (d > 0) { const u = out3(d / 4), v = clamp(e / 5), r = 8 * (k % 2 ? -1 : 1) * exp(-d / 6) * cos(d * .46); g.save(); g.globalAlpha = clamp(d / 2.5) * (1 - v); g.translate(x + W / 2, y - px * 1.9 - 34 * (1 - u) + 46 * v * v); g.rotate(r * PI / 180); g.fillStyle = RED; g.font = X(px); g.fillText(w, -W / 2, px * 1.9); g.restore() } x += wid(w + ' ', X(px)); k++ }) });
  if (no) { const s = back(ramp(f, a, a + 7), 1.8) * (1 - smooth(ramp(f, b - 6, b))), y = y0 - lines.length * px * lh - 14; if (s > .01) { g.save(); g.globalCompositeOperation = 'source-over'; g.translate(90 + 36, y - 12); g.scale(s, s); g.fillStyle = WHI; g.beginPath(); g.arc(0, 0, 36, 0, 7); g.fill(); g.fillStyle = IND; g.font = '46px X'; g.textAlign = 'center'; g.fillText(no, 0, 16); g.restore() } }
}
function over(f) {
  hung(['Who should', 'you meet?'], f < 100 ? f + 520 : f, 503, 520 + 47, { st: 2.6 });
  hung(['Say what', 'you like.'], f, 53, 91, { no: 1, st: 2.6 }); hung(['The wall looks.'], f, 97, 152, { no: 2, px: 104 }); hung(['You meet.'], f, 199, 242, { no: 3 });
  hung(['It was the one', 'next to you.'], f, 309, 367, { px: 104, st: 2.8 });
  g.font = PF; const w1 = g.measureText(L1).width, w2 = g.measureText(L2).width, u = smooth(ramp(f, 396, 406)) * (1 - smooth(ramp(f, 488, 498)));
  pill(w1 + w2 * u, 1, IND, (x, y) => { g.fillText(L1, x, y); if (u > 0) { g.save(); g.beginPath(); g.rect(x + w1, y - 60, w2 * u, 90); g.clip(); g.fillText(L2, x + w1, y); g.restore() } });
  if (f >= 384 && f < 494) { const o = 1 - smooth(ramp(f, 484, 491)), a = out3(ramp(f, 386, 397)), b = out3(ramp(f, 393, 404)); g.save(); g.textAlign = 'center'; g.fillStyle = RED; g.globalAlpha = a * o; g.font = '76px S'; g.fillText('PurpleHat Events', 540, 1048 + 18 * (1 - a)); g.globalAlpha = b * o; g.font = '52px S'; g.fillText('We compose experiences.', 540, 1126 + 14 * (1 - b)); g.restore() }
  cta(f - 416, ['Who introduces', 'your guests?'], { y: 404, px: 82, yb: 1300, at: 16, press: 39, out: 75 });
}
