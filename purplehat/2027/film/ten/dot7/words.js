// Dot study: the pill, and for three seconds the mark. First and last frame are the same.
const FS = 100, STAY = 'Count-in', GAP = ' ', act = {}, LABEL = 'Dot study 7 · Count-in';
function over(f) {
  const w = (g.font = PF, g.measureText(LABEL).width); pill(w, 1, IND, (x, y) => g.fillText(LABEL, x, y));
  const t = f - 276, o = 1 - smooth(ramp(f, 321, 329));          // while plain wood fills the lower part
  if (t >= 0 && o > 0) { g.save(); g.globalAlpha = o; mark(t, 540, 1440, .52, RED, undefined, undefined, { 'dot-P': 22, 'dot-h': 25, 'dot-E': 28 }); g.restore() } }
