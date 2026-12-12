// Audios 7 "Cue 7" round 2: every physical object in real three.js 3D (PBR, HDRI env, key + rim, N8AO, DoF,
// bloom, AgX, grain, a green fluid swirl between worlds). Every value is a pure function of t (s) so frames are exact.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { Reflector } from "three/examples/jsm/objects/Reflector.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { BlendFunction, BloomEffect, DepthOfFieldEffect, Effect, EffectComposer, EffectPass, RenderPass, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { N8AOPostPass } from "n8ao";
import { BEAT, G, GO, act, beatPulse, cl, expoIn, expoInOut, expoOut, lerp, pr, rand, settle, sineInOut } from "./kit";

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const GREEN = new THREE.Color("#87BE45");
const RED = new THREE.Color("#E8352B");
const TUNG = new THREE.Color("#FFB466");
const COOL = new THREE.Color("#A9C8FF");
const NEUTRAL = new THREE.Color("#E6ECF5");

// ------------------------------------------------------------------ procedural textures (seeded, deterministic)
let S = 7;
const rnd = () => ((S = (S * 1664525 + 1013904223) >>> 0), S / 4294967296);
const tex = (w: number, h: number, draw: (g: CanvasRenderingContext2D, c: HTMLCanvasElement) => void, rep: [number, number] = [1, 1], srgb = false) => {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const g = c.getContext("2d")!;
  draw(g, c);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rep[0], rep[1]);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.anisotropy = 8;
  return t;
};
const speckle = (g: CanvasRenderingContext2D, c: HTMLCanvasElement, base: number, amp: number, blur = 0) => {
  const d = g.createImageData(c.width, c.height);
  for (let i = 0; i < c.width * c.height; i++) {
    const v = base + (rnd() - 0.5) * 2 * amp;
    d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v;
    d.data[i * 4 + 3] = 255;
  }
  g.putImageData(d, 0, 0);
  if (blur > 0) {
    g.globalAlpha = 0.7;
    g.filter = `blur(${blur}px)`;
    g.drawImage(c, 0, 0);
    g.filter = "none";
    g.globalAlpha = 1;
  }
};

type Mats = ReturnType<typeof makeMats>;
const makeMats = () => {
  const powderT = tex(512, 512, (g, c) => speckle(g, c, 128, 70, 1.6), [3, 3]);
  const coatT = tex(512, 512, (g, c) => speckle(g, c, 128, 90, 2.5), [6, 6]);
  const fibreT = tex(1024, 256, (g, c) => {
    g.fillStyle = "#4a4a47";
    g.fillRect(0, 0, c.width, c.height);
    for (let i = 0; i < 9000; i++) {
      const x = rnd() * c.width;
      const y = rnd() * c.height;
      const l = 4 + rnd() * 18;
      const a = (rnd() - 0.5) * 0.9;
      g.strokeStyle = rnd() < 0.5 ? `rgba(255,255,250,${0.03 + rnd() * 0.07})` : `rgba(0,0,0,${0.08 + rnd() * 0.12})`;
      g.lineWidth = 0.6 + rnd();
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x + Math.sin(a) * l, y + Math.cos(a) * l);
      g.stroke();
    }
  }, [6, 1], true);
  // perforated steel grille (height/albedo mask, linear): staggered 16 px pitch, 7 x 2 tiles on the 1.07 m face = 9.5 mm holes pitch
  const grilleT = tex(256, 256, (g) => {
    g.fillStyle = "#b4b4b4";
    g.fillRect(0, 0, 256, 256);
    for (let r = 0; r < 17; r++)
      for (let k = 0; k < 17; k++) {
        const x = k * 16 + (r % 2) * 8;
        const y = r * 16;
        const gr = g.createRadialGradient(x, y, 3.2, x, y, 6.2);
        gr.addColorStop(0, "#000");
        gr.addColorStop(0.75, "#000");
        gr.addColorStop(1, "rgba(0,0,0,0)");
        g.fillStyle = gr;
        g.beginPath();
        g.arc(x, y, 6.2, 0, Math.PI * 2);
        g.fill();
      }
  }, [7, 2]);
  // a deck's needle-felt carpet top
  const carpetT = tex(256, 256, (g, c) => speckle(g, c, 128, 120, 0.5), [3, 2]);
  // LED cabinet face (sRGB): 8 x 8 sockets per 500 mm cabinet, a louvre ridge over each row, mould marks
  const maskT = tex(256, 256, (g) => {
    g.fillStyle = "#0a0b0b";
    g.fillRect(0, 0, 256, 256);
    for (let r = 0; r < 8; r++) {
      g.fillStyle = "#1d1f1f";
      g.fillRect(0, r * 32 + 3, 256, 3);
      g.fillStyle = "#030303";
      g.fillRect(0, r * 32 + 6, 256, 2);
      for (let k = 0; k < 8; k++) {
        const x = k * 32 + 16;
        const y = r * 32 + 17;
        g.fillStyle = "#171818";
        g.beginPath();
        g.arc(x, y, 9.5, 0, Math.PI * 2);
        g.fill();
        g.fillStyle = "#050505";
        g.beginPath();
        g.arc(x, y, 6.5, 0, Math.PI * 2);
        g.fill();
      }
    }
    g.strokeStyle = "#262828";
    g.lineWidth = 3;
    g.strokeRect(1.5, 1.5, 253, 253);
  }, [1, 1], true);
  // stage-floor tape (sRGB + alpha): spike marks at deck corners, centre marks, a gaffer cable run, a downstage edge line
  const tapeT = tex(2048, 1366, (g) => {
    g.clearRect(0, 0, 2048, 1366);
    const px = 2048 / 24; // 24 m x 16 m, origin at x -12, z -6
    const P = (x: number, z: number) => [(x + 12) * px, (z + 6) * px];
    const strip = (x: number, z: number, len: number, ang: number, col: string, wd = 0.05) => {
      const [u, v] = P(x, z);
      g.save();
      g.translate(u, v);
      g.rotate(ang);
      g.fillStyle = col;
      g.fillRect(0, -(wd * px) / 2, len * px, wd * px);
      g.restore();
    };
    for (const [x, z, w, d] of DECKS) {
      for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
        const cx = x + (sx * w) / 2;
        const cz = z + (sz * d) / 2;
        strip(cx, cz, 0.16, sx < 0 ? 0 : Math.PI, "rgba(236,238,232,0.92)", 0.025);
        strip(cx, cz, 0.16, sz < 0 ? Math.PI / 2 : -Math.PI / 2, "rgba(236,238,232,0.92)", 0.025);
      }
    }
    for (let z = -3.5; z <= 2.6; z += 0.5) strip(-0.05, z, 0.1, 0, "rgba(236,238,232,0.85)", 0.025);
    for (const [x, z, c] of [[-1.6, 2.4, "rgba(232,197,71,0.9)"], [1.5, 2.3, "rgba(232,197,71,0.9)"], [0, 2.5, "rgba(135,190,69,0.9)"], [-3.2, 1.8, "rgba(200,64,46,0.9)"], [3.4, 1.9, "rgba(60,111,216,0.9)"]] as [number, number, string][]) {
      strip(x - 0.08, z - 0.08, 0.22, Math.PI / 4, c, 0.03);
      strip(x - 0.08, z + 0.08, 0.22, -Math.PI / 4, c, 0.03);
    }
    strip(-11, 2.95, 22, 0, "rgba(236,238,232,0.55)", 0.05);
    strip(-6.2, -3.4, 7.4, 0.62, "rgba(14,14,14,0.96)", 0.075);
    strip(-9, -1, 4.5, 0.05, "rgba(14,14,14,0.96)", 0.075);
  }, [1, 1], true);
  const brushT = tex(64, 512, (g, c) => {
    speckle(g, c, 150, 20);
    for (let i = 0; i < 900; i++) {
      g.strokeStyle = `rgba(${rnd() < 0.5 ? "255,255,255" : "0,0,0"},${0.05 + rnd() * 0.12})`;
      g.lineWidth = 0.5 + rnd();
      const x = rnd() * 64;
      g.beginPath();
      g.moveTo(x, 0);
      g.lineTo(x + (rnd() - 0.5) * 2, 512);
      g.stroke();
    }
  }, [1, 4]);
  const woodT = tex(512, 512, (g) => {
    for (let y = 0; y < 512; y++) {
      const v = 0.5 + 0.25 * Math.sin(y * 0.11 + Math.sin(y * 0.013) * 6) + 0.15 * Math.sin(y * 0.53);
      g.fillStyle = `rgb(${120 + 50 * v},${86 + 36 * v},${54 + 22 * v})`;
      g.fillRect(0, y, 512, 1);
    }
    for (let i = 0; i < 400; i++) {
      g.fillStyle = `rgba(40,25,10,${rnd() * 0.12})`;
      g.fillRect(rnd() * 512, rnd() * 512, 30 + rnd() * 120, 1);
    }
  }, [2, 1], true);
  const floorT = tex(1024, 1024, (g, c) => {
    speckle(g, c, 92, 26, 1);
    for (let i = 0; i < 240; i++) {
      // mop streaks and worn paths: long soft strokes, glossier or duller than the floor
      const x = rnd() * 1024;
      const y = rnd() * 1024;
      const l = 120 + rnd() * 420;
      const a = (rnd() - 0.5) * 0.5 + (rnd() < 0.5 ? 0 : Math.PI / 2);
      g.strokeStyle = `rgba(${rnd() < 0.55 ? "0,0,0" : "255,255,255"},${0.05 + rnd() * 0.09})`;
      g.lineWidth = 8 + rnd() * 46;
      g.lineCap = "round";
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
      g.stroke();
    }
    for (let i = 0; i < 1400; i++) {
      // scuffs: short dull marks
      const x = rnd() * 1024;
      const y = rnd() * 1024;
      const a = rnd() * Math.PI;
      const l = 3 + rnd() * 16;
      g.strokeStyle = `rgba(255,255,255,${0.1 + rnd() * 0.25})`;
      g.lineWidth = 0.8 + rnd() * 1.6;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
      g.stroke();
    }
    for (let i = 0; i < 70; i++) {
      const x = rnd() * 512;
      const y = rnd() * 512;
      const r = 20 + rnd() * 90;
      const gr = g.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, `rgba(${rnd() < 0.5 ? "0,0,0" : "255,255,255"},${0.25 * rnd()})`);
      gr.addColorStop(1, "rgba(0,0,0,0)");
      g.fillStyle = gr;
      g.fillRect(x - r, y - r, 2 * r, 2 * r);
    }
  }, [24, 24]);
  const fresnelT = tex(256, 256, (g) => {
    for (let r = 128; r > 0; r -= 4) {
      const k = r / 128;
      g.fillStyle = `rgb(${255 * (0.55 + 0.45 * (1 - k))},${255 * (0.55 + 0.45 * (1 - k))},${255 * (0.55 + 0.45 * (1 - k))})`;
      g.beginPath();
      g.arc(128, 128, r, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = "rgba(0,0,0,0.35)";
      g.lineWidth = 1.2;
      g.stroke();
    }
  });
  // a GO lens (colour, sRGB): hot core, Fresnel grooves, one bright ring, a dark rim, a glass window highlight
  const lensT = tex(512, 512, (g) => {
    g.fillStyle = "#020401";
    g.fillRect(0, 0, 512, 512);
    for (let r = 252; r > 0; r -= 5) {
      const k = r / 252;
      const ring = Math.exp(-Math.pow((k - 0.7) / 0.05, 2));
      const core = Math.pow(cl(1 - k / 0.42), 1.6);
      const v = Math.min(1, 0.16 + 0.1 * Math.pow(1 - k, 2) + 0.75 * ring + 0.95 * core);
      const w = Math.pow(core, 2.2);
      g.fillStyle = `rgb(${Math.round(255 * v * (0.42 + 0.58 * w))},${Math.round(255 * v * (0.72 + 0.28 * w))},${Math.round(255 * v * (0.2 + 0.75 * w))})`;
      g.beginPath();
      g.arc(256, 256, r, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = "rgba(0,0,0,0.45)";
      g.lineWidth = 1.4;
      g.stroke();
    }
    g.strokeStyle = "rgba(0,0,0,0.9)";
    g.lineWidth = 14;
    g.beginPath();
    g.arc(256, 256, 248, 0, Math.PI * 2);
    g.stroke();
    g.save();
    g.translate(256, 256);
    g.rotate(-0.7);
    g.translate(0, -160);
    g.scale(2.2, 0.6);
    const hl = g.createRadialGradient(0, 0, 0, 0, 0, 40);
    hl.addColorStop(0, "rgba(255,255,255,0.4)");
    hl.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = hl;
    g.fillRect(-40, -40, 80, 80);
    g.restore();
  }, [1, 1], true);
  // engraved traffolyte labels: black face, the white core showing through the cut letters
  const label = (text: string, w: number, h: number) =>
    tex(w, h, (g) => {
      g.fillStyle = "#0c0d0d";
      g.fillRect(0, 0, w, h);
      g.fillStyle = "#e6e8e3";
      g.font = `600 ${Math.round(h * 0.6)}px "Saira Condensed", "Arial Narrow", "Helvetica Neue", sans-serif`;
      (g as unknown as { letterSpacing: string }).letterSpacing = `${Math.round(h * 0.08)}px`;
      g.textAlign = "center";
      g.textBaseline = "middle";
      g.fillText(text, w / 2, h / 2 + h * 0.04);
      g.strokeStyle = "rgba(255,255,255,0.14)";
      g.lineWidth = 2;
      g.strokeRect(2, 2, w - 4, h - 4);
    }, [1, 1], true);
  const sbT = label("STANDBY", 448, 128);
  const goT = label("GO", 256, 112);
  const seamT = tex(256, 256, (g) => {
    g.fillStyle = "#1c1d1e";
    g.fillRect(0, 0, 256, 256);
    g.fillStyle = "#020202";
    g.fillRect(0, 0, 256, 3);
    g.fillRect(0, 0, 3, 256);
  }, [16, 9]);
  return {
    powder: new THREE.MeshPhysicalMaterial({ color: 0x0f1011, roughness: 0.58, roughnessMap: powderT, bumpMap: powderT, bumpScale: 0.9, clearcoat: 0.22, clearcoatRoughness: 0.42 }),
    coat: new THREE.MeshStandardMaterial({ color: 0x0c0d0d, roughness: 0.82, roughnessMap: coatT, bumpMap: coatT, bumpScale: 1.6 }),
    rubber: new THREE.MeshStandardMaterial({ color: 0x080808, roughness: 0.62 }),
    chrome: new THREE.MeshStandardMaterial({ color: 0xd9dbde, metalness: 1, roughness: 0.16 }),
    steel: new THREE.MeshStandardMaterial({ color: 0x2c2e31, metalness: 0.9, roughness: 0.38, roughnessMap: powderT }),
    cast: new THREE.MeshStandardMaterial({ color: 0x44474b, metalness: 0.85, roughness: 0.46, bumpMap: coatT, bumpScale: 1.2 }),
    // round 6: a pro woofer cone is black treated paper, not tan hi-fi paper. Under the hot tungsten key the old cone read
    // tan mostly through its specular, so: albedo about 0.006 (the fibre map only grains it, a touch cool), specular cut to
    // 0.25 and cooled, rough 0.82. The fibre stays in the bump, so the cone's shape and its beat pushes still read.
    cone: new THREE.MeshPhysicalMaterial({ color: 0x55595f, map: fibreT, roughness: 0.82, specularIntensity: 0.25, specularColor: new THREE.Color(0xd0dcee), bumpMap: fibreT, bumpScale: 2.2, side: THREE.DoubleSide }),
    // round 7: woofer flange only (M.cast is shared). A pro driver's flange is black satin-painted cast, not bare metal:
    // under the tungsten key the cast metal's specular read as a bronze hi-fi ring. Low, cooled specular like the cone.
    flange: new THREE.MeshPhysicalMaterial({ color: 0x0e0f11, roughness: 0.5, specularIntensity: 0.5, specularColor: new THREE.Color(0xd0dcee), bumpMap: coatT, bumpScale: 1.2 }),
    capGlass: new THREE.MeshPhysicalMaterial({ color: 0x050605, roughness: 0.18, clearcoat: 1, clearcoatRoughness: 0.05, emissive: new THREE.Color(1, 1, 1), emissiveMap: lensT, emissiveIntensity: 0 }),
    grille: new THREE.MeshStandardMaterial({ color: 0x08090a, map: grilleT, aoMap: grilleT, roughness: 0.34, bumpMap: grilleT, bumpScale: 2.4 }),
    // round 5: line-array cabinets are black (textured black paint), so the hang never reads brown/copper under the key
    laCoat: new THREE.MeshStandardMaterial({ color: 0x050506, roughness: 0.52, roughnessMap: coatT, bumpMap: coatT, bumpScale: 1.2 }),
    alu: new THREE.MeshStandardMaterial({ color: 0xc4c8cc, metalness: 1, roughness: 0.3, roughnessMap: brushT }),
    wood: new THREE.MeshStandardMaterial({ color: 0xffffff, map: woodT, roughness: 0.72, bumpMap: woodT, bumpScale: 0.6 }),
    floor: new THREE.MeshStandardMaterial({ color: 0x030304, roughness: 0.62, roughnessMap: floorT, metalness: 0.0, envMapIntensity: 0.4 }),
    carpet: new THREE.MeshStandardMaterial({ color: 0x0c0c0d, roughness: 0.97, roughnessMap: carpetT, bumpMap: carpetT, bumpScale: 0.9 }),
    mask: new THREE.MeshStandardMaterial({ color: 0xffffff, map: maskT, bumpMap: maskT, bumpScale: 1.4, roughness: 0.5 }),
    tape: new THREE.MeshStandardMaterial({ color: 0xffffff, map: tapeT, roughness: 0.68, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }),
    ledGlow: new THREE.ShaderMaterial({ vertexShader: LED_VERT, fragmentShader: LED_FRAG, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }),
    lensRed: new THREE.MeshPhysicalMaterial({ color: 0x1a0402, roughness: 0.06, clearcoat: 1, clearcoatRoughness: 0.03, emissive: RED.clone(), emissiveMap: fresnelT, emissiveIntensity: 0.2 }),
    lensGreen: new THREE.MeshPhysicalMaterial({ color: 0x030602, roughness: 0.06, clearcoat: 1, clearcoatRoughness: 0.03, emissive: new THREE.Color(1, 1, 1), emissiveMap: lensT, emissiveIntensity: 0.2 }),
    labelSB: new THREE.MeshStandardMaterial({ color: 0xffffff, map: sbT, bumpMap: sbT, bumpScale: -1.2, roughness: 0.36 }),
    labelGO: new THREE.MeshStandardMaterial({ color: 0xffffff, map: goT, bumpMap: goT, bumpScale: -1.2, roughness: 0.36 }),
    headLens: new THREE.MeshPhysicalMaterial({ color: 0x050607, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.02, emissive: new THREE.Color(1, 1, 1), emissiveMap: fresnelT, emissiveIntensity: 0 }),
    panel: new THREE.MeshStandardMaterial({ color: 0xffffff, map: seamT, roughness: 0.7 }),
    figure: new THREE.MeshStandardMaterial({ color: new THREE.Color(0.005, 0.005, 0.006), roughness: 0.75 }),
    confetti: new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 0.35, roughness: 0.38, side: THREE.DoubleSide }),
  };
};

