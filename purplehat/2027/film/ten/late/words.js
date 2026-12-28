// "Sorry we're late." Two voices: the old man at the door (large white words, close to him) and we (in the year large words on the beat, at the door on white labels). Red words stand behind the things in front (masks of ten/small/run.py), white ones in front of everything.
const FS = 120, STAY = '', GAP = '', act = {}, NAMEAT = {}, X0 = 90, RW = 870;
const fit = (s, px, w = RW) => { const k = wid(s, X(px)); return k > w ? px * w / k : px };
// one line, word by word; at = the frame of each word; every word lands hard: a little too big, then still
function hit(s, x, y, px, f, at, b, o = {}) {
  if (f >= b) return; const { col = RED, big = 1.22, cx = null, shake = [], fn = null, d = 4 } = o; let q = cx === null ? x : cx - wid(s, X(px)) / 2, jx = 0, jy = 0; for (const h of shake) if (f >= h && f < h + 6) { const k = 13 * Math.exp(-(f - h) / 1.7); jx += k * Math.sin((f - h) * 2.4 + 1); jy += k * Math.cos((f - h) * 3.1) }
  s.split(' ').forEach((w, i) => { const a = at[Math.min(i, at.length - 1)], ww = wid(w, X(px)); if (f >= a) { const u = ramp(f, a, a + d), k = 1 + (big - 1) * (1 - u) * (1 - u); g.save(); g.translate(q + ww / 2 + jx, y - px * .34 + jy); g.scale(k, k); g.translate(-ww / 2, px * .34); fn ? word(w, 0, 0, px, j => fn(j, i, a), col) : word(w, 0, 0, px, null, col); g.restore() } q += wid(w + ' ', X(px)) });
}
// when and where: a small pill at the top
function when(s, f, a, b) { if (f < a || f >= b) return; const k = back(ramp(f, a, a + 6), 1.5) * (1 - in3(ramp(f, b - 5, b))); g.font = PF; pill(wid(s, PF), k, BLU, (x, y) => g.fillText(s, x, y)) }
// what we say at the door
const we = (L, f, a, b, y, px = 88) => capLines(L, f, a, b, y, px, 'S');
function over(f) {
  // the door
  when('31 December, 11:58 pm', f, 1, 30);
  hit('You’re late.', X0, 470, fit('You’re late.', 150), f, [40, 45], 95, { col: WHI, big: 1.12 });
  we([[['You', 62], ['won’t', 64], ['believe', 67]], [['our', 71], ['year.', 74]]], f, 62, 96, 1330);
  // the storm
  hit('It began', X0, 470, 170, f, [104, 107], 155, { shake: [120, 129, 138, 144, 147] }); hit('with a storm.', X0, 640, fit('with a storm.', 170), f, [112, 114, 117], 155, { shake: [120, 129, 138, 144, 147, 150] });
  // under: the words sink with the ship
  if (f >= 159 && f < 184) { const k = Math.pow(ramp(f, 168, 184), 2.1) * 620, o = f + 24; g.save(); g.beginPath(); g.moveTo(0, 0); g.lineTo(1080, 0); for (let x = 1080; x >= 0; x -= 30) g.lineTo(x, 802 + .30 * x + 9 * Math.sin(x * .021 + o * .35)); g.closePath(); g.clip(); hit('We went', X0, 520 + k, 172, f, [159, 161], 184, { col: WHI, d: 3 }); hit('under.', X0, 700 + k * 1.05, 214, f, [164], 184, { col: WHI, d: 3 }); g.restore() }
  // back up: behind the duck, in the sky
  hit('We came', X0, 392, fit('We came', 168), f, [190, 193], 267, { big: 1.35 }); hit('back up.', X0, 556, fit('back up.', 176), f, [197, 200], 267, { big: 1.35 });
  // the street
  hit('We worked.', X0, 450, fit('We worked.', 170), f, [296, 300], 407, { big: 1.15 }); hit('A lot.', X0, 620, 170, f, [342, 345], 407, { big: 1.3 });
  // one short sentence to a picture
  hit('We won.', 0, 1418, fit('We won.', 230, 850), f, [410, 413], 444, { col: WHI, cx: 525, big: 1.3 }); hit('We learned.', 0, 1418, fit('We learned.', 230, 850), f, [446, 449], 480, { col: WHI, cx: 525, big: 1.3 });
  hit('We got', X0, 338, fit('carried away.', 150, 850), f, [482, 484], 516, { col: WHI, big: 1.2 }); hit('carried away.', X0, 466, fit('carried away.', 150, 850), f, [488, 491], 516, { col: WHI, big: 1.2 });
  // the tree goes by, and one word is another one
  const lv = f < 576 ? 'We loved' : 'We lost'; if (f >= 528 && f < 622) { hit(lv, X0, 455, 138, f, [528, 534], 622, { big: 1.0 }); hit('someone.', X0, 600, 138, f, [540], 622, { big: 1.0 }) }
  // three in the morning: when the telephone with Mom's message has gone
  hit('We didn’t', X0, 1290, fit('We didn’t', 160), f, [642, 645], 683, { col: WHI, shake: [658, 666, 669, 672, 675, 678], big: 1.1 }); hit('sleep.', X0, 1462, 190, f, [651], 683, { col: WHI, shake: [658, 666, 669, 672, 675, 678], big: 1.1 });
  // dust
  const p1 = fit('Some days', 128), p2 = fit('we fell apart.', 128); if (f >= 690 && f < 743) { const go = (j, i, a) => { const u = ramp(f, 722 + i * 3 + j * .9, 742 + i * 3 + j * .5); return { a: 1 - u, dx: 90 * u * u, dy: -46 * u * u, r: 20 * u } }; hit('Some days', X0, 420, p1, f, [692, 695], 743, { big: 1.12, fn: go }); hit('we fell apart.', X0, 562, p2, f, [704, 707, 710], 743, { big: 1.12, fn: go }) }
  // the year goes into the hole, letter by letter
  if (f >= 750 && f < 826) { const L = [['And then', 372, 118, [752, 755]], ['the year', 502, 118, [761, 764]], ['was gone.', 632, 118, [772, 775]]], C = [540, 800]; for (const [s, y, px, at] of L) { let x = X0; s.split(' ').forEach((w, i) => { [...w].forEach((c, j) => { const cx = x + wid(w.slice(0, j), X(px)), u = in2(ramp(f, 796 + (cx + y) * .008, 816 + (cx + y) * .008)), a = at[i]; if (f < a || u >= 1) return; const dx = C[0] - cx, dy = C[1] - y, t = 1.6 * u; letter(c, cx, y, px, { a: 1 - ramp(u, .85, 1), dx: dx * u + 160 * Math.sin(t) * u * (1 - u), dy: dy * u + 120 * Math.cos(t) * u * (1 - u), sx: 1 - .92 * u, sy: 1 - .92 * u, r: 200 * u * u }, RED) }); x += wid(w + ' ', X(px)) }) } }
  // one light
  hit('But your', X0, 470, 150, f, [840, 843], 884, { col: WHI, big: 1.0 }); hit('light was on.', X0, 624, fit('light was on.', 150), f, [848, 852, 855], 884, { col: WHI, big: 1.0 });
  // back at the door
  when('31 December, 11:59 pm', f, 889, 922);
  hit('You’re here', X0, 470, fit('You’re here', 150), f, [893, 897], 923, { col: WHI, big: 1.0 }); hit('now.', X0, 630, 150, f, [901], 923, { col: WHI, big: 1.0 }); { const k = 1 + 1.9 * in2(ramp(f, 934, 950)); if (f < 950) { g.save(); g.translate(540, 1000); g.scale(k, k); g.translate(-540, -1000); hit('Come in.', X0, 322, fit('Come in.', 150), f, [923, 927], 950, { col: WHI, big: 1.12 }); g.restore() } }          // we walk through under it
  // midnight
  hit('Nobody does', X0, 420, fit('Nobody does', 140), f, [968, 971], 1018, { col: WHI, big: 1.2 }); hit('a year alone.', X0, 566, fit('a year alone.', 140), f, [977, 980, 983], 1018, { col: WHI, big: 1.2 });
  // who it was
  we([[['Sorry', 1136], ['we’re', 1139], ['late.', 1142]]], f, 1136, 1230, 300, 84);
}
