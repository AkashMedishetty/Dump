import * as THREE from "three";
import { N8AOPostPass } from "n8ao";
import { BloomEffect, DepthOfFieldEffect, EffectComposer, EffectPass, RenderPass, ToneMappingEffect, ToneMappingMode, VignetteEffect } from "postprocessing";
import { FilmGrain } from "../renderer";
import { WindowCookie, type Fonts } from "./textures";
import type { Photos } from "./pages";
import { buildFilmBook, type FilmBook } from "./filmBook";
import { bookAt } from "./bookTime";
import { buildLamp } from "./lamp";
import { canvasTexture, clamp, ease, kelvin, lerp, roomEnvironment, smoothstep } from "./util";
import { RectAreaLightUniformsLib } from "three/examples/jsm/lights/RectAreaLightUniformsLib.js";

RectAreaLightUniformsLib.init();
/** debug: comma list of parts to hide (REMOTION_BOOKDEBUG) */
const DEBUG = (process.env.REMOTION_BOOKDEBUG ?? "").split(",");

const DAY_BG = new THREE.Color(0xd6c9b5);
const DUSK_BG = new THREE.Color(0x14171f);
const DAY_GROUND = kelvin(3300);
const DUSK_GROUND = new THREE.Color(0x1a1d26);
const WHITE = new THREE.Color(1, 1, 1);
// the end: the pencilled full stop turns Electric Blue (#2563EB) — the PhE dot — before it ripples out
const BLUE = new THREE.Color(0x2563eb);
const GRAPHITE_DOT = new THREE.Color(0x2a2826);
/** The desk lamp stands behind-right of the book; its hood is sometimes in frame, top right. */
const LAMP_AT = new THREE.Vector3(27, 27, -17);
const LAMP_ELBOW = new THREE.Vector3(40, 52, -30);
const LAMP_FAR = new THREE.Vector3(70, 58, -60);

/** Pencil: tip offset along its local +x (body 15.5, cone 2.1, lead 0.55). */
const TIP = 15.5 / 2 + 2.1 + 0.55;

export class BookRenderer {
  readonly renderer: THREE.WebGLRenderer;
  private readonly composer: EffectComposer;
  private readonly scene = new THREE.Scene();
  private readonly camera: THREE.PerspectiveCamera;
  private readonly dof: DepthOfFieldEffect;
  private readonly grain: FilmGrain;
  private readonly focus = new THREE.Vector3();
  private readonly cookie = new WindowCookie(512);
  private readonly sun: THREE.SpotLight;
  private readonly sunTarget = new THREE.Object3D();
  private readonly hemi: THREE.HemisphereLight;
  private readonly lamp: THREE.SpotLight;
  private readonly lampTarget = new THREE.Object3D();
  private readonly lampModel = buildLamp();
  private book: FilmBook | null = null;
  private pencilRest = { p: new THREE.Vector3(), q: new THREE.Quaternion() };

  constructor(canvas: HTMLCanvasElement, width: number, height: number) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(1);
    this.renderer.setSize(width, height, false);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.NoToneMapping;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.camera = new THREE.PerspectiveCamera(38, width / height, 2, 1200);

    const { scene } = this;
    scene.background = DAY_BG.clone();
    scene.fog = new THREE.Fog(DAY_BG.clone(), 170, 440);
    scene.environment = roomEnvironment(this.renderer);
    scene.environmentIntensity = 0.22;

    this.composer = new EffectComposer(this.renderer, { frameBufferType: THREE.HalfFloatType, multisampling: 4 });
    this.composer.addPass(new RenderPass(scene, this.camera));
    const ao = new N8AOPostPass(scene, this.camera, width, height);
    ao.configuration.aoRadius = 1.8;
    ao.configuration.distanceFalloff = 1.2;
    ao.configuration.intensity = 2.4;
    ao.configuration.color = new THREE.Color(0x2a1e14);
    ao.configuration.halfRes = false;
    ao.configuration.gammaCorrection = false;
    ao.setQualityMode("High");
    this.composer.addPass(ao);
    this.dof = new DepthOfFieldEffect(this.camera, { focusDistance: 90, focusRange: 34, bokehScale: 2.4, resolutionScale: 0.75 });
    this.dof.target = this.focus;
    this.grain = new FilmGrain(0.034);
    this.composer.addPass(
      new EffectPass(
        this.camera,
        this.dof,
        new BloomEffect({ mipmapBlur: true, intensity: 0.32, luminanceThreshold: 1.1, luminanceSmoothing: 0.3, radius: 0.72, levels: 7 }),
        new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
        new VignetteEffect({ offset: 0.3, darkness: 0.38 }),
        this.grain,
      ),
    );
    this.composer.setSize(width, height, false);