// ------------------------------------------------------------------ beams: soft volumetric cone (noise, falloff, no hard edge)
const BEAM_VERT = /* glsl */ `
varying vec3 vW; varying vec3 vN; varying float vT;
void main(){ vT = 1.0 - uv.y; vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`;
const BEAM_FRAG = /* glsl */ `
uniform vec3 uColor; uniform float uI; uniform float uTime;
varying vec3 vW; varying vec3 vN; varying float vT;
float h3(vec3 p){ p = fract(p*0.3183099 + 0.1); p *= 17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float n3(vec3 x){ vec3 i = floor(x); vec3 f = fract(x); f = f*f*(3.0-2.0*f);
  return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a = 0.5, s = 0.0; for(int k=0;k<4;k++){ s += a*n3(p); p = p*2.03 + 1.7; a *= 0.5; } return s; }
void main(){
  vec3 Vd = normalize(cameraPosition - vW);
  float edge = pow(abs(dot(normalize(vN), Vd)), 1.8);
  float fall = 1.0/(1.0 + 5.0*vT) * smoothstep(1.0, 0.55, vT);
  float n = fbm(vW*1.3 + vec3(0.0, -uTime*0.22, uTime*0.09));
  float hot = pow(1.0 - vT, 18.0) * 2.5;
  float a = uI * (edge*fall*(0.25 + 1.1*n*n) + hot*edge);
  gl_FragColor = vec4(uColor*a, 1.0);
}`;
const beamMat = () =>
  new THREE.ShaderMaterial({
    vertexShader: BEAM_VERT,
    fragmentShader: BEAM_FRAG,
    uniforms: { uColor: { value: new THREE.Color(1, 1, 1) }, uI: { value: 0 }, uTime: { value: 0 } },
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    blending: THREE.AdditiveBlending,
  });

