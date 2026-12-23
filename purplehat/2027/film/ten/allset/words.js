// "All set." The word "set" stays; what comes beside it pushes it a little to its side of the line. Words: up on two chains, head under a band, sun over the horizon, alight lamp by lamp, re typed twice, all in place.
const FS = 158, STAY = 'set', GAP = '', NAMEAT = {s02_up:46, s03_head:26, s04_sun:28, s05_light:26, s06_re:30, s07_all:30};
const W = s => wid(s, X(FS)), XR = () => 930 - W('set'), XU = () => 930 - W('set up'), XA = () => 930 - W('set alight'), XD = () => 930 - W('set.');
const slide = (t, a, b, x0, x1, s = 1.2) => mix(x0, x1, back(ramp(t, a, b), s));
const setAt = (x, fn) => word('set', x, Y0, FS, fn || (() => ({})));
const lean = (t, a, b, k = .22) => ({ k: k * sin(PI * ramp(t, a, b)) });
const act = {
  s01_empty(t) {             // "set" stands in the hall until frame 40 (px from ten/where.py), then it flies to its place
    if (t < 41 || t >= 66) return; const u = ramp(t, 40, 55), e = 1 - Math.pow(1 - u, 3.2), S = START_, q = mix(S.px, FS, back(u, 1.1)), x = mix(S.x, XU(), e), y = mix(S.y, Y0, e) - 60 * sin(PI * u);
    word('set', x, y, q, i => ({ r: -5 * sin(PI * ramp(t, 41 + i * 2, 56 + i * 2)), dy: -24 * sin(PI * ramp(t, 54 + i * 2, 61 + i * 2)) })) },
  s02_up(t) { t -= 6;        // hoisted on two chains, in pulls; it swings a little when it is there
    setAt(XU(), i => ({ dy: -16 * kick(t, 24, 3) * Math.abs(sin((t - 24) * .9 - i)) - 16 * kick(t, 30, 3) * Math.abs(sin((t - 30) * .9 - i)) }));
    const T0 = 24, T1 = 42; if (t < T0) return; const n = 5, u = ramp(t, T0, T1) * n, k = Math.floor(u), e = Math.min(1, (k + smooth(clamp((u - k) * 1.5))) / n), x = XU() + W('set '), w = W('up'), y = Y0 + 560 * (1 - e), r = 3.2 * sin((t - T0) * .42) * exp(-Math.max(0, t - T1) / 9) * (t < T1 ? .7 : 1);
    g.save(); g.translate(x + w / 2, y - 330); g.rotate(r * PI / 180); g.translate(-x - w / 2, -y + 330); word('up', x, y, FS, () => ({}));
    const a = 1 - smooth(ramp(t, T1 + 6, T1 + 13)); if (a > 0) { g.globalAlpha = a; g.strokeStyle = RED; g.lineCap = 'round'; for (const p of [.27, .76]) { const cx = x + w * p, top = y - FS * .56; for (let i = 0; i < 26; i++) { const yy = top - 14 - i * 25; if (yy < Y0 - 330) break; g.lineWidth = 6; g.beginPath(); if (i % 2) { g.moveTo(cx, yy); g.lineTo(cx, yy - 17) } else g.ellipse(cx, yy - 8, 6, 12, 0, 0, 7); g.stroke() } } } g.restore() },
  s03_head(t) {              // "head" drops in on the beat; a band with two cups comes down over it, and off again
    const H = 12, x = slide(t, 0, 10, XU(), XR()), s = kick(t, H, 2.6); setAt(x, i => ({ ...lean(t, 0, 12, -.25), dy: 12 * s * cos((t - H) * 1.4) }));
    word('head', XR() - W('head'), Y0, FS, i => { const d = t - (H - 6), u = d / 6; if (d < 0) return null; return { dy: u < 1 ? -700 * (1 - u * u) : 14 * s * cos((t - H) * 1.4), sy: u < 1 ? 1.08 : 1 - .18 * s, sx: 1 + .08 * s } });
    const a = ramp(t, 15, 19), o = in2(ramp(t, 33, 40)); if (a > 0 && o < 1) { const x0 = XR() - W('head') - 24, x1 = 945, cx = (x0 + x1) / 2, dy = -520 * (1 - in2(a)) - 560 * o + (t > 19 ? 10 * kick(t, 19, 2.5) * cos((t - 19) * 1.5) : 0), cy = Y0 - 58; g.save(); g.globalAlpha = (1 - o) * ramp(t, 15, 17); g.translate(0, dy); g.strokeStyle = g.fillStyle = RED; g.lineWidth = 15; g.lineCap = 'round'; g.beginPath(); g.moveTo(x0 + 26, cy - 92); g.bezierCurveTo(x0 + 60, cy - 205, x1 - 60, cy - 205, x1 - 26, cy - 92); g.stroke(); for (const xx of [x0 + 26, x1 - 26]) { g.beginPath(); g.ellipse(xx, cy - 92, 17, 25, 0, 0, 7); g.fill() } g.restore() } },
  s04_sun(t) {               // it comes up over the line, and goes down behind it
    setAt(XR(), i => lean(t, 6 + i * 2, 20 + i * 2, .1)); const up = back(ramp(t, 10, 26), 1.2), dn = in2(ramp(t, 72, 82)), x = XR() - W('sun'); if (t < 10 || dn >= 1) return;
    g.save(); g.beginPath(); g.rect(0, Y0 - 400, 1080, 407); g.clip(); word('sun', x, Y0, FS, i => ({ dy: 190 * (1 - up) + 190 * smooth(clamp(ramp(t, 71 + i * 1.5, 80 + i * 1.5))) })); g.restore() },
  s05_light(t) {             // six lamps, one after the other
    const x = slide(t, 0, 9, XR(), XA(), 1.); setAt(x, () => lean(t, 0, 11, .25)); const x0 = XA() + W('set ');
    word('alight', x0, Y0, FS, i => { const on = t - (9 + i * 3.2), o = ramp(t, 3 + i * .8, 9 + i * .8); return o <= 0 ? null : { o, f: on > 0 ? 1 : 0, lw: 3.5, glow: on > 0 ? 8 + 60 * exp(-on / 2.2) : 0, sy: 1 + .10 * kick(on, 0, 2), sx: 1 + .10 * kick(on, 0, 2), py: 1 } }) },
  s06_re(t) {                // like a tape: alight runs out backwards, "re" is typed, taken back, typed again
    const j = [12, 24, 60].reduce((a, h) => a + kick(t, h, 2.2), 0), x = slide(t, 2, 11, XA(), XR(), 1.), nj = i => ({ dx: 10 * j * sin(t * 2.9 + i), dy: -14 * j * Math.abs(sin((t + i) * .9)) }); setAt(x, nj);
    if (t < 9) word('alight', XA() + W('set ') + 40 * t, Y0, FS, i => { const u = ramp(t, (5 - i) * 1.1, (5 - i) * 1.1 + 3); return u >= 1 ? null : { dx: 500 * u * u, a: 1 - u, k: -.5 * u } });
    const n = t < 24 ? 0 : t < 27 ? 1 : t < 47 ? 2 : t < 50 ? 1 : t < 58 ? 0 : t < 61 ? 1 : 2, x0 = XR() - W('re'); word('re', x0, Y0, FS, i => i < n ? { ...nj(i + 3), sy: 1 } : null);
    if (t > 14) { const on = (t < 22 || (t > 30 && t < 44)) ? (t % 12 < 7) : t < 68 || (t % 12 < 7); if (on) { g.fillStyle = RED; g.fillRect(n < 2 ? x0 + W('re'.slice(0, n)) + (n ? 2 : -14) : 938, Y0 - 126, 9, 146) } } },
  s07_all(t) {               // every letter takes its seat; the full stop is the last
    const H = 96, w = kick(t, H, 3.2), x = slide(t, 0, 8, XR(), XD(), 1.), out = i => in2(ramp(t, 200, 201)); setAt(x, i => ({ dy: -26 * w * Math.abs(sin((t - H) * .85 - (3 - i) * .5)) }));
    if (t < 7) word('re', x - W('re'), Y0, FS, i => { const u = ramp(t, i ? 0 : 2, i ? 3 : 5); return u >= 1 ? null : { dy: 220 * u * u, a: 1 - u } });
    const x0 = XD() - W('all '); word('all', x0, Y0, FS, i => { const h = 24 - 6 * i, d = t - (h - 9); if (d < 0) return null; const u = clamp(d / 9), b = t > h ? 9 * exp(-(t - h) / 2) * cos((t - h) * 1.3) : 0; return { dx: -760 * Math.pow(1 - u, 1.6) - b, k: .28 * (1 - u) - .02 * b, dy: -26 * w * Math.abs(sin((t - H) * .85 - (6 - i) * .5)) } });
    const d = t - (H - 9); if (d >= 0) { const u = d / 9, xs = XD() + W('set'); letter('.', xs, Y0, FS, u < 1 ? { dy: -1250 * (1 - u * u), r: 200 * (1 - u), py: 0 } : { dy: -46 * Math.abs(sin((u - 1) * 3.0)) * exp(-(u - 1) * 2.2), sy: 1 - .3 * kick(t, H, 1.6) }) } burst(XD() + W('set') + 26, Y0 - 16, t - H - .3, { n: 11, r0: 46, r1: 170, d: 7, lw: 9, a0: 160, a1: 380 }) },
  s08_mark(t) {              // everybody leaves
    if (t > 14) return; const x0 = XD() - W('all '); word('all set.', x0, Y0, FS, i => { const u = ramp(t, i * .8, i * .8 + 7); return u >= 1 ? null : { dy: 240 * u * u, a: 1 - u } }) },
};
let START_ = { x: 137, y: 1245, px: 385 };
// The clock: it runs from set to set, and it runs backwards once.
const CK = [[56, 420], [72, 420], [84, 560], [144, 560], [154, 705], [204, 705], [214, 790], [288, 790], [300, 1035], [350, 1035], [360, 1090], [371, 1040], [384, 1040], [394, 1065], [408, 1065], [420, 1085], [432, 1085], [444, 1100], [516, 1109], [528, 1110]];
const clock = f => { if (f >= 528) return 1110; for (let i = 1; i < CK.length; i++) if (f < CK[i][0]) return mix(CK[i - 1][1], CK[i][1], smooth(ramp(f, CK[i - 1][0], CK[i][0]))); return 1110 };
function over(f, s, t) {
  if (s === 's08_mark') cta(f - 612, ['Who sets', 'your stage?'], { yb: 1400, at: 24, press: 48, out: 104 });
  if (f < 56 || f > 552) return; const k = back(ramp(f, 56, 63), 1.6) * (1 - smooth(ramp(f, 542, 550))) * (1 + .10 * kick(f, 528, 3.5) * cos((f - 528) * .8)); if (k <= 0) return; g.font = PF; const m = Math.round(clock(f)), S = String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'), D = Math.max(...'0123456789'.split('').map(d => g.measureText(d).width)), cw = g.measureText(':').width, tw = 4 * D + cw, tick = back(ramp(f, 529, 535), 2.2);
  pill(tw + 52 * clamp(tick), k, BLU, (x, y) => { let q = x; for (const c of S) { const w = c === ':' ? cw : D; g.fillText(c, q + (w - g.measureText(c).width) / 2, c === ':' ? y - 2 : y); q += w } if (tick > 0) { g.strokeStyle = WHI; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round'; g.setLineDash([60 * tick, 200]); g.beginPath(); g.moveTo(x + tw + 18, y - 14); g.lineTo(x + tw + 29, y - 3); g.lineTo(x + tw + 50, y - 28); g.stroke(); g.setLineDash([]) } });
}
