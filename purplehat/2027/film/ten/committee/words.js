// "The committee." The lines as subtitles, a word at a time in the rhythm of speech; who speaks stands above in a small blue pill. The quarrel piles up in four sizes.
const FS = 142, STAY = ' ', GAP = ' ';
const CF = px => `${px}px S`, LH = 88, CPX = 78, BASE = 1396;
// from, to, who, lines, frame at which each word comes
const TALK = [
  [81, 104, 'Dr. Rao', ['Veg.'], [81]], [106, 146, 'Dr. Rao', ['Only veg.'], [106, 114]],
  [155, 214, 'Dr. Fatima', ['Then I resign.'], [155, 161, 165]],
  [232, 309, 'Dr. Menon', ['My mother', 'was veg...'], [232, 240, 254, 262]],
  [323, 363, 'Dr. Kulkarni', ['And the Jain', 'delegates?'], [323, 328, 332, 340]], [366, 407, 'Dr. Kulkarni', ['Did anyone', 'think of them?'], [366, 370, 378, 384, 387]],
  [574, 601, '', ['Both. And Jain.'], [574, 582, 585]], [602, 626, '', ['And diabetic.'], [602, 606]], [627, 663, '', ['Already counted', 'from registrations.'], [627, 632, 639, 642]],
  [667, 692, 'Dr. Rao', ['...Who are you?'], [667, 672, 676]], [694, 720, 'PurpleHat Events', ['Your PCO.'], [694, 699]],
  [722, 763, 'PurpleHat Events', ['Leave the small', 'wars to us.'], [722, 726, 729, 736, 741, 744]]];
const who = (s, y, k, a) => { if (!s || k <= 0) return; g.save(); g.globalAlpha = a; g.globalCompositeOperation = 'source-over'; g.font = CF(36); const w = g.measureText(s).width; g.translate(90, y); g.scale(k, k); g.fillStyle = BLU; g.beginPath(); g.roundRect(0, -34, w + 52, 66, 33); g.fill(); g.fillStyle = WHI; g.fillText(s, 26, 12); g.restore() };
function talk(f) {
  for (const [a, b, s, L, W] of TALK) { if (f < a || f >= b) continue; const out = 1 - smooth(ramp(f, b - 3, b)); let n = 0; g.font = CF(CPX); const top = BASE - (L.length - 1) * LH; who(s, top - 112, back(ramp(f, a - 1, a + 5), 1.4), out);
    L.forEach((l, j) => { let x = 90; for (const w of l.split(' ')) { const u = ramp(f, W[n] - 1, W[n] + 3); g.font = CF(CPX); if (u > 0) { g.save(); g.globalAlpha = out * clamp(u * 1.6); g.fillStyle = RED; g.fillText(w, x, top + j * LH + 26 * Math.pow(1 - u, 2)); g.restore() } x += g.measureText(w + ' ').width; n++ } }) } }
// the quarrel: frame, line, size, x, y, tilt, blue pill?
const Q = [[408, 'Veg.', 150, 90, 520, -4], [412, 'Non-veg.', 118, 380, 1010, 3], [418, 'Buffet.', 84, 610, 380, 0], [422, 'Plated.', 84, 90, 830, -2], [427, 'I resign.', 118, 210, 1330, 5], [432, 'Only veg.', 150, 90, 690, -3], [437, 'No onion.', 60, 640, 1130, 0], [441, 'No garlic.', 60, 690, 1200, 0], [445, 'With paneer.', 84, 300, 1470, -4], [450, 'My mother...', 84, 420, 870, 4], [455, 'And Jain?', 150, 90, 1180, 3], [460, 'Extra spicy.', 60, 90, 440, -2], [464, 'Not spicy.', 60, 610, 590, 2], [468, 'I resign.', 150, 130, 1010, -6], [474, 'Again.', 118, 520, 760, 4], [480, 'VEG.', 230, 250, 1330, -3], [486, 'Dessert?', 118, 330, 480, 5]];
function quarrel(f) {
  if (f < 408 || f > 512) return; const cut = f < 504 ? 1 : 0; if (!cut) return;
  for (const [a, s, px, x, y, r] of Q) { if (f < a) continue; const u = ramp(f, a, a + 4), k = mix(1.7, 1, out3(u)), j = 5 * exp(-(f - a) / 5) + (f > 480 ? 4 : 1.5), age = f - a, dim = age > 40 ? 1 - .75 * smooth((age - 40) / 14) : 1; g.save(); g.font = CF(px); const w = g.measureText(s).width; g.translate(x + w / 2 + j * sin(f * 2.3 + a), y - px * .33 + j * cos(f * 1.9 + a)); g.rotate((r + 1.2 * sin(f * .35 + a)) * PI / 180); g.scale(k, k); g.globalAlpha = clamp(u * 2) * dim; g.fillStyle = RED; g.fillText(s, -w / 2, px * .33); g.restore() } }
// place and time, top left
const PILL = [[50, 408, 'Committee meeting, 4:10 pm'], [408, 504, 'Committee meeting, 4:11 pm'], [510, 720, 'Committee meeting, 4:12 pm'], [722, 760, 'Next item: parking']];
function where(f) { for (const [a, b, s] of PILL) { if (f < a || f >= b) continue; g.font = PF; const cont = a === 408, k = (cont ? 1 : back(ramp(f, a, a + 7), 1.6)) * (b === 408 ? 1 : 1 - smooth(ramp(f, b - 5, b))); pill(g.measureText(s).width, k, BLU, (x, y) => g.fillText(s, x, y)) } }
// the name under the mark
function name(f) { const o = 1 - smooth(ramp(f, 876, 881)); if (f < 815 || o <= 0) return; g.save(); g.globalAlpha = o; [['PurpleHat Events', 62, 1090, 815], ['We compose experiences.', 46, 1170, 823]].forEach(([s, px, y, a]) => { g.font = CF(px); const w = g.measureText(s).width; let x = 540 - w / 2; [...s].forEach((c, i) => { const u = out3(ramp(f, a + i * .5, a + 6 + i * .5)); g.globalAlpha = o * u; g.fillStyle = RED; g.fillText(c, 540 - w / 2 + g.measureText(s.slice(0, i)).width, y + 22 * (1 - u)) }) }); g.restore() }
const act = {}; function over(f, s, t) { quarrel(f); talk(f); where(f); name(f) }
