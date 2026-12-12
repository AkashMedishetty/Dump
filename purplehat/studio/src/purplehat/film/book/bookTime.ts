import { sampleKeys } from "../timeline";
import { clamp, ease, lerp, smootherstep } from "./util";

/**
 * The final film's clock (0–43.75 s in the book; the lockup follows). Cut to 96 BPM: a beat is 0.625 s, a bar 2.5 s,
 * turns and pops land on downbeats. One day at the desk: morning (the dot, the cover, branding, web) → afternoon
 * (conferences, MICE) → golden hour (the activation) → dusk (the projection) → night under the desk lamp (the show,
 * the awards) → the flip back, the cover shuts, the full stop glows.
 */
export const BEAT = 0.625;
export const T = {
  tap: 0.625,
  open: [3.125, 4.375] as const,
  tag: [4.0, 5.0] as const,
  turns: [
    [5.625, 6.875],
    [9.375, 10.625],
    [13.125, 14.375],
    [16.875, 18.125],
    [20.625, 21.875],
    [28.125, 29.375],
    [35.0, 36.25],
  ] as const,
  fan: [7.1, 8.4] as const,
  site: [10.6, 13.0] as const,
  scan: [11.4, 13.0] as const,
  pull: [15.0, 16.2] as const,
  globe: [18.0, 19.2] as const,
  arcs: [18.8, 20.6] as const,
  dusk: [23.8, 24.6] as const,
  proj: [24.4, 28.0] as const,
  led: [29.2, 30.0] as const,
  go: [31.75, 32.45] as const,
  show: [32.35, 32.95] as const,
  award: [36.6, 39.2] as const,
  flip0: 39.375, // the flip back: leaf 6 first, one every eighth note
  close: [41.45, 42.25] as const,
  glow: [42.35, 43.25] as const,
  end: 43.75,
};
/** the flip back: leaf k turns home over [start, start + 0.62] */
const back = (k: number): [number, number] => {
  const a = T.flip0 + (6 - k) * (BEAT / 2);
  return [a, a + 0.4];
};

const sp = (t: number, a: number, b: number) => smootherstep(a, b, t);
const win = (t: number, [a, b]: readonly [number, number]) => clamp((t - a) / (b - a));

type CamKey = { t: number; tgt: [number, number, number]; el: number; az: number; d: number; fov: number; f: [number, number, number]; fr: number };
const K = (t: number, tgt: [number, number, number], el: number, az: number, d: number, f: [number, number, number], fr = 30, fov = 38): CamKey => ({
  t,
  tgt,
  el,
  az,
  d,
  fov,
  f,
  fr,
});
/** the full stop on the closed cover (approximate; the renderer locks onto the exact point) */
export const LABEL_DOT: [number, number, number] = [3.95, 2.61, -2.02];
const LABEL: [number, number, number] = [0.9, 2.6, -2.2];
const GO_AT: [number, number, number] = [-26.6, 1.7, 3.2];
const CAM: CamKey[] = [
  // the hook: macro on the label, the pencil taps; then the long pull back to the book on the desk
  K(0.0, LABEL_DOT, 1.22, 0.4, 3.0, LABEL_DOT, 0.8, 34),
  K(0.8, LABEL_DOT, 1.24, 0.38, 3.3, LABEL_DOT, 0.9, 34),
  K(2.9, [1.2, 1.6, 2.4], 1.12, 0.12, 88, LABEL, 30, 38),
  // the cover opens on the beat; the letters stand in the morning sun
  K(3.7, [-0.6, 2.0, 4.2], 0.82, 0.12, 76, [0, 3, 0], 36),
  K(4.9, [0.0, 3.0, 3.6], 0.5, 0.05, 62, [0, 4.4, 1.5], 40),
  K(5.6, [0.2, 2.8, 4.2], 0.52, 0.1, 64, [0, 4.4, 1.5], 40),
  // design & branding: the violet wall, the mark cut through it, the swatch fan
  K(7.0, [0.8, 4.8, 3.6], 0.4, 0.2, 64, [0.8, 5, -3], 36),
  K(9.2, [0.8, 5.0, 3.0], 0.34, -0.1, 58, [0.8, 5, -3], 36),
  // websites & apps: close on the screens
  K(10.8, [0.8, 4.4, 3.4], 0.4, -0.16, 56, [0.8, 4.5, -3], 34),
  K(13.0, [0.8, 4.6, 2.4], 0.34, 0.1, 50, [0.8, 4.5, -3], 34),
  // conferences
  K(14.6, [0.8, 3.2, 5.0], 0.62, 0.22, 74, [1, 2.4, 3.0], 34),
  K(16.8, [0.8, 3.0, 4.6], 0.58, 0.1, 70, [1, 2.4, 4.5], 30),
  // MICE
  K(18.3, [0.8, 5.6, 3.6], 0.4, -0.12, 60, [0.8, 8.4, -2.4], 30),
  K(20.6, [0.8, 5.8, 3.2], 0.36, -0.32, 58, [0.8, 8.4, -2.4], 30),
  // activations
  K(22.0, [0.8, 5.0, 4.6], 0.38, 0.2, 64, [0.8, 4, 2], 34),
  K(24.0, [0.8, 5.2, 4.0], 0.34, 0.3, 62, [0.8, 4, 0], 34),
  // experiential
  K(25.6, [0.8, 6.6, 2.6], 0.26, 0.12, 64, [0.8, 6, -6.8], 40),
  K(28.0, [0.6, 6.6, 2.8], 0.26, -0.1, 66, [0.8, 6, -6.8], 40),
  // production
  K(29.4, [0.8, 6.0, 4.0], 0.32, 0.0, 64, [0.8, 6.5, -8.2], 40),
  K(31.05, [0.8, 6.2, 3.2], 0.28, 0.14, 58, [0.8, 6.5, -8.2], 40),
  // event management: the cue sheet, the pencil circles GO …
  K(31.6, [-26.4, 1.7, 6.4], 0.98, 0.42, 44, GO_AT, 16),
  K(32.25, [-26.6, 1.7, 6.0], 1.02, 0.36, 40, GO_AT, 14),
  // … the show goes
  K(32.85, [0.8, 6.4, 3.0], 0.26, -0.06, 58, [0.8, 6.5, -8.2], 40),
  K(35.0, [0.8, 6.3, 3.2], 0.28, -0.16, 62, [0.8, 6.5, -8.2], 40),
  // corporate
  K(36.5, [0.8, 5.0, 3.0], 0.32, 0.14, 60, [0.8, 4.4, -4.3], 32),
  K(39.0, [0.8, 5.2, 1.6], 0.28, 0.06, 48, [0.8, 4.4, -4.3], 28),
  // the flip back: up and wide over both pages, every pop-up flashing past on the eighths
  K(39.7, [-6.0, 3.0, 2.0], 0.74, 0.06, 104, [-4, 4, 0], 70),
  K(41.3, [-5.0, 2.6, 1.6], 0.86, 0.04, 108, [-2, 3, 0], 70),
  // the cover shuts; down onto the full stop
  K(42.3, LABEL_DOT, 1.32, 0.1, 26, LABEL_DOT, 10, 36),
  K(43.3, LABEL_DOT, 1.5, 0.0, 7, LABEL_DOT, 3, 34),
  K(44.0, LABEL_DOT, 1.52, 0.0, 5.5, LABEL_DOT, 2.5, 34),
];

