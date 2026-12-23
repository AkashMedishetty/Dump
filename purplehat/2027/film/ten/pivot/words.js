// "Pivot." One word, three times, louder every time; and then once more, quietly, when it means something. The word itself turns about its first letter and bumps against the edge.
const FS = 172, STAY = ' ', GAP = '', act = {}, NAMEAT = {};
// from, until, size, baseline, how it turns: [from degrees, to degrees, frame of the bump]
const SHOUT = [[14, 58, 150, 1440, [0, -7, 20]], [68, 95, 210, 1420, [6, -8, 74]], [100, 143, 268, 1440, [-6, 9, 106]]];
function shout([a, b, px, y, [r0, r1, h]], f) { if (f < a || f >= b) return; const u = back(ramp(f, a, a + 6), 1.5), out = 1 - smooth(ramp(f, b - 4, b)), k = f < h ? r0 + (r1 - r0) * in3(ramp(f, h - 6, h)) : r1 + 3.2 * exp(-(f - h) / 3) * cos((f - h) * 1.5), more = f >= 116 && a === 100 ? -17 * out3(ramp(f, 112, 116)) + 15 * out3(ramp(f, 120, 124)) : 0, j = f >= h ? 14 * exp(-(f - h) / 2.2) * sin((f - h) * 2.2) : 0; g.save(); g.globalAlpha = out; g.translate(PX - 6 + j, y); g.rotate((k + more) * Math.PI / 180); g.scale(u, u); g.font = px + 'px X'; g.fillStyle = RED; g.fillText('Pivot.', 0, 0); g.restore() }
const clock = f => f < 144 ? '9:40 AM' : f < 264 ? '9:41 AM' : '10:00 AM';
function line_(s, px, y, t, a, b, col = RED) { const u = out3(ramp(t, a, a + 5)), o = 1 - smooth(ramp(t, b - 4, b)); if (u <= 0 || o <= 0) return; g.save(); g.globalAlpha = u * o; g.font = px + 'px S'; g.fillStyle = col; g.fillText(s, PX, y + 16 * (1 - u)); g.restore() }
function over(f) {
  if (f < 370) { const s = f >= 324 ? '10:01 AM' : clock(f), k = f < 366 ? 1 + .10 * (kick(f, 264, 4) * cos((f - 264) * .9)) : 1 - smooth(ramp(f, 366, 370)); g.font = PF; pill(g.measureText(s).width, k, BLU, (x, y) => g.fillText(s, x, y)) }
  SHOUT.forEach(s => shout(s, f));
  line_('Pivot.', 96, 1440, f, 206, 236);                                                       // quietly, once
  line_('The keynote', 78, 1390, f, 274, 323); line_('is now a panel.', 78, 1482, f, 280, 323);
  line_('Pivot.', 96, 1440, f, 336, 371);
  if (f >= 372) { const t = f - 372, o = 1; say('PurpleHat Events', 'X', 66, 1030, t, 16, 1e6); say('We compose experiences.', 'S', 42, 1096, t, 22, 1e6); cta(t, ['Who turns it', 'around by 10?'], { y: 440, yb: 1330, at: 26, press: 52 }) } }
