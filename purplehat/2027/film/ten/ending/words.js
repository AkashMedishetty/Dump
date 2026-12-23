// The question and the button for a finished film. ENDING comes from tools/ending.py: the frame it starts, the lines, the options; swap: the question stands first where name and tagline stand, and they come back as the answer.
const FS = 100, STAY = 'PhE', GAP = '', act = {}, C = { WHI, IND, BLU, RED };
function over(f) { const { t0, q, o = {}, swap } = window.ENDING, p = { ...o }; for (const k of ['bf', 'bt', 'col']) if (typeof p[k] === 'string') p[k] = C[p[k]];
  if (!swap) return cta(f - t0, q, p); const t = f - t0; if (t < 0) return;
  cta(t, q, { ...p, at: 1e6, press: 1e6, out: swap.at }); say('PurpleHat Events', 'X', 66, swap.y, t, swap.at + 1, 1e6); say('We compose experiences.', 'S', 42, swap.y + 62, t, swap.at + 6, 1e6); cta(t, [], { ...p, y: 0 }) }
