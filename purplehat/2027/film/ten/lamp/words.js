// "The lamp." Small dry captions, one thought at a time, in the rhythm of speech; the clock of the opening at the top left.
const FS = 84, STAY = '', GAP = '', PXC_ = 84, C1 = 1392, LEADC = 98;
// a caption: lines, from, until; the words come one after the other (step: frames from word to word)
function cap(L, f, a, b, step = 4, y = C1, px = PXC_, cx = 0) {
  if (f < a || f >= b) return; const out = smooth(ramp(f, b - 5, b)); g.font = px + 'px S'; let n = 0;
  L.forEach((s, i) => { let x = cx ? cx - g.measureText(s).width / 2 : 90; const yy = y - (L.length - 1 - i) * LEADC; s.split(' ').forEach(w => { const u = out3(ramp(f, a + n * step, a + n * step + 6)); n++; g.save(); g.font = px + 'px S'; g.fillStyle = RED; g.globalAlpha = u * (1 - out); g.fillText(w, x, yy + 16 * (1 - u)); g.restore(); g.font = px + 'px S'; x += g.measureText(w + ' ').width }) })
}
const act = {};
const CLOCK = [[14, '10:00'], [64, '10:01'], [98, '10:02'], [168, '10:03'], [252, '10:04'], [300, '10:05'], [396, '10:06'], [440, '10:07']];
function over(f, s, t) {
  cap(['Match 1.'], f, 24, 56); cap(['Match 2.'], f, 59, 84); cap(['The candle.'], f, 92, 134);
  cap(['300 guests.'], f, 162, 206); cap(['5 cold', 'wicks.'], f, 254, 293);
  cap(['Nobody saw that.'], f, 440, 472, 4); cap(["That's the job."], f, 480, 517, 4);
  if (f >= 648 && f < 772) { const o = 1 - smooth(ramp(f, 757, 768)), u = out3(ramp(f, 648, 659)); g.save(); g.fillStyle = RED; g.globalAlpha = u * o; g.font = '74px S'; g.textAlign = 'center'; g.fillText('PurpleHat Events', 540, 1192 + 18 * (1 - u)); const v = out3(ramp(f, 656, 667)); g.globalAlpha = v * o; g.fillStyle = GRN; g.font = '50px M'; g.fillText('We compose experiences.', 540, 1266 + 14 * (1 - v)); g.restore() }
  cta(f - 672, ['Who keeps', 'your lamp lit?'], { y: 396, px: 84, yb: 1398, at: 16, press: 42, out: 92 });
  if (f >= 10 && f < 536) { const k = back(ramp(f, 10, 18), 1.5) * (1 - smooth(ramp(f, 524, 532))); let i = 0; while (i < CLOCK.length - 1 && f >= CLOCK[i + 1][0]) i++; const u = i ? out3(ramp(f, CLOCK[i][0], CLOCK[i][0] + 5)) : 1, H = PH * .85; g.font = PF; const a = 'The opening, ', wa = g.measureText(a).width, w = wa + g.measureText('10:00').width; pill(w, k, BLU, (x, y) => { g.fillText(a + '10:0', x, y); const x2 = x + wa + g.measureText('10:0').width; g.fillText(CLOCK[i][1].slice(-1), x2, y + H * (1 - u)); if (u < 1) g.fillText(CLOCK[i - 1][1].slice(-1), x2, y - H * u) }) }
}
