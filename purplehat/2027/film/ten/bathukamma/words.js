// "Flower by flower." One line at a time, and every line moves the way the flowers do: set down one by one, in rings, in a round dance, on the water.
const FS = 80, STAY = 'by', GAP = ' ', YL = 1446;
const mid = (s, px = FS) => 540 - wid(s, X(px)) / 2, line = (s, fn, px = FS, y = YL) => word(s, mid(s, px), y, px, fn);
// a letter set down like a flower: from above, turning, flat for a moment, then full
const set = (t, h, i, k = 1) => { const u = ramp(t, h - 4, h), d = t - h; if (u <= 0) return null; const q = d >= 0 ? .26 * exp(-d / 2.2) * cos(d * 1.4) : 0; return { dy: -150 * (1 - u) * (1 - u) * k, r: 40 * (1 - u) * (i % 2 ? 1 : -1), sx: 1 + (1 - u) * .7 + q * .6, sy: 1 + (1 - u) * .7 - q, a: ramp(u, 0, .4), py: 1 } };
const go = (p, u, dy = 0) => p && u > 0 ? { ...p, a: (p.a ?? 1) * (1 - u), dy: (p.dy || 0) + dy * u } : p;
const act = {
  b01_plate(t) { const s = 'Flower by flower.'; line(s, i => { const k = s.slice(0, i + 1).replace(/ /g, '').length - 1; return go(set(t, 4 + k * 1.5, i), smooth(ramp(t, 44, 48)), 30) }) },
  b02_rings(t) { const s = 'Ring by ring.', out = smooth(ramp(t, 90, 97)); line(s, i => { const p = set(t, 6 + i * 1.5, i); if (!p) return p; for (let b = 24; b < 88; b += 12) { const d = t - b - i * .45; if (d > 0 && d < 7) p.dy -= 16 * sin(PI * d / 7) } return go(p, out, 26) }) },
  b03_circle(t) { const s = 'Everybody round it.', out = smooth(ramp(t, 89, 95)); line(s, i => { const c = 540 - mid(s, 78), x = mid(s, 78) + wid(s.slice(0, i), X(78)) - 540, p = set(t, 7 + i * .9, i); if (!p) return p; const th = 2 * PI * (t / 48) + i * .33; p.dy += 9 * sin(th); p.r += 2.2 * cos(th); return go(p, out, -26) }, 78) },
  b04_water(t) { const s = 'Then let it go.', out = t => smooth(ramp(t, 80, 94)); line(s, i => { const u = smooth(ramp(t, 8 + i * 1.3, 20 + i * 1.3)); if (u <= 0) return null; const w = out(t - i * .35); return { a: u * (1 - w), dy: 26 * (1 - u) + 6 * sin(t * .10 + i * .42) - 110 * w, dx: 26 * w * sin(i * 1.7), r: 1.6 * cos(t * .10 + i * .42) + 10 * w * sin(i * 2.3) } }) },
  b05_mark(t) {
    const out = smooth(ramp(t, 111, 117)); cta(t - 46, ['Who brings', 'everybody round?'], { y: 410, px: 80, yb: 1424, at: 16, press: 38, out: 71 }); for (const [s, y, a] of [['Bathukamma', 1062, 14], ['Subhakankshalu.', 1142, 20]]) line(s, i => go(set(t, a + i * .8, i, .5), out), 68, y);
    const fade = (s, f, y, a, col) => { g.save(); g.font = f; const w = g.measureText(s).width; g.fillStyle = col; for (let i = 0; i < s.length; i++) { const u = ramp(t, a + i * .4, a + 7 + i * .4); if (u <= 0) continue; g.globalAlpha = u * (1 - out); g.fillText(s[i], 540 - w / 2 + g.measureText(s.slice(0, i)).width, y + 18 * (1 - out3(u))) } g.restore() }; fade('PurpleHat Events', '56px X', 1246, 21, RED); fade('We compose experiences.', '40px S', 1302, 24, RED) },
  b06_open() { },
};
// the pill counts the rings; then the days
function over(f, s) {
  if (f < 6 || f > 398) return; const k = back(ramp(f, 6, 12), 1.6) * (1 - smooth(ramp(f, 391, 398))), n = f < 48 ? 1 : Math.min(9, 2 + Math.floor((f - 48) / 12)), days = f >= 192, b = f < 48 ? -99 : days ? 192 : 48 + 12 * (n - 2), u = smooth(ramp(f, b, b + 4)), W0 = g.font; g.font = PF; const wr = g.measureText('Ring 0').width, wd = g.measureText('9 days').width, w = days ? mix(wr, wd, u) : wr, pop = 1 + .07 * kick(f, b, 2.6) * cos((f - b) * .9);
  pill(w, k * (b > 0 ? pop : 1), IND, (x, y) => { const D = PH * .9; if (days) { g.fillText('Ring 9', x, y - D * u); g.fillText('9 days', x, y + D * (1 - u)); return } g.fillText('Ring', x, y); const q = x + g.measureText('Ring ').width; if (n > 1) g.fillText(n - 1, q, y - D * u); g.fillText(n, q, y + (n > 1 ? D * (1 - u) : 0)) }); g.font = W0 }
