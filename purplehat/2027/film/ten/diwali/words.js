// "It starts with one." One sentence over the whole wave; the pill counts the lights; at the end the wish, the name, the quiet question.
const FS = 96, STAY = '', GAP = '', PXC_ = 88, C1 = 1392, LEADC = 102;

function cap(L, f, a, b, step = 5, y = C1, px = PXC_) {
  if (f < a || f >= b) return; const out = smooth(ramp(f, b - 5, b)); let n = 0;
  L.forEach((s, i) => { g.font = px + 'px S'; let x = 90; const yy = y - (L.length - 1 - i) * LEADC; s.split(' ').forEach(w => { const u = out3(ramp(f, a + n * step, a + n * step + 7)); n++; g.save(); g.font = px + 'px S'; g.fillStyle = RED; g.globalAlpha = u * (1 - out); g.fillText(w, x, yy + 16 * (1 - u)); g.restore(); g.font = px + 'px S'; x += g.measureText(w + ' ').width }) })
}
const act = {};
const N = [[12, '1 light'], [72, '2'], [84, '4'], [102, '64'], [120, '256'], [136, '1,024'], [150, '4,096'], [286, 'Hyderabad']];
function over(f, s, t) {
  cap(['It starts', 'with one.'], f, 10, 70);
  cap(['A room', 'full of light'], f, 186, 256); cap(['starts', 'with one.'], f, 288, 348);
  if (f >= 376 && f < 502) { const o = 1 - smooth(ramp(f, 488, 500)), P = (s, a, y, px, face, col) => { const u = out3(ramp(f, a, a + 11)); if (u <= 0) return; g.save(); g.font = px + 'px ' + face; g.textAlign = 'center'; g.fillStyle = col; g.globalAlpha = u * o; g.fillText(s, 540, y + 18 * (1 - u)); g.restore() };
    P('Happy Diwali.', 378, 372, 104, 'X', RED); P('PurpleHat Events', 394, 1012, 74, 'S', RED); P('We compose experiences.', 402, 1084, 50, 'M', GRN) }
  cta(f - 420, ['Who lights', 'your evening?'], { y: 1214, px: 66, yb: 1414, at: 18, press: 45, out: 80 });
  if (f >= 12 && f < 366) { const k = back(ramp(f, 12, 20), 1.5) * (1 - smooth(ramp(f, 354, 362))); let i = 0; while (i < N.length - 1 && f >= N[i + 1][0]) i++; g.font = PF; const wd = q => g.measureText(q).width, u = i ? out3(ramp(f, N[i][0], N[i][0] + 6)) : 1, w = i ? mix(wd(N[i - 1][1]), wd(N[i][1]), u) : wd(N[0][1]), H = PH * .85; pill(Math.max(w, 24), k * (1 + .10 * (i ? kick(f, N[i][0], 3) : 0)), BLU, (x, y) => { g.fillText(N[i][1], x, y + H * (1 - u)); if (u < 1) g.fillText(N[i - 1][1], x, y - H * u) }) }
}
