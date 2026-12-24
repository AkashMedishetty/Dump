// "Five lines.": the words are printed in the picture. The drawn layer only calls, counts and signs.
const FS = 172, STAY = '', GAP = ' ', S0 = 288, M0 = 352;
const act = {};
function strike(s, x, y, px, f, t0, o = {}) { const u = ramp(f, t0 - 2, t0 + 1), k = f < t0 ? 1.5 - .5 * u : 1 + .05 * exp(-(f - t0) / 2) * cos((f - t0) * 1.6); if (u <= 0) return; g.save(); g.font = `${px}px ${o.face || 'X'}`; const w = g.measureText(s).width; g.globalAlpha = u * (o.a ?? 1); g.translate(x + w / 2, y - px * .3); g.scale(k, k); g.fillStyle = o.col || RED; g.fillText(s, -w / 2, px * .3); g.restore() }          // a word that comes down like type
function row(L, x, y, px, f, out, o = {}) { const a = 1 - smooth(ramp(f, out - 5, out)); if (a <= 0) return; for (const [s, t0] of L) { strike(s, x, y, px, f, t0, { ...o, a }); g.font = `${px}px ${o.face || 'X'}`; x += g.measureText(s + ' ').width } }
function over(f) {
  row([['Send', 4], ['us', 9]], 90, 1262, 132, f, 47); row([['five', 13], ['lines.', 18]], 90, 1400, 132, f, 47);
  row([['That', 318], ['is', 321], ['the', 324]], 90, 1400 + 0, 74, f, 362, { face: 'S', col: BLU }) ; row([['whole', 328], ['brief.', 334]], 90, 1486, 74, f, 362, { face: 'S', col: BLU });
  // the name under the stamp
  const E1 = 524, L = (s, px, face, y, t0) => { const u = ramp(f, t0, t0 + 8), o = 1 - smooth(ramp(f, E1 - 6, E1)); if (u <= 0 || o <= 0) return; g.save(); g.font = `${px}px ${face}`; g.textAlign = 'center'; g.globalAlpha = smooth(u) * o; g.fillStyle = RED; g.fillText(s, 540, y + 24 * (1 - out3(u))); g.restore() };
  L('PurpleHat Events', 72, 'S', 1226, 410); L('We compose experiences.', 48, 'M', 1300, 416);
  cta(f - 444, ['Who needs', 'only five lines?'], { y: 352, px: 84, yb: 1424, at: 18, press: 36, out: 80, col: IND, bf: IND, bt: WHI });
  // the pill
  const P = [[0, 'Planning 2028?'], [56, 'Line 1 of 5'], [104, 'Line 2 of 5'], [152, 'Line 3 of 5'], [196, 'Line 4 of 5'], [248, 'Line 5 of 5'], [396, 'Sent']], X_ = 436; if (f < X_) { let i = 0; while (i + 1 < P.length && f >= P[i + 1][0]) i++; const u = i ? smooth(ramp(f, P[i][0], P[i][0] + 5)) : 1; g.font = PF; const w = q => g.measureText(P[q][1]).width, W = i ? mix(w(i - 1), w(i), u) : w(0); pill(W, (1 + .07 * kick(f, P[i][0], 3) * (i ? 1 : 0)) * (1 - smooth(ramp(f, X_ - 6, X_))), BLU, (x, y) => { if (u < 1) g.fillText(P[i - 1][1], x, y - PH * .8 * u); g.fillText(P[i][1], x, y + PH * .8 * (1 - u)) }) }
}
