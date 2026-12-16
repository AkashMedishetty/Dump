// ANATOMY: one service per reel, drawn as a technical figure built from the brand's strokes, pills and dots.
// Grammar: hook title (its full stop is the blue dot) -> the figure assembles -> numbered callouts, one per phrase,
// with the camera travelling to each -> pull back to "Fig. NN / 07" -> shared end card.
// spec.figure picks the drawing: 'plenary' (Conferences & PCO), 'mice' (letters), 'layers' (generic exploded plates).
export default function anatomy(spec, K, ev) {
  const F = FIGS[spec.figure];
  if (!F) throw new Error('anatomy: unknown figure ' + spec.figure);
  return F(spec, K, ev);
}

// ------------------------------------------------------------------ shared pieces
/** hook title: lines rise one by one; a blue dot drops in as the full stop. Returns the dot's resting position. */
function hookTitle(g, K, t, lines, o) {
  const { x = K.SAFE.x0, y = 820, size = 122, lh = 1.04, t0 = 0, b = 0.5, out = 99, color = K.C.ink, dotT = null } = o;
  let last = [x, y];
  lines.forEach((l, i) => {
    const w = K.rise(g, l, x, y + i * size * lh, { size, weight: 500, ls: -0.035, color }, K.seg(t, t0 + i * b * 0.5, t0 + i * b * 0.5 + 0.6), K.seg(t, out + i * 0.05, out + 0.4 + i * 0.05));
    if (i === lines.length - 1) last = [x + K.measure(g, l, size, 500, -0.035) + size * 0.16, y + i * size * lh];
  });
  return last;
}
/** caption block in the lower safe area: number, title, description (rises in, rises out) */
function caption(g, K, t, c, t0, t1, o = {}) {
  const { y = 1268, gr, total = 5 } = o;
  const p = K.seg(t, t0, t0 + 0.6), q = K.seg(t, t1 - 0.2, t1 + 0.15);
  if (p <= 0 || q >= 1) return;
  K.rise(g, `${String(c.n).padStart(2, '0')} / ${String(total).padStart(2, '0')}`, K.SAFE.x0, y, { size: 28, weight: 600, ls: 0.14, color: gr.bg === K.C.blue ? K.C.white : K.C.blue }, p, q);
  K.rise(g, c.title, K.SAFE.x0, y + 82, { size: 70, weight: 500, ls: -0.03, color: gr.fg }, K.seg(t, t0 + 0.06, t0 + 0.7), q);
  const dl = K.wrap(g, c.desc || '', K.SAFE.w - 40, 36, 500, -0.005);
  dl.slice(0, 2).forEach((l, i) => K.rise(g, l, K.SAFE.x0, y + 140 + i * 46, { size: 36, weight: 500, ls: -0.005, color: gr.sub }, K.seg(t, t0 + 0.14 + i * 0.05, t0 + 0.8 + i * 0.05), q));
}
/** numbered marker with a leader line (figure-style callout) */
function marker(g, K, x, y, n, p, tx, ty, s = 1) {
  if (p <= 0) return;
  const e = K.decel(K.clamp(p * 1.6)), r = 27 / s;
  if (tx != null) K.line(g, x, y, K.lerp(x, tx, e), K.lerp(y, ty, e), K.C.blue, 3 / s);
  if (tx != null) K.circle(g, tx, ty, 7 / s * e, K.C.blue);
  K.circle(g, x, y, r * K.spring(p * 0.6, 3, 0.55), K.C.blue);
  K.text(g, String(n), x, y + 9.5 / s, { size: 26 / s, weight: 600, color: K.C.white, align: 'center', alpha: K.clamp(p * 3 - 0.6) });
}

