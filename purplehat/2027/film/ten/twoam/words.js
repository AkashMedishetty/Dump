// "2 a.m." The captions: who speaks stands in a small blue pill, the words come in the rhythm of speech. Place and time in the pill at the top left. At the end the name under the mark.
const FS = 172, STAY = ' ', GAP = '', act = {}, NAMEAT = {};
// who, from, until, lines; each word with the frame at which it is said
const SAY = [
  ['Client', 57, 109, [[['Can', 59], ['we', 63], ['change', 67.5]], [['the', 72], ['backdrop', 77], ['font?', 85]]]],
  ['Client', 110, 143, [[['To', 112], ['the', 116], ['nice', 121], ['one.', 126]]]],
  ['PurpleHat', 152, 176, [[['PurpleHat.', 153]]], 1440],
  ['Client', 361, 385, [[['Hmm.', 363]]]],
  ['Client', 387, 438, [[['Can', 389], ['we', 393], ['try', 397]], [['the', 401], ['old', 406], ['one?', 412]]]],
  ['PurpleHat', 449, 490, [[['We', 451], ['keep', 454]], [['the', 457], ['old', 459], ['one.', 462]]]],
  ['PurpleHat', 494, 522, [[['Always.', 495]]]]];
const CS = 84, CF = CS + 'px S', BASE = 1396;
function caption([who, a, b, L, base], f) {
  if (f < a || f >= b) return; const n = L.length, LEAD = a > 300 ? 96 : 100, GAP_ = a > 300 ? 70 : 84, out = 1 - smooth(ramp(f, b - 4, b)), y1 = (base || (a > 300 && a < 490 ? 1365 : BASE)) - (n - 1) * LEAD; g.save(); g.globalAlpha = out;
  const k = back(ramp(f, a, a + 5), 1.4); g.save(); g.font = '36px S'; const w = g.measureText(who).width, x = PX, y = y1 - CS - GAP_; g.globalCompositeOperation = 'source-over'; g.translate(x, y + 30); g.scale(k, k); g.translate(-x, -y - 30); g.fillStyle = BLU; g.beginPath(); g.roundRect(x, y, w + 52, 62, 31); g.fill(); g.fillStyle = WHI; g.fillText(who, x + 26, y + 43); g.restore();
  g.font = CF; g.fillStyle = RED; L.forEach((l, i) => { let x = PX; l.forEach(([s, t]) => { const u = out3(ramp(f, t - 1, t + 3)); if (u > 0) { g.globalAlpha = out * u; g.fillText(s, x, y1 + i * LEAD + 16 * (1 - u)) } x += g.measureText(s + ' ').width }) }); g.restore() }
// the time: it stands, and in the rush it runs
const minutes = f => f < 220 ? 124 : f < 330 ? 124 + 68 * ramp(f, 220, 330) : 192;
function time(f, k) { const m = Math.floor(minutes(f)), s = `${Math.floor(m / 60)}:${String(m % 60).padStart(2, '0')} AM`; g.font = PF; pill(g.measureText(s).width, k, BLU, (x, y) => g.fillText(s, x, y)) }
function over(f) {
  const back_ = f > 692, k = f < 484 ? 1 + .10 * kick(f, 352, 4) * cos((f - 352) * .9) : f < 704 && back_ ? back(ramp(f, 693, 701), 1.4) : 1 - smooth(ramp(f, 484, 492)); if (back_) time(0, k); else if (f < 492) time(f, k);
  SAY.forEach(c => caption(c, f));
  if (f >= 552 && f < 662) { const o = 1 - smooth(ramp(f, 655, 661)); g.save(); g.fillStyle = RED; g.textAlign = 'center'; [['PurpleHat Events', '68px S', 1176, 554], ['We compose experiences.', '46px M', 1254, 562]].forEach(([s, ft, y, t]) => { const u = out3(ramp(f, t, t + 7)); if (u <= 0) return; g.globalAlpha = o * u; g.font = ft; g.fillText(s, 540, y + 22 * (1 - u)) }); g.restore(); cta(f - 583, ['Who picks up', 'at 2 a.m.?'], { y: 470, yb: 1396, press: 44, out: 78 }) } }
