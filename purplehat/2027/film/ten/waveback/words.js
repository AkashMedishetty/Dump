// "Hello, wall." Every letter turns on an axle of its own, like the discs, with a small ring at the stop.
const FS = 128, STAY = '', GAP = ' ';
const turn = (t, a) => { const u = clamp((t - a) / 4); if (u <= 0) return 0; if (u < 1) return Math.pow(u, 1.6); const y = t - a - 4; return 1 - .10 * Math.abs(sin(PI * y / 2.3)) * exp(-y / 1.5) };          // 0 edge on .. 1 facing us
function line(s, x, y, px, f, a, b, st = 1.1) { [...s].forEach((c, i) => { const i_ = turn(f, a + i * st), o_ = 1 - clamp((f - b - i * .7) / 3.2); const k = i_ * o_; if (k > .02 && c !== ' ') letter(c, x + wid(s.slice(0, i), X(px)), y, px, { sy: k, py: 1 }) }) }
function mid(s, face, px, y, f, a, b, st = .8, col = IND) { g.save(); g.font = `${px}px ${face}`; g.textAlign = 'left'; g.fillStyle = col; const w = g.measureText(s).width, x0 = 540 - w / 2;[...s].forEach((c, i) => { const k = turn(f, a + i * st) * (1 - clamp((f - b - i * .4) / 3)); if (k <= .02) return; g.save(); g.translate(x0 + g.measureText(s.slice(0, i)).width, y - px * .34); g.scale(1, k); g.fillText(c, 0, px * .34); g.restore() }); g.restore() }
const act = {};
function over(f) {
  line('Hello, wall.', 90, 1392, FS, f < 200 ? f + 504 : f, 476, 504 + 40, 1.1);
  line('It sees you.', 90, 1392, FS, f, 80, 116);
  line('It answers.', 90, 1392, FS, f, 126, 162);
  line('Sometimes', 90, 1262, FS, f, 182, 230); line('it starts.', 90, 1392, FS, f, 192, 233);
  mid('PurpleHat Events', 'S', 66, 1112, f, 354, 461); mid('We compose experiences.', 'M', 50, 1184, f, 362, 462, .6);
  cta(f - 396, ['Who builds', 'a wall that waves?'], { px: 78, y: 424, yb: 1350, at: 16, press: 36, out: 70, bf: IND, bt: WHI });
  const s = 'Concept study', k = back(ramp(f, 40, 47), 1.6) * (1 - smooth(ramp(f, 464, 470))); if (k > 0) { g.font = PF; pill(g.measureText(s).width, k, f >= 256 && f < 345 ? IND : BLU, (x, y) => g.fillText(s, x, y)) }
}
