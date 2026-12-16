// The Making Of — a drawing wall that draws your drawing back to you.
// Guests draw on the wall (touch), on their phones (relay) or with a mouse. The moment they lift the pen,
// the wall replays their drawing as a film of it being made, in the medium's own order (pencil → washes
// → nib, or two riso drums, or a pixel grid), then files it into the mural as the next numbered plate.
// Every few drawings the whole wall replays itself: every plate, in the order it was made.
// Original code. Idea after alexgreensh/anidoodle (Apache-2.0): a picture is a score of marks.
import { createPiece, clamp, lerp, ease } from '../_kit/index.js';
import { MOTIF_NAMES, motifScore, prepare, pack, unpack } from './doodles.js';
import { MEDIA, mediaColors } from './media.js';
import { exportReel, download, downloadJSON } from './export.js';

const SAMPLE = ['sun', 'house', 'flower', 'cup', 'balloon', 'cat', 'tree', 'heart', 'bulb', 'mountain', 'sailboat', 'planet', 'snail', 'icecream', 'umbrella', 'star', 'cloud', 'smile', 'bird'];
const GUEST = ['fish', 'rocket', 'bird', 'cat', 'flower', 'sailboat', 'balloon', 'planet', 'umbrella', 'snail'];
const NOTES = ['D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5', 'D6'];
const STORE = 'anidoodle:wall:v1';
const pad3 = (n) => String(n).padStart(3, '0');

// ---------------------------------------------------------------- state
let L = null;                 // layout
let cells = [];               // { x, y, w, h, bx, by, bs, doodle, redraw, reserved, outgoing, landT }
let archive = [];             // every drawing, by number
let nextNo = 1, newSince = 0;
let drafts = [], fading = [], heroes = [], ghosts = [];
const strokeOf = new Map();   // pointer id → { dr, st }
let colors = null, themeV = 0, cache = new Map();
let muralA = 1, redrawNext = 0.3, lastRedraw = -1, demoNext = 2.4, demoCycle = 0, tl = null, draftSeq = 0;
let voices = {};

// ---------------------------------------------------------------- layout
function layout(k) {
  const { W, H, u } = k, portrait = H > W * 1.1;
  const gx0 = W * 0.055, gx1 = W * 0.945, gy0 = H * (portrait ? 0.115 : 0.165), gy1 = H * (portrait ? 0.875 : 0.845);
  const gw = gx1 - gx0, gh = gy1 - gy0, target = 18;
  const cols = Math.max(2, Math.round(Math.sqrt(target * gw / gh))), rows = Math.max(2, Math.round(target / cols));
  const cw = gw / cols, ch = gh / rows, labelH = u * 0.03;
  const bs = Math.min(cw * 0.8, (ch - labelH) * 0.84);
  const prev = cells, old = cells.map(c => c.doodle).filter(Boolean).sort((a, b) => a.no - b.no);
  cells = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x = gx0 + (c + 0.5) * cw, y = gy0 + (r + 0.5) * ch;
    cells.push({ x, y, w: cw, h: ch, bx: x, by: y - labelH * 0.45, bs, doodle: null, redraw: null, reserved: false, outgoing: null, landT: -9 });
  }
  // same grid: keep every plate where it was; otherwise refill in order, newest kept
  if (prev.length === cells.length) prev.forEach((c, i) => { cells[i].doodle = c.doodle; cells[i].reserved = c.reserved; });
  else old.slice(-cells.length).forEach((d, i) => cells[i].doodle = d);
  L = { portrait, gx0, gx1, gy0, gy1, gw, gh, cols, rows, labelH, headY: portrait ? 0.06 : 0.085, footY: portrait ? 0.94 : 0.925 };
}
function placeUI(k) {
  const { headY, footY } = L, x0 = 0.055, x1 = 0.945;
  k.titleUI.move([x0, headY]); k.countUI.move([x1, headY]); k.mediumUI.move([x0, footY]);
  k.cta.move([0.5, footY]); k.endUI.move([0.5, footY]); k.mark.move([x1, footY + 0.025]);
}

