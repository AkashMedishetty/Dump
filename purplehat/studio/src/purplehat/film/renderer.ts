import * as THREE from "three";
import {
  BlendFunction,
  BloomEffect,
  Effect,
  EffectComposer,
  EffectPass,
  RenderPass,
  ToneMappingEffect,
  ToneMappingMode,
  VignetteEffect,
} from "postprocessing";
import { DISPLAY_FRAG, SCENE_FRAG, VERT } from "./shaders";
import { PARTICLE_FRAG, PARTICLE_VERT, particleGeometry } from "./particles";
import { sceneAt } from "./timeline";

/** Samples per frame: sub-pixel AA + lens (DOF) + shutter (motion blur) + wavelength band (dispersion). */
export const SAMPLES = 8;
/** Shutter as a fraction of a frame (180°). */
const SHUTTER = 0.5;
const PARTICLES = 60000;
/** Wavelength bands over the 8 samples (3 R · 3 G · 2 B), weighted so they average to white. */
const BANDS: [number, number, number, number][] = [
  [8 / 3, 0, 0, 1.455],
  [8 / 3, 0, 0, 1.455],
  [8 / 3, 0, 0, 1.455],
  [0, 8 / 3, 0, 1.47],
  [0, 8 / 3, 0, 1.47],
  [0, 8 / 3, 0, 1.47],
  [0, 0, 4, 1.492],
  [0, 0, 4, 1.492],
];

const GRAIN_FRAG = /* glsl */ `
uniform float seed;
uniform float amount;
float gh(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
  float n = gh(gl_FragCoord.xy + seed * 17.13) + gh(gl_FragCoord.xy * 1.37 - seed * 9.1) - 1.0;
  float luma = dot(inputColor.rgb, vec3(0.299, 0.587, 0.114));
  outputColor = vec4(inputColor.rgb + n * amount * (1.0 - 0.6 * luma), inputColor.a);
}`;

/** Film grain keyed to the frame number, so every render of a frame is identical. */
export class FilmGrain extends Effect {
  constructor(amount: number) {
    super("FilmGrain", GRAIN_FRAG, {
      blendFunction: BlendFunction.NORMAL,
      uniforms: new Map<string, THREE.Uniform>([
        ["seed", new THREE.Uniform(0)],
        ["amount", new THREE.Uniform(amount)],
      ]),
    });
  }
  setSeed(v: number) {
    this.uniforms.get("seed")!.value = v;
  }
}

const halton = (i: number, b: number) => {
  let f = 1;
  let r = 0;
  while (i > 0) {
    f /= b;
    r += f * (i % b);
    i = Math.floor(i / b);
  }
  return r;
};

const additive = {
  blending: THREE.CustomBlending,
  blendEquation: THREE.AddEquation,
  blendSrc: THREE.OneFactor,
  blendDst: THREE.OneFactor,
} as const;

export class FilmRenderer {
  private readonly renderer: THREE.WebGLRenderer;
  private readonly accum: THREE.WebGLRenderTarget;
  private readonly u: Record<string, THREE.IUniform>;
  private readonly fade: THREE.IUniform = { value: 1 };
  private readonly mats: THREE.ShaderMaterial[] = [];
  private readonly rmScene = new THREE.Scene();
  private readonly pScene = new THREE.Scene();
  private readonly quadCam = new THREE.Camera();
  private readonly composer: EffectComposer;
  private readonly grain: FilmGrain;
  private readonly lab: boolean;

