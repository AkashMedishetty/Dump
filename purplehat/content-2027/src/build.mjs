// Build: render every asset, then write plan.json, PLAN.md, CONTENT.html and the monthly contact sheets.
//   node src/build.mjs            render all + docs
//   node src/build.mjs --docs     docs only (no rendering)
//   node src/build.mjs --only id1,id2   render only these items (+ docs)
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';
import { POSTS, STORIES } from './content.mjs';
import { slideHTML, renderJobs, CANVAS } from './render.mjs';
import { ROOT } from './kit.mjs';

const args = process.argv.slice(2);
const DOCS_ONLY = args.includes('--docs');
const ONLY = args.includes('--only') ? args[args.indexOf('--only') + 1].split(',') : null;
const REELS_CAL = path.resolve(ROOT, '../reels-2027/calendar.json');
const START = '2026-12-21', END = '2027-02-28';

const DEFAULT_SERIES = { Lexicon: 'The Lexicon', Moments: 'PurpleHat Events', Brand: 'People + Places', Services: 'What we do', Craft: 'Cue sheet', 'Point of view': 'CTO notes', Proof: 'Field notes' };
const byId = Object.fromEntries([...POSTS, ...STORIES].map(p => [p.id, p]));
const slugOf = p => p.id;
const dirOf = p => path.join(ROOT, 'assets', `${p.date}_${slugOf(p)}`);
const rel = f => path.relative(ROOT, f).split(path.sep).join('/');

// ------------------------------------------------------------------ resolve slides + canvases
function canvasFor(item, slide) {
  if (item.format === 'story') return 'story';
  if (item.platform === 'linkedin') return slide.t === 'land' ? 'land' : 'li';
  return 'portrait';
}
const SIZE = c => CANVAS[c].out.join('x');
function resolve(item) {
  const src = item.from ? byId[item.from] : item;
  const slides = src.slides || [];
  const series = src.series || DEFAULT_SERIES[src.pillar] || 'PurpleHat Events';
  const tag = item.platform === 'linkedin' ? (item.account === 'akash' ? 'li-akash' : 'li') : item.format === 'story' ? 'ig-story' : `ig-${item.format}`;
  return slides.map((s, i) => {
    const canvas = canvasFor(item, s);
    const out = path.join(dirOf(item), `${slugOf(item)}_${tag}_${String(i + 1).padStart(2, '0')}_${SIZE(canvas)}.png`);
    return { slide: s, canvas, out, ctx: { n: slides.length, i, series } };
  });
}
const ALL = [...POSTS, ...STORIES].filter(p => p.date >= START && p.date <= END).sort((a, b) => a.date.localeCompare(b.date) || order(a) - order(b));
function order(p) { return p.format === 'story' ? 3 : p.platform === 'instagram' ? 0 : p.account === 'akash' ? 2 : 1; }
for (const it of ALL) it._r = resolve(it);

// ------------------------------------------------------------------ render
if (!DOCS_ONLY) {
  const sel = it => !ONLY || ONLY.includes(it.id) || (it.from && ONLY.includes(it.from));
  const pass1 = [], pass2 = [];
  for (const it of ALL) if (sel(it)) for (const r of it._r) {
    if (r.slide.card) {
      const src = byId[r.slide.card]; const k = r.slide.cardSlide || 0;
      r.slide.cardSrc = 'file://' + src._r[k].out;
      pass2.push({ ...r, html: null });
    } else pass1.push({ canvas: r.canvas, out: r.out, html: slideHTML(r.slide, r.canvas, r.ctx) });
  }
  console.log('render', pass1.length, '+', pass2.length);
  await renderJobs(pass1, 6);
  await renderJobs(pass2.map(r => ({ canvas: r.canvas, out: r.out, html: slideHTML(r.slide, r.canvas, r.ctx) })), 4);
  // LinkedIn documents: one PDF per document post
  const docs = ALL.filter(it => it.format === 'document' && sel(it)).map(it => [path.join(dirOf(it), `${slugOf(it)}_li-document.pdf`), ...it._r.map(r => r.out)]);
  if (docs.length) execFileSync('python3', [path.join(ROOT, 'src/pdf.py'), JSON.stringify(docs)], { stdio: 'inherit' });
}

