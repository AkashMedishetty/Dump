import * as THREE from "three";
import { ACTS } from "./acts";
import type { CamKey, Cue } from "./acts/types";

export type { Cue } from "./acts/types";

// The film's clock. Camera keys are interpolated with non-uniform Catmull-Rom in time (C1: no speed jumps at
// keys) and ease from rest at the first and last key. Everything is a pure function of time: frame-exact.
// 0–25 s is authored here; acts after the plaza (stages 3–5) bring their own keys, params and titles (acts/*).

// the camera aims below the subject so it sits in the upper-middle of the frame and the title has clear space
const CAM_BASE: CamKey[] = [
  { t: 0, pos: [-1.8, 1.2, 14.0], target: [0, 0.5, 0], fov: 30, aperture: 0.05 },
  { t: 2.4, pos: [-1.0, 1.35, 10.8], target: [0, 0.45, 0], fov: 32, aperture: 0.07 },
  { t: 4.0, pos: [0.3, 1.5, 9.0], target: [0, 0.4, 0], fov: 34, aperture: 0.08 },
  // Design & branding: swing right so the petals show their thickness, then drift back over the top
  { t: 5.8, pos: [1.6, 1.25, 7.6], target: [0, 0.55, 0], fov: 34, aperture: 0.07 },
  { t: 7.5, pos: [-0.9, 1.7, 7.9], target: [0, 0.5, 0], fov: 34, aperture: 0.06 },
  // Websites & apps: rise with the phone, then push straight into its screen as it floods to paper
  { t: 9.0, pos: [0.7, 1.9, 6.4], target: [0, 0.9, 0], fov: 34, aperture: 0.05 },
  { t: 10.2, pos: [0.15, 1.72, 4.6], target: [0, 1.3, 0], fov: 34, aperture: 0.04 },
  { t: 11.0, pos: [0.0, 1.55, 2.35], target: [0, 1.55, 0], fov: 34, aperture: 0.02 },
  { t: 11.6, pos: [0.0, 1.55, 2.3], target: [0, 1.55, 0], fov: 34, aperture: 0.02 },
];
const CAM: CamKey[] = (() => {
  const keys = [...CAM_BASE, ...ACTS.flatMap((a) => a.cam)].sort((a, b) => a.t - b.t);
  const last = keys[keys.length - 1];
  if (last.t < 45) keys.push({ ...last, t: 45 });
  return keys;
})();

export function sampleKeys<K extends { t: number }>(keys: K[], t: number, get: (k: K) => number[]): number[] {
  const n = keys.length;
  if (t <= keys[0].t) return get(keys[0]);
  if (t >= keys[n - 1].t) return get(keys[n - 1]);
  let i = 0;
  while (t > keys[i + 1].t) i++;
  const k0 = keys[Math.max(0, i - 1)];
  const k1 = keys[i];
  const k2 = keys[i + 1];
  const k3 = keys[Math.min(n - 1, i + 2)];
  const v0 = get(k0);
  const v1 = get(k1);
  const v2 = get(k2);
  const v3 = get(k3);
  const h = k2.t - k1.t;
  const u = (t - k1.t) / h;
  const slope = (a: number[], b: number[], ta: number, tb: number) => a.map((x, j) => (tb > ta ? (b[j] - x) / (tb - ta) : 0));
  const m1 = i === 0 ? v1.map(() => 0) : slope(v0, v2, k0.t, k2.t);
  const m2 = i + 2 >= n ? v2.map(() => 0) : slope(v1, v3, k1.t, k3.t);
  const u2 = u * u;
  const u3 = u2 * u;
  const h00 = 2 * u3 - 3 * u2 + 1;
  const h10 = u3 - 2 * u2 + u;
  const h01 = -2 * u3 + 3 * u2;
  const h11 = u3 - u2;
  return v1.map((x, j) => h00 * x + h10 * h * m1[j] + h01 * v2[j] + h11 * h * m2[j]);
}

export type Scene = {
  pos: THREE.Vector3;
  target: THREE.Vector3;
  fov: number;
  focus: number;
  aperture: number;
  grow: number;
  haze: number;
  fade: number;
  /** 0 the dot · 1 the mark and what it becomes · 2 the plaza and the show · 3–5 acts/* */
  stage: number;
  /** cleave, flatten, outer round, 45° turn */
  markA: THREE.Vector4;
  /** inner round, glass → ceramic, cards, liquid wobble */
  markB: THREE.Vector4;
  /** phone grow, UI build, turn, mark → app icon */
  phone: THREE.Vector4;
  /** dome rise, projection, crowd, spare */
  plaza: THREE.Vector4;
  /** stage rise, truss drop, beams, cue ribbon */
  show: THREE.Vector4;
  /** two vec4s per act after the plaza: uA3a, uA3b, uA4a, uA4b, uA5a, uA5b */
  acts: THREE.Vector4[];
  /** marching bound for stages 3+ (xyz centre, w radius) */
  bound: THREE.Vector4;
};

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const smoother = (x: number) => {
  const t = clamp01(x);
  return t * t * t * (t * (t * 6 - 15) + 10);
};
const span = (t: number, a: number, d: number) => smoother((t - a) / d);
const DOT = new THREE.Vector3(0, 1.05, 0);
const PHONE = new THREE.Vector3(0, 1.55, 0);
const PLAZA = new THREE.Vector3(0, 1.3, 0);
const WALL = new THREE.Vector3(0, 2.4, -0.6);
const S: Scene = {
  pos: new THREE.Vector3(),
  target: new THREE.Vector3(),
  fov: 0.6,
  focus: 10,
  aperture: 0.05,
  grow: 0,
  haze: 0.04,
  fade: 1,
  stage: 0,
  markA: new THREE.Vector4(),
  markB: new THREE.Vector4(0, 0, 0, 1),
  phone: new THREE.Vector4(),
  plaza: new THREE.Vector4(),
  show: new THREE.Vector4(),
  acts: Array.from({ length: 6 }, () => new THREE.Vector4()),
  bound: new THREE.Vector4(0, 1.2, 0, 1),
};
const _f = new THREE.Vector3();

