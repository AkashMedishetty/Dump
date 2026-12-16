// PhE "Core" - physically based studio renderer (three.js, headless Chromium / SwiftShader).
// Units: millimetres. A card is three real plies (cotton face with 3 punched wells, Electric Blue core,
// cotton back). Letterpress bite = height field from the plate artwork (normal + self-shadow march),
// wells = real geometry. Soft window light, sky occlusion, depth of field and anti-aliasing come from
// progressive accumulation: every frame jitters the light inside the window, samples the sky
// hemisphere with a shadowed fill light, moves the camera inside the lens aperture, and shifts sub-pixel.
import * as THREE from 'three';

const CARD = { w: 89, h: 51, r: 1.1 };
const PLY = { back: 0.45, core: 0.35, face: 0.45 };
const T = PLY.back + PLY.core + PLY.face;
const lin = hex => new THREE.Color(hex);     // Color() converts sRGB hex -> linear working space

// ------------------------------------------------------------------ GLSL
const NOISE = /* glsl */`
vec2 hash22(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.xx + p3.yz) * p3.zy) * 2.0 - 1.0; }
float gnoise(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f*f*(3.0-2.0*f);
  return mix(mix(dot(hash22(i), f), dot(hash22(i+vec2(1,0)), f-vec2(1,0)), u.x), mix(dot(hash22(i+vec2(0,1)), f-vec2(0,1)), dot(hash22(i+vec2(1,1)), f-vec2(1,1)), u.x), u.y); }
vec3 perturbN(vec3 pos, vec3 N, float h0, float hx, float hy, float fd){
  vec3 sx = dFdx(pos), sy = dFdy(pos); vec3 R1 = cross(sy, N), R2 = cross(N, sx);
  float det = dot(sx, R1) * fd; vec3 g = sign(det) * ((hx - h0) * R1 + (hy - h0) * R2);
  return normalize(abs(det) * N - g); }
`;

// cotton tooth, mm in -> mm height out
const PAPER = /* glsl */`
float paperH(vec2 p){
  float h = 0.0060*gnoise(p*0.8) + 0.0060*gnoise(p*2.4+7.1) + 0.0045*gnoise(p*6.5+3.7) + 0.0030*gnoise(p*17.0+1.3) + 0.0012*gnoise(p*45.0+8.0);
  vec2 q1 = mat2(0.80,-0.60,0.60,0.80)*p, q2 = mat2(-0.31,-0.95,0.95,-0.31)*p, q3 = mat2(0.99,0.14,-0.14,0.99)*p;
  h += 0.0016*(gnoise(vec2(q1.x*7.0, q1.y*24.0)) + gnoise(vec2(q2.x*7.0, q2.y*24.0)+11.0) + gnoise(vec2(q3.x*7.0, q3.y*24.0)+23.0));
  h += 0.0030*abs(gnoise(p*4.2+2.0)) + 0.0020*abs(gnoise(p*10.0+6.0));
  return h * uPaperAmp; }
`;

