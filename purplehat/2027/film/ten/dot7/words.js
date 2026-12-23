// Dot study: the pill, and for three seconds the mark. First and last frame are the same.
const FS = 100, STAY = 'Count-in', GAP = ' ', act = {}, LABEL = 'Dot study 7 · Count-in';
function over(f) {
  const w = (g.font = PF, g.measureText(LABEL).width); pill(w, 1, IND, (x, y) => g.fillText(LABEL, x, y));
  const o = 1 - smooth(ramp(f, 302, 312)); if (f >= 210 && o > 0) { g.save(); g.globalAlpha = o; mark(f - 210, 540, 1440, .52, RED, undefined, undefined, { 'dot-P': 22, 'dot-h': 26, 'dot-E': 30 }); g.restore() } }