// ------------------------------------------------------------------ reels (owned by reels-2027)
let REELS = [];
try {
  const cal = JSON.parse(fs.readFileSync(REELS_CAL, 'utf8'));
  REELS = cal.weeks.filter(w => w.date >= START && w.date <= END).map(w => ({
    id: `reel-${String(w.week).padStart(2, '0')}-${w.slug}`, date: w.date, platform: 'instagram', format: 'reel', pillar: `Reel · ${w.pillar_name}`,
    title: w.title, caption: w.caption, hashtags: w.hashtags, cta: w.cta, reel: w.week, owner: 'reels-2027 (separate agent)', concept: w.concept,
    crosspost: ['facebook', 'linkedin (company page, native video)'],
  }));
} catch (e) { console.warn('no reels calendar:', e.message); }
const reelTitle = n => (REELS.find(r => r.reel === n) || {}).title;

// ------------------------------------------------------------------ plan items
const DAY = d => new Date(d + 'T00:00:00Z').toLocaleDateString('en-GB', { weekday: 'short', timeZone: 'UTC' });
const weekOf = d => { const t = (Date.parse(d) - Date.parse(START)) / 864e5; return Math.floor(t / 7) + 1; };
const STICKER_CTA = { poll: 'Vote in the poll.', quiz: 'Take the quiz.', link: 'Tap the link sticker.', question: 'Send us a question.', countdown: 'Tap the countdown to get reminded.', reminder: 'Turn on the reminder.' };
const ACCOUNT = it => it.platform === 'linkedin' ? (it.account === 'akash' ? 'Akash Medishetty (personal)' : 'PurpleHat Events (company page)') : it.platform === 'facebook' ? 'PurpleHat Events (Facebook page)' : 'Instagram @purplehatevents (handle to confirm)';

function planItem(it) {
  const src = it.from ? byId[it.from] : it;
  const st = it.format === 'story' ? it.slides[0] : null;
  const files = it._r.map(r => rel(r.out));
  if (it.format === 'document') files.push(rel(path.join(dirOf(it), `${slugOf(it)}_li-document.pdf`)));
  const alts = it.format === 'story' ? [it.alt] : (src.alts || []);
  const o = {
    id: it.id, date: it.date, day: DAY(it.date), week: weekOf(it.date), platform: it.platform, account: ACCOUNT(it),
    format: it.format === 'image' ? (it._r[0]?.canvas === 'land' ? 'image 1200×627' : 'image 1200×1500') : it.format === 'document' ? 'document (PDF carousel, 1200×1500)' : it.format,
    pillar: it.pillar, title: it.title,
    caption: it.format === 'story' ? '' : it.caption,
    on_image_copy: st ? [st.kicker, st.title.replace(/\|/g, ' '), st.body].filter(Boolean).join(' — ') : undefined,
    sticker: it.sticker ? { ...it.sticker, note: 'y = vertical position in px on the 1080×1920 frame' } : undefined,
    hashtags: it.format === 'story' ? [] : it.hashtags,
    alt_text: alts,
    cta: it.format === 'story' ? (it.sticker ? STICKER_CTA[it.sticker.type] : '—') : it.cta,
    reel_week: (it.reel ?? src.reel) || null, reel_title: reelTitle(it.reel ?? src.reel) || null,
    assets: files, sizes: [...new Set(it._r.map(r => SIZE(r.canvas)))],
    crosspost: it.crosspost || [], notes: it.format === 'story' ? (it.caption || '') : '',
    source_post: it.from || undefined,
  };
  return o;
}
const PLAN = ALL.map(planItem);
// Facebook cross-posts: same assets, caption with fewer hashtags
const FBX = ALL.filter(it => (it.crosspost || []).includes('facebook')).map(it => ({
  ...planItem(it), id: it.id + '-fb', platform: 'facebook', account: 'PurpleHat Events (Facebook page)', crosspost: [], source_post: it.id,
  hashtags: it.hashtags.slice(0, 3), notes: 'Cross-post of the Instagram item (same assets). Post 1–2 h after Instagram.',
}));
const ITEMS = [...PLAN, ...FBX, ...REELS.map(r => ({ ...r, day: DAY(r.date), week: weekOf(r.date), account: 'Instagram @purplehatevents', assets: [`../reels-2027 (week ${r.reel})`], alt_text: [], reel_week: r.reel, reel_title: r.title }))]
  .sort((a, b) => a.date.localeCompare(b.date) || rank(a) - rank(b));