// ------------------------------------------------------------------ post: grain + green fluid swirl (webgl-fluid-simulation-style dye)
const GRAIN = /* glsl */ `
uniform float seed; uniform float amount;
float gh(vec2 p){ vec3 p3 = fract(vec3(p.xyx)*0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x+p3.y)*p3.z); }
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor){
  float n = gh(gl_FragCoord.xy + seed*17.13) + gh(gl_FragCoord.xy*1.37 - seed*9.1) - 1.0;
  float l = dot(inputColor.rgb, vec3(0.299,0.587,0.114));
  outputColor = vec4(inputColor.rgb + n*amount*(1.0 - 0.6*l), inputColor.a);
}`;
class Grain extends Effect {
  constructor(amount: number) {
    super("Grain", GRAIN, { blendFunction: BlendFunction.NORMAL, uniforms: new Map([["seed", new THREE.Uniform(0)], ["amount", new THREE.Uniform(amount)]]) });
  }
}
// round 5: the GO transition is a push through the cue light's lens: a crisp chromatic ring rides the lens rim out of
// frame, a short flash of brand green covers the cut, and the next world is revealed in a different way at every GO
// (iris from the dust cap, beam rays, LED pixel drop-out, an 8-blade aperture, a centre-split curtain). Linear HDR, pre-AgX.
const LENS = /* glsl */ `
uniform vec2 lC; uniform float lR; uniform float lRing; uniform float lDbl; uniform float lBl; uniform float lRot;
uniform float lFl; uniform float lMode; uniform float lK; uniform vec2 lIC; uniform float lAsp; uniform float lOp;
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float polyR(vec2 p, float n, float rot){
  float r = length(p);
  if (n < 2.5) return r;
  float k = 6.2831853 / n;
  float m = mod(atan(p.y, p.x) + rot, k) - 0.5 * k;
  return r * cos(m) / cos(0.5 * k);
}
float ringAt(float d, float R, float w){ return exp(-pow((d - R) / w, 2.0)); }
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor){
  if (lRing <= 0.0 && lFl <= 0.0) { outputColor = inputColor; return; }
  vec3 col = inputColor.rgb;
  vec3 G = vec3(0.243, 0.515, 0.06);
  // round 6: the flash green. #87BE45 x 1.15 tonemapped to pale sage under AgX; this input lands near (111,161,58) sRGB,
  // the site green's own saturation at a lower value (frame luma about 135, under 150). No white.
  vec3 GF = vec3(0.085, 0.45, 0.004);
  if (lRing > 0.0) {
    vec2 p = (uv - lC) * vec2(lAsp, 1.0);
    float d = polyR(p, lBl, lRot);
    float w = 0.0022 + 0.01 * lR;
    // round 7: the push ring is green, not pale lime ((0.75, 1, 0.6) times the chromatic weights). At this gain the edge
    // highlights' (0.42, 1, 0.28) still tonemaps near-white under AgX (pass 1 looked unchanged), so the ring takes the flash
    // green GF, the GO2 iris edge's colour: about rgb 163,205,115 over black. The red/blue radius split stays, unweighted,
    // and the second ring (GO3, GO5) is the same green.
    vec3 ring = vec3(ringAt(d, lR * 1.008, w), ringAt(d, lR, w), ringAt(d, lR * 0.992, w));
    if (lDbl > 0.5) ring += 0.55 * vec3(ringAt(d, lR * 0.84, 0.8 * w));
    float inside = smoothstep(lR + w, lR - 2.0 * w, d);
    col = mix(col, col * 0.75 + G * 0.35, 0.4 * inside * lRing);
    col += GF * ring * lRing * 2.6;
  }
  if (lFl > 0.0) {
    vec2 q = (uv - lIC) * vec2(lAsp, 1.0);
    float m = lFl;
    vec3 add = vec3(0.0);
    if (lMode < 0.5 || (lMode > 2.5 && lMode < 3.5)) {
      // an iris opens from a point: round from the woofer's dust cap (0), an 8-blade aperture from the centre (3)
      float d = polyR(q, lMode > 2.5 ? 8.0 : 0.0, lRot);
      float R = lK * 1.3;
      m *= smoothstep(R - 0.003, R + 0.003, d);
      add = vec3(0.42, 1.0, 0.28) * ringAt(d, R, 0.003 + 0.008 * R) * 2.0 * step(0.001, lK) * (1.0 - lK);
    } else if (lMode > 3.5) {
      // the SHOW (4): the flash splits from the centre line like a curtain opening, a crisp edge on each side
      float d = abs(q.x);
      float R = lK * (0.5 * lAsp + 0.05);
      m *= smoothstep(R - 0.003, R + 0.003, d);
      add = vec3(0.42, 1.0, 0.28) * ringAt(d, R, 0.004) * 2.2 * step(0.001, lK) * (1.0 - lK);
    } else if (lMode < 1.5) {
      // LIGHT (1), round 6: the cut is a moving head's beam. Inside the cue lens a 6-blade iris opens from a pin (lOp),
      // the view around it dims to the dark lens face, and the beam floods the frame. On the reveal the beam pulls back,
      // with a soft hazy edge, into the centre head's lens in the LIGHT world (lIC), which glows and goes out.
      if (lK <= 0.0) {
        vec2 p = (uv - lC) * vec2(lAsp, 1.0);
        float d = polyR(p, 6.0, 0.26 + 0.5 * lRot);
        float R = 0.012 + 1.25 * lOp * lOp;
        float inI = smoothstep(R + 0.004, R - 0.004, d);
        col *= 1.0 - 0.72 * smoothstep(0.0, 0.3, lOp) * (1.0 - inI);
        m = 0.9 * inI;
        add = GF * 0.8 * exp(-max(d - R, 0.0) / (0.015 + 0.06 * lOp)) * (1.0 - inI);
      } else {
        float r = length(q);
        float R = mix(1.25, 0.03, lK);
        // round 7: portrait only, the pull-back radius scales with the aspect (x 0.585 at 9:16), so the green clears the
        // narrow frame's side edges about a frame sooner. 16:9 unchanged (step(lAsp, 1.0) is 0 there).
        R *= mix(1.0, 1.04 * lAsp, step(lAsp, 1.0));
        m *= 1.0 - smoothstep(0.08 * R, R, r);
        add = GF * 2.2 * exp(-r / (0.01 + 0.03 * (1.0 - lK))) * (1.0 - lK * lK);
      }
    } else {
      // LED pixels (2): the flash breaks into a pixel grid and the pixels drop out at random
      vec2 cg = uv * vec2(lAsp, 1.0) * 40.0;
      float th = h2(floor(cg));
      float on = 1.0 - smoothstep(th - 0.06, th + 0.06, lK * 1.12);
      vec2 f = fract(cg) - 0.5;
      float px = smoothstep(0.5, 0.38, max(abs(f.x), abs(f.y)));
      m *= on * mix(1.0, px, smoothstep(0.0, 0.2, lK));
    }
    col = mix(col, GF, m) + add;
  }
  outputColor = vec4(col, inputColor.a);
}`;
class GoLens extends Effect {
  constructor() {
    const u = (v: unknown) => new THREE.Uniform(v);
    super("GoLens", LENS, {
      blendFunction: BlendFunction.NORMAL,
      uniforms: new Map<string, THREE.Uniform>([
        ["lC", u(new THREE.Vector2(0.5, 0.5))], ["lR", u(0)], ["lRing", u(0)], ["lDbl", u(0)], ["lBl", u(0)], ["lRot", u(0)],
        ["lFl", u(0)], ["lMode", u(0)], ["lK", u(0)], ["lIC", u(new THREE.Vector2(0.5, 0.5))], ["lAsp", u(1)], ["lOp", u(0)],
      ]),
    });
  }
}
// NaN / Inf guard ahead of DoF and bloom: one bad pixel must never spread through the mip chain again
const SANITIZE = /* glsl */ `
void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor){
  vec3 c = inputColor.rgb;
  if (any(isnan(c)) || any(isinf(c))) c = vec3(0.0);
  outputColor = vec4(clamp(c, vec3(0.0), vec3(64.0)), 1.0);
}`;
class Sanitize extends Effect {
  constructor() {
    super("Sanitize", SANITIZE, { blendFunction: BlendFunction.SET });
  }
}
const AIR_VERT = /* glsl */ `varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const AIR_FRAG = /* glsl */ `
uniform float uT; uniform float uOn;
varying vec2 vP;
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(h2(i),h2(i+vec2(1,0)),f.x), mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x), f.y); }
void main(){
  float dy = max(abs(vP.y + 1.45) - 1.2, 0.0);
  float d = length(vec2(vP.x, dy));
  float a = 0.0;
  for (int i = 0; i < 3; i++) {
    float age = mod(uT - float(i) * 0.5, 1.5);
    float R = 0.66 + 1.7 * age;
    float w = 0.03 + 0.08 * age;
    a += exp(-pow((d - R) / w, 2.0)) * pow(1.0 - age / 1.5, 2.2);
  }
  float n = 0.5 + 0.9 * n2(vP * 3.1 + vec2(0.0, uT * 0.7));
  gl_FragColor = vec4(vec3(0.5, 0.74, 0.6) * a * n * uOn, 1.0);
}`;

// ------------------------------------------------------------------ helpers
// LED pixel: the epoxy lens with a hot (whitened) core, a soft halo and the RGB-chip fringe at the rim, as in the
// real pixel macro; it flattens to the cell average when a cell is only a few screen pixels (no shimmer at range)
const LED_VERT = /* glsl */ `
varying vec2 vUv; varying vec3 vC;
void main(){ vUv = uv; vC = instanceColor; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0); }`;
const LED_FRAG = /* glsl */ `
varying vec2 vUv; varying vec3 vC;
void main(){
  float r = length(vUv - 0.5) * 2.0;
  float lum = dot(vC, vec3(0.2126, 0.7152, 0.0722));
  float lens = smoothstep(0.6, 0.48, r);
  float core = exp(-r * r / 0.03);
  float halo = exp(-r * r / 0.2);
  vec3 c = vC * (0.45 * lens + 2.2 * core + 0.55 * halo) + vec3(lum) * 1.1 * core * core;
  c += vec3(0.55, -0.12, 0.3) * lum * smoothstep(0.36, 0.5, r) * lens * 0.8;
  float lod = smoothstep(0.1, 0.3, fwidth(vUv.x));
  c = mix(c, vC * 0.36, lod);
  gl_FragColor = vec4(max(c, vec3(0.0)), 1.0);
}`;
// stage floor reflection: a planar mirror, blurred and dimmed where the floor is rougher, Fresnel-weighted, added on top
const REFL = {
  uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, tRough: { value: null }, uK: { value: 1 } },
  vertexShader: /* glsl */ `
uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 vW;
void main(){ vUv = textureMatrix * vec4(position, 1.0); vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: /* glsl */ `
uniform sampler2D tDiffuse; uniform sampler2D tRough; uniform float uK; varying vec4 vUv; varying vec3 vW;
void main(){
  vec2 uv = vUv.xy / vUv.w;
  float ro = texture2D(tRough, vec2(vW.x, -vW.z) / 5.0).g;
  float b = mix(0.0015, 0.011, smoothstep(0.25, 0.55, ro));
  vec3 a = texture2D(tDiffuse, uv).rgb * 0.24;
  a += texture2D(tDiffuse, uv + vec2( b, 0.0)).rgb * 0.095;
  a += texture2D(tDiffuse, uv + vec2(-b, 0.0)).rgb * 0.095;
  a += texture2D(tDiffuse, uv + vec2(0.0,  b * 1.6)).rgb * 0.095;
  a += texture2D(tDiffuse, uv + vec2(0.0, -b * 1.6)).rgb * 0.095;
  a += texture2D(tDiffuse, uv + vec2( b,  b) * 0.7).rgb * 0.095;
  a += texture2D(tDiffuse, uv + vec2(-b,  b) * 0.7).rgb * 0.095;
  a += texture2D(tDiffuse, uv + vec2( b, -b) * 0.7).rgb * 0.095;
  a += texture2D(tDiffuse, uv + vec2(-b, -b) * 0.7).rgb * 0.095;
  float ct = clamp(abs(normalize(cameraPosition - vW).y), 0.0, 1.0);
  float fr = 0.05 + 0.95 * pow(1.0 - ct, 5.0);
  vec3 o = a * fr * uK * mix(1.0, 0.45, smoothstep(0.25, 0.6, ro));
  gl_FragColor = vec4(min(max(o, vec3(0.0)), vec3(8.0)), 1.0);
}`,
};
/** decks [x, z, w, d, h] (stage-floor tape marks are drawn at their corners) */
const DECKS: [number, number, number, number, number][] = [[-1.6, 1.4, 2, 1, 0.4], [0.5, 1.6, 2, 1, 0.4], [-0.5, 0.5, 2, 1, 0.8], [2.4, 0.4, 1.2, 1.2, 0.6]];
/** rim light from the stage on the crowd's outlines + depth haze so the far rows fall off */
const crowdShade = (m: THREE.MeshStandardMaterial, U: Record<string, { value: unknown }>) => {
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", "#include <common>\nuniform float uRim; uniform vec3 uRimCol; uniform vec2 uFog; uniform vec3 uHaze;")
      .replace(
        "#include <dithering_fragment>",
        `{ vec3 vd = normalize(vViewPosition); float fr = pow(1.0 - clamp(dot(normal, vd), 0.0, 1.0), 5.0);
           float top = smoothstep(0.1, 0.9, normal.y);
           float vr = fract(sin(dot(floor(vViewPosition.xz * vec2(2.2, 0.8)), vec2(12.9898, 78.233))) * 43758.5453);
           gl_FragColor.rgb += uRimCol * uRim * fr * top * (0.25 + 0.75 * vr);
           float hz = 1.0 - exp(-max(0.0, length(vViewPosition) - uFog.x) * uFog.y);
           gl_FragColor.rgb = mix(gl_FragColor.rgb, uHaze, hz); }
#include <dithering_fragment>`,
      );
  };
};
const UP = V(0, 1, 0);
const _q = new THREE.Quaternion();
const _d = V();
const _mid = V();
const _sc = V();
const strut = (a: THREE.Vector3, b: THREE.Vector3, r: number, out: THREE.Matrix4) => {
  _d.subVectors(b, a);
  const len = _d.length();
  _q.setFromUnitVectors(UP, _d.normalize());
  _mid.addVectors(a, b).multiplyScalar(0.5);
  _sc.set(r, len, r);
  return out.compose(_mid, _q, _sc);
};
type Strut = { a: THREE.Vector3; b: THREE.Vector3; r: number; sec: number };
/** 290 mm box truss from p to q: 4 chords (48 mm) + zigzag lacing (20 mm) on all four faces, tagged by 1 m section. */
const trussStruts = (p: THREE.Vector3, q: THREE.Vector3, sec0 = 0): Strut[] => {
  const u = V().subVectors(q, p);
  const L = u.length();
  u.normalize();
  const p1 = Math.abs(u.y) > 0.9 ? V(1, 0, 0) : V(0, 1, 0);
  const p2 = V().crossVectors(u, p1).normalize();
  p1.crossVectors(p2, u).normalize();
  const h = 0.145;
  const at = (x: number, a: number, b: number) => V().copy(p).addScaledVector(u, x).addScaledVector(p1, a * h).addScaledVector(p2, b * h);
  const out: Strut[] = [];
  const corners: [number, number][] = [[1, 1], [1, -1], [-1, -1], [-1, 1]];
  const nSec = Math.max(1, Math.round(L));
  for (let s = 0; s < nSec; s++) {
    const x0 = (s * L) / nSec;
    const x1 = ((s + 1) * L) / nSec;
    for (const [a, b] of corners) out.push({ a: at(x0, a, b), b: at(x1, a, b), r: 0.024, sec: sec0 + s });
    const bays = Math.max(1, Math.round((x1 - x0) / 0.29));
    for (let f = 0; f < 4; f++) {
      const [a0, b0] = corners[f];
      const [a1, b1] = corners[(f + 1) % 4];
      for (let k = 0; k < bays; k++) {
        const xa = x0 + ((x1 - x0) * k) / bays;
        const xb = x0 + ((x1 - x0) * (k + 1)) / bays;
        out.push(k % 2 ? { a: at(xa, a0, b0), b: at(xb, a1, b1), r: 0.009, sec: sec0 + s } : { a: at(xa, a1, b1), b: at(xb, a0, b0), r: 0.009, sec: sec0 + s });
      }
    }
  }
  return out;
};

