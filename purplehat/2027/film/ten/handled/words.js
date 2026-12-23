// "Handled." The trouble stands above, and does what it means. "handled." never moves: while something is wrong it is only an outline; when the handle is used it is stamped full, and stays.
const FS = 158, STAY = 'handled.', GAP = ' ', UP = 1254, FT = 158, H = { h02_rain: 20, h03_lunch: 40, h04_glass: 30, h05_sound: 40, h06_time: 40, h07_crowd: 50, h08_all: 30 };
const NAMEAT = Object.fromEntries(Object.entries(H).map(([k, v]) => [k, v + 5]));
const top_ = (s, fn) => word(s, X1 - wid(s, X(FT)), UP, FT, fn);
const wave_ = (d, i, a = 1) => d < 0 ? 0 : a * exp(-d / 2.6) * cos(d * 1.5 + i * .5);
// only the outer contour of a word: the letters of this face are made of overlapping pieces, so what lies inside is cut away again
let LC; function hollow(s, x, y, px, lw, fn) {
  if (!LC) { LC = document.createElement('canvas'); LC.width = cv.width; LC.height = cv.height } const q = LC.getContext('2d'), K = cv.width / 1080; q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = 'source-over'; q.clearRect(0, 0, LC.width, LC.height); q.setTransform(K, 0, 0, K, 0, 0); q.font = X(px); q.lineJoin = 'round'; q.strokeStyle = q.fillStyle = RED; q.lineWidth = 2 * lw;
  for (const go_ of [1, 0]) { q.globalCompositeOperation = go_ ? 'source-over' : 'destination-out'; for (let i = 0; i < s.length; i++) { q.globalAlpha = go_ ? fn(i) : 1; const a = x + wid(s.slice(0, i), X(px)); go_ ? q.strokeText(s[i], a, y) : q.fillText(s[i], a, y) } }
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(LC, 0, 0); g.restore() }
// the stamp: comes down on the outline, is a little too flat for a moment, and settles
function stamp(t, h, first) {
  const d = t - h; if (d < -3) { hollow(STAY, LX, Y0, FS, 4.6, i => first ? ramp(t, 2 + i * .9, 6 + i * .9) : 1); return }
  if (d < 0) { const u = in2((d + 3) / 3); g.save(); const cx = (LX + X1) / 2, cy = Y0 - 55; g.translate(cx, cy); g.scale(mix(1.42, 1, u), mix(1.42, 1, u)); g.rotate(mix(-5, 0, u) * PI / 180); g.translate(-cx, -cy); word(STAY, LX, Y0, FS, () => ({ a: .25 + .75 * u })); g.restore(); return }
  const s = exp(-d / 2.2) * cos(d * 1.1); g.save(); g.translate(0, Y0); g.scale(1, 1 - .20 * s); g.translate(0, -Y0); word(STAY, LX, Y0, FS, i => ({ dy: 0, r: 2.2 * s * (i % 2 ? 1 : -1) })); g.restore() }
