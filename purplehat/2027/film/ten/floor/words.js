// "The floor that answers." The lines of the film shine in the floor itself (3D). Drawn here: the pill, the name, the question and the button.
const FS = 100, STAY = '', GAP = '', act = {}, L1 = 'Concept study', L2 = ' · Experiential tech';
function over(f) {
  g.font = PF; const w1 = g.measureText(L1).width, w2 = g.measureText(L2).width, u = smooth(ramp(f, 398, 408)) * (1 - smooth(ramp(f, 498, 508)));
  pill(w1 + w2 * u, 1, IND, (x, y) => { g.fillText(L1, x, y); if (u > 0) { g.save(); g.beginPath(); g.rect(x + w1, y - 60, w2 * u, 90); g.clip(); g.fillText(L2, x + w1, y); g.restore() } });
  if (f >= 396 && f < 494) { const o = 1 - smooth(ramp(f, 484, 492)), a = out3(ramp(f, 398, 409)), b = out3(ramp(f, 405, 416)); g.save(); g.textAlign = 'center'; g.fillStyle = RED; g.globalAlpha = a * o; g.font = '76px S'; g.fillText('PurpleHat Events', 540, 1064 + 18 * (1 - a)); g.globalAlpha = b * o; g.font = '52px S'; g.fillText('We compose experiences.', 540, 1142 + 14 * (1 - b)); g.restore() }
  cta(f - 420, ['Who builds', 'a floor like this?'], { y: 424, px: 84, yb: 1312, at: 20, press: 36, out: 72 }) }
