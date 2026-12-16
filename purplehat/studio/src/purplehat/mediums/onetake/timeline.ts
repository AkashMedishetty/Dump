/**
 * PheMedium_onetake: beat sheet. 30 fps, 120 bpm (one beat = 15 frames), 510 frames = 17 s.
 * Pure data, no imports, so the score script can read it with Node.
 *
 * One take, no cuts. At every boundary something survives and becomes the next thing:
 *   stage light's circle  -> the badge's punched hole        (events -> conferences)
 *   the light's hanging strap -> the lanyard                 (the fixture drops and becomes the clip)
 *   the lanyard's print   -> a dashed flight path            (MICE)
 *   the paper plane       -> the cursor; the path -> its trail (websites & apps)
 *   the cursor's trail    -> the PhE strokes; the browser's three dots -> the PhE dots
 */
export const FPS = 30;
export const BPM = 120;
export const DURATION = 540;
const B = (n: number) => Math.round(n * 15);

export const T = {
  lightOn: 6, // bulb strikes (two-frame flicker)
  lightOff: B(3), // 45: the light goes out, the circle stays: it was a hole
  strike: B(3) + 2, // set strikes: audience, lectern, stage front drop away
  trussOff: [50, 62] as [number, number],
  strapUp: [52, 60] as [number, number],
  fixtureFall: 60,
  clip: B(5), // 75: the fixture lands in the hole as the lanyard clip
  pull: [79, 112] as [number, number], // camera pulls back: the backdrop is a delegate badge
  badgeText: 90,
  release: B(8), // 120: the clip lets go; the badge folds into a paper plane
  foldL: [122, 134] as [number, number],
  foldR: [128, 140] as [number, number],
  dart: [139, 155] as [number, number],
  launch: 157, // the plane zips up the lanyard, turning it into a dashed flight path
  whip: [156, 190] as [number, number],
  globe: [194, 240] as [number, number],
  miceLabel: 246,
  toGlobe: [222, 254] as [number, number],
  land: B(17), // 255: plane touches down
  window: [258, 288] as [number, number],
  fold: [264, 280] as [number, number], // plane folds into the cursor
  url: [274, 294] as [number, number],
  webLabel: 282,
  press: 294,
  scroll: [297, 331] as [number, number],
  draw0: 330,
  windowOff: [400, 426] as [number, number],
  dots: [B(28), B(28.5), B(29)] as [number, number, number], // 420, 428, 435
  dotHop: 20, // frames each toolbar dot is in the air
  toFinal: [396, 440] as [number, number],
  word: 437,
  tag: 442,
  urlEnd: 450,
  end: DURATION,
};

/** cursor drawing schedule (absolute frames): [start, end] per move. pen-up moves are "up:*". */
export const DRAW: Array<{ id: string; f: [number, number] }> = [
  { id: "up:P", f: [330, 341] },
  { id: "P", f: [341, 361] },
  { id: "up:h-stem", f: [361, 366] },
  { id: "h-stem", f: [366, 374] },
  { id: "up:h-arch", f: [374, 377] },
  { id: "h-arch", f: [377, 387] },
  { id: "up:E-top", f: [387, 391] },
  { id: "E-top", f: [391, 397] },
  { id: "up:E-bowl", f: [397, 400] },
  { id: "E-bowl", f: [400, 412] },
  { id: "out", f: [412, 422] },
];

/** Sound cues (seconds) for score.py. */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  const c: Array<Record<string, unknown>> = [
    { t: s(T.lightOn), kind: "switch", v: 0.9, pan: 0 },
    { t: s(T.lightOn + 2), kind: "buzz", dur: 1.3, v: 0.35, pan: 0 },
    { t: s(T.lightOff), kind: "switch", v: 1, pan: 0.05 },
    { t: s(T.strike), kind: "fall", v: 0.5, pan: -0.2 },
    { t: s(T.strike + 6), kind: "fall", v: 0.45, pan: 0.2 },
    { t: s(T.strapUp[0]), kind: "zip", dur: 0.28, v: 0.55, pan: 0 },
    { t: s(T.fixtureFall), kind: "whoosh", dur: 0.5, v: 0.4, pan: 0 },
    { t: s(T.clip), kind: "clip", v: 1, pan: 0 },
    { t: s(T.pull[0]), kind: "whoosh", dur: 1.0, v: 0.45, pan: 0 },
    { t: s(T.badgeText), kind: "rise", dur: 0.35, v: 0.3, pan: 0 },
    { t: s(T.release), kind: "clip", v: 0.6, pan: 0.1 },
    { t: s(T.foldL[0]), kind: "paper", dur: 0.4, v: 0.8, pan: -0.3 },
    { t: s(T.foldR[0]), kind: "paper", dur: 0.4, v: 0.8, pan: 0.3 },
    { t: s(T.dart[0]), kind: "paper", dur: 0.5, v: 0.9, pan: 0 },
    { t: s(T.launch - 3), kind: "whoosh", dur: 0.8, v: 0.75, pan: -0.1 },
    { t: s(T.launch), kind: "zip", dur: 0.9, v: 0.5, pan: 0 },
    { t: s(T.launch + 6), kind: "plane", dur: 3.2, v: 0.45, pan: 0 },
    { t: s(T.globe[0]), kind: "draw", dur: 1.6, v: 0.35, pan: -0.2 },
    { t: s(T.miceLabel), kind: "rise", dur: 0.35, v: 0.3, pan: 0.1 },
    { t: s(T.land), kind: "touch", v: 0.9, pan: 0.25 },
    { t: s(T.window[0]), kind: "draw", dur: 0.9, v: 0.45, pan: -0.3 },
    { t: s(T.fold[0]), kind: "fold", v: 0.8, pan: 0.2 },
    { t: s(T.press), kind: "mouse", v: 1, pan: 0.15 },
    { t: s(T.scroll[0]), kind: "scroll", dur: 0.9, v: 0.5, pan: 0 },
    { t: s(T.webLabel), kind: "rise", dur: 0.35, v: 0.25, pan: -0.1 },
  ];
  // URL typed: one key per character
  const url = "purplehatevents.in";
  for (let i = 0; i < url.length; i++) c.push({ t: s(T.url[0] + (i * (T.url[1] - T.url[0])) / url.length), kind: "key", v: 0.5 + 0.25 * ((i * 7) % 3) / 2, pan: 0.1 });
  // the cursor draws the mark (pen-down strokes get the pencil hush; pen-up moves a tiny click)
  for (const d of DRAW) {
    if (d.id === "out") continue;
    if (d.id.startsWith("up:")) c.push({ t: s(d.f[0]), kind: "tick", v: 0.35, pan: -0.1 });
    else c.push({ t: s(d.f[0]), kind: "pen", dur: (d.f[1] - d.f[0]) / FPS, v: 0.85, pan: -0.25 + 0.12 * c.length % 0.5 });
  }
  c.push({ t: s(T.windowOff[0]), kind: "draw", dur: 0.8, v: 0.3, pan: 0.3 });
  T.dots.forEach((f, i) => c.push({ t: s(f), kind: "land", v: 1, pan: -0.35 + 0.35 * i, note: [0, 2, 4][i] }));
  c.push({ t: s(T.tag), kind: "rise", dur: 0.4, v: 0.4, pan: 0 });
  c.push({ t: s(T.dots[2] + 3), kind: "sign", v: 0.8, pan: 0 });
  return { name: "phe-medium-onetake", duration: DURATION / FPS, bpm: BPM, fps: FPS, key: "F", cues: c };
}
