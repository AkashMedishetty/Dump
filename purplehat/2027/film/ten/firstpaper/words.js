// Captions, set like good subtitles: one thought at a time, word after word in the rhythm of speech. The pill says where we are and when.
const FS = 74, STAY = '', GAP = '', act = {};
const LINES = [          // first frame, last frame, lines, frames per word, who speaks
  [40, 93, ['Her first paper.'], 6], [106, 145, ['Row 3. Her mother.'], 5], [150, 188, ['Already filming.'], 7],
  [368, 398, ["She didn't notice."], 4], [636, 701, ['She has heard it', '40 times.'], 6, '', 1474], [838, 892, ['Next speaker in 2.'], 5, 'Crew'],
  [898, 941, ["She'll remember", 'the applause.'], 4], [946, 985, ["We'll remember", 'the clicker.'], 4]];
function lines(f) {
  for (const [a, b, L, per, who, yb = 1400] of LINES) { if (f < a || f >= b) continue; const out = 1 - smooth(ramp(f, b - 4, b)); let n = 0; g.save();
    L.forEach((s, i) => { const y = yb - (L.length - 1 - i) * FS * 1.14; let x = 90; g.font = FS + 'px S'; for (const w of s.split(' ')) { const u = out3(ramp(f, a + n * per, a + n * per + 7)); g.fillStyle = RED; g.globalAlpha = u * out; g.fillText(w, x, y + 16 * (1 - u)); x += g.measureText(w + ' ').width; n++ } });
    if (who) { const u = back(ramp(f, a - 2, a + 6), 1.4) * out, y = 1400 - (L.length - 1) * FS * 1.14 - 148; g.globalAlpha = 1; g.font = '36px S'; const w = g.measureText(who).width; g.translate(90, y + 32); g.scale(u, u); g.fillStyle = BLU; g.globalCompositeOperation = 'source-over'; g.beginPath(); g.roundRect(0, -32, w + 52, 64, 32); g.fill(); g.fillStyle = WHI; g.fillText(who, 26, 13) }
    g.restore() } }
const PLACE = [[0, 'Hall A, 10:58'], [96, 'Hall A, 10:59'], [192, 'Hall A, 11:00'], [304, 'Hall A, 11:04'], [400, 'Hall A, 11:09'], [512, 'Hall A, 11:12'], [704, 'Hall A, 11:15'], [800, 'Backstage, 11:16'], [894, null], [1136, 'Hall A, 10:58']];
function over(f, s, t) {
  lines(f); let i = PLACE.length - 1; while (f < PLACE[i][0]) i--; const p = PLACE[i][1];
  if (p) { g.font = PF; const w = q => g.measureText(q).width, prev = i ? PLACE[i - 1][1] : null, u = prev ? out3(ramp(f, PLACE[i][0], PLACE[i][0] + 8)) : 1, W = mix(prev ? w(prev) : w(p), w(p), u), k = s === 'p15_again' ? back(ramp(f, 1143, 1150), 1.3) : s === 'p08_flight' ? 1 - smooth(ramp(t, 66, 74)) : s === 'p09_lap' ? 0 : 1; let m = 0; while (prev && m < p.length && p[m] === prev[m]) m++;
    pill(W, k, BLU, (x, y) => { g.fillText(p.slice(0, m), x, y); const x1 = x + w(p.slice(0, m)); if (prev && u < 1) g.fillText(prev.slice(m), x1, y - 64 * u); g.fillText(p.slice(m), x1, y + (prev ? 64 * (1 - u) : 0)) }) }
  const T = 980, o = 1 - smooth(ramp(f, 1116, 1123)); if (f >= T && o > 0) { g.save(); g.globalAlpha = o;          // the seats have become the mark: the clean one comes through them
    const a = smooth(ramp(f, T, T + 12)); g.globalAlpha = o * a; mark(99, MX_, MY_, MK_); g.fillStyle = RED;
    [['PurpleHat Events', 'S', 62, MY_ + 262, 986], ['We compose experiences.', 'M', 44, MY_ + 336, 991]].forEach(([s, F, px, y, t0]) => { g.font = px + 'px ' + F; const w = g.measureText(s).width, u = out3(ramp(f, t0, t0 + 10)); g.globalAlpha = o * u; g.fillText(s, 540 - w / 2, y + 14 * (1 - u)) }); g.restore() }
  cta(f - 1040, ['Who looks after', 'your speakers?'], { y: 418, at: 16, press: 48, out: 82 }) }
const MX_ = 540, MY_ = 800, MK_ = 1.88;          // the same numbers as in p14_mark.py
