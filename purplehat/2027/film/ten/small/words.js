// "It starts small." Few words, each on its beat. Red words stand behind the things in front (the masks come from run.py), white ones in front of everything.
const FS = 120, STAY = '', GAP = '', act = {}, NAMEAT = {}, X0 = 90, RW = 870;
const fit = (s, px, w = RW) => { const k = wid(s, X(px)); return k > w ? px * w / k : px };
// one line, word by word; at = the frame of each word; every word lands hard: a little too big, then still
function hit(s, x, y, px, f, at, b, o = {}) {
  if (f >= b) return; const { col = RED, big = 1.22, cx = null, shake = [], fn = null, d = 4 } = o; let q = cx === null ? x : cx - wid(s, X(px)) / 2, jx = 0, jy = 0; for (const h of shake) if (f >= h && f < h + 6) { const k = 13 * Math.exp(-(f - h) / 1.7); jx += k * Math.sin((f - h) * 2.4 + 1); jy += k * Math.cos((f - h) * 3.1) }
  s.split(' ').forEach((w, i) => { const a = at[Math.min(i, at.length - 1)], ww = wid(w, X(px)); if (f >= a) { const u = ramp(f, a, a + d), k = 1 + (big - 1) * (1 - u) * (1 - u); g.save(); g.translate(q + ww / 2 + jx, y - px * .34 + jy); g.scale(k, k); g.translate(-ww / 2, px * .34); fn ? word(w, 0, 0, px, j => fn(j, i, a), col) : word(w, 0, 0, px, null, col); g.restore() } q += wid(w + ' ', X(px)) });
}
function over(f) {
  // the watch: one word to a tick; the flap blows them away
  if (f < 122) { const L = [['This is how', 1338, [12, 18, 24]], ['2026 ends.', 1466, [36, 48]]], px = 122; for (const [s, y, at] of L) { if (f < 109) hit(s, X0, y, px, f, at, 109, { col: WHI, big: 1.1 }); else { let q = 0; [...s].forEach((c, i) => { if (c !== ' ') { const x = X0 + wid(s.slice(0, i), X(px)), t = f - 108.4, dx = x - 575, dy = y - 700, l = Math.hypot(dx, dy), v = 62 * Math.exp(-i * .02); letter(c, x, y, px, { a: 1 - smooth(ramp(f, 113, 121)), dx: dx / l * v * t, dy: dy / l * v * t * .8 + 2.2 * t * t, r: (i % 2 ? 1 : -1) * 9 * t }, WHI) } }) } } }
  // the storm
  hit('You', X0, 470, 200, f, [132], 179, { shake: [144, 153, 162, 168, 171] }); hit('fought.', X0, 660, fit('fought.', 214), f, [138], 179, { shake: [144, 153, 162, 168, 171, 174] });
  // under: the words sink with the ship
  if (f >= 183 && f < 208) { const k = Math.pow(ramp(f, 192, 208), 2.1) * 620; g.save(); g.beginPath(); g.moveTo(0, 0); g.lineTo(1080, 0); for (let x = 1080; x >= 0; x -= 30) g.lineTo(x, 802 + .30 * x + 9 * Math.sin(x * .021 + f * .35)); g.closePath(); g.clip(); hit('You went', X0, 520 + k, 172, f, [183, 185], 208, { col: WHI, d: 3 }); hit('under.', X0, 700 + k * 1.05, 214, f, [188], 208, { col: WHI, d: 3 }); g.restore() }
  // back up: behind the duck, in the sky
  hit('And came', X0, 470, fit('And came', 190), f, [214, 217], 291, { big: 1.35 }); hit('back up.', X0, 672, fit('back up.', 214), f, [221, 224], 291, { big: 1.35 });
  // weird
  if (f >= 309 && f < 354) { const w = (j, i, a) => { const t = f - a; return { r: 16 * Math.sin(t * .23 + j * 1.9) * ramp(f, a, a + 14), dy: 16 * Math.sin(t * .31 + j * 1.3), sx: j === 3 ? -1 : 1 } }; hit('It got', 0, 905, 150, f, [309, 315], 354, { col: WHI, cx: 540, big: 1.6 }); hit('weird.', 0, 1105, 240, f, [321], 354, { col: WHI, cx: 540, big: 2., fn: w }) }
  // the street
  hit('You showed', X0, 450, fit('You showed', 170), f, [382, 385], 491, { big: 1.15 }); hit('up', X0, 640, 214, f, [394], 491, { big: 1.15 }); hit('anyway.', 0, 1120, fit('anyway.', 250, 840), f, [468], 491, { col: WHI, cx: 540, big: 1.5 });
  // one word to a picture
  hit('You', 0, 1418, 330, f, [494], 528, { col: WHI, cx: 525, big: 1.3 }); hit('won', 0, 1418, 330, f, [530], 564, { col: WHI, cx: 525, big: 1.3 }); hit('some.', 0, 1418, fit('some.', 330, 850), f, [566], 600, { col: WHI, cx: 525, big: 1.3 });
  // the tree goes by, and one word is another one
  const lv = f < 660 ? 'You loved' : 'You lost'; if (f >= 612 && f < 706) { hit(lv, X0, 455, 138, f, [612, 618], 706, { big: 1.0 }); hit('someone.', X0, 600, 138, f, [624], 706, { big: 1.0 }) }
  // mom
  hit('You', X0, 1290, 170, f, [742], 767, { col: WHI, shake: [742, 750, 753, 756, 759, 762], big: 1.5 }); hit('panicked.', X0, 1462, fit('panicked.', 190), f, [745], 767, { col: WHI, shake: [745, 750, 753, 756, 759, 762], big: 1.5 });
  // everybody
  const p1 = fit('And you made it', 112), p2 = fit('through all of it.', 112); hit('And you made it', X0, 420, p1, f, [776, 779, 782, 788], 827, { big: 1.12 }); hit('through all of it.', X0, 546, p2, f, [794, 797, 800, 803], 827, { big: 1.12 });
  // the dark
  hit('Not alone.', 0, 1300, 128, f, [930, 938], 970, { col: WHI, cx: 540, big: 1.0 });
  hit('Happy', 0, 560, 150, f, [1000], 1031, { cx: 540, big: 1.3 });
}
