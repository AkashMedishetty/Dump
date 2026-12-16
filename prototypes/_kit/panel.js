// panel.js — hidden operator panel. Open with C (or triple-tap the top-left corner), Esc closes.
// Values persist to localStorage per piece id; export/import as JSON.
//
//   panel.add(key, { type:'number'|'color'|'bool'|'select'|'text'|'button'|'hidden', label, value, min, max, step,
//                    options:[v | {value,label}], section, onChange })
//   panel.get(key)  panel.set(key, v)  panel.values  panel.on(key | '*', fn(v, key))  panel.status(fn → string)

const CSS = `
.kit-panel{position:fixed;top:14px;right:14px;bottom:14px;width:316px;z-index:60;display:flex;flex-direction:column;
 background:rgba(17,15,24,.94);-webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px);color:#ECEAF2;
 font:500 12.5px/1.35 "DM Sans",system-ui,sans-serif;border:1px solid rgba(255,255,255,.08);border-radius:14px;
 box-shadow:0 24px 60px rgba(0,0,0,.45);opacity:0;transform:translateX(12px);pointer-events:none;transition:opacity .18s,transform .18s;
 user-select:none;cursor:default!important}
.kit-panel *{cursor:inherit!important;box-sizing:border-box}
.kit-panel.open{opacity:1;transform:none;pointer-events:auto}
.kit-panel header{padding:16px 18px 12px;border-bottom:1px solid rgba(255,255,255,.07)}
.kit-panel .kp-t{display:flex;align-items:baseline;gap:8px}
.kit-panel .kp-t b{font-size:15px;font-weight:600;letter-spacing:-.01em}
.kit-panel .kp-t span{color:#8F89A3;font-size:11px;letter-spacing:.08em;text-transform:uppercase}
.kit-panel .kp-x{margin-left:auto;background:none;border:0;color:#8F89A3;font-size:18px;line-height:1;padding:0 2px}
.kit-panel .kp-x:hover{color:#fff}
.kit-panel .kp-s{margin-top:8px;color:#8F89A3;font-size:11px;font-variant-numeric:tabular-nums;display:flex;flex-wrap:wrap;gap:4px 12px}
.kit-panel .kp-s i{font-style:normal;color:#C9C4D8}
.kit-panel .kp-b{flex:1;overflow-y:auto;padding:4px 18px 12px;scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.15) transparent}
.kit-panel h4{margin:16px 0 6px;font-size:10.5px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:#7E7894}
.kit-panel .kp-r{display:grid;grid-template-columns:104px 1fr;align-items:center;gap:10px;min-height:30px}
.kit-panel .kp-r label{color:#B9B4C9;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kit-panel .kp-c{display:flex;align-items:center;gap:8px;min-width:0}
.kit-panel input[type=range]{-webkit-appearance:none;appearance:none;flex:1;min-width:0;height:18px;background:transparent}
.kit-panel input[type=range]::-webkit-slider-runnable-track{height:2px;background:rgba(255,255,255,.16);border-radius:2px}
.kit-panel input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:12px;height:12px;margin-top:-5px;border-radius:50%;background:#F4F1EB;box-shadow:0 0 0 3px rgba(37,99,235,.0);transition:box-shadow .15s}
.kit-panel input[type=range]:hover::-webkit-slider-thumb{box-shadow:0 0 0 4px rgba(37,99,235,.35)}
.kit-panel input[type=range]::-moz-range-track{height:2px;background:rgba(255,255,255,.16)}
.kit-panel input[type=range]::-moz-range-thumb{width:12px;height:12px;border:0;border-radius:50%;background:#F4F1EB}
.kit-panel .kp-v{width:42px;text-align:right;color:#8F89A3;font-variant-numeric:tabular-nums;font-size:11.5px}
.kit-panel select,.kit-panel input[type=text],.kit-panel input[type=number]{width:100%;min-width:0;background:rgba(255,255,255,.05);color:#ECEAF2;border:1px solid rgba(255,255,255,.09);
 border-radius:8px;padding:5px 8px;font:inherit;outline:none}
.kit-panel select:focus,.kit-panel input:focus{border-color:rgba(37,99,235,.7)}
.kit-panel select option{background:#1A1626}
.kit-panel input[type=color]{width:28px;height:22px;padding:0;border:1px solid rgba(255,255,255,.15);border-radius:6px;background:none}
.kit-panel input[type=color]::-webkit-color-swatch-wrapper{padding:2px}.kit-panel input[type=color]::-webkit-color-swatch{border:0;border-radius:4px}
.kit-panel .kp-sw{position:relative;width:30px;height:17px;border-radius:9px;background:rgba(255,255,255,.16);transition:background .15s;flex:none}
.kit-panel .kp-sw::after{content:'';position:absolute;left:2px;top:2px;width:13px;height:13px;border-radius:50%;background:#F4F1EB;transition:transform .15s}
.kit-panel .kp-sw.on{background:#2563EB}.kit-panel .kp-sw.on::after{transform:translateX(13px)}
.kit-panel button.kp-btn{background:rgba(255,255,255,.06);color:#ECEAF2;border:1px solid rgba(255,255,255,.1);border-radius:8px;padding:6px 10px;font:inherit}
.kit-panel button.kp-btn:hover{background:rgba(255,255,255,.12)}
.kit-panel footer{display:flex;gap:6px;padding:12px 18px 16px;border-top:1px solid rgba(255,255,255,.07)}
.kit-panel footer button{flex:1}
.kit-panel .kp-hint{color:#6F6985;font-size:11px;margin-top:10px;line-height:1.5}`;

