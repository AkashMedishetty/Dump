// "Off the wall." Each word does to itself what is done to the wall; "wall" stays.
const FS = 133, STAY = 'wall', GAP = ' ', NAMEAT = { a02_brick: 18, a03_fire: 22, a04_flower: 24, a05_fourth: 50, a06_wall: 22, a07_off: 22 };
const at = (t, L, d = 3) => L.reduce((a, h) => a + kick(t, h, d), 0);
const act = {
  a01_off(t) {                // pressed out of the plaster, just as the title has sunk into it
    if (t < 63) return; stay(i => { const u = ramp(t, 63 + i * 1.6, 70 + i * 1.6); return u <= 0 ? null : { sy: Math.max(.02, back(u, 2.2)), sx: 1 } }) },
  a02_brick(t) {              // the letters are bricks: they slide in along the course, and stick out on the beat
    const K = [15, 30, 45, 60], out = 1 - smooth(ramp(t, 66, 74)); pre('brick', i => { const u = back(ramp(t, 3 + (4 - i) * 1.8, 12 + (4 - i) * 1.8), 1.1), r = i % 2 ? 1 : -1, k = K.reduce((a, h, n) => a + ((i + n) % 2 ? kick(t, h, 3.4) : 0), 0); return t < 3 + (4 - i) * 1.8 ? null : { dx: -700 * (1 - u), dy: r * 46 * k * out } });
    stay(i => { const k = K.reduce((a, h, n) => a + ((i + n) % 3 === 0 ? kick(t, h, 3.4) : 0), 0); return { dy: -(i % 2 ? -1 : 1) * 30 * k * out } }) },
  a03_fire(t) {               // burns up from below, leans in the draught; on the hit it is out
    const H = 64, live = t < H ? 1 : exp(-(t - H) / 1.6); word('fire', LX - wid('fire', X(FS)), Y0, FS, i => { const u = ramp(t, 4 + i * 2.6, 17 + i * 2.6); if (u <= 0) return null; const s = sin(t * .62 + i * 1.7) * .6 + sin(t * 1.07 + i * .9) * .4; return { f: u, sy: 1 + (.16 + .10 * s) * u * live, k: .10 * s * live, sx: 1 - .03 * s * live, dy: 0 } });
    stay(i => ({ sy: 1 + .05 * (1 + sin(t * .7 + i)) * ramp(t, 24, 40) * live, dy: -20 * kick(t, H, 2.6) * Math.abs(cos((t - H) * .9 + i)) })) },
  a04_flower(t) {             // grows out of the end of "wall", which moves over for it
    const n = 'flower', W = wid(n, X(FS)), P = [...n].map((c, i) => ramp(t, 7 + i * 5, 17 + i * 5)), back_ = 1 - smooth(ramp(t, 69, 75)), x = i => wid(n.slice(0, i), X(FS)), g_ = P.reduce((a, u, i) => a + back(u, 1.2) * wid(n[i], X(FS)), 0) * back_, lx = LX - g_; stay(i => ({ dy: -6 * sin(PI * ramp(t, 5 + i * 2, 14 + i * 2)) }), lx);
    let q = lx + wid('wall', X(FS)); [...n].forEach((c, i) => { const u = P[i], w = wid(c, X(FS)) * back(u, 1.2) * back_; if (u > 0 && back_ > .05) letter(c, q + (w - wid(c, X(FS))) / 2, Y0, FS, { sx: Math.max(.02, back(u, 1.2) * back_), sy: Math.max(.02, back(ramp(t, 9 + i * 5, 20 + i * 5), 2.6) * back_), r: (1 - smooth(ramp(t, 9 + i * 5, 26 + i * 5))) * (i % 2 ? 26 : -26) + 2.2 * sin(t * .16 + i * .8), py: 0 }); q += w });
    [22.5, 37.5, 52.5].forEach((h, k) => burst(lx + wid('wall', X(FS)) + x([0, 2, 5][k]) + 40, Y0 - 48, t - h, { n: 9, r0: 70, r1: 150, d: 7, lw: 9, a0: k * 17, a1: 360 + k * 17 })) },
  a05_fourth(t) {             // knocked at three times; then it falls in, away from us
    const H = 30, k = at(t, [0, 15], 2.4), n = 'fourth'; pre(n, i => { const a = ramp(t, 1 + i * .9, 5 + i * .9); if (a <= 0 && t < 6) return null; const e = t >= 15 ? 1 : 0; if (t < H) return { dy: 14 * k * Math.abs(sin((t + i) * 1.3)) + e * (i % 2 ? 7 : -5), r: e * (hash(i, 2) - .5) * 9 + k * 5 * sin(t * 2 + i) };
      const d = t - H - i * .35, f = Math.max(0, d), c = clamp((t - 46 - i * 1.6) / 8), up = 1 - back(c, 1.3); return { dy: up * (Math.min(f * f * 1.1, 760) - 60 * sin(Math.min(1, f / 5) * PI)), dx: up * (i - 2.5) * f * 5.5, r: up * (hash(i, 5) - .5) * f * 22, sx: 1 - up * .3 * clamp(f / 14), sy: 1 - up * .3 * clamp(f / 14), a: up > .5 && f > 14 ? 0 : 1, py: 1 } });
    stay(i => ({ dy: 12 * at(t, [0, 15, 30], 2.6) * Math.abs(sin((t + i) * 1.2)) })) },
  a06_wall(t) {               // the first "wall" stretches to the far left edge, "to" is squeezed between them
    const s = back(ramp(t, 3, 15), 1.3), w = wid('wall', X(FS)), x0 = 93, b = at(t, [15, 30, 45, 60], 3), e = LX - wid(' ', X(FS)) * .9; if (t >= 3) word('wall', mix(LX, x0, s), Y0, FS, i => ({ dy: -16 * b * Math.abs(sin(t * .5 + i * .7)), sx: 1 + .18 * sin(PI * ramp(t, 4 + i, 14 + i)) }));
    const c = (x0 + w + LX) / 2, W = wid('to', X(FS)), u = ramp(t, 12, 20); if (u > 0) { const q = back(u, 2.4), z = 1 - .14 * b; word('to', c - W / 2, Y0, FS, i => ({ sx: Math.max(.05, q * z), sy: 1 + .9 * (1 - smooth(u)) + .10 * b })) } stay(i => ({ dy: -16 * b * Math.abs(sin(t * .5 + (i + 6) * .7)) })) },
  a07_off(t) {                // the letters peel off the picture and drift
    if (t > 100) return; const s = 'off the'; pre(s, i => { const u = ramp(t, 4 + i * 1.5, 11 + i * 1.5); if (u <= 0) return null; const d = Math.max(0, t - 50 - i * 2.6), g_ = d * d / (d + 14); return { sy: Math.max(.02, back(u, 1.8)), dx: g_ * (hash(i, 3) - .62) * 9, dy: -g_ * (5 + 6 * hash(i, 4)), r: g_ * (hash(i, 6) - .5) * 9, sx: 1 + g_ * .009, k: .3 * smooth(d / 14), a: 1 - ramp(d, 30, 42) } });
    stay(i => { const d = Math.max(0, t - 74 - i * 2.2), g_ = d * d / (d + 12); return { dx: g_ * (i - 1) * 3.2, dy: -g_ * (6 + 4 * hash(i, 9)), r: g_ * (hash(i, 8) - .5) * 11, a: 1 - ramp(d, 15, 24) } }) },
  a08_dark(t) { cta(t - 60, ['Who lights up', 'your wall?'], { y: 412, yb: 1408, press: 45 }) },          // the mark with the name is the answer
};
// The pill never changes its mind. Each time it is a little less sure.
const PC = { a05_fourth: IND, a06_wall: IND }, SAY = 'Still the same wall';
function over(f, s, t) {
  if (f < 64 || f > 776) return; const ah = f >= 465 && f < 566, end = f >= 748; if (f >= 566 && !end) return;
  const n = f < 465 ? CUTS.findIndex(c => c[0] === s) : 0, sh = f < 465 && f >= 150 ? (n - 1) * .9 : 0, txt = ah ? 'Ah.' : SAY; g.font = PF; const tw = g.measureText(txt).width, tick = end ? back(ramp(f, 755, 761), 2.2) : 0;
  const k = f < 465 ? back(ramp(f, 64, 71), 1.6) * (1 - smooth(ramp(f, 461, 465))) : ah ? back(ramp(f, 470, 477), 2.2) * (1 - smooth(ramp(f, 560, 566))) : back(ramp(f, 748, 754), 1.6) * (1 - smooth(ramp(f, 771, 776))), hit = f >= 300 && f < 390 ? at(f, [300, 315, 330], 3) * 16 : f >= 75 && f < 300 ? kick(t, 0, 2.5) * 6 : 0, a = sh + hit * .7;
  g.save(); g.translate(PX + 60, PY + PH / 2); g.rotate((a * .55 * sin(f * 1.9) + (n > 3 ? -2.2 : 0)) * PI / 180); g.translate(-PX - 60 + a * sin(f * 2.3) * .8, -PY - PH / 2 + a * cos(f * 2.7) * .8);
  pill(tw + 48 * clamp(tick), Math.max(0, k), PC[s] || BLU, (x, y) => { let q = x;[...txt].forEach((c, i) => { g.fillText(c, q, y + sh * 1.1 * sin(f * 1.4 + i * 2.1)); q += g.measureText(c).width }); if (tick > 0) { g.strokeStyle = WHI; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round'; g.setLineDash([60 * tick, 200]); g.beginPath(); g.moveTo(x + tw + 16, y - 14); g.lineTo(x + tw + 27, y - 3); g.lineTo(x + tw + 48, y - 28); g.stroke(); g.setLineDash([]) } }); g.restore();
}
