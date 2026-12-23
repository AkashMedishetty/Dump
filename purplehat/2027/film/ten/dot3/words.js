// Dot study: only the pill and, near the end, the mark. Both are the same on the last frame and the first.
const FS = 100, STAY = 'Up', GAP = ' ', act = {}, LABEL = 'Dot study 3 · Up';
function over(f) {
  const w = (g.font = PF, g.measureText(LABEL).width); pill(w, 1, IND, (x, y) => g.fillText(LABEL, x, y));
  const o = 1 - smooth(ramp(f, 250, 258)); if (f >= 188 && o > 0) { g.save(); g.globalAlpha = o; mark(f - 188, 540, 1440, .46, WHI, undefined, undefined, { 'dot-P': 22, 'dot-h': 26, 'dot-E': 30 }); g.restore() } }
