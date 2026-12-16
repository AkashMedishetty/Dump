// Tiny deterministic timeline (our own, GSAP-free).
// Every value is a pure function of time t, so scrubbing, pausing and frame export are exact.
// Rule borrowed from the Bang Motion architecture notes: time is written in ONE place, in absolute seconds.

export const ease = {
  linear: t => t,
  in2: t => t * t,
  out2: t => 1 - (1 - t) * (1 - t),
  inOut2: t => (t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2),
  out3: t => 1 - Math.pow(1 - t, 3),
  in3: t => t * t * t,
  inOut3: t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  outExpo: t => (t === 1 ? 1 : 1 - Math.pow(2, -10 * t)),
  inExpo: t => (t === 0 ? 0 : Math.pow(2, 10 * t - 10)),
  inOutExpo: t => (t === 0 ? 0 : t === 1 ? 1 : t < .5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2),
  outBack: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
};

const clamp01 = v => (v < 0 ? 0 : v > 1 ? 1 : v);

export class Timeline {
  constructor(duration) {
    this.duration = duration;
    this.tracks = new Map(); // target -> Map(key -> {init, tweens[]})
    this.marks = [];
    this.after = [];
  }
  _track(target, key) {
    let m = this.tracks.get(target);
    if (!m) { m = new Map(); this.tracks.set(target, m); }
    let tr = m.get(key);
    if (!tr) { tr = { init: target[key] ?? 0, tweens: [] }; m.set(key, tr); }
    return tr;
  }
  /** tween numeric props of target to values, starting at absolute second `at` */
  to(target, props, at, dur, e = 'inOut3') {
    const fn = typeof e === 'function' ? e : ease[e];
    for (const k in props) {
      const tr = this._track(target, k);
      tr.tweens.push({ at, dur: Math.max(1e-4, dur), to: props[k], ease: fn });
      tr.tweens.sort((a, b) => a.at - b.at);
    }
    return this;
  }
  /** stagger the same tween over a list of targets */
  stagger(targets, props, at, dur, each, e) {
    targets.forEach((t, i) => this.to(t, typeof props === 'function' ? props(i, t) : props, at + i * each, dur, e));
    return this;
  }
  mark(t, label) { this.marks.push({ t, label }); return this; }
  onSeek(fn) { this.after.push(fn); return this; }
  seek(t) {
    for (const [target, m] of this.tracks) {
      for (const [key, tr] of m) {
        let v = tr.init, from = tr.init;
        for (const tw of tr.tweens) {
          if (t < tw.at) break;
          const p = clamp01((t - tw.at) / tw.dur);
          v = from + (tw.to - from) * tw.ease(p);
          from = tw.to;
        }
        target[key] = v;
      }
    }
    for (const fn of this.after) fn(t);
  }
}

/** DOM proxy: numeric state applied as one transform/filter write per frame */
export class Layer {
  constructor(el, init = {}) {
    this.el = el;
    Object.assign(this, { x: 0, y: 0, s: 1, sx: 1, rot: 0, o: 1, blur: 0, bx: 0 }, init);
  }
  apply() {
    const st = this.el.style;
    st.transform = `translate(${this.x}px,${this.y}px) rotate(${this.rot}deg) scale(${this.s * this.sx},${this.s})`;
    st.opacity = this.o;
    st.filter = this.blur > .05 ? `blur(${this.blur}px)` : 'none';
    st.visibility = this.o < .002 ? 'hidden' : 'visible';
  }
}

/** split text into per-character Layers (spaces preserved) */
export function splitChars(el, init) {
  const text = el.textContent; el.textContent = '';
  const out = [];
  for (const ch of text) {
    const s = document.createElement('span');
    s.className = 'ch'; s.textContent = ch === ' ' ? ' ' : ch;
    el.appendChild(s);
    out.push(new Layer(s, init));
  }
  return out;
}
