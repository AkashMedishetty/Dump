// "Everyone looks up." "up" never leaves its place; what stands before it is wound, pulled straight, caught. After the cut there is only one small dry caption.
const FS = 134, STAY = 'up', GAP = ' ', NAMEAT = {};
const wobble = (t, h, d = 4) => kick(t, h, d) * cos((t - h) * 1.1), fade = (t, n, d = 5) => 1 - smooth(ramp(t, n - d, n));
const upstay = (t, fn) => stay(i => ({ ...(fn ? fn(i) : {}) }));
const act = {
  u1_wind(t) {               // every letter is wound in, turn after turn, and stops with a jerk
    pre('wind', i => { const u = ramp(t, 3 + i * 2, 17 + i * 2), e = out3(u); return u <= 0 ? null : { r: -540 * (1 - e), sx: .25 + .75 * e, sy: .25 + .75 * e, py: 1, a: ramp(u, 0, .25), dx: 60 * (1 - e) * sin(e * 9) } });
    stay(i => ({ dy: -8 * Math.abs(sin((t + i) * 1.3)) * (t < 23 ? ramp(t, 3, 8) : 0) - 40 * kick(t, 40, 3) * Math.abs(sin((t - 40) * .7)), a: 1 })) },
  u2_straight(t, n) {        // limp and crooked, then pulled tight; at the end the sky pulls it upwards
    const lim = 1 - back(ramp(t, 12, 20), 2.2), go = in3(ramp(t, 72, 80)); pre('straight', i => { const a = ramp(t, 2 + i * .8, 6 + i * .8); return a <= 0 ? null : { a, dy: lim * (26 * sin(i * 1.15 + 1)) - 60 * go, r: lim * (15 * cos(i * 1.15 + 1)), sy: 1 + .7 * go, dx: 5 * wobble(t, 20) } });
    stay(i => ({ dy: -26 * kick(t, 20, 4) * Math.abs(sin((t - 20) * .8 - i * .5)) })) },
  u3_caught(t, n) {          // comes flying from the left and hangs on to "up"
    pre('caught', i => { const u = ramp(t, 10 + (5 - i) * 1.4, 18 + (5 - i) * 1.4), e = out3(u); return u <= 0 ? null : { dx: -700 * (1 - e) + 16 * wobble(t, 20 + (5 - i) * .8, 4), dy: 40 * sin(PI * u) * (i % 2 ? 1 : -1), r: 24 * (1 - e) * (i % 2 ? 1 : -1) + 5 * wobble(t, 21, 5) } });
    stay(i => ({ dx: 16 * kick(t, 19, 3) * cos((t - 19) * 1.2), r: 7 * wobble(t, 19, 5) })) },
  u4_saw(t) {                // both halves saw against each other, along with the threads
    const k = ramp(t, 3, 8) * (1 + ramp(t, 20, 38)), d = 9 * k * sin(PI * t / 5); pre('caught', i => ({ dx: d, dy: 2 * k * sin(t * 2.3 + i) })); stay(i => ({ dx: -d, dy: 2 * k * sin(t * 2.1 + i + 3) })) },
  u5_snap(t) {               // the word is cut as well: it drops out. Silence. Then what one shouts on every roof here
    if (t < 6) { pre('caught', i => ({ dx: -30 * t, dy: 20 * t * t, r: -6 * t })); stay(i => ({ dx: 16 * t, dy: 20 * t * t - 12 * t, r: 5 * t })) }
    if (t >= 6) { g.save(); g.font = '76px S'; g.fillStyle = RED; g.globalAlpha = 1; g.textAlign = 'right'; g.fillText('Kaatey.', X1, 1392); g.restore() } },
  u6_down(t, n) {            // "everyone" rises letter by letter like the hands; "looks" turns its face upwards
    const lx = LX, YU = 596, y1 = YU - FS * .92, hop = i => -16 * Math.abs(sin(t * .16 + i * .8)) * ramp(t, 50, 62) * (1 - ramp(t, 92, 104)), out = fade(t, n, 7);
    word('everyone', X1 - wid('everyone', X(FS)), y1, FS, i => { const u = back(ramp(t, 30 + i * 2.2, 40 + i * 2.2), 2); return u <= 0 ? null : { sy: Math.max(.02, u), a: out, dy: hop(i) - 40 * (1 - out) } });
    word('looks', LX - wid('looks ', X(FS)), YU, FS, i => { const u = back(ramp(t, 52 + i * 1.6, 60 + i * 1.6), 1.6); return u <= 0 ? null : { r: 78 * (1 - u), a: Math.min(out, ramp(t, 52 + i * 1.6, 55 + i * 1.6)), dy: hop(i + 3) - 40 * (1 - out) } });
    word('up', LX, YU, FS, i => { const u = back(ramp(t, 62 + i * 2, 70 + i * 2), 2.6); return u <= 0 ? null : { dy: 90 * (1 - u) + hop(i + 8) - 40 * (1 - out), a: Math.min(out, ramp(t, 62, 65)) } }) },
  u7_all(t, n) {             // the mark is in the sky; the rest is a greeting
    const o = 1 - smooth(ramp(t, 174, 180)); if (o <= 0) return; g.save(); g.globalAlpha = o; g.font = '92px X'; const s = 'Happy Sankranti', w = g.measureText(s).width; g.restore();
    const mv = 56 * smooth(ramp(t, 92, 102)); word(s, 540 - w / 2, 1180 - mv, 92, i => { const u = back(ramp(t, 40 + i * .9, 48 + i * .9), 2.); return u <= 0 ? null : { dy: 60 * (1 - u), a: Math.min(o, ramp(t, 40 + i * .9, 43 + i * .9)) } });
    [['PurpleHat Events', '50px S', 1290, 58], ['We compose experiences.', '40px M', 1352, 63], ['Hyderabad', '40px M', 1408, 67]].forEach(([s, f, y, a]) => { g.save(); const o = (s === 'Hyderabad' ? 1 - smooth(ramp(t, 92, 98)) : 1) * (1 - smooth(ramp(t, 174, 180))); g.font = f; g.fillStyle = RED; g.textAlign = 'center'; g.globalAlpha = o * smooth(ramp(t, a, a + 6)); g.fillText(s, 540, y - mv + 14 * (1 - out3(ramp(t, a, a + 7)))); g.restore() });
    cta(t - 96, ['Who gets everyone', 'to look up?'], { y: 424, px: 76, yb: 1440, at: 24, press: 44, out: 84 }) },
  u8_spool(t) { stay(i => { const u = back(ramp(t, 6 + i * 2, 14 + i * 2), 2); return u <= 0 ? null : { dy: 70 * (1 - u), a: ramp(t, 6 + i * 2, 9 + i * 2) } }) },
};
// The pill: how high we are. Dry to the end.
const K = [[0, 0], [16, 0], [50, 14], [66, 18], [90, 60], [115, 150], [130, 213], [172, 214], [210, 214], [239, 206], [239.9, 30], [270, 21], [300, 18], [337, 16], [346, 17], [372, 180], [388, 300]];
const high = f => { for (let i = 1; i < K.length; i++) if (f < K[i][0]) return mix(K[i - 1][1], K[i][1], ramp(f, K[i - 1][0], K[i][0])); return 300 };
function over(f, s, t) {
  if (f > 535) return; const k = back(ramp(f, 14, 21), 1.6) * (1 - smooth(ramp(f, 526, 533))) * (1 + .10 * kick(f, 210, 3.5) * cos((f - 210) * .8)); if (k <= 0) return; g.font = PF; const v = high(f), str = f >= 218 && f < 344 ? ' m up, no strings' : ' m up', n = f >= 218 && f < 344 ? smooth(ramp(f, 218, 223)) * (1 - smooth(ramp(f, 338, 344))) : 0;
  const base = ' m up', tw = g.measureText(base).width, ex = g.measureText(', no strings').width, ga = g.globalAlpha; g.globalAlpha = 0; const full = roll(v, 0, 0); g.globalAlpha = ga;
  pill(full + tw + ex * n, k, BLU, (x, y) => { roll(v, x, y); g.fillText(base, x + full, y); if (n > .3) { g.globalAlpha = ramp(n, .3, 1); g.fillText(', no strings', x + full + tw, y); g.globalAlpha = 1 } });
}
