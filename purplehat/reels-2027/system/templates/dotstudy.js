// DOT STUDIES: seamless loops. The three dots of the mark do one physical thing, landing on the beat.
// No end card (it would break the loop): the brand is carried by the dots, the series chrome and a small mark.
//   staircase - the dots bounce down (or up: spec.dir = 'up') a staircase of capsule switches; every contact is a note
//               and flips that step's switch. Loop = 2 cycles of 8 beats, so every switch ends where it started.
//   orbit     - the dots orbit a capsule (the place) at three radii and, one by one, fall in and switch it ON.
export default function dotstudy(spec, K, ev) {
  const S = STUDIES[spec.study];
  if (!S) throw new Error('dotstudy: unknown study ' + spec.study);
  return S(spec, K, ev);
}

function frame(g, K, spec, gr) { // constant chrome for loops: series label, title block, small mark
  K.chrome(g, spec, gr, 1, 0);
  K.text(g, spec.name, K.SAFE.x0, 1404, { size: 92, weight: 500, ls: -0.035, color: gr.fg });
  K.text(g, spec.sub || '', K.SAFE.x0, 1466, { size: 32, weight: 500, color: gr.sub });
  K.mark(g, K.SAFE.x1 - 80, 1440, 160, { color: gr.stroke, dot: gr.bg === K.C.blue ? K.C.white : K.C.blue });
}

// ====================================================================================== staircase
function staircase(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, inout, wobble, spring, bump } = K;
  const gr = K.GROUNDS[spec.ground || 'white'];
  const bpm = spec.music?.bpm || 80, b = 60 / bpm, up = spec.dir === 'up';
  const NS = spec.steps || 7, cyc = NS + 1, loopBeats = cyc * 2, dur = loopBeats * b;
  const x0 = 215, x1 = 865, y0 = 440, y1 = 1215, sw = spec.stepW || 214, sh = 78, rD = 31;
  const steps = Array.from({ length: NS }, (_, k) => { const u = k / (NS - 1); return { x: lerp(x0, x1, u), y: up ? lerp(y1, y0, u) : lerp(y0, y1, u) }; });
  const names = spec.stepNames || null, DOT = gr.bg === C.blue ? C.white : C.blue;
  const PIT = spec.pitches || (up ? ['D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5'] : ['A5', 'F#5', 'E5', 'D5', 'B4', 'A4', 'F#4', 'E4', 'D4']);
  // dot i of cycle c launches at beat c*cyc + i; contact k at launch + 1 + k; exits at launch + NS + 1
  const runs = []; for (let c = -1; c <= 2; c++) for (let i = 0; i < 3; i++) runs.push({ c, i, L: (c * cyc + i) * b });
  const top = k => [steps[k].x, steps[k].y - sh / 2];
  const entry = [up ? x0 - 220 : x0 - 160, up ? 1500 : -80], exit = [up ? x1 + 200 : x1 + 220, up ? -120 : 2050];
  function dotAt(run, t) {
    const tl = t - run.L; if (tl < 0 || tl > (NS + 1) * b) return null;
    const k = Math.floor(tl / b), u = tl / b - k; if (k > NS) return null;
    const A = k === 0 ? entry : top(k - 1), Z = k >= NS ? exit : top(k);
    const apex = k === 0 ? (up ? 160 : 40) : k >= NS ? 90 : 70 + (up ? 90 : 0);
    const m = K.L.hop(t, run.L + k * b, run.L + (k + 1) * b, A[0], A[1], Z[0], Z[1], apex);
    // squash just after each contact
    const dt = tl - k * b, sq = k > 0 && k <= NS ? Math.max(0, wobble(dt, 4, 0.4)) * 0.32 * Math.exp(-dt * 4) : 0;
    const st = Math.min(0.22, Math.abs(m.vy) / 4800);
    return { x: m.x, y: m.y, sx: 1 - st * 0.45 + sq, sy: 1 + st - sq * 1.2, ground: k > 0 && u < 0.12 };
  }
  // switches: flipped by every contact (3 per cycle per step: on, off, on ... loop of 2 cycles = even)
  function flips(k, t) { let n = 0, last = -1e9; for (const r of runs) { const tc = r.L + (k + 1) * b; const tt = ((t % dur) + dur) % dur; for (const off of [0, -dur, dur]) if (tc + off <= tt && tc + off > tt - dur) { n++; last = Math.max(last, tc + off); } } return { n, last, tt: ((t % dur) + dur) % dur }; }
  // events (one loop)
  for (const r of runs) for (let k = 0; k < NS; k++) { const tc = r.L + (k + 1) * b; if (tc >= 0 && tc < dur) ev.push({ t: tc, type: 'bounce', pitch: PIT[k + (r.c % 2 === 0 ? 0 : 1) * 0], v: 0.9 - r.i * 0.12, pan: (steps[k].x - 540) / 600 }); }
  function draw(g, t) {
    // steps (capsule switches) with a dip when hit
    steps.forEach((s, k) => {
      let dip = 0, n = 0;
      for (const r of runs) for (const off of [0, dur, -dur]) { const tc = r.L + (k + 1) * b + off, dt = t - tc; if (dt >= 0) { n++; if (dt < 0.6) dip += wobble(dt, 4, 0.45) * 9 * Math.exp(-dt * 2); } }
      // state from the number of contacts inside the current loop window (ensures loop continuity)
      let cnt = 0; for (const r of runs) { const tc = r.L + (k + 1) * b; if (tc >= 0 && tc < dur && tc <= t) cnt++; }
      const lastC = Math.max(-1, ...runs.map(r => r.L + (k + 1) * b).filter(tc => tc <= t && tc >= 0));
      const sw2 = lastC >= 0 ? decel(seg(t, lastC, lastC + 0.18)) : 1;
      const on = cnt % 2 === 1 ? sw2 : 1 - sw2 * (cnt > 0 ? 1 : 0);
      const state = cnt === 0 ? 0 : on;
      K.toggle(g, s.x, s.y + dip, sw, sh, state, { line: gr.stroke, fill: gr.bg, person: DOT, off: gr.stroke, lw: 6 });
      if (names) K.text(g, names[k].toUpperCase(), s.x - sw / 2 + 6, s.y + dip + sh / 2 + 34, { size: 20, weight: 600, ls: 0.12, color: gr.sub });
    });
    for (const r of runs) { for (const off of [0, dur]) { const d = dotAt(r, t + off); if (d) K.blob(g, d.x, d.y, rD, DOT, d.sx, d.sy, true); } }
    frame(g, K, spec, gr);
  }
  return { dur, draw, cover: 3.5 * b, loop: true };
}