export type Light = { k: number; sun: number; el: number; az: number; sky: number; hemi: number; lamp: number; lampPool: number; lampT: [number, number, number]; exposure: number };
const L = (sun: number, k: number, el: number, az: number, sky: number, hemi: number, lamp = 0, lampPool = 19, lampT: [number, number, number] = [1, 0, 0.5], exposure = 1): Light => ({
  k,
  sun,
  el,
  az,
  sky,
  hemi,
  lamp,
  lampPool,
  lampT,
  exposure,
});
const MORNING = L(7.9, 5800, 0.4, -1.26, 7200, 0.74);
const AFTERNOON = L(7.6, 5900, 0.66, -2.5, 7400, 0.8);
const GOLDEN = L(6.6, 4300, 0.32, -2.1, 8200, 0.6);
const DUSK = L(0, 5200, 0.3, -2.1, 14000, 0.16, 0, 19, [1, 0, 0.5], 1.05);
const SHOWLAMP = L(0, 5200, 0.4, -2.5, 14000, 0.12, 0.7, 17, [0.8, 0, -1.5], 1.05);
const SHOWDARK = L(0, 5200, 0.4, -2.5, 14000, 0.09, 0.22, 17, [0.8, 0, -1.5], 1.05);
const CUE = L(0, 5200, 0.4, -2.5, 14000, 0.12, 0.75, 12, [-26.6, 0, 3.2], 1.05);
const GALA = L(0, 5200, 0.4, -2.5, 14000, 0.11, 1, 8.5, [0.8, 2, -4.3], 1.05);
const FLIP = L(0, 5200, 0.4, -2.5, 14000, 0.2, 1.25, 34, [-6, 0, 0], 1.12);
const LAST = L(0, 5200, 0.4, -2.5, 14000, 0.12, 1, 13, [4, 0, -2], 1.05);
const LIGHTS: [number, Light][] = [
  [0, MORNING],
  [13.2, MORNING],
  [14.6, AFTERNOON],
  [20.4, AFTERNOON],
  [22.2, GOLDEN],
  [T.dusk[0], GOLDEN],
  [T.dusk[1], DUSK],
  [28.2, DUSK],
  [29.4, SHOWLAMP],
  [31.2, SHOWLAMP],
  [31.6, CUE],
  [32.3, CUE],
  [32.6, SHOWDARK],
  [35.1, SHOWDARK],
  [36.3, GALA],
  [39.2, GALA],
  [39.7, FLIP],
  [41.5, FLIP],
  [42.3, LAST],
];

