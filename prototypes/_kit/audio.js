// audio.js — thin Tone.js helpers. Tone (vendored UMD) loads lazily on the first user gesture (autoplay-safe).
// Silent no-op in capture mode. Voices are created immediately and become audible once Tone is ready.
//
//   audio.voice(kind, opts?, { reverb, volume }) → { play(note, dur, vel, when), attack(note), release(note), set(opts), node }
//   kinds: 'pluck' | 'bell' | 'pad' | 'fm' | 'membrane' | 'noise' | 'sampler' (opts.urls, opts.baseUrl)
//   audio.setVolume(0..1)  audio.reverb(0..1)  audio.Tone  audio.ready (Promise)  audio.unlocked

const TONE_URL = new URL('../_lib/Tone.js', import.meta.url).href;
let tonePromise = null;
function loadTone() {
  if (window.Tone) return Promise.resolve(window.Tone);
  if (!tonePromise) tonePromise = new Promise((res, rej) => { const s = document.createElement('script'); s.src = TONE_URL; s.onload = () => res(window.Tone); s.onerror = rej; document.head.appendChild(s); });
  return tonePromise;
}

export function createAudio({ enabled = true, volume = 0.8 } = {}) {
  const voices = [];
  let T = null, master = null, verb = null, resolveReady;
  const audio = { enabled, unlocked: false, Tone: null, volume, ready: new Promise(r => (resolveReady = r)) };
  const db = (v) => v <= 0.001 ? -Infinity : 20 * Math.log10(v);

  const PRESETS = {
    pluck: (T) => new T.PolySynth(T.Synth, { oscillator: { type: 'triangle' }, envelope: { attack: 0.004, decay: 0.5, sustain: 0, release: 0.8 }, volume: -10 }),
    bell: (T) => new T.PolySynth(T.FMSynth, { harmonicity: 3.01, modulationIndex: 8, envelope: { attack: 0.002, decay: 1.4, sustain: 0, release: 1.6 }, modulationEnvelope: { attack: 0.002, decay: 0.4, sustain: 0, release: 0.4 }, volume: -16 }),
    pad: (T) => new T.PolySynth(T.Synth, { oscillator: { type: 'fatsine', count: 3, spread: 18 }, envelope: { attack: 1.2, decay: 0.5, sustain: 0.7, release: 3 }, volume: -20 }),
    fm: (T) => new T.PolySynth(T.FMSynth, { volume: -14 }),
    membrane: (T) => new T.MembraneSynth({ volume: -12 }),
    noise: (T) => new T.NoiseSynth({ noise: { type: 'pink' }, envelope: { attack: 0.3, decay: 0.6, sustain: 0 }, volume: -26 }),
    sampler: (T, o) => new T.Sampler({ urls: o.urls, baseUrl: o.baseUrl || '' }),
  };

  async function init() {
    if (T || !enabled) return;
    try {
      T = await loadTone(); await T.start();
      master = new T.Volume(db(audio.volume)).toDestination();
      const lim = new T.Limiter(-1).connect(master);
      verb = new T.Reverb({ decay: 5, wet: 1 }).connect(lim);
      audio.Tone = T; audio.unlocked = true; audio._lim = lim;
      voices.forEach(build); resolveReady(audio);
    } catch (e) { console.warn('[kit/audio] audio unavailable', e); }
  }
  function build(v) {
    if (!T || v.node) return;
    try {
      v.node = PRESETS[v.kind] ? PRESETS[v.kind](T, v.opts) : new T.PolySynth(T.Synth);
      if (v.opts && !PRESETS[v.kind]) v.node.set(v.opts); else if (v.opts && v.kind !== 'sampler') v.node.set(v.opts);
      v.dry = new T.Gain(1).connect(audio._lim); v.send = new T.Gain(v.reverb).connect(verb);
      v.node.connect(v.dry); v.node.connect(v.send);
      if (v.volume != null) v.node.volume.value = v.volume;
    } catch (e) { console.warn('[kit/audio] voice failed', v.kind, e); v.node = null; }
  }
  if (enabled) { const go = () => init(); addEventListener('pointerdown', go, { once: true }); addEventListener('keydown', go, { once: true }); }

  audio.voice = (kind = 'pluck', opts = null, { reverb = 0.3, volume = null } = {}) => {
    const v = { kind, opts, reverb, volume, node: null };
    v.play = (note = 'C4', dur = '8n', vel = 0.8, when) => { if (!v.node || !audio.unlocked) return; try { if (kind === 'noise') v.node.triggerAttackRelease(dur, when ?? T.now(), vel); else v.node.triggerAttackRelease(note, dur, when ?? T.now(), vel); } catch {} };
    v.attack = (note, vel = 0.8) => { try { v.node && audio.unlocked && v.node.triggerAttack(note, T.now(), vel); } catch {} };
    v.release = (note) => { try { v.node && audio.unlocked && (note ? v.node.triggerRelease(note, T.now()) : v.node.releaseAll?.()); } catch {} };
    v.set = (o) => { try { v.node?.set(o); } catch {} };
    v.sendAmount = (x) => { if (v.send) v.send.gain.rampTo(x, 0.1); };
    voices.push(v); build(v); return v;
  };
  audio.setVolume = (x) => { audio.volume = x; if (master) master.volume.rampTo(db(x), 0.1); };
  audio.reverb = (x) => voices.forEach(v => v.sendAmount(x));
  audio.unlock = init;
  return audio;
}