function plyMaterial(o) {
  const m = new THREE.MeshPhysicalMaterial({ color: lin(o.color), roughness: o.rough, metalness: 0, sheen: o.sheen ?? 0.35, sheenRoughness: 0.75, sheenColor: lin(o.sheenColor || o.color), envMapIntensity: 1 });
  const U = {
    uTopArt: { value: o.top?.tex || BLANK }, uTopRect: { value: new THREE.Vector4(...(o.top?.rect || [0, 0, 1, 1])) }, uTopDepth: { value: o.top?.depth || 0 }, uTopOn: { value: o.top ? 1 : 0 },
    uBotArt: { value: o.bot?.tex || BLANK }, uBotRect: { value: new THREE.Vector4(...(o.bot?.rect || [0, 0, 1, 1])) }, uBotDepth: { value: o.bot?.depth || 0 }, uBotOn: { value: o.bot ? 1 : 0 },
    uInk: { value: lin(o.ink || '#2A0D6E') }, uInkRough: { value: 0.52 }, uPaperAmp: { value: o.paperAmp ?? 1 }, uMottle: { value: o.mottle ?? 1 },
  };
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vLocal; varying vec3 vObjN; varying vec3 vTv; varying vec3 vBv; varying vec3 vNv;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvLocal = position; vObjN = normal; vTv = normalize(normalMatrix*vec3(1,0,0)); vBv = normalize(normalMatrix*vec3(0,1,0)); vNv = normalize(normalMatrix*vec3(0,0,1));');
    const lightsChunk = THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n\t\tdirectLight.color *= hfShadow( directLight.direction );').replace('getSpotLightInfo( spotLight, geometryPosition, directLight );', 'getSpotLightInfo( spotLight, geometryPosition, directLight );\n\t\tdirectLight.color *= hfShadow( directLight.direction );');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
varying vec3 vLocal; varying vec3 vObjN; varying vec3 vTv; varying vec3 vBv; varying vec3 vNv;
uniform sampler2D uTopArt; uniform vec4 uTopRect; uniform float uTopDepth; uniform float uTopOn;
uniform sampler2D uBotArt; uniform vec4 uBotRect; uniform float uBotDepth; uniform float uBotOn;
uniform vec3 uInk; uniform float uInkRough; uniform float uPaperAmp; uniform float uMottle;
${NOISE}${PAPER}
float inkAmt; float gFs; vec2 gD; float gDepth; float gOn; float gArtG; vec3 gT; vec3 gB; vec3 gN;
vec4 art(vec2 d){
  if (gOn < 0.5) return vec4(0.0);
  vec4 R = gFs > 0.0 ? uTopRect : uBotRect; vec2 uv = (d - R.xy) / R.zw;
  if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) return vec4(0.0);
  return gFs > 0.0 ? texture2D(uTopArt, uv) : texture2D(uBotArt, uv); }
float Htot(vec2 d, out float g){ vec4 a = art(d); g = a.g; return -gDepth*a.g + paperH(d)*(1.0 - 0.25*a.g); }
float hfShadow(vec3 Lv){
  if (gOn < 0.5 || gDepth <= 0.0) return 1.0;
  vec3 Lf = vec3(dot(Lv, gT), dot(Lv, gB), dot(Lv, gN));
  if (Lf.z <= 0.0) return 1.0;
  float hl = length(Lf.xy); if (hl < 1e-4) return 1.0;
  vec2 dir = vec2(Lf.x, -Lf.y) / hl; float tanE = Lf.z / hl;
  float range = min(gDepth / max(tanE, 0.05), 2.5);
  float h0 = -gDepth*gArtG; float occ = 0.0;
  for (int k = 1; k <= 22; k++){ float s = range*float(k)/22.0; float hs = -gDepth*art(gD + dir*s).g; occ = max(occ, (hs - (h0 + s*tanE)) / (0.012 + 0.10*s)); }
  return 1.0 - clamp(occ, 0.0, 1.0); }
`)
      .replace('#include <map_fragment>', `#include <map_fragment>
gFs = vObjN.z > 0.5 ? 1.0 : (vObjN.z < -0.5 ? -1.0 : 0.0);
gD = gFs > 0.0 ? vec2(vLocal.x, 51.0 - vLocal.y) : vLocal.xy;
gDepth = gFs > 0.0 ? uTopDepth : uBotDepth; gOn = gFs > 0.0 ? uTopOn : (gFs < 0.0 ? uBotOn : 0.0);
gT = vTv; gB = gFs * vBv; gN = gFs * vNv;
vec4 A0 = art(gD); gArtG = A0.g;
float inkN = gnoise(gD*38.0) + 0.5*gnoise(gD*90.0+5.0);
inkAmt = smoothstep(0.40, 0.60, A0.r + 0.16*inkN);
float salt = smoothstep(0.30, 0.62, gnoise(gD*55.0+9.0)) * 0.10 * (1.0 - A0.g);
float mott = 1.0 + uMottle*(0.022*gnoise(gD*0.45) + 0.012*gnoise(gD*4.0+2.0) + 0.010*gnoise(gD*22.0));
float tooth = paperH(gD) / max(uPaperAmp, 0.01);
vec3 inkCol = uInk * (0.93 + 0.10*gnoise(gD*7.0) + 0.06*gnoise(gD*31.0) + 14.0*tooth) * (1.0 - 0.08*A0.g);
diffuseColor.rgb = mix(diffuseColor.rgb * mott, inkCol, inkAmt * (1.0 - salt));
`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor * (0.96 + 0.06*gnoise(gD*3.0)), uInkRough, inkAmt);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ float g0, gx, gy; vec2 ddx = dFdx(gD), ddy = dFdy(gD);
  float h0 = Htot(gD, g0), hx = Htot(gD + ddx, gx), hy = Htot(gD + ddy, gy);
  normal = perturbN(-vViewPosition, normal, h0, hx, hy, faceDirection); }
`)
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.sheenColor *= (1.0 - inkAmt);')
      .replace('#include <lights_fragment_begin>', lightsChunk);
  };
  m.customProgramCacheKey = () => 'ply-v3';
  return m;
}

