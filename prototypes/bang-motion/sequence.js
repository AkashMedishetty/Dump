// sequence.js — the opener as data. main.js renders it, tools/lint-sequence.mjs checks it against the
// anti-slide rules (Bang Motion's structural checks, adapted) and the PhE brand rules.
// Times are seconds at speed 1, measured from the operator's GO cue. Camera x is in output widths (W),
// y in output heights (H), z is zoom, bank is a roll bump (radians) peaking halfway through the move.
//
// To make a new opener: keep the beat kinds (main.js knows how to draw them), change copy keys, timings,
// grounds and camera keys, then run `node prototypes/bang-motion/tools/lint-sequence.mjs`.

export const SEQ = {
  id: 'phe-opener',
  subject: 'dot',                // the persistent subject: one accent dot that never leaves the frame
  grounds: ['night', 'paper'],   // night = theme bg (projection-safe black); paper = Warm White. Never violet.
  revealAt: 10.6,                // the payoff (kit state 'payoff') starts here
  landAt: 12.45,                 // the dot lands in the mark: the shareable moment
  beats: [
    {
      id: 'cue', kind: 'cue', at: 0, dur: 1.8, ground: 'night', subject: true,
      camera: 'push-in', exit: 'shockwave',
      text: [],
    },
    {
      id: 'one', kind: 'pill', at: 1.8, dur: 3.4, ground: 'paper', subject: true,
      groundTrigger: { at: 1.0, by: 'shockwave ring fired by the dot' },
      camera: 'slow push', exit: 'whip-right',
      text: [{ key: 'w1', level: 1, size: 0.30 }, { key: 'l1', level: 2, size: 0.03 }],
    },
    {
      id: 'two', kind: 'circle', at: 5.2, dur: 3.0, ground: 'paper', subject: true,
      camera: 'slow push', exit: 'drop',
      text: [{ key: 'w2', level: 1, size: 0.17 }, { key: 'l2', level: 2, size: 0.03 }],
    },
    {
      id: 'three', kind: 'block', at: 8.2, dur: 2.4, ground: 'night', subject: true,
      groundTrigger: { at: 8.2, by: 'the dot hits the floor line and a night block slams up' },
      camera: 'tilt-down then push', exit: 'collapse',
      text: [{ key: 'w3', level: 1, size: 0.25 }, { key: 'l3', level: 2, size: 0.03 }],
    },
    {
      id: 'reveal', kind: 'reveal', at: 10.6, dur: 2.6, ground: 'night', subject: true,
      camera: 'pull-back', exit: 'hold',
      text: [{ key: 'title', level: 1, size: 0.066 }, { key: 'meta', level: 2, size: 0.03 }],
    },
  ],
  // [t, x(W), y(H), zoom, ease into this key, bank]
  camera: [
    [0.0, 0, 0, 1.00],
    [1.0, 0, 0, 1.30, 'inOutCubic'],
    [1.8, 0, 0, 1.00, 'outCubic'],
    [4.6, 0, 0, 1.07, 'inOutSine'],
    [5.3, 1.35, 0, 1.00, 'inOutQuint', -0.035],
    [7.6, 1.35, 0, 1.06, 'inOutSine'],
    [8.45, 1.35, 1.25, 1.00, 'inOutCubic'],
    [10.5, 1.35, 1.25, 1.07, 'inOutSine'],
    [13.4, 1.35, 1.25, 0.97, 'inOutCubic'],
    [22.0, 1.35, 1.25, 0.94, 'inOutSine'],
  ],
  // sound cues (live only; capture is silent)
  sfx: [
    { at: 1.0, voice: 'membrane', note: 'C2', vel: 0.8 },
    { at: 1.0, voice: 'noise', vel: 0.35 },
    { at: 4.75, voice: 'noise', vel: 0.5 },
    { at: 6.55, voice: 'pluck', note: 'E5', vel: 0.4 },
    { at: 8.2, voice: 'membrane', note: 'G1', vel: 1 },
    { at: 8.3, voice: 'noise', vel: 0.3 },
    { at: 12.45, voice: 'bell', note: ['C5', 'G5', 'E6'], vel: 0.55 },
    { at: 12.45, voice: 'pad', note: ['C3', 'G3', 'E4'], vel: 0.4, dur: 5 },
  ],
};

// guest copy defaults (a client theme JSON's "copy" overrides any of these)
export const COPY = {
  holding: 'Starting soon',
  w1: 'People', l1: 'Who shows up',
  w2: '+ places', l2: 'Where it happens',
  w3: '= experiences', l3: 'What they remember',
  title: 'Launch night',
  meta: 'Main stage · doors 7 pm',
};