// ------------------------------------------------------------------ objects
/** planar UVs from local x,y so a radial lens map reads as concentric rings on a dome */
const planarUV = (geo: THREE.BufferGeometry, R: number) => {
  const p = geo.attributes.position;
  const uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / (2 * R) + 0.5, p.getY(i) / (2 * R) + 0.5);
  uv.needsUpdate = true;
  return geo;
};
/** a stage manager's cue light: a small red STANDBY jewel, a big green GO lens under a visor, engraved labels */
const cueLight = (M: Mats) => {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new RoundedBoxGeometry(0.12, 0.18, 0.08, 5, 0.009), M.powder);
  body.position.y = 0.096;
  body.castShadow = body.receiveShadow = true;
  g.add(body);
  const lamp = (x: number, y: number, r: number, mat: THREE.Material, hood: boolean) => {
    const bez = new THREE.Mesh(new THREE.TorusGeometry(r + 0.0035, r > 0.02 ? 0.0045 : 0.0024, 16, 64), M.chrome);
    bez.position.set(x, y, 0.0405);
    const dg = new THREE.SphereGeometry(r, 48, 16, 0, Math.PI * 2, 0, Math.PI / 2.4).rotateX(Math.PI / 2);
    planarUV(dg, r * Math.sin(Math.PI / 2.4));
    const dome = new THREE.Mesh(dg, mat);
    dome.scale.z = 0.5;
    dome.position.set(x, y, 0.039);
    g.add(bez, dome);
    if (hood) {
      const hd = new THREE.Mesh(new THREE.CylinderGeometry(r + 0.008, r + 0.008, 0.018, 48, 1, true, -Math.PI / 2, Math.PI).rotateX(Math.PI / 2), M.powder);
      hd.position.set(x, y, 0.049);
      g.add(hd);
    }
  };
  lamp(-0.031, 0.153, 0.0085, M.lensRed, false);
  lamp(0, 0.072, 0.034, M.lensGreen, true);
  const plate = (w: number, h: number, x: number, y: number, mat: THREE.Material) => {
    const p = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.0016), mat);
    p.position.set(x, y, 0.0408);
    g.add(p);
  };
  plate(0.056, 0.016, 0.0145, 0.153, M.labelSB);
  plate(0.03, 0.013, 0, 0.0215, M.labelGO);
  const screwG = new THREE.CylinderGeometry(0.0036, 0.0036, 0.002, 20).rotateX(Math.PI / 2);
  const slotG = new THREE.BoxGeometry(0.005, 0.0009, 0.0012);
  for (const [x, y] of [[-0.047, 0.012], [0.047, 0.012], [-0.047, 0.178], [0.047, 0.178]]) {
    const s = new THREE.Mesh(screwG, M.steel);
    s.position.set(x, y + 0.006, 0.0405);
    const sl = new THREE.Mesh(slotG, M.rubber);
    sl.position.set(x, y + 0.006, 0.0416);
    sl.rotation.z = rand(x * 100 + y * 10) * 3;
    g.add(s, sl);
  }
  const footG = new THREE.CylinderGeometry(0.0085, 0.0095, 0.006, 24);
  for (const [x, z] of [[-0.045, -0.028], [0.045, -0.028], [-0.045, 0.028], [0.045, 0.028]]) {
    const f = new THREE.Mesh(footG, M.rubber);
    f.position.set(x, 0.003, z);
    f.castShadow = true;
    g.add(f);
  }
  const cable = new THREE.Mesh(
    new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0.03, 0.03, -0.04), V(0.035, 0.02, -0.08), V(0.05, 0.004, -0.16), V(0.16, 0.004, -0.5), V(0.5, 0.004, -1.4)]), 80, 0.0036, 10),
    M.rubber,
  );
  cable.castShadow = true;
  g.add(cable);
  // practicals: the lamps light what they touch (inverse square)
  const pg = new THREE.PointLight(GREEN, 0, 0, 2);
  pg.position.set(0, 0.072, 0.09);
  const pr_ = new THREE.PointLight(RED, 0, 0, 2);
  pr_.position.set(-0.031, 0.153, 0.07);
  g.add(pg, pr_);
  return { g, pg, pr: pr_ };
};

const woofer = (M: Mats) => {
  const g = new THREE.Group(); // faces +z, flange plane at z = 0
  const prof: THREE.Vector2[] = [];
  for (let i = 0; i <= 40; i++) {
    const k = i / 40;
    const r = 0.06 + 0.15 * k;
    prof.push(new THREE.Vector2(r, -0.115 + 0.115 * Math.pow(k, 1.55)));
  }
  const cone = new THREE.Mesh(new THREE.LatheGeometry(prof, 128).rotateX(Math.PI / 2), M.cone);
  cone.receiveShadow = true;
  const surround = new THREE.Mesh(new THREE.TorusGeometry(0.222, 0.017, 20, 128), M.rubber);
  surround.position.z = 0.0;
  const capG = new THREE.SphereGeometry(0.075, 48, 16, 0, Math.PI * 2, 0, 0.95).rotateX(Math.PI / 2);
  planarUV(capG, 0.075 * Math.sin(0.95));
  const cap = new THREE.Mesh(capG, M.capGlass);
  cap.scale.z = 0.55;
  cap.position.z = -0.118;
  const moving = new THREE.Group();
  moving.add(cone, cap);
  const flange = new THREE.Mesh(new THREE.TorusGeometry(0.247, 0.011, 12, 128), M.flange);
  flange.scale.z = 0.5;
  g.add(moving, surround, flange);
  const boltG = new THREE.CylinderGeometry(0.007, 0.007, 0.006, 6).rotateX(Math.PI / 2);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + 0.2;
    const b = new THREE.Mesh(boltG, M.steel);
    b.position.set(Math.cos(a) * 0.252, Math.sin(a) * 0.252, 0.006);
    g.add(b);
  }
  const spokeG = new THREE.BoxGeometry(0.014, 0.014, 0.17);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2;
    const s = new THREE.Mesh(spokeG, M.cast);
    s.position.set(Math.cos(a) * 0.16, Math.sin(a) * 0.16, -0.09);
    s.lookAt(V(0, 0, -0.17));
    g.add(s);
  }
  const mag = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.07, 48).rotateX(Math.PI / 2), M.steel);
  mag.position.z = -0.2;
  g.add(mag);
  return { g, moving };
};

/** a sub cabinet 0.62 x 0.62 x 0.7 with a bevelled baffle and an exposed 18" driver */
const subCab = (M: Mats) => {
  const g = new THREE.Group();
  const outer = new THREE.Shape();
  outer.moveTo(-0.31, -0.31);
  outer.lineTo(0.31, -0.31);
  outer.lineTo(0.31, 0.31);
  outer.lineTo(-0.31, 0.31);
  const inner = new THREE.Path();
  inner.moveTo(-0.29, -0.29);
  inner.lineTo(-0.29, 0.29);
  inner.lineTo(0.29, 0.29);
  inner.lineTo(0.29, -0.29);
  outer.holes.push(inner);
  const shell = new THREE.Mesh(new THREE.ExtrudeGeometry(outer, { depth: 0.68, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelSegments: 3 }), M.coat);
  shell.position.z = -0.7;
  const baf = new THREE.Shape();
  baf.moveTo(-0.3, -0.3);
  baf.lineTo(0.3, -0.3);
  baf.lineTo(0.3, 0.3);
  baf.lineTo(-0.3, 0.3);
  const hole = new THREE.Path();
  hole.absarc(0, 0, 0.236, 0, Math.PI * 2, true);
  baf.holes.push(hole);
  const baffle = new THREE.Mesh(new THREE.ExtrudeGeometry(baf, { depth: 0.018, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.004, bevelSegments: 2, curveSegments: 64 }), M.coat);
  baffle.position.z = -0.02;
  const back = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.6), M.coat);
  back.position.z = -0.68;
  shell.castShadow = shell.receiveShadow = baffle.receiveShadow = true;
  const w = woofer(M);
  w.g.position.z = 0.002;
  g.add(shell, baffle, back, w.g);
  return { g, w };
};

const lineArray = (M: Mats) => {
  const g = new THREE.Group(); // hangs down from the bumper at origin, faces +z
  const cabG = new RoundedBoxGeometry(1.1, 0.34, 0.56, 3, 0.014);
  const grG = new THREE.PlaneGeometry(1.02, 0.29);
  const plateG = new THREE.BoxGeometry(0.012, 0.16, 0.2);
  const lipH = new RoundedBoxGeometry(1.1, 0.026, 0.03, 2, 0.006);
  const lipV = new RoundedBoxGeometry(0.04, 0.34, 0.03, 2, 0.006);
  const pocketG = new RoundedBoxGeometry(0.008, 0.06, 0.16, 2, 0.003);
  const barG = new THREE.CylinderGeometry(0.009, 0.009, 0.13, 10).rotateX(Math.PI / 2);
  const linkG = new RoundedBoxGeometry(0.03, 0.12, 0.012, 2, 0.004);
  const pinG = new THREE.CylinderGeometry(0.008, 0.008, 0.05, 10).rotateZ(Math.PI / 2);
  // bumper: a powder-coated flying frame (two side beams, cross bars, pick-up plates)
  for (const x of [-0.58, 0.58]) {
    const beam = new THREE.Mesh(new RoundedBoxGeometry(0.06, 0.08, 0.72, 2, 0.008), M.powder);
    beam.position.set(x, -0.03, 0.02);
    const pick = new THREE.Mesh(new RoundedBoxGeometry(0.012, 0.12, 0.5, 2, 0.004), M.steel);
    pick.position.set(x * 0.78, 0.04, 0.02);
    g.add(beam, pick);
  }
  for (const z of [-0.3, 0.02, 0.34]) {
    const bar = new THREE.Mesh(new RoundedBoxGeometry(1.16, 0.05, 0.05, 2, 0.008), M.powder);
    bar.position.set(0, -0.03, z);
    g.add(bar);
  }
  for (const x of [-0.45, 0.45]) {
    const sh = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.008, 8, 24), M.chrome);
    sh.position.set(x, 0.03, 0);
    const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 2.4, 6), M.steel);
    ch.position.set(x, 1.25, 0);
    const hoist = new THREE.Mesh(new RoundedBoxGeometry(0.22, 0.3, 0.2, 2, 0.02), M.powder);
    hoist.position.set(x, 2.5, 0);
    g.add(sh, ch, hoist);
  }
  let y = -0.07;
  let ang = 0;
  const pivot = V(0, y, 0.28);
  for (let i = 0; i < 8; i++) {
    const splay = i < 3 ? 0.012 : 0.03 + (i - 3) * 0.035;
    ang += splay;
    const cab = new THREE.Group();
    const c = new THREE.Mesh(cabG, M.laCoat);
    c.castShadow = c.receiveShadow = true;
    // perforated grille set into a coated lip, so its edge catches the rim
    const gr = new THREE.Mesh(grG, M.grille);
    gr.position.z = 0.283;
    cab.add(c, gr);
    for (const yy of [-0.157, 0.157]) {
      const l = new THREE.Mesh(lipH, M.laCoat);
      l.position.set(0, yy, 0.276);
      cab.add(l);
    }
    for (const xx of [-0.531, 0.531]) {
      const l = new THREE.Mesh(lipV, M.laCoat);
      l.position.set(xx, 0, 0.276);
      cab.add(l);
    }
    for (const x of [-0.556, 0.556]) {
      const pl = new THREE.Mesh(plateG, M.steel);
      pl.position.set(x, 0.05, -0.14);
      // side handle: a recessed pocket with a steel bar
      const pk = new THREE.Mesh(pocketG, M.rubber);
      pk.position.set(x * 1.002, 0.0, 0.08);
      const bar = new THREE.Mesh(barG, M.steel);
      bar.position.set(x * 1.012, 0.0, 0.08);
      // front rigging link and pin at each corner (joins this box to the next)
      const lk = new THREE.Mesh(linkG, M.steel);
      lk.position.set(x * 0.985, -0.16, 0.25);
      const pn = new THREE.Mesh(pinG, M.chrome);
      pn.position.set(x * 0.985, -0.19, 0.25);
      cab.add(pl, pk, bar, lk, pn);
    }
    cab.rotation.x = ang;
    cab.position.set(0, pivot.y - 0.17 * Math.cos(ang), pivot.z - 0.28 * Math.cos(ang) + 0.17 * Math.sin(ang) - 0.0);
    pivot.set(0, pivot.y - 0.34 * Math.cos(ang), pivot.z + 0.34 * Math.sin(ang));
    g.add(cab);
    y -= 0.34;
  }
  return g;
};

const movingHead = (M: Mats) => {
  const g = new THREE.Group(); // hung under a truss: base on top
  const base = new THREE.Mesh(new RoundedBoxGeometry(0.38, 0.15, 0.36, 3, 0.02), M.powder);
  base.position.y = -0.075;
  const yoke = new THREE.Group();
  yoke.position.y = -0.15;
  const top = new THREE.Mesh(new RoundedBoxGeometry(0.42, 0.05, 0.14, 2, 0.012), M.powder);
  top.position.y = -0.025;
  const armG = new RoundedBoxGeometry(0.045, 0.34, 0.13, 2, 0.014);
  const a1 = new THREE.Mesh(armG, M.powder);
  a1.position.set(-0.19, -0.19, 0);
  const a2 = new THREE.Mesh(armG, M.powder);
  a2.position.set(0.19, -0.19, 0);
  yoke.add(top, a1, a2);
  const head = new THREE.Group();
  head.position.y = -0.3;
  const hb = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.12, 0.34, 48), M.powder);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.122, 0.01, 12, 64).rotateX(Math.PI / 2), M.chrome);
  ring.position.y = -0.17;
  const lens = new THREE.Mesh(new THREE.SphereGeometry(0.115, 48, 12, 0, Math.PI * 2, Math.PI - 1.0, 1.0), M.headLens);
  lens.scale.y = 0.35;
  lens.position.y = -0.165;
  const L = 14;
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1 + L * 0.075, L, 64, 1, true), beamMat());
  beam.position.y = -0.17 - L / 2;
  const spot = new THREE.SpotLight(0xffffff, 0, 0, 0.09, 0.6, 2);
  spot.position.y = -0.18;
  const tgt = new THREE.Object3D();
  tgt.position.y = -10;
  spot.target = tgt;
  head.add(hb, ring, lens, beam, spot, tgt);
  yoke.add(head);
  g.add(base, yoke);
  return { g, yoke, head, beam, spot };
};

