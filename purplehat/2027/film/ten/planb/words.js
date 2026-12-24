// Captions like good subtitles, and the pill that counts the minutes until the rain.
const FS = 78, STAY = '', GAP = '', act = {};
const LINES = [[34, 69, ['Hm.'], 6], [112, 152, ['Plan B.'], 6], [302, 358, ['Plan B', 'is a plan.'], 5], [398, 433, ['Nobody got wet.'], 5], [472, 504, ['Almost nobody.'], 5]];
function lines(f) {
  for (const [a, b, L, per] of LINES) { if (f < a || f >= b) continue; const out = 1 - smooth(ramp(f, b - 4, b)); let n = 0; g.save();
    L.forEach((s, i) => { const y = 1400 - (L.length - 1 - i) * FS * 1.14; let x = 90; g.font = FS + 'px S'; for (const w of s.split(' ')) { const u = out3(ramp(f, a + n * per, a + n * per + 7)); g.fillStyle = RED; g.globalAlpha = u * out; g.fillText(w, x, y + 16 * (1 - u)); x += g.measureText(w + ' ').width; n++ } }); g.restore() } }
const MIN = [[0, 20], [70, 18], [112, 14], [154, 11], [210, 7], [252, 5], [364, 1], [391, 0]];          // frame, minutes
function mins(f) { for (let i = 1; i < MIN.length; i++) if (f < MIN[i][0]) return mix(MIN[i - 1][1], MIN[i][1], ramp(f, MIN[i - 1][0], MIN[i][0])); return 0 }
function over(f, s, t) {
  lines(f); const k = f >= 656 ? back(ramp(f, 660, 668), 1.3) : f < 526 ? 1 + .10 * kick(f, 392, 3.5) * cos((f - 392) * .8) : 1 - smooth(ramp(f, 526, 533)); g.font = PF; const W = q => g.measureText(q).width;
  if (f < 391 || f >= 656) { const q = 'Rain in ' + Math.max(1, Math.ceil((f >= 656 ? 20 : mins(f)) - .999 * (f < 656 && mins(f) % 1 < .001 ? 1 : 0) - 1e-6)) + ' min'; pill(W(q), k, BLU, (x, y) => g.fillText(q, x, y)) }
  else if (f < 533) { const q = f < 487 ? 'Rain' : 'Inside since 1 min', u = out3(f < 487 ? 1 : ramp(f, 487, 493)); pill(f < 487 ? W('Rain') : mix(W('Rain'), W(q), u), k, BLU, (x, y) => g.fillText(q, x, y)) }
  const T = 546, o = 1 - smooth(ramp(f, 634, 641)); if (f >= T && o > 0) { g.save(); const a = smooth(ramp(f, T, T + 12)); g.globalAlpha = o * a; mark(99, MX_, MY_, MK_); g.fillStyle = RED;
    [['PurpleHat Events', 'S', 62, MY_ + 262, 550], ['We compose experiences.', 'M', 44, MY_ + 336, 555]].forEach(([s, F, px, y, t0]) => { g.font = px + 'px ' + F; const w = g.measureText(s).width, u = out3(ramp(f, t0, t0 + 10)); g.globalAlpha = o * u; g.fillText(s, 540 - w / 2, y + 14 * (1 - u)) }); g.restore() }
  cta(f - 576, ['Who has', 'your plan B?'], { y: 418, at: 14, press: 40, out: 64 }) }
const MX_ = 540, MY_ = 800, MK_ = 1.88;          // the same numbers as in p08_mark.py
