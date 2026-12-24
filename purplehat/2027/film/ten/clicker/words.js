// "The clicker." Everybody who speaks gets a name and a job, as in a documentary, and says as little as possible. The time stands at the top left: from 9:58 to 10:00 all is solved.
const FS = 172, STAY = ' ', GAP = '', act = {}, NAMEAT = {}, CS = 84, CF = CS + 'px S', LEAD = 98;
// name, job, from, until; what is said: from, until, lines, each word with the frame at which it falls
const WHO = [['Chair 214', 'Row 9, aisle', 75, 155], ['Microphone 2', 'Stage, left', 159, 239], ['Badge printer', 'Front desk', 243, 311], ['The clicker', 'Missing since 9:40', 315, 395], ['The spare', 'Also missing', 398, 431], ['The spare\u2019s spare', 'On at 10:00', 435, 491], ['Chair 214', 'Not folded', 537, 575]];
const SAID = [
  [1, 41, [[['Somebody', 2], ['put', 7]], [['the', 10], ['clicker', 12]], [['in', 18], ['jelly.', 21]]]], [45, 71, [[['Again.', 46]]]],
  [79, 112, [[['I', 80], ['saw', 83], ['nothing.', 88]]]], [115, 155, [[['I', 116], ['was', 119], ['folded.', 124]]]],
  [163, 199, [[['I', 164], ['hear', 167]], [['everything.', 172]]]], [205, 239, [[['I', 206], ['was', 209]], [['on', 213], ['mute.', 217]]]],
  [317, 347, [[['I\u2019m', 318], ['fine.', 322]]]], [352, 395, [[['They', 353], ['always', 357]], [['pack', 362], ['a', 366], ['spare.', 369]]]],
  [403, 431, [[['About', 404], ['that.', 409]]]], [443, 491, [[['Next', 444], ['slide,', 448]], [['please.', 456]]]]];
const BASE = 1470;
function said([a, b, L], f, top) { if (f < a || f >= b) return; const out = 1 - smooth(ramp(f, b - 3, b)); g.save(); g.font = CF; g.fillStyle = RED; L.forEach((l, i) => { let x = PX; l.forEach(([s, t]) => { const u = out3(ramp(f, t - 1, t + 3)); if (u > 0) { g.globalAlpha = out * u; g.fillText(s, x, top + i * LEAD + 16 * (1 - u)) } x += g.measureText(s + ' ').width }) }); g.restore() }
function who([n, job, a, b], f, y) { if (f < a || f >= b) return; const k = back(ramp(f, a, a + 5), 1.4), u = out3(ramp(f, a + 4, a + 10)); g.save(); g.font = '40px S'; const w = g.measureText(n).width + 56, x = PX; g.globalCompositeOperation = 'source-over'; g.save(); g.translate(x, y + 33); g.scale(k, k); g.translate(-x, -y - 33); g.fillStyle = BLU; g.beginPath(); g.roundRect(x, y, w, 68, 34); g.fill(); g.fillStyle = WHI; g.fillText(n, x + 28, y + 47); g.restore(); g.globalAlpha = u; g.font = '40px M'; g.fillStyle = RED; g.fillText(job, x + w + 24 - 14 * (1 - u), y + 47); g.restore() }
const clock = f => f < 240 ? '9:58 AM' : f < 432 ? '9:59 AM' : '10:00 AM';
function over(f) {
  if (f < 492) { const s = clock(f); g.font = PF; pill(g.measureText(s).width, 1 + .10 * (kick(f, 240, 4) * cos((f - 240) * .9) + kick(f, 432, 4) * cos((f - 432) * .9)), WHI, (x, y) => g.fillText(s, x, y)) }
  WHO.forEach(w => who(w, f, w[0] === 'Badge printer' ? 1400 : 1176)); SAID.forEach(s => { const n = s[2].length; said(s, f, s[0] < 72 ? BASE - (n - 1) * LEAD : 1352) });
  if (f >= 494 && f < 534) { const t = f - 494, s = Math.floor(t / 24) + 7; g.save(); g.fillStyle = WHI; g.font = '44px S'; g.globalAlpha = ramp(t, 3, 6); g.fillText('CAM 2', PX + 10, 296); g.fillText('9:41:' + String(s).padStart(2, '0') + ' AM', PX + 10, 354); if (Math.floor(t / 12) % 2 === 0) { g.beginPath(); g.arc(PX + 214, 281, 15, 0, 7); g.fill() } g.lineWidth = 5; g.strokeStyle = WHI; for (const [x, y, a, b] of [[60, 210, 1, 1], [1020, 210, -1, 1], [60, 1520, 1, -1], [1020, 1520, -1, -1]]) { g.beginPath(); g.moveTo(x + 70 * a, y); g.lineTo(x, y); g.lineTo(x, y + 70 * b); g.stroke() } g.restore() }
  if (f >= 576) { const t = f - 576; say('PurpleHat Events', 'X', 62, 1040, t, 8, 1e6); say('We compose experiences.', 'S', 42, 1102, t, 13, 1e6); cta(t, ['Who packs', 'the spare\u2019s spare?'], { y: 468, px: 62, yb: 1396, at: 16, press: 38, bf: IND, bt: WHI }) } }