export function createPanel({ id = 'piece', title = 'Piece', subtitle = 'Operator' } = {}) {
  const KEY = 'kit:' + id;
  let stored = {}; try { stored = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch {}
  const specs = new Map(), values = {}, subs = {}, rows = new Map(), sections = new Map();
  const style = document.createElement('style'); style.textContent = CSS; document.head.appendChild(style);
  const el = document.createElement('div'); el.className = 'kit-panel';
  el.innerHTML = `<header><div class="kp-t"><b></b><span>${subtitle}</span><button class="kp-x" title="Close (Esc)">×</button></div><div class="kp-s"></div></header><div class="kp-b"></div>
  <footer><button class="kp-btn" data-a="export">Export</button><button class="kp-btn" data-a="import">Import</button><button class="kp-btn" data-a="reset">Defaults</button></footer>`;
  el.querySelector('b').textContent = title;
  document.body.appendChild(el);
  const body = el.querySelector('.kp-b'), statusEl = el.querySelector('.kp-s');
  ['pointerdown', 'pointermove', 'pointerup', 'wheel', 'touchstart'].forEach(k => el.addEventListener(k, e => e.stopPropagation(), { passive: true }));

  const panel = { el, values, isOpen: false, id };
  let saveT = 0;
  const save = () => { clearTimeout(saveT); saveT = setTimeout(() => { try { localStorage.setItem(KEY, JSON.stringify(values)); } catch {} }, 150); };
  const fire = (k, v) => { (subs[k] || []).forEach(f => f(v, k)); (subs['*'] || []).forEach(f => f(v, k)); specs.get(k)?.onChange?.(v, k); };

  function sectionEl(name) {
    if (sections.has(name)) return sections.get(name);
    const wrap = document.createElement('div'); const h = document.createElement('h4'); h.textContent = name; wrap.appendChild(h);
    body.appendChild(wrap); sections.set(name, wrap); return wrap;
  }
  const norm = (o) => (o || []).map(x => typeof x === 'object' ? x : { value: x, label: String(x) });
  const valid = (s, v) => {
    if (v === undefined || v === null) return false;
    if (s.type === 'number') return typeof v === 'number' && isFinite(v);
    if (s.type === 'bool') return typeof v === 'boolean';
    if (s.type === 'select') return norm(s.options).some(o => o.value === v) || s.free;
    if (s.type === 'button') return false;
    return true;
  };

  function render(key) {
    const s = specs.get(key); if (s.type === 'hidden') return;
    let row = rows.get(key);
    if (!row) { row = document.createElement('div'); row.className = 'kp-r'; rows.set(key, row); sectionEl(s.section || 'Piece').appendChild(row); }
    row.innerHTML = ''; row.style.display = s.visible === false ? 'none' : '';
    const lab = document.createElement('label'); lab.textContent = s.label || key; lab.title = s.label || key; row.appendChild(lab);
    const c = document.createElement('div'); c.className = 'kp-c'; row.appendChild(c);
    const v = values[key];
    if (s.type === 'number') {
      const r = Object.assign(document.createElement('input'), { type: 'range', min: s.min ?? 0, max: s.max ?? 1, step: s.step ?? ((s.max ?? 1) - (s.min ?? 0)) / 100, value: v });
      const out = document.createElement('span'); out.className = 'kp-v';
      const fmt = (x) => s.format ? s.format(x) : (Math.abs(x) >= 100 || Number.isInteger(s.step) ? Math.round(x) : (+x).toFixed(2));
      out.textContent = fmt(v);
      r.oninput = () => { out.textContent = fmt(+r.value); panel.set(key, +r.value); };
      c.append(r, out);
    } else if (s.type === 'bool') {
      const sw = document.createElement('div'); sw.className = 'kp-sw' + (v ? ' on' : '');
      sw.onclick = () => { panel.set(key, !values[key]); sw.classList.toggle('on', values[key]); };
      lab.onclick = sw.onclick; c.appendChild(sw);
    } else if (s.type === 'select') {
      const sel = document.createElement('select');
      for (const o of norm(s.options)) { const op = document.createElement('option'); op.value = JSON.stringify(o.value); op.textContent = o.label; sel.appendChild(op); }
      sel.value = JSON.stringify(v); sel.onchange = () => panel.set(key, JSON.parse(sel.value)); c.appendChild(sel);
    } else if (s.type === 'color') {
      const i = Object.assign(document.createElement('input'), { type: 'color', value: v });
      const out = document.createElement('span'); out.className = 'kp-v'; out.style.width = 'auto'; out.textContent = String(v).toUpperCase();
      i.oninput = () => { out.textContent = i.value.toUpperCase(); panel.set(key, i.value); }; c.append(i, out);
    } else if (s.type === 'text') {
      const i = Object.assign(document.createElement('input'), { type: 'text', value: v ?? '', placeholder: s.placeholder || '' });
      i.onchange = () => panel.set(key, i.value); c.appendChild(i);
    } else if (s.type === 'button') {
      const b = Object.assign(document.createElement('button'), { className: 'kp-btn', textContent: s.text || s.label || key });
      lab.textContent = s.text ? s.label : ''; b.onclick = () => s.onClick?.(); c.appendChild(b);
    }
  }

  /** add(key, spec) → current value. Type is inferred from value when omitted. */
  panel.add = (key, spec) => {
    const s = Object.assign({}, spec);
    if (!s.type) s.type = s.options ? 'select' : typeof s.value === 'boolean' ? 'bool' : typeof s.value === 'number' ? 'number' : /^#[0-9a-f]{3,8}$/i.test(s.value || '') ? 'color' : 'text';
    specs.set(key, s);
    values[key] = valid(s, stored[key]) ? stored[key] : s.value;
    render(key);
    return values[key];
  };
  panel.get = (k) => values[k];
  panel.set = (k, v, { silent = false } = {}) => { if (values[k] === v && typeof v !== 'object') return; values[k] = v; save(); if (!silent) fire(k, v); if (silent) render(k); };
  panel.on = (k, f) => ((subs[k] = subs[k] || []).push(f), f);
  panel.setOptions = (k, options) => { const s = specs.get(k); if (!s) return; s.options = options; render(k); };
  panel.show = (k, on) => { const s = specs.get(k); if (s) { s.visible = on; const r = rows.get(k); if (r) r.style.display = on ? '' : 'none'; } };
  panel.mount = (section, node) => sectionEl(section).appendChild(node);
  panel.hint = (section, text) => { const p = document.createElement('div'); p.className = 'kp-hint'; p.textContent = text; sectionEl(section).appendChild(p); };
  panel.button = (key, label, text, onClick, section) => panel.add(key, { type: 'button', label, text, onClick, section });

  let statusFn = null, statusTimer = 0;
  panel.status = (fn) => { statusFn = fn; };
  const tickStatus = () => { if (statusFn) statusEl.innerHTML = statusFn(); };

  const openSubs = [];
  panel.onOpen = (f) => openSubs.push(f);
  panel.open = () => { panel.isOpen = true; el.classList.add('open'); tickStatus(); statusTimer = setInterval(tickStatus, 250); openSubs.forEach(f => f(true)); };
  panel.close = () => { panel.isOpen = false; el.classList.remove('open'); clearInterval(statusTimer); openSubs.forEach(f => f(false)); };
  panel.toggle = () => panel.isOpen ? panel.close() : panel.open();
  el.querySelector('.kp-x').onclick = panel.close;

  panel.export = () => JSON.stringify({ kit: 1, id, values }, null, 2);
  panel.import = (obj) => {
    const v = obj && (obj.values || obj); if (!v || typeof v !== 'object') return;
    for (const [k, x] of Object.entries(v)) { const s = specs.get(k); if (s && valid(s, x)) { panel.set(k, x); render(k); } else if (!s) values[k] = x; }
    save();
  };
  panel.resetDefaults = () => { for (const [k, s] of specs) if (s.type !== 'button' && k !== 'warp') { panel.set(k, s.value); render(k); } };
  el.querySelector('footer').onclick = (e) => {
    const a = e.target.dataset?.a;
    if (a === 'export') {
      const blob = new Blob([panel.export()], { type: 'application/json' });
      const l = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: `${id}-settings.json` }); l.click(); setTimeout(() => URL.revokeObjectURL(l.href), 1000);
    } else if (a === 'import') {
      const f = Object.assign(document.createElement('input'), { type: 'file', accept: '.json,application/json' });
      f.onchange = async () => { try { panel.import(JSON.parse(await f.files[0].text())); } catch (err) { console.warn('[kit/panel] import failed', err); } }; f.click();
    } else if (a === 'reset') panel.resetDefaults();
  };

  // open: C key, or triple-tap the top-left corner
  addEventListener('keydown', (e) => {
    if (e.target.closest?.('input,select,textarea')) return;
    if ((e.key === 'c' || e.key === 'C') && !e.metaKey && !e.ctrlKey) panel.toggle();
    else if (e.key === 'Escape' && panel.isOpen) panel.close();
  });
  let taps = [];
  addEventListener('pointerdown', (e) => {
    if (e.clientX > 120 || e.clientY > 120) return;
    const now = performance.now(); taps = taps.filter(t => now - t < 900); taps.push(now);
    if (taps.length >= 3) { taps = []; panel.toggle(); }
  }, true);
  if (new URLSearchParams(location.search).has('panel')) setTimeout(panel.open, 0);
  return panel;
}
