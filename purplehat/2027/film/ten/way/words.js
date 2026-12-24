// "Right this way." What changes comes the way it is meant; "way" never moves away.
const FS = 139, STAY = 'way', GAP = '', NAMEAT = { w02_run: 16, w03_high: 17, w04_hall: 40, w05_water: 14, w06_walk: 22, w08_all: 56 };
const hop = (t, h, a = 14, d = 3) => a * kick(t, h, d) * Math.abs(cos((t - h) * .9));
const act = {
  w01_sign(t) {              // "way" comes along with the wall's rush, just before the runway
    if (t < 57) return; const u = back(ramp(t, 57, 66), 1.3); stay(i => ({ dy: -520 * (1 - u) * (1 + i * .12), sy: 1 + .7 * (1 - ramp(t, 57, 64)), a: ramp(t, 57, 60) })) },
  w02_run(t) {               // runs in from the left, leaning, brakes; "way" gets the bump
    const H = 14, u = out3(ramp(t, 3, H)), dx = -900 * (1 - u), q = t - H, sq = q > 0 ? .20 * exp(-q / 3) * cos(q * .9) : 0, off = in3(ramp(t, 60, 66));
    pre('run', i => t < 3 ? null : ({ dx: dx - 14 * i * 0 - 1100 * 0 * off + (q > 0 ? -26 * exp(-q / 3.2) * Math.abs(sin(q * .8)) : 0), k: .5 * (1 - ramp(t, H - 2, H + 2)) - sq * .8, sx: 1 - .10 * kick(t, H, 2), dy: t < H ? -20 * Math.abs(sin((t + i * 1.5) * 1.3)) : 0 }));
    stay(i => ({ dx: 24 * kick(t, H, 3) * Math.abs(cos(q * .8)) * (1 - i * .25), k: -.22 * kick(t, H, 3), dy: -26 * off * i * 0 }));
    if (t >= 3 && t < H + 5) { g.save(); g.strokeStyle = RED; g.lineCap = 'round'; const x0 = prex('run') + dx; for (let i = 0; i < 5; i++) { const y = Y0 - 14 - i * 24, L = (170 + 130 * hash(i, 2)) * (1 - ramp(t, H - 4, H + 5)); if (L < 6) continue; g.lineWidth = 8; g.beginPath(); g.moveTo(x0 - 34 - 30 * hash(i, 5), y); g.lineTo(x0 - 34 - 30 * hash(i, 5) - L, y); g.stroke() } g.restore() } },
  w03_high(t) {              // from far above, one letter after the other, and lands
    pre('high', i => { const a = 2 + i * 2.4, T = 9, d = t - a; if (d < 0) return null; const u = d / T; return { dy: u < 1 ? -1500 * Math.pow(1 - u, 1) * (1 - .25 * u) * (1 - u * .4) : 0, sy: u < 1 ? 1.35 : 1 - .30 * exp(-(d - T) / 2) * cos((d - T) * 1.2), sx: u < 1 ? .86 : 1 + .12 * exp(-(d - T) / 2) * cos((d - T) * 1.2) } }); stay(i => ({ dy: -hop(t, 18, 26) - hop(t, 11, 12) })) },
  w04_hall(t) {              // rolls with the corridor, once round, and comes to rest upright
    const v = smooth(ramp(t, 2, 55)) * 360, ang = -360 * smooth(ramp(t, 0, 50)), w = LX - prex('hall'), cx = (prex('hall') + X1) / 2, cy = Y0 - 58, live = t > 1; g.save(); g.translate(cx, cy); g.rotate(-ang * PI / 180); g.translate(-cx, -cy); pre('hall', i => { const u = back(ramp(t, 1 + i * 2, 9 + i * 2), 1.6); return u <= 0 ? null : { sx: Math.max(.02, u), sy: Math.max(.02, u), py: 1 } }); stay(() => ({})); g.restore() },
  w05_water(t) {             // floats
    const am = ramp(t, 4, 14) * (1 - ramp(t, 58, 66) * .3), fl = i => ({ dy: -13 * am * sin(t * .26 - i * .75), r: 5.5 * am * cos(t * .26 - i * .75) }); pre('water', i => { const u = back(ramp(t, 2 + i * 1.8, 13 + i * 1.8), 2.2); if (u <= 0) return null; const p = fl(i); return { ...p, dy: p.dy + 210 * (1 - u), c: null, a: ramp(t, 2 + i * 1.8, 6 + i * 1.8) } }); stay(i => fl(i + 5)) },
  w06_walk(t) {              // one letter after the other, in step
    const u = out3(ramp(t, 3, 24)), st = 1 - .45 * ramp(t, 24, 40), step = i => sin(t / 11 * PI + i * 1.35); pre('walk', i => t < 3 ? null : ({ dx: -820 * (1 - out3(ramp(t, 3 + i * 0, 24))), dy: -26 * st * Math.abs(step(i)), r: 7 * st * cos(t / 11 * PI + i * 1.35) })); stay(i => ({ dy: -16 * st * Math.abs(step(i + 4)) * ramp(t, 10, 24) })) },
  w07_half(t) {              // only the lower half is there; it fills up in two goes, with the roll
    const f = .5 + .04 * hop(t, 1, 1) + .10 * back(ramp(t, 22, 26), 2) + .42 * out3(ramp(t, 33, 39)); pre('half', i => ({ f: t < 1 ? 0 : Math.min(1, .455 * 0 + f * .86 + (f > .98 ? .14 : 0)) })); stay(i => ({ dy: -hop(t, 1, 10) - hop(t, 24, 10) })) },
  w08_all(t) {               // it goes with the roll; then three steps, three words
    if (t < 44) { const e = in3(ramp(t, 1, 9)); if (t < 10) pre('half', i => ({ dx: -900 * in3(ramp(t, 1 + (i) * .5, 9)), k: -.4 * e })); stay(i => ({ dy: -hop(t, 1, 30) })); return }
    const S = [44, 55, 66], sh = S.reduce((a, h) => a + kick(t, h, 2.2), 0), slam = (s, h, i, al) => { const d = t - h; if (d < -3) return; const k = d < 0 ? mix(2.6, 1, in2((d + 3) / 3)) : 1 + .10 * exp(-d / 2) * cos(d * 1.3); g.save(); const x = LX - wid(al, X(FS)), w = wid(s, X(FS)), cx = x + w / 2; g.translate(cx, Y0 - 56); g.scale(k, k); g.translate(-cx, -Y0 + 56); word(s, x, Y0, FS, () => ({ a: ramp(d, -3, -.5) })); g.restore() };
    g.save(); g.translate(0, 13 * sh * cos(t * 2.3)); slam('all', S[0], 0, 'all the '); slam('the', S[1], 1, 'the '); if (t < 63) stay(() => ({})); else slam('way', S[2], 2, ''); g.restore() },
  w09_mark(t) { if (t < 7) { const u = ramp(t, 0, 7); word('all the ', LX - wid('all the ', X(FS)), Y0, FS, i => ({ dy: 700 * in2(u), a: 1 - u })); stay(() => ({ dy: 700 * in2(u), a: 1 - u })) }
    cta(t - 80, ['Who gets', 'everyone there?'], { y: 478, px: 88, yb: 1290, at: 16, press: 41, out: 66, bf: IND, bt: WHI }) },          // the mark below is the answer
};
// The navigator: a pill with an arrow that turns, and what it says.
const NAV = [[60, 'Straight on for 1,400 km', 0], [138, 'Keep left', -45], [204, 'Your room is on the right', 90], [272, 'Stay on this course for 2 days', 0], [338, 'Your stand is on the left', -90], [400, 'Recalculating', 0], [446, 'Arriving in 3', 0], [495, 'Arriving in 3, 2', 0], [501, 'Arriving in 3, 2, 1', 0], [508, 'You have arrived', 0]], OUT = 556;
const NC = { w01_sign: IND, w02_run: IND, w03_high: IND, w05_water: IND, w06_walk: IND, w08_all: IND, w07_half: IND, w09_mark: BLU };
function over(f, s, t) {
  if (f < 60 || f > OUT + 8) return; let i = NAV.length - 1; while (NAV[i][0] > f) i--; const N = NAV[i], P = NAV[i - 1], d = f - N[0], u = out3(ramp(d, 0, 6)), cont = P && N[1].startsWith(P[1]); g.font = PF; const W = s => 64 + wid(s, PF), w = P ? mix(W(P[1]), W(N[1]), back(ramp(d, 0, 7), 1.2)) : W(N[1]), dots = N[1] === 'Recalculating' ? '.'.repeat(Math.floor(d / 6) % 4) : '', k = back(ramp(f, 60, 67), 1.6) * (1 - smooth(ramp(f, OUT, OUT + 7))) * (1 + .08 * kick(f, 508, 3) * cos((f - 508) * .8));
  pill(w + (N[1] === 'Recalculating' ? 40 * ramp(d, 0, 6) : 0), k, NC[s] || BLU, (x, y) => {
    const done = N[1] === 'You have arrived', cx = x + 18, cy = y - 14; g.strokeStyle = WHI; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round';
    if (done) { const q = ramp(d, 1, 7); g.setLineDash([64 * q, 200]); g.beginPath(); g.moveTo(cx - 18, cy + 1); g.lineTo(cx - 6, cy + 13); g.lineTo(cx + 18, cy - 13); g.stroke(); g.setLineDash([]) }
    else { const a = N[1] === 'Recalculating' ? 540 * smooth(ramp(d, 0, 30)) : mix(P ? P[2] : 0, N[2], back(ramp(d, 0, 10), 1.8)); g.save(); g.translate(cx, cy); g.rotate(a * PI / 180); g.beginPath(); g.moveTo(0, 18); g.lineTo(0, -17); g.moveTo(-14, -4); g.lineTo(0, -18); g.lineTo(14, -4); g.stroke(); g.restore() }
    if (P && !cont && u < 1) { g.globalAlpha = 1 - u; g.fillText(P[1], x + 56, y - 60 * u) } g.globalAlpha = cont ? 1 : u; if (cont) { g.fillText(P[1], x + 56, y); g.globalAlpha = u; g.save(); const w0 = wid(P[1], PF); g.beginPath(); g.rect(x + 56 + w0, y - 60, 400, 100); g.clip(); g.fillText(N[1], x + 56, y); g.restore() } else g.fillText(N[1] + dots, x + 56, y + 60 * (1 - u)); g.globalAlpha = 1 }) }
