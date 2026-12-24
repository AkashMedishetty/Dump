// "Hi.": captions in the rhythm of speech, the time in the pill, the name at the end.
const FS = 172, STAY = '', GAP = ' ', SX = 90, CY = 1388;
const F = px => `${px}px S`;
// one line of caption on a strip of white paper that folds out word by word; o.mid: plain white, in the middle. W: [[word, frame it comes], ...]; from t1 it is gone
function cap(f, W, t1, o = {}) {
  const px = o.px || 78, y = o.y || CY, plain = o.mid, out = smooth(ramp(f, t1 - 5, t1)); if (f < W[0][1] - 1 || out >= 1) return; g.save(); g.font = F(px); const sp = g.measureText(' ').width, ws = W.map(w => g.measureText(w[0]).width); let x = plain ? 540 - (ws.reduce((a, b) => a + b, 0) + sp * (W.length - 1)) / 2 : SX + 34;
  if (!plain) { let w = 0; W.forEach(([s, t0], i) => { w += (ws[i] + (i ? sp : 0)) * out3(ramp(f, t0 - 2, t0 + 3)) }); const h = 128 * (1 - out); g.globalCompositeOperation = 'source-over'; g.fillStyle = WHI; g.beginPath(); g.roundRect(SX, y - 29 - h / 2, w + 68, h, 7); g.fill(); g.clip() }
  W.forEach(([s, t0], i) => { const u = back(ramp(f, t0 - 1, t0 + 5), 1.4), a = ramp(f, t0 - 1, t0 + 2) * (1 - out); if (a > 0) { g.save(); g.globalAlpha = a; g.fillStyle = plain ? RED : IND; g.translate(x, y + px * .5 * (1 - u)); g.scale(1, Math.max(.05, u)); g.fillText(s, 0, 0); g.restore() } x += ws[i] + sp }); g.restore();
}
function who(f, s, t0, t1, y) { const k = back(ramp(f, t0, t0 + 6), 1.6) * (1 - smooth(ramp(f, t1 - 5, t1))); if (k <= 0) return; g.save(); g.font = '36px S'; const w = g.measureText(s).width + 52; g.globalCompositeOperation = 'source-over'; g.translate(SX, y); g.scale(k, k); g.fillStyle = BLU; g.beginPath(); g.roundRect(0, -46, w, 66, 33); g.fill(); g.fillStyle = WHI; g.fillText(s, 26, 0); g.restore() }
// the end of every film (ten/CTA.md): a question, the mark with the name is the answer, and one thing to do
function ending(t,q,o={}){const {y=418,px=88,lh=1.1,cx=540,yb=1330,at=16,press=36,out=1e9,col=RED,btn='DM us your date',bf=WHI,bt=IND,k0=1,bw=0}=o;if(t<0||t>=out)return;const a=1-smooth(ramp(t,out-6,out));let n=0;
  q.forEach((s,j)=>{let x=cx-wid(s,X(px))/2;for(const wd of s.split(' ')){const u=out5(ramp(t,n*2.4,n*2.4+9)),yy=y+j*px*lh;if(u>0){g.save();g.beginPath();g.rect(0,yy-px*1.02,1080,px*1.36);g.clip();word(wd,x,yy+(1-u)*px*1.15,px,()=>({a:a*clamp(u*1.6)}),col);g.restore()}x+=wid(wd+' ',X(px));n++}});
  const k=back(ramp(t,at,at+9),1.5)*a;if(k<=0)return;const d=t<press?0:exp(-(t-press)/2.6),S=k*(1-.075*d)*k0;g.save();g.font='54px S';const w=Math.max(bw,g.measureText(btn).width+2*58),h=118;g.translate(cx,yb);
  for(const [e,l] of [[0,9],[4,6]]){const v=(t-press-e)/15;if(v>0&&v<1){const m=out3(v)*46;g.save();g.globalAlpha=(1-v)*a;g.strokeStyle=bf;g.lineWidth=l*(1-v*.5);g.beginPath();g.roundRect(-w/2-m,-h/2-m,w+2*m,h+2*m,h/2+m);g.stroke();g.restore()}}
  g.globalCompositeOperation='source-over';g.scale(S,S);g.globalAlpha=1;g.fillStyle=bf;g.beginPath();g.roundRect(-w/2,-h/2,w,h,h/2);g.fill();g.fillStyle=bt;g.textAlign='center';g.fillText(btn,0,19);g.restore()}
const act = {};
function over(f) {
  cap(f, [['Ammamma', 18], ['typed', 25], ['hi.', 31]], 76, { px: 68, y: 1470 });
  cap(f, [['Her', 112], ['badge.', 117]], 152, { y: 1478 });
  cap(f, [['Her', 216], ['seat.', 221]], 242, { px: 72, y: 1496 });
  cap(f, [['Her', 312], ['way.', 317]], 362, { y: 1478 });
  cap(f, [['Her', 397], ['certificate.', 402]], 442);
  who(f, 'Ammamma', 476, 519, 1130); cap(f, [['I', 481], ['only', 485], ['said', 490], ['hi.', 496]], 520, { y: 1248 });
  cap(f, [['That’s', 542], ['all', 547], ['it', 550], ['takes.', 553]], 594, { mid: 1, y: 1240 });
  // the name
  const E1 = 697, L = (s, px, face, y, t0) => { const u = ramp(f, t0, t0 + 8), o = 1 - smooth(ramp(f, E1 - 6, E1)); if (u <= 0 || o <= 0) return; g.save(); g.font = `${px}px ${face}`; g.textAlign = 'center'; g.globalAlpha = smooth(u) * o; g.fillStyle = RED; g.fillText(s, 540, y + 26 * (1 - out3(u))); g.restore() };
  L('PurpleHat Events', 72, 'S', 1216, 594); L('We compose experiences.', 48, 'M', 1290, 600);
  ending(f - 620, ['Who answers', 'when they say hi?'], { y: 478, px: 84, yb: 1420, at: 18, press: 30, out: 77 });
  // the time: it hardly moves
  const k = back(ramp(f, 4, 11), 1.6) * (1 - smooth(ramp(f, 520, 526))); if (k > 0) { g.font = PF; const n = 4 + smooth(ramp(f, 500, 506)), a = '8:0', wa = g.measureText(a).width, wd = g.measureText('4').width, tail = ' am', w = wa + wd + g.measureText(tail).width; pill(w, k * (1 + .08 * kick(f, 506, 3)), BLU, (x, y) => { g.fillText(a, x, y); const fr = n - 4; g.fillText('4', x + wa, y - PH * .8 * fr); g.fillText('5', x + wa, y + PH * .8 * (1 - fr)); g.fillText(tail, x + wa + wd, y) }) }
}