function edgeMaterial(color, rough = 0.95) {
  const m = new THREE.MeshPhysicalMaterial({ color: lin(color), roughness: rough, metalness: 0, sheen: 0.4, sheenRoughness: 0.8, sheenColor: lin(color) });
  m.onBeforeCompile = sh => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLocal;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLocal = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vLocal;\n${NOISE}
float edgeH(vec3 p){ float s = p.x + p.y; return 0.0030*gnoise(vec2(s*6.0, p.z*30.0)) + 0.0020*gnoise(vec2(s*40.0, p.z*70.0)+3.0) + 0.0015*gnoise(vec2(s*1.5, p.z*8.0)+7.0); }`)
      .replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb *= 0.97 + 0.05*gnoise(vec2((vLocal.x+vLocal.y)*3.0, vLocal.z*20.0));')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 dx = dFdx(vLocal), dy = dFdy(vLocal); float h0 = edgeH(vLocal); normal = perturbN(-vViewPosition, normal, h0, edgeH(vLocal+dx), edgeH(vLocal+dy), faceDirection); }`);
  };
  m.customProgramCacheKey = () => 'edge-v2';
  return m;
}

function surfaceMaterial(kind) {
  const P = kind === 'stone'
    ? { color: '#CEC7BB', rough: 0.62, amp: 1 }
    : { color: kind === 'oak' ? '#D6C7AE' : '#958D84', rough: 0.86, amp: 0.25 };
  const m = new THREE.MeshPhysicalMaterial({ color: lin(P.color), roughness: P.rough, metalness: 0, specularIntensity: 0.6 });
  m.onBeforeCompile = sh => {
    sh.uniforms.uAmp = { value: P.amp };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; uniform float uAmp;\n${NOISE}
float stoneH(vec2 p){ float pore = smoothstep(0.42, 0.56, gnoise(p*7.0+31.0)) * smoothstep(0.1, 0.4, gnoise(p*0.9+4.0));
  return uAmp*(0.0035*gnoise(p*2.5) + 0.0022*gnoise(p*11.0+1.0) - 0.012*pore) + (1.0-uAmp)*0.004*(gnoise(p*3.0)+0.5*gnoise(p*14.0)); }`)
      .replace('#include <map_fragment>', `#include <map_fragment>
{ vec2 p = vW.xz;
  float tone = 1.0 + uAmp*(0.07*gnoise(p*0.008) + 0.05*gnoise(p*0.03+3.0) + 0.035*gnoise(p*0.16+9.0) + 0.02*gnoise(p*0.9) + 0.02*gnoise(p*3.2)) + (1.0-uAmp)*(0.03*gnoise(p*0.02) + 0.012*gnoise(p*1.5));
  float speck = smoothstep(0.36, 0.48, gnoise(p*0.9+17.0)) * smoothstep(-0.2, 0.3, gnoise(p*0.05+1.0)) * uAmp;
  float fine = smoothstep(0.40, 0.55, gnoise(p*2.6+5.0)) * uAmp;
  float fleck = smoothstep(0.42, 0.52, gnoise(p*1.7+41.0)) * uAmp;
  float vein = smoothstep(0.03, 0.0, abs(gnoise(p*0.05+vec2(2.0, 8.0)) + 0.4*gnoise(p*0.25))) * uAmp;
  diffuseColor.rgb *= tone; diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(0.78,0.75,0.70), speck*0.7);
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(0.88,0.86,0.83), fine*0.5);
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*1.06, fleck*0.7); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*vec3(0.90,0.88,0.85), vein*0.0); }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec2 p = vW.xz; vec2 dx = dFdx(p), dy = dFdy(p); float h0 = stoneH(p); normal = perturbN(-vViewPosition, normal, h0, stoneH(p+dx), stoneH(p+dy), faceDirection); }`);
  };
  m.customProgramCacheKey = () => 'surface-' + kind;
  return m;
}

let BLANK;
const CPAD = 4.5; let CTEX = null;
// alpha = occlusion under / just around the card footprint (falls off over ~1.2 mm outside the edge)
function contactTex() {
  if (CTEX) return CTEX; const k = 24, W = Math.round((CARD.w + 2 * CPAD) * k), H = Math.round((CARD.h + 2 * CPAD) * k);
  const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.fillStyle = '#000'; x.fillRect(0, 0, W, H); x.filter = `blur(${(1.3 * k).toFixed(1)}px)`; x.fillStyle = '#fff';
  const r = CARD.r * k, x0 = CPAD * k + 0.15 * k, y0 = CPAD * k + 0.15 * k, w = CARD.w * k - 0.3 * k, h = CARD.h * k - 0.3 * k;
  x.beginPath(); x.roundRect(x0, y0, w, h, r); x.fill();
  const img = x.getImageData(0, 0, W, H); const d = img.data; for (let i = 0; i < d.length; i += 4) { d[i + 3] = d[i]; d[i] = d[i + 1] = d[i + 2] = 255; }
  x.putImageData(img, 0, 0);
  CTEX = new THREE.CanvasTexture(c); CTEX.colorSpace = THREE.NoColorSpace; return CTEX;
}

// ------------------------------------------------------------------ plate art -> texture (R = ink, G = impression height)
async function artTexture(name, rect, pxmm, renderer) {
  const inner = await (await fetch('/art/' + name)).text();
  const [x0, y0, w, h] = rect; const W = Math.round(w * pxmm), H = Math.round(h * pxmm);
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="${x0} ${y0} ${w} ${h}"><rect x="${x0 - 5}" y="${y0 - 5}" width="${w + 10}" height="${h + 10}" fill="#000"/>${inner}</svg>`;
  const img = new Image(); img.src = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' })); await img.decode();
  const layer = blurMm => { const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', { willReadFrequently: true }); x.fillStyle = '#000'; x.fillRect(0, 0, W, H); if (blurMm) x.filter = `blur(${(blurMm * pxmm).toFixed(2)}px)`; x.drawImage(img, 0, 0, W, H); return x.getImageData(0, 0, W, H).data; };
  const ink = layer(0.010), b1 = layer(0.03), b2 = layer(0.12);
  const out = new Uint8Array(W * H * 4);
  for (let i = 0; i < W * H; i++) {
    const k = i * 4; out[k] = ink[k];
    const hh = (0.76 * b1[k] + 0.24 * b2[k]) / 255; out[k + 1] = Math.round(255 * Math.min(1, hh * 1.04));
    out[k + 2] = 0; out[k + 3] = 255;
  }
  const tex = new THREE.DataTexture(out, W, H, THREE.RGBAFormat); tex.flipY = false; tex.colorSpace = THREE.NoColorSpace;
  tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy(); tex.needsUpdate = true;
  return tex;
}