  constructor(canvas: HTMLCanvasElement, width: number, height: number, lab = false) {
    this.lab = lab;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(1);
    this.renderer.setSize(width, height, false);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.NoToneMapping;
    this.accum = new THREE.WebGLRenderTarget(width, height, { type: THREE.HalfFloatType, depthBuffer: true });
    // one uniform set shared by the raymarch and the particles: same camera, lens, time
    this.u = {
      uRes: { value: new THREE.Vector2(width, height) },
      uTime: { value: 0 },
      uCamPos: { value: new THREE.Vector3() },
      uCamTarget: { value: new THREE.Vector3() },
      uFov: { value: 0.6 },
      uJitter: { value: new THREE.Vector2() },
      uLens: { value: new THREE.Vector2() },
      uAperture: { value: 0 },
      uFocus: { value: 10 },
      uWeight: { value: 1 / SAMPLES },
      uSeed: { value: 0 },
      uGrow: { value: 0 },
      uBand: { value: new THREE.Vector3(1, 1, 1) },
      uIor: { value: 1.47 },
      uHaze: { value: 0 },
      uLab: { value: lab ? 1 : 0 },
      uStage: { value: 0 },
      uMarkA: { value: new THREE.Vector4() },
      uMarkB: { value: new THREE.Vector4(0, 0, 0, 1) },
      uPhone: { value: new THREE.Vector4() },
      uPlaza: { value: new THREE.Vector4() },
      uShow: { value: new THREE.Vector4() },
      uA3a: { value: new THREE.Vector4() },
      uA3b: { value: new THREE.Vector4() },
      uA4a: { value: new THREE.Vector4() },
      uA4b: { value: new THREE.Vector4() },
      uA5a: { value: new THREE.Vector4() },
      uA5b: { value: new THREE.Vector4() },
      uBound: { value: new THREE.Vector4(0, 1.2, 0, 1) },
    };
    const quad = new THREE.PlaneGeometry(2, 2);
    const rm = new THREE.ShaderMaterial({
      vertexShader: VERT,
      fragmentShader: SCENE_FRAG,
      uniforms: this.u,
      ...additive,
      depthTest: true,
      depthWrite: true,
      depthFunc: THREE.AlwaysDepth,
    });
    this.rmScene.add(new THREE.Mesh(quad, rm));
    const pm = new THREE.ShaderMaterial({
      vertexShader: PARTICLE_VERT,
      fragmentShader: PARTICLE_FRAG,
      uniforms: this.u,
      ...additive,
      transparent: true,
      depthTest: true,
      depthWrite: false,
    });
    const points = new THREE.Points(particleGeometry(PARTICLES), pm);
    points.frustumCulled = false;
    this.pScene.add(points);
    const display = new THREE.Scene();
    const dm = new THREE.ShaderMaterial({
      vertexShader: VERT,
      fragmentShader: DISPLAY_FRAG,
      uniforms: { tAccum: { value: this.accum.texture }, uFade: this.fade },
      depthTest: false,
      depthWrite: false,
    });
    this.mats.push(rm, pm, dm);
    display.add(new THREE.Mesh(quad, dm));
    this.composer = new EffectComposer(this.renderer, { frameBufferType: THREE.HalfFloatType });
    this.composer.addPass(new RenderPass(display, this.quadCam));
    this.grain = new FilmGrain(0.028);
    this.composer.addPass(
      new EffectPass(
        this.quadCam,
        new BloomEffect({ mipmapBlur: true, intensity: 0.5, luminanceThreshold: 1.0, luminanceSmoothing: 0.3, radius: 0.7, levels: 8 }),
        new ToneMappingEffect({ mode: ToneMappingMode.AGX }),
        new VignetteEffect({ offset: 0.26, darkness: 0.55 }),
        this.grain,
      ),
    );
    this.composer.setSize(width, height, false);
    // the accumulation clears by hand: color once per frame, depth once per sample
    this.renderer.autoClear = false;
  }

  render(frame: number, fps: number) {
    const r = this.renderer;
    const u = this.u;
    r.setRenderTarget(this.accum);
    r.setClearColor(0x000000, 0);
    r.clear(true, true, false);
    for (let s = 0; s < SAMPLES; s++) {
      const k = frame * SAMPLES + s + 1;
      const time = (frame + ((s + 0.5) / SAMPLES - 0.5) * SHUTTER) / fps;
      const sc = sceneAt(time, this.lab);
      const rr = Math.sqrt((s + 0.5) / SAMPLES);
      const a = s * 2.399963 + frame * 0.618;
      const band = BANDS[(s + frame) % SAMPLES];
      u.uLens.value.set(rr * Math.cos(a), rr * Math.sin(a));
      u.uJitter.value.set(halton(k, 2) - 0.5, halton(k, 3) - 0.5);
      u.uTime.value = time;
      u.uCamPos.value.copy(sc.pos);
      u.uCamTarget.value.copy(sc.target);
      u.uFov.value = sc.fov;
      u.uFocus.value = sc.focus;
      u.uAperture.value = sc.aperture;
      u.uGrow.value = sc.grow;
      u.uHaze.value = sc.haze;
      u.uStage.value = sc.stage;
      u.uMarkA.value.copy(sc.markA);
      u.uMarkB.value.copy(sc.markB);
      u.uPhone.value.copy(sc.phone);
      u.uPlaza.value.copy(sc.plaza);
      u.uShow.value.copy(sc.show);
      u.uA3a.value.copy(sc.acts[0]);
      u.uA3b.value.copy(sc.acts[1]);
      u.uA4a.value.copy(sc.acts[2]);
      u.uA4b.value.copy(sc.acts[3]);
      u.uA5a.value.copy(sc.acts[4]);
      u.uA5b.value.copy(sc.acts[5]);
      u.uBound.value.copy(sc.bound);
      u.uBand.value.set(band[0], band[1], band[2]);
      u.uIor.value = band[3];
      u.uSeed.value = k;
      r.clear(false, true, false);
      r.render(this.rmScene, this.quadCam);
      // (no particles: the dust and sparks read as snow; the film is one clean object at a time)
    }
    r.setRenderTarget(null);
    this.fade.value = sceneAt(frame / fps, this.lab).fade;
    this.grain.setSeed(frame);
    this.composer.render(1 / fps);
    r.getContext().finish();
  }

  dispose() {
    this.composer.dispose();
    this.accum.dispose();
    this.mats.forEach((m) => m.dispose());
    this.renderer.dispose();
  }
}
