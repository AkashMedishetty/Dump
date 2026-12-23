// "Handed back." A story: one quiet sentence at a time, at the left, and a clock in the pill that runs through the night.
const FS = 120, STAY = '', GAP = '', XL = 90, YL = 1300, LHT = 132;
// a sentence of one or two lines; every word comes up out of its line and goes back down into it
function line(q, t, a, b, o = {}) { const { px = 120, y = YL, x = XL } = o; if (t < a || t > b) return; let n = 0; const out = i => in3(ramp(t, b - 8 + i * .8, b - 2 + i * .5));
  q.forEach((s, j) => { let X0_ = x; const yy = y + j * LHT * px / 120; for (const w of s.split(' ')) { const u = out5(ramp(t, a + n * 2.6, a + n * 2.6 + 9)), d = out(n); g.save(); g.beginPath(); g.rect(0, yy - px * 1.0, 1080, px * 1.30); g.clip(); if (o.act) o.act(w, X0_, yy, px, n, u, d); else word(w, X0_, yy + (1 - u + d) * px * 1.2, px, () => ({})); g.restore(); X0_ += wid(w + ' ', X(px)); n++ } }) }
const act = {
  s01_last(t) { line(['The best part', 'is over.'], t, 38, 999, { px: 112, y: 1380 }) },
  s02_down(t) {
    if (t < 26) line(['The best part', 'is over.'], t + 60, 38, 74, { px: 112, y: 1380 });
    const f = t + 60; line(['This is', 'the other part.'], f, 142, 214, { px: 102 });
  },
  s03_empty(t) { line(['Nobody', 'will see it.'], t + 300, 346, 400) },
  s04_dot(t) { line(['Almost', 'forgot.'], t + 400, 410, 442) },
  s05_mark(t) { line(['Handed back.'], t, 6, 44, { px: 118, y: 1330 });
    say('PurpleHat Events', 'S', 62, 1100, t, 16, 104); say('We compose experiences.', 'M', 46, 1178, t, 24, 104);
    cta(t - 45, ['Who leaves it', 'as they found it?'], { y: 398, px: 84, yb: 1330, at: 18, press: 35, out: 58 }) },
};
// 23:10 to 04:00
const clock = f => { const u = ramp(f, 60, 452), m = 1390 + Math.floor(clamp(u) * 58 + 1e-6) * 5, q = m % 1440; return [Math.floor(q / 60), q % 60].map(v => String(v).padStart(2, '0')) };
function over(f, s, t) {
  const k = back(ramp(f, 6, 13), 1.6) * (1 - in3(ramp(f, 556, 563))) * (1 + .10 * kick(f, 460, 3.5) * cos((f - 460) * .8)); if (k <= 0) return; g.font = PF; const W = Math.max(...'0123456789'.split('').map(d => g.measureText(d).width)), c = g.measureText(':').width, tick = back(ramp(f, 463, 469), 2.2), w = 4 * W + c;
  pill(w + 52 * clamp(tick), k, IND, (x, y) => { const [h, m] = clock(f), put = (d, i) => g.fillText(d, x + i * W + (i > 1 ? c : 0) + (W - g.measureText(d).width) / 2, y); [...h, ...m].forEach(put); g.fillText(':', x + 2 * W, y - 3); if (tick > 0) { g.strokeStyle = WHI; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round'; g.setLineDash([62 * clamp(tick), 300]); g.beginPath(); g.moveTo(x + w + 19, y - 14); g.lineTo(x + w + 30, y - 3); g.lineTo(x + w + 51, y - 28); g.stroke(); g.setLineDash([]) } }) }
