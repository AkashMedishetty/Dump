// "Give us a call." Two lines on the left: what kind of call stands above, "call" stays below it. Only "for papers" comes after it.
const FS = 134, STAY = 'call', GAP = ' ', L0 = 90, YA = 1172, YC = 1300, YB = 1420, NAMEAT = { g02_papers: 58, g03_roll: 20, g04_wake: 34, g05_conf: 44, g06_close: 80, g07_good: 34 };
small = function (s, t, t0, t1) { const y = s === 'Abstracts' ? 1486 : 1368, e = s.startsWith('Conferences') ? 56 : t1, n = Math.floor(clamp((t - t0) * 1.4, 0, s.length)), o = smooth(ramp(t, e - 4, e)); if (n <= 0 || o >= 1) return; g.save(); g.font = '46px S'; g.fillStyle = GRN; g.globalAlpha = 1 - o; g.fillText(s.slice(0, n), L0 + 5, y); g.restore() };
const above = (s, fn) => word(s, L0, YA, FS, fn), call = fn => word(STAY, L0, YC, FS, fn), hop = (t, h, i, a = 26, d = 7) => -a * sin(PI * ramp(t, h + i * 1.3, h + d + i * 1.3)), knock = (t, h, i, a = 20, d = 2.6) => -a * kick(t, h, d) * Math.abs(sin((t - h) * .9 + i * .6));
const act = {
  g01_ring() { },
  g02_papers(t) {            // rings itself into its place; "for papers" comes down sheet by sheet; the stamp shakes it all
    call(i => { const u = ramp(t, 3 + i * 2, 12 + i * 2), j = (1 - ramp(t, 14, 24)) * sin(t * 2.6 + i * 1.7); return u <= 0 ? null : { sx: Math.max(.02, back(u, 2.2)), sy: Math.max(.02, back(u, 2.2)), r: 5 * j, py: 1, dy: knock(t, 52, i) } });
    word('for papers', L0, YB, 118, i => { const d = t - (20 + i * 2.6), u = clamp(d / 6); if (d < 0) return null; return { dy: -520 * (1 - u) * (1 - u) + knock(t, 52, i + 3, 24), dx: 60 * sin((1 - u) * 5 + i) * (1 - u), r: 34 * (1 - u) * sin(i * 2.1 + 1), py: 1, a: ramp(d, 0, 2) } }) },
  g03_roll(t) {              // comes rolling, each letter a wheel
    above('roll', i => { const h = 9 + i * 2.6, u = ramp(t, h - 9, h), x = 1000 * Math.pow(1 - u, 2), w = 1.5 * exp(-(t - h) / 5) * sin((t - h) * .9) * (t > h); return u <= 0 ? null : { dx: x, r: x / (FS * .36) * 180 / PI + 6 * w, py: 1 } }); call(i => ({ dy: hop(t, 16, 3 - i, 18) })) },
  g04_wake(t) {              // "call" is still asleep; at seven everything is up
    const H = 26; call(i => { const z = 1 - ramp(t, H, H + 5); return { r: -5 * z + 1.2 * z * sin(t * .22 + i * .5), dy: 7 * z * sin(t * .22 + i * .5) + hop(t, H, i, 64, 10), a: 1 } });
    above('wake-up', i => { const h = H + 1 + i * 1.1, u = back(ramp(t, h, h + 7), 2.8), r = [[27, 38], [43, 54], [58, 70]].reduce((a, [x, y]) => a + (t > x + 8 && t < y ? 1 : 0), 0); return t < h ? null : { sy: Math.max(.03, u), sx: 1 + .10 * sin(PI * ramp(t, h, h + 7)), dy: r * 3 * sin(t * 5.1 + i), r: r * 1.6 * sin(t * 4.1 + i * 1.3) } }) },
  g05_conf(t) {              // the letters lift their heads like the microphones, and the light runs over them
    above('conference', i => { const h = 6 + i * 2.6, u = ramp(t, h, h + 11), b = back(u, 1.8); return u <= 0 ? null : { r: 96 * (1 - b), dy: 8 * (1 - b), a: ramp(t, h, h + 2) } }); call(i => ({ dy: hop(t, 39, i, 22) })) },
  g06_close(t) {             // on the bar it is white and holds its breath; then the near miss
    const H = 52, sh = t > 24 && t < H ? 1 : 0; call(i => ({ dx: sh * 1.6 * sin(t * 3.7 + i), dy: sh * 1.6 * sin(t * 4.3 + i * 2) + hop(t, H + 4, i, 30, 8) }));
    above('close', i => { const h = H + 6 + i * .6, u = ramp(t, h, h + 9), d = t - h - 9, x = 1100 * Math.pow(1 - u, 3), k = -.55 * (1 - u) + (d > 0 ? .34 * exp(-d / 3.2) * cos(d * .75) : 0); return u <= 0 ? null : { dx: x, k } }) },
  g07_good(t) {              // the handset lands, and both words with it
    const L = 26, go = smooth(ramp(t, 49, 56)); if (t > 56) return end(t); if (t < L - 5) { call(i => { const u = in2(ramp(t, i * .5, 6 + i * .5)); return u >= 1 ? null : { dy: -1500 * u, r: 30 * u * (i - 1.5), py: 1 } }); return }
    call(i => ({ dy: t < L ? -1300 * (1 - in2(ramp(t, L - 5, L))) : knock(t, L, i, 30, 3.4), a: 1 - go, dx: -60 * go })); above('good', i => { const u = ramp(t, L - 1 + i * 1.6, L + 6 + i * 1.6); return u <= 0 ? null : { sx: Math.max(.02, back(u, 2.6)), sy: Math.max(.02, back(u, 2.6)), py: 1, a: 1 - go, dx: -60 * go } }) },
};
// who it was, and the number, dialled digit by digit
const NUM = '+91 94913 35814', DIAL = 74;
function end(t) {
  const o = 1 - smooth(ramp(t, 124, 130)); if (o <= 0) return; g.save(); g.globalAlpha = o; g.textAlign = 'center';
  const line = (s, f, y, a, col) => { const n = s.length; g.font = f; const w = g.measureText(s).width; g.textAlign = 'left'; for (let i = 0; i < n; i++) { const u = ramp(t, a + i * .5, a + 6 + i * .5); if (u <= 0) continue; g.save(); g.globalAlpha = o * u; g.fillStyle = col; g.fillText(s[i], 540 - w / 2 + g.measureText(s.slice(0, i)).width, y + 26 * (1 - out3(u))); g.restore() } };
  line('PurpleHat Events', '66px X', 1332, 58, RED); line('We compose experiences.', '42px S', 1394, 64, RED);
  g.font = '50px S'; const w = g.measureText(NUM).width; let q = 0; for (let i = 0; i < NUM.length; i++) { const u = ramp(t, DIAL + q, DIAL + 3 + q); if (NUM[i] !== ' ') q++; if (u <= 0) continue; const b = back(u, 3); g.save(); g.globalAlpha = o; g.fillStyle = BLU; g.translate(540 - w / 2 + g.measureText(NUM.slice(0, i)).width, 1478); g.scale(1, Math.max(.05, b)); g.fillText(NUM[i], 0, 0); g.restore() } g.restore() }
