// "In good company." The word "company" stands still in every shot; what changes stands above it (two's, good) or below it (secret, lunch, retreat, gold) and does what it says.
const FS = 148, STAY = 'company', GAP = '', YC = 1268, YU = 1140, YD = 1402, NAMEAT = {c02_two:16, c03_secret:44, c04_lunch:22, c05_out:26, c06_gold:46, c07_good:52};
const comp = fn => word(STAY, LX, YC, FS, fn), R = s => X1 - wid(s, X(FS)), up = (s, fn, col) => word(s, R(s), YU, FS, fn, col), down = (s, fn, col, dx = 0) => word(s, R(s) + dx, YD, FS, fn, col);
small = function (s, t, t0, t1) { const y = (typeof SMALLY === 'undefined' ? 1470 : SMALLY); const n = Math.floor(clamp((t - t0) * 1.25, 0, s.length)), out = smooth(ramp(t, t1 - 4, t1)); if (n <= 0 || out >= 1) return; g.save(); g.font = '46px S'; g.fillStyle = GRN; g.globalAlpha = 1 - out; g.fillText(s.slice(0, n), X1 - g.measureText(s).width, y); g.restore() };
let SMALLY = 1470; const chime = (t, h, i, a = 16) => -a * kick(t, h, 4) * Math.abs(sin((t - h) * .7 - i * .5));
const act = {
  c02_two(t) {               // two letters lean over and clink, like the glasses
    SMALLY = 1345; const H = 13, u = ramp(t, 1, H), s = kick(t, H, 5) * sin((t - H) * 1.4), cx = ["t", "w", "o", "’", "s"];
    comp(i => { const v = back(ramp(t, 1 + i * .9, 9 + i * .9), 1.6); return v <= 0 ? null : { sy: Math.max(.02, v), dy: chime(t, H, i, 12) } });
    up('two’s', i => { const side = i < 3 ? -1 : 1, v = in2(u), gap = side * (1 - v) * 210 + side * 9 * smooth(ramp(t, H, H + 3)) * (1 - smooth(ramp(t, H + 6, H + 20))); return { dx: gap + side * 5 * s, r: side * -9 * Math.sin(PI * clamp(t / (H + 9))) * .9, dy: chime(t, H, i, 22), a: ramp(t, 0, 3), py: 0 } });
    burst(R('two’s') + wid('two', X(FS)) + 4, YU - 112, t - H, { n: 9, r0: 26, r1: 130, d: 8, lw: 9, a0: 190, a1: 350 }) },
  c03_secret(t) {            // under a silk: a blue wave lies on the word; it is pulled off
    const P = 26, pull = in2(ramp(t, P, P + 15)), x0 = R('secret') - 18, w = X1 - x0 + 18, h = 142; SMALLY = 1470; comp(() => ({}));
    down('secret', i => ({ a: t < P + 1 ? 0 : 1, dy: -10 * sin(PI * ramp(t, P + 8 + i * 1.5, P + 17 + i * 1.5)) }));
    if (pull < 1 && t > 12) { const a = back(ramp(t, 13, 20), 1.1), L = mix(x0, X1 + 30, pull), r = X1 + 16 + 120 * pull, top = YD - 132 - 210 * pull, hem = q => YD + 26 - 200 * pull * q + 11 * sin(q * 21 + t * .45) + 6 * sin(q * 37 - t * .3), n = 60, c = 46 * (1 - pull); g.save(); g.translate(0, (1 - a) * -260); g.globalAlpha = ramp(t, 13, 16); g.fillStyle = BLU; g.beginPath(); g.moveTo(L - 26, hem(0)); g.quadraticCurveTo(L + 2, YD - 40 - 160 * pull, L + 2, top + c); g.quadraticCurveTo(L + 2, top, L + c, top + 4); for (let k = 0; k <= n; k++) { const q = k / n; g.lineTo(mix(L + c, r - c - 14, q), top + 5 * sin(q * 9 + 1 + t * .1) - 60 * pull * q) } g.quadraticCurveTo(r - 10, top - 60 * pull, r - 10, top + c - 60 * pull); g.quadraticCurveTo(r - 10, YD - 40 - 260 * pull, r + 14, hem(1)); for (let k = n; k >= 0; k--) g.lineTo(mix(L - 26, r + 14, k / n), hem(k / n)); g.fill(); g.clip(); g.strokeStyle = IND; g.lineCap = 'round'; for (let k = 0; k < 6; k++) { const q = (k + .6) / 6; for (const [w_, al] of [[26, .10], [14, .12], [5, .16]]) { g.lineWidth = w_; g.globalAlpha = al; g.beginPath(); for (let z = 0; z <= 14; z++) g.lineTo(mix(L, r, q) + (10 + 60 * pull) * sin(z * .22 + k * 1.7 + t * .16) * z / 14, mix(top + 34, YD + 40, z / 14) - 200 * pull * q); g.stroke() } } g.restore() } },
  c04_lunch(t) {             // laid like cutlery: every letter slides in from below and lies straight
    comp(i => ({ dy: [0, 1, 2, 3, 4, 5].reduce((a, k) => a + chime(t, 6.5 + 13 * k, i, 7), 0) }));
    down('lunch', i => { const h = 6.5 + i * 3.25, u = out3(ramp(t, h - 7, h)); return t < h - 7 ? null : { dy: 520 * (1 - u), r: (i % 2 ? 1 : -1) * 16 * (1 - u) + 3 * kick(t, h, 3) * sin((t - h) * 1.5), py: 1 } }) },
  c05_out(t) {               // takes three steps back
    comp(() => ({})); const st = [15, 21.5, 28], n = st.reduce((a, h) => a + smooth(ramp(t, h, h + 4)), 0), k = [1.42, 1.27, 1.13, 1], a = Math.min(2, Math.floor(n)), s = mix(k[a], k[a + 1], n - a), v = back(ramp(t, 3, 10), 1.3); if (v <= 0) return;
    const px = 124 * s, w = wid('retreat', X(px)), hop = st.reduce((q, h) => q + sin(PI * ramp(t, h, h + 4)), 0); word('retreat', X1 - w, YD - 6 + (1 - v) * 160 - 14 * hop, px, i => ({ a: ramp(t, 3, 6), r: (n < 3 ? 2.4 * sin(PI * (n % 1)) * (i % 2 ? 1 : -1) : 0) })) },
  c06_gold(t) {              // gilded from left to right: first a drawn outline, then the light fills it
    comp(() => ({})); const H = 52; down('gold', i => { const a = 14 + i * 8, u = ramp(t, a, a + 10); return { o: ramp(t, 3 + i * 2, 13 + i * 2), lw: 4, f: 0 } });
    const x0 = R('gold'), e = ramp(t, 14, 48); g.save(); g.beginPath(); g.rect(x0 - 20, YD - 170, (X1 - x0 + 40) * e, 240); g.clip(); down('gold', i => ({ dy: chime(t, H, i, 18) })); g.restore();
    if (e > 0 && e < 1) { const x = x0 - 20 + (X1 - x0 + 40) * e; for (let k = 0; k < 5; k++) { const a = (k - 2) * .5 - PI / 2; g.save(); g.strokeStyle = RED; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(x + cos(a) * 26, YD - 128 + sin(a) * 26); const l = 44 + 18 * sin(t * 1.7 + k * 2); g.lineTo(x + cos(a) * l, YD - 128 + sin(a) * l); g.stroke(); g.restore() } } },
  c07_good(t) {              // raised like a glass, and a wave goes through both words
    SMALLY = 1345; const H = 40, v = i => back(ramp(t, 26 + i * 2, 36 + i * 2), 1.8), wave = (t, i) => -34 * Math.pow(Math.max(0, sin(PI * ramp(t, H + 8 + i * 2.2, H + 20 + i * 2.2))), 2), o = 1 - smooth(ramp(t, 100, 109));
    comp(i => ({ dy: wave(t, i), a: o })); up('good', i => { const u = v(i); return u <= 0 ? null : { dy: 150 * (1 - u) + wave(t, i + 1), a: clamp(u * 2) * o } }) },
  c08_mark(t) { say('PurpleHat Events', 'S', 64, 1010, t, 44, 98, WHI); say('We compose experiences.', 'M', 46, 1086, t, 54, 100, WHI) }
};
// how many are here
const K = [[0, 1], [38, 1], [41, 2], [150, 2], [174, 2], [177, 3], [234, 3], [241, 5], [247, 7], [300, 24], [312, 24], [330, 27], [378, 32], [390, 34], [440, 58], [468, 64], [508, 70], [562, 299]];
const count = f => { if (f >= 562) return 299 + out3(ramp(f, 562, 567)); for (let i = 1; i < K.length; i++) if (f < K[i][0]) return mix(K[i - 1][1], K[i][1], ramp(f, K[i - 1][0], K[i][0])); return 299 };
const PC = { c02_two: IND, c04_lunch: IND, c07_good: IND, c08_mark: IND, c01_two: IND };
function over(f, s, t) {
  if (f < 30 || f > 606) return; const k = back(ramp(f, 30, 37), 1.6) * (1 - smooth(ramp(f, 596, 604))) * (1 + .1 * kick(f, 567, 3.5) * cos((f - 567) * .8)); g.font = PF; const v = count(f), tail = v < 1.5 ? ' guest' : ' guests', tw = g.measureText(' guests').width, ca = g.globalAlpha; g.globalAlpha = 0; const full = roll(v, 0, 0); g.globalAlpha = ca; const tick = back(ramp(f, 568, 574), 2.2);
  pill(full + tw + 50 * clamp(tick), k, PC[s] || BLU, (x, y) => { roll(v, x, y); g.fillText(tail, x + full, y); if (tick > 0) { const a = x + full + tw + 18; g.strokeStyle = WHI; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round'; g.setLineDash([60 * tick, 200]); g.beginPath(); g.moveTo(a, y - 14); g.lineTo(a + 11, y - 3); g.lineTo(a + 32, y - 28); g.stroke(); g.setLineDash([]) } });
}