// ------------------------------------------------------------------ geometry
function rrShape(w, h, r) {
  const s = new THREE.Shape(); s.moveTo(r, 0); s.lineTo(w - r, 0); s.absarc(w - r, r, r, -Math.PI / 2, 0, false); s.lineTo(w, h - r); s.absarc(w - r, h - r, r, 0, Math.PI / 2, false);
  s.lineTo(r, h); s.absarc(r, h - r, r, Math.PI / 2, Math.PI, false); s.lineTo(0, r); s.absarc(r, r, r, Math.PI, 1.5 * Math.PI, false); return s;
}
function plyGeometries(holes) {
  const ext = (shape, depth, z0, seg = 36) => { const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, curveSegments: seg }); g.translate(0, 0, z0); return g; };
  const face = rrShape(CARD.w, CARD.h, CARD.r);
  for (const hl of holes) { const p = new THREE.Path(); p.absarc(hl.x, CARD.h - hl.y, hl.r, 0, Math.PI * 2, true); face.holes.push(p); }
  return {
    back: ext(rrShape(CARD.w, CARD.h, CARD.r), PLY.back, 0),
    core: ext(rrShape(CARD.w, CARD.h, CARD.r), PLY.core, PLY.back),
    face: ext(face, PLY.face, PLY.back + PLY.core, 40),
  };
}