function lightAt(t: number): Light {
  let i = 0;
  while (i < LIGHTS.length - 1 && t >= LIGHTS[i + 1][0]) i++;
  const [t0, a] = LIGHTS[i];
  const [t1, b] = LIGHTS[Math.min(i + 1, LIGHTS.length - 1)];
  const u = t1 > t0 ? ease.inOutSine(clamp((t - t0) / (t1 - t0))) : 0;
  const m = (x: number, y: number) => lerp(x, y, u);
  return {
    k: m(a.k, b.k),
    sun: m(a.sun, b.sun),
    el: m(a.el, b.el),
    az: m(a.az, b.az),
    sky: m(a.sky, b.sky),
    hemi: m(a.hemi, b.hemi),
    lamp: m(a.lamp, b.lamp),
    lampPool: m(a.lampPool, b.lampPool),
    lampT: [m(a.lampT[0], b.lampT[0]), m(a.lampT[1], b.lampT[1]), m(a.lampT[2], b.lampT[2])],
    exposure: m(a.exposure, b.exposure),
  };
}

export type BookState = {
  cam: { tgt: number[]; el: number; az: number; d: number; fov: number; f: number[]; fr: number };
  /** 0 → 1: how much the camera locks onto the exact full stop (the hook and the end) */
  lockDot: number;
  open: number;
  tagUp: number;
  tagFold: number;
  turns: number[];
  fold: number[];
  rise: number[];
  pull: number;
  fan: number;
  site: [number, number];
  globe: [number, number];
  pav: [number, number];
  stage: [number, number];
  gala: [number, number];
  go: number;
  /** pencil: mode, how far from rest (0) to held (1), and the mode's own progress */
  pencil: { mode: "rest" | "hook" | "go"; k: number; w: number };
  tapped: boolean;
  glow: number;
  /** camera impacts on the big hits: a fov punch and a shake */
  punch: number;
  shake: number;
  light: Light;
};

/** impacts: the tap, the cover landing, GO, the slam — [time, punch, shake] */
const HITS: [number, number, number][] = [
  [0.625, 0.35, 0],
  [4.375, 0.45, 0.2],
  [32.5, 1.0, 1.0],
  [42.22, 0.8, 0.7],
];
const impact = (t: number, t0: number) => (t < t0 ? Math.exp(-(((t - t0) * 40) ** 2)) : Math.exp(-(t - t0) * 7));

export function bookAt(t: number): BookState {
  // distance is interpolated in log space: the pull back from macro to the desk reads as one even move
  const c = sampleKeys(CAM, t, (k) => [...k.tgt, k.el, k.az, Math.log(k.d), k.fov, ...k.f, k.fr]);
  c[5] = Math.exp(c[5]);
  // low three-quarter shots look a little lower so the book rides above the titles (lower third)
  c[1] -= 2.3 * smootherstep(0.95, 0.6, c[3]) * smootherstep(5.0, 5.8, t) * (1 - smootherstep(39.2, 39.8, t));
  const turns = T.turns.map((w, k) => win(t, w) - win(t, back(k)));
  const N = 8;
  const fold = Array.from({ length: N }, (_, s) => (s < 7 ? clamp(turns[s] / 0.16) : 0));
  const rise = Array.from({ length: N }, (_, s) => (s === 0 ? 1 : clamp((turns[s - 1] - 0.45) / 0.55)) * (1 - fold[s]));
  let pencil: BookState["pencil"] = { mode: "rest", k: 0, w: 0 };
  if (t < 2.4) pencil = { mode: "hook", k: 1 - sp(t, 0.95, 2.3), w: t };
  else if (t > 31.1 && t < 33.2) pencil = { mode: "go", k: sp(t, 31.1, 31.75) * (1 - sp(t, 32.5, 33.15)), w: win(t, T.go) };
  return {
    cam: { tgt: c.slice(0, 3), el: c[3], az: c[4], d: c[5], fov: c[6], f: c.slice(7, 10), fr: c[10] },
    lockDot: t < 3 ? 1 - sp(t, 0.9, 2.6) : sp(t, 41.9, 42.6),
    open: win(t, T.open) * (1 - win(t, T.close)),
    tagUp: win(t, T.tag),
    tagFold: sp(t, 41.2, 41.65),
    turns,
    fold,
    rise,
    pull: sp(t, T.pull[0], T.pull[1]),
    fan: win(t, T.fan),
    site: [win(t, T.site), win(t, T.scan)],
    globe: [sp(t, T.globe[0], T.globe[1]), win(t, T.arcs)],
    pav: [win(t, T.proj), sp(t, T.proj[0] - 0.2, T.proj[0] + 0.5)],
    stage: [sp(t, T.led[0], T.led[1]), sp(t, T.show[0], T.show[1])],
    gala: [win(t, T.award), sp(t, 35.9, 37.0)],
    go: win(t, T.go),
    pencil,
    tapped: t >= T.tap,
    glow: win(t, T.glow),
    punch: HITS.reduce((acc, [t0, p]) => acc + p * impact(t, t0), 0),
    shake: HITS.reduce((acc, [t0, , k]) => acc + k * impact(t, t0), 0),
    light: lightAt(t),
  };
}
