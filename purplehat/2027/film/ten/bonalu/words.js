// "Carry the light." Captions, one thought at a time: "Then" stays, what comes after it grows. The wish, the name, the question; nothing jumps, this is a feast for a goddess.
const FS = 92, STAY = '.', GAP = '', NAMEAT = {};
// a caption: words rise a little and light up from the left, like something the flame comes near to
function light(s, t, t0, t1, y = 1392, px = 92, step = 4.2) { const out = 1 - smooth(ramp(t, t1 - 7, t1)); if (t < t0 || out <= 0) return; let x = 540 - wid(s, X(px)) / 2, n = 0; for (const w of s.split(' ')) { word(w, x, y, px, i => { const u = smooth(ramp(t, t0 + n * step + i * .7, t0 + n * step + i * .7 + 9)); return u <= 0 ? null : { a: u * out, dy: 22 * (1 - u) } }); x += wid(w + ' ', X(px)); n++ } }
const small_ = (s, px, y, t, t0, o, f = 'S') => { const u = smooth(ramp(t, t0, t0 + 9)); if (u <= 0 || o <= 0) return; g.save(); g.font = px + 'px ' + f; g.fillStyle = RED; g.textAlign = 'center'; g.globalAlpha = u * o; g.fillText(s, 540, y + 12 * (1 - u)); g.restore() };
const act = {
  b01_pot(t) { light('One light.', t, 12, 70) },
  b02_steps(t) { light('Then a street.', t, 30, 101) },
  b03_river(t) { light('Then a city.', t, 12, 96) },
  b04_mark(t) {
    const o = 1 - smooth(ramp(t, 148, 156)), mv = 46 * smooth(ramp(t, 84, 94));
    light('Bonalu', t, 45, 156, 1078 - mv, 92, 0); light('Subhakankshalu.', t, 50, 156, 1180 - mv, 92, 0);
    small_('PurpleHat Events', 50, 1280 - mv, t, 62, o); small_('We compose experiences.', 40, 1338 - mv, t, 67, o, 'M');
    cta(t - 90, ['Who carries', 'your celebration?'], { y: 300, px: 78, yb: 1424, at: 15, press: 45, out: 66 }) },
};
function over(f, s, t) { const k = smooth(ramp(f, 58, 67)) * (1 - smooth(ramp(f, 280, 288))); if (k <= 0) return; g.save(); g.globalAlpha = k; g.font = PF; const s_ = 'Hyderabad, after the rain'; pill(g.measureText(s_).width, .9 + .1 * k, BLU, (x, y) => g.fillText(s_, x, y)); g.restore() }