function rank(i) { return i.format === 'reel' ? 0 : i.platform === 'instagram' && i.format !== 'story' ? 1 : i.format === 'story' ? 4 : i.platform === 'facebook' ? 5 : i.account?.startsWith('Akash') ? 3 : 2; }

// counts
const count = {}; for (const i of ITEMS) { const k = `${i.platform} · ${i.platform === 'linkedin' ? (i.account.startsWith('Akash') ? 'Akash · ' : 'company · ') : ''}${i.format}`; count[k] = (count[k] || 0) + 1; }
const nPNG = PLAN.reduce((a, i) => a + i.assets.filter(f => f.endsWith('.png')).length, 0);

const plan = {
  title: 'PurpleHat Events — non-reel social content, 21 Dec 2026 to 28 Feb 2027',
  generated: new Date().toISOString().slice(0, 10), brand: 'PhE · Violet #2A0D6E · Electric Blue #2563EB · Warm White #F4F1EB · Night Ink #1A1033 · DM Sans 500 (Satoshi stand-in)',
  cadence: { instagram: 'Feed 3–4 a week including the Friday reel (Mon carousel, one mid/late-week single); stories 4–5 days a week', linkedin: 'Company page 2–3 a week (documents + images); Akash 1 a week (Wednesdays)', facebook: 'Cross-posts of every Instagram feed item' },
  posting_times_ist: { instagram_feed: '12:30 or 19:00 (match the reels test)', stories: '09:30–11:00', linkedin: '08:30–10:00 Tue–Thu', facebook: '1–2 h after Instagram' },
  reels_calendar: '../reels-2027/calendar.json', counts: count, png_assets: nPNG, items: ITEMS,
};
fs.writeFileSync(path.join(ROOT, 'plan.json'), JSON.stringify(plan, null, 1));

