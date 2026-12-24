// "Pivot." One word, three times, louder every time; and then once more, quietly, when it means something. The word stands on a label that is stuck like the sofa: it turns about its first corner and bumps.
const FS = 172, STAY = ' ', GAP = '', act = {}, NAMEAT = {};
// from, until, size, baseline, how it turns: [from degrees, to degrees, frame of the bump]
const SHOUT = [[14, 58, 140, 1432, [0, -7, 20]], [68, 95, 182, 1412, [6, -8, 74]], [100, 143, 226, 1392, [-6, 9, 106]]];
function shout([a, b, px, y, [r0, r1, h]], f) { if (f < a || f >= b) return; const u = back(ramp(f, a, a + 6), 1.5), out = 1 - smooth(ramp(f, b - 4, b)), k = f < h ? r0 + (r1 - r0) * in3(ramp(f, h - 6, h)) : r1 + 3.2 * exp(-(f - h) / 3) * cos((f - h) * 1.5), more = f >= 116 && a === 100 ? -17 * out3(ramp(f, 112, 116)) + 15 * out3(ramp(f, 120, 124)) : 0, j = f >= h ? 14 * exp(-(f - h) / 2.2) * sin((f - h) * 2.2) : 0; g.save(); g.translate(PX - 6 + j, y); g.rotate((k + more) * Math.PI / 180); g.scale(u, u); capBox('Pivot.', 0, 0, px, 'X', wid('Pivot.', X(px)), out); g.restore() }
const clock = f => f < 144 ? '9:40 AM' : f < 264 ? '9:41 AM' : '10:00 AM';
function over(f) {
  if (f < 370) { const s = f >= 324 ? '10:01 AM' : clock(f), k = f < 366 ? 1 + .10 * (kick(f, 264, 4) * cos((f - 264) * .9)) : 1 - smooth(ramp(f, 366, 370)); g.font = PF; pill(g.measureText(s).width, k, BLU, (x, y) => g.fillText(s, x, y)) }
  SHOUT.forEach(s => shout(s, f));
  capLines([[['Pivot.', 207]]], f, 206, 236, 1440, 96);                                          // quietly, once
  capLines([[['The', 275], ['keynote', 277]], [['is', 281], ['now', 283], ['a', 285], ['panel.', 287]]], f, 274, 323, 1360);
  capLines([[['Pivot.', 337]]], f, 336, 371, 1440, 96);
  if (f >= 372) { const t = f - 372, o = 1; say('PurpleHat Events', 'X', 66, 1030, t, 16, 1e6); say('We compose experiences.', 'S', 42, 1096, t, 22, 1e6); cta(t, ['Who turns it', 'around by 10?'], { y: 440, yb: 1330, at: 26, press: 52 }) } }
