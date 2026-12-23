// "Hi.": captions in the rhythm of speech, the time in the pill, the name at the end.
const FS = 172, STAY = '', GAP = ' ', SX = 90, CY = 1388;
const F = px => `${px}px S`;
// one line of caption, word by word. W: [[word, frame it comes], ...]; from t it stands until t1
function cap(f, W, t1, o = {}) {
  const px = o.px || 80, y = o.y || CY, col = o.col || RED, out = smooth(ramp(f, t1 - 5, t1)); if (f < W[0][1] - 1 || out >= 1) return; g.save(); g.font = F(px); const sp = g.measureText(' ').width; let x = o.mid ? 540 - g.measureText(W.map(w => w[0]).join(' ')).width / 2 : SX;
  for (const [s, t0] of W) { const w = g.measureText(s).width, u = back(ramp(f, t0 - 1, t0 + 5), 1.5), a = ramp(f, t0 - 1, t0 + 2) * (1 - out); if (a > 0) { g.save(); g.globalAlpha = a; g.beginPath(); g.rect(x - 20, y - px * 1.05, w + 60, px * 1.45); g.clip(); g.fillStyle = col; g.translate(x, y + px * .55 * (1 - u) + px * .25 * out); if (o.fold !== false) { g.transform(1, 0, -.22 * (1 - u), 1, 0, 0); g.scale(1, Math.max(.05, u)) } g.fillText(s, 0, 0); g.restore() } x += w + sp } g.restore();
}
function who(f, s, t0, t1, y) { const k = back(ramp(f, t0, t0 + 6), 1.6) * (1 - smooth(ramp(f, t1 - 5, t1))); if (k <= 0) return; g.save(); g.font = '36px S'; const w = g.measureText(s).width + 52; g.globalCompositeOperation = 'source-over'; g.translate(SX, y); g.scale(k, k); g.fillStyle = BLU; g.beginPath(); g.roundRect(0, -46, w, 66, 33); g.fill(); g.fillStyle = WHI; g.fillText(s, 26, 0); g.restore() }
const act = {};
function over(f) {
  cap(f, [['Ammamma', 28], ['typed', 36], ['hi.', 42]], 84);
  cap(f, [['Her', 112], ['badge.', 117]], 154);
  cap(f, [['Her', 221], ['seat.', 226]], 252);
  cap(f, [['Her', 312], ['way.', 317]], 362);
  cap(f, [['Her', 397], ['certificate.', 402]], 442);
  who(f, 'Ammamma', 476, 519, 1290); cap(f, [['I', 481], ['only', 485], ['said', 490], ['hi.', 496]], 520);
  cap(f, [['That’s', 542], ['all', 547], ['it', 550], ['takes.', 553]], 594, { mid: 1, y: 1100 });
  // the name
  const E1 = 645, L = (s, px, face, y, t0) => { const u = ramp(f, t0, t0 + 8), o = 1 - smooth(ramp(f, E1 - 6, E1)); if (u <= 0 || o <= 0) return; g.save(); g.font = `${px}px ${face}`; g.textAlign = 'center'; g.globalAlpha = smooth(u) * o; g.fillStyle = RED; g.fillText(s, 540, y + 26 * (1 - out3(u))); g.restore() };
  L('PurpleHat Events', 72, 'S', 1062, 594); L('We compose experiences.', 48, 'M', 1140, 600); L('WhatsApp event setups', 40, 'S', 1262, 608);
  // the time: it hardly moves
  const k = back(ramp(f, 4, 11), 1.6) * (1 - smooth(ramp(f, 520, 526))); if (k > 0) { g.font = PF; const n = 4 + smooth(ramp(f, 500, 506)), a = '8:0', wa = g.measureText(a).width, wd = g.measureText('4').width, tail = ' am', w = wa + wd + g.measureText(tail).width; pill(w, k * (1 + .08 * kick(f, 506, 3)), BLU, (x, y) => { g.fillText(a, x, y); const fr = n - 4; g.fillText('4', x + wa, y - PH * .8 * fr); g.fillText('5', x + wa, y + PH * .8 * (1 - fr)); g.fillText(tail, x + wa + wd, y) }) }
}