    // ─── light: a window we never see, a hemisphere of sky and desk, a desk lamp for the night
    this.sun = new THREE.SpotLight(kelvin(5800), 7, 0, 0.17, 0.12, 0);
    this.sun.map = this.cookie.texture;
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.radius = 4;
    this.sun.shadow.bias = -0.0002;
    this.sun.shadow.normalBias = 0.03;
    this.sun.shadow.camera.near = 120;
    this.sun.shadow.camera.far = 380;
    this.sun.target = this.sunTarget;
    this.hemi = new THREE.HemisphereLight(kelvin(7200), kelvin(3300), 0.7);
    const lampCookie = canvasTexture(256, 256, (ctx, w, h) => {
      ctx.fillStyle = "#000";
      ctx.fillRect(0, 0, w, h);
      const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
      g.addColorStop(0, "#fff");
      g.addColorStop(0.3, "#f2f2f2");
      g.addColorStop(0.55, "#a8a8a8");
      g.addColorStop(0.78, "#383838");
      g.addColorStop(1, "#000");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);
    });
    this.lamp = new THREE.SpotLight(kelvin(3400), 0, 0, 0.5, 0.9, 0);
    this.lamp.map = lampCookie;
    this.lamp.castShadow = true;
    this.lamp.shadow.mapSize.set(2048, 2048);
    this.lamp.shadow.radius = 5;
    this.lamp.shadow.bias = -0.0003;
    this.lamp.shadow.normalBias = 0.03;
    this.lamp.shadow.camera.near = 8;
    this.lamp.shadow.camera.far = 120;
    this.lamp.position.copy(LAMP_AT);
    this.lamp.target = this.lampTarget;
    scene.add(this.sun, this.sunTarget, this.hemi, this.lamp, this.lampTarget, this.lampModel.root);
  }

  build(fonts: Fonts, photo: HTMLImageElement | null, photos: Photos = {}) {
    const aniso = Math.min(8, this.renderer.capabilities.getMaxAnisotropy());
    const b = buildFilmBook(fonts, aniso, photo, photos);
    this.book = b;
    this.scene.add(b.root);
    // the pencil lies right of the book, clear of the titles (lower left)
    b.pencil.position.set(19, b.pencil.position.y, 12.5);
    b.pencil.rotation.y = 2.2;
    this.pencilRest.p.copy(b.pencil.position);
    this.pencilRest.q.copy(b.pencil.quaternion);
    this.lampModel.pose(LAMP_AT, new THREE.Vector3(1, 0, 0.5), LAMP_ELBOW, LAMP_FAR);
  }

  private readonly v = new THREE.Vector3();
  private readonly q = new THREE.Quaternion();
  private readonly dir = new THREE.Vector3();

  /** The pencil: at rest on the desk, or held at ~50° with its tip at `tip`. */
  private posePencil(k: number, tip: THREE.Vector3, dir: [number, number, number] = [-0.42, -0.72, -0.55]) {
    const p = this.book!.pencil;
    // held by a right hand: the body runs back toward the reader and to the right
    this.dir.set(dir[0], dir[1], dir[2]).normalize();
    this.q.setFromUnitVectors(new THREE.Vector3(1, 0, 0), this.dir);
    // keep a hex face roughly toward the lamp
    const held = this.v.copy(tip).addScaledVector(this.dir, -TIP);
    const u = ease.inOutCubic(clamp(k));
    p.position.lerpVectors(this.pencilRest.p, held, u);
    // an arc through the air rather than a slide across the desk
    p.position.y += Math.sin(Math.PI * u) * 6;
    p.quaternion.slerpQuaternions(this.pencilRest.q, this.q, u);
  }

  private readonly dotW = new THREE.Vector3();

  render(t: number, frame: number) {
    const b = this.book;
    if (!b) return;
    const s = bookAt(t);

    // ─── the book (first: the camera may lock onto a point on the cover)
    const bo = ease.outBack(s.open, 1.25);
    const a = bo > 1 ? 2 - bo : bo;
    b.cover.rotation.z = a * Math.PI;
    b.cover.updateMatrixWorld(true);
    b.labelDot.getWorldPosition(this.dotW);
    const up = ease.outBack(s.tagUp, 1.4);
    const tf = Math.max(s.fold[0], s.tagFold);
    b.tagline.rotation.x = lerp(lerp(Math.PI / 2 - 0.004, -0.04, up), Math.PI / 2 - 0.004, tf);
    b.tagline.visible = s.tagUp > 0 && tf < 0.999;
    b.setTaglineFlat(tf >= 0.999 && s.tagUp > 0);
    b.leaves.forEach((l, k) => l.update(ease.inOutSine(clamp((s.turns[k] - 0.15) / 0.85))));
    b.hall.update(s.rise[3], s.rise[3] > 0.0005);
    b.hall.setPull(s.pull, 0);
    const acts: Record<number, [number, number]> = { 1: [s.fan, 0], 2: s.site, 4: s.globe, 5: s.pav, 6: s.stage, 7: s.gala };
    for (const [k, p] of Object.entries(b.pops)) {
      const n = Number(k);
      p.rise(s.rise[n]);
      p.act(acts[n][0], acts[n][1], t);
    }
    b.setGo(s.go);
    b.headset.visible = t < 20.6;
    b.labelDot.visible = s.tapped;
    // flat colour, no halo (brand: no glows): the dot itself turns blue and lights a little
    b.labelGlow.visible = false;
    {
      const m = b.labelDot.material as THREE.MeshStandardMaterial;
      const g = Math.min(1, s.glow * 1.6);
      m.color.copy(GRAPHITE_DOT).lerp(BLUE, g);
      m.metalness = 0.35 * (1 - g);
      m.emissive.copy(BLUE).multiplyScalar(0.55 * g);
    }

    // ─── camera (locks onto the exact full stop for the hook and the end)
    const c = s.cam;
    const X = lerp(c.tgt[0], this.dotW.x, s.lockDot);
    const Y = lerp(c.tgt[1], this.dotW.y, s.lockDot);
    const Z = lerp(c.tgt[2], this.dotW.z, s.lockDot);
    this.camera.fov = c.fov * (1 - 0.055 * s.punch);
    this.camera.near = Math.max(0.15, Math.min(2, c.d * 0.06));
    this.camera.updateProjectionMatrix();
    this.camera.position.set(X + Math.sin(c.az) * Math.cos(c.el) * c.d, Y + Math.sin(c.el) * c.d, Z + Math.cos(c.az) * Math.cos(c.el) * c.d);
    this.camera.lookAt(X, Y, Z);
    if (s.shake > 0.001) {
      // a short handheld jolt, deterministic in time
      const k = s.shake * 0.006;
      this.camera.rotateX(Math.sin(t * 93.1) * k + Math.sin(t * 57.3) * k * 0.6);
      this.camera.rotateY(Math.sin(t * 71.7 + 1.3) * k);
    }
    this.camera.updateMatrixWorld(true);
    this.focus.set(lerp(c.f[0], this.dotW.x, s.lockDot), lerp(c.f[1], this.dotW.y, s.lockDot), lerp(c.f[2], this.dotW.z, s.lockDot));
    this.dof.cocMaterial.focusRange = c.fr;

    // ─── the pencil: the tap of the hook, the GO ring on the cue sheet
    const pc = s.pencil;
    if (pc.mode === "rest" || pc.k <= 0) {
      b.pencil.position.copy(this.pencilRest.p);
      b.pencil.quaternion.copy(this.pencilRest.q);
    } else if (pc.mode === "hook") {
      // comes down, taps on the beat, lifts
      const d = pc.w - 0.625;
      const lift = d < 0 ? Math.min(0.9, -d * 3.2) : Math.min(1.4, d * d * 6);
      const tip = this.v.copy(this.dotW).setY(this.dotW.y + 0.012 + lift).clone();
      this.posePencil(pc.k, tip, [-0.85, -0.5, -0.18]);
    } else {
      const w = pc.w;
      const ang = -0.12;
      const th = 0.2 + (Math.PI * 2 + 0.3) * w;
      const ex = Math.cos(th) * 0.873;
      const ez = Math.sin(th) * 0.598;
      const tip = this.v.set(b.goAt.x + ex * Math.cos(ang) - ez * Math.sin(ang), b.goAt.y + 0.05 + (w <= 0 || w >= 1 ? 0.6 : 0), b.goAt.z + ex * Math.sin(ang) + ez * Math.cos(ang)).clone();
      this.posePencil(pc.k, tip);
    }

    // ─── light
    const L = s.light;
    const lampK = clamp(L.lamp);
    const r = 230;
    this.sunTarget.position.set(-2 - 4 * smoothstep(13, 15, t), 0, 0);
    this.sun.position.set(Math.sin(L.az) * Math.cos(L.el) * r, Math.sin(L.el) * r, Math.cos(L.az) * Math.cos(L.el) * r).add(this.sunTarget.position);
    kelvin(L.k, this.sun.color);
    this.sun.intensity = L.sun;
    this.sun.visible = L.sun > 0.01;
    kelvin(L.sky, this.hemi.color);
    this.hemi.intensity = L.hemi;
    const dark = smoothstep(0.05, 1, 1 - clamp(L.sun / 7));
    this.hemi.groundColor.lerpColors(DAY_GROUND, DUSK_GROUND, dark);
    (this.scene.background as THREE.Color).lerpColors(DAY_BG, DUSK_BG, dark);
    this.scene.fog!.color.lerpColors(DAY_BG, DUSK_BG, dark);
    this.scene.environmentIntensity = lerp(0.22, 0.035, dark);
    this.lampTarget.position.set(L.lampT[0], L.lampT[1], L.lampT[2]);
    const dist = LAMP_AT.distanceTo(this.lampTarget.position);
    this.lamp.angle = Math.atan(L.lampPool / dist) / (1 - 0.9 * 0.35);
    kelvin(3400, this.lamp.color).lerp(WHITE, 0.35);
    this.lamp.intensity = 13 * smoothstep(0.02, 1, lampK) * Math.max(1, L.lamp);
    this.lamp.visible = lampK > 0.01;
    this.lampModel.root.visible = dark > 0.3;
    this.lampModel.pose(LAMP_AT, this.lampTarget.position, LAMP_ELBOW, LAMP_FAR);
    this.lampModel.bulbMat.color.copy(kelvin(2700)).multiplyScalar(0.3 + 6 * lampK);
    // the leaves sway at the window
    const sway = Math.sin(t * 0.55) * 0.7 + Math.sin(t * 1.31 + 1.2) * 0.3 + Math.sin(t * 3.1) * 0.08;
    if (this.sun.visible) this.cookie.update(sway);
    this.renderer.toneMappingExposure = L.exposure;

    if (DEBUG.includes("stage")) b.pops[6].group.visible = false;
    if (DEBUG.includes("pencil")) b.pencil.visible = false;
    if (DEBUG.includes("lamp")) this.lamp.visible = false;
    if (DEBUG.includes("beams")) b.pops[6].group.traverse((o) => { if ((o as THREE.Mesh).material && ((o as THREE.Mesh).material as THREE.Material).type === "ShaderMaterial") o.visible = false; });
    if (DEBUG.includes("area")) b.pops[6].group.traverse((o) => { if ((o as THREE.Light).isLight) o.visible = false; });
    this.grain.setSeed(frame % 997);
    this.composer.render(1 / 60);
  }
}