// ====================================================================================== plenary (Conferences & PCO)
function plenary(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, inout, wobble, bump, spring } = K;
  const gr = K.GROUNDS[spec.ground || 'white'];
  const bpm = spec.music?.bpm || 120, B = K.grid(bpm), b = B.beat;
  const CO = spec.callouts, NC = CO.length, per = spec.per || 5;          // beats per callout
  const T = { hookOut: B(3.5), build: B(4.5), c0: B(8.5) };
  T.cs = CO.map((_, i) => T.c0 + i * per * b);
  T.pull = T.c0 + NC * per * b; T.end = T.pull + 5 * b;
  const dur = T.end + 3.9;
  // figure space: 900 x 860, placed at (90, 380) on screen
  const VP = [310, 1205], VC = 757;   // figure viewport (screen y) and its centre
  const room = { x0: 30, y0: 30, x1: 870, y1: 800, r: 70 }, door = [390, 510];
  const stage = { x: 450, y: 120, w: 430, h: 74 };
  const blocks = [115, 372, 629], sp = 31, rows = 10, rowY0 = 250, perRow = 6;
  const seats = [];
  for (let r = 0; r < rows; r++) for (let bI = 0; bI < 3; bI++) for (let s = 0; s < perRow; s++) seats.push({ x: blocks[bI] + s * sp + 8, y: rowY0 + r * sp * 1.12, r, bI, s });
  const aisles = [blocks[1] - 34, blocks[2] - 34, blocks[0] - 40, blocks[2] + perRow * sp + 12];
  const counters = [300, 450, 600], deskY = 690;
  // delegates: one per seat, front rows first, arriving through the door, badged at a counter, then seated
  const R = K.rng(7), order = seats.map((s, i) => i).sort((a, c) => (seats[a].r - seats[c].r) || (R() - 0.5));
  const tA0 = T.build + 3 * b, tA1 = T.pull - 1.2, NS = seats.length;
  const dels = order.map((si, k) => {
    const s = seats[si], ta = tA0 + (tA1 - tA0) * Math.pow(k / NS, 0.85) + R() * 0.12, ci = k % 3;
    const aisle = s.bI === 0 ? aisles[2] : s.bI === 1 ? aisles[0] : aisles[1];
    const ax = s.s < 3 ? (s.bI === 0 ? aisles[2] : aisles[s.bI - 1]) : (s.bI === 2 ? aisles[3] : aisles[s.bI]);
    const pts = [[450 + (R() - 0.5) * 60, 980], [450 + (R() - 0.5) * 40, 812], [counters[ci], deskY + 34], [counters[ci], deskY - 40], [ax, s.y + 16], [ax, s.y], [s.x, s.y]];
    return { s, ta, pts, ci, dur: 2.2 + R() * 0.5, pause: 0.25 };
  });
  const delPos = (d, t) => {
    const u = (t - d.ta) / d.dur; if (u <= 0) return null; if (u >= 1) return { x: d.s.x, y: d.s.y, seated: true, badge: true };
    // piecewise along the path with a pause at the counter (index 2 -> 3)
    const segs = []; let L = 0; for (let i = 1; i < d.pts.length; i++) { const l = Math.hypot(d.pts[i][0] - d.pts[i - 1][0], d.pts[i][1] - d.pts[i - 1][1]); segs.push(l); L += l; }
    const pauseF = d.pause / d.dur, uu = u < 0.42 ? u / 0.42 * 0.42 : u; // simple: hold at counter between 0.42 and 0.42+pauseF
    let s = (u < 0.42 ? inout(u / 0.42) * 0.42 : u < 0.42 + pauseF ? 0.42 : 0.42 + inout((u - 0.42 - pauseF) / (1 - 0.42 - pauseF)) * 0.58) * L;
    for (let i = 0; i < segs.length; i++) { if (s <= segs[i]) { const f = s / segs[i]; return { x: lerp(d.pts[i][0], d.pts[i + 1][0], f), y: lerp(d.pts[i][1], d.pts[i + 1][1], f), badge: u > 0.42 }; } s -= segs[i]; }
    return { x: d.s.x, y: d.s.y };
  };
  // camera per callout (figure coords): [cx, cy, zoom]
  const cam0 = [450, 430, 1.0];
  const camKeys = [[0, ...cam0]];
  CO.forEach((c, i) => { camKeys.push([T.cs[i], ...(i ? camKeys[camKeys.length - 1].slice(1) : cam0)]); camKeys.push([T.cs[i] + 1.3, ...(c.focus || cam0)]); });
  camKeys.push([T.pull, ...camKeys[camKeys.length - 1].slice(1)], [T.pull + 1.1, 450, 420, 0.86]);
  const camAt = t => { let k = 1; while (k < camKeys.length - 1 && camKeys[k][0] < t) k++; const a = camKeys[k - 1], z = camKeys[k]; const u = K.emph(clamp((t - a[0]) / Math.max(1e-6, z[0] - a[0]))); return [lerp(a[1], z[1], u), lerp(a[2], z[2], u), lerp(a[3], z[3], u)]; };
  const active = t => { let a = -1; for (let i = 0; i < NC; i++) if (t >= T.cs[i]) a = i; return t >= T.pull ? -1 : a; };
  const hl = (i, t) => clamp(seg(t, T.cs[i] + 0.3, T.cs[i] + 0.9) - seg(t, (T.cs[i + 1] ?? T.pull) - 0.1, (T.cs[i + 1] ?? T.pull) + 0.4)); // highlight envelope

  // ---- sound
  ev.push({ t: B(2), type: 'land', i: 2, pitch: 'A5' });
  ev.push({ t: T.hookOut, type: 'whoosh', dur: 0.5, v: 0.5 });
  ev.push({ t: T.build, type: 'note', inst: 'pluck', pitch: 'D4', dur: 1.2 }, { t: T.build + b, type: 'note', inst: 'pluck', pitch: 'A4', dur: 1.2 }, { t: T.build + 2 * b, type: 'stamp', pitch: 'D3', v: 0.7 });
  CO.forEach((c, i) => { ev.push({ t: T.cs[i], type: 'click', v: 0.9 }, { t: T.cs[i] + 0.3, type: 'note', inst: 'glock', pitch: ['A5', 'B5', 'C#6', 'D6', 'E6', 'F#6', 'A6'][i], v: 0.8 }); });
  ev.push({ t: T.pull, type: 'whoosh', dur: 0.8, up: false, v: 0.4 }, { t: T.pull + b, type: 'hit', chord: 'Gmaj9' });
  K.endcardEvents(ev, T.end, b);

  function figure(g, t) {
    const A = active(t);
    const built = seg(t, T.build, T.build + 1.4);
    // room outline draws itself (two strokes from the door, round caps)
    const rp = emph(built);
    const per1 = outlineL, per2 = per1.map(([x, y]) => [900 - x, y]);
    K.polyline(g, per1, C.violet, 6, 0, rp); K.polyline(g, per2, C.violet, 6, 0, rp);
    // stage + screens
    const sp1 = spring(t - (T.build + 0.5), 3, 0.6);
    K.pill(g, stage.x, stage.y, stage.w * sp1, stage.h * clamp(sp1 * 1.5), C.violet);
    const scr = hl(2, t);
    [[150, 108], [750, 108]].forEach(([x, y]) => { if (sp1 > 0.1) { K.pillS(g, x, y, 130 * sp1, 30, C.violet, 4); K.pill(g, x, y, (130 - 8) * sp1 * scr, 22, C.blue); } });
    // lectern
    K.circle(g, stage.x + 140, stage.y, 13 * sp1, C.white);
    // programme strip above the stage: stroke · gap · dot rhythm (callout 1)
    const pr = hl(0, t);
    if (pr > 0) { let x = 90; const lens = [120, 70, 150, 90, 110]; lens.forEach((l, i) => { const u = decel(clamp(pr * 1.6 - i * 0.12)); K.line(g, x, 0 - 18, x + l * u, -18, C.blue, 12); K.circle(g, x + l + 26, -18, 7 * u, C.violet); x += l + 58; }); }
    // sightlines (callout 3)
    if (scr > 0) for (const sx of [150, 750]) for (const ty of [260, 420, 580]) K.line(g, sx, 130, 450 + (sx - 450) * 0.1, ty, C.blue, 2, decel(scr), 0.5 * scr);
    // seats
    seats.forEach((s, i) => { const u = decel(seg(t, T.build + 0.6 + (s.r * 0.05 + s.s * 0.012 + s.bI * 0.02), T.build + 1.0 + s.r * 0.05 + s.s * 0.012 + s.bI * 0.02)); if (u > 0) K.circle(g, s.x, s.y, 8.5 * u, C.sand2 === undefined ? '#ddd' : '#E4E0EA'); });
    // registration counters (callout 2 highlight)
    const rg = hl(1, t);
    counters.forEach((x, i) => { const u = spring(t - (T.build + 0.9 + i * 0.08), 3, 0.6); K.pill(g, x, deskY, 92 * u, 30 * clamp(u * 1.4), rg > 0.01 ? (rg > 0.5 ? C.blue : C.violet) : C.violet); });
    // delegates
    for (const d of dels) {
      const p = delPos(d, t); if (!p) continue;
      if (p.y > 950) continue;
      K.circle(g, p.x, p.y, 9, p.badge ? C.blue : C.violet);
    }
    // speaker walk (callout 4): side door -> lectern
    const s4 = seg(t, T.cs[3] + 0.4, T.cs[3] + 2.0);
    if (t > T.cs[3] + 0.4) { const e = inout(s4); const x = lerp(840, stage.x + 140, e), y = lerp(250, stage.y, e) - bump(clamp(s4 * 3 % 1)) * 0 ; K.circle(g, x, y, 12, C.blue); if (s4 >= 1) K.ringS(g, x, y, 12 + 40 * decel(seg(t, T.cs[3] + 2.0, T.cs[3] + 2.8)), C.blue, 3, 1 - seg(t, T.cs[3] + 2.0, T.cs[3] + 2.8)); }
    // delegate journey (callout 5): route from outside (airport / hotel capsules) to the door
    const jr = clamp(seg(t, T.cs[4] + 0.2, T.cs[4] + 1.6));
    if (jr > 0 && t < T.pull + 0.6) {
      g.save(); g.globalAlpha = 1 - seg(t, T.pull, T.pull + 0.5);
      const j = jr, pts = [[120, 1180], [120, 1040], [300, 960], [450, 960], [450, 812]];
      K.pill(g, 120, 1220, 150 * decel(clamp(j * 3)), 60, C.violet); K.circle(g, 172, 1220, 18 * decel(clamp(j * 3)), C.blue);
      K.pill(g, 760, 1110, 170 * decel(clamp(j * 3 - 0.4)), 60, C.violet); K.circle(g, 818, 1110, 18 * decel(clamp(j * 3 - 0.4)), C.blue);
      K.polyline(g, pts, C.blue, 5, 0, emph(j)); K.polyline(g, [[760, 1080], [760, 960], [450, 960]], C.blue, 5, 0, emph(clamp(j * 1.4 - 0.3)));
      g.restore();
    }
    // markers
    CO.forEach((c, i) => { if (!c.marker) return; const p = seg(t, T.cs[i] + 0.15, T.cs[i] + 0.8) * (1 - seg(t, T.pull + 0.2, T.pull + 0.6)); marker(g, K, c.marker[0], c.marker[1], c.n, p * (i <= A || t >= T.pull ? 1 : 0), c.target?.[0], c.target?.[1], camAt(t)[2]); });
  }
  const outlineL = (() => { const { x0, y0, y1, r } = room, o = [[door[0], y1], [x0 + r, y1]];
    const arc = (cx, cy, a0, a1) => { for (let q = 1; q <= 10; q++) { const a = a0 + (a1 - a0) * q / 10; o.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); } };
    arc(x0 + r, y1 - r, Math.PI / 2, Math.PI); o.push([x0, y0 + r]); arc(x0 + r, y0 + r, Math.PI, Math.PI * 1.5); o.push([450, y0]); return o; })();

  function draw(g, t) {
    const cam = camAt(t), k = cam[2], kick = wobble(t - T.build - 2 * b, 5, 0.35) * 5;
    // figure
    if (t >= T.build - 0.1 && t < T.end + 0.7) {
      g.save(); g.beginPath(); g.rect(0, VP[0], W, VP[1] - VP[0]); g.clip();
      g.translate(W / 2, VC + kick); g.scale(k, k); g.translate(-cam[0], -cam[1]);
      figure(g, t); g.restore();
      const rl = emph(seg(t, T.build, T.build + 0.8)) * (1 - accel(seg(t, T.end, T.end + 0.4)));
      K.line(g, SAFE.x0, VP[0], lerp(SAFE.x0, SAFE.x1, rl), VP[0], gr.rule, 2); K.line(g, SAFE.x1, VP[1], lerp(SAFE.x1, SAFE.x0, rl), VP[1], gr.rule, 2);
    }
    // hook title; its full stop is the dot that hops down to the door and becomes the first delegate
    if (t < T.hookOut + 0.8) {
      const pos = hookTitle(g, K, t, spec.hook, { b, out: T.hookOut, color: gr.fg, y: 760 });
      const rD = 15;
      if (t < T.hookOut) { const d = L_drop(K, t - B(2)); K.blob(g, pos[0], pos[1] + d.y, rD, C.blue, d.sx, d.sy, true); }
      else { // hop to the door (screen coords of figure point (450, 812))
        const dx = W / 2 + (450 - cam[0]) * k, dy = VC + (812 - cam[1]) * k, m = K.L.hop(t, T.hookOut, T.hookOut + 0.7, pos[0], pos[1] - rD, dx, dy, 120);
        if (t < T.hookOut + 0.7) K.circle(g, m.x, m.y, lerp(rD, 9 * k, seg(t, T.hookOut, T.hookOut + 0.7)), C.blue);
      }
    }
    // captions
    CO.forEach((c, i) => caption(g, K, t, c, T.cs[i] + 0.2, T.cs[i + 1] ?? T.pull, { gr, total: NC }));
    // final title
    const fp = seg(t, T.pull + 0.5, T.pull + 1.1), fq = seg(t, T.end - 0.1, T.end + 0.3);
    K.rise(g, spec.figTitle, SAFE.x0, 1330, { size: 84, weight: 500, ls: -0.03, color: gr.fg }, fp, fq);
    K.rise(g, spec.figLabel, SAFE.x0, 1404, { size: 30, weight: 600, ls: 0.12, color: C.blue }, seg(t, T.pull + 0.7, T.pull + 1.3), fq);
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    K.endcard(g, t, T.end, b, { ox: W / 2 + (stage.x + 140 - cam[0]) * cam[2], oy: VC + (stage.y - cam[1]) * cam[2], spec });
  }
  return { dur, draw, cover: T.pull + 1.9 };
}
const L_drop = (K, tl) => K.L.drop(tl, { H: 700, h1: 40, e: 0.35 });