// ------------------------------------------------------------------ PLAN.md
const esc = s => String(s ?? '');
const weeks = [...new Set(ITEMS.map(i => i.week))];
const monday = w => new Date(Date.parse(START) + (w - 1) * 7 * 864e5).toISOString().slice(0, 10);
const WEEK_THEME = {
  1: 'The system, introduced (no reels yet: year-end bridge)', 2: 'New Year: Standby → GO (reel 1)', 3: 'Conference season opens · PCO (reel 2)',
  4: 'Sankranti: down at the muggu, up at the kites (reel 3)', 5: 'Annual days & offsites · Doors (reel 4)', 6: 'Republic Day · the control room · Dot Study 01 (reel 5)',
  7: 'The welcome · installations tease (reel 6)', 8: 'Installations · MICE (reel 7) · Ramzan begins', 9: 'Registration · the logbook (reel 8)', 10: 'TG ASICON · Q2 briefs · Orbit (reel 9)',
};
let md = `# PurpleHat Events — social content plan, 21 Dec 2026 to 28 Feb 2027 (non-reel)

Everything except the weekly reels, which live in \`../reels-2027/\` (Fridays from 1 Jan). Every non-reel item below is final copy, ready to paste. The assets are in \`assets/YYYY-MM-DD_<id>/\`. Machine-readable version: \`plan.json\`. Visual preview: \`CONTENT.html\`. What we still need from the client: \`CLIENT-INPUT.md\`.

## Counts
${Object.entries(count).sort().map(([k, v]) => `- ${k}: **${v}**`).join('\n')}
- Rendered PNGs: **${nPNG}** (plus ${ALL.filter(i => i.format === 'document').length} LinkedIn PDF documents)

## System
- **Recurring series** so the grid reads as one publication: *Field notes* (real events, real photos), *The Lexicon* (event words defined), *Cue sheet* (planning timelines), *People + Places* (the brand idea), *CTO notes* (Akash on LinkedIn).
- **Cadence:** Instagram feed Monday (carousel) + one single mid/late week + the Friday reel; stories 4–5 days a week (polls, quizzes, question boxes, post shares, reel shares). LinkedIn company: the Monday carousel as a PDF document on Tuesday + one image post. Akash: every Wednesday. Facebook: cross-post every Instagram feed item 1–2 h later.
- **Reels:** every post linked to a reel *teases* it (Wed–Thu) or *expands* it (Sat–Mon). None repeats a reel's script. Week 1 has no reel, so it works as a year-end bridge into the 1 Jan reel.
- **Look:** flat colour on Warm White, white or Electric Blue grounds; violet for type and strokes; no violet backgrounds, no gradients, glows or blurs. The logo is the master geometry (\`brand/guidelines/src/lib.mjs\`), never retraced. Headlines end on the blue dot.
- Stories: all type sits inside the safe zone (top 220 px, bottom 420 px clear). Sticker positions are given per story (y in px).

`;
for (const w of weeks) {
  md += `\n---\n\n## Week ${w} · from Mon ${monday(w)} — ${WEEK_THEME[w] || ''}\n\n| Date | Platform | Format | Pillar | Title | Reel |\n|---|---|---|---|---|---|\n`;
  for (const i of ITEMS.filter(x => x.week === w)) md += `| ${i.day} ${i.date.slice(5)} | ${i.platform}${i.platform === 'linkedin' && i.account.startsWith('Akash') ? ' (Akash)' : ''} | ${i.format} | ${i.pillar} | ${esc(i.title).replace(/\|/g, '/')} | ${i.reel_week ? `R${i.reel_week}` : ''} |\n`;
  for (const i of ITEMS.filter(x => x.week === w && x.platform !== 'facebook')) {
    md += `\n### ${i.day} ${i.date} · ${i.platform}${i.platform === 'linkedin' ? (i.account.startsWith('Akash') ? ' · Akash' : ' · company') : ''} · ${i.format} — ${i.title}\n`;
    if (i.format === 'reel') { md += `*Owned by reels-2027.* ${i.concept}\n\nCross-post: Facebook, LinkedIn company page (native video).\n`; continue; }
    md += `- **Pillar:** ${i.pillar}${i.reel_week ? ` · **Reel:** week ${i.reel_week}, “${i.reel_title}”` : ''}${i.crosspost.length ? ` · **Cross-post:** ${i.crosspost.join(', ')}` : ''}\n`;
    md += `- **Assets:** ${i.assets.map(a => `\`${a}\``).join(', ')}\n`;
    if (i.format === 'story') {
      md += `- **On-image copy:** ${i.on_image_copy}\n`;
      if (i.sticker) md += `- **Sticker:** ${i.sticker.type}, y ${i.sticker.y.join('–')} px — ${i.sticker.options.join(' / ')}\n`;
      if (i.notes) md += `- **Note:** ${i.notes}\n`;
      md += `- **CTA:** ${i.cta}\n- **Alt text:** ${i.alt_text[0]}\n`;
    } else {
      md += `- **CTA:** ${i.cta}\n- **Hashtags:** ${i.hashtags.join(' ')}\n\n**Caption**\n\n\`\`\`\n${i.caption}\n\n${i.hashtags.join(' ')}\n\`\`\`\n\n**Alt text**\n${i.alt_text.map((a, k) => `${i.alt_text.length > 1 ? `${k + 1}. ` : '- '}${a}`).join('\n')}\n`;
    }
  }
}
fs.writeFileSync(path.join(ROOT, 'PLAN.md'), md);

