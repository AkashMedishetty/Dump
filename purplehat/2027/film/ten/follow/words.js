// "Follow your dot." Every line is led in by a dot: it runs ahead, the words come after it, and where it stops is the full stop.
const FS = 104, STAY = '', GAP = '', XL = 90;
function led(q, t, a, b, o = {}) {          // q: lines (the last one without its full stop); a: the dot sets off; b: all gone
  if (t < a || t > b) return; const { px = FS, y = 1474, col = RED, dc = BLU, v = 62 } = o, r = px * .115, L = q.map(s => wid(s, X(px))), n = q.length, Y = j => y - (n - 1 - j) * px * 1.1, tm = L.map(w => w / v); let T = a, st = [], out = in3(ramp(t, b - 7, b));
  q.forEach((s, j) => { st.push(T); T += tm[j] + (j < n - 1 ? 3 : 0) }); let dx, dy, hop = 0;
  if (t < st[0] + tm[0] || n === 1) { dx = mix(XL - 40, XL + L[0] + r * 1.9, out3(ramp(t, a, a + tm[0] + 2))); dy = Y(0) } else { const u = smooth(ramp(t, st[0] + tm[0], st[1])); dx = t < st[1] ? mix(XL + L[0], XL - 20, u) : mix(XL - 20, XL + L[1] + r * 1.9, out3(ramp(t, st[1], st[1] + tm[1] + 2))); dy = mix(Y(0), Y(1), u); hop = -34 * sin(PI * u) }
  g.save(); g.translate(0, 46 * out); g.globalAlpha = 1 - out;
  q.forEach((s, j) => { for (let i = 0; i < s.length; i++) { if (s[i] === ' ') continue; const x = wid(s.slice(0, i), X(px)), front = t < st[j] ? -1 : (j < n - 1 && t >= st[j] + tm[j]) ? 1e4 : dx - XL - 10 + px * 2 * ramp(t, st[j] + tm[j] - 2, st[j] + tm[j] + 3), u = clamp((front - x) / (px * 1.5)); if (u <= 0) continue; letter(s[i], XL + x, Y(j), px, { dy: 26 * (1 - out3(u)), a: ramp(u, 0, .5) * (1 - out), r: -10 * (1 - out3(u)) }, col) } });
  const land = T + 1, k = 1 + .5 * kick(t, land, 2.4) * cos((t - land) * 1.1); g.globalAlpha = (1 - out) * ramp(t, a, a + 2); g.globalCompositeOperation = 'source-over'; g.fillStyle = dc; g.beginPath(); g.ellipse(dx, dy - r + hop, r * k * (t < T ? 1.25 : 1), r * (2 - k) * (t < T ? .9 : 1), 0, 0, 7); g.fill(); g.restore() }
const act = {
  d05_mark(t) {
    const o = 1 - smooth(ramp(t, 100, 107)), put = (s, f, y, a) => { g.save(); g.font = f; g.fillStyle = RED; g.textAlign = 'center'; g.globalAlpha = o * smooth(ramp(t, a, a + 6)); g.fillText(s, 540, y + 16 * (1 - out3(ramp(t, a, a + 8)))); g.restore() };
    put('PurpleHat Events', '62px S', 1096, 36); put('We compose experiences.', '46px M', 1172, 42);
    cta(t - 48, ['Who shows', 'them the way?'], { y: 452, px: 88, yb: 1340, at: 16, press: 36, out: 58 }) },
};
// The pill: its own small dot goes ahead of the text, and hops when the big one hops.
const HOP = [36, 48, 54, 100, 103, 106, 150, 224, 243, 247, 250, 253, 331, 346, 361, 408];
function over(f, s, t) {
  led(['Follow', 'your dot'], f, 41, 100); led(['Everybody', 'gets their own'], f, 154, 210, { px: 100 }); led(['Coffee', 'included'], f, 260, 296, { v: 80 }); led(['Row C,', 'seat 14'], f, 409, 439, { dc: WHI, v: 80 }); led(['40 seconds', 'early'], f, 441, 471, { dc: WHI, v: 90 });
  const k = back(ramp(f, 6, 13), 1.6) * (1 - in3(ramp(f, 578, 585))); if (k <= 0) return; g.font = PF; const A = 'Concept study', B = 'Experiential tech', u = smooth(ramp(f, 500, 508)), wa = g.measureText(A).width, wb = g.measureText(B).width, h = HOP.reduce((m, b) => Math.max(m, f >= b - 4 && f < b + 3 ? sin(PI * (f - b + 4) / 7) : 0), 0);
  pill(mix(wa, wb, u) + 34, k, BLU, (x, y) => { g.beginPath(); g.arc(x + 9, y - 14 - 16 * h, 9, 0, 7); g.fill(); g.globalAlpha = 1 - ramp(u, 0, .5); g.fillText(A, x + 34, y); g.globalAlpha = ramp(u, .5, 1); g.fillText(B, x + 34, y); g.globalAlpha = 1 });
}