// ------------------------------------------------------------------ reaction-diffusion (Gray-Scott) for the LED wall, pure function of step count
const RW = 128;
const RH = 72;
const RD_ZERO = new Float32Array(128 * 72);
const rd = { step: -1, u: new Float32Array(RW * RH), v: new Float32Array(RW * RH), u2: new Float32Array(RW * RH), v2: new Float32Array(RW * RH) };
const rdSeed = () => {
  rd.u.fill(1);
  rd.v.fill(0);
  const seeds = [[64, 40], [30, 30], [98, 26], [50, 58], [84, 52]];
  for (const [sx, sy] of seeds)
    for (let y = -3; y <= 3; y++) for (let x = -3; x <= 3; x++) {
      const i = ((sy + y + RH) % RH) * RW + ((sx + x + RW) % RW);
      rd.u[i] = 0.5;
      rd.v[i] = 0.25 + 0.05 * rand(i);
    }
  rd.step = 0;
};
const rdTo = (n: number) => {
  if (rd.step < 0 || n < rd.step) rdSeed();
  const F = 0.0545;
  const K = 0.062;
  while (rd.step < n) {
    const { u, v, u2, v2 } = rd;
    for (let y = 0; y < RH; y++) {
      const ym = ((y + RH - 1) % RH) * RW;
      const yp = ((y + 1) % RH) * RW;
      const yc = y * RW;
      for (let x = 0; x < RW; x++) {
        const xm = (x + RW - 1) % RW;
        const xp = (x + 1) % RW;
        const i = yc + x;
        // Karl Sims' 3x3 Laplacian (centre -1, sides 0.2, corners 0.05) is stable at dt 1 with Du 1, Dv 0.5.
        // The round-2 5-point stencil (centre -4) at Du 1 broke the explicit-diffusion limit (Du <= 0.25): the
        // field overflowed by step 10 and was all NaN by step 60, and the NaN wall bloomed every frame to white.
        const lu = 0.2 * (u[yc + xm] + u[yc + xp] + u[ym + x] + u[yp + x]) + 0.05 * (u[ym + xm] + u[ym + xp] + u[yp + xm] + u[yp + xp]) - u[i];
        const lv = 0.2 * (v[yc + xm] + v[yc + xp] + v[ym + x] + v[yp + x]) + 0.05 * (v[ym + xm] + v[ym + xp] + v[yp + xm] + v[yp + xp]) - v[i];
        const uvv = u[i] * v[i] * v[i];
        u2[i] = u[i] + (1.0 * lu - uvv + F * (1 - u[i]));
        v2[i] = v[i] + (0.5 * lv + uvv - (F + K) * v[i]);
      }
    }
    rd.u = u2;
    rd.u2 = u;
    rd.v = v2;
    rd.v2 = v;
    rd.step++;
  }
  return rd.v;
};

// ------------------------------------------------------------------ the stage
const g1 = GO[1], g2 = GO[2], g3 = GO[3], g4 = GO[4], g5 = GO[5], g6 = GO[6], g7 = GO[7];
const SW = 0.25; // world swap after GO (under the flash peak)
/** round 5: no two GO transitions alike. bl = iris blades on the lens ring (0 = round), dbl = a second inner ring,
 * spin = ring/aperture rotation (rad/s), roll = camera roll through the push (rad), peak = flash, dur = reveal (s).
 * Reveal per GO: 0 iris from the woofer dust cap, 1 a moving head's iris opens and its beam is the cut, then pulls back
 * into that head's lens (round 6), 2 LED pixel drop-out, 3 8-blade aperture, 4 curtain split */
const GOV = [
  { bl: 0, dbl: 0, spin: 0, roll: 0, peak: 0.92, dur: 0.22 },
  { bl: 6, dbl: 0, spin: 1.6, roll: 0.3, peak: 0.85, dur: 0.18 },
  { bl: 0, dbl: 1, spin: 0, roll: 0, peak: 0.95, dur: 0.27 },
  { bl: 8, dbl: 0, spin: -2.2, roll: -0.34, peak: 0.88, dur: 0.22 },
  { bl: 0, dbl: 1, spin: 0, roll: 0.12, peak: 1.0, dur: 0.3 },
];
const WALL = { c: V(0, 3.4, -4.6), w: 8, h: 4.5 };
const HEADX = [-4, -2, 0, 2, 4];
const TRUSS_Y = 6.5;
const TRUSS_Z = -1.5;
const HANG_Y = 6.6; // bumper height of the flown J-curve hangs (boxes run down to about 3.8 m)
const SUB = V(-7.6, 0, 1.6);
const HOOK = V(0, 0, 30);
const CROWD = 470;
const CROWD_UP = 26;
const CONF = 900;
const BURSTS = [18.5, 20.0, 22.0];

type Shot = { pos: THREE.Vector3; look: THREE.Vector3; fov: number; focus: THREE.Vector3; bokeh: number };
const sh = (pos: THREE.Vector3, look: THREE.Vector3, fov: number, focus: THREE.Vector3, bokeh: number): Shot => ({ pos, look, fov, focus, bokeh });
const mixShot = (a: Shot, b: Shot, k: number): Shot => sh(a.pos.clone().lerp(b.pos, k), a.look.clone().lerp(b.look, k), lerp(a.fov, b.fov, k), a.focus.clone().lerp(b.focus, k), lerp(a.bokeh, b.bokeh, k));

export class Stage {
  private r: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private cam: THREE.PerspectiveCamera;
  private composer: EffectComposer;
  private dof: DepthOfFieldEffect;
  private swirl: GoLens;
  private hookFloor!: THREE.Mesh;
  private hookRefl!: Reflector;
  private grain: Grain;
  private M: Mats;
  private cue: ReturnType<typeof cueLight>;
  private sub: ReturnType<typeof subCab>;
  private heads: ReturnType<typeof movingHead>[] = [];
  private key: THREE.SpotLight;
  private rim: THREE.SpotLight;
  private fill: THREE.SpotLight;
  private led: THREE.InstancedMesh;
  private ledHome: THREE.Vector3[] = [];
  private build: THREE.InstancedMesh;
  private buildStruts: Strut[] = [];
  private rostra: THREE.Group[] = [];
  private rostraH: number[] = [];
  private buildGlow!: THREE.InstancedMesh;
  private secArr: number[] = [];
  private secA: THREE.Vector3[] = [];
  private secB: THREE.Vector3[] = [];
  private ledSec: Int16Array = new Int16Array(RW * RH);
  private ledRank: Float32Array = new Float32Array(RW * RH);
  private crowdUp!: THREE.InstancedMesh;
  private phones!: THREE.InstancedMesh;
  private crowdU = { uRim: { value: 0 }, uRimCol: { value: new THREE.Color(0.66, 0.6, 0.4) }, uFog: { value: new THREE.Vector2(3.5, 0.11) }, uHaze: { value: new THREE.Color(0, 0, 0) } };
  private crowd: THREE.InstancedMesh;
  private conf: THREE.InstancedMesh;
  private flyer: THREE.Mesh;
  private air!: THREE.ShaderMaterial;
  private W: number;
  private H: number;
  private m4 = new THREE.Matrix4();
  private col = new THREE.Color();

