// "You're in." What changes is typed in the way it is meant; "in" never moves away.
const FS = 172, STAY = 'in', GAP = ' ', NAMEAT = {i05_drop:10, i06_clip:19, i07_tap:16, i08_walk:14, i09_all:30, i03_scan:18};
const nudge = (t, h, a = 14, d = 3) => a * kick(t, h, d) * Math.abs(cos((t - h) * .9));
const act = {
  i01_invited(t) {           // "in" lifts off the card (3D until frame 40, from ten/where.py) and flies to its place
    if (t < 40) return; const u = ramp(t, 40, 55), e = 1 - Math.pow(1 - u, 3.4), q = mix(230, FS, back(u, 1.1)), w = wid('in', X(230)), x = mix(212.9, LX, e), y = mix(1108.5, Y0, e) - 70 * sin(PI * u), r = mix(-7, 0, back(u, 1.6));
    g.save(); g.translate(x, y); g.rotate(r * PI / 180); word('in', 0, 0, q, i => ({ dy: -16 * sin(PI * ramp(t, 52 + i * 2, 58 + i * 2)) })); g.restore() },
  i02_sign(t) {              // written from left to right, leaning, then it stands up
    pre('sign', i => { const u = ramp(t, 2 + i * 3.4, 8 + i * 3.4); return u <= 0 ? null : { c: [-.1, -.1 + 1.25 * u], k: .42 * (1 - smooth(ramp(t, 12 + i * 2, 21 + i * 2))) } }); stay(i => ({ k: .16 * sin(PI * ramp(t, 20 + i * 2, 28 + i * 2)) })) },
  i03_scan(t) {              // a bar of light goes up through it, and later the big one comes by
    const b = ramp(t, 5, 15), y = Y0 + 30 - (FS + 24) * b, p2 = ramp(t, 43, 48); pre('scan', i => ({ f: t < 5 ? 0 : t < 15 ? b * 1.02 : 1, sy: 1 - .22 * sin(PI * p2) })); stay(() => ({ sy: 1 - .22 * sin(PI * p2) }));
    if (t > 4 && t < 17) { g.fillStyle = BLU; g.globalAlpha = 1 - ramp(t, 15, 17); g.beginPath(); g.roundRect(prex('scan') - 24, y - 5, X1 - prex('scan') + 48, 10, 5); g.fill(); g.globalAlpha = 1 }
    if (t > 55) { const k = back(ramp(t, 55, 61), 1.8), h = mix(560, 392, k) - 10 * kick(t, 61, 2) * 0; finder(540, 737, h, h, 92, 15, IND, ramp(t, 55, 58)) } },
  i04_check(t) {             // letters come up like the blocks; the finder springs away
    if (t < 5) finder(540, 740, 392 + 60 * t, 392 + 60 * t, 92, 15, IND, 1 - t / 5); pre('check', i => { const u = ramp(t, 2 + i * 1.7, 11 + i * 1.7); return u <= 0 ? null : { sy: Math.max(.02, back(u, 2.8)), sx: 1 + .12 * sin(PI * u) } }); stay(i => ({ dy: -22 * sin(PI * ramp(t, 11 + i * 1.7, 18 + i * 1.7)) })) },
  i05_drop(t) {              // falls in, letter by letter; and every badge that lands makes it jump
    const j = [2, 14, 26, 38].reduce((a, h) => a + (h > 2 ? kick(t, h, 2.2) : 0), 0); pre('drop', i => { const d = t - (1 + i * 2.2), T = 5.5; if (d < 0) return null; const u = d / T, y = u < 1 ? -1100 * (1 - u * u) : -58 * Math.abs(sin((u - 1) * 2.6)) * exp(-(u - 1) * 1.5); return { dy: y - 15 * j * Math.abs(sin((t + i) * .9)), r: u < 1 ? (hash(i, 3) - .5) * 40 * (1 - u) : 0, py: 1 } }); stay(i => ({ dy: -15 * j * Math.abs(sin((t + i + 4) * .9)) }));
    [[2, 494, 896], [14, 564, 802], [26, 508, 754], [38, 518, 738]].forEach(([h, x, y], i) => burst(x, y, t - h - .5, { n: 14, r0: 330, r1: 560, d: 7, lw: 11, a0: i * 11, a1: 360 + i * 11, sy: 1.12, col: WHI })) },
  i06_clip(t) {              // hangs above its place, then: click
    const H = 18, up = t < H, a = out5(ramp(t, 1, 9)), s = kick(t, H, 2.4); pre('clip', i => ({ dy: up ? -330 * (1 - a) - 62 + 5 * sin(t * .5 + i) - 14 * smooth(ramp(t, 13, 17)) : 6 * s * cos((t - H) * 2.6), r: up ? -7 * a : 0, a: ramp(t, 1, 3), py: 0, dx: up ? -34 : 0 })); stay(() => ({ dy: 10 * s * cos((t - H) * 2.2), dx: 9 * s }));
    burst(545, 800, t - H, { n: 11, r0: 120, r1: 330, d: 7, lw: 12, a0: 20, a1: 380 }) },
  i07_tap(t) {               // pressed like a button, on the beat
    const H = 14, d = t - H, s = d < -3 ? 1 : d < 0 ? 1 - .16 * smooth((d + 3) / 3) : 1 - .16 * exp(-d / 2.2) * cos(d * 1.05), cx = (prex('tap') + X1) / 2; g.save(); g.translate(cx, Y0 - 58); g.scale(s, s); g.translate(-cx, -Y0 + 58); pre('tap', i => { const u = back(ramp(t, 1 + i * 1.6, 7 + i * 1.6), 2.2); return u <= 0 ? null : { sx: Math.max(.02, u), sy: Math.max(.02, u), py: 1 } }); stay(() => ({})); g.restore() },
  i08_walk(t) {              // it walks to its place, and keeps step
    const u = out3(ramp(t, 0, 20)), st = (1 - ramp(t, 20, 60) * .55) * (1 - ramp(t, 70, 80)), dx = -760 * (1 - u); pre('walk', i => { const ph = t / 12 * PI + i * 1.35, s = sin(ph); return { dx, dy: -Math.abs(s) * 26 * st, r: 7 * cos(ph) * st, py: 0 } }); stay(i => ({ dy: -Math.abs(sin(t / 12 * PI + (i + 4) * 1.35)) * 14 * st * ramp(t, 8, 20) })) },
  i09_all(t) {               // from every side, and they lock
    const from = [[-1, 0], [0, -1], [1, 0]], H = 60, w = kick(t, H, 3.4); if (t > 69) return; const go = in3(ramp(t, 63, 69)); pre('all', i => { const a = 22 + i * 3, u = 1 - Math.pow(1 - ramp(t, a, a + 11), 3.4); return u <= 0 ? null : { dx: from[i][0] * 900 * (1 - u), dy: from[i][1] * 900 * (1 - u) - 40 * w * Math.abs(sin((t - H) * .8 - i * .5)), r: (1 - u) * 70 * (i - 1), py: 1, a: 1 - go } }); stay(i => ({ dy: -40 * w * Math.abs(sin((t - H) * .8 - (i + 3) * .5)), a: 1 - go })) },
};
// The counter: how many of the 1,200 are in. It turns over when the last one lands.
const PC = { i05_drop: BLU, i07_tap: BLU, i08_walk: BLU }, K = [[60, 0], [106, 0], [111, 1], [124, 1], [180, 84], [192, 130], [240, 312], [254, 344], [288, 420], [306, 431], [350, 506], [384, 610], [468, 960], [518, 1199]];
const count = f => { if (f >= 526) return 1199 + out3(ramp(f, 526, 530)); for (let i = 1; i < K.length; i++) if (f < K[i][0]) return mix(K[i - 1][1], K[i][1], ramp(f, K[i - 1][0], K[i][0])); return 1199 };
function over(f, s, t) {
  if (f < 58 || f > 640) return; const k = back(ramp(f, 58, 65), 1.6) * (1 - smooth(ramp(f, 628, 636))) * (1 + .10 * kick(f, 528, 3.5) * cos((f - 528) * .8)); g.font = PF; const v = count(f), tail = ' of 1,200 in', tw = g.measureText(tail).width, cv_ = g.globalAlpha; g.globalAlpha = 0; const full = roll(v, 0, 0); g.globalAlpha = cv_; const tick = back(ramp(f, 529, 535), 2.2);
  pill(full + tw + 50 * clamp(tick), k, PC[s] || IND, (x, y) => { roll(v, x, y); g.fillText(tail, x + full, y); if (tick > 0) { g.strokeStyle = WHI; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round'; g.setLineDash([60 * tick, 200]); g.beginPath(); g.moveTo(x + full + tw + 18, y - 14); g.lineTo(x + full + tw + 29, y - 3); g.lineTo(x + full + tw + 50, y - 28); g.stroke(); g.setLineDash([]) } });
}
