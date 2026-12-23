// "Make your mark." What changes is made with the tool of its shot; "mark" never moves away.
// Two words that are written apart stand one above the other (question / mark, pencil / mark); one word stands on one line.
const FS = 138, STAY = 'mark', GAP = '', Y1 = Y0 - 132, NAMEAT = { m02_question: 28, m03_pencil: 34, m04_book: 42, m05_hall: 46, m06_water: 30, m07_land: 50, m08_trade: 40 };
const up = (s, fn) => word(s, X1 - wid(s, X(FS)), Y1, FS, fn);
const act = {
  m02_question(t, n) {       // one letter after the other grows out of a dot, as ink runs; at last the whole word bends into a question
    const o = 1 - smooth(ramp(t, n - 3, n)); stay(i => { const u = back(ramp(t, 14 + i * 2, 22 + i * 2), 1.7); return u <= 0 ? null : { sy: u, sx: .7 + .3 * u, a: 1 } });
    up('question', i => { const u = ramp(t, 23 + i * 1.8, 31 + i * 1.8); return u <= 0 ? null : { c: [-.1, -.1 + 1.25 * u], dy: -7 * sin(PI * ramp(t, 42 + i * 1.1, 50 + i * 1.1)), a: o } }) },
  m03_pencil(t, n) {         // drawn in strokes first, then shaded in
    stay(i => ({ dy: -9 * sin(PI * ramp(t, 24 + i * 2, 32 + i * 2)) })); up('pencil', i => { const o = ramp(t, 17 + i * 2.2, 32 + i * 2.2), f = smooth(ramp(t, 31 + i * 2.1, 40 + i * 2.1)); return o <= 0 ? null : { o: o, f: f, lw: 4.6 * (1 - .4 * f), r: (1 - f) * 1.6 * sin(t * 1.9 + i * 2), a: 1 - ramp(t, n - 5, n - 2) } }) },
  m04_book(t) {              // opens like one: two boards round a spine
    const cx = prex('book') + wid('book', X(FS)) / 2, u = back(ramp(t, 26, 38), 1.15); if (u > 0) { g.save(); g.translate(cx, 0); pre('book', i => { const s = i < 2 ? -1 : 1, d = Math.abs(i - 1.5); return { sx: Math.max(.02, u), dx: 0, k: s * .5 * (1 - u), sy: 1 + .25 * (1 - u) * d, a: ramp(t, 26, 29) } }, LX - cx); g.restore() }
    const p = kick(t, 40, 3); stay(i => ({ dx: 9 * p * cos((t - 40) * 1.7), dy: 0 })) },
  m05_hall(t) {              // struck in, one letter at a time; and the blow shakes everything
    const H = 32, b = kick(t, H, 3), j = (i) => ({ dy: 26 * b * Math.abs(cos((t - H) * 1.1 + i)) * (t >= H ? 1 : 0), r: 5 * b * sin(i * 2.4 + t) }); pre('hall', i => { const h = 32 + i * 4, d = t - h; if (d < -2) return null; const s = d < 0 ? 1.9 + .55 * -d : 1 + .30 * exp(-d / 1.6) * cos(d * 1.5); return { sx: s, sy: s, py: 1, a: d < 0 ? .55 : 1 } });
    stay(j); [0, 1, 2, 3].forEach(i => { const x = prex('hall') + wid('hall'.slice(0, i), X(FS)) + wid('hall'[i], X(FS)) / 2; burst(x, Y0 - 50, t - (32 + i * 4), { n: 9, r0: 60, r1: 118, d: 5, lw: 6, a0: i * 17, a1: 360 + i * 17 }) }) },
  m06_water(t) {             // comes up through a surface that will not lie still, then only its light stays
    const u = smooth(ramp(t, 20, 38)), w = 1 - .8 * smooth(ramp(t, 34, 60)); pre('water', i => { const v = smooth(ramp(t, 18 + i * 2, 34 + i * 2)); return v <= 0 ? null : { f: .1 + v * .95, dy: 64 * (1 - v) + 11 * w * sin(t * .33 + i * .95), k: .14 * w * sin(t * .27 + i * .8), a: .35 + .65 * v } }); stay(i => ({ dy: 7 * w * ramp(t, 14, 24) * sin(t * .33 + (i + 5) * .95), k: .08 * w * ramp(t, 14, 24) * sin(t * .27 + (i + 5) * .8) })) },
  m07_land(t) {              // big, slow, from above: and down
    const H = 48; pre('land', i => { const h = H - 12 + i * 4, u = ramp(t, h - 13, h); if (u <= 0) return null; const d = t - h; return { dy: -620 * (1 - in2(u)) , sy: d > 0 ? 1 - .22 * exp(-d / 2) * cos(d * 1.1) : 1, sx: d > 0 ? 1 + .10 * exp(-d / 2) * cos(d * 1.1) : 1, a: ramp(t, h - 13, h - 9) } }); const k = kick(t, H, 3); stay(i => ({ dy: -24 * k * Math.abs(sin((t - H) * .8 + i * .5)) })) },
  m08_trade(t, n) {          // every letter comes in another way, and they are one word
    const o = 1 - smooth(ramp(t, n - 5, n)), h = [8, 16, 24, 32, 40]; pre('trade', i => { const u = ramp(t, h[i] - 5, h[i]), e = out3(u), d = t - h[i]; if (u <= 0) return null; const s = d > 0 ? .12 * exp(-d / 2.4) * cos(d * 1.3) : 0; return Object.assign([{ dy: -260 * (1 - in2(u)) }, { f: u, o: u < 1 ? u : 0, lw: 4 }, { sx: 1.7 - .7 * e + s, sy: 1.7 - .7 * e + s, py: 1 }, { dx: 300 * (1 - e) }, { sy: Math.max(.02, e + s) }][i], { a: o * Math.min(1, u * 2) }) }); const k = kick(t, 48, 3); stay(i => ({ a: o, dy: -14 * k * Math.abs(sin((t - 48) * .8 + i * .5)) })) },
};
// The pill: the name of the file. It is typed over again with every shot, and at the end somebody says yes.
const FILES = [[84, 'logo_v1'], [148, 'logo_v2_final'], [228, 'logo_final_final'], [292, 'logo_final_USE_THIS'], [356, 'logo_v1_again'], [436, 'logo_v1_again (2)'], [518, 'logo_v1'], [590, 'Approved']];
function over(f, s, t) {
  cta(f - 624, ['Who designs', 'your event?'], { press: 48, out: 72 });           // the name below the mark is the answer
  if (f < 82 || f > 716) return; let i = 0; while (i < FILES.length - 1 && f >= FILES[i + 1][0]) i++; const [a, now] = FILES[i], was = i ? FILES[i - 1][1] : '', last = i === FILES.length - 1; let c = 0; while (c < was.length && c < now.length && was[c] === now[c]) c++;
  const del = Math.max(0, was.length - Math.floor((f - a) * 2.2)), d0 = (was.length - c) / 2.2, add = Math.floor(clamp((f - a - d0) * 1.5, 0, now.length - c)), str = f < a ? '' : del > c ? was.slice(0, del) : now.slice(0, c + add), busy = str !== now, k = back(ramp(f, 82, 89), 1.6) * (1 - smooth(ramp(f, 700, 708))) * (1 + .12 * kick(f, 604, 3.4) * cos((f - 604) * .8));
  g.font = PF; const w = Math.max(60, g.measureText(str).width), tick = last ? back(ramp(f, 602, 608), 2.2) : 0;
  pill(w + 50 * clamp(tick), k, f >= 288 && f < 352 ? BLU : f >= 576 ? IND : BLU, (x, y) => { g.fillText(str, x, y); if (busy || (!last && Math.floor(f / 8) % 2)) g.fillRect(x + g.measureText(str).width + 3, y - 32, 4, 40); if (tick > 0) { g.strokeStyle = WHI; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round'; g.setLineDash([60 * tick, 200]); g.beginPath(); g.moveTo(x + w + 18, y - 14); g.lineTo(x + w + 29, y - 3); g.lineTo(x + w + 50, y - 28); g.stroke(); g.setLineDash([]) } });
}
