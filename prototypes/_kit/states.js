// states.js — attract → engage → payoff → reset, with idle timeout and eased mix weights to animate on.
//
//   states.state            'attract' | 'engage' | 'payoff' | 'reset'
//   states.time             seconds in the current state
//   states.progress         0..1 through timed states (payoff: payoffDur, reset: resetDur); engage: idle countdown
//   states.mix.{attract,engage,payoff,reset}   eased 0..1 weights that cross-fade over `fade` seconds
//   states.idle             seconds since anyone was present
//   states.on(fn(state, prev))  states.go(name)  states.trigger()  (force payoff)

const sstep = (x) => { x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); };
export const STATES = ['attract', 'engage', 'payoff', 'reset'];

/**
 * createStates({ idle=20, payoffHold=0.6, payoffDur=6, cooldown=4, resetDur=2.5, fade=1.2, engageAfter=0.15 })
 * update(dt, { present, payoff }) — present: someone is there; payoff: the piece's payoff condition is met.
 */
export function createStates(o = {}) {
  const cfg = Object.assign({ idle: 20, payoffHold: 0.6, payoffDur: 6, cooldown: 4, resetDur: 2.5, fade: 1.2, engageAfter: 0.15 }, o);
  const subs = [];
  const raw = { attract: 1, engage: 0, payoff: 0, reset: 0 };
  const s = { state: 'attract', prev: null, time: 0, progress: 0, idle: 0, cfg, mix: { attract: 1, engage: 0, payoff: 0, reset: 0 }, count: { payoff: 0 } };
  let presentFor = 0, hold = 0, cool = 0, forced = false;

  s.on = (f) => (subs.push(f), f);
  s.go = (name) => {
    if (name === s.state || !STATES.includes(name)) return;
    s.prev = s.state; s.state = name; s.time = 0; s.progress = 0;
    if (name === 'payoff') s.count.payoff++;
    subs.forEach(f => f(name, s.prev));
  };
  /** force the payoff now (e.g. a button or an operator key) */
  s.trigger = () => { forced = true; };
  s.set = (k, v) => { cfg[k] = v; };

  s.update = (dt, { present = false, payoff = false } = {}) => {
    s.time += dt; cool -= dt;
    s.idle = present ? 0 : s.idle + dt;
    presentFor = present ? presentFor + dt : 0;
    hold = payoff ? hold + dt : 0;
    switch (s.state) {
      case 'attract':
        if (presentFor >= cfg.engageAfter) s.go('engage');
        break;
      case 'engage':
        s.progress = Math.min(1, s.idle / cfg.idle);
        if (forced || (hold >= cfg.payoffHold && cool <= 0)) s.go('payoff');
        else if (s.idle >= cfg.idle) s.go('reset');
        break;
      case 'payoff':
        s.progress = Math.min(1, s.time / cfg.payoffDur);
        if (s.time >= cfg.payoffDur) { cool = cfg.cooldown; s.go(present ? 'engage' : 'reset'); }
        break;
      case 'reset':
        s.progress = Math.min(1, s.time / cfg.resetDur);
        if (s.time >= cfg.resetDur) s.go(present ? 'engage' : 'attract');
        break;
    }
    forced = false;
    const k = Math.min(1, dt / cfg.fade);
    for (const n of STATES) { raw[n] += ((n === s.state ? 1 : 0) - raw[n]) * k * 3; s.mix[n] = sstep(raw[n]); }
  };
  s.reset = () => { s.state = 'attract'; s.prev = null; s.time = 0; s.progress = 0; s.idle = 0; presentFor = hold = 0; cool = 0; for (const n of STATES) raw[n] = s.mix[n] = n === 'attract' ? 1 : 0; s.count.payoff = 0; };
  return s;
}
