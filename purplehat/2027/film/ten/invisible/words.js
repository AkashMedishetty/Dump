// "Invisible." Two sentences for the joke, one for the heart. The pill is the clock: the second half happens at the same moment.
const FS = 120, STAY = ' ', GAP = '', act = {}, NAMEAT = {};
function rise(L, f, a, b, px, x, y, lh, gap = 3.2) { if (f < a || f >= b) return; const o = 1 - smooth(ramp(f, b - 6, b)); let n = 0; L.forEach((s, j) => { let q = x; s.split(' ').forEach(w => { const u = out5(ramp(f, a + n * gap, a + n * gap + 9)), yy = y + j * lh; if (u > 0) { g.save(); g.beginPath(); g.rect(0, yy - px * 1.0, 1080, px * 1.34); g.clip(); word(w, q, yy + (1 - u) * px * 1.1, px, () => ({ a: o * clamp(u * 1.6) })); g.restore() } q += wid(w + ' ', X(px)); n++ }) }) }
const sym = (k, x, y, s) => { g.beginPath(); if (k === 'pause') { g.rect(x, y - s, s * .34, s); g.rect(x + s * .62, y - s, s * .34, s) } else for (const d of [0, s * .62]) { g.moveTo(x + d + s * .62, y - s); g.lineTo(x + d, y - s / 2); g.lineTo(x + d + s * .62, y) } g.fill() };
function over(f) {
  rise(['The perfect', 'evening.'], f, 6, 52, FS, 90, 1290, 128, 4);
  rise(['What you saw.'], f, 258, 290, 106, 90, 1392, 0, 3);
  rise(['What we saw.'], f, 303, 342, 106, 90, 1392, 0, 3);
  rise(['If we do', 'our job right,'], f, 627, 681, 104, 90, 760, 118, 3.6); rise(['you\u2019ll never know', 'we were there.'], f, 645, 681, 84, 90, 1030, 100, 3.6);
  if (f < 618 || f >= 783) {
    const s = f >= 315 && f < 585 ? 'Also 8:00 PM' : '8:00 PM', st = f >= 257 && f < 288 ? 'pause' : f >= 288 && f < 315 ? 'back' : '', k = (f < 14 ? 1 : 1 - smooth(ramp(f, 611, 618))) * (f >= 783 ? 1 : 1) * (1 + .12 * (kick(f, 315, 3) * cos((f - 315) * .9) + kick(f, 257, 3) * cos((f - 257) * .9))); g.font = PF; const w0 = st ? 52 : 0, w = g.measureText(s).width;
    pill(w + w0, k, BLU, (x, y) => { if (st && (st === 'pause' || Math.floor(f / 3) % 2 === 0)) sym(st, x, y - 2, 27); g.fillText(s, x + w0, y) });
  }
  if (f >= 684 && f < 783) { const t = f - 684; say('PurpleHat Events', 'S', 66, 1090, t, 22, 200, RED); say('We compose experiences.', 'M', 48, 1164, t, 28, 200, RED); cta(t - 36, ['Who makes it', 'look easy?'], { y: 424, px: 86, yb: 1336, at: 16, press: 36, bf: IND, bt: WHI }) }
}