// ====================================================================================== orbit
function orbit(spec, K, ev) {
  const { C, W, H, SAFE, seg, clamp, lerp, decel, accel, inout, emph, wobble, spring, bump } = K;
  const gr = K.GROUNDS[spec.ground || 'blue'];
  const bpm = spec.music?.bpm || 120, b = 60 / bpm, beats = spec.beats || 24, dur = beats * b;
  const cx = 540, cy = 830, cw = 330, ch = 136;
  const radii = [250, 345, 440], revs = spec.revs || [3, 2, 1], ph0 = [0.15, 2.3, 4.1];
  const caps = spec.captures || [[2, 0], [10, 1], [18, 2]];        // [beat, dot]
  const DOTC = gr.bg === C.blue ? C.white : C.blue, RING = gr.bg === C.blue ? '#4C80EE' : gr.rule, PLACE = gr.bg === C.blue ? C.warm : C.violet;
  const orbitPos = (i, t) => { const a = ph0[i] + 2 * Math.PI * revs[i] * t / dur * (i % 2 ? -1 : 1); return [cx + radii[i] * Math.cos(a), cy + radii[i] * 0.86 * Math.sin(a), a]; };
  const IN = 0.55, HOLD = 3 * b, OUT = 0.6;
  const capOf = i => caps.find(c => c[1] === i);
  function weight(i, t) { // 0 = on orbit, 1 = inside the capsule
    const c = capOf(i); if (!c) return 0; const t0 = c[0] * b;
    let w = 0; for (const off of [0, dur, -dur]) { const tt = t - (t0 + off); w = Math.max(w, tt < -IN || tt > HOLD + OUT ? 0 : tt < 0 ? K.ss(1 + tt / IN) : tt < HOLD ? 1 : 1 - K.ss((tt - HOLD) / OUT)); }
    return w;
  }
  const onState = t => { let s = 0; for (const [bt] of caps) for (const off of [0, dur, -dur]) { const tt = t - (bt * b + off); s = Math.max(s, tt < 0 || tt > HOLD + 0.1 ? 0 : emph(seg(tt, 0.05, 0.3)) * (1 - emph(seg(tt, HOLD - 0.15, HOLD + 0.1)))); } return s; };
  caps.forEach(([bt, i], k) => { ev.push({ t: bt * b, type: 'click', v: 0.8 }, { t: bt * b + 0.02, type: 'note', inst: 'marimba', pitch: ['D5', 'F#5', 'A5'][i], v: 0.9 }, { t: bt * b + HOLD, type: 'note', inst: 'glock', pitch: ['A5', 'D6', 'F#6'][i], v: 0.5 }, { t: bt * b - IN, type: 'whoosh', dur: IN, v: 0.35 }); });
  for (let k = 0; k < beats; k += 2) ev.push({ t: k * b, type: 'tick', v: 0.18, f: 2200 });
  function draw(g, t) {
    // rings
    radii.forEach((r, i) => { g.save(); g.beginPath(); g.ellipse(cx, cy, r, r * 0.86, 0, 0, Math.PI * 2); g.strokeStyle = RING; g.lineWidth = 2.5; g.stroke(); g.restore(); });
    // capture ripples
    caps.forEach(([bt]) => { for (const off of [0, dur, -dur]) { const u = seg(t, bt * b + off, bt * b + off + 1.1); if (u > 0 && u < 1) { g.save(); g.globalAlpha = 1 - u; g.beginPath(); g.ellipse(cx, cy, lerp(cw / 2, 520, decel(u)), lerp(ch / 2, 450, decel(u)), 0, 0, Math.PI * 2); g.strokeStyle = PLACE; g.lineWidth = 4 * (1 - u); g.stroke(); g.restore(); } } });
    // the place
    const on = onState(t), kick = caps.reduce((a, [bt]) => a + [0, dur, -dur].reduce((q, off) => q + wobble(t - bt * b - off, 4, 0.35), 0), 0);
    K.pill(g, cx, cy, cw * (1 + 0.04 * kick), ch * (1 - 0.05 * kick), PLACE);
    // dots: orbit position blended toward the capsule's person slot
    for (let i = 0; i < 3; i++) {
      const o = orbitPos(i, t), w = weight(i, t);
      const slotX = cx - cw / 2 + ch / 2 + (cw - ch) * on, slot = [slotX, cy];
      const x = lerp(o[0], slot[0], w), y = lerp(o[1], slot[1], w), r = lerp(spec.dotR || 28, ch * 0.32, w);
      K.circle(g, x, y, r, w > 0.5 ? C.blue : DOTC);
    }
    frame(g, K, spec, gr);
  }
  return { dur, draw, cover: caps[0][0] * b + 0.6, loop: true };
}

const STUDIES = { staircase, orbit };