// where the two demo guests stand (side by side on a landscape wall, one above the other in portrait)
const spots = (k) => k.H > k.W * 1.1 ? [[0.5, 0.36], [0.5, 0.66]] : [[0.3, 0.52], [0.7, 0.5]];

// ---------------------------------------------------------------- doodles
function makeDoodle(strokes, from, motif) {
  const d = prepare({ no: nextNo++, seed: nextNo * 7 + 3, from, motif, strokes });
  archive.push(d); return d;
}
function sampleWall(k, leaveEmpty) {
  archive = []; nextNo = 1; cells.forEach(c => { c.doodle = null; c.redraw = null; c.reserved = false; c.outgoing = null; });
  // leave the cells nearest the two demo guests free, so their drawings land close to where they drew
  const empty = new Set();
  if (leaveEmpty) for (const [fx, fy] of spots(k)) { let best = -1, bd = 1e9; cells.forEach((c, i) => { const dd = Math.hypot(c.x - k.W * fx, c.y - k.H * fy); if (!empty.has(i) && dd < bd) { bd = dd; best = i; } }); empty.add(best); }
  let m = 0;
  cells.forEach((c, i) => { if (empty.has(i)) return; const name = SAMPLE[m++ % SAMPLE.length]; c.doodle = makeDoodle(motifScore(name, 100 + m), 'sample', name); });
}
function saveWall(k) {
  if (k.capture || k.input.mode === 'demo') return;
  try {
    const keep = archive.filter(d => d.from !== 'demo').slice(-400);
    localStorage.setItem(STORE, JSON.stringify({ v: 1, nextNo, wall: cells.map(c => c.doodle && c.doodle.from !== 'demo' ? c.doodle.no : null), archive: keep.map(pack) }));
  } catch (e) { console.warn('[anidoodle] archive not saved (storage full?) — export it from the panel', e); }
}
function loadWall(obj) {
  archive = obj.archive.map(o => prepare(unpack(o)));
  nextNo = Math.max(obj.nextNo || 1, ...archive.map(d => d.no + 1));
  const by = new Map(archive.map(d => [d.no, d]));
  cells.forEach((c, i) => { c.doodle = by.get(obj.wall?.[i]) || null; c.redraw = null; c.reserved = false; c.outgoing = null; });
  if (!obj.wall) archive.slice(-cells.length).forEach((d, i) => cells[i].doodle = d);
}
function initWall(k) {
  drafts = []; fading = []; heroes = []; ghosts = []; strokeOf.clear(); tl = null; newSince = 0; muralA = 1;
  redrawNext = 0.3; lastRedraw = -1; demoNext = 2.4; demoCycle = 0; cache.clear();
  if (!k.capture && k.input.mode !== 'demo') {
    try { const s = JSON.parse(localStorage.getItem(STORE) || 'null'); if (s && s.archive?.length) { loadWall(s); return; } } catch (e) { console.warn('[anidoodle] stored wall unreadable', e); }
    if (!k.params.sampleWall) { archive = []; nextNo = 1; cells.forEach(c => c.doodle = null); return; }
  }
  sampleWall(k, true);
}