const FIGS = { plenary };
export { FIGS, hookTitle, caption, marker };

// ====================================================================================== mice (letters)
// Four letters slam in; they fly up to become an index row; each word in turn expands with its own small machine;
// the four words stack for the finale. spec.sections = [{word, desc, fig: 'table'|'podium'|'rows'|'booths'}]
function mice(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, inout, wobble, spring, bump } = K;
  const gr = K.GROUNDS[spec.ground || 'white'];
  const bpm = spec.music?.bpm || 120, B = K.grid(bpm), b = B.beat;
  const SEC = spec.sections, NS = SEC.length, per = spec.per || 6;
  const T = { slam: [0, 1, 2, 3].map(i => B(i)), up: B(4.5), s0: B(5) };
  T.ss = SEC.map((_, i) => T.s0 + i * per * b); T.fin = T.s0 + NS * per * b; T.end = T.fin + 6 * b;
  const dur = T.end + 3.9;
  const letters = SEC.map(s => s.word[0]);
  const cv = document.createElement('canvas').getContext('2d');
  const HS = 330, hw = letters.map(l => K.measure(cv, l, HS, 500, -0.02)), hgap = 26, htot = hw.reduce((a, c) => a + c, 0) + hgap * (NS - 1);
  const hookX = []; { let x = W / 2 - htot / 2; for (const w of hw) { hookX.push(x); x += w + hgap; } }
  const IS = 64, iw = letters.map(l => K.measure(cv, l, IS, 500, 0)), idxX = []; { let x = SAFE.x0; for (const w of iw) { idxX.push(x); x += w + 34; } }
  const IY = 420, WY = 630, WS = 138, FC = [540, 975];
  const PIT = ['D4', 'F#4', 'A4', 'D5'];
  T.slam.forEach((t, i) => ev.push({ t, type: 'stamp', pitch: PIT[i], v: 1 }));
  ev.push({ t: T.up, type: 'whoosh', dur: 0.5, v: 0.5 });
  SEC.forEach((s, i) => { ev.push({ t: T.ss[i], type: 'click', v: 0.9 }, { t: T.ss[i] + 0.05, type: 'note', inst: 'marimba', pitch: PIT[i], v: 0.9 }); });
  ev.push({ t: T.fin, type: 'whoosh', dur: 0.6, up: false, v: 0.4 }, { t: T.fin + 2 * b, type: 'hit', chord: 'Gmaj9' });
  K.endcardEvents(ev, T.end, b);
  // figure micro-events (sound): one note per dot that arrives
  const figNotes = { table: 8, podium: 3, rows: 12, booths: 6 };
  SEC.forEach((s, i) => { const n = figNotes[s.fig] || 6; for (let k = 0; k < n; k++) ev.push({ t: T.ss[i] + 0.5 + k * (s.fig === 'rows' ? 0.125 : 0.25), type: 'note', inst: s.fig === 'podium' ? 'xylophone' : 'marimba', pitch: ['A5', 'B5', 'D6', 'E6', 'F#6', 'A6'][k % 6], v: 0.45 }); });

  const act = t => { let a = -1; for (let i = 0; i < NS; i++) if (t >= T.ss[i]) a = i; return t >= T.fin ? -1 : a; };
  function fig(g, kind, t, t0, out) {
    const u = t - t0, cx = FC[0], cy = FC[1];
    g.save(); g.globalAlpha = 1 - out; g.translate(0, out * -30);
    if (kind === 'table') { // a boardroom: one long capsule table, people take their seats on the beat, a screen at the end
      const tp = spring(u - 0.1, 2.6, 0.6);
      K.pill(g, cx - 40, cy, 600 * tp, 150 * clamp(tp * 1.3), C.violet);
      K.pillS(g, cx + 380, cy, 26, 220 * decel(seg(u, 0.2, 0.7)), C.blue, 10);
      for (let k = 0; k < 8; k++) { const side = k % 2 ? 1 : -1, x = cx - 300 + 85 * Math.floor(k / 2) * 1.45, yy = cy + side * 128, p = spring(u - 0.5 - k * 0.25, 3, 0.5);
        K.circle(g, x, yy - (1 - clamp(p)) * 60 * side * -1, 30 * clamp(p * 1.2), k === 7 ? C.blue : C.violet); }
    } else if (kind === 'podium') { // incentives: three dots hop onto a podium; the winner gets the ring
      const hs = [190, 290, 140], xs = [cx - 215, cx, cx + 215], base = cy + 250;
      xs.forEach((x, k) => { const p = decel(seg(u, 0.1 + k * 0.08, 0.6 + k * 0.08)), h = hs[k] * p; if (h < 2) return;
        g.beginPath(); g.roundRect(x - 90, base - h, 180, h, [28, 28, 0, 0]); g.fillStyle = k === 1 ? C.violet : '#D9D2E6'; g.fill();
        K.text(g, String([2, 1, 3][k]), x, base - 26, { size: 40, weight: 600, color: k === 1 ? C.white : C.violet, align: 'center', alpha: clamp(p * 2 - 1) }); });
      [0, 1, 2].forEach(k => { const tk = 0.6 + [1, 2, 0][k] * 0.28, dt = u - tk, top = base - hs[k] - 34;
        if (dt < -0.05) return; const m = K.L.hop(u, tk, tk + 0.45, xs[k], base + 120, xs[k], top, 160);
        const y = dt < 0.45 ? m.y : top, w = dt >= 0.45 ? wobble(dt - 0.45, 4, 0.4) * 0.25 : 0;
        K.blob(g, xs[k], y + 34, 34, k === 1 ? C.blue : C.violet, 1 + w, 1 - w, true); });
      const rp = seg(u, 1.6, 2.6), ry = base - hs[1] - 34; if (rp > 0) { K.ringS(g, cx, ry, 34 + 130 * decel(rp), C.blue, 6 * (1 - rp), 1 - rp); K.ringS(g, cx, ry, 54, C.blue, 5, decel(clamp(rp * 3))); }
    } else if (kind === 'rows') { // conferences: rows of delegates face a stage; a speaker arrives
      K.pill(g, cx, cy - 210, 520 * spring(u - 0.1, 2.6, 0.6), 64, C.violet);
      for (let r = 0; r < 4; r++) for (let k = 0; k < 9; k++) { const p = decel(seg(u, 0.4 + r * 0.12 + k * 0.03, 0.75 + r * 0.12 + k * 0.03)); K.circle(g, cx - 320 + k * 80, cy - 60 + r * 85 + (1 - p) * 40, 22 * p, r === 0 && k === 4 ? C.blue : C.violet); }
      const sp = inout(seg(u, 1.2, 2.0)); if (u > 1.2) K.circle(g, lerp(cx + 330, cx + 90, sp), cy - 210, 20, C.white);
    } else if (kind === 'booths') { // exhibitions: a grid of booths switch on as visitors pass
      const pts = [[-300, -150], [0, -150], [300, -150], [-300, 60], [0, 60], [300, 60], [-300, 270], [0, 270], [300, 270]];
      pts.forEach(([x, y], k) => { const p = decel(seg(u, 0.1 + k * 0.04, 0.5 + k * 0.04)), on = decel(seg(u, 0.6 + k * 0.22, 0.85 + k * 0.22));
        K.toggle(g, cx + x, cy + y, 220 * p, 96 * p, on, { line: C.violet, fill: on > 0.5 ? C.sky : C.white, person: C.blue, off: C.violet, lw: 6, a: p }); });
      const path = pts.map(([x, y]) => [cx + x, cy + y - 70]); const vp = clamp((u - 0.5) / 2.2);
      if (u > 0.5 && vp < 1) { const f = vp * (path.length - 1), i = Math.floor(f), s = f - i, a = path[i], z = path[Math.min(path.length - 1, i + 1)]; const m = K.L.hop(s, 0, 1, a[0], a[1], z[0], z[1], 50); K.circle(g, m.x, m.y, 20, C.blue); }
    }
    g.restore();
  }
  function draw(g, t) {
    const A = act(t);
    // big letters: hook layout -> index row (and back to big for the finale)
    const toIdx = emph(seg(t, T.up, T.up + 0.6)), toFin = emph(seg(t, T.fin + 0.1, T.fin + 0.8));
    letters.forEach((l, i) => {
      const sl = seg(t, T.slam[i], T.slam[i] + 0.35); if (sl <= 0) return;
      const sc = 1 + 0.5 * (1 - decel(sl)) - 0.12 * wobble(t - T.slam[i] - 0.1, 4, 0.4) * 0;
      const kick = wobble(t - T.slam[i], 5, 0.4) * 10;
      let x = lerp(hookX[i], idxX[i], toIdx), y = lerp(1000, IY, toIdx), s = lerp(HS * sc, IS, toIdx);
      // finale: back to a stacked list where each letter is the initial of its word
      x = lerp(x, SAFE.x0, toFin); y = lerp(y, 690 + i * 150, toFin); s = lerp(s, 132, toFin);
      const on = (A === i && toFin < 0.5) || toFin > 0.5;
      K.text(g, l, x, y + kick * (1 - toIdx), { size: s, weight: 500, ls: -0.02, color: on || toIdx < 0.5 ? (toFin > 0.5 ? C.blue : A === i ? C.blue : C.violet) : '#C9C3D3', alpha: decel(clamp(sl * 2)) });
      if (A === i && toIdx > 0.9 && toFin < 0.1) K.circle(g, x + iw[i] / 2, IY + 26, 7 * decel(seg(t, T.ss[i], T.ss[i] + 0.3)), C.blue);
    });
    // finale words
    SEC.forEach((s, i) => { const lw = K.measure(g, s.word[0], 132, 500, -0.02); K.rise(g, s.word.slice(1), SAFE.x0 + lw + 2, 690 + i * 150, { size: 132, weight: 500, ls: -0.02, color: gr.fg }, seg(t, T.fin + 0.6 + i * 0.1, T.fin + 1.2 + i * 0.1), seg(t, T.end - 0.2, T.end + 0.2)); });
    K.rise(g, spec.figLabel, SAFE.x0, 1330, { size: 30, weight: 600, ls: 0.12, color: C.blue }, seg(t, T.fin + 1.4, T.fin + 2.0), seg(t, T.end - 0.2, T.end + 0.2));
    // sections
    SEC.forEach((s, i) => {
      const t0 = T.ss[i], t1 = T.ss[i + 1] ?? T.fin; if (t < t0 - 0.1 || t > t1 + 0.4) return;
      const q = seg(t, t1 - 0.25, t1 + 0.1);
      K.rise(g, `${String(i + 1).padStart(2, '0')} / ${String(NS).padStart(2, '0')}`, SAFE.x1, IY, { size: 26, weight: 600, ls: 0.14, color: gr.sub, align: 'right' }, seg(t, t0, t0 + 0.4), q);
      const lw = K.measure(g, s.word[0], WS, 500, -0.03);
      K.rise(g, s.word[0], SAFE.x0, WY, { size: WS, weight: 500, ls: -0.03, color: C.blue }, seg(t, t0, t0 + 0.55), q);
      K.rise(g, s.word.slice(1), SAFE.x0 + lw + 2, WY, { size: WS, weight: 500, ls: -0.03, color: gr.fg }, seg(t, t0 + 0.08, t0 + 0.65), q);
      fig(g, s.fig, t, t0, accel(q));
      K.wrap(g, s.desc, SAFE.w - 40, 40, 500).slice(0, 2).forEach((l, k) => K.rise(g, l, SAFE.x0, 1345 + k * 52, { size: 40, weight: 500, color: gr.sub }, seg(t, t0 + 0.3 + k * 0.06, t0 + 0.9 + k * 0.06), q));
    });
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    K.endcard(g, t, T.end, b, { ox: SAFE.x0 + 40, oy: 690, spec });
  }
  return { dur, draw, cover: T.fin + 2.4 };
}
FIGS.mice = mice;

