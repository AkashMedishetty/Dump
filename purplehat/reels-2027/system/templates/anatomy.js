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
  K.rise(g, `${String(c.n).padStart(2, '0')} / ${String(total).padStart(2, '0')}`, K.SAFE.x0, y, { size: 28, weight: 600, ls: 0.14, color: K.C.blue }, p, q);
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
  CO.forEach((c, i) => { camKeys.push([T.cs[i], ...(i ? camKeys[camKeys.length - 1].slice(1) : cam0)]); camKeys.push([T.cs[i] + 0.9, ...(c.focus || cam0)]); });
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
  return { dur, draw, cover: T.cs[1] + 2.0 };
}
const L_drop = (K, tl) => K.L.drop(tl, { H: 700, h1: 40, e: 0.35 });

const FIGS = { plenary };
export { FIGS, hookTitle, caption, marker };