// ---------------------------------------------------------------- drawing helpers
function drawDoodle(k, g, d, cx, cy, s, p) {
  g.save(); g.translate(cx - s / 2, cy - s / 2); g.scale(s, s);
  MEDIA[k.params.medium]?.draw(g, d, p, colors, s, { pencilGhost: k.params.pencilGhost, grid: k.params.pixelGrid });
  g.restore();
}
function still(k, d, s) {
  const key = `${d.no}|${k.params.medium}|${Math.round(s)}|${themeV}|${k.params.pencilGhost}|${k.params.pixelGrid}`;
  let c = cache.get(key);
  if (!c) {
    const pad = Math.ceil(s * 0.08); c = document.createElement('canvas'); c.width = c.height = Math.ceil(s) + pad * 2; c.pad = pad;
    const g = c.getContext('2d'); g.translate(pad, pad); g.scale(s, s);
    MEDIA[k.params.medium]?.draw(g, d, 1, colors, s, { pencilGhost: k.params.pencilGhost, grid: k.params.pixelGrid });
    cache.set(key, c); if (cache.size > 160) cache.delete(cache.keys().next().value);
  }
  return c;
}
function cropMarks(g, k, c, a) {
  const h = c.bs / 2, m = c.bs * 0.09, lw = Math.max(1, k.u / 1080 * 1.4);
  g.globalAlpha = a * 0.5; g.strokeStyle = k.theme.colors.muted; g.lineWidth = lw; g.beginPath();
  for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const x = c.bx + sx * h, y = c.by + sy * h; g.moveTo(x - sx * m, y); g.lineTo(x, y); g.lineTo(x, y - sy * m); }
  g.stroke(); g.globalAlpha = 1;
}
function label(g, k, text, x, y, a, px) {
  g.globalAlpha = a; g.font = k.theme.fontCSS(px, 500); g.fillStyle = k.theme.colors.muted; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.letterSpacing = '0.06em'; g.fillText(text, x, y); g.letterSpacing = '0em'; g.globalAlpha = 1;
}
const noText = (k, d) => `${k.theme.copy.numberPrefix} ${pad3(d.no)}`;

// ---------------------------------------------------------------- input → drafts
function feed(k, id, x, y, down, t) {
  let ps = strokeOf.get(id);
  if (down) {
    if (!ps) {
      const reach = k.u * 0.2;
      let dr = drafts.find(D => !D.done && x > D.x0 - reach && x < D.x1 + reach && y > D.y0 - reach && y < D.y1 + reach);
      if (!dr) { if (drafts.length >= 6) return; dr = { id: draftSeq++, strokes: [], t0: t, last: t, x0: x, y0: y, x1: x, y1: y, done: false, len: 0, demo: id.startsWith('ghost') }; drafts.push(dr); }
      const st = { pts: [[x, y, t - dr.t0]] }; dr.strokes.push(st); ps = { dr, st }; strokeOf.set(id, ps);
      voices.tick?.play(NOTES[clamp(Math.round((1 - y / k.H) * 8), 0, 8)], '16n', 0.18);
    } else {
      const P = ps.st.pts, q = P[P.length - 1], dd = Math.hypot(x - q[0], y - q[1]);
      if (dd > k.u / 1080 * 1.5) { P.push([x, y, t - ps.dr.t0]); ps.dr.len += dd; }
    }
    const dr = ps.dr; dr.last = t; dr.x0 = Math.min(dr.x0, x); dr.x1 = Math.max(dr.x1, x); dr.y0 = Math.min(dr.y0, y); dr.y1 = Math.max(dr.y1, y);
  } else if (ps) { strokeOf.delete(id); ps.dr.last = t; }
}
function readInput(k, t) {
  const seen = new Set();
  for (const p of k.input.points) {
    if (p.synthetic) continue;
    if (p.kind === 'wrist' || p.kind === 'hand') continue; // this piece draws with fingers, pens, mice and phones
    seen.add(p.id); feed(k, p.id, p.x, p.y, !!p.down, t);
  }
  // demo hands: feed every recorded point passed since the last step (a real pen reports ~120 Hz)
  for (const gh of ghosts) {
    const pt = ghostPen(gh, t); if (!pt) continue;
    const s = gh.strokes[pt.si], tt = t - gh.t0, t0 = tt - 1 / 60;
    for (const q of s) if (q[2] > t0 && q[2] < tt) feed(k, pt.id, q[0], q[1], true, t);
    seen.add(pt.id); feed(k, pt.id, pt.x, pt.y, true, t);
  }
  for (const id of [...strokeOf.keys()]) if (!seen.has(id)) feed(k, id, 0, 0, false, t);
}

