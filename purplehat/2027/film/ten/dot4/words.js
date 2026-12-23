// Dot study: the pill, and for three seconds the mark. First and last frame are the same.
const FS = 100, STAY = 'Monsoon', GAP = ' ', act = {}, LABEL = 'Dot study 4 · Monsoon';
function over(f) {
  const w = (g.font = PF, g.measureText(LABEL).width); pill(w, 1, IND, (x, y) => g.fillText(LABEL, x, y));
  const t = f >= 264 ? f - 264 : f < 38 ? f + 48 : -1, o = f < 38 ? 1 - smooth(ramp(f, 28, 36)) : 1;          // on the plain steel below the rim of the first bowl; it holds through the join
  if (t >= 0 && o > 0) { g.save(); g.globalAlpha = o; mark(t, 540, 1522, .52, IND, undefined, undefined, { 'dot-P': 22, 'dot-h': 26, 'dot-E': 30 }, BLU); g.restore() } }
