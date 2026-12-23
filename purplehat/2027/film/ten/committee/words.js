// "The committee." The lines as subtitles, a word at a time in the rhythm of speech; who speaks stands above in a small blue pill. The quarrel piles up in four sizes.
const FS = 142, STAY = ' ', GAP = ' ';
const CF = px => `${px}px S`, LH = 88, CPX = 78, BASE = 1396;
// from, to, who, lines, frame at which each word comes
const TALK = [
  [81, 104, 'Dr. Rao', ['Veg.'], [81]], [106, 146, 'Dr. Rao', ['Only veg.'], [106, 114]],
  [155, 197, 'Dr. Fatima', ['Then I resign.'], [155, 161, 165]],
  [232, 309, 'Dr. Menon', ['My mother', 'was veg...'], [232, 238, 246, 252]],
  [323, 363, 'Dr. Kulkarni', ['And the Jain', 'delegates?'], [323, 328, 332, 340]], [366, 407, 'Dr. Kulkarni', ['Did anyone', 'think of them?'], [366, 370, 378, 384, 387]],
  [574, 601, '', ['Both. And Jain.'], [574, 582, 585], 44], [602, 626, '', ['And diabetic.'], [602, 606], 44], [627, 660, '', ['Already counted', 'from registrations.'], [627, 632, 639, 642]],
  [669, 694, 'Dr. Rao', ['...Who are you?'], [669, 673, 677]], [694, 720, 'PurpleHat Events', ['Your PCO.'], [694, 697]],
  [722, 763, 'PurpleHat Events', ['Leave the small', 'wars to us.'], [722, 726, 729, 736, 741, 744], 64]];
const who = (s, y, k, a) => { if (!s || k <= 0) return; g.save(); g.globalAlpha = a; g.globalCompositeOperation = 'source-over'; g.font = CF(36); const w = g.measureText(s).width; g.translate(90, y); g.scale(k, k); g.fillStyle = BLU; g.beginPath(); g.roundRect(0, -34, w + 52, 66, 33); g.fill(); g.fillStyle = WHI; g.fillText(s, 26, 12); g.restore() };
function talk(f) {
  for (const [a, b, s, L, W, low = 0] of TALK) { if (f < a || f >= b) continue; const out = 1 - smooth(ramp(f, b - 3, b)); let n = 0; g.font = CF(CPX); const top = BASE + low - (L.length - 1) * LH; who(s, top - 112, back(ramp(f, a - 1, a + 5), 1.4), out);
    L.forEach((l, j) => { let x = 90; for (const w of l.split(' ')) { const u = ramp(f, W[n] - 1, W[n] + 3); g.font = CF(CPX); if (u > 0) { g.save(); g.globalAlpha = out * clamp(u * 1.6); g.fillStyle = RED; g.fillText(w, x, top + j * LH + 26 * Math.pow(1 - u, 2)); g.restore() } x += g.measureText(w + ' ').width; n++ } }) } }
// the quarrel: frame, line, size, x, y, tilt, blue pill?
const Q = [[408, 'Veg.', 150, 90, 520, -4], [412, 'Non-veg.', 118, 380, 1010, 3], [418, 'Buffet.', 84, 610, 380, 0], [422, 'Plated.', 84, 90, 830, -2], [427, 'I resign.', 118, 210, 1330, 5], [432, 'Only veg.', 150, 90, 690, -3], [437, 'No onion.', 60, 640, 1130, 0], [441, 'No garlic.', 60, 690, 1200, 0], [445, 'With paneer.', 84, 300, 1470, -4], [450, 'My mother...', 84, 372, 870, 4], [455, 'And Jain?', 150, 90, 1180, 3], [460, 'Extra spicy.', 60, 90, 440, -2], [464, 'Not spicy.', 60, 610, 590, 2], [468, 'I resign.', 150, 130, 1010, -6], [474, 'Again.', 118, 520, 760, 4], [480, 'VEG.', 230, 250, 1330, -3], [486, 'Dessert?', 118, 330, 480, 5]];
function quarrel(f) {
  if (f < 408 || f > 512) return; const cut = f < 504 ? 1 : 0; if (!cut) return;
  const on = Q.filter(q => f >= q[0]).length; for (const [i, [a, s, px, x0, y, r]] of Q.entries()) { if (f < a || i < on - 6) continue; const u = ramp(f, a, a + 4), k = mix(1.7, 1, out3(u)), j = 5 * exp(-(f - a) / 5) + (f > 480 ? 4 : 1.5), dim = i === on - 6 ? .55 : 1; g.save(); g.font = CF(px); const w = g.measureText(s).width, x = Math.max(100, Math.min(x0, 940 - w)); g.translate(x + w / 2 + j * sin(f * 2.3 + a), y - px * .33 + j * cos(f * 1.9 + a)); g.rotate((r + 1.2 * sin(f * .35 + a)) * PI / 180); g.scale(k, k); g.globalAlpha = clamp(u * 2) * dim; g.fillStyle = RED; g.fillText(s, -w / 2, px * .33); g.restore() } }
