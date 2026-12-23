// "On a break." An investigation in few words. The time at the top left: 11:15, 11:16, 11:17 ... and at 11:30 everybody is back.
const FS = 172, STAY = ' ', GAP = '', act = {}, NAMEAT = {}, CS = 84, CF = CS + 'px S', LEAD = 98;
const WHO = [['Cup 3', 'Suspect', 195, 263, 1190], ['The tea urn', 'Witness', 267, 323, 1128]];
// from, until, baseline of the first line, lines, each word with the frame at which it falls; size
const SAID = [
  [14, 41, 1400, [[['300', 15], ['delegates.', 20]]]], [43, 71, 1420, [[['Gone.', 44]]], 150],
  [74, 119, 1440, [[['One', 76], ['clue.', 82]]]],
  [122, 160, 1326, [[['Five', 123], ['suspects.', 129]]]], [164, 191, 1390, [[['All', 165], ['still', 169], ['warm.', 174]]]],
  [199, 263, 1352, [[['We', 200], ['were', 206]], [['on', 212], ['a', 215], ['break.', 218]]]],
  [271, 323, 1290, [[['They', 272], ['were', 277]], [['on', 282], ['a', 285], ['break.', 288]]]],
  [330, 395, 1372, [[['Best', 332], ['session', 338]], [['of', 345], ['the', 348], ['day.', 352]]]],
  [452, 479, 1420, [[['All', 453], ['300.', 459]]], 130]];
function said([a, b, y0, L, px = CS], f) { if (f < a || f >= b) return; const out = 1 - smooth(ramp(f, b - 3, b)); g.save(); g.font = px + 'px ' + (px > 100 ? 'X' : 'S'); g.fillStyle = RED; L.forEach((l, i) => { let x = PX; l.forEach(([s, t]) => { const u = out3(ramp(f, t - 1, t + 3)); if (u > 0) { g.globalAlpha = out * u; g.fillText(s, x, y0 + i * LEAD + 16 * (1 - u)) } x += g.measureText(s + ' ').width }) }); g.restore() }
function who([n, job, a, b, y], f) { if (f < a || f >= b) return; const k = back(ramp(f, a, a + 5), 1.4), u = out3(ramp(f, a + 4, a + 10)); g.save(); g.font = '40px S'; const w = g.measureText(n).width + 56, x = PX; g.globalCompositeOperation = 'source-over'; g.save(); g.translate(x, y + 33); g.scale(k, k); g.translate(-x, -y - 33); g.fillStyle = WHI; g.beginPath(); g.roundRect(x, y, w, 68, 34); g.fill(); g.fillStyle = BLU; g.fillText(n, x + 28, y + 47); g.restore(); g.globalAlpha = u; g.font = '40px M'; g.fillStyle = RED; g.fillText(job, x + w + 24 - 14 * (1 - u), y + 47); g.restore() }
const clock = f => f < 72 ? '11:15 AM' : f < 120 ? '11:16 AM' : f < 192 ? '11:18 AM' : f < 264 ? '11:21 AM' : f < 324 ? '11:24 AM' : f < 404 ? '11:29 AM' : '11:30 AM';
function over(f) {
  if (f < 480) { const s = clock(f), h = [72, 120, 192, 264, 324, 404].reduce((v, t) => v + (f >= t ? kick(f, t, 3) * cos((f - t) * 1.0) : 0), 0); g.font = PF; pill(g.measureText(s).width, 1 + .08 * h, WHI, (x, y) => g.fillText(s, x, y)) }
  WHO.forEach(w => who(w, f)); SAID.forEach(s => said(s, f));
  if (f >= 480) { const t = f - 480; say('PurpleHat Events', 'X', 66, 1040, t, 8, 1e6); say('We compose experiences.', 'S', 42, 1106, t, 13, 1e6); cta(t, ['Who brings', 'them back?'], { y: 440, yb: 1330, at: 16, press: 38 }) } }
