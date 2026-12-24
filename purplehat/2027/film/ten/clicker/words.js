// "The clicker." Everybody who speaks gets a name and a job, as in a documentary, and says as little as possible. The time stands at the top left: from 9:58 to 10:00 all is solved.
const FS = 172, STAY = ' ', GAP = '', act = {}, NAMEAT = {};
// name, job, from, until; what is said: from, until, lines, each word with the frame at which it falls
const WHO = [['Chair 214', 'Row 9, aisle', 75, 155], ['Microphone 2', 'Stage, left', 159, 239], ['Badge printer', 'Front desk', 243, 311], ['The clicker', 'Missing since 9:40', 315, 395], ['The spare', 'Also missing', 398, 431], ['The spare\u2019s spare', 'On at 10:00', 435, 491], ['Chair 214', 'Not folded', 537, 575]];
const SAID = [
  [1, 41, [[['Somebody', 2], ['put', 7]], [['the', 10], ['clicker', 12]], [['in', 18], ['jelly.', 21]]]], [45, 71, [[['Again.', 46]]]],
  [79, 112, [[['I', 80], ['saw', 83], ['nothing.', 88]]]], [115, 155, [[['I', 116], ['was', 119], ['folded.', 124]]]],
  [163, 199, [[['I', 164], ['hear', 167]], [['everything.', 172]]]], [205, 239, [[['I', 206], ['was', 209]], [['on', 213], ['mute.', 217]]]],
  [317, 347, [[['I\u2019m', 318], ['fine.', 322]]]], [352, 395, [[['They', 353], ['always', 357]], [['pack', 362], ['a', 366], ['spare.', 369]]]],
  [403, 431, [[['About', 404], ['that.', 409]]]], [443, 491, [[['Next', 444], ['slide,', 448]], [['please.', 456]]]]];
const clock = f => f < 240 ? '9:58 AM' : f < 432 ? '9:59 AM' : '10:00 AM';
function over(f) {
  if (f < 492) { const s = clock(f); g.font = PF; pill(g.measureText(s).width, 1 + .10 * (kick(f, 240, 4) * cos((f - 240) * .9) + kick(f, 432, 4) * cos((f - 432) * .9)), WHI, (x, y) => g.fillText(s, x, y)) }
  WHO.forEach(([n, job, a, b]) => capTag(n, job, f, a, b, n === 'Badge printer' ? 1400 : 1186)); SAID.forEach(([a, b, l]) => capLines(l, f, a, b, a < 72 ? 1470 - (l.length - 1) * 112 : 1352));
  if (f >= 494 && f < 534) { const t = f - 494, s = Math.floor(t / 24) + 7; g.save(); g.globalCompositeOperation = 'source-over'; g.font = '44px S'; g.globalAlpha = ramp(t, 3, 6); g.fillStyle = IND; g.beginPath(); g.roundRect(PX, 238, g.measureText('9:41:08 AM').width + 48, 140, 20); g.fill(); g.fillStyle = WHI; g.fillText('CAM 2', PX + 24, 296); g.fillText('9:41:' + String(s).padStart(2, '0') + ' AM', PX + 24, 354); if (Math.floor(t / 12) % 2 === 0) { g.beginPath(); g.arc(PX + 228, 281, 15, 0, 7); g.fill() } g.lineWidth = 5; g.strokeStyle = WHI; for (const [x, y, a, b] of [[60, 210, 1, 1], [1020, 210, -1, 1], [60, 1520, 1, -1], [1020, 1520, -1, -1]]) { g.beginPath(); g.moveTo(x + 70 * a, y); g.lineTo(x, y); g.lineTo(x, y + 70 * b); g.stroke() } g.restore() }
  if (f >= 576) { const t = f - 576; say('PurpleHat Events', 'X', 62, 1040, t, 8, 1e6); say('We compose experiences.', 'S', 42, 1102, t, 13, 1e6); cta(t, ['Who packs', 'the spare\u2019s spare?'], { y: 468, px: 62, yb: 1396, at: 16, press: 38, bf: IND, bt: WHI }) } }