// demo guests: a motif drawn by a "hand" at a believable pace
function spawnGhost(k, name, fx, fy, t0, dur) {
  const sc = motifScore(name, 900 + demoCycle * 17 + name.length), end = sc[sc.length - 1].pts.at(-1)[2], f = dur / end, size = k.u * 0.46;
  const cx = k.W * fx, cy = k.H * fy;
  ghosts.push({ id: 'ghost' + name + demoCycle, t0, end: dur, strokes: sc.map(s => s.pts.map(([x, y, tt]) => [cx + (x - 0.5) * size, cy + (y - 0.5) * size, tt * f])) });
}
function ghostPen(gh, t) {
  const tt = t - gh.t0; if (tt < 0) return null;
  for (let i = 0; i < gh.strokes.length; i++) {
    const s = gh.strokes[i]; if (tt < s[0][2] || tt > s[s.length - 1][2]) continue;
    let j = 1; while (j < s.length - 1 && s[j][2] < tt) j++;
    const a = s[j - 1], b = s[j], f = clamp((tt - a[2]) / Math.max(1e-4, b[2] - a[2]));
    return { id: gh.id + ':' + i, si: i, x: a[0] + (b[0] - a[0]) * f, y: a[1] + (b[1] - a[1]) * f };
  }
  return null;
}

// a finished draft becomes a numbered drawing and a hero replay
function finalize(k, dr, t) {
  dr.done = true; fading.push({ dr, t0: t });
  if (dr.len < k.u * 0.04) return; // a stray tap, not a drawing
  const bw = dr.x1 - dr.x0, bh = dr.y1 - dr.y0, s = Math.max(bw, bh, k.u * 0.05), cx = (dr.x0 + dr.x1) / 2, cy = (dr.y0 + dr.y1) / 2;
  const strokes = dr.strokes.map(st => ({ pts: st.pts.map(([x, y, tt]) => [0.5 + (x - cx) / s * 0.84, 0.5 + (y - cy) / s * 0.84, tt]) }));
  const d = makeDoodle(strokes, dr.demo ? 'demo' : 'guest');
  let S = clamp(s / 0.84, k.u * 0.4, L.gh * 0.98);
  const hx = clamp(cx, L.gx0 + S / 2, L.gx1 - S / 2), hy = clamp(cy, L.gy0 + S / 2 - L.labelH * 0.3, L.gy1 - S / 2 - L.labelH);
  const land = (k.capture || k.input.mode === 'demo' || !dr.demo);
  let cell = null;
  if (land) {
    const free = cells.filter(c => !c.doodle && !c.reserved);
    if (free.length) cell = free.reduce((a, c) => Math.hypot(c.x - hx, c.y - hy) < Math.hypot(a.x - hx, a.y - hy) ? c : a);
    else cell = cells.filter(c => !c.reserved && c.doodle).sort((a, b) => a.doodle.no - b.doodle.no)[0] || null;
    if (cell) cell.reserved = true;
  }
  heroes.push({ d, x: hx, y: hy, s: S, t0: t + 0.25, dur: 3.9 / k.params.replaySpeed, cell, last: -1, washed: false });
}

