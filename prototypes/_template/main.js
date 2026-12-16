// New piece template (2D canvas). Copy the folder: cp -r prototypes/_template prototypes/<id>
// Draw in OUTPUT pixels (k.W × k.H). Use t/dt from the clock, never Date.now(). Use k.rng() or Math.random
// (seeded in capture). Read k.quality (0..1) to scale cost. See prototypes/_kit/README.md.
import { createPiece, clamp, lerp, ease } from '../_kit/index.js';

createPiece({
  id: 'my-piece',                       // = folder name; namespaces saved operator settings
  title: 'My piece',
  output: '1080p',                      // '1080p' | '4k' | 'portrait' | 'floor' | '2304x384' (LED map)
  renderer: '2d',                       // '2d' | 'webgl2' | 'three' (+ THREE) | 'none'
  inputs: ['pointer'],                  // + 'hands' | 'pose' | 'segment' (camera, lazy) | 'mic' | 'phone'
  copy: { cta: 'Step in', payoff: 'Nice.' },               // guest strings; client theme JSON can override
  states: { idle: 20, payoffDur: 6 },                      // attract → engage → payoff → reset timings
  capture: { dur: 15, poster: 10 },                        // showcase film length + poster moment (s)
  demo: { script: [[0, 0], [3, 1], [6.5, 2], [13, 0]] },   // synthetic people over time: [t, count]
  params: {                                                // operator panel → k.params.*
    size: { label: 'Size', value: 0.5, min: 0, max: 1 },
    glow: { label: 'Glow', value: true },
  },
  payoff: (k) => k.input.people.length >= 2,               // condition (held states.payoffHold s) → payoff

  setup(k) {
    k.cta = k.ui.prompt(k.theme.copy.cta);
    k.title = k.ui.caption(k.theme.copy.payoff, { at: [0.5, 0.8] });
    k.ui.logo();
    k.blip = k.audio.voice('pluck');
    k.input.on('enter', () => k.blip.play('G4'));
  },

  update(dt, t, k) {
    const s = k.states;
    k.cta.show(s.state === 'attract');
    k.title.show(s.state === 'payoff');
  },

  draw(k, t) {
    const g = k.ctx, { W, H, u, theme, states, input } = k;
    g.fillStyle = theme.colors.bg; g.fillRect(0, 0, W, H);
    // attract: something beautiful that runs forever
    g.fillStyle = theme.rgba('ink', 0.25 + 0.2 * states.mix.attract);
    for (let i = 0; i < 40; i++) { const a = i / 40 * Math.PI * 2 + t * 0.1; g.beginPath(); g.arc(W / 2 + Math.cos(a) * u * 0.3, H / 2 + Math.sin(a) * u * 0.3, u * 0.004, 0, 7); g.fill(); }
    // engage: respond to every person/point instantly
    g.fillStyle = theme.colors.accent;
    for (const p of input.points) { g.beginPath(); g.arc(p.x, p.y, u * 0.02 * (p.down ? 1.4 : 1), 0, 7); g.fill(); }
    // payoff: the moment worth filming
    if (states.mix.payoff > 0) theme.logo.draw(g, W / 2, H / 2, W * 0.3 * ease.outCubic(states.mix.payoff), { align: 'center', dotColor: theme.colors.accent });
  },
});