// ------------------------------------------------------------------ helpers
// Vogel (golden-angle) disc: evenly covers the unit disc for any N, no low-count correlation
const vogel = (k, n) => { const r = Math.sqrt((k + 0.5) / n), t = k * 2.399963229728653; return [r * Math.cos(t), r * Math.sin(t)]; };
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const dirFrom = (azDeg, elDeg) => { const a = THREE.MathUtils.degToRad(azDeg), e = THREE.MathUtils.degToRad(elDeg); return new THREE.Vector3(Math.cos(e) * Math.cos(a), Math.sin(e), Math.cos(e) * Math.sin(a)); };
function makeSweep(kind, z0, R) {
  const g = new THREE.PlaneGeometry(3000, 2400, 1, 240); g.rotateX(-Math.PI / 2);   // spans z -1200..1200
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const z = p.getZ(i); if (z >= z0) continue; const s = z0 - z; const th = s / R;
    if (th < Math.PI / 2) { p.setY(i, R * (1 - Math.cos(th))); p.setZ(i, z0 - R * Math.sin(th)); } else { p.setY(i, R + (s - R * Math.PI / 2)); p.setZ(i, z0 - R); }
  }
  g.computeVertexNormals(); const m = new THREE.Mesh(g, surfaceMaterial(kind)); m.receiveShadow = true; return m;
}