// a thin white line round the handle, for the moment in which the picture stands still. From ten/where.py: middle, length, thickness, angle
const HB = { h02_rain: [540, 780, 356, 82, -2], h03_lunch: [536, 943, 354, 62, 0], h04_glass: [540, 851, 330, 62, 0], h05_sound: [542, 762, 328, 72, -1], h06_time: [541, 632, 160, 34, 1], h08_all: [541, 762, 154, 40, -3] };
function outline_(t, h, b) { if (!b || !b[2]) return; const d = t - h, a = d < -.5 ? 0 : d < 3 ? 1 : 1 - ramp(t, h + 3, h + 7), k = 1 + .10 * out3(ramp(t, h + 3, h + 7)); if (a <= 0) return; g.save(); g.globalAlpha = a; g.translate(b[0], b[1]); g.rotate(-b[4] * PI / 180); g.scale(k, k); const w = b[2] + 52, q = b[3] + 44; g.strokeStyle = WHI; g.lineWidth = 7; g.beginPath(); g.roundRect(-w / 2, -q / 2, w, q, q / 2); g.stroke(); g.restore() }
const go = (t, n) => in3(ramp(t, n - 5, n));                                               // the trouble leaves just before the cut
const act = {
  h01_door() {},
  h02_rain(t, n) {           // drips down letter by letter; at the stamp it is swept up a little by the wind of the umbrella
    top_('rain', i => { const a = 1 + [2.6, 0, 4, 1.4][i], u = ramp(t, a, a + 6), y = u < 1 ? -1300 * (1 - u * u) : 0, d = t - a - 6; return u <= 0 ? null : { dy: y + 9 * wave_(d, 0) , sy: 1 + (u < 1 ? .28 * u : 0) - .16 * wave_(d, 0), sx: 1 + .08 * wave_(d, 0), a: 1 - go(t, n) } }); stamp(t, H.h02_rain, true) },
  h03_lunch(t, n) {          // lies there, is tossed with the pan, turns over once, and lands
    top_('lunch', i => { const a = ramp(t, 1 + i, 4 + i), u = ramp(t, 13 + i * .7, 38 + i * .5), h = u > 0 && u < 1 ? 1 - Math.pow(Math.abs(2 * u - 1), 2.4) : 0, d = t - 38 - i * .5; return a <= 0 ? null : { a: Math.min(a, 1 - go(t, n)), dy: -h * (150 + 60 * hash(i, 2)) + 10 * wave_(d, 0) + (t < 12 ? 12 * smooth(ramp(t, 7, 11)) : 12 * (1 - ramp(t, 12, 14))), r: 360 * smooth(u) * (i % 2 ? 1 : -1), py: 1 } }); stamp(t, H.h03_lunch) },
  h04_glass(t, n) {          // comes down far too fast, stops, shivers; at the stamp every letter chinks once
    const h = H.h04_glass, u = ramp(t, 1, 19), y = -1200 * Math.pow(1 - u, 1.25); top_('glass', i => { const c = kick(t, h + i * 2.2, 2.2), s = t > 19 && t < h ? 5 * exp(-(t - 19) / 5) * sin(t * 2.6 + i * 1.7) : 0; return t < 1 ? null : { dy: y + (t < 19 ? 0 : 8 * wave_(t - 19, 0)), r: s + 9 * c * cos((t - h) * 2.1 + i), a: 1 - go(t, n) } });
    [0, 1, 2, 3, 4].forEach(i => { const w = wid('glass', X(FT)), x = X1 - w + wid('glass'.slice(0, i), X(FT)) + wid('glass'[i], X(FT)) * .75; burst(x, UP - 100, t - h - i * 2.2, { n: 5, r0: 14, r1: 74, d: 6, lw: 6, a0: 215, a1: 325 }) }); stamp(t, h) },
  h05_sound(t, n) {          // gone quiet: small and grey; back at full level when the microphone sits
    const h = H.h05_sound, on = back(ramp(t, h, h + 5), 2.2); top_('sound', i => { const a = ramp(t, 2 + i * 1.2, 6 + i * 1.2), lv = t < h ? .30 + .10 * Math.abs(sin(t * 1.1 + i * 1.9)) * (1 - ramp(t, 10, 22)) : mix(.30, 1, on) + .34 * exp(-(t - h) / 7) * sin((t - h) * 1.05 - i * .9); return a <= 0 ? null : { sy: Math.max(.05, lv), a: a * (1 - go(t, n)) } }); stamp(t, h) },
  h06_time(t, n) {           // every letter stands wrong, like a hand that ran on; they are turned back click by click
    const h = H.h06_time, u = ramp(t, 14, h) * 6, k = Math.floor(Math.min(u, 5.999)), q = u > 0 ? Math.min(1, (k + back((u - k) * 1.6, 1.6)) / 6) : 0; top_('time', i => { const a = ramp(t, 2 + i, 6 + i); return a <= 0 ? null : { r: (i % 2 ? -1 : 1) * [150, 90, 180, 120][i] * (1 - q), py: 1, a: a * (1 - go(t, n)) } }); stamp(t, h) },
  h07_crowd(t, n) {          // too many at once: they push in from the left, shoulder to shoulder, and bump into each other
    const h = H.h07_crowd; top_('crowd', i => { const a = 3 + (4 - i) * 5, u = out3(ramp(t, a, a + 9)), later = [0, 1, 2, 3, 4].reduce((s, j) => s + (j < i ? wave_(t - (3 + (4 - j) * 5) - 6, 0, 13) : 0), 0), calm_ = 1 - ramp(t, h - 2, h + 3), st = t / 10 * PI + i * 1.3; return t < a ? null : { dx: -1000 * (1 - u) + later * calm_, dy: -Math.abs(sin(st)) * 15 * calm_, r: 5 * cos(st) * calm_, a: 1 - go(t, n) } }); stamp(t, h) },
  h08_all(t, n) {            // the wave of the handles goes through both lines
    small('Event management', t, 35, 64);
    const h = H.h08_all, go2 = in3(ramp(t, 58, 65)), dip = (t, x) => { const u = t - h + 1 - x; return u <= 0 ? 0 : 18 * (back(u / 3, 1.6) - back((u - 5) / 6, 1.5)) }; top_('all', i => { const u = ramp(t, 4 + i * 4, 9 + i * 4); return u <= 0 ? null : { sy: Math.max(.02, back(u, 2)), r: dip(t, i * 1.2) + dip(t - 30, i * 1.2), py: 1, a: 1 - go2 } });
    if (t < h) stamp(t, h); else { const d = t - h, s = exp(-d / 2.2) * cos(d * 1.1); g.save(); g.translate(0, Y0); g.scale(1, 1 - .20 * s); g.translate(0, -Y0); word(STAY, LX, Y0, FS, i => ({ r: dip(t, 2 + i * 1.2) + dip(t - 30, 2 + i * 1.2), py: 1, a: 1 - go2 })); g.restore() } },
  h09_mark(t) { cta(t - 56, ['Who handles', 'your event?'], { y: 290, px: 80, yb: 1290, at: 16, press: 44, out: 82 }) },          // the mark under it is the answer
};
// The pill brings the trouble like a message, shaking; the tick comes with the stamp.
const MSG = { h02_rain: ['Rain at 4', 4], h03_lunch: ['200 more for lunch', 5], h04_glass: ['The trophy is glass', 5], h05_sound: ['Mic 2 is dead', 5], h06_time: ['The speaker is late', 5], h07_crowd: ['Everybody is early', 5], h08_all: ['Anything else?', 7] };
function over(f, s, t) {
  outline_(t, H[s], HB[s]); const m = MSG[s]; if (!m) return; const [tx, a] = m, h = H[s], n = CUTS.find(c => c[0] === s); const len = n[2] - n[1], k = back(ramp(t, a, a + 6), 1.9) * (1 - in3(ramp(t, len - 4, len))); if (k <= 0) return; g.font = PF; const w = g.measureText(tx).width, u = s === 'h08_all' ? 0 : back(ramp(t, h, h + 6), 2.2), sh = t < h ? 9 * exp(-Math.max(0, t - a - 5) / 5) * sin(t * 2.9) * ramp(t, a + 3, a + 5) : 0, p = 1 + .10 * kick(t, h, 3) * cos((t - h) * .9);
  g.save(); g.translate(sh, 0); pill(w + 54 * clamp(u), k * p, IND, (x, y) => { g.fillText(tx, x, y); if (u > 0) { g.strokeStyle = WHI; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round'; g.setLineDash([62 * clamp(u), 300]); g.beginPath(); g.moveTo(x + w + 20, y - 14); g.lineTo(x + w + 31, y - 3); g.lineTo(x + w + 52, y - 28); g.stroke(); g.setLineDash([]) } }); g.restore();
}