// ====================================================================================== layers (generic)
// A service as a stack of isometric capsule plates: they drop in and stack, lift apart, and each one is called out
// in turn (caption below, the plate turns blue); then they close back into one. Works for any service: give
// spec.hook, spec.callouts [{n, title, desc}], spec.figTitle, spec.figLabel. Plate glyphs cycle through the pattern language.
function layers(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, emph, inout, wobble, spring } = K;
  const gr = K.GROUNDS[spec.ground || 'white'];
  const bpm = spec.music?.bpm || 120, B = K.grid(bpm), b = B.beat;
  const CO = spec.callouts, N = CO.length, per = spec.per || 4;
  const AC = gr.bg === C.blue ? C.white : C.blue;
  const T = { hookOut: B(3.5), build: B(5), open: B(5) + N * 0.18 + 0.3, c0: 0 };
  T.c0 = T.open + 0.9; T.cs = CO.map((_, i) => T.c0 + i * per * b); T.close = T.c0 + N * per * b; T.end = T.close + 5 * b;
  const dur = T.end + 3.9;
  const glyphs = spec.glyphs || ['grid', 'rhythm', 'toggle', 'rings', 'people', 'grid', 'rhythm'];
  ev.push({ t: B(2), type: 'land', i: 2, pitch: 'A5' }, { t: T.hookOut, type: 'whoosh', dur: 0.5, v: 0.5 });
  CO.forEach((c, i) => ev.push({ t: T.build + i * 0.18 + 0.35, type: 'stamp', pitch: ['D3', 'F#3', 'A3', 'D4', 'F#4', 'A4', 'D5'][i], v: 0.55 }));
  ev.push({ t: T.open, type: 'whoosh', dur: 0.8, v: 0.4 });
  CO.forEach((c, i) => ev.push({ t: T.cs[i], type: 'click', v: 0.9 }, { t: T.cs[i] + 0.25, type: 'note', inst: 'glock', pitch: ['A5', 'B5', 'C#6', 'D6', 'E6', 'F#6', 'A6'][i], v: 0.8 }));
  ev.push({ t: T.close, type: 'stamp', pitch: 'D3', v: 0.9 }, { t: T.close + b, type: 'hit', chord: 'Gmaj9' });
  K.endcardEvents(ev, T.end, b);
  const PW = 520, sc = 0.82;
  function plateY(i, t) {
    const drop = K.L.drop(t - (T.build + i * 0.18 + 0.35), { H: 900, h1: 30, e: 0.3 });
    const stackY = 1010 - i * 34, openY = 1050 - i * (560 / Math.max(1, N - 1)) * (N > 4 ? 1 : 0.9);
    const o = emph(seg(t, T.open, T.open + 0.9)) * (1 - emph(seg(t, T.close - 0.1, T.close + 0.5)));
    return { y: lerp(stackY, openY, o) + drop.y * 0.9, a: drop.o };
  }
  function glyph(g, kind, act, i) {
    const col = act ? C.blue : C.violet, c2 = act ? C.blue : '#C9C3D3';
    if (kind === 'grid') for (let x = -180; x <= 180; x += 60) for (let y = -180; y <= 180; y += 60) K.circle(g, x, y, 10, (x + y) % 120 === 0 ? col : c2);
    else if (kind === 'rhythm') for (let r = -2; r <= 2; r++) { const L = [180, 90, 240, 130, 200][r + 2]; K.line(g, -200, r * 80, -200 + L, r * 80, col, 16); K.circle(g, -200 + L + 32, r * 80, 9, r === 0 ? C.blue : col); }
    else if (kind === 'toggle') K.toggle(g, 0, 0, 380, 160, act ? 1 : 0, { line: col, fill: null, person: C.blue, off: col, lw: 10 });
    else if (kind === 'rings') for (let r = 60; r <= 220; r += 50) K.ringS(g, 0, 0, r, r === 110 ? C.blue : col, 6);
    else if (kind === 'people') { const R = K.rng(5 + i); for (let k = 0; k < 16; k++) K.circle(g, (R() - 0.5) * 380, (R() - 0.5) * 380, 16, k % 5 === 0 ? C.blue : col); }
  }
  function draw(g, t) {
    let A = -1; for (let i = 0; i < N; i++) if (t >= T.cs[i] && t < T.close) A = i;
    for (let i = 0; i < N; i++) {
      if (t < T.build + i * 0.18 + 0.35 - 0.5) continue;
      const p = plateY(i, t), act = A === i, lift = act ? 22 * emph(seg(t, T.cs[i], T.cs[i] + 0.4)) : 0;
      g.save(); g.globalAlpha = p.a; g.translate(W / 2 + (act ? 0 : 0), p.y - lift); g.scale(sc, sc * 0.54); g.rotate(Math.PI / 4);
      // plate thickness (a darker offset copy), then the face
      g.save(); g.translate(14, 14); g.beginPath(); g.roundRect(-PW / 2, -PW / 2, PW, PW, 90); g.fillStyle = act ? C.blue2 : C.violet; g.fill(); g.restore();
      g.beginPath(); g.roundRect(-PW / 2, -PW / 2, PW, PW, 90); g.fillStyle = act ? C.sky : C.white; g.fill(); g.strokeStyle = act ? C.blue : C.violet; g.lineWidth = 5; g.stroke();
      glyph(g, glyphs[i % glyphs.length], act, i);
      g.restore();
      // number tag on the right corner of the plate
      const op = emph(seg(t, T.open + 0.4, T.open + 0.9)) * (1 - seg(t, T.close - 0.2, T.close + 0.1));
      if (op > 0) { const x = W / 2 + PW * sc * 0.707 + 30, y = p.y - lift; K.line(g, x - 40, y, x, y, act ? AC : gr.rule, 3, op); K.circle(g, x + 22, y, 22 * op, act ? AC : gr.bg); K.ringS(g, x + 22, y, 21, act ? AC : gr.stroke, 3, op);
        K.text(g, String(i + 1), x + 22, y + 8, { size: 22, weight: 600, color: act ? gr.bg : gr.stroke, align: 'center', alpha: op }); }
    }
    if (t < T.hookOut + 0.8) {
      const pos = hookTitle(g, K, t, spec.hook, { b, out: T.hookOut, color: gr.fg, y: 760 });
      const d = K.L.drop(t - B(2), { H: 700, h1: 40, e: 0.35 });
      if (t < T.hookOut + 0.3) K.blob(g, pos[0], pos[1] + d.y - accel(seg(t, T.hookOut, T.hookOut + 0.3)) * 200, 15, AC, d.sx, d.sy, true);
    }
    CO.forEach((c, i) => caption(g, K, t, c, T.cs[i] + 0.15, T.cs[i + 1] ?? T.close, { gr, total: N, y: 1268 }));
    K.rise(g, spec.figTitle, SAFE.x0, 1330, { size: 84, weight: 500, ls: -0.03, color: gr.fg }, seg(t, T.close + 0.3, T.close + 0.9), seg(t, T.end - 0.1, T.end + 0.3));
    K.rise(g, spec.figLabel, SAFE.x0, 1404, { size: 30, weight: 600, ls: 0.12, color: AC }, seg(t, T.close + 0.5, T.close + 1.1), seg(t, T.end - 0.1, T.end + 0.3));
    K.chrome(g, spec, gr, seg(t, 0.1, 0.7), seg(t, T.end, T.end + 0.3));
    K.endcard(g, t, T.end, b, { ox: W / 2, oy: 1010 - (N - 1) * 34, spec });
  }
  return { dur, draw, cover: T.cs[Math.min(2, N - 1)] + 1.5 };
}
FIGS.layers = layers;