// the call: it comes in, it runs, it holds its breath when time does, it ends
const PC = { g01_ring: BLU, g02_papers: IND, g03_roll: IND, g04_wake: IND, g05_conf: WHI, g06_close: BLU, g07_good: BLU }, IN = 26, OUT = 660;
const secs = f => Math.floor((Math.min(f, 440) - IN) / 24 + (f > 468 ? (f - 468) / 24 + 28 / 24 * smooth(ramp(f, 468, 474)) : 0));
function receiver(x, y, k, r) { g.save(); g.translate(x, y); g.rotate(r); g.scale(k, k); g.lineCap = 'round'; g.lineWidth = 8.5; g.strokeStyle = g.fillStyle; g.beginPath(); g.arc(0, 13, 17, PI * 1.17, PI * 1.83); g.stroke(); for (const s of [-1, 1]) { g.save(); g.translate(s * 15.5, 7); g.rotate(s * .42); g.beginPath(); g.roundRect(-6, -6, 12, 14, 4); g.fill(); g.restore() } g.restore() }
function over(f, s, t) {
  if (f < 3 || f > 706) return; const inc = f < IN, done = f >= OUT, k = back(ramp(f, 3, 10), 1.6) * (1 - smooth(ramp(f, 698, 706))), rg = inc ? [[1, 9], [13, 21]].reduce((a, [x, y]) => a + (f > x + 1 && f < y ? 1 : 0), 0) : 0, v = secs(done ? OUT : f), m = '00:' + String(v).padStart(2, '0'), W0 = g.font; g.font = PF; const TX = inc ? 'Incoming call' : done ? 'Call ended  ' + m : m, D = g.measureText('0').width, w = TX === m ? 5 * D - 14 : g.measureText(TX).width; g.save(); if (rg) { g.translate(PX + 200, PY + PH / 2); g.rotate(.022 * sin(f * 2.6)); g.translate(-PX - 200, -PY - PH / 2) }
  const kk = k * (1 + .09 * kick(f, IN, 3) * cos((f - IN) * .8) + .07 * kick(f, OUT, 3) * cos((f - OUT) * .8)); pill(w + 58, kk, PC[s] || IND, (x, y) => { receiver(x + 19, y - 21, 1, inc ? .35 * rg * sin(f * 2.6) : done ? .0 : -.62); if (TX !== m) g.fillText(TX, x + 58, y); else { let q = x + 58; for (const c of m) { const cw = c === ':' ? D * .5 : D; g.fillText(c, q + (cw - g.measureText(c).width) / 2, y); q += cw } } }); g.restore(); g.font = W0 }
