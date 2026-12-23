// Dot study: the pill, and for three seconds the mark. First and last frame are the same.
const FS = 100, STAY = 'Cradle', GAP = ' ', act = {}, LABEL = 'Dot study 5 · Cradle';
function over(f) {
  const w = (g.font = PF, g.measureText(LABEL).width); pill(w, 1, IND, (x, y) => g.fillText(LABEL, x, y));
  const o = 1 - smooth(ramp(f, 260, 270)); if (f >= 176 && o > 0) { g.save(); g.globalAlpha = o; mark(f - 176, 540, 1440, .52, RED, undefined, undefined, { 'dot-P': 22, 'dot-h': 26, 'dot-E': 30 }); g.restore() } }
