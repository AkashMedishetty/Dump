// "First, this." Two lines at the lower right: "Before the" stands still, what comes after it changes in its own way. Then the answer, quietly.
const FS = 138, STAY = 'the', GAP = ' ', YT = 1262;
const line_ = (s, y, fn, px = FS) => word(s, X1 - wid(s, X(px)), y, px, fn);
function lines(f) {
  const o = 1 - smooth(ramp(f, 184, 192)); if (f >= 14 && f < 192) line_('Before the', YT, i => { const u = out5(ramp(f, 14 + i * .9, 24 + i * .9)); return u <= 0 ? null : { dy: 46 * (1 - u), a: u * o } });
  if (f >= 26 && f < 88) line_('stage.', Y0, i => { const u = back(ramp(f, 26 + i * 1.6, 35 + i * 1.6), 1.3), q = in3(ramp(f, 78, 88)); return u <= 0 ? null : { sy: Math.max(.02, u), a: 1 - q, dy: 70 * q } });                       // stands up, like a set
  if (f >= 94 && f < 138) { const b = kick(f, 98, 9) + .8 * kick(f, 112, 8) + .7 * kick(f, 126, 6); line_('sound.', Y0, i => { const u = ramp(f, 94 + i * 1.2, 99 + i * 1.2); return u <= 0 ? null : { a: Math.min(1, u) * (1 - smooth(ramp(f, 132, 138))), dy: 15 * b * sin(f * 1.9 + i * 1.2), sy: 1 + .10 * b * sin(f * 2.4 + i) } }) }          // shakes with every beat of the drum
  if (f >= 140 && f < 192) line_('lights.', Y0, i => { const t0 = 146 + i * 3, on = f >= t0; return { o: on ? 0 : ramp(f, 140, 145), lw: 3.2, f: on ? 1 : 0, a: o, glow: on ? 26 * kick(f, t0, 4) : 0 } });          // is switched on, one after the other
  if (f >= 236 && f < 314) { const q = 1 - smooth(ramp(f, 302, 312)); line_('First,', YT, i => { const u = smooth(ramp(f, 238 + i * 1.3, 250 + i * 1.3)); return u <= 0 ? null : { a: u * q, dy: 18 * (1 - u) } }); line_('this.', Y0, i => { const u = smooth(ramp(f, 252 + i * 1.6, 264 + i * 1.6)); return u <= 0 ? null : { a: u * q, dy: 18 * (1 - u), glow: 30 * u * (1 - u) } }) }          // comes up with the flames
}
const act = {};
const mid = (s, face, px, y, f, a, b) => { const o = 1 - smooth(ramp(f, b - 7, b)); if (f < a || o <= 0) return; g.save(); g.font = px + 'px ' + face; g.fillStyle = RED; const w = g.measureText(s).width; let x = 540 - w / 2; const W = s.split(' '); W.forEach((q, i) => { const u = out3(ramp(f, a + i * 2.5, a + i * 2.5 + 12)); if (u > 0) { g.globalAlpha = u * o; g.fillText(q, x, y + 22 * (1 - u)) } x += g.measureText(q + ' ').width }); g.restore() };
const HOURS = [[0, '5:41 am'], [88, '5:52 am'], [196, '6:03 am'], [330, '6:14 am']];
function over(f) {
  lines(f); mid('Happy', 'X', 72, 402, f, 350, 464); mid('Ganesh Chaturthi', 'X', 72, 482, f, 354, 464); mid('PurpleHat Events', 'S', 66, 1012, f, 370, 464); mid('We compose experiences.', 'M', 46, 1078, f, 378, 464);
  cta(f - 406, ['Who starts with you?'], { y: 1204, px: 68, yb: 1326, at: 14, press: 42, out: 57, k0: 1.14 });
  if (f < 8 || f > 468) return; let i = 0; while (i < HOURS.length - 1 && f >= HOURS[i + 1][0]) i++; const [a, s] = HOURS[i], p = i ? HOURS[i - 1][1] : s, u = i ? smooth(ramp(f, a, a + 9)) : 1, k = back(ramp(f, 8, 15), 1.6) * (1 - smooth(ramp(f, 460, 467))); g.font = PF; const w = mix(g.measureText(p).width, g.measureText(s).width, u);
  pill(w, k, IND, (x, y) => { let q = x; for (let j = 0; j < s.length; j++) { const c = s[j], d = p[j], wc = g.measureText(s.slice(0, j + 1)).width - g.measureText(s.slice(0, j)).width; if (c === d || u >= 1) g.fillText(c, q, y); else { g.fillText(d, q, y - PH * u); g.fillText(c, q, y + PH * (1 - u)) } q += wc } });
}
