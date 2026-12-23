// Dot study: the pill, and for three seconds the mark. First and last frame are the same.
const FS = 100, STAY = 'Monsoon', GAP = ' ', act = {}, LABEL = 'Dot study 4 · Monsoon';
function over(f) {
  const w = (g.font = PF, g.measureText(LABEL).width); pill(w, 1, IND, (x, y) => g.fillText(LABEL, x, y));
  const o = 1 - smooth(ramp(f, 292, 302)); if (f >= 216 && o > 0) { g.save(); g.globalAlpha = o; mark(f - 216, 540, 1440, .52, RED, undefined, undefined, { 'dot-P': 22, 'dot-h': 26, 'dot-E': 30 }); g.restore() } }
