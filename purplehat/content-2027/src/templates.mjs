// Slide templates. Each returns { bg, html }. Units are px of the base canvas (1080 wide; LinkedIn portrait renders the
// same canvas at 1.111×; story 1080×1920; landscape 1200×627).
import { C, rt, header, footer, swipe, pat, art, photo, logo, logoH, svgBox, ART, escH, icon, SITE } from './kit.mjs';
import { capsule } from '../../brand/guidelines/src/capsule.mjs';

const GROUND = { warm: C.warm, white: '#FFFFFF', blue: C.blue };
const fg = g => (g === 'blue' ? '#FFFFFF' : C.violet);
const div = (x, y, w, cls, html, style = '') => `<div class="a ${cls}" style="left:${x}px;top:${y}px;${w ? `width:${w}px;` : ''}${style}">${html}</div>`;
const divB = (x, b, w, cls, html, style = '') => `<div class="a ${cls}" style="left:${x}px;bottom:${b}px;${w ? `width:${w}px;` : ''}${style}">${html}</div>`;
const chrome = (S, p, ctx, o = {}) => header(S, { left: p.series ?? ctx.series, n: ctx.n, i: ctx.i, color: o.col, dot: o.dot, right: p.right ?? ctx.right }) + (o.noFoot ? '' : footer(S, { color: o.col, dot: o.dot, right: o.footRight }));

