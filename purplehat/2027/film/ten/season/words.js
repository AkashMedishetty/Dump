// "Lanyards on holiday." Four captions, set like good subtitles, and the greeting under the mark.
const FS = 74, STAY = '', GAP = '';
function cap(t, a, b, lines, y0 = 1400, px = 76) {              // each word comes up in the rhythm of speech, all go together
  const o = 1 - smooth(ramp(t, b - 5, b)); if (t < a || o <= 0) return; g.save(); g.font = px + 'px S'; g.fillStyle = RED; let k = 0;
  lines.forEach((l, j) => { const w = g.measureText(l).width, y = y0 - (lines.length - 1 - j) * px * 1.16; let x = 540 - w / 2; l.split(' ').forEach(s => { const u = out3(ramp(t, a + k * 3.2, a + 6 + k * 3.2)); k++; g.globalAlpha = o * u; g.fillText(s, x, y + 26 * (1 - u)); x += g.measureText(s + ' ').width }) }); g.restore() }
const act = {
  s01_box(t) { cap(t, 1, 30, ['Last day of work.']) },
  s02_climb(t) { cap(t, 11, 56, ['Everybody out.']) },
  s03_tree(t) { cap(t, 5, 43, ['Best row they', 'ever stood in.'], 1492) },
  s05_mark(t) { const f = t + 364, o = 1 - smooth(ramp(f, 423, 428)); g.save(); g.globalAlpha = o;
    say('PurpleHat Events', 'S', 74, 1112, f, 375, 433); say('We compose experiences.', 'M', 50, 1192, f, 381, 433); g.restore(); cap(f, 370, 428, ["Season's greetings.", 'See you in 2028.'], 1430, 66) },
};
function over(f, s, t) { if (f < 5 || f > 436) return; const k = back(ramp(f, 5, 12), 1.6) * (1 - smooth(ramp(f, 423, 429))); g.font = PF; const h = '24 December', w = g.measureText(h).width; pill(w, k, s === 's05_mark' || s === 's04_top' ? IND : BLU, (x, y) => g.fillText(h, x, y)) }