/** Scene state at time t (s). `lab` frames the material test objects instead. */
export function sceneAt(t: number, lab: boolean): Scene {
  if (lab) {
    S.pos.set(0.6, 2.6, 11.5);
    S.target.set(0, 0.9, -0.3);
    S.fov = (50 * Math.PI) / 180;
    S.focus = S.pos.distanceTo(S.target);
    S.aperture = 0.03;
    S.grow = 1;
    S.haze = 0.04;
    S.fade = 1;
    S.stage = 0;
    S.markA.set(0, 0, 0, 0);
    S.markB.set(0, 0, 0, 1);
    S.phone.set(0, 0, 0, 0);
    S.plaza.set(0, 0, 0, 0);
    S.show.set(0, 0, 0, 0);
    S.acts.forEach((v) => v.set(0, 0, 0, 0));
    return S;
  }
  const p = sampleKeys(CAM, t, (k) => k.pos);
  const g = sampleKeys(CAM, t, (k) => k.target);
  const f = sampleKeys(CAM, t, (k) => [k.fov, k.aperture]);
  S.pos.set(p[0], p[1], p[2]);
  S.target.set(g[0], g[1], g[2]);
  S.fov = (f[0] * Math.PI) / 180;
  S.aperture = f[1];
  // focus rides from the dot to the phone, to the pavilion, to the LED wall
  _f.copy(DOT).lerp(PHONE, span(t, 7.4, 1.2)).lerp(PLAZA, span(t, 11.2, 1.4)).lerp(WALL, span(t, 18.4, 1.2));
  S.focus = S.pos.distanceTo(_f);
  // hook: a point of light in the dark swells into the liquid-glass dot
  S.grow = smoother((t - 0.6) / 2.4);
  // the beam's haze thins as the camera closes in on objects (dust would read as snow up close)
  S.haze = 0.022 + (0.006 - 0.022) * span(t, 5.0, 2.0);
  S.fade = smoother(t / 0.8);
  // Design & branding: the dot settles, cleaves into the v6 mark, the palette cards fly in (and out)
  S.stage = t >= 11.4 ? 2 : t >= 4.0 ? 1 : 0;
  S.markA.set(span(t, 4.0, 0.5), span(t, 4.3, 0.8), span(t, 5.0, 0.6), span(t, 5.3, 0.9));
  // (the orbiting palette cards are gone: one object at a time)
  S.markB.set(span(t, 5.7, 0.8), span(t, 4.4, 0.8), 0, 1 - span(t, 3.4, 0.6));
  // Websites & apps: the mark shrinks first, then the phone grows out of a line of light under it; the UI
  // builds; at 11 s the phone dissolves (its glass becomes the crowd's light)
  S.phone.set(
    span(t, 7.9, 0.8) * (1 - span(t, 11.0, 0.4)),
    span(t, 8.6, 1.7),
    0.22 * Math.sin((t - 8.0) * 0.7) * span(t, 7.9, 1.0) * (1 - span(t, 9.6, 0.9)),
    span(t, 7.4, 1.0),
  );
  // Brand activations → Experiential tech: the pavilion rises, the crowd gathers, the facets come alive;
  // at 18 s the pavilion sinks away for the set change
  // w: the screen floods to paper for the cut into the book
  S.plaza.set(0, 0, 0, span(t, 10.3, 0.5));
  // Production → Event management: the stage rises, the truss drops in; beams (z) and the cue ribbon (w)
  S.show.set(0, 0, 0, 0);
  // acts after the plaza
  ACTS.forEach((a, i) => a.params(t, S.acts[i * 2], S.acts[i * 2 + 1]));
  let active: (typeof ACTS)[number] | null = null;
  for (const a of ACTS) if (t >= a.start) active = a;
  if (active) {
    S.stage = active.stage;
    const b = active.bound(t);
    S.bound.set(b[0], b[1], b[2], b[3]);
    const fp = active.focus?.(t);
    if (fp) S.focus = S.pos.distanceTo(_f.set(fp[0], fp[1], fp[2]));
  }
  return S;
}

/** Overlay titles (v6 type system), lower third, inside the Reels safe zone. */
export const TITLES: Cue[] = [
  { at: 1.5, out: 3.6, lines: ["It starts with a dot."] },
  { at: 5.2, out: 7.2, lines: ["Design & branding"], sub: "Identity · key art · print · wayfinding" },
  { at: 8.2, out: 9.55, lines: ["Websites, apps", "& software"], sub: "Custom platforms · registration · check-in" },
];