// ---------------------------------------------------------------- piece
createPiece({
  id: 'anidoodle',
  title: 'The Making Of — drawing wall',
  output: '1080p',
  renderer: '2d',
  theme: 'phe-light',
  inputs: ['pointer'],          // phones: Input → "Phone controllers" in the panel (relay), see README
  copy: {
    title: 'The Making Of',
    cta: 'Draw something. The wall draws it back.',
    count: '{n} drawings',
    payoff: '{n} hands. One wall.',
    numberPrefix: 'No.',
    event: 'PurpleHat Events',
    reelTop: 'Drawn live',
  },
  states: { idle: 25, payoffHold: 0.4, payoffDur: 7.4, cooldown: 4, resetDur: 1.5, fade: 0.8 },
  capture: { dur: 20, poster: 19.2 },
  demo: { script: [[0, 0]] },
  params: {
    medium: { label: 'Medium (the hand)', value: 'ink-wash', options: Object.entries(MEDIA).map(([value, m]) => ({ value, label: m.label })) },
    replaySpeed: { label: 'Replay speed', value: 1, min: 0.5, max: 2, step: 0.05 },
    finishAfter: { label: 'Finish after pen up (s)', value: 1.2, min: 0.5, max: 4, step: 0.1 },
    payoffEvery: { label: 'Wall replay every N drawings', value: 8, min: 2, max: 40, step: 1 },
    attractEvery: { label: 'Idle redraw every (s)', value: 3.2, min: 1.5, max: 12, step: 0.1 },
    dim: { label: 'Mural dim while drawing', value: 0.16, min: 0.05, max: 0.6, step: 0.01 },
    pencilGhost: { label: 'Keep pencil construction', value: true },
    pixelGrid: { label: 'Pixel grid cells', value: 30, min: 16, max: 48, step: 2 },
    numbers: { label: 'Plate numbers', value: true },
    sampleWall: { label: 'Start from sample wall', value: true },
  },
  presence: (k) => drafts.length > 0 || heroes.length > 0 || strokeOf.size > 0,
  payoff: (k) => newSince >= (k.input.mode === 'demo' || k.capture ? 2 : k.params.payoffEvery) && !heroes.length && !drafts.length && !strokeOf.size,

  setup(k) {
    colors = mediaColors(k.theme);
    const c = k.theme.copy;
    k.titleUI = k.ui.title(c.title, { align: 'left', size: 0.042, visible: true });
    k.countUI = k.ui.text('', { align: 'right', size: 0.024, color: 'muted', visible: true });
    k.mediumUI = k.ui.caption(MEDIA[k.params.medium].label, { align: 'left', size: 0.0165, visible: true });
    k.cta = k.ui.prompt(c.cta, { size: 0.022 });
    k.endUI = k.ui.title('', { size: 0.036 });
    for (const it of [k.titleUI, k.countUI, k.mediumUI, k.endUI]) it.el.style.whiteSpace = 'nowrap';
    k.mark = k.ui.logo({ width: 0.065, align: 'right', valign: 'bottom', visible: true });
    layout(k); placeUI(k); initWall(k);
    k.theme.onChange(() => { colors = mediaColors(k.theme); themeV++; cache.clear(); k.titleUI.set(k.theme.copy.title); k.cta.set(k.theme.copy.cta); });
    k.panel.on('medium', (v) => { cache.clear(); k.mediumUI.set(MEDIA[v].label); });
    voices.tick = k.audio.voice('pluck', null, { reverb: 0.25, volume: -14 });
    voices.pluck = k.audio.voice('pluck', null, { reverb: 0.4, volume: -6 });
    voices.bell = k.audio.voice('bell', null, { reverb: 0.55, volume: -10 });
    voices.pad = k.audio.voice('pad', null, { reverb: 0.6, volume: -18 });
    // operator tools
    const A = 'Archive';
    k.panel.add('reelNo', { section: A, label: 'Reel: drawing No. (0 = latest)', value: 0, min: 0, max: 9999, step: 1 });
    k.panel.button('reel', '', 'Export reel (9:16, making-of)', async () => {
      const no = k.panel.get('reelNo'), d = no ? archive.find(x => x.no === no) : [...archive].reverse().find(x => x.from === 'guest') || archive.at(-1);
      if (!d) return console.warn('[anidoodle] no drawing to export');
      await exportReel(d, { theme: k.theme, colors, medium: k.params.medium, mopts: { pencilGhost: k.params.pencilGhost, grid: k.params.pixelGrid }, copy: k.theme.copy, replay: 4.6 / k.params.replaySpeed });
    }, A);
    k.panel.button('png', '', 'Save wall as PNG', () => k.canvas.toBlob(b => download(b, `wall-${pad3(nextNo - 1)}.png`)), A);
    k.panel.button('json', '', 'Export archive JSON', () => downloadJSON({ v: 1, nextNo, wall: cells.map(c => c.doodle?.no ?? null), archive: archive.map(pack) }, `drawing-archive-${pad3(nextNo - 1)}.json`), A);
    k.panel.button('import', '', 'Import archive JSON…', () => {
      const f = Object.assign(document.createElement('input'), { type: 'file', accept: '.json,application/json' });
      f.onchange = async () => { try { loadWall(JSON.parse(await f.files[0].text())); cache.clear(); saveWall(k); } catch (e) { console.warn('[anidoodle] bad archive JSON', e); } };
      f.click();
    }, A);
    k.panel.button('clear', '', 'Clear the wall (archive kept)', () => { cells.forEach(c => { c.doodle = null; c.redraw = null; }); saveWall(k); }, A);
    k.panel.button('sample', '', 'Load sample wall', () => { sampleWall(k, false); cache.clear(); }, A);
    k.panel.hint(A, 'Every drawing is kept in this browser (latest 400) with its stroke timing. Export reels for guests and socials; export the archive JSON after each session.');
  },

  resize(w, h, k) { layout(k); placeUI(k); cache.clear(); },
  reset(k) { layout(k); initWall(k); },

  onState(s, prev, k) {
    if (s === 'payoff') {
      newSince = 0;
      const order = cells.filter(c => c.doodle).sort((a, b) => a.doodle.no - b.doodle.no);
      cells.forEach(c => c.redraw = null);
      const PD = k.states.cfg.payoffDur, span = Math.max(1, PD - 0.8 - 1.5 - 1.6);
      tl = { order, starts: order.map((c, i) => 0.8 + span * Math.pow(i / Math.max(1, order.length - 1), 0.72)), dur: 1.5, played: 0, end: 0.8 + span + 1.5 };
    } else if (prev === 'payoff') { tl = null; demoNext = k.t + 3.5; }
  },

  update(dt, t, k) {
    const { states, params, u } = k;
    // demo guests
    if (k.input.source === 'demo' && t >= demoNext && !ghosts.length && !drafts.length && !heroes.length && !tl) {
      const a = GUEST[(demoCycle * 2) % GUEST.length], b = GUEST[(demoCycle * 2 + 1) % GUEST.length];
      const [A, B] = spots(k); spawnGhost(k, a, A[0], A[1], t, 2.8); spawnGhost(k, b, B[0], B[1], t + 0.5, 2.8);
      demoCycle++; demoNext = Infinity;
    }
    ghosts = ghosts.filter(g => t - g.t0 < g.end + 0.1);
    readInput(k, t);
    for (const dr of drafts) if (!dr.done && ![...strokeOf.values()].some(ps => ps.dr === dr) && t - dr.last > params.finishAfter) finalize(k, dr, t);
    drafts = drafts.filter(d => !d.done);
    fading = fading.filter(f => t - f.t0 < 0.5);

    // heroes: replay → hold → fly into the mural → land
    for (const h of heroes) {
      const e = t - h.t0, p = clamp(e / h.dur);
      // sound: a note as each nib stroke starts, a soft pad as the washes bloom
      const pi = clamp((p - 0.44) / 0.56); let si = -1; h.d.S.forEach((s, i) => { if (pi > s.a) si = i; });
      if (si > h.last) { const s = h.d.S[si]; voices.pluck?.play(NOTES[clamp(Math.round((1 - s.Y[0]) * 10), 0, 10)], '8n', 0.32); h.last = si; }
      if (!h.washed && p > 0.2 && params.medium === 'ink-wash') { h.washed = true; voices.pad?.play(['D3', 'A3', 'F#4'], 2.2, 0.25); }
      h.fly = clamp((e - h.dur - 0.55) / 0.85);
      if (e > h.dur + 0.55 + 0.85) {
        h.done = true;
        if (h.cell) { h.cell.outgoing = null; h.cell.doodle = h.d; h.cell.reserved = false; h.cell.landT = t; newSince++; voices.bell?.play(NOTES[5 + (h.d.no % 5)], '2n', 0.35); saveWall(k); }
      }
      if (!h.done && h.cell && h.fly > 0 && h.cell.doodle && h.cell.doodle !== h.d && !h.cell.outgoing) { h.cell.outgoing = h.cell.doodle; h.cell.outT = t; h.cell.doodle = null; }
    }
    heroes = heroes.filter(h => !h.done);

    // attract: a plate redraws itself now and then, so the wall is always being made
    if (states.state === 'attract' && !tl && t >= redrawNext) {
      const pool = cells.map((c, i) => i).filter(i => cells[i].doodle && !cells[i].redraw && i !== lastRedraw);
      if (pool.length) { const i = pool[Math.floor(k.rng() * pool.length)]; cells[i].redraw = { t0: t, dur: 2.6 / params.replaySpeed }; lastRedraw = i; }
      redrawNext = t + params.attractEvery;
    }
    for (const c of cells) if (c.redraw && t - c.redraw.t0 > c.redraw.dur + 0.2) c.redraw = null;

    // payoff: the wall replays itself
    if (tl && states.state === 'payoff') {
      const e = states.time;
      while (tl.played < tl.order.length && e >= tl.starts[tl.played]) { voices.tick?.play(NOTES[tl.played % NOTES.length], '16n', 0.3); tl.played++; }
      if (!tl.chord && e > tl.end) { tl.chord = true; ['D5', 'F#5', 'A5', 'D6'].forEach((n, i) => voices.bell?.play(n, '1n', 0.3, k.audio.Tone ? k.audio.Tone.now() + i * 0.09 : undefined)); voices.pad?.play(['D3', 'A3', 'D4', 'F#4'], 3.5, 0.3); }
    }

    // mural dims while someone is drawing or a drawing is being replayed
    const busy = drafts.length > 0 || heroes.some(h => h.fly < 0.5) || strokeOf.size > 0;
    muralA += ((busy ? params.dim : 1) - muralA) * Math.min(1, dt * (busy ? 5 : 2.2));

    // type
    const c = k.theme.copy, filled = cells.filter(x => x.doodle).length, total = Math.max(0, nextNo - 1 - heroes.length);
    const n = tl && states.state === 'payoff' ? tl.played : total;
    k.countUI.set(c.count.replace('{n}', pad3(n)));
    const showEnd = tl && states.state === 'payoff' && states.time > tl.end - 0.2 && states.time < states.cfg.payoffDur - 0.5;
    k.endUI.set(c.payoff.replace('{n}', String(filled))); k.endUI.show(!!showEnd);
    k.cta.show(!busy && !heroes.length && states.state !== 'payoff');
    k.mediumUI.show(states.state !== 'payoff');
    k.mark.show(k.theme.logo.kind !== 'none');
  },

  draw(k, t) {
    const g = k.ctx, { W, H, u, states, params, theme } = k, su = u / 1080;
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    g.fillStyle = theme.colors.bg; g.fillRect(0, 0, W, H);
    const pay = tl && states.state === 'payoff', e = pay ? states.time : 0;
    const wipeX = pay ? lerp(L.gx0 - u * 0.05, L.gx1 + u * 0.05, ease.inOutCubic(clamp(e / 0.75))) : -1;
    const lpx = Math.max(11, u * 0.0155);
    // the mural
    // plates under a replay step back completely, so the drawing sits on clean paper
    const sheets = heroes.filter(h => t >= h.t0 - 0.3).map(h => { const bb = h.d.bb, m = 0.04, f = ease.inOutCubic(h.fly || 0), k2 = clamp((t - h.t0 + 0.3) / 0.4) * (1 - f);
      return { x0: h.x + (bb[0] - 0.5 - m) * h.s, x1: h.x + (bb[2] - 0.5 + m) * h.s, y0: h.y + (bb[1] - 0.5 - m) * h.s, y1: h.y + (bb[3] - 0.5 + m) * h.s + u * 0.05, k: k2 }; });
    for (const dr of drafts) { const m = u * 0.03; sheets.push({ x0: dr.x0 - m, x1: dr.x1 + m, y0: dr.y0 - m, y1: dr.y1 + m, k: clamp((t - dr.t0) / 0.4) }); }
    for (const f of fading) { const dr = f.dr, m = u * 0.03; sheets.push({ x0: dr.x0 - m, x1: dr.x1 + m, y0: dr.y0 - m, y1: dr.y1 + m, k: 1 }); }
    for (const c of cells) {
      let a = muralA, p = 1, d = c.doodle;
      for (const sh of sheets) { const h2 = c.bs / 2; if (c.bx + h2 > sh.x0 && c.bx - h2 < sh.x1 && c.by + h2 + L.labelH > sh.y0 && c.by - h2 < sh.y1) a *= 1 - sh.k; }
      if (a < 0.005) continue;
      if (pay && d) {
        const i = tl.order.indexOf(c), st = tl.starts[i];
        if (c.x < wipeX && e < st) { d = null; }
        else if (e >= st) p = clamp((e - st) / tl.dur);
        if (e >= st) a = 1;
      }
      if (c.redraw && d) p = clamp((t - c.redraw.t0) / c.redraw.dur);
      if (c.outgoing) { g.globalAlpha = a * (1 - clamp((t - c.outT) / 0.5)); const s = still(k, c.outgoing, c.bs); g.drawImage(s, c.bx - c.bs / 2 - s.pad, c.by - c.bs / 2 - s.pad); g.globalAlpha = 1; }
      if (!d) { if (!pay) cropMarks(g, k, c, a * (c.reserved ? 0.5 : 1)); continue; }
      if (p >= 1) { const s = still(k, d, c.bs); g.globalAlpha = a; g.drawImage(s, c.bx - c.bs / 2 - s.pad, c.by - c.bs / 2 - s.pad); g.globalAlpha = 1; }
      else { g.globalAlpha = a; drawDoodle(k, g, d, c.bx, c.by, c.bs, p); g.globalAlpha = 1; }
      if (params.numbers) label(g, k, noText(k, d), c.bx, c.by + c.bs / 2 + L.labelH * 0.75, a * (pay ? clamp(p * 3) : 1) * 0.9, lpx);
    }
    // the payoff's wipe: a thin ruled line sweeping the sheet clean
    if (pay && e < 0.8) { g.fillStyle = theme.colors.ink; g.globalAlpha = 0.6 * (1 - clamp((e - 0.6) / 0.2)); g.fillRect(wipeX, L.gy0 - u * 0.02, Math.max(1.5, 2 * su), L.gh + u * 0.04); g.globalAlpha = 1; }
    // live drafts: the guest's own line, immediately
    const lw = Math.max(1.5, 3 * su);
    g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = theme.colors.ink; g.lineWidth = lw;
    const drawDraft = (dr, a) => {
      g.globalAlpha = a; g.beginPath();
      for (const st of dr.strokes) { const P = st.pts; g.moveTo(P[0][0], P[0][1]); if (P.length === 1) g.lineTo(P[0][0] + 0.1, P[0][1]); for (let i = 1; i < P.length; i++) g.lineTo(P[i][0], P[i][1]); }
      g.stroke(); g.globalAlpha = 1;
    };
    for (const dr of drafts) drawDraft(dr, 0.92);
    for (const f of fading) drawDraft(f.dr, 0.92 * (1 - clamp((t - f.t0) / 0.4)));
    g.fillStyle = theme.colors.ink;
    for (const { dr, st } of strokeOf.values()) { const q = st.pts[st.pts.length - 1]; g.beginPath(); g.arc(q[0], q[1], 5.5 * su, 0, 7); g.fill(); }
    // heroes: the drawing, made again, in the medium's order
    for (const h of heroes) {
      const e2 = t - h.t0; if (e2 < 0) continue;
      const p = clamp(e2 / h.dur), f = ease.inOutCubic(h.fly || 0);
      let x = h.x, y = h.y, s = h.s, a = 1;
      if (h.cell) { x = lerp(h.x, h.cell.bx, f); y = lerp(h.y, h.cell.by, f); s = lerp(h.s, h.cell.bs, f); }
      else a = 1 - f;
      const bb = h.d.bb;
      g.globalAlpha = a;
      drawDoodle(k, g, h.d, x, y, s, p);
      g.globalAlpha = 1;
      label(g, k, noText(k, h.d), x, lerp(y + (bb[3] - 0.5) * s + u * 0.035, y + s / 2 + L.labelH * 0.75, f), clamp(e2 / 0.6) * (h.cell ? 1 : 1 - f), lerp(Math.max(13, u * 0.02), lpx, f));
    }
  },
});
