import * as THREE from "three";
import { ACT_PARTICLES } from "./acts";

// Particles are drawn once per sample, right after the raymarch pass of that sample, with the same
// thin-lens camera and the same linear depth (z / 100), so the scene occludes them exactly and they pick up
// the same DOF, motion blur and AA from the accumulation. Positions are analytic in time: frame-exact.
// Roles: before 11 s, dust in the key beam and sparks round the dot; from 11 s, the phone's glass
// shatters and every particle flies to its place in a crowd of light-people around the pavilion.
export const PARTICLE_VERT = /* glsl */ `
attribute vec4 aSeed;
uniform vec2 uRes;
uniform float uTime;
uniform vec3 uCamPos;
uniform vec3 uCamTarget;
uniform float uFov;
uniform vec2 uLens;
uniform float uAperture;
uniform float uFocus;
uniform float uGrow;
uniform float uHaze;
uniform vec4 uMarkA;
uniform vec4 uPlaza;
uniform float uStage;
uniform vec4 uShow;
uniform vec4 uA3a;
uniform vec4 uA3b;
uniform vec4 uA4a;
uniform vec4 uA4b;
uniform vec4 uA5a;
uniform vec4 uA5b;
varying vec3 vCol;
varying float vAmp;

#define LILAC vec3(0.658, 0.571, 1.0)
#define VIOLET vec3(0.102, 0.026, 0.791)
#define WARM vec3(1.0, 0.94, 0.86)
#define PI 3.14159265
const vec3 DOTC = vec3(0.0, 1.05, 0.0);
const vec3 KEY = vec3(-3.2, 5.6, 2.8);
const vec3 PHONE_C = vec3(0.0, 1.55, 0.0);
const float SHATTER = 11.0;
const float PEOPLE = 940.0;

float h1(float n) { return fract(sin(n * 12.9898) * 43758.5453); }

// dust in the air: drifts slowly and only really shows where the key beam catches it
vec3 dust(vec4 s, float t) {
  vec3 p = vec3(mix(-7.0, 7.0, s.x), mix(0.1, 6.5, s.y), mix(-8.0, 6.0, s.z));
  float ph = s.w * 6.2831;
  return p + vec3(sin(t * 0.13 + ph) * 0.35, sin(t * 0.09 + ph * 1.7) * 0.25 + t * 0.015, cos(t * 0.11 + ph * 0.6) * 0.35);
}
// sparks: lilac motes on tilted orbits around the dot, released as it swells; they burst outward and fade
// the moment the dot cleaves into the mark
vec3 spark(vec4 s, float t) {
  float r = mix(1.5, 3.2, s.x * s.x) * mix(0.05, 1.0, uGrow) * (1.0 + 2.5 * uMarkA.x);
  float th = s.y * 6.2831 + t * (0.18 + 0.32 * s.z) * (s.w > 0.5 ? 1.0 : -1.0);
  vec3 ax = normalize(vec3(s.z - 0.5, 1.2, s.w - 0.5));
  vec3 a = normalize(cross(ax, vec3(1.0, 0.0, 0.0)));
  vec3 b = cross(ax, a);
  return DOTC + r * (cos(th) * a + sin(th) * b);
}

// the crowd: ~250 people in seven rows on an arc in front of the pavilion (±2 rad round +z, 0.7 m apart),
// ~240 points each so every silhouette reads. They face the dome and sway; a third cheer on the beat; some
// flash a phone.
vec3 crowd(vec4 s, out float flash, out float ang) {
  float total = 0.0;
  for (int k = 0; k < 5; k++) total += floor(4.0 * (3.8 + 0.8 * float(k)) / 0.7);
  float idx = floor(s.x * total);
  float row = 0.0;
  float cnt = 1.0;
  for (int k = 0; k < 5; k++) {
    cnt = floor(4.0 * (3.8 + 0.8 * float(k)) / 0.7);
    if (idx < cnt) {
      row = float(k);
      break;
    }
    idx -= cnt;
  }
  float pid = row * 97.0 + idx;
  ang = -2.0 + (idx + 0.5 + (h1(pid + 0.37) - 0.5) * 0.6) * (4.0 / cnt);
  float rad = 3.8 + 0.8 * row + (h1(pid + 1.91) - 0.5) * 0.35;
  float hgt = mix(1.55, 1.85, h1(pid + 2.53));
  bool cheer = h1(pid + 3.17) > 0.62 && uTime > 13.2;
  float beat = abs(sin((uTime - 13.2) * PI * 2.0 + h1(pid + 4.1) * 1.5));
  float u = s.y;
  float r1 = s.z * 2.0 * PI;
  float r2 = s.w;
  vec3 l;
  if (u < 0.16) {
    float cz = r2 * 2.0 - 1.0;
    float sz = sqrt(1.0 - cz * cz);
    l = vec3(cos(r1) * sz, cz, sin(r1) * sz) * 0.105 + vec3(0.0, hgt - 0.12, 0.0);
  } else if (u < 0.56) {
    float y = mix(0.92, hgt - 0.28, r2);
    float w = mix(0.13, 0.19, smoothstep(0.92, hgt - 0.35, y));
    l = vec3(cos(r1) * w, y, sin(r1) * 0.1);
  } else if (u < 0.86) {
    float side = fract(u * 37.0) > 0.5 ? 1.0 : -1.0;
    l = vec3(side * 0.08 + cos(r1) * 0.045, r2 * 0.92, sin(r1) * 0.045);
  } else {
    float side = fract(u * 53.0) > 0.5 ? 1.0 : -1.0;
    float y = cheer ? mix(hgt - 0.25, hgt + 0.32 + 0.06 * beat, r2) : mix(hgt - 0.3, 0.8, r2);
    float x = cheer ? side * mix(0.2, 0.28, r2) : side * 0.23;
    l = vec3(x + cos(r1) * 0.03, y, sin(r1) * 0.03);
  }
  l.x += sin(uTime * 1.6 + pid) * 0.025 * (l.y / hgt);
  l.y += cheer ? 0.05 * beat : 0.0;
  float fa = ang + PI;
  vec3 lr = vec3(l.x * cos(fa) + l.z * sin(fa), l.y, -l.x * sin(fa) + l.z * cos(fa));
  flash = step(0.992, h1(pid * 1.7 + floor(uTime * 9.0))) * step(13.0, uTime) * step(u, 0.03);
  return vec3(sin(ang) * rad, 0.0, cos(ang) * rad) + lr;
}

// ── act particles (stages 3, 4, 5): acts/*.ts ──
${ACT_PARTICLES}

void main() {
  vec4 s = aSeed;
  vec3 P;
  float wsize;
  if (uStage > 2.5) {
    bool used;
    if (uStage < 3.5) used = particlesS3(s, uTime, P, vCol, vAmp, wsize);
    else if (uStage < 4.5) used = particlesS4(s, uTime, P, vCol, vAmp, wsize);
    else used = particlesS5(s, uTime, P, vCol, vAmp, wsize);
    if (!used) vAmp = 0.0;
  } else if (uTime >= SHATTER) {
    // the phone's glass shatters from the middle out; each shard of light arcs up and lands in the crowd
    float flash;
    float ang;
    vec3 T = crowd(s, flash, ang);
    vec2 g = vec2(h1(s.x * 91.7 + s.y), h1(s.y * 53.1 + s.z)) - 0.5;
    vec3 S0 = PHONE_C + vec3(g.x * 1.1, g.y * 2.2, 0.07);
    float delay = length(g) * 0.35 + h1(s.w * 77.0) * 0.12;
    float fu = clamp((uTime - SHATTER - delay) / mix(1.3, 1.9, h1(s.z * 41.0 + s.x)), 0.0, 1.0);
    float air = sin(PI * fu);
    P = mix(S0, T, fu * fu * (3.0 - 2.0 * fu));
    P.y += air * mix(2.2, 4.2, h1(s.x * 13.3));
    P += vec3(sin(fu * 9.0 + s.y * 30.0), 0.0, cos(fu * 7.0 + s.z * 30.0)) * 0.25 * air;
    vec3 proj = mix(VIOLET * 2.0, LILAC, 0.5 + 0.5 * sin(uTime * 2.4 - atan(T.x, T.z) * 2.0));
    vec3 base = mix(LILAC, WARM, 0.45 * exp(-ang * ang * 2.0) * uPlaza.x);
    vCol = mix(mix(base, proj, uPlaza.y), vec3(1.0), 0.3 * air + flash);
    vAmp = (0.45 + 0.6 * air) * (fu > 0.0 ? 1.0 : 0.6) + flash * 10.0;
    // the shards land into the solid people and go out; a few stay on as phone lights
    vAmp *= s.y < 0.03 ? 1.0 : 1.0 - smoothstep(0.85, 1.0, fu);
    // a quarter of the particles are enough shards; the rest stay dark
    if (s.y >= 0.03 && fract(s.z * 7.7) > 0.25) vAmp = 0.0;
    wsize = mix(0.011, 0.017, air);
  } else {
    // ~3% sparks; the rest is dust, and only a little under half of it catches the beam
    bool isSpark = fract(s.w * 7.13) < 0.03;
    P = isSpark ? spark(s, uTime) : dust(s, uTime);
    if (isSpark) {
      vCol = LILAC;
      float tw = 0.5 + 0.5 * sin(uTime * 3.1 + s.y * 40.0);
      vAmp = 5.0 * smoothstep(0.35, 0.95, uGrow) * tw * tw * (1.0 - uMarkA.x);
    } else {
      float cone = smoothstep(0.955, 0.99, dot(normalize(P - KEY), normalize(DOTC - KEY)));
      vCol = WARM;
      float hz = uHaze / 0.04;
      vAmp = 1.6 * cone * hz * hz * hz * step(0.55, fract(s.x * 13.7));
    }
    wsize = isSpark ? 0.014 : 0.007;
  }
  vec3 fw = normalize(uCamTarget - uCamPos);
  vec3 rt = normalize(cross(fw, vec3(0.0, 1.0, 0.0)));
  vec3 up = cross(rt, fw);
  vec3 d = P - uCamPos;
  float z = dot(d, fw);
  if (z < 0.2 || vAmp < 1e-4) {
    gl_Position = vec4(0.0, 0.0, 2.0, 1.0);
    gl_PointSize = 0.0;
    return;
  }
  // motes right in front of the lens fade instead of smearing across the frame
  vAmp *= smoothstep(1.5, 3.5, z);
  // thin lens: this sample's lens offset shifts the point by aperture × (1/focus − 1/z)
  float th = tan(uFov * 0.5);
  float k = 1.0 / uFocus - 1.0 / z;
  vec2 L = uLens * uAperture;
  vec2 sc = vec2(dot(d, rt) / z + L.x * k, dot(d, up) / z + L.y * k);
  float ppu = uRes.y / (2.0 * th);
  float size = max(wsize * mix(0.6, 1.4, s.x) / z * ppu, 1.2);
  // grow the sprite by the circle of confusion so 8 lens samples blend into one smooth bokeh disc;
  // very large discs (motes right at the lens) fade out rather than blotting the frame
  float diam = size + abs(uAperture * k) * ppu * 1.8;
  vAmp *= (size * size) / (diam * diam) * smoothstep(90.0, 25.0, diam);
  gl_PointSize = diam;
  gl_Position = vec4(sc.x / (th * uRes.x / uRes.y), sc.y / th, clamp(z / 100.0, 0.0, 1.0) * 2.0 - 1.0, 1.0);
}
`;

export const PARTICLE_FRAG = /* glsl */ `
uniform float uWeight;
varying vec3 vCol;
varying float vAmp;
void main() {
  vec2 q = gl_PointCoord * 2.0 - 1.0;
  float r2 = dot(q, q);
  if (r2 > 1.0) discard;
  gl_FragColor = vec4(vCol * vAmp * uWeight * (1.0 - r2) * (1.0 - r2), 1.0);
}
`;

/** n particles with deterministic seeds (mulberry32). */
export function particleGeometry(n: number, seed = 7) {
  let s = seed >>> 0;
  const rnd = () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const seeds = new Float32Array(n * 4);
  for (let i = 0; i < n * 4; i++) seeds[i] = rnd();
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  g.setAttribute("aSeed", new THREE.BufferAttribute(seeds, 4));
  return g;
}
