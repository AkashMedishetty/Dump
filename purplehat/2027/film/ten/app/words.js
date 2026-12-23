// "There's an app in applause." Here "app" stands left, at a fixed place, and the word goes on to the right.
const FS = 138, STAY = 'app', GAP = '', AX = 190, NAMEAT = { p02_apply: 20, p03_approve: 18, p04_appear: 26, p05_appetite: 12, p06_approach: 14, p07_happy: 12, p08_applause: 40 };
const px_ = s => AX + wid('app' + s, X(FS)) , post = (s, fn) => { for (let i = 0; i < s.length; i++) { const p = fn(i); if (p) letter(s[i], px_(s.slice(0, i)), Y0, FS, p) } }, app = fn => word('app', AX, Y0, FS, fn || (() => ({})));
function small(s, t, t0, t1, y = 1462) { if (s === 'Registration sites' || s === 'Abstract portals') return; label(s, t, t0, s === 'Websites & apps' ? 99 : t1, y, GRN) }
function label(s, t, t0, t1, y, col) { const n = Math.floor(clamp((t - t0) * 1.6, 0, s.length)), out = smooth(ramp(t, t1 - 4, t1)); if (n <= 0 || out >= 1) return; g.save(); g.font = '46px S'; g.fillStyle = col; g.globalAlpha = 1 - out; g.fillText(s.slice(0, n), AX + 4, y); g.restore() }
const claps = [18, 27, 36, 45, 54, 63, 72, 81, 90, 99];
const act = {
  p02_apply(t) {             // a white field, a caret, and somebody types
    const k = back(ramp(t, 8, 16), 1.5), typed = [22, 28], n = typed.filter(h => t >= h).length, x1 = px_('ly'.slice(0, n)), out = in3(ramp(t, 64, 70)); if (k <= 0) return app(i => { const u = ramp(t, 3 + i, 8 + i); return u <= 0 ? null : { sx: back(u, 2.2), sy: back(u, 2.2), py: 1 } });
    g.save(); g.globalCompositeOperation = 'source-over'; const bw = mix(560, 420, out), y = Y0 - 17; g.translate(AX - 34, y); g.scale(1, k); g.fillStyle = WHI; g.beginPath(); g.roundRect(0, -120, bw, 240, 52); g.fill(); g.restore();
    g.save(); g.globalCompositeOperation = 'source-over'; word('app', AX, Y0, FS, () => ({}), IND); 'ly'.split('').forEach((c, i) => t >= typed[i] && out < 1 && letter(c, px_('ly'.slice(0, i)), Y0, FS, { dy: -10 * kick(t, typed[i], 1.6), a: 1 - out }, IND));
    if (t > 14 && t < 64 && (t < 34 || Math.floor((t - 34) / 9) % 2 === 0)) { g.fillStyle = BLU; g.beginPath(); g.roundRect(x1 + 10, Y0 - 106, 9, 126, 4); g.fill() } label('Registration sites', t, 20, 71, 1458, IND); g.restore() },
  p03_approve(t) {           // the word is a slider too: shoved over, it says yes
    const H = 17, u = in2(ramp(t, 9, H)), hit = kick(t, H, 2.6) * (t >= H), c = cos((t - H) * 1.5) * hit, full = px_('rove') + 34, x0 = AX - 34, w0 = 386, w = mix(w0, full - x0, u) + 14 * c, y = Y0 - 17;
    g.save(); g.globalCompositeOperation = 'source-over'; const box = (d, col, ww) => { g.fillStyle = col; g.beginPath(); g.roundRect(x0 - d, y - 120 - d, ww + 2 * d, 240 + 2 * d, 52 + d); g.fill() }; box(9, WHI, w); box(0, BLU, w); g.beginPath(); g.roundRect(x0, y - 120, w, 240, 52); g.clip(); word('app' , AX, Y0, FS, i => ({ dx: -6 * c }), WHI); if (t >= 9) for (let i = 0; i < 4; i++) letter('rove'[i], px_('rove'.slice(0, i)), Y0, FS, { dx: 10 * c, k: -.12 * c }, WHI); label('Abstract portals', t, 19, 60, 1458, WHI); g.restore() },
  p04_appear(t) {            // up out of the floor, letter by letter
    g.save(); g.beginPath(); g.rect(0, Y0 - 400, 1080, 402); g.clip(); post('ear', i => { const u = ramp(t, 12 + i * 4, 21 + i * 4); return u <= 0 ? null : { dy: 170 * (1 - back(u, 1.9)) } }); g.restore(); app() },
  p05_appetite(t) {          // the last letter is eaten, bite by bite
    const B = [18, 27], s = 'etite', j = B.reduce((a, h) => a + kick(t, h, 3) * sin((t - h) * 1.35 + .5) * (t >= h), 0); app(); post(s, i => { const u = ramp(t, 1 + i * 2, 8 + i * 2); return u <= 0 ? null : { sx: back(u, 2), sy: back(u, 2), py: 1, r: i === 4 ? 7 * j : 0, dx: i === 4 ? -4 * j : 0 } });
    const x = px_('etite'), y = Y0 - 90; g.save(); g.globalCompositeOperation = 'source-over'; g.fillStyle = '#000'; const bite = (cx, cy, R, a0, a1, m) => { g.beginPath(); g.arc(cx, cy, R, 0, 7); g.fill(); for (let q = 0; q < m; q++) { const a = (a0 + (a1 - a0) * q / (m - 1)) * PI / 180; g.beginPath(); g.arc(cx + cos(a) * R, cy + sin(a) * R, 9.5, 0, 7); g.fill() } };
    if (t >= B[0]) bite(x + 4, y - 4, 38, 85, 190, 6); if (t >= B[1]) bite(x - 48, y - 22, 26, 20, 150, 5); g.restore(); B.forEach(h => burst(x + 6, y - 10, t - h, { n: 6, r0: 40, r1: 105, d: 6, lw: 8, a0: -100, a1: 40 })) },
  p06_approach(t) {          // from far to near
    app(); post('roach', i => { const u = ramp(t, 2 + i * 2.6, 13 + i * 2.6), k = 1 / mix(26, 1, 1 - Math.pow(1 - u, 1.7)); return u <= 0 ? null : { sx: k + .16 * sin(PI * ramp(t, 12 + i * 2.6, 18 + i * 2.6)), sy: k + .16 * sin(PI * ramp(t, 12 + i * 2.6, 18 + i * 2.6)), py: 1, dx: -(1 - k) * 60 * i } }) },
  p07_happy(t) {             // h and y hop up from both sides, and the whole word hops along with the ball
    const b = i => { let v = 0; for (let k = 0; k < 12; k++) { const u = (t - (4.5 + 4.5 * k) - i * .7) / 4.5; if (u > 0 && u < 1) v = 4 * u * (1 - u) } return -20 * v * (t < 60 ? 1 : 0) }, hop = t0 => { const u = ramp(t, t0, t0 + 9); return u <= 0 ? null : { dy: 560 * (1 - u) * (1 - u) - 150 * sin(PI * u) , r: 0 } };
    app(i => ({ dy: b(i + 1) })); const h = hop(2), y = hop(6.5); if (h) letter('h', AX - wid('happy', X(FS)) + wid('appy', X(FS)), Y0, FS, { dy: h.dy + b(0), r: -26 * (1 - ramp(t, 2, 11)) }); if (y) letter('y', px_(''), Y0, FS, { dy: y.dy + b(4), r: 26 * (1 - ramp(t, 6.5, 15.5)) }) },
  p08_applause(t) {          // two halves that clap: every letter is squeezed on the beat
    const go = in3(ramp(t, 93, 99)); if (go >= 1) return; const c = claps.reduce((a, h) => Math.max(a, kick(t, h, 2.2) * (t >= h)), 0), w = ramp(t, 14, 18), sq = i => ({ sx: 1 - .20 * c * cos(t * 1.1 + i), sy: 1 + .16 * c, dy: -16 * c * Math.abs(sin(t * .9 + i * 1.3)), a: 1 - go }); app(sq); post('lause', i => { const u = ramp(t, 11 + i * 2.4, 18 + i * 2.4); return u <= 0 ? null : { ...sq(i + 3), sx: back(u, 2.4) * sq(i + 3).sx, dx: 300 * (1 - u) * (1 - u), r: 20 * (1 - u) } }) },
  p09_mark(t) { say('PurpleHat Events', 'S', 72, 1010, t, 18, 164); say('We compose experiences.', 'M', 46, 1090, t, 23, 164); cta(t - 54, ['Who builds', 'your event app?'], { y: 404, px: 86, at: 18, press: 45, out: 108 }) },
};
// The pill: a small update. It hangs at 99 per cent for a while, as they do.
const TXT = [[78, 'Version 1.0', 0], [146, 'Update ready', 0], [200, 'Updating', 1], [504, 'Version 2.0', 0], [600, 'Up to date', 2]], BLUEP = { p02_apply: BLU, p05_appetite: BLU };
function over(f, s, t) {
  if (f < 76 || f > 760) return; const n = TXT.filter(q => f >= q[0]).length - 1; if (n < 0) return; const [a, tx, kind] = TXT[n], old = n ? TXT[n - 1] : null, k = back(ramp(f, 78, 85), 1.6) * (1 - smooth(ramp(f, 752, 759))) * (1 + .09 * kick(f, a, 3) * cos((f - a) * .8)), e = smooth(ramp(f, a, a + 5)); g.font = PF;
  const W = q => g.measureText(q[1]).width + (q[2] === 1 ? 172 : q[2] === 2 ? 58 : 0), w = old ? mix(W(old), W(TXT[n]), e) : W(TXT[n]);
  pill(w, k, s === 'p08_applause' || s === 'p04_appear' || s === 'p09_mark' ? IND : BLUEP[s] || BLU, (x, y) => {
    if (old && e < 1) g.fillText(old[1], x, y - 76 * e); g.fillText(tx, x, y + (old ? 76 * (1 - e) : 0)); const tw = g.measureText(tx).width + 22;
    if (kind === 1 && e >= 1) { const p = f < 340 ? .78 * Math.pow(ramp(f, 205, 340), .8) : f < 400 ? mix(.78, .97, ramp(f, 340, 400)) : .97; g.save(); g.globalAlpha = .35; g.beginPath(); g.roundRect(x + tw, y - 22, 150, 16, 8); g.fill(); g.globalAlpha = 1; g.beginPath(); g.roundRect(x + tw, y - 22, Math.max(16, 150 * p), 16, 8); g.fill(); g.restore() }
    if (kind === 2) { const u = back(ramp(f, a + 5, a + 11), 2.2); if (u > 0) { g.strokeStyle = WHI; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round'; g.setLineDash([60 * u, 200]); g.beginPath(); g.moveTo(x + tw, y - 14); g.lineTo(x + tw + 11, y - 3); g.lineTo(x + tw + 32, y - 28); g.stroke(); g.setLineDash([]) } } });
}
