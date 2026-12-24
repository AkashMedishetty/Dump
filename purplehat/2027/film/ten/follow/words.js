// "Follow your dot." Captions like good subtitles; the pill says what this is; at the end a question.
const FS = 84, STAY = '', GAP = '', C1 = 1392, LEAD = 98;
function cap(L, f, a, b, step = 4, y = C1, px = 84) {
  if (f < a || f >= b) return; const out = smooth(ramp(f, b - 5, b)); let n = 0;
  L.forEach((s, i) => { g.font = px + 'px S'; let x = 90; const yy = y - (L.length - 1 - i) * LEAD; s.split(' ').forEach(w => { const u = out3(ramp(f, a + n * step, a + n * step + 6)); n++; g.save(); g.font = px + 'px S'; g.fillStyle = RED; g.globalAlpha = u * (1 - out); g.fillText(w, x, yy + 16 * (1 - u)); g.restore(); g.font = px + 'px S'; x += g.measureText(w + ' ').width }) })
}
const act = {};
function line(s, face, px, y, f, a, b, col) { if (f < a || f >= b) return; const o = 1 - smooth(ramp(f, b - 6, b)); g.save(); g.font = px + 'px ' + face; const w = g.measureText(s).width; g.fillStyle = col; [...s].forEach((c, i) => { const u = out3(ramp(f, a + i * .7, a + i * .7 + 7)); g.globalAlpha = u * o; g.fillText(c, 540 - w / 2 + g.measureText(s.slice(0, i)).width, y + 18 * (1 - u)) }); g.restore() }
function over(f, s, t) {
  cap(['Follow', 'your dot.'], f, 48, 112, 6);
  cap(['Everybody gets', 'their own.'], f, 168, 212, 5);
  cap(['Coffee', 'included.'], f, 288, 310, 3);
  cap(['Row C,', 'seat 14.'], f, 372, 394, 3);
  cap(['40 seconds', 'early.'], f, 397, 426, 3);
  line('PurpleHat Events', 'X', 70, 1176, f, 446, 548, WHI); line('We compose experiences.', 'M', 46, 1248, f, 456, 548, WHI);
  cta(f - 478, ['Who shows', 'them the way?'], { y: 420, px: 88, yb: 1392, at: 14, press: 38, out: 66, col: WHI });
  if (f >= 6 && f < 474) { const T = 'Concept study', k = back(ramp(f, 6, 14), 1.5) * (1 - smooth(ramp(f, 464, 472))); g.font = PF; pill(g.measureText(T).width, k, s === 'd05_mark' || s === 'd03_coffee' && t > 60 ? BLU : IND, (x, y) => g.fillText(T, x, y)) }
}
