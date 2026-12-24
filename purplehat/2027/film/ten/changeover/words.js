// "Same room, 15 minutes later.": dry captions under the cup, and a countdown in the pill that runs as fast as the lens.
const FS = 120, STAY = '', GAP = '', XL = 90;
// a sentence of one or two lines; every word comes up out of its line and goes back down into it
function line(q, t, a, b, o = {}) { const { px = 110, y = 1440, x = XL, lh = 1.08, gap = 2.6 } = o; if (t < a || t > b) return; let n = 0; const out = i => in3(ramp(t, b - 8 + i * .8, b - 2 + i * .5));
  q.forEach((s, j) => { let X0_ = x; const yy = y + j * px * lh; for (const w of s.split(' ')) { const u = out5(ramp(t, a + n * gap, a + n * gap + 9)), d = out(n); g.save(); g.beginPath(); g.rect(0, yy - px * 1.0, 1080, px * 1.30); g.clip(); word(w, X0_, yy + (1 - u + d) * px * 1.2, px, () => ({})); g.restore(); X0_ += wid(w + ' ', X(px)); n++ } }) }
const act = {
  c01_cup(t) { line(['Coffee break.'], t, 5, 58, { px: 106 }) },
  c02_change(t) { line(['Back in', '15 minutes.'], t, 5, 64, { px: 106, y: 1376 }) },
  c03_still(t) { line(['Same room.'], t, 20, 78, { px: 120 }) },
  c04_mark(t) {
    line(['Did something', 'happen?'], t, 16, 47, { px: 98, y: 1316, gap: 4 }); line(['No.'], t, 49, 76, { px: 150, y: 1400 });
    say('PurpleHat Events', 'S', 62, 1096, t, 58, 151); say('We compose experiences.', 'M', 46, 1172, t, 64, 151);
    cta(t - 82, ['Who turns', 'your room round?'], { y: 322, px: 78, yb: 1330, at: 18, press: 38, out: 70 }) },
};
// 15:00 to 00:00: slowly at first, then it races
const left = f => Math.round(900 * (1 - (.18 * clamp((f - 60) / 260) + .82 * Math.pow(clamp((f - 60) / 260), 1.9))));
function over(f, s, t) {
  const on = f < 500 ? 1 - in3(ramp(f, 404, 411)) : back(ramp(f, 581, 588), 1.6), k = on * (1 + .10 * kick(f, 320, 3.5) * cos((f - 320) * .8)); if (k <= 0) return; g.font = PF; const T = 'Break ends in ', W = Math.max(...'0123456789'.split('').map(d => g.measureText(d).width)), c = g.measureText(':').width, l = g.measureText(T).width, w = l + 4 * W + c;
  pill(w, k, IND, (x, y) => { g.fillText(T, x, y); const q = f > 500 ? 900 : left(f), m = String(Math.floor(q / 60)).padStart(2, '0') + String(q % 60).padStart(2, '0'); [...m].forEach((d, i) => g.fillText(d, x + l + i * W + (i > 1 ? c : 0) + (W - g.measureText(d).width) / 2, y)); g.fillText(':', x + l + 2 * W, y - 3) }) }
