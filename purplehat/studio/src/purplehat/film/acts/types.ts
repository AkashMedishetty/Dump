import type * as THREE from "three";

export type Vec = [number, number, number];
export type CamKey = { t: number; pos: Vec; target: Vec; fov: number; aperture: number };
export type Cue = { at: number; out: number; lines: string[]; sub?: string };

/** One act of the film after the plaza (stage 3, 4 or 5). See ../AGENTS.md. */
export type ActModule = {
  /** stage number (3, 4, 5) and the second it begins */
  stage: number;
  start: number;
  /** GLSL before map(): `vec2 mapSN(vec3 p)`, `vec3 floorSN(vec3 p)`, `vec3 lightSN(vec3 p, vec3 n)` */
  map: string;
  /** GLSL before shadeHit(): `vec3 shadeSN(vec3 p, vec3 rd, float m)` */
  shade: string;
  /** GLSL in the particle shader: `bool particlesSN(vec4 s, float t, out vec3 P, out vec3 col, out float amp, out float wsize)` */
  particles: string;
  cam: CamKey[];
  titles: Cue[];
  /** fills this act's two vec4 uniforms at time t */
  params: (t: number, a: THREE.Vector4, b: THREE.Vector4) => void;
  /** bounding sphere [x, y, z, r] for marching at time t */
  bound: (t: number) => [number, number, number, number];
  /** optional focus point at time t */
  focus?: (t: number) => Vec;
};

/** An empty act: nothing in the scene. Used until an act is authored. */
export const emptyAct = (stage: number, start: number): ActModule => ({
  stage,
  start,
  map: /* glsl */ `
vec2 mapS${stage}(vec3 p) { return vec2(1e5, 0.0); }
vec3 floorS${stage}(vec3 p) { return vec3(0.0); }
vec3 lightS${stage}(vec3 p, vec3 n) { return vec3(0.0); }
`,
  shade: /* glsl */ `
vec3 shadeS${stage}(vec3 p, vec3 rd, float m) { return vec3(0.0); }
`,
  particles: /* glsl */ `
bool particlesS${stage}(vec4 s, float t, out vec3 P, out vec3 col, out float amp, out float wsize) {
  P = vec3(0.0); col = vec3(0.0); amp = 0.0; wsize = 0.0;
  return false;
}
`,
  cam: [],
  titles: [],
  params: (_t, a, b) => {
    a.set(0, 0, 0, 0);
    b.set(0, 0, 0, 0);
  },
  bound: () => [0, 1.2, 0, 1],
});
