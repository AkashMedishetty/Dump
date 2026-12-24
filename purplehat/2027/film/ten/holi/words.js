// "In our colours." The words are hit too: every word lands with its powder and shakes. The pill does the counting: we only own three colours.
const FS = 172, STAY = '', GAP = '', IN = 'In our colours.', HB = [-9, 6, 17, 28];
const shake = (t, h, a, i, d = 4) => t < h ? 0 : a * exp(-(t - h) / d) * sin((t - h) * 1.25 + i * 1.7);
const fit = (s, w) => { let p = 200; while (wid(s, X(p)) > w) p -= 2; return p };
// a word that is thrown in from a side at frame h and thrown out at `out`
function hit(s, t, h, out, y = Y0, side = -1, px = 0) {
  px = px || Math.min(FS, fit(s, 840)); const x0 = X1 - wid(s, X(px)); word(s, x0, y, px, i => {
    const a = t - h - i * .35; if (a < -3) return null; const u = out3(ramp(a, -3, 1.2)), q = in3(ramp(t, out - 5 + i * .25, out)); if (q >= 1) return null;
    return { dx: side * (1 - u) * 900 + shake(a, 1, 16, i) * -side - side * q * 1100, dy: shake(a, 1, 18, i * 2), r: side * (1 - u) * 24 + shake(a, 1, 9, i) - side * q * 20, k: -side * (1 - u) * .5, sy: 1 + shake(a, 1, .10, 0), a: ramp(a, -3, -1) } }) }
function wish(t) {                                                                        // letters that jump with the skin
  const px = 128, s = 'Happy Holi.', x0 = 540 - wid(s, X(px)) / 2; word(s, x0, 392, px, i => {
    let y = 0, r = 0; HB.forEach((h, k) => { const d = t - h - Math.abs(i - 5) * .45, T = 9.5; if (d > 0 && d < T) { const u = d / T; y = -92 * 4 * u * (1 - u) * (.75 + .5 * hash(i, k)); r = (hash(i, k + 9) - .5) * 26 * sin(PI * u) } });
    const q = in2(ramp(t, 33 + i * .5, 41 + i * .5)); return q >= 1 ? null : { dy: y - 900 * q, r: r + 40 * q * (hash(i, 5) - .5), a: 1 - ramp(q, .5, 1), py: 1 } }) }
const act = {
  h01_dhol(t) { wish(t) },
  h02_kurta(t) {
    const px = fit(IN, 840), x0 = X1 - wid(IN, X(px)); word(IN, x0, Y0, px, i => { const h = i < 6 ? 11 : 44, a = t - h - (i % 7) * .4; if (a < -4) return null; const u = out3(ramp(a, -4, 1)), q = in3(ramp(t, 80 + i * .2, 86 + i * .2)); if (q >= 1) return null; return { dy: (1 - u) * 260 + shake(a, 1, 16, i) + shake(t, 56, 13, i), r: shake(a, 1, 10, i * 1.3) + (1 - u) * (hash(i, 2) - .5) * 60, dx: -1100 * q, sx: 1 + .7 * (1 - u), sy: 1 + .7 * (1 - u), a: ramp(a, -4, -1), py: 1 } }) },
  h03_mic(t) { hit('Blue.', t, 4, 22, 1478) }, h03_chair(t) { hit('Indigo.', t, 4, 22, 1478, 1) }, h03_cup(t) { hit('White.', t, 4, 22) }, h03_badge(t) { hit('Yellow.', t, 4, 22, Y0, 1) }, h03_bell(t) { hit('Red.', t, 4, 22) }, h03_headset(t) { hit('Green.', t, 4, 22, Y0, 1) },
  h04_all(t) { const s = 'All of them.', px = fit(s, 840), x0 = X1 - wid(s, X(px)); word(s, x0, 480, px, i => { const w = i < 3 ? 0 : i < 6 ? 1 : 2, h = [3, 6, 10][w], u = out3(ramp(t, h - 3, h + 1)); if (u <= 0) return null; let y = 0; [13, 17, 20, 25, 28].forEach(b => { const d = t - b - i * .3; if (d > 0 && d < 8) y = Math.min(y, -46 * 4 * (d / 8) * (1 - d / 8)) }); const q = in2(ramp(t, 36, 42)); return q >= 1 ? null : { dy: y + 420 * (1 - u), r: shake(t, h + 1, 8, i), sx: 1 + q * 1.2, sy: 1 + q * 1.2, a: u * (1 - q), py: 1 } }) },
  h05_wall(t) {
    const out = 147, q = 1 - smooth(ramp(t, out - 5, out)), px = 112, s = 'Happy Holi', x0 = 540 - wid(s, X(px)) / 2; if (t > 43) word(s, x0, 440, px, i => { const u = back(ramp(t, 44 + i * .7, 51 + i * .7), 2); return u <= 0 ? null : { sx: Math.max(.02, u), sy: Math.max(.02, u), a: q, py: 1, dy: -16 * sin(PI * ramp(t, 88 + i * .8, 96 + i * .8)) } });
    say('PurpleHat Events', 'S', 60, 905, t, 55, out); say('We compose experiences.', 'M', 45, 970, t, 63, out);
    cta(t - 77, ['Who brings', 'the colour?'], { y: 1100, px: 80, yb: 1332, at: 16, press: 33, out: out - 77, bf: WHI, bt: IND }) },
  h06_again(t) { const f = t - 22, px = 128, s = 'Happy Holi.', x0 = 540 - wid(s, X(px)) / 2; word(s, x0, 392, px, i => { const u = ramp(f, -15 + i * .55, -8.5 + i * .55); if (u <= 0) return null; let y = 0, r = 0; const d = f + 9 - Math.abs(i - 5) * .45, T = 9.5; if (d > 0 && d < T) { const v = d / T; y = -92 * 4 * v * (1 - v) * (.75 + .5 * hash(i, 0)); r = (hash(i, 9) - .5) * 26 * sin(PI * v) } return { dy: y + 520 * (1 - u) * (1 - u), r, a: ramp(u, 0, .4), py: 1 } }) },
};
const PILL = [[50, 132, 'We only own 3 colours'], [132, 154, 'That is one'], [154, 176, 'Two'], [176, 198, 'White counts too'], [198, 264, 'Today we borrow a few'], [264, 306, 'No returns']];
function over(f) {
  for (const [a, b, s] of PILL) if (f >= a && f < b) { g.font = PF; const j = PILL.findIndex(p => p[0] === a), first = j === 0, lastk = j === PILL.length - 1, w1 = g.measureText(s).width, w0 = first ? w1 : g.measureText(PILL[j - 1][2]).width, u = back(ramp(f, a, a + 6), 1.2), k = (first ? back(ramp(f, a, a + 7), 1.6) : 1) * (lastk ? 1 - smooth(ramp(f, b - 7, b)) : 1);
    pill(first ? w1 : mix(w0, w1, u), k, IND, (x, y) => { g.globalAlpha = first ? 1 : ramp(f, a - 1, a + 2); g.fillText(s, x, y + (first ? 0 : 24 * (1 - out3(ramp(f, a - 1, a + 4))))); g.globalAlpha = 1 }) } }
