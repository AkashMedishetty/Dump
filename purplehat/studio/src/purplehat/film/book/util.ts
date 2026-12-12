import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

export const clamp = (x: number, min = 0, max = 1) => Math.min(max, Math.max(min, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const invLerp = (a: number, b: number, x: number) => (x - a) / (b - a);
/** Map x from [a0, a1] to [b0, b1], clamped. */
export const remap = (x: number, a0: number, a1: number, b0: number, b1: number) =>
  lerp(b0, b1, clamp(invLerp(a0, a1, x)));
export const smoothstep = (a: number, b: number, x: number) => {
  const t = clamp((x - a) / (b - a));
  return t * t * (3 - 2 * t);
};
export const smootherstep = (a: number, b: number, x: number) => {
  const t = clamp((x - a) / (b - a));
  return t * t * t * (t * (t * 6 - 15) + 10);
};

/** Frame-rate independent exponential approach. lambda ≈ 1 / time constant (s⁻¹). */
export const damp = (current: number, target: number, lambda: number, dt: number) =>
  lerp(current, target, 1 - Math.exp(-lambda * dt));

export function dampVec3(v: THREE.Vector3, target: THREE.Vector3, lambda: number, dt: number) {
  return v.lerp(target, 1 - Math.exp(-lambda * dt));
}

export function dampColor(c: THREE.Color, target: THREE.Color, lambda: number, dt: number) {
  return c.lerp(target, 1 - Math.exp(-lambda * dt));
}

export const ease = {
  inOutSine: (t: number) => -(Math.cos(Math.PI * t) - 1) / 2,
  outSine: (t: number) => Math.sin((Math.PI * t) / 2),
  outCubic: (t: number) => 1 - Math.pow(1 - t, 3),
  inOutCubic: (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  outQuart: (t: number) => 1 - Math.pow(1 - t, 4),
  outQuint: (t: number) => 1 - Math.pow(1 - t, 5),
  inOutQuint: (t: number) => (t < 0.5 ? 16 * t ** 5 : 1 - Math.pow(-2 * t + 2, 5) / 2),
  outExpo: (t: number) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t)),
  /** Overshoots then settles. s ≈ 1.2 gentle, 1.7 lively. */
  outBack: (t: number, s = 1.2) => 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2),
};

/** Damped spring toward a target. zeta 1 = critically damped (no overshoot); < 1 overshoots. */
export class Spring {
  v = 0;
  constructor(
    public x = 0,
    public omega = 12,
    public zeta = 1,
  ) {}

  step(target: number, dt: number) {
    const n = Math.max(1, Math.ceil(dt * 240));
    const h = dt / n;
    for (let i = 0; i < n; i++) {
      const a = -2 * this.zeta * this.omega * this.v - this.omega * this.omega * (this.x - target);
      this.v += a * h;
      this.x += this.v * h;
    }
    return this.x;
  }

  set(x: number) {
    this.x = x;
    this.v = 0;
  }
}

/** Seeded PRNG (mulberry32): deterministic layouts. */
export function rng(seed: number) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Black-body colour for a temperature in kelvin (Tanner Helland fit), as a linear THREE.Color. */
export function kelvin(k: number, target = new THREE.Color()) {
  const t = clamp(k, 1000, 40000) / 100;
  let r: number;
  let g: number;
  let b: number;
  if (t <= 66) {
    r = 255;
    g = 99.4708025861 * Math.log(t) - 161.1195681661;
    b = t <= 19 ? 0 : 138.5177312231 * Math.log(t - 10) - 305.0447927307;
  } else {
    r = 329.698727446 * Math.pow(t - 60, -0.1332047592);
    g = 288.1221695283 * Math.pow(t - 60, -0.0755148492);
    b = 255;
  }
  return target.setRGB(clamp(r, 0, 255) / 255, clamp(g, 0, 255) / 255, clamp(b, 0, 255) / 255, THREE.SRGBColorSpace);
}

export type CanvasTextureOptions = {
  /** Colour data (sRGB). false for data maps: normal, roughness, alpha, height. Default true. */
  srgb?: boolean;
  repeat?: [number, number];
  anisotropy?: number;
  flipY?: boolean;
};

/** Draw into a fresh canvas and wrap it as a texture. Keep the canvas via texture.image to redraw. */
export function canvasTexture(
  width: number,
  height: number,
  draw: (ctx: CanvasRenderingContext2D, width: number, height: number) => void,
  options: CanvasTextureOptions = {},
) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("2D canvas unavailable");
  draw(ctx, width, height);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = options.srgb === false ? THREE.NoColorSpace : THREE.SRGBColorSpace;
  texture.anisotropy = options.anisotropy ?? 8;
  if (options.flipY !== undefined) texture.flipY = options.flipY;
  if (options.repeat) {
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.repeat.set(options.repeat[0], options.repeat[1]);
  }
  texture.needsUpdate = true;
  return texture;
}

/**
 * Wait until a web font is usable in canvas. For next/font faces pass the generated family,
 * e.g. kalam.style.fontFamily.
 */
export async function fontReady(family: string, weights: (string | number)[] = [400]) {
  if (!("fonts" in document)) return;
  await Promise.all(weights.map((w) => document.fonts.load(`${w} 48px ${family}`)));
}

/** A soft neutral studio environment (PMREM) for specular response. */
export function roomEnvironment(renderer: THREE.WebGLRenderer, sigma = 0.04) {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  const texture = pmrem.fromScene(room, sigma).texture;
  room.traverse((o) => {
    const mesh = o as THREE.Mesh;
    mesh.geometry?.dispose();
    const m = mesh.material;
    if (m) (Array.isArray(m) ? m : [m]).forEach((x) => x.dispose());
  });
  pmrem.dispose();
  return texture;
}

/** Pointer position in normalised device coordinates (-1..1) relative to an element. */
export function ndc(event: { clientX: number; clientY: number }, element: Element, target = new THREE.Vector2()) {
  const r = element.getBoundingClientRect();
  return target.set(((event.clientX - r.left) / r.width) * 2 - 1, -((event.clientY - r.top) / r.height) * 2 + 1);
}

export const prefersReducedMotion = () =>
  typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