// ------------------------------------------------------------------ render one shot
export async function renderShot(cfg) {
  const t0 = performance.now();
  const W = cfg.w, H = cfg.h;
  const canvas = document.createElement('canvas'); canvas.width = W; canvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, alpha: false });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = cfg.exposure ?? 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  CTEX = null; BLANK = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); BLANK.needsUpdate = true;

  const scene = new THREE.Scene();
  // environment: a dim warm studio with one big window on the left (-x)
  const pm = new THREE.PMREMGenerator(renderer); const env = new THREE.Scene();
  const room = new THREE.Mesh(new THREE.BoxGeometry(10, 6, 10), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.30, 0.285, 0.27), side: THREE.BackSide })); room.position.y = 2.6; env.add(room);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(5, 3), new THREE.MeshBasicMaterial({ color: new THREE.Color(5.0, 5.0, 4.9), side: THREE.DoubleSide })); win.position.set(-4.95, 1.4, -0.8); win.rotation.y = Math.PI / 2; env.add(win);
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(6, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.9, 0.9, 0.92), side: THREE.DoubleSide })); ceil.position.y = 5.5; ceil.rotation.x = Math.PI / 2; env.add(ceil);
  scene.environment = pm.fromScene(env, 0.03).texture; scene.environmentIntensity = cfg.envI ?? 0.35;
  if (cfg.envRot) scene.environmentRotation.set(0, THREE.MathUtils.degToRad(cfg.envRot), 0);
  scene.background = new THREE.Color(cfg.bg || '#c9c2b6');

  // surface
  if (cfg.sweep) scene.add(makeSweep(cfg.surface, cfg.sweep.z0, cfg.sweep.R));
  else { const tbl = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), surfaceMaterial(cfg.surface)); tbl.rotation.x = -Math.PI / 2; tbl.receiveShadow = true; scene.add(tbl); }

  // art + materials
  const holes = cfg.holes; const G = plyGeometries(holes);
  const fa = cfg.art?.front || { rect: [0, 0, 89, 51], pxmm: 36 }, ba = cfg.art?.back || { rect: [0, 0, 89, 51], pxmm: 36 };
  const frontTex = await artTexture('front', fa.rect, fa.pxmm, renderer), backTex = await artTexture('back', ba.rect, ba.pxmm, renderer);
  const WARM = cfg.paper || '#F4F1EB', BLUE = cfg.core || '#2563EB';
  const mats = {
    face: [plyMaterial({ color: WARM, rough: 0.9, top: { tex: frontTex, rect: fa.rect, depth: cfg.depthFront ?? 0.30 } }), edgeMaterial(WARM)],
    core: [plyMaterial({ color: BLUE, rough: 0.92, sheen: 0.25, paperAmp: 0.7, mottle: 0.6 }), edgeMaterial(BLUE, 0.92)],
    back: [plyMaterial({ color: WARM, rough: 0.9, bot: { tex: backTex, rect: ba.rect, depth: cfg.depthBack ?? 0.17 } }), edgeMaterial(WARM)],
  };
  for (const c of cfg.cards) {
    const inner = new THREE.Group();
    for (const k of ['back', 'core', 'face']) { const m = new THREE.Mesh(G[k], mats[k]); m.position.set(-CARD.w / 2, -CARD.h / 2, 0); m.castShadow = m.receiveShadow = true; inner.add(m); }
    if (c.side === 'back') { inner.rotation.x = Math.PI / 2; inner.position.y = T; } else inner.rotation.x = -Math.PI / 2;
    const outer = new THREE.Group(); outer.add(inner);
    outer.position.set(c.x || 0, c.y || 0, c.z || 0);
    outer.rotation.set(THREE.MathUtils.degToRad(c.rx || 0), THREE.MathUtils.degToRad(c.ry || 0), THREE.MathUtils.degToRad(c.rz || 0), 'YXZ');
    scene.add(outer);
    // contact occlusion: a soft dark rounded-rect decal hugging the footprint of any card resting on the surface
    if ((c.y || 0) < 0.5 * T && cfg.contact !== 0) {
      const dec = new THREE.Mesh(new THREE.PlaneGeometry(CARD.w + 2 * CPAD, CARD.h + 2 * CPAD), new THREE.MeshBasicMaterial({ map: contactTex(), color: 0x000000, transparent: true, opacity: cfg.contact ?? 0.6, depthWrite: false }));
      dec.rotation.x = -Math.PI / 2; dec.position.set(c.x || 0, 0.03, c.z || 0); dec.rotation.z = THREE.MathUtils.degToRad(c.ry || 0);
      dec.renderOrder = -1; scene.add(dec);
    }
  }

  // lights
  const target = new THREE.Vector3(...(cfg.lightTarget || cfg.camera.target));
  const KD = cfg.key.dist || 0;   // >0: a real window-ish spot with inverse-square falloff across the set
  const key = KD ? new THREE.SpotLight(new THREE.Color(cfg.key.color || '#fffaf3'), cfg.key.i * KD * KD, 0, cfg.key.cone || 0.5, cfg.key.penumbra ?? 1, 2) : new THREE.DirectionalLight(new THREE.Color(cfg.key.color || '#fffaf3'), cfg.key.i); key.castShadow = true;
  const fill = new THREE.DirectionalLight(new THREE.Color(cfg.fill?.color || '#e9eefc'), cfg.fill?.i ?? 1.0); fill.castShadow = true;
  const LD = cfg.lightDist || 600;
  for (const [L, res] of [[key, cfg.shadowRes || 4096], [fill, 2048]]) {
    const b = cfg.shadowBox; L.shadow.mapSize.set(res, res); Object.assign(L.shadow.camera, { left: -b, right: b, top: b, bottom: -b, near: Math.max(1, LD - 300), far: LD + 300 });
    if (L.isSpotLight) { L.shadow.focus = Math.min(1, Math.atan(b * 1.2 / KD) / L.angle); Object.assign(L.shadow.camera, { near: Math.max(1, KD - 400), far: KD + 400 }); }
    L.shadow.bias = cfg.shadowBias ?? -0.00004; L.shadow.normalBias = cfg.normalBias ?? 0.01; L.target.position.copy(target); scene.add(L, L.target);
  }
  const keyDir = dirFrom(cfg.key.az, cfg.key.el);
  const keyU = new THREE.Vector3().crossVectors(keyDir, new THREE.Vector3(0, 1, 0)).normalize(), keyV = new THREE.Vector3().crossVectors(keyU, keyDir).normalize();

  // camera
  const cam = new THREE.PerspectiveCamera(cfg.camera.fov, W / H, cfg.camera.near || 5, 6000);
  if (cfg.camera.up) cam.up.set(...cfg.camera.up);
  const camPos = new THREE.Vector3(...cfg.camera.pos), camTgt = new THREE.Vector3(...cfg.camera.target);
  cam.position.copy(camPos); cam.lookAt(camTgt); cam.updateMatrixWorld();
  const cR = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), cU = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1);
  const focus = cfg.camera.focus ? new THREE.Vector3(...cfg.camera.focus) : camTgt;
  cam.updateProjectionMatrix(); const p0 = focus.clone().project(cam);

  // accumulate
  const N = cfg.frames || 32; const acc = new Float32Array(W * H * 3); const px = new Uint8Array(W * H * 4);
  const gl = renderer.getContext(); const LUT = new Float32Array(256); for (let i = 0; i < 256; i++) { const v = i / 255; LUT[i] = v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }
  let rs = 12345; const rnd = () => { rs = (rs * 1664525 + 1013904223) >>> 0; return rs / 4294967296; };
  for (let f = 0; f < N; f++) {
    const i = f + 1;
    // window area light: jitter direction inside a disc of angular radius `spread`
    const [vx, vy] = vogel((f * 37 + 11) % N, N); const a = Math.atan2(vy, vx), r = Math.hypot(vx, vy) * Math.tan(THREE.MathUtils.degToRad(cfg.key.spread ?? 3));
    const kd = keyDir.clone().addScaledVector(keyU, Math.cos(a) * r * (cfg.key.aspect ?? 1.6)).addScaledVector(keyV, Math.sin(a) * r).normalize();
    key.position.copy(target).addScaledVector(kd, KD || LD);
    // sky: cosine-weighted hemisphere, elevation >= minEl, biased to the window side
    const u1 = rnd(), u2 = rnd(); const minS = Math.sin(THREE.MathUtils.degToRad(cfg.fill?.minEl ?? 22));
    const sinEl = Math.sqrt(minS * minS + (1 - minS * minS) * u1); const az = 2 * Math.PI * u2;
    const fd = new THREE.Vector3(Math.cos(az) * Math.sqrt(1 - sinEl * sinEl), sinEl, Math.sin(az) * Math.sqrt(1 - sinEl * sinEl));
    fill.position.copy(target).addScaledVector(fd, LD);
    // lens: aperture disc + sub-pixel jitter
    const [ax, ay] = vogel((f * 61 + 5) % N, N); const la = Math.atan2(ay, ax), lr = Math.hypot(ax, ay) * (cfg.camera.aperture || 0);
    cam.position.copy(camPos).addScaledVector(cR, Math.cos(la) * lr).addScaledVector(cU, Math.sin(la) * lr);
    cam.lookAt(camTgt); cam.clearViewOffset(); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
    const p1 = focus.clone().project(cam);
    cam.setViewOffset(W, H, halton(i, 2) - 0.5 + (p1.x - p0.x) * W / 2, halton(i, 3) - 0.5 - (p1.y - p0.y) * H / 2, W, H);
    cam.updateProjectionMatrix();
    renderer.render(scene, cam);
    gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, px);
    for (let p = 0, q = 0; p < W * H; p++, q += 3) { const k = p * 4; acc[q] += LUT[px[k]]; acc[q + 1] += LUT[px[k + 1]]; acc[q + 2] += LUT[px[k + 2]]; }
    if (f % 8 === 0) console.log(`frame ${f + 1}/${N} ${((performance.now() - t0) / 1000).toFixed(1)}s`);
  }
  // resolve: average, vignette, film grain, flip
  const out = new ImageData(W, H); const d = out.data; const vg = cfg.vignette ?? 0.16; const gr = cfg.grain ?? 1.6;
  const enc = v => (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055) * 255;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const src = ((H - 1 - y) * W + x) * 3, dst = (y * W + x) * 4;
    const nx = (x / W - 0.5) * 2, ny = (y / H - 0.5) * 2; const v = 1 - vg * Math.pow((nx * nx * 0.8 + ny * ny) / 1.8, 1.25);
    const g = (rnd() + rnd() + rnd() - 1.5) * gr;
    for (let c = 0; c < 3; c++) d[dst + c] = Math.max(0, Math.min(255, Math.round(enc((acc[src + c] / N) * v) + g)));
    d[dst + 3] = 255;
  }
  const oc = document.createElement('canvas'); oc.width = W; oc.height = H; oc.getContext('2d').putImageData(out, 0, 0);
  renderer.dispose();
  console.log(`done ${((performance.now() - t0) / 1000).toFixed(1)}s`);
  return oc.toDataURL('image/png');
}