  constructor(canvas: HTMLCanvasElement, W: number, H: number, env: THREE.Texture) {
    this.W = W;
    this.H = H;
    const r = (this.r = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: "high-performance" }));
    r.setPixelRatio(1);
    r.setSize(W, H, false);
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.NoToneMapping;
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFSoftShadowMap;
    const pm = new THREE.PMREMGenerator(r);
    this.scene.environment = pm.fromEquirectangular(env).texture;
    this.scene.environmentIntensity = 0.22;
    this.scene.background = new THREE.Color(0x020303);
    this.cam = new THREE.PerspectiveCamera(40, W / H, 0.02, 200);
    const M = (this.M = makeMats());
    const s = this.scene;
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(120, 120).rotateX(-Math.PI / 2), M.floor);
    floor.receiveShadow = true;
    floor.position.z = 10;
    s.add(floor);
    const refl = new Reflector(new THREE.PlaneGeometry(30, 26).rotateX(-Math.PI / 2), { textureWidth: Math.round(W * 0.6), textureHeight: Math.round(H * 0.6), clipBias: 0.003, shader: REFL });
    refl.position.set(0, 0.0005, 4.5);
    const rm = refl.material as THREE.ShaderMaterial;
    rm.uniforms.tRough.value = M.floor.roughnessMap;
    rm.uniforms.uK.value = 0.9;
    rm.transparent = true;
    rm.depthWrite = false;
    rm.blending = THREE.AdditiveBlending;
    s.add(refl);
    const ft = (M.floor.roughnessMap as THREE.Texture).clone();
    ft.repeat.set(8, 8);
    ft.needsUpdate = true;
    this.hookFloor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x010102, roughness: 0.34, roughnessMap: ft, metalness: 0, envMap: this.scene.environment, envMapIntensity: 0.04 }));
    this.hookFloor.position.set(0, 0.0006, HOOK.z);
    this.hookFloor.receiveShadow = true;
    this.hookRefl = new Reflector(new THREE.PlaneGeometry(5, 5).rotateX(-Math.PI / 2), { textureWidth: Math.round(W * 0.5), textureHeight: Math.round(H * 0.5), clipBias: 0.002, shader: REFL });
    this.hookRefl.position.set(0, 0.0012, HOOK.z);
    const hm = this.hookRefl.material as THREE.ShaderMaterial;
    hm.uniforms.tRough.value = M.floor.roughnessMap;
    hm.uniforms.uK.value = 0.8;
    hm.transparent = true;
    hm.depthWrite = false;
    hm.blending = THREE.AdditiveBlending;
    s.add(this.hookFloor, this.hookRefl);
    const tape = new THREE.Mesh(new THREE.PlaneGeometry(24, 16).rotateX(-Math.PI / 2), M.tape);
    tape.position.set(0, 0.0015, 2);
    tape.receiveShadow = true;
    s.add(tape);
    // the character
    this.cue = cueLight(M);
    s.add(this.cue.g);
    // SOUND: two stacked subs (top one exposed) + a flown J-curve line array above, mirrored at stage right
    this.sub = subCab(M);
    this.sub.g.position.copy(SUB).add(V(0, 0.93, 0));
    const subLow = subCab(M);
    subLow.g.position.copy(SUB).add(V(0, 0.31, 0));
    s.add(this.sub.g, subLow.g);
    for (const x of [-7.6, 7.6]) {
      const la = lineArray(M);
      la.position.set(x, HANG_Y, 1.2);
      la.rotation.y = x < 0 ? 0.18 : -0.18;
      if (x < 0) {
        // rings of air: beat-locked pressure pulses that hug the column of boxes (additive, faint, never a flash)
        const ring = new THREE.Mesh(
          new THREE.PlaneGeometry(6, 7).translate(0, -1.45, 0),
          new THREE.ShaderMaterial({ vertexShader: AIR_VERT, fragmentShader: AIR_FRAG, uniforms: { uT: { value: 0 }, uOn: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }),
        );
        ring.position.z = 0.95;
        this.air = ring.material as THREE.ShaderMaterial;
        la.add(ring);
      }
      s.add(la);
    }
    // LIGHT: overhead truss with five heads
    const trussStatic = [...trussStruts(V(-8, TRUSS_Y, TRUSS_Z), V(8, TRUSS_Y, TRUSS_Z)), ...trussStruts(V(-9, 0, -5.4), V(-9, 7.4, -5.4)), ...trussStruts(V(9, 0, -5.4), V(9, 7.4, -5.4)), ...trussStruts(V(-9, 7.4, -5.4), V(9, 7.4, -5.4))];
    const cyl = new THREE.CylinderGeometry(1, 1, 1, 10, 1);
    const ts = new THREE.InstancedMesh(cyl, M.alu, trussStatic.length);
    trussStatic.forEach((st, i) => ts.setMatrixAt(i, strut(st.a, st.b, st.r, this.m4)));
    ts.castShadow = true;
    s.add(ts);
    for (const x of HEADX) {
      const h = movingHead(M);
      h.g.position.set(x, TRUSS_Y - 0.15, TRUSS_Z + 0.05);
      s.add(h.g);
      this.heads.push(h);
    }
    // AV: LED wall, instanced pixels in front of a seamed black panel face
    const pitch = WALL.w / RW;
    const back = new THREE.Mesh(new THREE.BoxGeometry(WALL.w + 0.1, WALL.h + 0.1, 0.12), M.coat);
    back.position.copy(WALL.c).add(V(0, 0, -0.16));
    s.add(back);
    const cabs = new THREE.InstancedMesh(new RoundedBoxGeometry(0.494, 0.494, 0.08, 2, 0.004), M.mask, 16 * 9);
    for (let j = 0; j < 9; j++)
      for (let i = 0; i < 16; i++) {
        const n = j * 16 + i;
        _q.setFromEuler(new THREE.Euler((rand(n, 21) - 0.5) * 0.005, (rand(n, 22) - 0.5) * 0.005, 0));
        this.m4.compose(V(WALL.c.x - WALL.w / 2 + 0.25 + i * 0.5, WALL.c.y + WALL.h / 2 - 0.25 - j * 0.5, WALL.c.z - 0.046 + (rand(n, 23) - 0.5) * 0.006), _q, V(1, 1, 1));
        cabs.setMatrixAt(n, this.m4);
        const v = 0.86 + 0.22 * rand(n, 24);
        cabs.setColorAt(n, this.col.setRGB(v, v, v * (0.97 + 0.06 * rand(n, 25))));
      }
    cabs.receiveShadow = true;
    s.add(cabs);
    this.led = new THREE.InstancedMesh(new THREE.PlaneGeometry(pitch, WALL.h / RH), M.ledGlow, RW * RH);
    for (let y = 0; y < RH; y++)
      for (let x = 0; x < RW; x++) {
        const p = V(WALL.c.x - WALL.w / 2 + (x + 0.5) * pitch, WALL.c.y + WALL.h / 2 - (y + 0.5) * (WALL.h / RH), WALL.c.z);
        this.ledHome.push(p);
        this.led.setMatrixAt(y * RW + x, this.m4.makeTranslation(p.x, p.y, p.z));
        this.led.setColorAt(y * RW + x, this.col.setRGB(0, 0, 0));
      }
    this.led.frustumCulled = false;
    s.add(this.led);
    // PRODUCTION: a downstage goal post (towers + header) built section by section, plus rostra
    this.buildStruts = [...trussStruts(V(-6, 0, 0.6), V(-6, 5.6, 0.6), 0), ...trussStruts(V(6, 0, 0.6), V(6, 5.6, 0.6), 100), ...trussStruts(V(-6, 5.6, 0.6), V(6, 5.6, 0.6), 200)];
    this.build = new THREE.InstancedMesh(cyl, M.alu, this.buildStruts.length);
    this.build.castShadow = true;
    this.build.frustumCulled = false;
    s.add(this.build);
    this.buildGlow = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 8, 1), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }), this.buildStruts.length);
    this.buildStruts.forEach((st, i) => {
      this.buildGlow.setMatrixAt(i, strut(st.a, st.b, st.r * 2.2, this.m4));
      this.buildGlow.setColorAt(i, this.col.setRGB(0, 0, 0));
    });
    this.buildGlow.frustumCulled = false;
    s.add(this.buildGlow);
    // 24 sections in path order (left tower up, header left to right, right tower down); each locks on a beat:
    // the header from the centre out and both towers from the top down, four sections a beat from 15.0 s
    for (let n = 0; n < 24; n++) {
      let a: THREE.Vector3, b: THREE.Vector3, beat: number;
      const lv = (L: number) => (L * 5.6) / 6;
      if (n < 6) [a, b, beat] = [V(-6, lv(n), 0.6), V(-6, lv(n + 1), 0.6), 5 - n];
      else if (n < 18) [a, b, beat] = [V(-6 + (n - 6), 5.6, 0.6), V(-5 + (n - 6), 5.6, 0.6), Math.floor(Math.abs(n - 6 - 5.5))];
      else [a, b, beat] = [V(6, lv(23 - n + 1), 0.6), V(6, lv(23 - n), 0.6), 5 - (23 - n)];
      this.secA.push(a);
      this.secB.push(b);
      this.secArr.push(g4 + 1.0 + 0.5 * beat);
    }
    // each wall band streams into the section in the same path order; pixels nearest the section leave first
    for (let i = 0; i < RW * RH; i++) {
      const x = i % RW;
      const y = Math.floor(i / RW);
      const n = Math.min(23, Math.floor((x / RW) * 24));
      this.ledSec[i] = n;
      const mid = this.secA[n].clone().lerp(this.secB[n], 0.5);
      const home = V(WALL.c.x - WALL.w / 2 + (x + 0.5) * (WALL.w / RW), WALL.c.y + WALL.h / 2 - (y + 0.5) * (WALL.h / RH), WALL.c.z);
      this.ledRank[i] = cl(home.distanceTo(mid) / 7.5) * 0.8 + 0.2 * rand(i, 31);
    }
    DECKS.forEach(([x, z, w, d, h], di) => {
      const m = new THREE.Group();
      const plate = new THREE.Mesh(new RoundedBoxGeometry(w, 0.1, d, 2, 0.006), M.coat);
      plate.position.y = h - 0.05;
      const top = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.03, d - 0.03).rotateX(-Math.PI / 2), M.carpet);
      top.position.y = h + 0.0005;
      m.add(plate, top);
      for (const [tw, td, tx, tz] of [[w, 0.022, 0, d / 2], [w, 0.022, 0, -d / 2], [0.022, d, w / 2, 0], [0.022, d, -w / 2, 0]]) {
        const tr = new THREE.Mesh(new RoundedBoxGeometry(tw + 0.01, 0.035, td + 0.01, 1, 0.004), M.alu);
        tr.position.set(tx, h - 0.012, tz);
        m.add(tr);
      }
      const legG = new RoundedBoxGeometry(0.05, h - 0.1, 0.05, 1, 0.006);
      for (const [lx, lz] of [[-1, -1], [1, -1], [1, 1], [-1, 1], [0, -1], [0, 1]]) {
        if (lx === 0 && w < 1.5) continue;
        const lg = new THREE.Mesh(legG, M.powder);
        lg.position.set(lx * (w / 2 - 0.08), (h - 0.1) / 2, lz * (d / 2 - 0.08));
        lg.castShadow = true;
        m.add(lg);
      }
      const br = new THREE.Mesh(new THREE.BoxGeometry(w - 0.18, 0.03, 0.02), M.powder);
      br.position.set(0, (h - 0.1) * 0.35, d / 2 - 0.08);
      m.add(br);
      if (di === 2) {
        // a stair unit at the front of the tall deck: black stringers, carpet treads, alu nosing
        const steps = 3;
        for (let k = 0; k < steps; k++) {
          const sy = ((k + 1) * h) / (steps + 1);
          const tread = new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.05, 0.28, 1, 0.005), M.coat);
          tread.position.set(0.3, sy - 0.025, d / 2 + 0.14 + (steps - 1 - k) * 0.28);
          const tc = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 0.24).rotateX(-Math.PI / 2), M.carpet);
          tc.position.set(0.3, sy + 0.001, tread.position.z);
          const nose = new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.03, 0.03, 1, 0.004), M.alu);
          nose.position.set(0.3, sy - 0.012, tread.position.z + 0.135);
          m.add(tread, tc, nose);
        }
        for (const sx of [-0.13, 0.73]) {
          const sg = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.06, 1.0), M.powder);
          sg.position.set(sx, h * 0.45, d / 2 + 0.45);
          sg.rotation.x = Math.atan2(h, 0.9);
          m.add(sg);
        }
      }
      m.traverse((o) => {
        if ((o as THREE.Mesh).isMesh) o.castShadow = o.receiveShadow = true;
      });
      m.position.set(x, 0, z);
      this.rostra.push(m);
      this.rostraH.push(h);
      s.add(m);
    });
    // SHOW: far crowd silhouettes and confetti
    const torso = new THREE.CapsuleGeometry(0.16, 0.6, 3, 10).scale(1.42, 1, 0.7).translate(0, 0.95, 0);
    const legs = new THREE.BoxGeometry(0.32, 0.56, 0.18).translate(0, 0.28, 0);
    const neck = new THREE.CylinderGeometry(0.05, 0.056, 0.12, 8).translate(0, 1.46, 0);
    const head = new THREE.SphereGeometry(0.104, 12, 9).scale(0.92, 1.14, 1).translate(0, 1.6, 0);
    const fig = mergeGeometries([torso, legs, neck, head]);
    const armA = V(0.2, 1.36, 0);
    const armB = V(0.24, 1.9, -0.16);
    const arm = new THREE.CapsuleGeometry(0.045, armA.distanceTo(armB), 2, 6).applyMatrix4(new THREE.Matrix4().compose(armA.clone().lerp(armB, 0.5), new THREE.Quaternion().setFromUnitVectors(UP, armB.clone().sub(armA).normalize()), V(1, 1, 1)));
    const figUp = mergeGeometries([torso.clone(), legs.clone(), neck.clone(), head.clone(), arm]);
    crowdShade(M.figure as THREE.MeshStandardMaterial, this.crowdU);
    this.crowd = new THREE.InstancedMesh(fig, M.figure, CROWD);
    this.crowd.frustumCulled = false;
    this.crowdUp = new THREE.InstancedMesh(figUp, M.figure, CROWD_UP);
    this.crowdUp.frustumCulled = false;
    this.phones = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.068, 0.135).translate(0.245, 1.99, -0.2), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.55, 0.78, 0.62).multiplyScalar(1.6) }), CROWD_UP);
    this.phones.frustumCulled = false;
    s.add(this.crowd, this.crowdUp, this.phones);
    this.conf = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.035, 0.055), M.confetti, CONF);
    for (let i = 0; i < CONF; i++) {
      const k = rand(i, 9);
      this.conf.setColorAt(i, this.col.copy(k < 0.55 ? GREEN : k < 0.85 ? new THREE.Color(0.9, 0.92, 0.9) : new THREE.Color(0.75, 0.78, 0.8)));
    }
    this.conf.frustumCulled = false;
    s.add(this.conf);
    // Q7: the GO lamp that flies home
    this.flyer = new THREE.Mesh(new THREE.SphereGeometry(0.03, 32, 16), new THREE.MeshBasicMaterial({ color: GREEN.clone().multiplyScalar(6) }));
    s.add(this.flyer);
    // lights: a motivated key, a rim, a soft fill
    this.key = new THREE.SpotLight(TUNG, 0, 0, 0.55, 0.85, 2);
    this.key.castShadow = true;
    this.key.shadow.mapSize.set(1024, 1024);
    this.key.shadow.bias = -0.0004;
    this.rim = new THREE.SpotLight(COOL, 0, 0, 0.5, 0.9, 2);
    this.fill = new THREE.SpotLight(GREEN, 0, 0, 0.8, 1, 2);
    s.add(this.key, this.key.target, this.rim, this.rim.target, this.fill, this.fill.target);
    // post
    this.composer = new EffectComposer(r, { frameBufferType: THREE.HalfFloatType });
    this.composer.addPass(new RenderPass(s, this.cam));
    const ao = new N8AOPostPass(s, this.cam, W, H);
    ao.configuration.aoRadius = 0.35;
    ao.configuration.distanceFalloff = 0.6;
    ao.configuration.intensity = 2.2;
    ao.configuration.gammaCorrection = false;
    this.composer.addPass(ao);
    this.composer.addPass(new EffectPass(this.cam, new Sanitize()));
    this.dof = new DepthOfFieldEffect(this.cam, { worldFocusDistance: 1, worldFocusRange: 0.3, bokehScale: 3 });
    this.composer.addPass(new EffectPass(this.cam, this.dof));
    this.swirl = new GoLens();
    this.grain = new Grain(0.03);
    this.composer.addPass(
      new EffectPass(
        this.cam,
        new BloomEffect({ mipmapBlur: true, intensity: 0.85, luminanceThreshold: 0.85, luminanceSmoothing: 0.3, radius: 0.72, levels: 8 }),
        this.swirl,
        new ToneMappingEffect({ mode: ToneMappingMode.AGX }),
        this.grain,
      ),
    );
    this.composer.setSize(W, H, false);
  }

  /** where the cue light sits in each world (it rides into every world as a practical on the rig) */
  private cuePlace(w: number) {
    return [
      { p: HOOK, ry: 0.35, s: 1 },
      { p: V(SUB.x + 0.17, 1.24, SUB.z + 0.18), ry: 0.25, s: 1 },
      { p: V(5.0, TRUSS_Y + 0.17, TRUSS_Z + 0.08), ry: -0.2, s: 1.6 },
      { p: V(3.3, 0, -3.7), ry: -0.35, s: 2 },
      { p: V(-0.5, 0.8, 0.75), ry: 0.3, s: 2 },
      { p: V(5.2, 0, 3.0), ry: -0.4, s: 3 },
      { p: V(5.2, 0, 3.0), ry: -0.4, s: 3 },
      { p: V(5.2, 0, 3.0), ry: -0.4, s: 3 },
    ][w];
  }
  private lensPos(w: number, sq = 1) {
    const c = this.cuePlace(w);
    const o = V(0, 0.072 * sq, 0.045).multiplyScalar(c.s).applyAxisAngle(UP, c.ry);
    return o.add(c.p);
  }
  private world(t: number) {
    const gs = [g1, g2, g3, g4, g5, g6, g7];
    let w = 0;
    for (const g of gs) if (t >= g + SW) w++;
    return Math.min(w, 7);
  }
  /** the base camera of each world, local time u from its GO */
  private shot(w: number, t: number): Shot {
    const c = this.lensPos(w);
    if (w === 0) {
      // wide enough to read as a small box on a desk with its cable (scale), not a frame-filling cabinet
      const k = sineInOut(pr(t, 0, 2));
      const wide = this.W > this.H;
      return sh(V(0.13 - 0.03 * k, wide ? 0.125 : 0.13, HOOK.z + 0.66 - 0.08 * k), V(0, wide ? 0.088 : 0.08, HOOK.z), wide ? 26 : 30, V(0, 0.09, HOOK.z + 0.04), 4);
    }
    if (w === 1) {
      // dust cap (the GO glow lives on in it) -> up to the flown 8-box hang, which fills the frame -> down to the cue light
      const d = this.sub.g.position;
      const hang = V(SUB.x + 0.05, HANG_Y - 1.45, 1.4);
      const k = expoInOut(pr(t, g1 + 0.3, g2 - 1.8));
      const a = sh(V(d.x + 0.04, d.y + 0.03, d.z + 0.78), V(d.x, d.y, d.z - 0.1), 34, V(d.x, d.y, d.z - 0.1), 3);
      const dr = pr(t, g2 - 1.8, g2 - 0.9);
      const b = sh(V(SUB.x + 1.55 + 0.1 * dr, HANG_Y - 3.9 + 0.15 * dr, 7.3 - 0.35 * dr), V(SUB.x + 0.05, HANG_Y - 2.15, 1.4), 40, hang, 1.2);
      const e = sh(V(SUB.x + 1.1, 1.55, SUB.z + 2.4), V(SUB.x + 0.1, 1.5, SUB.z), 40, c, 2.5);
      return t < g2 - 0.9 ? mixShot(a, b, k) : mixShot(b, e, sineInOut(pr(t, g2 - 0.9, g2)));
    }
    if (w === 2) {
      const k = sineInOut(pr(t, g2, g3));
      return mixShot(sh(V(-1.2, 4.3, 3.2), V(-0.6, 6.0, -1.4), 44, V(-0.5, 6.2, -1.4), 1.5), sh(V(3.9, 5.4, 1.4), V(4.7, 6.5, -1.4), 42, c, 2.5), k);
    }
    if (w === 3) {
      const k = sineInOut(pr(t, g3, g4));
      return mixShot(sh(V(0.4, 3.1, -3.4), V(0, 3.2, -4.6), 44, V(0, 3.2, -4.6), 1.8), sh(V(2.6, 1.3, 1.6), V(1.2, 2.4, -4.4), 46, c, 2.0), k);
    }
    if (w === 4) {
      const k = sineInOut(pr(t, g4, g5));
      return mixShot(sh(V(0.6, 2.0, 9.0), V(0, 3.4, -1.0), 50, V(0, 4.4, 0.6), 0.9), sh(V(2.2, 1.4, 3.6), V(-0.2, 1.8, 0.4), 46, c, 1.8), k);
    }
    const k = expoInOut(pr(t, g5, g6 - 0.5));
    const wide = sh(V(0, 3.6, 21), V(0, 3.4, -1), 44, V(0, 2.5, 0), 0.6);
    const near = sh(V(4.0, 1.6, 8.0), V(1.0, 2.6, -1), 48, V(0, 2, 0), 0.8);
    if (w === 5) return mixShot(near, wide, k);
    if (w === 6) return mixShot(wide, sh(V(0, 3.4, 18.5), V(0, 3.4, -1), 44, V(0, 2.5, 0), 0.6), sineInOut(pr(t, g6, g7)));
    return sh(V(0, 3.3, 17.8), V(0, 3.3, -1), 44, V(0, 2.5, 0), 0.5);
  }

  /** the GO lens centre in world space, through the character's current hop / squash / tilt */
  private goLens() {
    this.cue.g.updateMatrixWorld();
    return V(0, 0.072, 0.041).applyMatrix4(this.cue.g.matrixWorld);
  }
  /** camera roll through the GO push, unwinding in the next world (varies per GO, 0 for the straight pushes) */
  private goRoll(t: number) {
    for (const [i, g] of [g1, g2, g3, g4, g5].entries()) {
      const d = t - g;
      const R = GOV[i].roll;
      if (!R) continue;
      if (d >= -0.06 && d < SW) return R * expoIn(pr(d, -0.06, SW));
      if (d >= SW && d < SW + 0.6) return -0.5 * R * (1 - expoOut(pr(d, SW, SW + 0.6)));
    }
    return 0;
  }
  private cameraAt(t: number): Shot {
    const w = this.world(t);
    let s = this.shot(w, t);
    const gs = [g1, g2, g3, g4, g5, g6];
    for (let i = 0; i < gs.length; i++) {
      const g = gs[i];
      if (i <= 4 && t >= g - 0.06 && t < g + SW) {
        // push into the GO lens (the swirl takes the frame), then the next world opens behind it
        const lp = this.goLens();
        const k = expoIn(pr(t, g - 0.06, g + SW));
        const dir = s.pos.clone().sub(lp).normalize();
        const end = lp.clone().addScaledVector(dir, 0.05 * this.cuePlace(i).s);
        s = sh(s.pos.clone().lerp(end, k), s.look.clone().lerp(lp, Math.min(1, k * 1.5)), s.fov, s.focus.clone().lerp(lp, k), s.bokeh);
      }
      if (i <= 4 && t >= g + SW && t < g + SW + 0.6) {
        const k = 1 - expoOut(pr(t, g + SW, g + SW + 0.6));
        s.pos.lerp(s.look, 0.3 * k);
      }
    }
    // the drop: a shake on the beat (small, never whole-frame luminance)
    if (t >= g6 && t < g7) {
      const b = beatPulse(t, g6, g7);
      s.pos.y += 0.05 * b;
      s.pos.x += 0.03 * b * Math.sin(t * 40);
    }
    return s;
  }

  render(t: number, frame: number, lockNdc: [number, number]) {
    const w = this.world(t);
    const a = act(t);
    // ---- the character
    const cp = this.cuePlace(w);
    this.hookFloor.visible = this.hookRefl.visible = w === 0;
    const g = this.cue.g;
    g.position.copy(cp.p);
    g.position.y += a.hop * 0.03 * cp.s;
    g.rotation.set(0, cp.ry, (a.rot * Math.PI) / 180);
    g.scale.set(cp.s / Math.sqrt(a.sq), cp.s * a.sq, cp.s / Math.sqrt(a.sq));
    g.visible = t < g7 + 0.55;
    this.M.lensRed.emissiveIntensity = 0.12 + 9 * a.red;
    this.M.lensGreen.emissiveIntensity = 0.1 + 11 * a.green;
    this.cue.pg.intensity = 0.06 * a.green * cp.s * cp.s;
    this.cue.pr.intensity = 0.03 * a.red * cp.s * cp.s;
    // ---- SOUND: the cone pushes on every beat; the dust cap holds the GO glow
    const push = beatPulse(t, g1, g2 + 0.5);
    this.sub.w.moving.position.z = 0.014 * push;
    this.M.capGlass.emissiveIntensity = 2.8 * Math.max(0, 1 - pr(t, g1 + SW, g1 + 1.4)) + (0.35 + 0.5 * push) * (t < g2 + 0.5 ? 1 : 0);
    this.air.uniforms.uT.value = t - g1;
    this.air.uniforms.uOn.value = w === 1 ? 0.55 * cl((t - g1 - SW) / 0.4) : 0;
    // ---- LIGHT: homing, fire, chase
    const fire = t >= G.q2fire && t < g3 + SW ? cl((t - G.q2fire) / 0.08) : 0;
    const show = t >= g5 + SW && t < g7 + 0.2 ? (t >= G.hush && t < g6 ? 0.08 : t >= g6 ? 1.15 : 0.7) * cl((t - g5 - SW) / 0.4) : 0;
    this.heads.forEach((h, i) => {
      const hm = G.q2home[i];
      const d = t - hm;
      let pan = 0;
      let tilt = 0.25;
      if (d > 0) {
        pan = d < 0.7 ? 2.6 * Math.sin(Math.PI * cl(d / 0.7)) : 0;
        tilt = 0.25 + (d > 0.15 ? 0.5 * Math.sin(Math.PI * cl((d - 0.15) / 0.7)) : 0);
      }
      const aim = (i - 2) * 0.2;
      const kAim = settle(t - (hm + 0.75));
      pan += aim * kAim;
      tilt += 0.45 * kAim;
      for (const [j, c] of G.q2chase.entries()) tilt += 0.18 * (j % 2 ? -1 : 1) * (i % 2 ? 1 : -1) * (settle(t - c) - (t > c ? 0 : 0));
      if (show > 0) {
        pan = aim * 1.4 + 0.5 * Math.sin(t * 1.3 + i);
        tilt = 0.7 + 0.25 * Math.sin(t * 0.9 + i * 1.7) + (t >= g6 ? 0.2 * beatPulse(t, g6, g7) * (i % 2 ? 1 : -1) : 0);
      }
      h.yoke.rotation.y = pan;
      h.head.rotation.x = tilt;
      const on = Math.max(fire, show);
      const chase = t >= G.q2chase[0] && t < g3 ? 0.65 + 0.35 * Math.cos(Math.PI * 2 * ((t - G.q2chase[0]) / BEAT + i * 0.2)) : 1;
      const col = t >= g6 ? (i % 2 ? GREEN : new THREE.Color(0.9, 0.95, 1)) : i === 2 ? GREEN : new THREE.Color(0.86, 0.92, 1);
      const bm = h.beam.material as THREE.ShaderMaterial;
      bm.uniforms.uI.value = 0.55 * on * chase;
      bm.uniforms.uTime.value = t;
      (bm.uniforms.uColor.value as THREE.Color).copy(col);
      h.spot.intensity = 900 * on * chase;
      h.spot.color.copy(col);
      h.beam.visible = on > 0.001;
    });
    this.M.headLens.emissiveIntensity = 7 * Math.max(fire, show);
    // ---- AV: the wall ripples alive (Gray-Scott), then PRODUCTION flies its pixels into the truss
    const wallOn = (t >= g2 + 2.0 && t < g4 + 3.6) || t >= g5 + SW;
    const rdT = t < g4 ? t - (g3 - 0.2) : t < g5 + SW ? g4 - (g3 - 0.2) : t - (g5 + SW) + 3.2;
    const v = rdT > 0 ? rdTo(Math.floor(Math.min(rdT, 8) * 280)) : RD_ZERO;
    const glow = t >= g7 ? Math.max(0, 1 - pr(t, g7, g7 + 0.4)) : t >= g6 ? 1.25 : t >= G.hush && t < g6 ? 0.1 : 1;
    const q4 = t >= g4 + SW && t < g5 + SW;
    for (let i = 0; i < RW * RH; i++) {
      const home = this.ledHome[i];
      const vi = v[i];
      const c = rdT > 0 && Number.isFinite(vi) ? cl((vi - 0.08) / 0.26) : 0;
      const ripple = 0.5 + 0.5 * Math.sin((home.x * 1.3 + home.y) * 2 - t * 5);
      let lvl = wallOn ? c * glow * (0.9 + 0.35 * ripple) : 0;
      // pixel streams (Q4): each wall band peels off nearest-first, arcs out toward the lens and up into its truss
      // section, gathers there as a dotted outline, and is absorbed when the section locks on the beat
      let p = home;
      let sc = 1;
      if (q4) {
        const n = this.ledSec[i];
        const arr = this.secArr[n];
        const FL = 0.5;
        const stream = Math.min(0.75, arr - FL - 0.04 - (g4 + SW + 0.05));
        const dep = arr - FL - 0.04 - stream * (1 - this.ledRank[i]);
        const u = pr(t, dep, dep + FL);
        if (t >= arr - 0.04) sc = 0;
        else if (u > 0) {
          const k = u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
          const to = this.secA[n].clone().lerp(this.secB[n], rand(i, 5)).add(V((rand(i, 6) - 0.5) * 0.26, (rand(i, 7) - 0.5) * 0.26, (rand(i, 8) - 0.5) * 0.26));
          const c1 = home.clone().lerp(to, 0.5).add(V(0, 0.9 + 0.8 * rand(i, 9), 2.4 + 1.2 * rand(i, 10)));
          p = home.clone().multiplyScalar((1 - k) * (1 - k)).add(c1.multiplyScalar(2 * k * (1 - k))).add(to.multiplyScalar(k * k));
          sc = 1 + 0.9 * Math.sin(Math.PI * k);
          lvl = Math.max(lvl, 1.05);
        }
      }
      this.col.setRGB(0.012 + lvl * 0.27, 0.02 + lvl * 0.6, 0.008 + lvl * (0.08 + 0.12 * ripple));
      if (!wallOn && lvl <= 0) this.col.setRGB(0.004, 0.006, 0.004);
      this.led.setColorAt(i, this.col);
      this.led.setMatrixAt(i, this.m4.makeScale(sc, sc, sc).setPosition(p));
    }
    this.led.instanceMatrix.needsUpdate = true;
    if (this.led.instanceColor) this.led.instanceColor.needsUpdate = true;
    // goal-post sections lock in on the beats, three per beat, with overshoot
    this.buildStruts.forEach((st, i) => {
      const sec = st.sec % 100;
      const run = Math.floor(st.sec / 100);
      const n = run === 0 ? sec : run === 2 ? 6 + sec : 23 - sec;
      const arr = this.secArr[n];
      const k = t < g4 ? 0 : settle(t - (arr - 0.1), 2.6, 6);
      const gl = t < g4 + SW || t >= g5 + SW ? 0 : t < arr - 0.04 ? 0.12 * pr(t, arr - 0.7, arr - 0.1) : 1.4 * Math.exp(-(t - arr + 0.04) / 0.22);
      this.buildGlow.setColorAt(i, this.col.copy(GREEN).multiplyScalar(gl));
      const off = V(0, (1 - Math.max(0, k)) * 0.6, 0);
      strut(st.a.clone().add(off), st.b.clone().add(off), st.r * 2.2, this.m4);
      this.buildGlow.setMatrixAt(i, gl > 0.002 ? this.m4 : this.m4.makeScale(0, 0, 0));
      if (k <= 0) {
        this.build.setMatrixAt(i, this.m4.makeScale(0, 0, 0));
        return;
      }
      strut(st.a.clone().add(off), st.b.clone().add(off), st.r, this.m4);
      this.build.setMatrixAt(i, this.m4);
    });
    this.build.instanceMatrix.needsUpdate = true;
    this.buildGlow.instanceMatrix.needsUpdate = true;
    if (this.buildGlow.instanceColor) this.buildGlow.instanceColor.needsUpdate = true;
    this.rostra.forEach((m, i) => {
      const k = t < g4 ? 0 : settle(t - (g4 + 1.0 + i * 0.5), 2.2, 6);
      m.visible = k > 0;
      m.position.y = -(this.rostraH[i] + 0.02) * (1 - Math.min(k, 1.03));
    });
    // ---- SHOW: far crowd and confetti
    const crowdOn = t >= g5 + SW;
    this.crowd.visible = this.crowdUp.visible = this.phones.visible = crowdOn;
    if (crowdOn)
      for (let i = 0; i < CROWD + CROWD_UP; i++) {
        const up = i >= CROWD;
        const x = (rand(i, 1) - 0.5) * 22;
        const z = 9 + rand(i, 2) * (up ? 4.5 : 6.2); // behind the near SHOW camera (z 8), 2.6 m or more in front of the wide one
        const s = 0.9 + 0.2 * rand(i, 4);
        const jump = t >= g6 && t < g7 ? 0.18 * beatPulse(t + 0.04 * rand(i, 6), g6, g7) : 0.02 * Math.sin(t * 2 + i);
        _q.setFromAxisAngle(UP, (rand(i, 17) - 0.5) * 0.6);
        this.m4.compose(V(x, -0.05 + jump, z), _q, V(s * (0.9 + 0.2 * rand(i, 18)), s, s));
        if (!up) this.crowd.setMatrixAt(i, this.m4);
        else {
          this.crowdUp.setMatrixAt(i - CROWD, this.m4);
          this.phones.setMatrixAt(i - CROWD, this.m4);
        }
      }
    this.crowd.instanceMatrix.needsUpdate = true;
    this.crowdUp.instanceMatrix.needsUpdate = true;
    this.phones.instanceMatrix.needsUpdate = true;
    const after = t >= G.land7 ? sineInOut(pr(t, G.land7, G.land7 + 1.2)) : 0;
    const stageLvl = Math.min(1.2, show) * (t >= g6 && t < g7 ? 1 + 0.5 * beatPulse(t, g6, g7) : 1) + 0.35 * after;
    this.crowdU.uRim.value = (this.H > this.W ? 0.4 : 0.3) * stageLvl; // round 6: a touch more rim at phone size (9:16)
    this.crowdU.uHaze.value.setRGB(0.011, 0.016, 0.011).multiplyScalar(stageLvl);
    for (let i = 0; i < CONF; i++) {
      const b = i % BURSTS.length;
      const tau = t - BURSTS[b];
      if (tau < 0 || tau > 4.5 || t >= g7 + 0.5) {
        this.conf.setMatrixAt(i, this.m4.makeScale(0, 0, 0));
        continue;
      }
      const side = rand(i, 11) < 0.5 ? -1 : 1;
      const th = 0.25 + 0.45 * rand(i, 12);
      const ph = rand(i, 13) * Math.PI * 2;
      const sp = 9 + 6 * rand(i, 14);
      const v0 = V(Math.sin(th) * Math.cos(ph) - side * 0.35, Math.cos(th), Math.sin(th) * Math.sin(ph) + 0.3).multiplyScalar(sp);
      const kd = 1.8;
      const e = (1 - Math.exp(-kd * tau)) / kd;
      const gt = 9.8 / kd;
      const pos = V(side * 4.5 + v0.x * e, 0.6 + (v0.y + gt) * e - gt * tau * 0.18, 2.0 + v0.z * e);
      pos.y = Math.max(0.01, pos.y);
      _q.setFromEuler(new THREE.Euler(tau * (5 + 6 * rand(i, 15)), tau * (3 + 4 * rand(i, 16)), ph));
      this.conf.setMatrixAt(i, this.m4.compose(pos, _q, V(1, 1, 1)));
    }
    this.conf.instanceMatrix.needsUpdate = true;
    // ---- camera
    const s = this.cameraAt(t);
    const cam = this.cam;
    cam.position.copy(s.pos);
    cam.fov = s.fov;
    cam.updateProjectionMatrix();
    cam.lookAt(s.look);
    cam.rotateZ(this.goRoll(t));
    cam.updateMatrixWorld();
    this.dof.target = s.focus.clone();
    this.dof.bokehScale = s.bokeh;
    // ---- Q7: the GO lamp flies home into the 7 (screen target from the lockup layout)
    const fly = pr(t, g7 + 0.5, G.land7);
    this.flyer.visible = t >= g7 + 0.45 && t < G.land7 + 0.12;
    if (this.flyer.visible) {
      const from = this.lensPos(5);
      const dist = 2.2;
      const to = V(lockNdc[0], lockNdc[1], 0.5).unproject(cam).sub(cam.position).normalize().multiplyScalar(dist).add(cam.position);
      const mid = from.clone().lerp(to, 0.5).add(V(0, 3.2, 0));
      const k = expoInOut(fly);
      const p = from.clone().multiplyScalar((1 - k) * (1 - k)).add(mid.multiplyScalar(2 * k * (1 - k))).add(to.clone().multiplyScalar(k * k));
      this.flyer.position.copy(p);
      const st = 1 + 0.6 * Math.sin(Math.PI * k);
      this.flyer.scale.set(1 / Math.sqrt(st), st, 1 / Math.sqrt(st)).multiplyScalar(lerp(3, 0.9, k));
    }
    // ---- lights per world (motivated key, rim separation, coloured fill)
    const L = (sp: THREE.SpotLight, p: THREE.Vector3, tg: THREE.Vector3, i: number) => {
      sp.position.copy(p);
      sp.target.position.copy(tg);
      sp.intensity = i;
      sp.target.updateMatrixWorld();
    };
    const cpos = cp.p;
    const dark = t >= g7 ? 1 - pr(t, g7, g7 + 0.35) : t >= G.hush && t < g6 ? 0.12 : 1;
    this.key.color.copy(TUNG);
    if (w === 0) {
      L(this.key, V(cpos.x - 0.9, 1.3, cpos.z + 0.7), cpos, 40 * cl(t / 0.5));
      L(this.rim, V(cpos.x + 0.5, 0.6, cpos.z - 0.9), cpos, 25);
      L(this.fill, V(cpos.x, 0.5, cpos.z + 0.6), cpos, 0.4 * a.green);
    } else if (w === 1) {
      // the key and rim follow the camera up to the hang (hk) and back down to the sub
      const hk = expoInOut(pr(t, g1 + 0.3, g2 - 1.8)) * (1 - sineInOut(pr(t, g2 - 0.9, g2)));
      const hang = V(SUB.x, HANG_Y - 1.45, 1.4);
      L(this.key, V(SUB.x + 2.4, 3.6, SUB.z + 2.6).lerp(V(SUB.x + 3.0, 4.2, 6.2), hk), SUB.clone().add(V(0, 1, 0)).lerp(hang, hk), lerp(300, 380, hk));
      this.key.color.copy(TUNG).lerp(NEUTRAL, hk);
      L(this.rim, V(SUB.x - 1.6, 4.5, SUB.z - 2.4).lerp(V(SUB.x - 1.2, HANG_Y + 2.2, -2.6), hk), SUB.clone().add(V(0, 2.5, 0)).lerp(hang, hk), lerp(500, 1600, hk));
      L(this.fill, V(SUB.x + 0.6, 1.2, SUB.z + 1.6), this.sub.g.position, 3 + 25 * push);
    } else if (w === 2) {
      L(this.key, V(2, 3, 3), V(0, TRUSS_Y, TRUSS_Z), 200);
      L(this.rim, V(0, 9, -5), V(0, TRUSS_Y, TRUSS_Z), 260);
      L(this.fill, V(5, 5, 1), cpos, 6 * a.green);
    } else if (w === 3) {
      L(this.key, V(3, 2.4, 0.5), cpos, 120);
      L(this.rim, V(-3, 6, -2), WALL.c, 200);
      L(this.fill, V(0, 1, 0), WALL.c, 0);
    } else if (w === 4) {
      L(this.key, V(4, 6, 6), V(0, 1.5, 0.5), 260 * dark);
      L(this.rim, V(-2, 7, -3.5), V(0, 2, 0.6), 320 * dark);
      L(this.fill, V(0, 1.5, 3), V(0, 1, 0), 20);
    } else {
      const after7 = t >= G.land7 ? sineInOut(pr(t, G.land7, G.land7 + 1.2)) : 0;
      L(this.key, V(6, 9, 9), V(0, 1.5, 0), 500 * dark + 70 * after7);
      L(this.rim, V(0, 8, -4), V(0, 1, 6), 900 * dark * (t >= g6 ? 1 + 0.4 * beatPulse(t, g6, g7) : 1) + 240 * after7);
      L(this.fill, V(0, 1.2, 4), cpos, 4 * a.red);
    }
    // ---- GO transition (round 5): ring on the lens rim during the push, a flash of green on the cut, a varied reveal
    const tanH = Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2);
    const lensR = (R: number, p: THREE.Vector3) => R / (2 * Math.max(0.005, p.distanceTo(cam.position)) * tanH);
    const U = (k: string, v: unknown) => (this.swirl.uniforms.get(k)!.value = v);
    let ring = 0, rr = 0, fl = 0, kk = 0, mode = 0, bl = 0, dbl = 0, rot = 0, op = 0;
    const lc = new THREE.Vector2(0.5, 0.5);
    const ic = new THREE.Vector2(0.5, 0.5);
    for (const [i, gg] of [g1, g2, g3, g4, g5].entries()) {
      const d = t - gg;
      const V5 = GOV[i];
      if (d < -0.06 || d > SW + V5.dur + 0.02) continue;
      mode = i;
      bl = V5.bl;
      dbl = V5.dbl;
      rot = V5.spin * d;
      if (d < SW) {
        const lw = this.goLens();
        const lp = lw.clone().project(cam);
        lc.set(lp.x * 0.5 + 0.5, lp.y * 0.5 + 0.5);
        rr = lensR(0.0395 * this.cuePlace(i).s, lw);
        ring = cl((rr - 0.05) / 0.12) * (1 - cl((rr - 1.1) / 0.4));
        // round 7: GO2's iris ramp starts a frame earlier (SW - 0.105), so the iris holds 3 frames, not 2; the swap stays at SW
        op = sineInOut(pr(d, SW - (i === 1 ? 0.105 : 0.075), SW - 0.01));
        fl = V5.peak * op;
      } else {
        op = 1;
        fl = V5.peak;
        kk = sineInOut(pr(d, SW + 0.01, SW + V5.dur));
        if (kk >= 1) fl = 0;
        if (i === 0) {
          const dc = this.sub.g.position.clone().add(V(0, 0, -0.06)).project(cam);
          ic.set(dc.x * 0.5 + 0.5, dc.y * 0.5 + 0.5);
        }
        if (i === 1) {
          // round 6: the beam pulls back into the centre moving head's lens (that head fires green later, at Q2 fire)
          const hd = this.heads[2].head;
          hd.updateWorldMatrix(true, false);
          const hp = hd.localToWorld(V(0, -0.17, 0)).project(cam);
          if (hp.z < 1) ic.set(Math.min(0.88, Math.max(0.12, hp.x * 0.5 + 0.5)), Math.min(0.88, Math.max(0.12, hp.y * 0.5 + 0.5)));
        }
      }
    }
    U("lC", lc);
    U("lR", rr);
    U("lRing", ring);
    U("lDbl", dbl);
    U("lBl", bl);
    U("lRot", rot);
    U("lFl", fl);
    U("lMode", mode);
    U("lK", kk);
    U("lOp", op);
    U("lIC", ic);
    U("lAsp", this.W / this.H);
    this.grain.uniforms.get("seed")!.value = frame;
    this.composer.render(1 / 30);
    this.r.getContext().finish();
  }
}

let ready: Promise<Stage> | null = null;
export const getStage = (canvas: HTMLCanvasElement, W: number, H: number, hdrUrl: string) => {
  if (!ready)
    ready = new RGBELoader().loadAsync(hdrUrl).then((env) => {
      env.mapping = THREE.EquirectangularReflectionMapping;
      return new Stage(canvas, W, H, env);
    });
  return ready;
};