export const T = {
  // ---------------------------------------------------------------- portrait 1080×1350
  cover(p, S, ctx) {
    const g = p.ground || 'warm', col = fg(g), M = S.M; let h = '';
    if (p.photo) {
      const ph = p.photo, y = 150, hh = ph.h ?? 600, ww = S.w - 2 * M;
      h += photo(ph.n, M, y, ww, hh, { shape: ph.shape || 'capsule', pos: ph.pos, zoom: ph.zoom, r: ph.r });
      h += div(M, y + hh + 70, 0, 'lbl', escH(p.kicker || ''), `color:${g === 'blue' ? '#fff' : C.blue}`);
      h += div(M, y + hh + 112, S.w - 2 * M, p.tsize || 'd2', rt(p.title), `color:${col}`);
    } else if (p.art) {
      const a = p.art, ay = a.y ?? 140, ah = a.h ?? 640;
      h += a.pattern ? pat(a.pattern, a.x ?? 0, ay, a.w ?? S.w, ah, a.vb) : art(a.name, a.x ?? 0, ay, a.w ?? S.w, ah, a.o || {});
      if (a.rule !== false) h += div(M, ay + ah + 20, S.w - 2 * M, 'rule', '', g === 'blue' ? 'background:rgba(255,255,255,.35)' : '');
      h += div(M, ay + ah + 74, 0, 'lbl', escH(p.kicker || ''), `color:${g === 'blue' ? '#fff' : C.blue}`);
      h += div(M, ay + ah + 116, S.w - 2 * M, p.tsize || 'd2', rt(p.title), `color:${col}`);
    } else {
      h += div(M, 200, 0, 'lbl', escH(p.kicker || ''), `color:${g === 'blue' ? '#fff' : C.blue}`);
      h += div(M - 6, 250, S.w - 2 * M + 10, p.tsize || 'xl', rt(p.title), `color:${col}`);
    }
    if (p.sub) h += divB(M, 170, 640, 'b2', rt(p.sub, { stop: false }), `color:${g === 'blue' ? '#fff' : C.ink}`);
    h += chrome(S, p, ctx, { col, dot: g === 'blue' ? C.warm : C.blue, footRight: '' });
    if (ctx.n > 1) h += swipe(S.w - S.M - 176, S.h - 72 - 50, { color: col });
    return { bg: GROUND[g], html: h, cls: g === 'blue' ? 'on-blue' : '' };
  },

  /** Headline + body. Optional big index number, optional art panel at the bottom. */
  text(p, S, ctx) {
    const g = p.ground || 'warm', col = fg(g), M = S.M; let h = '';
    let y = 200;
    if (p.num) { h += div(M - 8, y - 30, 0, 'xl', escH(p.num), `color:${g === 'blue' ? '#fff' : C.blue};font-size:200px`); y += 200; }
    if (p.kicker) { h += div(M, y, 0, 'lbl', escH(p.kicker), `color:${g === 'blue' ? '#fff' : C.blue}`); y += 54; }
    h += `<div class="a" style="left:${M}px;top:${y}px;width:${S.w - 2 * M}px"><div class="${p.tsize || 'd3'}" style="color:${col}">${rt(p.title)}</div>${p.body ? `<div class="b1" style="margin-top:${p.gap ?? 52}px;max-width:${p.bw ?? 820}px;color:${g === 'blue' ? '#fff' : C.ink}">${rt(p.body, { stop: false })}</div>` : ''}</div>`;
    if (p.art) { const a = p.art; h += a.pattern ? pat(a.pattern, a.x ?? 0, a.y, a.w ?? S.w, a.h, a.vb) : art(a.name, a.x ?? 0, a.y, a.w ?? S.w, a.h, a.o || {}); }
    if (p.note) h += div(M, S.h - 230, S.w - 2 * M, 'b3', rt(p.note, { stop: false }), `color:${g === 'blue' ? 'rgba(255,255,255,.8)' : C.g500};border-top:2px solid ${g === 'blue' ? 'rgba(255,255,255,.35)' : C.sand};padding-top:22px`);
    h += chrome(S, p, ctx, { col, dot: g === 'blue' ? C.warm : C.blue });
    return { bg: GROUND[g], html: h, cls: g === 'blue' ? 'on-blue' : '' };
  },

  /** Numbered list: items [[title, body]]. */
  list(p, S, ctx) {
    const g = p.ground || 'warm', col = fg(g), M = S.M; let h = '';
    h += div(M, 180, S.w - 2 * M, p.tsize || 'd4', rt(p.title), `color:${col}`);
    const n = p.items.length, top = p.top ?? 420, bottom = S.h - 190, step = (bottom - top) / n;
    p.items.forEach(([t, b], k) => {
      const y = top + k * step;
      h += div(M, y, S.w - 2 * M, 'rule', '', g === 'blue' ? 'background:rgba(255,255,255,.35)' : '');
      h += div(M, y + 30, 0, 'lbl', String(k + 1).padStart(2, '0'), `color:${g === 'blue' ? '#fff' : C.blue};font-size:24px`);
      h += div(M + 120, y + 22, S.w - 2 * M - 120, 'd4', rt(t, { stop: false }), `color:${col};font-size:${p.isize || 42}px;letter-spacing:-.02em;line-height:1.1`);
      if (b) h += div(M + 120, y + 22 + (p.isize || 42) * 1.1 * (p.ilines || 1) + 14, S.w - 2 * M - 120, 'b2', rt(b, { stop: false }), `color:${g === 'blue' ? 'rgba(255,255,255,.88)' : C.g700};font-size:${p.bsize || 28}px`);
    });
    h += chrome(S, p, ctx, { col, dot: g === 'blue' ? C.warm : C.blue });
    return { bg: GROUND[g], html: h, cls: g === 'blue' ? 'on-blue' : '' };
  },

  /** Lexicon entry: the word, its class, a definition and "in practice". */
  lexicon(p, S, ctx) {
    const M = S.M; let h = '';
    h += div(M, 170, 0, 'lbl', escH(p.no ? `Lexicon · ${p.no}` : 'Lexicon'), `color:${C.blue}`);
    h += div(M - 6, 236, S.w - 2 * M, p.wsize || 'xl', rt(p.word, { stop: false }), `color:${C.violet}`);
    const y2 = p.y2 ?? 470;
    h += div(M, y2, S.w - 2 * M, 'b2', `<span style="font-style:italic;color:${C.g500}">${escH(p.cls || 'noun')}</span>${p.say ? `<span style="color:${C.g400}">&nbsp;&nbsp;·&nbsp;&nbsp;${escH(p.say)}</span>` : ''}`);
    h += div(M, y2 + 80, S.w - 2 * M - 40, 'd4', rt(p.def), `color:${C.violet};font-size:52px;line-height:1.12`);
    if (p.use) {
      h += div(M, S.h - (p.useH ?? 420), S.w - 2 * M, 'rule', '');
      h += div(M, S.h - (p.useH ?? 420) + 40, 0, 'lbl', 'In practice', `color:${C.blue}`);
      h += div(M, S.h - (p.useH ?? 420) + 90, S.w - 2 * M, 'b2', rt(p.use, { stop: false }), `color:${C.ink}`);
    }
    h += svgBox(S.w - M - 120, 168, 120, 30, capsule(1.5, 1.5, 117, 27, { line: C.violet, sw: 2.4, state: p.state ?? 1, person: C.blue }));
    h += chrome(S, p, ctx, {});
    return { bg: p.ground === 'white' ? '#fff' : C.warm, html: h };
  },

  /** Cue sheet: rows [[when, what, note?]], one row can be live (live: index). */
  cue(p, S, ctx) {
    const M = S.M; let h = '';
    h += div(M, 170, S.w - 2 * M, p.tsize || 'd4', rt(p.title), `color:${C.violet}`);
    const top = p.top ?? 400, rows = p.rows, rh = p.rh ?? Math.min(118, (S.h - 200 - top) / rows.length);
    h += div(M, top - 52, 0, 'lbl', 'When', `color:${C.g500};font-size:19px`) + div(M + 230, top - 52, 0, 'lbl', 'Cue', `color:${C.g500};font-size:19px`);
    rows.forEach(([when, what, note], k) => {
      const y = top + k * rh, live = p.live === k;
      h += div(M, y, S.w - 2 * M, 'rule', '', live ? `background:${C.blue};height:3px` : '');
      h += div(M, y + 26, 220, 'd4', escH(when), `font-size:36px;letter-spacing:-.01em;color:${live ? C.blue : C.violet}`);
      h += div(M + 230, y + 26, S.w - 2 * M - 300, 'd4', rt(what, { stop: false }), `font-size:36px;letter-spacing:-.018em;line-height:1.12;color:${C.violet}`);
      if (note) h += div(M + 230, y + 72, S.w - 2 * M - 300, 'b3', rt(note, { stop: false }), `color:${C.g500};font-size:24px`);
      h += svgBox(S.w - M - 22, y + 36, 22, 22, live ? `<circle cx="11" cy="11" r="11" fill="${C.blue}"/>` : `<circle cx="11" cy="11" r="9.5" fill="none" stroke="${C.v200}" stroke-width="2.4"/>`);
    });
    h += chrome(S, p, ctx, {});
    return { bg: C.warm, html: h };
  },

  /** Photo slide: large photo + caption block. */
  photo(p, S, ctx) {
    const M = S.M, ph = p.photo; let h = '';
    const y = 150, hh = ph.h ?? 820;
    h += photo(ph.n, ph.full ? 0 : M, y, ph.full ? S.w : S.w - 2 * M, hh, { shape: ph.shape || 'rect', r: ph.r ?? 28, pos: ph.pos, zoom: ph.zoom });
    h += div(M, y + hh + 44, 0, 'lbl', escH(p.kicker || ''), `color:${C.blue}`);
    h += div(M, y + hh + 86, S.w - 2 * M, p.tsize || 'd4', rt(p.title), `color:${C.violet};${p.tsize ? '' : 'font-size:48px'}`);
    h += chrome(S, p, ctx, {});
    return { bg: p.ground === 'white' ? '#fff' : C.warm, html: h };
  },

  /** Flow: steps become capsules; the person travels further right at each step. */
  flow(p, S, ctx) {
    const M = S.M; let h = '';
    h += div(M, 170, S.w - 2 * M, p.tsize || 'd4', rt(p.title), `color:${C.violet}`);
    const steps = p.steps, top = p.top ?? 400, gap = p.gap ?? (S.h - 220 - top) / steps.length, ch = 96, cw = 330;
    steps.forEach(([t, b], k) => {
      const y = top + k * gap, tt = steps.length === 1 ? 1 : k / (steps.length - 1);
      h += svgBox(M, y, cw, ch, capsule(2, 2, cw - 4, ch - 4, { line: C.violet, sw: 3, state: tt, person: k === steps.length - 1 ? C.blue : (tt > 0 ? C.blue : 'none'), fill: k === steps.length - 1 ? C.violet : 'none' }));
      if (k < steps.length - 1) h += svgBox(M + ch / 2 - 1.5, y + ch + 6, 3, gap - ch - 12, `<line x1="1.5" y1="0" x2="1.5" y2="${gap - ch - 12}" stroke="${C.v200}" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>`);
      h += div(M + cw + 44, y + 8, S.w - 2 * M - cw - 44, 'd4', rt(t, { stop: false }), `font-size:38px;letter-spacing:-.02em;line-height:1.1;color:${C.violet}`);
      if (b) h += div(M + cw + 44, y + 56, S.w - 2 * M - cw - 44, 'b3', rt(b, { stop: false }), `color:${C.g700};font-size:25px`);
    });
    h += chrome(S, p, ctx, {});
    return { bg: C.warm, html: h };
  },

  /** Big statement. ground blue → white type. Art optional behind/above. */
  statement(p, S, ctx) {
    const g = p.ground || 'blue', col = fg(g), M = S.M; let h = '';
    if (p.art) { const a = p.art; h += a.pattern ? pat(a.pattern, a.x ?? 0, a.y ?? 0, a.w ?? S.w, a.h ?? S.h, a.vb) : art(a.name, a.x ?? 0, a.y ?? 0, a.w ?? S.w, a.h ?? S.h, a.o || {}); }
    if (p.kicker) h += div(M, p.ky ?? (p.y ?? 330) - 64, 0, 'lbl', escH(p.kicker), `color:${g === 'blue' ? '#fff' : C.blue}`);
    h += div(M - 4, p.y ?? 330, S.w - 2 * M, p.tsize || 'd1', rt(p.title), `color:${col}`);
    if (p.body) h += div(M, p.by ?? 900, p.bw ?? 760, 'b1', rt(p.body, { stop: false }), `color:${g === 'blue' ? '#fff' : C.ink}`);
    h += chrome(S, p, ctx, { col, dot: g === 'blue' ? C.warm : C.blue });
    return { bg: GROUND[g], html: h, cls: g === 'blue' ? 'on-blue' : '' };
  },

  /** Closing slide: CTA + mark. */
  end(p, S, ctx) {
    const g = p.ground || 'white', M = S.M; let h = '';
    h += logo(M, 190, S.w - 2 * M);
    h += div(M, 640, S.w - 2 * M, p.tsize || 'd3', rt(p.title || 'Planning something for 2027? Let’s talk.'), `color:${C.violet}`);
    if (p.body) h += div(M, p.by ?? 860, 820, 'b2', rt(p.body, { stop: false }), `color:${C.ink}`);
    const by = S.h - 290, bw = S.w - 2 * M;
    h += svgBox(M, by, bw, 120, `<rect width="${bw}" height="120" rx="60" fill="${C.blue}"/><circle cx="${bw - 60}" cy="60" r="44" fill="${C.violet}"/><path d="M${bw - 78} 60h36m-13-13 13 13-13 13" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`);
    h += div(M + 56, by + 36, 0, 'd4', escH(p.cta || 'Talk to us'), 'color:#fff;font-size:42px;letter-spacing:-.015em');
    h += div(M, S.h - 120, S.w - 2 * M, 'b3', escH(p.foot || `${SITE}  ·  Events for a more connected tomorrow.`), `color:${C.g500}`);
    h += header(S, { left: p.series ?? ctx.series, n: ctx.n, i: ctx.i });
    return { bg: GROUND[g], html: h };
  },

  /** CTO note: text-led, Akash's byline. */
  quote(p, S, ctx) {
    const g = p.ground || 'white', M = S.M; let h = '';
    h += svgBox(M, 190, 150, 64, capsule(2, 2, 146, 60, { line: C.violet, sw: 3, state: 1, person: C.blue }));
    h += div(M, 300, S.w - 2 * M, p.tsize || 'd3', rt(p.title), `color:${C.violet}`);
    if (p.body) h += div(M, p.by ?? 820, 860, 'b1', rt(p.body, { stop: false }), `color:${C.ink};line-height:1.45`);
    h += div(M, S.h - 250, S.w - 2 * M, 'rule', '');
    h += div(M, S.h - 210, 0, 'd4', 'Akash Medishetty', `font-size:36px;letter-spacing:-.015em;color:${C.violet}`);
    h += div(M, S.h - 158, 0, 'b3', 'Chief Technology Officer, PurpleHat Events', `color:${C.g500}`);
    h += logo(S.w - M - 150, S.h - 210, 150);
    h += header(S, { left: p.series ?? 'CTO notes', n: ctx.n, i: ctx.i, right: p.right });
    return { bg: GROUND[g], html: h };
  },

  /** Two columns: left vs right. */
  split(p, S, ctx) {
    const M = S.M; let h = '';
    h += div(M, 170, S.w - 2 * M, p.tsize || 'd4', rt(p.title), `color:${C.violet}`);
    const top = p.top ?? 430, cw = (S.w - 2 * M - 40) / 2;
    [[p.a, p.aRows, false], [p.b, p.bRows, true]].forEach(([head, rows, on], k) => {
      const x = M + k * (cw + 40);
      h += svgBox(x, top, cw, 76, capsule(2, 2, cw - 4, 72, { line: C.violet, sw: 3, state: on ? 1 : 0, person: on ? C.blue : 'none', fill: on ? C.violet : 'none' }));
      h += div(x + (on ? 40 : 100), top + 18, cw - 140, 'd4', escH(head), `font-size:32px;color:${on ? '#fff' : C.violet};letter-spacing:-.01em`);
      rows.forEach((r, j) => { h += div(x, top + 130 + j * 128, cw, 'b2', rt(r, { stop: false }), `color:${on ? C.violet : C.g500};font-size:30px;border-top:2px solid ${C.sand};padding-top:18px;line-height:1.28`); });
    });
    h += chrome(S, p, ctx, {});
    return { bg: C.warm, html: h };
  },

  /** Free composition: art fills, headline placed. Used for greetings. */
  art(p, S, ctx) {
    const g = p.ground || 'warm', col = fg(g), M = S.M; let h = '';
    const a = p.art; h += a.pattern ? pat(a.pattern, a.x ?? 0, a.y ?? 0, a.w ?? S.w, a.h ?? S.h, a.vb) : art(a.name, a.x ?? 0, a.y ?? 0, a.w ?? S.w, a.h ?? S.h, a.o || {});
    if (p.kicker) h += div(M, (p.y ?? 900) - 60, 0, 'lbl', escH(p.kicker), `color:${g === 'blue' ? '#fff' : C.blue}`);
    h += div(M - 4, p.y ?? 900, S.w - 2 * M, p.tsize || 'd2', rt(p.title), `color:${col}`);
    if (p.body) h += div(M, p.by ?? (p.y ?? 900) + 220, p.bw ?? 800, 'b2', rt(p.body, { stop: false }), `color:${g === 'blue' ? '#fff' : C.ink}`);
    h += chrome(S, p, ctx, { col, dot: g === 'blue' ? C.warm : C.blue, noFoot: p.noFoot });
    return { bg: GROUND[g], html: h, cls: g === 'blue' ? 'on-blue' : '' };
  },

  /** Services index: icon rows (brand icons). items [[icon, name, line]]. */
  services(p, S, ctx) {
    const M = S.M; let h = '';
    h += div(M, 170, S.w - 2 * M, p.tsize || 'd4', rt(p.title), `color:${C.violet}`);
    const top = p.top ?? 420, step = (S.h - 200 - top) / p.items.length;
    p.items.forEach(([ic, name, line], k) => {
      const y = top + k * step, hi = p.hi === k;
      h += div(M, y, S.w - 2 * M, 'rule', '', hi ? `background:${C.blue};height:3px` : '');
      h += `<div class="a" style="left:${M}px;top:${y + 26}px">${icon(ic, { size: 52, color: C.violet, dot: C.blue, sw: 1.6 })}</div>`;
      h += div(M + 90, y + 26, 0, 'd4', escH(name), `font-size:38px;letter-spacing:-.018em;color:${C.violet}`);
      if (line) h += div(M + 90, y + 74, S.w - 2 * M - 90, 'b3', rt(line, { stop: false }), `color:${C.g500};font-size:24px`);
    });
    h += chrome(S, p, ctx, {});
    return { bg: C.warm, html: h };
  },

  /** People + Places = Experiences. */
  eq(p, S, ctx) {
    const M = S.M; let h = '';
    const rows = [['People', `<circle cx="80" cy="80" r="72" fill="none" stroke="${C.violet}" stroke-width="8"/>`, 160],
      ['Places', `<rect x="4" y="4" width="352" height="152" rx="76" fill="none" stroke="${C.violet}" stroke-width="8"/>`, 360],
      ['Experiences', `<rect x="4" y="4" width="352" height="152" rx="76" fill="${C.violet}"/><circle cx="280" cy="80" r="52" fill="${C.blue}"/>`, 360]];
    const ops = ['', '+', '='];
    rows.forEach(([word, g, w], k) => {
      const y = 230 + k * 340;
      if (ops[k]) h += div(M, y - 110, 0, 'd2', ops[k], `color:${C.blue};font-size:90px;line-height:1`);
      h += svgBox(M, y + 20, w, 160, g);
      h += div(M + 420, y + 44, 0, 'd2', escH(word), `color:${C.violet};font-size:96px`);
    });
    h += chrome(S, p, ctx, {});
    return { bg: C.warm, html: h };
  },

  // ---------------------------------------------------------------- stories 1080×1920 (safe: 220 top, 420 bottom)
  /** Story: label + headline + room for a sticker (poll / quiz / question / countdown / link). */
  story(p, S) {
    const g = p.ground || 'warm', col = fg(g), M = 90; let h = '';
    if (p.art) { const a = p.art; h += a.pattern ? pat(a.pattern, a.x ?? 0, a.y ?? 0, a.w ?? S.w, a.h ?? 700, a.vb) : art(a.name, a.x ?? 0, a.y ?? 0, a.w ?? S.w, a.h ?? 700, a.o || {}); }
    if (p.photo) h += photo(p.photo.n, p.photo.x ?? 0, p.photo.y ?? 0, p.photo.w ?? S.w, p.photo.h ?? 900, { shape: p.photo.shape || 'rect', r: p.photo.r ?? 0, pos: p.photo.pos, zoom: p.photo.zoom });
    const ty = p.y ?? 300;
    h += `<div class="a lbl" style="left:${M}px;top:${ty}px;color:${g === 'blue' ? '#fff' : C.blue};display:flex;align-items:center;gap:16px"><svg width="14" height="14"><circle cx="7" cy="7" r="7" fill="${g === 'blue' ? C.warm : C.blue}"/></svg>${escH(p.kicker || '')}</div>`;
    const sz = { d1: 150, d2: 124, d3: 96 }[p.tsize || 'd2'];
    h += div(M - 4, ty + 60, S.w - 2 * M, p.tsize || 'd2', rt(p.title), `color:${col};${sz ? `font-size:${sz}px;` : ''}`);
    if (p.body) h += div(M, p.by ?? ty + 420, 860, 'b1', rt(p.body, { stop: false }), `color:${g === 'blue' ? '#fff' : C.ink}`);
    if (p.cardSrc) { const cw = p.cardW ?? 560, ch = cw * 1350 / 1080, cy = p.cardY ?? 700; h += `<img class="a" src="${p.cardSrc}" style="left:${(S.w - cw) / 2}px;top:${cy}px;width:${cw}px;height:${ch}px;border-radius:24px;outline:2px solid ${g === 'blue' ? '#fff' : C.violet};outline-offset:10px">`; }
    const covered = (p.art && (p.art.y ?? 0) < 1450 && (p.art.y ?? 0) + (p.art.h ?? 700) > 1370) || (p.photo && (p.photo.y ?? 0) + (p.photo.h ?? 900) > 1370);
    if (!covered) h += logo(M, 1430 - logoH(110), 110, { color: col, dot: g === 'blue' ? C.warm : C.blue });
    return { bg: GROUND[g], html: h, cls: g === 'blue' ? 'on-blue' : '' };
  },

  // ---------------------------------------------------------------- LinkedIn landscape 1200×627
  land(p, S) {
    const g = p.ground || 'warm', col = fg(g), M = 64; let h = '';
    if (p.art) { const a = p.art; h += a.pattern ? pat(a.pattern, a.x ?? 640, a.y ?? 0, a.w ?? 560, a.h ?? S.h, a.vb) : art(a.name, a.x ?? 640, a.y ?? 0, a.w ?? 560, a.h ?? S.h, a.o || {}); }
    if (p.photo) h += photo(p.photo.n, p.photo.x ?? 660, p.photo.y ?? 64, p.photo.w ?? 476, p.photo.h ?? 499, { shape: p.photo.shape || 'capsule', pos: p.photo.pos });
    h += `<div class="a lbl" style="left:${M}px;top:64px;color:${g === 'blue' ? '#fff' : C.blue};display:flex;align-items:center;gap:14px;font-size:19px"><svg width="12" height="12"><circle cx="6" cy="6" r="6" fill="${g === 'blue' ? C.warm : C.blue}"/></svg>${escH(p.kicker || '')}</div>`;
    h += div(M - 3, 130, p.tw ?? 560, p.tsize || 'd4', rt(p.title), `color:${col};${p.tsize ? '' : 'font-size:60px'}`);
    if (p.body) h += div(M, p.by ?? 400, p.tw ?? 540, 'b3', rt(p.body, { stop: false }), `color:${g === 'blue' ? '#fff' : C.ink};font-size:24px`);
    h += logo(M, S.h - 56 - logoH(104), 104, { color: col, dot: g === 'blue' ? C.warm : C.blue });
    return { bg: GROUND[g], html: h, cls: g === 'blue' ? 'on-blue' : '' };
  },
};
