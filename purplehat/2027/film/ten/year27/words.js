// "Which week is yours?" The month stands at one place in every picture and changes on the cut; each comes in the way of its month. Above, the week of the year runs from 2 to 52.
const FS = 130, STAY = '', GAP = '', NAMEAT = {}, XL = 110;
const MON = { y01_kites: 'January', y02_badges: 'February', y03_powder: 'March', y04_mango: 'April', y05_tent: 'May', y06_rain: 'June', y07_chairs: 'July', y08_silk: 'August', y09_flowers: 'September', y10_lamps: 'October', y11_mics: 'November', y12_gala: 'December' };
const month = (s, fn) => word(MON[s], XL, Y0, FS, fn);
small = function (s, t, t0, t1, y = 1462) { const n = Math.floor(clamp((t - 4) * 2.4, 0, s.length)); if (n <= 0) return; g.save(); g.font = '46px S'; g.fillStyle = GRN; g.textAlign = 'left'; g.fillText(s.slice(0, n), XL + 5, y); g.restore() };
const act = {
  y00_enamel(t) {            // in with the 7: typed on the beat, two lines
    if (t < 26) return; const one = (s, y, a) => word(s, XL, y, 116, i => { const u = back(ramp(t, a + i * .8, a + 5 + i * .8), 1.6); return u <= 0 ? null : { sx: Math.max(.02, u), sy: Math.max(.02, u), py: 1 } }); one('Happy', 1330, 27); one('new year.', 1448, 33) },
  y01_kites(t) { month('y01_kites', i => { const u = out3(ramp(t, i * .7, 7 + i * .7)); return u <= 0 ? null : { dy: 190 * (1 - u) - 9 * sin(t * .28 + i * .9) * ramp(t, 4, 14), r: 5 * sin(t * .22 + i * .8) * (1 - ramp(t, 30, 46) * .3) + 26 * (1 - u) } }) },
  y02_badges(t) { month('y02_badges', i => { const u = ramp(t, i * .9, 6 + i * .9); return { sx: u <= 0 ? 0.02 : Math.max(.02, Math.abs(cos(PI * (1 - back(u, 1.2))))) } }) },
  y03_powder(t) { const e = exp(-t / 2.2); month('y03_powder', i => ({ dx: (i - 2) * 60 * e, dy: -70 * e * (hash(i, 2) - .2), r: 60 * (hash(i, 5) - .5) * e, sx: 1 + .7 * e, sy: 1 + .7 * e, py: 1 })); burst(400, 1345, t, { n: 16, r0: 260, r1: 520, d: 8, lw: 11, sy: .55 }) },
  y04_mango(t) { month('y04_mango', i => { const u = ramp(t, i * 1.1, 8 + i * 1.1); return { f: smooth(u) * 1.02, k: .05 * sin(t * .25 + i) } }) },
  y05_tent(t) { month('y05_tent', i => { const u = back(ramp(t, i * 1.6, 8 + i * 1.6), 1.6); return u <= 0 ? null : { sy: Math.max(.02, u * (1 + .05 * sin(t * .5 + i * 1.3))), k: .10 * sin(t * .4 + i * 1.1) } }) },
  y06_rain(t) { month('y06_rain', i => { const d = t - i * 1.8, T = 5; if (d < 0) return null; const u = d / T; return { dy: u < 1 ? -520 * (1 - u * u) : -30 * Math.abs(sin((u - 1) * 2.8)) * exp(-(u - 1) * 1.7), sy: u < 1 ? 1.12 : 1 } }) },
  y07_chairs(t) { const n = 5 * (kick(t, 24, 3) * Math.abs(sin((t - 24) * .9)) + kick(t, 36, 3) * Math.abs(sin((t - 36) * .9))); month('y07_chairs', i => { const u = ramp(t, 1 + i * 1.3, 8 + i * 1.3); return u <= 0 ? null : { sy: Math.max(.02, back(u, 2.6)), dy: -n * 3 } }) },
  y08_silk(t) { month('y08_silk', i => { const u = out3(ramp(t, i, 8 + i)); return u <= 0 ? null : { c: [-.1, -.1 + 1.25 * u], k: .5 * (1 - u) } }) },
  y09_flowers(t) { month('y09_flowers', i => { const u = back(ramp(t, i * .8, 8 + i * .8), 2.); return u <= 0 ? null : { sx: Math.max(.02, u), sy: Math.max(.02, u), r: 90 * (1 - Math.min(1, u)), py: 1, dy: -10 * sin(PI * ramp(t, 14 + i * 1.6, 22 + i * 1.6)) } }) },
  y10_lamps(t) { month('y10_lamps', i => { const u = ramp(t, i * 1.4, 4 + i * 1.4); return u <= 0 ? null : { a: smooth(u) * (1 - .10 * Math.max(0, sin(t * 1.1 + i * 2))), glow: 34 * (1 - .5 * u) } }) },
  y11_mics(t) { const l = t => 20 * (1 - back(ramp(t, -2, 9), 1.9)) + (t > 24 ? 7 * exp(-(t - 24) / 6) * sin((t - 24) * .55) : 0) - (t > 36 ? 5 * exp(-(t - 36) / 6) * sin((t - 36) * .55) : 0); month('y11_mics', i => ({ r: -l(t - i * .7) })) },
  y12_gala(t) { month('y12_gala', i => { const u = out3(ramp(t, i * .8, 10 + i * .8)); return u <= 0 ? null : { dy: 130 * (1 - u) - 7 * sin(t * .3 + i * 1.1) * ramp(t, 8, 16), a: u } }) },
  y13_planner(t) {           // the question, then who asks it
    const o = 1 - smooth(ramp(t, 32, 37)); if (o > 0) { g.save(); g.globalAlpha = o; const L_ = (s, y, a) => word(s, XL, y, 104, i => { const u = back(ramp(t, a + i * .55, a + 5 + i * .55), 1.5); return u <= 0 ? null : { sx: Math.max(.02, u), sy: Math.max(.02, u), py: 1, a: o } }); L_('Which week', 1330, 0); L_('is yours?', 1440, 6); g.restore() }
    say('PurpleHat Events', 'S', 74, 1010, t, 40, 999); say('We compose experiences.', 'M', 50, 1088, t, 46, 999); cta(t - 68, ['Which week', 'is yours?'], { y: 440, yb: 1330, at: 16, press: 40, out: 74, btn: 'DM us your week' }) },
};
// The week: it rolls on with every cut
const WK = [[60, 2], [108, 6], [156, 12], [204, 16], [252, 20], [300, 24], [348, 29], [396, 33], [444, 35], [492, 43], [540, 46], [588, 50], [638, 51], [648, 52]];
function week(f) { let v = 2; for (let i = 1; i < WK.length; i++) { const d = WK[i][1] - WK[i - 1][1]; v += d * smooth(ramp(f, WK[i][0], WK[i][0] + (i > 11 ? 5 : 9))) } return v }
function over(f, s, t) {
  if (f < 54 || f > 668) return; const k = back(ramp(f, 54, 61), 1.6) * (1 - smooth(ramp(f, 660, 667))); g.font = PF; const h = 'Week ', hw = g.measureText(h).width + 4, v = week(f), ca = g.globalAlpha; g.globalAlpha = 0; const w = roll(v, 0, 0); g.globalAlpha = ca;
  pill(hw + w, k, s === 'y03_powder' || s === 'y08_silk' || s === 'y05_tent' || s === 'y06_rain' || s === 'y10_lamps' || s === 'y12_gala' ? BLU : IND, (x, y) => { g.fillText(h, x, y); roll(v, x + hw, y) });
}
