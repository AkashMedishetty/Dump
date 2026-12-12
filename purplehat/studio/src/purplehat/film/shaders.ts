import { ACT_MAP, ACT_SHADE } from "./acts";

// Raymarched scene for "It starts with a dot." One sample per draw; the renderer accumulates 8 samples
// (sub-pixel, lens, shutter and spectral band jitter) → real DOF, motion blur, AA and glass dispersion.
export const VERT = /* glsl */ `
varying vec2 vUv;
void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }
`;

export const DISPLAY_FRAG = /* glsl */ `
uniform sampler2D tAccum;
uniform float uFade;
varying vec2 vUv;
void main() { gl_FragColor = texture2D(tAccum, vUv) * uFade; }
`;

export const SCENE_FRAG = /* glsl */ `
varying vec2 vUv;
uniform vec2 uRes;
uniform float uTime;
uniform vec3 uCamPos;
uniform vec3 uCamTarget;
uniform float uFov;
uniform vec2 uJitter;
uniform vec2 uLens;
uniform float uAperture;
uniform float uFocus;
uniform float uWeight;
uniform float uSeed;
uniform float uGrow;
uniform vec3 uBand;
uniform float uIor;
uniform float uHaze;
uniform float uLab;
uniform float uStage;  // 0 the dot · 1 the mark and what it becomes · 2 the plaza
uniform vec4 uMarkA;   // cleave, flatten, outer round, 45° turn
uniform vec4 uMarkB;   // inner round, glass → ceramic, cards, liquid wobble
uniform vec4 uPhone;   // phone grow, UI build, turn, mark → app icon
uniform vec4 uPlaza;   // dome rise, projection, crowd, spare
uniform vec4 uShow;    // stage rise, truss drop, beams, cue ribbon
uniform vec4 uA3a;     // acts after the plaza own two vec4s each (see AGENTS.md)
uniform vec4 uA3b;
uniform vec4 uA4a;
uniform vec4 uA4b;
uniform vec4 uA5a;
uniform vec4 uA5b;
uniform vec4 uBound;   // xyz centre, w radius: the marching bound for stages 3+

#define LILAC vec3(0.658, 0.571, 1.0)
#define VIOLET vec3(0.102, 0.026, 0.791)
#define WARM vec3(1.0, 0.94, 0.86)
#define COOL vec3(0.88, 0.92, 1.0)
#define M_GLASS 1.0
#define M_CERAMIC 2.0
#define M_GOLD 3.0
#define M_PAPER 4.0
#define M_EMIT 5.0
#define M_ACCENT 6.0
#define M_VIOLET 7.0
#define M_INK 8.0
#define M_PHONE 9.0
#define M_DOME 10.0
const vec3 DOTC = vec3(0.0, 1.05, 0.0);
const vec3 KEY = vec3(-3.2, 5.6, 2.8);
const vec3 RIM = vec3(3.1, 2.0, -3.2);
const vec3 VRIM = vec3(-3.4, 1.7, -2.8);
const vec3 LAB_C = vec3(0.0, 1.0, -0.4);
const vec3 PHONE_C = vec3(0.0, 1.55, 0.0);
const vec3 ICON_OFF = vec3(-0.3, 0.86, 0.075);
const float DOME_R = 2.6;
const vec3 PLAZA_C = vec3(0.0, 1.3, 0.0);

float hash(float n) { return fract(sin(n) * 43758.5453123); }
float hash2(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float dotR() { return mix(0.015, 1.0, uGrow); }
float coreGlow() { return mix(7.0, 1.3, uGrow); }
mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
float sdRoundBox(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0) - r; }
float rbox(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
vec2 opU(vec2 a, vec2 b) { return a.x < b.x ? a : b; }

// where the lilac light lives: the dot, then the mark, then the app icon on the phone (none on the plaza)
vec3 glowC() { return uStage > 0.5 ? mix(DOTC, PHONE_C + ICON_OFF, uPhone.w) : DOTC; }
float glowK() { return uStage > 1.5 ? 0.0 : coreGlow() * mix(1.0, 0.3, uPhone.w); }
vec3 toPhone(vec3 p) {
  vec3 q = p - PHONE_C;
  q.xz = rot(uPhone.z) * q.xz;
  return q;
}

// the dot: liquid glass, a slow low-frequency wobble that settles before it cleaves
float sdGlass(vec3 p) {
  vec3 q = p - DOTC;
  float r = dotR();
  float t = uTime;
  float w = 0.012 * sin(2.2 * q.x + 1.1 * t) * sin(1.9 * q.y - 0.8 * t + 1.3) * sin(2.4 * q.z + 0.7 * t)
          + 0.006 * sin(3.1 * (q.x + q.y + q.z) + 1.7 * t);
  return length(q) - r + w * r * uMarkB.w;
}

// the v6 mark: the sphere cleaves into quarters, they flatten into tiles, outer corners round,
// the mark turns 45°, inner corners round into petals. Then it shrinks onto the phone as its app icon.
vec2 sdMark(vec3 p) {
  float sc = mix(1.0, 0.16, uPhone.w);
  vec3 pp = uPhone.w > 0.0 ? mix(p, toPhone(p) + PHONE_C, uPhone.w) : p;
  vec3 q = (pp - mix(DOTC, PHONE_C + ICON_OFF, uPhone.w)) / sc;
  q.xy = rot(uMarkA.w * 0.7853982) * q.xy;
  float g = 0.12 * uMarkA.x;
  vec2 m = abs(q.xy) - g * 0.5;
  float dq = max(length(vec3(m, q.z)) - 1.0, max(-m.x, -m.y));
  float s = 0.95;
  float ro = mix(s * 1.4143, s, uMarkA.z);
  float ri = mix(s * 1.4143, s, uMarkB.x);
  vec2 bq = abs(m - vec2(s * 0.5)) - vec2(s * 0.5);
  float dbox = length(max(bq, 0.0)) + min(max(bq.x, bq.y), 0.0);
  float d2 = max(dbox, max(length(m) - ro, length(m - vec2(s)) - ri));
  vec2 w = vec2(d2 + 0.05, abs(q.z) - 0.16 + 0.05);
  float dt = min(max(w.x, w.y), 0.0) + length(max(w, 0.0)) - 0.05;
  return vec2(mix(dq, dt, uMarkA.y) * sc, (q.x > 0.0 && q.y > 0.0) ? M_ACCENT : M_CERAMIC);
}

// the brand palette: four cards (paper, violet, ink, lilac) fly in, orbit the mark, fly out
float cardsR() { return mix(6.0, 2.0, uMarkB.z); }
vec2 sdCards(vec3 p) {
  vec2 res = vec2(1e5, 0.0);
  if (uMarkB.z <= 0.0) return res;
  for (int i = 0; i < 4; i++) {
    float fi = float(i);
    float th = uTime * 0.55 + fi * 1.5708;
    float rad = cardsR();
    vec3 c = DOTC + vec3(cos(th) * rad, 0.35 * sin(th * 1.3 + fi) - 0.1, sin(th) * rad * 0.62);
    vec3 lp = p - c;
    lp.xz = rot(th + 1.5708) * lp.xz;
    lp.xy = rot(0.35 * sin(uTime * 0.8 + fi)) * lp.xy;
    float mat = i == 0 ? M_PAPER : (i == 1 ? M_VIOLET : (i == 2 ? M_INK : M_ACCENT));
    res = opU(res, vec2(sdRoundBox(lp, vec3(0.34, 0.48, 0.008), 0.006), mat));
  }
  return res;
}

// the phone: black glass slab that grows out of a line of light, corners rounding as it opens
float sdPhone(vec3 p) {
  if (uPhone.x <= 0.0) return 1e5;
  vec3 q = toPhone(p);
  vec2 b = vec2(0.56, max(1.12 * uPhone.x, 0.02));
  float r = 0.16 * min(1.0, uPhone.x * 3.0);
  vec2 d2 = abs(q.xy) - b + r;
  float dxy = length(max(d2, 0.0)) + min(max(d2.x, d2.y), 0.0) - r;
  vec2 w = vec2(dxy + 0.02, abs(q.z) - 0.05 + 0.02);
  return min(max(w.x, w.y), 0.0) + length(max(w, 0.0)) - 0.02;
}

// the pavilion: a faceted geodesic dome (4 rings of planes: 12, 10, 7, 1), hollow, with an arched entrance.
// It rises out of the floor; its facets are the projection-mapping canvas.
vec3 facetN(int ring, int seg) {
  float el = ring == 0 ? 0.18 : (ring == 1 ? 0.62 : (ring == 2 ? 1.05 : 1.5708));
  float cnt = ring == 0 ? 12.0 : (ring == 1 ? 10.0 : (ring == 2 ? 7.0 : 1.0));
  float az = (float(seg) + (ring == 1 ? 0.5 : (ring == 2 ? 0.25 : 0.0))) * 6.2831853 / cnt;
  return vec3(cos(el) * sin(az), sin(el), cos(el) * cos(az));
}
// x: plane distance (max over facets), y: facet id, z: the runner-up distance (for the seams)
vec3 domePlanes(vec3 p) {
  float d1 = -1e5;
  float d2 = -1e5;
  float fid = 0.0;
  for (int r = 0; r < 4; r++) {
    int cnt = r == 0 ? 12 : (r == 1 ? 10 : (r == 2 ? 7 : 1));
    for (int s = 0; s < 12; s++) {
      if (s >= cnt) break;
      float di = dot(p, facetN(r, s)) - DOME_R;
      if (di > d1) {
        d2 = d1;
        d1 = di;
        fid = float(r * 16 + s);
      } else if (di > d2) {
        d2 = di;
      }
    }
  }
  return vec3(d1, fid, d2);
}
vec3 domeLocal(vec3 p) { return p + vec3(0.0, (1.0 - uPlaza.x) * (DOME_R + 0.4), 0.0); }
float sdDome(vec3 p) {
  if (uPlaza.x <= 0.0) return 1e5;
  vec3 q = domeLocal(p);
  float shell = abs(domePlanes(q).x) - 0.05;
  // the arched entrance, facing the camera side (+z)
  float a2 = q.y < 1.05 ? abs(q.x) - 0.95 : length(vec2(q.x, q.y - 1.05)) - 0.95;
  return max(shell, -max(a2, 1.2 - q.z));
}

// the crowd: solid people by domain repetition on the front arc (7 rows 0.8 m apart from 3.8 m, 0.7 m apart
// along each row, ±2 rad round the door). Each rises out of the floor as the shards land; a third cheer.
#define M_CROWD 11.0
float smin(float a, float b, float k) {
  float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0);
  return mix(b, a, h) - k * h * (1.0 - h);
}
float sdRoundCone(vec3 p, float r1, float r2, float h) {
  float b = (r1 - r2) / h;
  float a = sqrt(1.0 - b * b);
  vec2 q = vec2(length(p.xz), p.y);
  float k = dot(q, vec2(-b, a));
  if (k < 0.0) return length(q) - r1;
  if (k > a * h) return length(q - vec2(0.0, h)) - r2;
  return dot(q, vec2(a, b)) - r1;
}
float sdCapsule(vec3 p, vec3 a, vec3 b, float r) {
  vec3 pa = p - a;
  vec3 ba = b - a;
  return length(pa - ba * clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0)) - r;
}
float personAt(vec3 p, float row, float c) {
  float R = 3.8 + 0.8 * row;
  float a = 0.7 / R;
  float pid = row * 131.0 + c;
  float th = c * a + (hash(pid * 1.3) - 0.5) * a * 0.5;
  if (abs(th) > 2.0) return 1e5;
  float rise = clamp((uPlaza.z * 1.6 - 0.3 - hash(pid * 3.7) * 0.6) / 0.35, 0.0, 1.0);
  // for the show the audience closes in front of the stage: the far sides of the arc step away
  rise *= 1.0 - smoothstep(1.05, 1.25, abs(th)) * uShow.x;
  if (rise <= 0.0) return 1e5;
  rise = rise * rise * (3.0 - 2.0 * rise);
  float rr = R + (hash(pid * 2.1) - 0.5) * 0.3;
  float hgt = mix(1.55, 1.85, hash(pid * 4.9));
  vec3 q = p - vec3(sin(th) * rr, 0.0, cos(th) * rr);
  q.xz = vec2(q.x * cos(th) - q.z * sin(th), q.x * sin(th) + q.z * cos(th));
  q.y += (1.0 - rise) * (hgt + 0.3);
  q.x += sin(uTime * 1.6 + pid) * 0.02 * q.y;
  float cheer = step(0.62, hash(pid * 5.3)) * step(13.2, uTime);
  float beat = abs(sin((uTime - 13.2) * 6.2831853 + hash(pid * 6.1) * 1.5));
  q.y -= cheer * 0.04 * beat;
  vec3 qs = vec3(q.x, q.y, q.z * 1.5);
  float d = sdRoundCone(qs - vec3(0.0, 0.08, 0.0), 0.08, 0.13, hgt - 0.56);
  // shoulders, so the silhouette reads as a person and not a post
  d = smin(d, sdCapsule(qs, vec3(-0.13, hgt - 0.4, 0.0), vec3(0.13, hgt - 0.4, 0.0), 0.075), 0.12);
  d = smin(d, length(qs - vec3(0.0, hgt - 0.13, 0.0)) - 0.105, 0.035);
  if (cheer > 0.5) {
    float up = hgt + 0.2 + 0.06 * beat;
    d = smin(d, sdCapsule(qs, vec3(0.15, hgt - 0.42, 0.0), vec3(0.24, up, 0.0), 0.045), 0.04);
    d = smin(d, sdCapsule(qs, vec3(-0.15, hgt - 0.42, 0.0), vec3(-0.24, up, 0.0), 0.045), 0.04);
  }
  return d / 1.5;
}
float sdCrowd(vec3 p) {
  if (uPlaza.z <= 0.0) return 1e5;
  float r = length(p.xz);
  float outside = max(p.y - 2.3, max(3.3 - r, r - 7.4));
  if (outside > 0.0) return max(outside, 0.05);
  float row = clamp(floor((r - 3.8) / 0.8 + 0.5), 0.0, 4.0);
  float a = 0.7 / (3.8 + 0.8 * row);
  float c = floor(atan(p.x, p.z) / a + 0.5);
  float d = min(personAt(p, row, c), min(personAt(p, row, c - 1.0), personAt(p, row, c + 1.0)));
  // cap the step so a ray never jumps over a person in the next row
  return min(d, 0.25);
}

// the show: the stage rises out of the floor where the dome was (7.2 × 4 m LED wall, black deck, speaker
// towers) and a box truss drops in over it
#define M_LED 12.0
#define M_BLACK 13.0
#define M_TRUSS 14.0
vec2 sdStage(vec3 p) {
  if (uShow.x <= 0.0) return vec2(1e5, 0.0);
  vec3 q = p + vec3(0.0, (1.0 - uShow.x) * 4.8, 0.0);
  float wall = sdRoundBox(q - vec3(0.0, 2.45, -0.6), vec3(3.6, 2.0, 0.08), 0.02);
  float frame = sdRoundBox(q - vec3(0.0, 2.45, -0.72), vec3(3.75, 2.15, 0.06), 0.02);
  float deck = sdRoundBox(q - vec3(0.0, 0.35, 0.7), vec3(4.2, 0.35, 1.6), 0.03);
  float towers = sdRoundBox(vec3(abs(q.x) - 4.6, q.y - 2.2, q.z + 0.2), vec3(0.42, 2.2, 0.42), 0.03);
  return opU(vec2(wall, M_LED), vec2(min(min(frame, deck), towers), M_BLACK));
}
float sdTruss(vec3 p) {
  if (uShow.y <= 0.0) return 1e5;
  vec3 q = p - vec3(0.0, 5.3 + (1.0 - uShow.y) * 4.5, 1.2);
  float bound = max(max(abs(q.x) - 4.8, abs(q.y) - 0.25), abs(q.z) - 0.25);
  if (bound > 0.1) return bound;
  float chords = max(length(abs(q.yz) - 0.15) - 0.028, abs(q.x) - 4.7);
  float xr = q.x - 0.3 * floor(q.x / 0.3 + 0.5);
  float br = sdCapsule(vec3(xr, q.y, abs(q.z) - 0.15), vec3(-0.15, -0.15, 0.0), vec3(0.15, 0.15, 0.0), 0.012);
  float br2 = sdCapsule(vec3(xr, abs(q.y) - 0.15, q.z), vec3(-0.15, 0.0, -0.15), vec3(0.15, 0.0, 0.15), 0.012);
  return min(chords, max(min(br, br2), abs(q.x) - 4.7));
}

// ── acts after the plaza (stages 3, 4, 5): acts/*.ts ──
${ACT_MAP}

vec2 map(vec3 p) {
  vec2 res;
  if (uStage < 0.5) {
    res = vec2(sdGlass(p), M_GLASS);
  } else if (uStage < 1.5) {
    res = opU(sdMark(p), sdCards(p));
    res = opU(res, vec2(sdPhone(p), M_PHONE));
  } else if (uStage < 2.5) {
    res = opU(vec2(sdDome(p), M_DOME), vec2(sdCrowd(p), M_CROWD));
    res = opU(res, sdStage(p));
    res = opU(res, vec2(sdTruss(p), M_TRUSS));
  } else if (uStage < 3.5) {
    res = mapS3(p);
  } else if (uStage < 4.5) {
    res = mapS4(p);
  } else {
    res = mapS5(p);
  }
  if (uLab > 0.5) {
    vec3 q = p - vec3(-2.3, 0.78, 0.7);
    q.xy = rot(0.785) * q.xy;
    res = opU(res, vec2(sdRoundBox(q, vec3(0.55, 0.55, 0.12), 0.1), M_CERAMIC));
    res = opU(res, vec2(length(p - vec3(2.3, 0.56, 0.6)) - 0.56, M_GOLD));
    vec3 c = p - vec3(1.3, 0.85, -1.7);
    c.xz = rot(-0.4) * c.xz;
    res = opU(res, vec2(sdRoundBox(c, vec3(0.55, 0.85, 0.008), 0.004), M_PAPER));
    vec3 e = p - vec3(-1.4, 1.5, -2.2);
    e.xz = rot(0.35) * e.xz;
    res = opU(res, vec2(sdRoundBox(e, vec3(0.9, 0.55, 0.02), 0.02), M_EMIT));
  }
  return res;
}
float sdf(vec3 p) { return map(p).x; }

vec3 calcNormal(vec3 p) {
  const vec2 k = vec2(1.0, -1.0);
  const float e = 0.0012;
  return normalize(k.xyy * sdf(p + k.xyy * e) + k.yyx * sdf(p + k.yyx * e) + k.yxy * sdf(p + k.yxy * e) + k.xxx * sdf(p + k.xxx * e));
}
vec3 glassNormal(vec3 p) {
  const vec2 k = vec2(1.0, -1.0);
  const float e = 0.0012;
  return normalize(k.xyy * sdGlass(p + k.xyy * e) + k.yyx * sdGlass(p + k.yyx * e) + k.yxy * sdGlass(p + k.yxy * e) + k.xxx * sdGlass(p + k.xxx * e));
}

vec2 sphIntersect(vec3 ro, vec3 rd, vec3 c, float r) {
  vec3 oc = ro - c;
  float b = dot(oc, rd);
  float h = b * b - (dot(oc, oc) - r * r);
  if (h < 0.0) return vec2(-1.0);
  h = sqrt(h);
  return vec2(-b - h, -b + h);
}
vec2 bounds(vec3 ro, vec3 rd, float pad) {
  if (uLab > 0.5) return sphIntersect(ro, rd, LAB_C, 4.2 + pad);
  if (uStage < 0.5) return sphIntersect(ro, rd, DOTC, dotR() * 1.08 + 0.03 + pad);
  if (uStage > 2.5) return sphIntersect(ro, rd, uBound.xyz, uBound.w + pad);
  if (uStage > 1.5) return sphIntersect(ro, rd, vec3(0.0, 1.2, 0.0), 9.9 + pad);
  float rb = uMarkB.z > 0.0 ? cardsR() + 0.75 : 1.45;
  if (uPhone.x > 0.0) rb = max(rb, 1.95);
  return sphIntersect(ro, rd, DOTC, rb + pad);
}

vec2 march(vec3 ro, vec3 rd, float tmax) {
  vec2 bs = bounds(ro, rd, 0.0);
  if (bs.y < 0.0) return vec2(-1.0, 0.0);
  float t = max(bs.x, 0.0);
  float t1 = min(bs.y, tmax);
  for (int i = 0; i < 128; i++) {
    vec2 h = map(ro + rd * t);
    if (h.x < 0.0004 * (1.0 + t)) return vec2(t, h.y);
    t += h.x * 0.9;
    if (t > t1) break;
  }
  return vec2(-1.0, 0.0);
}

float softShadow(vec3 ro, vec3 rd, float k) {
  vec2 bs = bounds(ro, rd, 0.9);
  if (bs.y < 0.0) return 1.0;
  float res = 1.0;
  float t = max(bs.x, 0.01);
  for (int i = 0; i < 48; i++) {
    float h = sdf(ro + rd * t);
    res = min(res, k * h / t);
    t += clamp(h, 0.01, 0.2);
    if (res < 0.002 || t > bs.y) break;
  }
  return clamp(res, 0.0, 1.0);
}

float calcAO(vec3 p, vec3 n) {
  float occ = 0.0;
  float sca = 1.0;
  for (int i = 0; i < 5; i++) {
    float h = 0.02 + 0.12 * float(i);
    occ += (h - sdf(p + n * h)) * sca;
    sca *= 0.85;
  }
  return clamp(1.0 - 1.6 * occ, 0.0, 1.0);
}

float rectLight(vec3 ro, vec3 rd, vec3 c, vec3 n, vec2 hs) {
  float dn = dot(rd, n);
  if (dn > -1e-4) return 0.0;
  float t = dot(c - ro, n) / dn;
  if (t < 0.0) return 0.0;
  vec3 u = normalize(cross(n, abs(n.y) > 0.95 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0)));
  vec3 v = cross(u, n);
  vec3 p = ro + rd * t - c;
  vec2 q = abs(vec2(dot(p, u), dot(p, v))) / hs;
  return (1.0 - smoothstep(0.8, 1.0, q.x)) * (1.0 - smoothstep(0.8, 1.0, q.y));
}

// lights > 0.5: include the light cards. They only ever show in reflections and refractions, never to the
// camera or in the floor, like the flags and cards of a product shoot.
vec3 env(vec3 ro, vec3 rd, float lights) {
  vec3 col = mix(vec3(0.0015, 0.001, 0.004), vec3(0.006, 0.004, 0.018), smoothstep(-0.05, 0.9, rd.y));
  // the cyclorama upstage: a violet wash along the horizon, and soft far lamps (they fall out of focus)
  col += (VIOLET * 0.06 + LILAC * 0.006) * exp(-pow(rd.y - 0.06, 2.0) * 60.0) * smoothstep(0.1, -0.6, rd.z);
  for (int i = 0; i < 7; i++) {
    float fi = float(i);
    vec3 v = vec3(-9.0 + fi * 3.0, 3.2 + 1.3 * sin(fi * 1.7), -26.0) - ro;
    vec3 dv = v - rd * max(dot(v, rd), 0.0);
    col += mix(LILAC, WARM, hash(fi * 3.1)) * 0.38 * exp(-dot(dv, dv) * 2.2);
  }
  if (lights > 0.5) {
    col += WARM * 16.0 * rectLight(ro, rd, KEY, normalize(DOTC - KEY), vec2(1.6, 1.1));
    col += COOL * 10.0 * rectLight(ro, rd, RIM, normalize(DOTC - RIM), vec2(0.18, 1.9));
    col += (VIOLET * 10.0 + LILAC * 1.5) * rectLight(ro, rd, VRIM, normalize(DOTC - VRIM), vec2(0.22, 1.6));
    col += WARM * 7.0 * rectLight(ro, rd, vec3(0.0, 6.5, -0.4), vec3(0.0, -1.0, 0.0), vec2(0.1, 2.6));
    col += WARM * 3.2 * rectLight(ro, rd, vec3(0.0, 7.5, 0.5), vec3(0.0, -1.0, 0.0), vec2(2.6, 2.6));
  }
  return col;
}
vec3 skyAmb(vec3 n) { return mix(vec3(0.003, 0.002, 0.006), vec3(0.02, 0.012, 0.05), n.y * 0.5 + 0.5); }

// dark lacquered stage floor, no reflection (used by reflections of reflections)
vec3 shadeFloorBasic(vec3 p) {
  vec3 l = KEY - p;
  float dl = length(l);
  l /= dl;
  float sh = softShadow(p + vec3(0.0, 0.002, 0.0), l, 8.0);
  vec3 ld = normalize(KEY - DOTC);
  vec3 sc = DOTC - ld * (DOTC.y / ld.y);
  float r = dotR();
  vec3 tint = mix(vec3(0.36, 0.30, 0.72), vec3(1.0), sh);
  vec3 alb = vec3(0.012, 0.011, 0.016);
  vec3 col = alb * WARM * 110.0 / (dl * dl) * max(l.y, 0.0) * tint * calcAO(p, vec3(0.0, 1.0, 0.0));
  vec2 dc = p.xz - sc.xz;
  // the caustic under the bead fades as the dot turns to ceramic
  col += LILAC * 1.2 * uGrow * (1.0 - uMarkB.y) * exp(-dot(dc, dc) / (0.035 * r * r + 1e-4));
  float dd = max(length(p - glowC()) - r, 0.0);
  col += alb * LILAC * glowK() * 6.0 / (1.0 + 3.0 * dd * dd);
  // the lit screen throws a soft lilac pool on the floor
  vec3 pv = p - PHONE_C;
  col += alb * LILAC * 14.0 * uPhone.x * uPhone.y / (1.0 + dot(pv, pv) * 1.5);
  // the pavilion: warm spill from its doorway, and the projection's colour thrown around its base
  if (uStage > 1.5) {
    vec2 door = p.xz - vec2(0.0, DOME_R + 0.6);
    col += alb * WARM * 18.0 * uPlaza.x * exp(-dot(door, door) * 0.9);
    float rr = length(p.xz);
    col += alb * mix(VIOLET, LILAC, 0.5 + 0.5 * sin(uTime * 2.4 - atan(p.x, p.z) * 2.0)) * 50.0 * uPlaza.y * exp(-pow(rr - DOME_R - 0.4, 2.0) * 0.6);
  }
  if (uStage > 2.5) col += uStage < 3.5 ? floorS3(p) : (uStage < 4.5 ? floorS4(p) : floorS5(p));
  return col;
}

vec3 light(vec3 p, vec3 n, float wrap) {
  vec3 l = KEY - p;
  float d2 = dot(l, l);
  l *= inversesqrt(d2);
  float sh = softShadow(p + n * 0.004, l, 10.0);
  vec3 c = WARM * 110.0 / d2 * max((dot(n, l) + wrap) / (1.0 + wrap), 0.0) * sh;
  vec3 r1 = RIM - p;
  float e1 = dot(r1, r1);
  c += COOL * 25.0 / e1 * max(dot(n, r1 * inversesqrt(e1)), 0.0);
  vec3 r2 = VRIM - p;
  float e2 = dot(r2, r2);
  c += (VIOLET * 28.0 + LILAC * 4.0) / e2 * max(dot(n, r2 * inversesqrt(e2)), 0.0);
  vec3 g = p - glowC();
  c += LILAC * glowK() * 1.5 / (1.0 + 2.0 * dot(g, g));
  // the LED wall is a big soft light for everything in front of it
  if (uShow.x > 0.0) {
    vec3 lw = vec3(0.0, 2.45 - (1.0 - uShow.x) * 4.8, -0.4) - p;
    float e = dot(lw, lw);
    c += mix(VIOLET, LILAC, 0.5) * 30.0 * uShow.x * smoothstep(18.9, 19.7, uTime) * max(dot(n, lw * inversesqrt(e)), 0.0) / (1.0 + e * 0.15);
  }
  if (uStage > 2.5) c += uStage < 3.5 ? lightS3(p, n) : (uStage < 4.5 ? lightS4(p, n) : lightS5(p, n));
  return c;
}

vec3 reflLookup(vec3 p, vec3 rr) {
  return rr.y < 0.0 ? shadeFloorBasic(p + rr * (p.y / max(-rr.y, 1e-3))) : env(p, rr, 1.0);
}

vec3 shadeGlass(vec3 p, vec3 rd, bool full) {
  vec3 n = glassNormal(p);
  float F = 0.04 + 0.96 * pow(1.0 - max(dot(-rd, n), 0.0), 5.0);
  vec3 refl = reflLookup(p, reflect(rd, n));
  float r = dotR();
  if (!full) {
    // seen in the floor: see-through glass, the stage behind it tinted by the bead
    vec3 through = env(p, rd, 0.0) * vec3(0.55, 0.5, 0.85);
    return F * refl + (1.0 - F) * (through + LILAC * coreGlow() * 0.12);
  }
  // through the bead at this sample's wavelength band: dispersion comes out of the accumulation.
  // The exit is exact (ray–sphere), then settled onto the rippled wall: no iteration banding.
  vec3 t1 = refract(rd, n, 1.0 / uIor);
  vec3 q0 = p - n * 0.004;
  float L = max(sphIntersect(q0, t1, DOTC, r).y, 0.0);
  vec3 q = q0 + t1 * L;
  for (int i = 0; i < 4; i++) {
    float d = sdGlass(q);
    q -= t1 * d;
    L -= d;
  }
  float tc = clamp(dot(DOTC - q0, t1), 0.0, L);
  float dmin = length(q0 + t1 * tc - DOTC);
  vec3 n2 = glassNormal(q);
  vec3 t2 = refract(t1, -n2, uIor);
  if (dot(t2, t2) < 0.01) t2 = reflect(t1, -n2);
  vec3 back = reflLookup(q + n2 * 0.004, t2);
  vec3 absorb = exp(-vec3(0.55, 0.75, 0.10) * L * 1.2);
  vec3 glow = LILAC * coreGlow() * exp(-dmin * dmin / (0.12 * r * r));
  return F * refl + (1.0 - F) * (back * absorb * uBand + glow);
}

vec3 shadeSurface(vec3 p, vec3 rd, float m) {
  vec3 n = calcNormal(p);
  float cv = max(dot(-rd, n), 0.0);
  if (m == M_EMIT) return mix(VIOLET * 3.0, LILAC * 4.0, 0.5 + 0.5 * sin(p.x * 3.0 + uTime));
  vec3 envR = reflLookup(p, reflect(rd, n));
  float ao = calcAO(p, n);
  if (m == M_GOLD) {
    vec3 F0 = vec3(1.0, 0.76, 0.33);
    return (F0 + (1.0 - F0) * pow(1.0 - cv, 5.0)) * envR * mix(0.6, 1.0, ao);
  }
  if (m == M_PAPER) {
    vec3 alb = vec3(0.86, 0.83, 0.77);
    vec3 l = KEY - p;
    float d2 = dot(l, l);
    vec3 col = alb * (light(p, n, 0.35) + skyAmb(n) * 2.0) * ao;
    col += alb * WARM * 33.0 / d2 * max(dot(-n, normalize(l)), 0.0);
    return col + (0.02 + 0.3 * pow(1.0 - cv, 5.0)) * envR * 0.3;
  }
  // glossy ceramic in the brand colours
  vec3 alb = m == M_ACCENT ? vec3(0.30, 0.20, 0.95) : (m == M_VIOLET ? vec3(0.16, 0.06, 0.85) : (m == M_INK ? vec3(0.02, 0.018, 0.03) : vec3(0.78, 0.77, 0.80)));
  float F = 0.04 + 0.96 * pow(1.0 - cv, 5.0);
  vec3 col = alb * (light(p, n, 0.0) + skyAmb(n) * 2.0) * ao * (1.0 - F) + F * envR;
  if (m == M_ACCENT) col += LILAC * 0.35 * coreGlow();
  return col;
}

// the app, built by a line of light sweeping down the screen (phone-space coordinates)
vec3 screenUI(vec2 u) {
  float scan = 1.12 - 2.5 * uPhone.y;
  float lit = smoothstep(0.0, 0.12, u.y - scan);
  vec3 c = mix(vec3(0.003, 0.002, 0.008), vec3(0.012, 0.006, 0.04), smoothstep(-1.1, 1.1, u.y)) * min(1.0, uPhone.x * 2.0);
  float hc = rbox(u - vec2(0.0, 0.42), vec2(0.46, 0.27), 0.06);
  vec3 grad = mix(VIOLET * 1.6, LILAC * 0.9, smoothstep(-0.46, 0.46, u.x + 0.3 * u.y));
  c = mix(c, grad, (1.0 - smoothstep(0.0, 0.006, hc)) * lit);
  for (int i = 0; i < 3; i++) {
    float fi = float(i);
    float wd = 0.4 - fi * 0.09;
    float l = rbox(u - vec2(-0.46 + wd, -fi * 0.12), vec2(wd, 0.022), 0.022);
    c = mix(c, vec3(0.62, 0.6, 0.72) * (i == 0 ? 1.1 : 0.45), (1.0 - smoothstep(0.0, 0.005, l)) * lit);
  }
  for (int i = 0; i < 3; i++) {
    float ch = rbox(u - vec2(-0.33 + float(i) * 0.31, -0.46), vec2(0.13, 0.045), 0.045);
    c = mix(c, i == 0 ? vec3(0.7, 0.68, 0.8) : vec3(0.07, 0.045, 0.16), (1.0 - smoothstep(0.0, 0.005, ch)) * lit);
  }
  float bt = rbox(u - vec2(0.0, -0.86), vec2(0.42, 0.075), 0.075);
  float pulse = 1.0 + 0.6 * smoothstep(0.95, 1.0, uPhone.y) * (0.5 + 0.5 * sin(uTime * 6.0));
  c = mix(c, LILAC * 1.6 * pulse, (1.0 - smoothstep(0.0, 0.006, bt)) * lit);
  float di = rbox(u - vec2(0.0, 1.02), vec2(0.12, 0.035), 0.035);
  c = mix(c, vec3(0.0), 1.0 - smoothstep(0.0, 0.004, di));
  c += LILAC * 5.0 * exp(-pow((u.y - scan) * 40.0, 2.0)) * step(0.001, uPhone.y) * step(uPhone.y, 0.999);
  // the flood: the screen goes to lit paper, the first page of the book
  float fl = uPlaza.w * uPlaza.w * (3.0 - 2.0 * uPlaza.w);
  return mix(c, vec3(2.1, 1.78, 1.3), fl);
}

// black glass slab; the front face inside the bezel is the screen, under the same glass
vec3 shadePhone(vec3 p, vec3 rd) {
  vec3 n = calcNormal(p);
  vec3 q = toPhone(p);
  vec3 nq = n;
  nq.xz = rot(uPhone.z) * nq.xz;
  float cv = max(dot(-rd, n), 0.0);
  vec3 envR = reflLookup(p, reflect(rd, n));
  float F = 0.04 + 0.96 * pow(1.0 - cv, 5.0);
  bool screen = nq.z > 0.6 && abs(q.x) < 0.52 && abs(q.y) < 1.08 * uPhone.x;
  // a faint diagonal sheen across the cover glass
  float sheen = 0.012 * exp(-pow((q.x + q.y * 0.55 - 0.25) * 5.0, 2.0));
  if (screen) return (F * envR + sheen) * (1.0 - uPlaza.w) + (1.0 - F * (1.0 - uPlaza.w)) * screenUI(q.xy);
  return vec3(0.003, 0.003, 0.004) * light(p, n, 0.0) + (F + 0.006) * envR;
}

// projection mapping in three movements (from 14.6 s): the seams are traced first as a lilac outline climbing
// the dome, then colour waves roll through the facets (beat pops on top), then one white sweep goes round
vec3 projection(float fid, vec3 q, float seam) {
  float tau = uTime - 14.6;
  if (tau < 0.0) return vec3(0.0);
  float line = 1.0 - seam;
  float front = tau * 3.2;
  vec3 c = LILAC * 3.5 * line * smoothstep(q.y - 0.3, q.y + 0.05, front);
  c += LILAC * 6.0 * line * exp(-pow(front - q.y, 2.0) * 12.0);
  float ring = floor(fid / 16.0);
  float az = atan(q.x, q.z);
  float wave = 0.5 + 0.5 * sin(uTime * 2.4 - az * 2.0 - ring * 1.3);
  float pop = step(0.7, hash(fid * 7.13 + floor(uTime * 4.0)));
  vec3 fc = mix(VIOLET * 0.9, LILAC * 0.55, wave) * (0.2 + 0.8 * wave * wave) + LILAC * 0.45 * pop * wave;
  c += fc * smoothstep(0.8, 1.3, tau) * seam;
  float sw = exp(-pow(az - mix(-3.6, 3.6, clamp((tau - 2.5) / 0.7, 0.0, 1.0)), 2.0) * 6.0) * step(2.5, tau) * step(tau, 3.2);
  return c + vec3(1.0, 0.97, 1.0) * 1.4 * sw * seam;
}

// the dome: dark satin outside so the projection defines it, a warm lit room inside, seams between facets
vec3 shadeDome(vec3 p, vec3 rd) {
  vec3 n = calcNormal(p);
  vec3 q = domeLocal(p);
  vec3 pl = domePlanes(q);
  float seam = smoothstep(0.004, 0.03, pl.x - pl.z);
  float cv = max(dot(-rd, n), 0.0);
  float F = 0.04 + 0.96 * pow(1.0 - cv, 5.0);
  if (dot(n, q) < 0.0) return WARM * mix(0.05, 0.25, smoothstep(2.4, 0.2, q.y)) * (0.55 + 0.45 * seam) * uPlaza.x;
  vec3 envR = reflLookup(p, reflect(rd, n));
  vec3 col = vec3(0.03, 0.027, 0.036) * (light(p, n, 0.0) + skyAmb(n) * 2.0) * calcAO(p, n) * (1.0 - F) + F * envR * 0.22;
  // violet uplighting from the base until the projection takes over
  col += VIOLET * 0.9 * exp(-q.y * 1.1) * uPlaza.x * (1.0 - smoothstep(14.6, 15.4, uTime));
  return col * mix(0.4, 1.0, seam) + projection(pl.y, q, seam);
}

// the mark's pieces: they begin as the dot's glass (exit through the sphere they were cut from)
// and turn to ceramic as they flatten
vec3 shadePiece(vec3 p, vec3 rd, float m) {
  vec3 cer = shadeSurface(p, rd, m);
  if (uMarkB.y >= 0.999) return cer;
  vec3 n = calcNormal(p);
  float F = 0.04 + 0.96 * pow(1.0 - max(dot(-rd, n), 0.0), 5.0);
  vec3 refl = reflLookup(p, reflect(rd, n));
  vec3 t1 = refract(rd, n, 1.0 / uIor);
  vec3 q0 = p - n * 0.004;
  float L = max(sphIntersect(q0, t1, DOTC, 1.0).y, 0.0);
  vec3 q = q0 + t1 * L;
  vec3 n2 = normalize(q - DOTC);
  vec3 t2 = refract(t1, -n2, uIor);
  if (dot(t2, t2) < 0.01) t2 = reflect(t1, -n2);
  vec3 back = reflLookup(q + n2 * 0.004, t2);
  vec3 glass = F * refl + (1.0 - F) * (back * exp(-vec3(0.55, 0.75, 0.10) * L * 1.2) * uBand + LILAC * coreGlow() * 0.4);
  return mix(glass, cer, uMarkB.y);
}

// the crowd: near-black silhouettes, lit from the pavilion (warm door, then the projection's colours) and
// rimmed where the dome sits behind them
vec3 shadeCrowd(vec3 p, vec3 rd) {
  vec3 n = calcNormal(p);
  float cv = max(dot(-rd, n), 0.0);
  vec3 toDome = normalize(PLAZA_C - p);
  float az = atan(p.x, p.z);
  vec3 proj = mix(VIOLET * 1.4, LILAC * 1.1, 0.5 + 0.5 * sin(uTime * 2.4 - az * 2.0)) * smoothstep(14.6, 15.4, uTime);
  vec3 domeL = WARM * 0.5 * uPlaza.x * exp(-az * az * 3.0) + proj;
  vec3 col = vec3(0.012, 0.011, 0.015) * (light(p, n, 0.0) + skyAmb(n) * 2.0);
  return col + domeL * (0.6 * max(dot(n, toDome), 0.0) + 1.4 * pow(1.0 - cv, 3.0) * smoothstep(-0.2, 0.6, dot(n, toDome)));
}

// the v6 mark in 2D (final petals), for the LED wall; accent = the lilac petal
float mark2D(vec2 m, out float accent) {
  m = rot(0.7853982) * m;
  accent = (m.x > 0.0 && m.y > 0.0) ? 1.0 : 0.0;
  vec2 a = abs(m) - 0.03;
  float s = 0.42;
  vec2 bq = abs(a - vec2(s * 0.5)) - vec2(s * 0.5);
  float dbox = length(max(bq, 0.0)) + min(max(bq.x, bq.y), 0.0);
  return max(dbox, max(length(a) - s, length(a - vec2(s)) - s));
}
// the LED wall, pixel by pixel (96 × 54): power-on from the centre, flowing violet waves, then the mark
vec3 ledWall(vec2 uv) {
  vec2 g = uv * vec2(96.0, 54.0);
  vec2 f = fract(g) - 0.5;
  vec2 c = (floor(g) + 0.5) / vec2(96.0, 54.0);
  float px = smoothstep(0.5, 0.3, max(abs(f.x), abs(f.y)));
  float t = uTime;
  float on = smoothstep(0.0, 0.08, (t - 18.9) * 1.2 - length(c - 0.5));
  float w = 0.5 + 0.5 * sin(c.x * 9.0 - t * 2.2 + sin(c.y * 6.0 + t) * 1.5);
  vec3 col = mix(VIOLET * 1.2, LILAC * 1.4, w * w);
  float acc;
  float mk = step(mark2D((c - 0.5) * vec2(1.78, 1.0), acc), 0.0) * smoothstep(21.2, 21.8, t);
  col = mix(col, col * 0.25, smoothstep(21.2, 21.8, t));
  col = mix(col, acc > 0.5 ? LILAC * 2.6 : vec3(2.4, 2.35, 2.5), mk);
  return col * px * on * 1.6;
}
vec3 shadeStage(vec3 p, vec3 rd, float m) {
  vec3 n = calcNormal(p);
  float cv = max(dot(-rd, n), 0.0);
  vec3 envR = reflLookup(p, reflect(rd, n));
  if (m == M_TRUSS) {
    vec3 F = vec3(0.62) + 0.38 * pow(1.0 - cv, 5.0);
    return F * envR * 0.8 + vec3(0.05) * light(p, n, 0.0);
  }
  float F = 0.04 + 0.96 * pow(1.0 - cv, 5.0);
  vec3 col = vec3(0.01, 0.01, 0.012) * light(p, n, 0.0) + F * envR * 0.5;
  if (m == M_LED && n.z > 0.5) {
    vec3 q = p + vec3(0.0, (1.0 - uShow.x) * 4.8, 0.0);
    col += ledWall(vec2((q.x + 3.6) / 7.2, (q.y - 0.45) / 4.0)) * (1.0 - F);
  }
  return col;
}

// ── act shading (materials 20–29 S3, 30–39 S4, 40–49 S5): acts/*.ts ──
${ACT_SHADE}

vec3 shadeHit(vec3 p, vec3 rd, float m, bool full) {
  if (m >= 20.0 && m < 30.0) return shadeS3(p, rd, m);
  if (m >= 30.0 && m < 40.0) return shadeS4(p, rd, m);
  if (m >= 40.0 && m < 50.0) return shadeS5(p, rd, m);
  if (m == M_GLASS) return shadeGlass(p, rd, full);
  if (m == M_PHONE) return shadePhone(p, rd);
  if (m == M_DOME) return shadeDome(p, rd);
  if (m == M_CROWD) return shadeCrowd(p, rd);
  if (m == M_LED || m == M_BLACK || m == M_TRUSS) return shadeStage(p, rd, m);
  if (uStage > 0.5 && uStage < 1.5 && (m == M_CERAMIC || m == M_ACCENT) && length(p - DOTC) < 1.45) return shadePiece(p, rd, m);
  return shadeSurface(p, rd, m);
}

vec3 shadeFloor(vec3 p, vec3 rd) {
  vec3 col = shadeFloorBasic(p);
  vec3 n = vec3(0.0, 1.0, 0.0);
  vec3 jr = vec3(hash2(gl_FragCoord.xy + uSeed * 7.1) - 0.5, 0.0, hash2(gl_FragCoord.yx + uSeed * 3.3) - 0.5) * 0.04;
  vec3 rr = normalize(reflect(rd, n) + jr);
  float F = 0.05 + 0.95 * pow(1.0 - max(dot(-rd, n), 0.0), 5.0);
  vec2 h = march(p + n * 0.003, rr, 40.0);
  vec3 rc = h.x > 0.0 ? shadeHit(p + rr * h.x, rr, h.y, false) : env(p, rr, 0.0);
  // softer mirror once solid objects stand on it, so their reflection never fights the titles
  return col + rc * F * (uStage > 0.5 ? 0.28 : 0.45) * exp(-length(p.xz) * 0.08);
}

// light scattered in the air: the key's beam (with the dot's shadow cut through it) and a low violet haze
vec3 haze(vec3 ro, vec3 rd, float tHit) {
  float tm = min(tHit, 30.0);
  float j = hash2(gl_FragCoord.xy * 0.37 + uSeed * 1.618);
  vec3 axis = normalize(DOTC - KEY);
  vec3 acc = vec3(0.0);
  float r = dotR();
  for (int i = 0; i < 12; i++) {
    vec3 p = ro + rd * ((float(i) + j) / 12.0 * tm);
    vec3 lv = p - KEY;
    float ld = length(lv);
    vec3 ldir = lv / ld;
    float cone = smoothstep(0.95, 0.988, dot(ldir, axis)) / (1.0 + ld * ld * 0.015);
    vec2 si = sphIntersect(KEY, ldir, DOTC, r);
    float occ = (si.x > 0.0 && si.x < ld) ? 0.2 : 1.0;
    float c = dot(rd, ldir);
    float ph = 0.6975 / pow(1.3025 - 1.1 * c, 1.5);
    acc += WARM * cone * occ * ph + VIOLET * 0.005 * exp(-abs(p.y - 0.6) * 0.8);
  }
  return acc * (tm / 12.0) * uHaze;
}

void main() {
  vec3 fw = normalize(uCamTarget - uCamPos);
  vec3 rt = normalize(cross(fw, vec3(0.0, 1.0, 0.0)));
  vec3 up = cross(rt, fw);
  vec2 ndc = ((gl_FragCoord.xy + uJitter) / uRes) * 2.0 - 1.0;
  float th = tan(uFov * 0.5);
  vec3 dir = normalize(fw + ndc.x * th * (uRes.x / uRes.y) * rt + ndc.y * th * up);
  vec3 fp = uCamPos + dir * (uFocus / dot(dir, fw));
  vec3 ro = uCamPos + (uLens.x * rt + uLens.y * up) * uAperture;
  vec3 rd = normalize(fp - ro);

  float tf = rd.y < 0.0 ? -ro.y / rd.y : 1e4;
  vec2 h = march(ro, rd, min(tf, 80.0));
  vec3 col;
  float tHit;
  if (h.x > 0.0) {
    col = shadeHit(ro + rd * h.x, rd, h.y, true);
    tHit = h.x;
  } else if (tf < 1e4) {
    col = shadeFloor(ro + rd * tf, rd);
    tHit = tf;
  } else {
    col = env(ro, rd, 0.0);
    tHit = 80.0;
  }
  // the point of light the dot starts as: a halo that fades as it swells
  if (uStage < 1.5) {
    vec3 oc = glowC() - ro;
    float tc = max(dot(oc, rd), 0.0);
    if (tc < tHit + 0.5) {
      vec3 dv = oc - rd * tc;
      float d2 = dot(dv, dv);
      float hal = 2.6 * (1.0 - uGrow) * (1.0 - uGrow) + 0.04;
      col += LILAC * hal * (exp(-d2 * 60.0) * 2.0 + exp(-d2 * 4.0) * 0.25);
    }
  }
  col += haze(ro, rd, tHit);
  col = mix(col, vec3(0.004, 0.003, 0.01), 1.0 - exp(-tHit * 0.012));
  // linear depth z/100 along the central camera axis, shared with the particle pass
  float zc = dot(ro + rd * tHit - uCamPos, fw);
  gl_FragDepth = (h.x > 0.0 || tf < 1e4) ? clamp(zc / 100.0, 0.0, 1.0) : 1.0;
  gl_FragColor = vec4(min(col, vec3(60.0)) * uWeight, 1.0);
}
`;
