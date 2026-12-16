// ui.js — minimal guest-facing type, styled by the theme and sized in OUTPUT pixels.
// Lives in stage.overlay (inside the warped frame, so it is corner-pinned with the picture).
// Fades are driven by the clock (deterministic in capture) — never CSS transitions.
//
// Positions: at:[fx, fy] as fractions of the output (0..1). Sizes: px if >= 2, else a fraction of u = min(W, H).
//   ui.title(text, o) ui.text(text, o) ui.caption(text, o) ui.prompt(text, o) ui.qr(o) ui.logo(o)
//   item.set(text) item.show(on = true) item.hide() item.move([fx, fy]) item.opacity item.el

export function createUI({ stage, theme }) {
  const layer = document.createElement('div');
  layer.style.cssText = 'position:absolute;inset:0;pointer-events:none;font-family:var(--kit-font);color:var(--kit-ink);-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision';
  stage.overlay.appendChild(layer);
  const items = [];
  const ui = { layer, items };
  const u = () => Math.min(stage.w, stage.h);
  const px = (v) => v >= 2 ? v : v * u();
  const col = (c) => !c ? 'var(--kit-ink)' : theme.colors[c] ? `var(--kit-${c})` : c;

  function make(kind, html, o) {
    const el = document.createElement('div');
    el.style.cssText = 'position:absolute;left:0;top:0;opacity:0;white-space:pre-line;will-change:opacity,transform';
    layer.appendChild(el);
    const it = { kind, el, o, opacity: 0, target: o.visible ? 1 : 0, fade: o.fade ?? 0.8, rise: o.rise ?? 0.012, delay: 0 };
    it.set = (text) => { if (it.text === text) return it; it.text = text; const t = it.el.querySelector('[data-t]') || it.el; t.textContent = text; return it; };
    it.show = (on = true, { delay = 0 } = {}) => { const tg = on ? 1 : 0; if (tg !== it.target) { it.target = tg; it.delay = on ? delay : 0; } return it; };
    it.hide = () => it.show(false);
    it.move = (at) => { o.at = at; layout(it); return it; };
    it.remove = () => { el.remove(); items.splice(items.indexOf(it), 1); };
    it.layout = () => layout(it);
    el.innerHTML = html;
    items.push(it); layout(it); if (o.visible) { it.opacity = 1; el.style.opacity = 1; }
    return it;
  }
  function layout(it) {
    const o = it.o, [fx, fy] = o.at || [0.5, 0.5], el = it.el;
    const ax = o.align === 'left' ? 0 : o.align === 'right' ? -100 : -50;
    const ay = o.valign === 'top' ? 0 : o.valign === 'bottom' ? -100 : -50;
    el.style.left = fx * stage.w + 'px'; el.style.top = fy * stage.h + 'px';
    it.base = `translate(${ax}%,${ay}%)${o.rotate ? ` rotate(${o.rotate}deg)` : ''}`;
    if (o.size) el.style.fontSize = px(o.size) + 'px';
    if (o.maxWidth) el.style.maxWidth = px(o.maxWidth) + 'px', el.style.whiteSpace = 'normal';
    el.style.textAlign = o.align || 'center';
    if (it.kind === 'logo') { el.style.width = (o.width >= 2 ? o.width : o.width * stage.w) + 'px'; el.innerHTML = theme.logo.html({ color: o.color ? (theme.colors[o.color] || o.color) : theme.colors.ink, dotColor: o.dotColor ? (theme.colors[o.dotColor] || o.dotColor) : undefined }); }
    if (it.kind === 'qr') { const s = px(o.size || 0.16); it.el.firstChild.style.width = it.el.firstChild.style.height = s + 'px'; }
    applyT(it);
  }
  const applyT = (it) => { it.el.style.transform = `${it.base} translateY(${(1 - it.opacity) * px(it.rise)}px)`; };

  const textStyle = (o, d) => `font-size:inherit;font-weight:${o.weight ?? d.weight};letter-spacing:${o.tracking ?? d.tracking}em;line-height:${o.lineHeight ?? d.lh};color:${col(o.color || d.color)};${(o.upper ?? d.upper) ? 'text-transform:uppercase;' : ''}`;
  const esc = (s) => String(s ?? '').replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

  /** big display line (default size 0.075u, weight 600) */
  ui.title = (text, o = {}) => { o = { size: 0.075, at: [0.5, 0.42], ...o }; return make('title', `<span data-t style="${textStyle(o, { weight: 600, tracking: -0.028, lh: 1.02 })}">${esc(text)}</span>`, o).set(text); };
  /** body text */
  ui.text = (text, o = {}) => { o = { size: 0.03, at: [0.5, 0.5], ...o }; return make('text', `<span data-t style="${textStyle(o, { weight: 400, tracking: -0.005, lh: 1.3 })}">${esc(text)}</span>`, o).set(text); };
  /** small uppercase label */
  ui.caption = (text, o = {}) => { o = { size: 0.0165, at: [0.5, 0.9], ...o }; return make('caption', `<span data-t style="${textStyle(o, { weight: 500, tracking: 0.16, lh: 1.3, upper: true, color: 'muted' })}">${esc(text)}</span>`, o).set(text); };
  /** call to action: pill with a breathing dot — "Step in", "Wave to begin" */
  ui.prompt = (text, o = {}) => {
    o = { size: 0.024, at: [0.5, 0.88], ...o };
    const c = col(o.color || 'ink'), dot = col(o.dotColor || 'accent');
    const it = make('prompt', `<div style="display:inline-flex;align-items:center;gap:.75em;padding:.72em 1.35em .72em 1.1em;border-radius:999px;border:max(1.5px,.07em) solid color-mix(in srgb, ${c} 30%, transparent);background:color-mix(in srgb, var(--kit-bg) 45%, transparent)">
      <i style="position:relative;width:.55em;height:.55em;border-radius:50%;background:${dot};flex:none"><b data-ring style="position:absolute;inset:-.45em;border-radius:50%;border:max(1px,.06em) solid ${dot};opacity:0"></b></i>
      <span data-t style="${textStyle(o, { weight: 500, tracking: 0.01, lh: 1, color: o.color || 'ink' })}">${esc(text)}</span></div>`, o).set(text);
    it.ring = it.el.querySelector('[data-ring]'); return it;
  };
  /** QR placeholder (finder squares + label). Swap for a real QR image via item.el when the URL exists. */
  ui.qr = (o = {}) => {
    o = { size: 0.14, at: [0.9, 0.82], label: 'Scan to keep it', ...o };
    const f = (x, y) => `<rect x="${x}" y="${y}" width="7" height="7" rx="1.6" fill="none" stroke="currentColor" stroke-width="1.4"/><rect x="${x + 2.2}" y="${y + 2.2}" width="2.6" height="2.6" rx=".6" fill="currentColor"/>`;
    let dots = ''; let a = 7; for (let y = 0; y < 25; y += 1.25) for (let x = 0; x < 25; x += 1.25) { a = (a * 1103515245 + 12345) & 0x7fffffff; if ((x < 8.5 && y < 8.5) || (x > 16 && y < 8.5) || (x < 8.5 && y > 16)) continue; if (a % 3 === 0) dots += `<rect x="${x}" y="${y}" width="1" height="1" rx=".3" fill="currentColor" opacity=".85"/>`; }
    const it = make('qr', `<div style="padding:7%;border-radius:10%;background:var(--kit-ink);color:var(--kit-bg)"><svg viewBox="0 0 25 25" width="100%" height="100%">${f(0, 0)}${f(18, 0)}${f(0, 18)}${dots}</svg></div>
      <div style="margin-top:.8em;font-size:${px(0.015)}px;letter-spacing:.14em;text-transform:uppercase;font-weight:500;color:var(--kit-muted)">${esc(o.label)}</div>`, o);
    return it;
  };
  /** theme logo; o.width: px or fraction of output width (default 0.09). Re-rendered on theme change. */
  ui.logo = (o = {}) => { o = { width: 0.09, at: [0.95, 0.93], align: 'right', valign: 'bottom', ...o }; return make('logo', '', o); };

  /** advance fades; call once per simulation step (createPiece does this) */
  ui.update = (dt, t) => {
    for (const it of items) {
      if (it.delay > 0) { it.delay -= dt; continue; }
      const k = Math.min(1, dt * 3.2 / it.fade), prev = it.opacity;
      it.opacity += (it.target - it.opacity) * k;
      if (Math.abs(it.opacity - it.target) < 0.002) it.opacity = it.target;
      if (it.opacity !== prev) { it.el.style.opacity = it.opacity.toFixed(3); applyT(it); }
      if (it.ring) { const ph = (t / 1.8) % 1; it.ring.style.transform = `scale(${0.6 + ph * 1.1})`; it.ring.style.opacity = ((1 - ph) * 0.7).toFixed(3); }
    }
  };
  ui.relayout = () => items.forEach(layout);
  stage.onResize(() => ui.relayout());
  theme.onChange(() => ui.relayout());
  return ui;
}
