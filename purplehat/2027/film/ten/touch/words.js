// "Please touch." Every word is touched into place; "touch" stays where it is. What changes stands on the line above it.
const FS = 140, STAY = 'touch', GAP = '', UP = 128, NAMEAT = { t02_soft: 26, t03_human: 30, t04_magic: 24, t05_down: 26, t06_finish: 46 };
const top_ = (s, fn, y = Y0 - UP) => word(s, X1 - wid(s, X(FS)), y, FS, fn), tx = s => X1 - wid(s, X(FS));
const away = (t, a) => 1 - smooth(ramp(t, a, a + 5));
const act = {
  t01_sign(t) {              // "touch" comes off the label and flies to its place (3D until frame 62, from ten/where.py)
    if (t < 62) return; const u = ramp(t, 62, 77), e = 1 - Math.pow(1 - u, 3), q = mix(P0.px, FS, back(u, 1.1)), x = mix(P0.x, LX, e), y = mix(P0.y, Y0, e) - 60 * sin(PI * u), r = mix(P0.r, 0, u);
    g.save(); g.translate(x, y); g.rotate(r * PI / 180); word('touch', 0, 0, q, i => ({ dy: -14 * sin(PI * ramp(t, 73 + i * 1.5, 79 + i * 1.5)) })); g.restore() },
  t02_soft(t) {              // the letters lie down under the hand and get up again behind it
    const w = i => { const d = t - 40 - i * 2.2; return d < 0 || d > 13 ? 1 : 1 - .62 * sin(PI * ramp(d, 0, 13)) }; top_('soft', i => { const u = ramp(t, 8 + i * 2.6, 19 + i * 2.6); return u <= 0 ? null : { sy: Math.max(.03, back(u, 1.3)) * w(i), k: .9 * (1 - smooth(u)) + .5 * (1 - w(i)) } }); stay(i => ({ sy: w(i + 3), k: .5 * (1 - w(i + 3)), dy: 4 * kick(t, 3, 2) })) },
  t03_human(t) {             // pushed out from behind, the middle first; at the touch a wave goes through
    const v = (i, m) => { const d = t - 28 - Math.abs(i - m) * 1.5; return d < 0 ? 0 : exp(-d / 5) * sin(d * .8) }; top_('human', i => { const u = ramp(t, 6 + Math.abs(i - 2) * 2.2, 14 + Math.abs(i - 2) * 2.2); if (u <= 0) return null; const s = Math.max(.02, back(u, 2.2)) + .16 * v(i, 2); return { sx: s, sy: s, py: 1 } }); stay(i => { const s = 1 + .16 * v(i, 2) + .07 * sin(PI * ramp(t, 14 + i, 20 + i)); return { sx: s, sy: s, py: 1 } }) },
  t04_magic(t) {             // they float, they are drawn to the closed fingers, they spring apart
    const c = smooth(ramp(t, 32, 42)) * (1 - back(ramp(t, 55, 61), 2.4)), fl = i => 9 * sin(t * .19 + i * 1.3), n = 5, W = wid('magic', X(FS)); top_('magic', i => { const u = out5(ramp(t, 3 + i * 2, 22 + i * 2)); if (u <= 0) return null; const mid = tx('magic') + wid('magic'.slice(0, i), X(FS)) + wid('magic'[i], X(FS)) / 2; return { dy: 260 * (1 - u) * (i % 2 ? 1 : -1) * .6 + fl(i) - 46 * c, dx: (X1 - W / 2 - mid) * .30 * c, r: (1 - u) * 60 * (hash(i, 2) - .5) + 3 * sin(t * .15 + i * 2) - (i - 2) * 9 * c, a: u, py: 1, sx: 1 - .10 * c, sy: 1 - .10 * c } }); stay(i => ({ dy: fl(i + 5) * .35 - 14 * c * (1 - Math.abs(i - 2) / 4) })) },
  t05_down(t) {              // "down" falls out of the sky and takes the line for itself; "touch" jumps up
    const H = 28, T = 7, j = out3(ramp(t, H - 1, H + 5)), b = t > H ? 26 * Math.abs(sin((t - H - 4) * .75)) * exp(-Math.max(t - H - 4, 0) / 3) * ramp(t, H + 3, H + 4) : 0, s = kick(t, 14, 2.6);
    word('touch', LX, Y0 - UP * j - 70 * sin(PI * ramp(t, H - 1, H + 6)) - b, FS, i => ({ dy: -26 * s * Math.abs(sin((t - 14) * .9 + i)), r: 5 * s * sin(i * 2 + t) }));
    if (t > H - T) { const u = ramp(t, H - T, H), y = -1500 * (1 - u * u), q = kick(t, H, 1.8); word('down', X1 - wid('down', X(FS)), Y0, FS, i => ({ dy: y, sy: 1 - .34 * q * Math.abs(cos((t - H) * .8)), sx: 1 + .10 * q, r: (1 - u) * 5 })) }
    for (const s_ of [-1, 1]) burst(s_ < 0 ? X1 - wid('down', X(FS)) - 14 : X1 + 6, Y0 - 6, t - H, { n: 5, r0: 14, r1: 120, d: 8, lw: 9, a0: s_ < 0 ? 180 : -48, a1: s_ < 0 ? 228 : 0 }) },
  t06_finish(t) {            // typed; the last letter is set by hand, with the dot
    const S = 'finishing', o = away(t, 104), n = Math.floor((t - 6) / 3.6), k = kick(t, 42, 2.4); top_(S, i => i < 8 ? (i <= n ? { a: o, sy: 1 - .2 * kick(t, 6 + i * 3.6, 1.4), dx: -7 * k * Math.abs(cos((t - 42) * .9)) * (i > 5 ? 1 : .4) } : null) : (() => { const u = ramp(t, 32, 42); if (u <= 0) return null; const e = in3(u); return { dx: 24 * (1 - smooth(ramp(t, 30, 38))) + 34 * (1 - e) + 0, dy: -70 * (1 - e), r: 14 * (1 - e), a: ramp(t, 32, 35) * o } })());
    burst(X1 - 40, Y0 - UP - 50, t - 42, { n: 10, r0: 74, r1: 170, d: 8, lw: 9, a0: -80, a1: 80 }); stay(i => ({ a: o, dy: 5 * k * cos((t - 42) * 1.2) })) },
};
const P0 = { x: 130.7, y: 897.6, px: 188.4, r: 0 };                                          // where "touch" stands on the label at frame 62
// The label at the top left: which exhibit this is. It is pressed when something is touched.
const PC = { t02_soft: BLU, t03_human: BLU, t04_magic: BLU }, EX = [[46, '1'], [90, '2'], [170, '3'], [254, '4'], [337, '5'], [394, '6']], TAP = [87, 196, 308, 350, 434];
function over(f, s, t) {
  cta(f - 540, ['Who builds', 'what they touch?'], { at: 16, press: 48, out: 61, yb: 1356, k0: .86 });                                                   // the mark below is the answer
  if (f < 46 || f > 700) return; let i = 0; while (i < EX.length - 1 && f >= EX[i + 1][0]) i++; const k = back(ramp(f, 46, 53), 1.7) * (1 - smooth(ramp(f, 664, 672))) * (1 - TAP.reduce((a, h) => a + .10 * kick(f, h, 2.6) * Math.abs(cos((f - h) * .7)), 0)); g.font = PF; const a = 'Exhibit ', w = g.measureText(a).width, y_ = ': you', wy = g.measureText(y_).width, u = f < 531 ? 0 : back(ramp(f, 530, 538), 1.3), d = g.measureText('0').width, r = i ? ramp(f, EX[i][0], EX[i][0] + 5) : 1;
  pill(w + d + wy * u, k, PC[s] || IND, (x, y) => { g.fillText(a, x, y); const n = EX[i][1], c = q => x + w + (d - g.measureText(q).width) / 2; if (r < 1) g.fillText(EX[i - 1][1], c(EX[i - 1][1]), y - 62 * smooth(r)); g.fillText(n, c(n), y + 62 * (1 - smooth(r))); if (u > 0) { g.save(); g.beginPath(); g.rect(x + w + d, y - 60, Math.max(0, wy * u) + 8, 90); g.clip(); g.fillText(y_, x + w + d, y); g.restore() } });
}