// place and time, top left
const PILL = [[48, 80, 'Committee meeting, 4:10 pm'], [312, 360, 'Committee meeting, 4:11 pm'], [512, 556, 'Committee meeting, 4:12 pm'], [722, 760, 'Next item: parking']];
function where(f) { for (const [a, b, s] of PILL) { if (f < a || f >= b) continue; g.font = PF; const k = back(ramp(f, a, a + 7), 1.6) * (1 - smooth(ramp(f, b - 5, b))); pill(g.measureText(s).width, k, BLU, (x, y) => g.fillText(s, x, y)) } }
// the name under the mark
function name(f) { const o = 1 - smooth(ramp(f, 924, 929)); if (f < 815 || o <= 0) return; g.save(); g.globalAlpha = o; [['PurpleHat Events', 62, 1090, 815], ['We compose experiences.', 46, 1170, 823]].forEach(([s, px, y, a]) => { g.font = CF(px); const w = g.measureText(s).width; let x = 540 - w / 2; [...s].forEach((c, i) => { const u = out3(ramp(f, a + i * .5, a + 6 + i * .5)); g.globalAlpha = o * u; g.fillStyle = RED; g.fillText(c, 540 - w / 2 + g.measureText(s.slice(0, i)).width, y + 22 * (1 - u)) }) }); g.restore() }
// the question at the end, as in ten/type/type.html of the series (its own copy, because this branch may lack it)
const ASKC='DM us your date';
function ctaC(t,q,o={}){const {y=418,px=88,lh=1.1,cx=540,yb=1330,at=16,press=36,out=1e9,col=RED,btn=ASKC,bf=WHI,bt=IND,k0=1,bw=0}=o;if(t<0||t>=out)return;const a=1-smooth(ramp(t,out-6,out));let n=0;
  q.forEach((s,j)=>{let x=cx-wid(s,X(px))/2;for(const wd of s.split(' ')){const u=out5(ramp(t,n*2.4,n*2.4+9)),yy=y+j*px*lh;if(u>0){g.save();g.beginPath();g.rect(0,yy-px*1.02,1080,px*1.36);g.clip();word(wd,x,yy+(1-u)*px*1.15,px,()=>({a:a*clamp(u*1.6)}),col);g.restore()}x+=wid(wd+' ',X(px));n++}});
  const k=back(ramp(t,at,at+9),1.5)*a;if(k<=0)return;const d=t<press?0:exp(-(t-press)/2.6),S=k*(1-.075*d)*k0;g.save();g.font='54px S';const w=Math.max(bw,g.measureText(btn).width+2*58),h=118;g.translate(cx,yb);
  for(const [e,l] of [[0,9],[4,6]]){const v=(t-press-e)/15;if(v>0&&v<1){const m=out3(v)*46;g.save();g.globalAlpha=(1-v)*a;g.strokeStyle=bf;g.lineWidth=l*(1-v*.5);g.beginPath();g.roundRect(-w/2-m,-h/2-m,w+2*m,h+2*m,h/2+m);g.stroke();g.restore()}}
  g.globalCompositeOperation='source-over';g.scale(S,S);g.globalAlpha=1;g.fillStyle=bf;g.beginPath();g.roundRect(-w/2,-h/2,w,h,h/2);g.fill();g.fillStyle=bt;g.textAlign='center';g.fillText(btn,0,19);g.restore()}
const act = {}; function over(f, s, t) { quarrel(f); talk(f); where(f); name(f); ctaC(f - 840, ['Who settles', 'lunch?'], { out: 88 }) }
