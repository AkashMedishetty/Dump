// "Free to gather." Everything stands on one left edge. "No" stands still while lock, walls and front row fall away under it.
const FS = 152, STAY = 'No', GAP = '', XL = 90, Y1 = 1256, Y2 = 1404, L_ = (s, y, fn, px = FS, col) => word(s, XL, y, px, fn, col), clack = (f, h, i, a = 12) => -a * kick(f, h, 3) * Math.abs(sin((f - h) * .9 - i * .6));
const OUT = (f, a, b) => 1 - smooth(ramp(f, a, b));
function lines(f) {
  if (f >= 16 && f < 172) { const o = OUT(f, 164, 171); L_('No', Y1, i => { const u = back(ramp(f, 16 + i * 2, 24 + i * 2), 1.7); return u <= 0 ? null : { sy: Math.max(.02, u), a: o, dy: [57, 113, 126, 140, 154].reduce((q, h) => q + clack(f, h, i, 9), 0) } }) }
  if (f >= 19 && f < 58) L_('lock.', Y2, i => { const u = back(ramp(f, 19 + i * 1.6, 26 + i * 1.6), 1.7), d = Math.max(0, f - 44 - i * .8), a = d * d * 4.2; return u <= 0 ? null : { sy: Math.max(.02, u), dy: a, r: d * (2.2 + i) * (i % 2 ? 1 : -1), py: 1 } });          // comes loose and falls, like the lock
  if (f >= 64 && f < 114) L_('walls.', Y2, i => { const u = out3(ramp(f, 64, 74)), q = in3(ramp(f, 100, 113)), side = i < 3 ? -1 : 1; return { dx: side * (300 * (1 - u) * 0 + 900 * q), sx: mix(.02, 1, u), a: Math.min(1, u * 2) } });          // opens to both sides
  if (f >= 118 && f < 172) { const o = OUT(f, 164, 171), n = 'front row.'; L_(n, Y2, i => { const h = [126, 140, 154][i < 3 ? 0 : i < 6 ? 1 : 2], u = back(ramp(f, h - 6, h + 1), 1.4); return u <= 0 ? null : { sy: Math.max(.02, u), a: o, dy: clack(f, h, i, 16) } }) }          // stands up with the chairs
  if (f >= 176 && f < 242) { const o = OUT(f, 233, 241); L_('1,000', Y1, i => { const h = 178 + i * 3.5, u = back(ramp(f, h - 5, h + 2), 1.6); return u <= 0 ? null : { sy: Math.max(.02, u), a: o, dy: clack(f, h, i, 14) } }); L_('chairs.', Y2, i => { const h = 192 + i * 3.5, u = back(ramp(f, h - 5, h + 2), 1.6); return u <= 0 ? null : { sy: Math.max(.02, u), a: o, dy: clack(f, h, i, 14) } }) }
  if (f >= 244 && f < 306) { const o = OUT(f, 297, 305), q = (f0, i) => { const u = smooth(ramp(f, f0 + i * 1.1, f0 + 11 + i * 1.1)); return u <= 0 ? null : { sx: Math.max(.03, u), a: Math.min(1, u * 1.6) * o } }; L_('All of them', 1290, i => q(244, i), 100); L_('face each other.', 1398, i => q(258, i), 100) }          // every letter turns to face the front
  if (f >= 312 && f < 366) { const o = OUT(f, 357, 365), H = i => hash(i, 3) - .5; const come = (s, y, k0) => L_(s, y, i => { const u = out5(ramp(f, 312 + 14 * hash(i + k0, 1), 334 + 10 * hash(i + k0, 2))); return u <= 0 ? null : { dx: (1 - u) * 900 * (H(i + k0) > 0 ? 1 : -1) * (.5 + hash(i + k0, 5)), dy: (1 - u) * 700 * H(i + k0 + 7), r: (1 - u) * 160 * H(i + k0 + 2), a: Math.min(1, u * 1.5) * o, py: 1 } }); come('Free', Y1, 0); come('to gather.', Y2, 9) }          // from everywhere, and they meet
}
const act = {};
const mid = (s, face, px, y, f, a, b) => { const o = OUT(f, b - 7, b); if (f < a || o <= 0) return; g.save(); g.font = px + 'px ' + face; g.fillStyle = RED; let x = 540 - g.measureText(s).width / 2; s.split(' ').forEach((q, i) => { const u = out3(ramp(f, a + i * 2.5, a + i * 2.5 + 12)); if (u > 0) { g.globalAlpha = u * o; g.fillText(q, x, y + 22 * (1 - u)) } x += g.measureText(q + ' ').width }); g.restore() };
function over(f) {
  lines(f); mid('Happy', 'X', 72, 392, f, 366, 468); mid('Independence Day', 'X', 72, 472, f, 370, 468); mid('PurpleHat Events', 'S', 66, 1000, f, 376, 468); mid('We compose experiences.', 'M', 46, 1066, f, 384, 468);
  cta(f - 406, ['Who brings', 'everyone together?'], { y: 1176, px: 68, yb: 1364, at: 14, press: 42, out: 60 });
  const k = back(ramp(f, 6, 13), 1.6) * (1 - smooth(ramp(f, 462, 468))); if (k > 0) { g.font = PF; const s = '15 August'; pill(g.measureText(s).width, k, IND, (x, y) => g.fillText(s, x, y)) }
}
