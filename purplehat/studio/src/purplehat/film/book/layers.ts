import * as THREE from "three";
import { cutCard, PAPER, type Fonts } from "./textures";
import { paperMaterial, person, type Kind, type Prop } from "./world";
import { clamp, ease, lerp, rng } from "./util";

/** One card layer of a pop-up: a plane facing the reader, hinged at its base at depth z (cm, page coordinates). */
export type Card = {
  name: string;
  z: number;
  w: number;
  h: number;
  x?: number;
  ppc?: number;
  tint?: number;
  translucency?: number;
  draw: (c: CanvasRenderingContext2D, f: Fonts) => void;
};

export type Layers = {
  group: THREE.Group;
  pivots: THREE.Group[];
  meshes: THREE.Mesh[];
  /** q 0 flat → 1 standing; layers rise back to front, each over its own slice, with a small card-spring settle. */
  rise: (q: number) => void;
};

/** Build card layers. Flat, they stack 0.015 apart with the back layers on top (parallel layers never intersect). */
export function buildLayers(cards: Card[], fonts: Fonts, anisotropy: number, cx = 0.8): Layers {
  const group = new THREE.Group();
  const pivots: THREE.Group[] = [];
  const meshes: THREE.Mesh[] = [];
  cards.forEach((l, k) => {
    const tex = cutCard(l.w, l.h, (c) => l.draw(c, fonts), l.ppc ?? 64);
    tex.anisotropy = anisotropy;
    const geo = new THREE.PlaneGeometry(l.w, l.h);
    geo.translate(0, l.h / 2, 0);
    const mesh = new THREE.Mesh(
      geo,
      paperMaterial({
        map: tex,
        alphaTest: 0.5,
        side: THREE.DoubleSide,
        translucency: l.translucency ?? (l.tint ? 0.25 : 0.6),
        color: l.tint ?? PAPER,
      }),
    );
    mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 });
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    const p = new THREE.Group();
    p.position.set(cx + (l.x ?? 0), 0.01 + (cards.length - 1 - k) * 0.015, l.z);
    p.add(mesh);
    group.add(p);
    pivots.push(p);
    meshes.push(mesh);
  });
  const step = 0.5 / Math.max(1, cards.length - 1);
  const rise = (q: number) => {
    group.visible = q > 0.0005;
    pivots.forEach((p, k) => {
      const s = clamp((q - k * step) / 0.5);
      p.rotation.x = lerp(Math.PI / 2 - 0.003, 0, ease.outBack(s, 1.3));
    });
  };
  rise(0);
  return { group, pivots, meshes, rise };
}

/**
 * A strip of papercut people on a shared floor rail. Rows are drawn with slender proportions (~8 heads) and
 * a seeded mix of dress and poses so no two neighbours repeat.
 */
export function crowd(
  c: CanvasRenderingContext2D,
  o: { x0: number; x1: number; yb: number; H: number; pitch: number; seed: number; props: Prop[]; jitter?: number; rail?: number },
) {
  const r = rng(o.seed);
  const kinds: Kind[] = ["shirt", "kurta", "sari", "suit", "shirt", "kurta"];
  for (let x = o.x0; x <= o.x1; x += o.pitch * (0.8 + r() * 0.4)) {
    const kind = kinds[Math.floor(r() * kinds.length)];
    const prop = o.props[Math.floor(r() * o.props.length)];
    const H = o.H * (0.9 + r() * 0.16);
    person(c, x + (r() - 0.5) * (o.jitter ?? 0.1), o.yb, H, kind, prop, Math.floor(r() * 1e6));
  }
  c.fillStyle = "#fff";
  c.fillRect(o.x0 - 0.4, o.yb - 0.02, o.x1 - o.x0 + 0.8, o.rail ?? 0.16);
}

/** Additive light cone (a stage beam in haze): bright at the source, soft at the edge, fading with length. */
export function beamMaterial(color: THREE.Color) {
  return new THREE.ShaderMaterial({
    uniforms: { uColor: { value: color.clone() }, uAmp: { value: 0 } },
    vertexShader: /* glsl */ `
      varying float vAlong;
      varying vec3 vN;
      varying vec3 vV;
      void main() {
        vAlong = uv.y;
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vN = normalize(mat3(modelMatrix) * normal);
        vV = normalize(cameraPosition - wp.xyz);
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor;
      uniform float uAmp;
      varying float vAlong;
      varying vec3 vN;
      varying vec3 vV;
      void main() {
        // MSAA may extrapolate varyings past the triangle: clamp before pow (a negative base is NaN)
        float edge = pow(clamp(abs(dot(normalize(vN), normalize(vV))), 0.0, 1.0), 1.6);
        float fall = pow(clamp(vAlong, 0.0, 1.0), 1.4);
        gl_FragColor = vec4(max(uColor * uAmp * edge * fall, vec3(0.0)), 1.0);
      }`,
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    side: THREE.DoubleSide,
  });
}

/** An open cone of length len, apex at the origin, opening along −y (rotate to aim). uv.y = 1 at the apex. */
export function beamGeometry(len: number, radius: number) {
  const g = new THREE.CylinderGeometry(0.02, radius, len, 32, 1, true);
  g.translate(0, -len / 2, 0);
  return g;
}

export const noShadow = (o: THREE.Object3D) => {
  o.traverse((m) => {
    m.userData.noShadow = true;
    (m as THREE.Mesh).castShadow = false;
    (m as THREE.Mesh).receiveShadow = false;
  });
  return o;
};