// ------------------------------------------------------------------ CONTENT.html
const H = s => esc(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const PLAT = { instagram: 'IG', linkedin: 'in', facebook: 'FB' };
let html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PurpleHat Events — Content, Dec 2026 to Feb 2027</title>
<style>@font-face{font-family:'DMS';src:url('../brand/fonts/DMSans.ttf');font-weight:100 1000}
:root{--v:#2A0D6E;--b:#2563EB;--w:#F4F1EB;--ink:#1A1033;--sand:#E8E2D7;--g:#6E6A7A}
*{box-sizing:border-box}body{margin:0;background:var(--w);color:var(--ink);font-family:'DMS',system-ui,sans-serif;-webkit-font-smoothing:antialiased}
header{padding:64px 6vw 32px;display:flex;justify-content:space-between;align-items:flex-end;gap:40px;flex-wrap:wrap}
h1{font-weight:500;font-size:clamp(40px,6vw,88px);letter-spacing:-.045em;line-height:.95;margin:0;color:var(--v)}h1 i,h2 i{display:inline-block;width:.18em;height:.18em;border-radius:50%;background:var(--b);margin-left:.04em}
.lbl{font-size:12px;letter-spacing:.16em;text-transform:uppercase;font-weight:500;color:var(--b)}
.counts{display:flex;gap:28px;flex-wrap:wrap}.counts div{font-size:13px;color:var(--g)}.counts b{display:block;font-size:34px;color:var(--v);font-weight:500;letter-spacing:-.03em}
nav{position:sticky;top:0;z-index:5;background:var(--w);border-bottom:1px solid var(--sand);padding:12px 6vw;display:flex;gap:8px;flex-wrap:wrap}
nav a,.f button{font:inherit;font-size:13px;color:var(--v);text-decoration:none;border:1.5px solid var(--v);border-radius:99px;padding:6px 14px;background:none;cursor:pointer}nav a:hover,.f button.on{background:var(--v);color:#fff}
.f{margin-left:auto;display:flex;gap:8px}
section{scroll-margin-top:110px;padding:48px 6vw 24px;border-bottom:1px solid var(--sand)}h2{font-weight:500;font-size:40px;letter-spacing:-.035em;margin:6px 0 28px;color:var(--v)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:22px}
.card{background:#fff;border-radius:22px;padding:18px;display:flex;flex-direction:column;gap:12px}
.card.reel{background:none;border:2px dashed #C9BFEE}
.meta{display:flex;gap:8px;align-items:center;flex-wrap:wrap;font-size:12px;color:var(--g)}.pill{border-radius:99px;padding:3px 10px;font-size:11px;letter-spacing:.08em;text-transform:uppercase;font-weight:500;background:var(--w);color:var(--v)}
.pill.p-instagram{background:var(--v);color:#fff}.pill.p-linkedin{background:var(--b);color:#fff}.pill.p-facebook{background:#E7E2F7}
.t{font-size:19px;font-weight:500;letter-spacing:-.015em;color:var(--v);line-height:1.2}
.strip{display:flex;gap:8px;overflow-x:auto;padding-bottom:6px;scroll-snap-type:x mandatory}.strip img{height:300px;border-radius:10px;scroll-snap-align:start;flex:none;background:var(--w)}
.sw{position:relative;flex:none}.sk{position:absolute;left:8%;right:8%;border-radius:10px;background:rgba(255,255,255,.88);border:1px solid rgba(26,16,51,.15);font-size:10px;color:var(--ink);display:flex;align-items:center;justify-content:center;text-align:center;padding:4px;line-height:1.2}
.cap{font-size:13.5px;line-height:1.5;white-space:pre-wrap;color:var(--ink);max-height:150px;overflow:auto;border-top:1px solid var(--sand);padding-top:10px}
.tags{font-size:12px;color:var(--b)}.alt{font-size:12px;color:var(--g)}details summary{cursor:pointer;font-size:12px;color:var(--v)}
footer{padding:40px 6vw;color:var(--g);font-size:13px}
</style></head><body>
<header><div><div class="lbl">PurpleHat Events · Social content · non-reel</div><h1>21 Dec 2026 —<br>28 Feb 2027<i></i></h1></div>
<div class="counts">${Object.entries(count).sort().map(([k, v]) => `<div><b>${v}</b>${H(k)}</div>`).join('')}</div></header>
<nav>${weeks.map(w => `<a href="#w${w}">W${w} · ${monday(w).slice(5)}</a>`).join('')}<div class="f">${['all', 'instagram', 'linkedin', 'facebook'].map(p => `<button data-p="${p}" class="${p === 'all' ? 'on' : ''}">${p}</button>`).join('')}</div></nav>`;
for (const w of weeks) {
  html += `<section id="w${w}"><div class="lbl">Week ${w} · Mon ${monday(w)}</div><h2>${H(WEEK_THEME[w] || '')}<i></i></h2><div class="grid">`;
  for (const i of ITEMS.filter(x => x.week === w)) {
    const imgs = i.assets.filter(a => a.endsWith('.png'));
    const story = i.format === 'story';
    const strip = imgs.map(a => {
      if (!story || !i.sticker) return `<img loading="lazy" src="${a}" alt="">`;
      const [y0, y1] = i.sticker.y; return `<div class="sw"><img loading="lazy" src="${a}" alt=""><div class="sk" style="top:${(y0 / 1920 * 100).toFixed(1)}%;height:${((y1 - y0) / 1920 * 100).toFixed(1)}%">${H(i.sticker.type.toUpperCase())}: ${H(i.sticker.options.join(' · '))}</div></div>`;
    }).join('');
    html += `<article class="card ${i.format === 'reel' ? 'reel' : ''}" data-p="${i.platform}">
<div class="meta"><span class="pill p-${i.platform}">${PLAT[i.platform]}${i.platform === 'linkedin' && i.account.startsWith('Akash') ? ' · Akash' : ''}</span><span>${i.day} ${i.date}</span><span>· ${H(i.format)}</span><span>· ${H(i.pillar)}</span>${i.reel_week ? `<span class="pill">Reel ${i.reel_week}</span>` : ''}</div>
<div class="t">${H(i.title)}</div>
${i.format === 'reel' ? `<div class="alt">Owned by reels-2027. ${H(i.concept)}</div>` : imgs.length ? `<div class="strip">${strip}</div>` : `<div class="alt">Same assets as <b>${H(i.source_post)}</b>.</div>`}
${story ? `<div class="cap">${H(i.on_image_copy)}${i.notes ? `\n\nNote: ${H(i.notes)}` : ''}</div>` : `<div class="cap">${H(i.caption)}</div><div class="tags">${H((i.hashtags || []).join(' '))}</div>`}
<div class="meta">CTA: ${H(i.cta)}</div>
${i.alt_text && i.alt_text.length ? `<details><summary>Alt text</summary><div class="alt">${i.alt_text.map(H).join('<br><br>')}</div></details>` : ''}
</article>`;
  }
  html += `</div></section>`;
}
html += `<footer>Generated by <code>content-2027/src/build.mjs</code>. Sticker overlays on stories are previews only; the PNGs are clean. Contacts, handles and website are placeholders until confirmed (see CLIENT-INPUT.md).</footer>
<script>document.querySelectorAll('.f button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.f button').forEach(x=>x.classList.toggle('on',x===b));const p=b.dataset.p;document.querySelectorAll('.card').forEach(c=>c.style.display=p==='all'||c.dataset.p===p?'':'none')})</script></body></html>`;
fs.writeFileSync(path.join(ROOT, 'CONTENT.html'), html);

// ------------------------------------------------------------------ contact sheets (one per month)
const sheetItems = PLAN.filter(i => i.assets.some(a => a.endsWith('.png')));
const months = {};
for (const i of sheetItems) (months[i.date.slice(0, 7)] ||= []).push({ label: `${i.day} ${i.date.slice(5)} · ${i.platform === 'instagram' ? (i.format === 'story' ? 'IG story' : 'IG ' + i.format) : i.account.startsWith('Akash') ? 'LI Akash' : 'LI ' + i.format.split(' ')[0]}`, files: i.assets.filter(a => a.endsWith('.png')).slice(0, i.source_post ? 1 : 99).map(a => path.join(ROOT, a)) });
execFileSync('python3', [path.join(ROOT, 'src/sheet.py'), path.join(ROOT, 'contact-sheets'), JSON.stringify(months)], { stdio: 'inherit' });
console.log('items', ITEMS.length, count, 'png', nPNG);
