// PhE "The Switch" - studio renderer (three.js in headless Chromium / SwiftShader). Units: millimetres.
// The card is built from the real parts in src/design.mjs: violet front ply with the capsule slot and the
// thumb notch, U-shaped rails, Warm White back ply (letterpress = height field from the LP plate), and the
// sliding insert carrying the Night Ink field and the Electric Blue knob. Soft light, sky occlusion, depth
// of field and anti-aliasing come from progressive accumulation: every frame jitters the key inside its
// softbox, samples the sky with a shadowed fill, jitters the kicker, moves the lens and shifts sub-pixel.
import * as THREE from 'three';

const lin = hex => new THREE.Color(hex);

const NOISE = /* glsl */`
vec2 hash22(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.xx + p3.yz) * p3.zy) * 2.0 - 1.0; }
float hash12(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float gnoise(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f*f*(3.0-2.0*f);
  return mix(mix(dot(hash22(i), f), dot(hash22(i+vec2(1,0)), f-vec2(1,0)), u.x), mix(dot(hash22(i+vec2(0,1)), f-vec2(0,1)), dot(hash22(i+vec2(1,1)), f-vec2(1,1)), u.x), u.y); }
vec3 perturbN(vec3 pos, vec3 N, float h0, float hx, float hy, float fd){
  vec3 sx = dFdx(pos), sy = dFdy(pos); vec3 R1 = cross(sy, N), R2 = cross(N, sx);
  float det = dot(sx, R1) * fd; vec3 g = sign(det) * ((hx - h0) * R1 + (hy - h0) * R2);
  return normalize(abs(det) * N - g); }
`;
// uncoated board tooth: mm in -> mm out
const PAPER = /* glsl */`
float paperH(vec2 p){
  float h = 0.0050*gnoise(p*0.9) + 0.0045*gnoise(p*2.6+7.1) + 0.0035*gnoise(p*7.0+3.7) + 0.0024*gnoise(p*18.0+1.3) + 0.0010*gnoise(p*46.0+8.0);
  vec2 q1 = mat2(0.80,-0.60,0.60,0.80)*p, q2 = mat2(-0.31,-0.95,0.95,-0.31)*p;
  h += 0.0012*(gnoise(vec2(q1.x*8.0, q1.y*26.0)) + gnoise(vec2(q2.x*8.0, q2.y*26.0)+11.0));
  return h * uPaperAmp; }
`;

// ------------------------------------------------------------------ materials
let BLANK;
function plyMaterial(o) {
  const m = new THREE.MeshPhysicalMaterial({ color: lin(o.color), roughness: o.rough, metalness: 0, sheen: o.sheen ?? 0.3, sheenRoughness: 0.8, sheenColor: lin(o.sheenColor || o.color), specularIntensity: o.spec ?? 0.5 });
  const a = o.art || null;
  const U = {
    uArt: { value: a?.tex || BLANK }, uArtRect: { value: new THREE.Vector4(...(a?.rect || [0, 0, 1, 1])) }, uArtOn: { value: a ? 1 : 0 },
    uArtFace: { value: a?.face ?? 1 }, uMirror: { value: a?.mirror ? 1 : 0 }, uLP: { value: a?.depth || 0 },
    uInkA: { value: lin(o.inkA || '#1A1033') }, uInkB: { value: lin(o.inkB || '#2563EB') }, uInkRough: { value: o.inkRough ?? 0.55 },
    uPaperAmp: { value: o.paperAmp ?? 1 }, uMottle: { value: o.mottle ?? 1 }, uSeed: { value: o.seed || 0 },
  };
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vLocal; varying vec3 vObjN; varying vec3 vTv; varying vec3 vBv; varying vec3 vNv;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvLocal = position; vObjN = normal; vTv = normalize(normalMatrix*vec3(1,0,0)); vBv = normalize(normalMatrix*vec3(0,1,0)); vNv = normalize(normalMatrix*vec3(0,0,1));');
    const lights = THREE.ShaderChunk.lights_fragment_begin
      .replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n\t\tdirectLight.color *= hfShadow( directLight.direction );')
      .replace('getSpotLightInfo( spotLight, geometryPosition, directLight );', 'getSpotLightInfo( spotLight, geometryPosition, directLight );\n\t\tdirectLight.color *= hfShadow( directLight.direction );');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
varying vec3 vLocal; varying vec3 vObjN; varying vec3 vTv; varying vec3 vBv; varying vec3 vNv;
uniform sampler2D uArt; uniform vec4 uArtRect; uniform float uArtOn; uniform float uArtFace; uniform float uMirror; uniform float uLP;
uniform vec3 uInkA; uniform vec3 uInkB; uniform float uInkRough; uniform float uPaperAmp; uniform float uMottle; uniform float uSeed;
${NOISE}${PAPER}
float gOn; float gFs; vec2 gD; vec3 gT; vec3 gB; vec3 gN; float gH0;
vec4 art(vec2 d){
  if (gOn < 0.5) return vec4(0.0);
  vec2 uv = (d - uArtRect.xy) / uArtRect.zw;
  if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) return vec4(0.0);
  return texture2D(uArt, uv); }
float Htot(vec2 d){ vec4 a = art(d); return -uLP*a.g + paperH(d + uSeed)*(1.0 - 0.5*a.g); }
float hfShadow(vec3 Lv){
  if (gOn < 0.5 || uLP <= 0.0) return 1.0;
  vec3 Lf = vec3(dot(Lv, gT), dot(Lv, gB), dot(Lv, gN)); if (Lf.z <= 0.0) return 1.0;
  float hl = length(Lf.xy); if (hl < 1e-4) return 1.0;
  vec2 dir = vec2(Lf.x, -Lf.y) / hl; float tanE = Lf.z / hl;
  float range = min(uLP / max(tanE, 0.05), 2.0); float occ = 0.0;
  for (int k = 1; k <= 16; k++){ float s = range*float(k)/16.0; float hs = -uLP*art(gD + dir*s).g; occ = max(occ, (hs - (gH0 + s*tanE)) / (0.010 + 0.10*s)); }
  return 1.0 - clamp(occ, 0.0, 1.0); }
`)
      .replace('#include <map_fragment>', `#include <map_fragment>
gFs = vObjN.z > 0.5 ? 1.0 : (vObjN.z < -0.5 ? -1.0 : 0.0);
vec2 dd = vec2(vLocal.x, 51.0 - vLocal.y);
gD = uMirror > 0.5 ? vec2(89.0 - dd.x, dd.y) : dd;
gOn = (uArtOn > 0.5 && abs(gFs - uArtFace) < 0.5) ? 1.0 : 0.0;
gT = uMirror > 0.5 ? -vTv : vTv; gB = vBv; gN = gFs * vNv;
vec4 A0 = art(gD); gH0 = -uLP*A0.g;
float n1 = gnoise(gD*36.0+uSeed) + 0.5*gnoise(gD*92.0+5.0);
float inkA = smoothstep(0.38, 0.62, A0.r + 0.10*n1), inkB = smoothstep(0.38, 0.62, A0.b + 0.10*n1);
float tooth = paperH(gD + uSeed) / max(uPaperAmp, 0.01);
float mott = 1.0 + uMottle*(0.020*gnoise(gD*0.5+uSeed) + 0.012*gnoise(gD*4.0+2.0) + 0.010*gnoise(gD*21.0));
vec3 inkCa = uInkA * (0.96 + 0.06*gnoise(gD*6.0) + 9.0*tooth);
vec3 inkCb = uInkB * (0.97 + 0.04*gnoise(gD*6.0+3.0) + 6.0*tooth);
diffuseColor.rgb *= mott;
diffuseColor.rgb = mix(diffuseColor.rgb, inkCa, inkA);
diffuseColor.rgb = mix(diffuseColor.rgb, inkCb, inkB);
float inkAmt = max(inkA, inkB);
`)
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor * (0.95 + 0.08*gnoise(gD*3.0)), uInkRough, inkAmt);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
if (abs(gFs) > 0.5) { vec2 ddx = dFdx(gD), ddy = dFdy(gD);
  normal = perturbN(-vViewPosition, normal, Htot(gD), Htot(gD + ddx), Htot(gD + ddy), faceDirection); }
`)
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.sheenColor *= (1.0 - 0.95*inkAmt);')
      .replace('#include <lights_fragment_begin>', lights);
  };
  m.customProgramCacheKey = () => 'ply-' + (o.key || 'x');
  return m;
}

// die-cut wall: compressed fibres, slightly lighter and rougher than the face, faint shear striations
function edgeMaterial(color, o = {}) {
  const m = new THREE.MeshPhysicalMaterial({ color: lin(color), roughness: o.rough ?? 0.95, metalness: 0, sheen: o.sheen ?? 0.55, sheenRoughness: 0.6, sheenColor: lin(o.sheenColor || color), specularIntensity: o.spec ?? 0.4 });
  m.onBeforeCompile = sh => {
    sh.uniforms.uLift = { value: o.lift ?? 1.06 };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLocal;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLocal = position;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vLocal; uniform float uLift;\n${NOISE}
float edgeH(vec3 p){ float s = p.x + p.y; return 0.0025*gnoise(vec2(s*5.0, p.z*28.0)) + 0.0016*gnoise(vec2(s*36.0, p.z*60.0)+3.0) + 0.0012*gnoise(vec2(s*1.5, p.z*9.0)+7.0); }`)
      .replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb *= uLift * (0.97 + 0.06*gnoise(vec2((vLocal.x+vLocal.y)*3.0, vLocal.z*18.0)));')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 dx = dFdx(vLocal), dy = dFdy(vLocal); normal = perturbN(-vViewPosition, normal, edgeH(vLocal), edgeH(vLocal+dx), edgeH(vLocal+dy), faceDirection); }`);
  };
  m.customProgramCacheKey = () => 'edge-' + color + (o.lift ?? 1.06) + (o.spec ?? 0.4);
  return m;
}

// table: Night Ink linen (plain weave, slubs, per-thread tone) or oiled dark walnut
function surfaceMaterial(cfg) {
  const kind = cfg.surface || 'linen';
  const P = kind === 'walnut' ? { color: cfg.surfaceColor || '#3b2a20', rough: 0.5, spec: 0.5 } : kind === 'stone' ? { color: cfg.surfaceColor || '#1b1820', rough: cfg.surfaceRough ?? 0.62, spec: 0.5 } : { color: cfg.surfaceColor || '#1f1830', rough: 0.88, spec: 0.35 };
  const m = new THREE.MeshPhysicalMaterial({ color: lin(P.color), roughness: P.rough, metalness: 0, specularIntensity: P.spec, sheen: kind === 'linen' ? 0.35 : 0, sheenRoughness: 0.55, sheenColor: lin(cfg.sheenColor || '#4a4560') });
  m.onBeforeCompile = sh => {
    sh.uniforms.uKind = { value: kind === 'walnut' ? 1 : kind === 'stone' ? 2 : 0 }; sh.uniforms.uPitch = { value: cfg.pitch || 0.7 };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; uniform float uKind; uniform float uPitch;\n${NOISE}
float gTone;
float linenH(vec2 p){
  vec2 q = p / uPitch;
  // uneven thread spacing + gentle wander, as in a real loom-state linen
  float sx = q.x + 0.30*gnoise(vec2(q.y*0.03, 3.1)) + 0.10*gnoise(vec2(q.y*0.17, 1.7)) + 0.35*gnoise(vec2(q.x*0.21, 0.5));
  float sy = q.y + 0.30*gnoise(vec2(q.x*0.03, 7.3)) + 0.10*gnoise(vec2(q.x*0.17, 5.9)) + 0.35*gnoise(vec2(q.y*0.19, 2.5));
  float ix = floor(sx), iy = floor(sy); float fx = fract(sx), fy = fract(sy);
  // slubs: thickness changes along each thread over a few mm
  float tw = 0.70 + 0.45*max(0.0, gnoise(vec2(ix*1.73, sy*0.09))) + 0.15*gnoise(vec2(ix*0.9, sy*0.5)) + 0.25*smoothstep(0.35, 0.6, gnoise(vec2(ix*3.1, sy*0.05)));
  float tf = 0.70 + 0.45*max(0.0, gnoise(vec2(sx*0.09, iy*1.91))) + 0.15*gnoise(vec2(sx*0.5, iy*0.9)) + 0.25*smoothstep(0.35, 0.6, gnoise(vec2(sx*0.05, iy*2.7)));
  float pw = sqrt(clamp(1.0 - abs(fx - 0.5)*2.0/max(tw, 0.3), 0.0, 1.0));
  float pf = sqrt(clamp(1.0 - abs(fy - 0.5)*2.0/max(tf, 0.3), 0.0, 1.0));
  float s = mod(ix + iy, 2.0) < 0.5 ? 1.0 : -1.0;
  float hw = pw * (0.6 + 0.4*s*cos(3.14159*(fy - 0.5))) * (0.8 + 0.3*tw);
  float hf = pf * (0.6 - 0.4*s*cos(3.14159*(fx - 0.5))) * (0.8 + 0.3*tf);
  float fuzz = 0.5 + 0.5*gnoise(p*28.0);
  // heathered yarn: per-thread tone and long streaks along the warp
  float tWarp = 0.86 + 0.22*hash12(vec2(ix, 1.0)) + 0.14*gnoise(vec2(ix*0.27, sy*0.04));
  float tWeft = 0.84 + 0.22*hash12(vec2(2.0, iy)) + 0.12*gnoise(vec2(sx*0.04, iy*0.25));
  gTone = (hw > hf ? tWarp : tWeft) * (0.84 + 0.18*max(hw, hf)) * (0.94 + 0.08*fuzz);
  return 0.055 * max(hw, hf) + 0.004*fuzz;
}
float walnutH(vec2 p){
  float w = p.x*0.9 + 9.0*gnoise(p*vec2(0.004, 0.02)) + 2.0*gnoise(p*vec2(0.02, 0.08));
  float ring = fract(p.y*0.22 + 1.8*gnoise(vec2(p.x*0.006, p.y*0.03)) + 0.4*gnoise(p*vec2(0.02, 0.1)));
  float pore = smoothstep(0.55, 0.75, gnoise(vec2(p.x*0.35, p.y*3.2))) * smoothstep(0.2, 0.6, gnoise(p*vec2(0.05, 0.4)+3.0));
  gTone = 0.78 + 0.30*smoothstep(0.0, 0.7, ring) - 0.18*smoothstep(0.85, 1.0, ring) + 0.08*gnoise(p*vec2(0.01, 0.3)) - 0.35*pore;
  return 0.006*gnoise(p*vec2(0.3, 3.0)) - 0.010*pore;
}
// honed basalt: fine dark grain, a few pale crystals, soft cloudy variation, faint hone marks
float stoneH(vec2 p){
  float g = gnoise(p*3.1) * 0.5 + gnoise(p*7.7+2.0) * 0.3 + gnoise(p*19.0+5.0) * 0.2;
  float cry = smoothstep(0.62, 0.80, hash12(floor(p*5.0)) * (0.6 + 0.6*gnoise(p*0.7)));
  float cloud = gnoise(p*0.022) * 0.6 + gnoise(p*0.07+9.0) * 0.4;
  gTone = 0.92 + 0.10*cloud + 0.05*g + 0.22*cry;
  return 0.0016*g + 0.0008*gnoise(vec2(p.x*0.4, p.y*9.0));
}
float surfH(vec2 p){ return uKind > 1.5 ? stoneH(p) : (uKind > 0.5 ? walnutH(p) : linenH(p)); }`)
      .replace('#include <map_fragment>', `#include <map_fragment>
{ vec2 p = vW.xz; float h = surfH(p); float lt = 1.0 + 0.06*gnoise(p*0.01) + 0.03*gnoise(p*0.05+4.0);
  diffuseColor.rgb *= gTone * lt; }`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec2 p = vW.xz; vec2 dx = dFdx(p), dy = dFdy(p); float h0 = surfH(p); normal = perturbN(-vViewPosition, normal, h0, surfH(p+dx), surfH(p+dy), faceDirection); }`);
  };
  m.customProgramCacheKey = () => 'surface-' + kind;
  return m;
}

// ------------------------------------------------------------------ art -> texture (R = ink A, G = impression height, B = ink B)
async function svgLayer(svg, rect, W, H, blurPx) {
  const [x0, y0, w, h] = rect;
  const doc = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="${x0} ${y0} ${w} ${h}"><rect x="${x0 - 5}" y="${y0 - 5}" width="${w + 10}" height="${h + 10}" fill="#000"/><g fill="#fff">${svg}</g></svg>`;
  const img = new Image(); img.src = URL.createObjectURL(new Blob([doc], { type: 'image/svg+xml' })); await img.decode();
  const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', { willReadFrequently: true });
  x.fillStyle = '#000'; x.fillRect(0, 0, W, H); if (blurPx) x.filter = `blur(${blurPx.toFixed(2)}px)`; x.drawImage(img, 0, 0, W, H);
  return x.getImageData(0, 0, W, H).data;
}
async function artTexture(a, renderer) {
  const [, , w, h] = a.rect; const W = Math.round(w * a.pxmm), H = Math.round(h * a.pxmm);
  const R = a.A ? await svgLayer(a.A, a.rect, W, H, 0.008 * a.pxmm) : null;
  const G1 = a.lp ? await svgLayer(a.lp, a.rect, W, H, 0.03 * a.pxmm) : null, G2 = a.lp ? await svgLayer(a.lp, a.rect, W, H, 0.12 * a.pxmm) : null;
  const Bc = a.B ? await svgLayer(a.B, a.rect, W, H, 0.008 * a.pxmm) : null;
  const out = new Uint8Array(W * H * 4);
  for (let i = 0; i < W * H; i++) {
    const k = i * 4; out[k] = R ? R[k] : 0; out[k + 1] = G1 ? Math.min(255, Math.round(0.78 * G1[k] + 0.26 * G2[k])) : 0; out[k + 2] = Bc ? Bc[k] : 0; out[k + 3] = 255;
  }
  const tex = new THREE.DataTexture(out, W, H, THREE.RGBAFormat); tex.flipY = false; tex.colorSpace = THREE.NoColorSpace;
  tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
  tex.anisotropy = renderer.capabilities.getMaxAnisotropy(); tex.needsUpdate = true;
  return tex;
}

// ------------------------------------------------------------------ geometry
function shapeFrom(pts, H) { const s = new THREE.Shape(); s.moveTo(pts[0][0], H - pts[0][1]); for (let i = 1; i < pts.length; i++) s.lineTo(pts[i][0], H - pts[i][1]); s.closePath(); return s; }
function pathFrom(pts, H) { const s = new THREE.Path(); s.moveTo(pts[0][0], H - pts[0][1]); for (let i = 1; i < pts.length; i++) s.lineTo(pts[i][0], H - pts[i][1]); s.closePath(); return s; }
function extrude(shape, depth, z0, bevel = 0) {
  const g = new THREE.ExtrudeGeometry(shape, bevel ? { depth: depth - 2 * bevel, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * 0.8, bevelOffset: -bevel * 0.8, bevelSegments: 2, curveSegments: 1 } : { depth, bevelEnabled: false, curveSegments: 1 });
  g.translate(0, 0, z0 + (bevel ? bevel : 0)); return g;
}
function cardGeometries(D) {
  const H = D.card.h, Pl = D.ply;
  const front = shapeFrom(D.plyOutline, H); front.holes.push(pathFrom([...D.slot].reverse(), H));
  return {
    back: extrude(shapeFrom(D.plyOutline, H), Pl.back, 0, 0.035),
    rails: extrude(shapeFrom(D.rails, H), Pl.rails, Pl.back),
    insert: extrude(shapeFrom(D.insert, H), Pl.insert, Pl.back + 0.01, 0.03),
    front: extrude(front, Pl.front, Pl.back + Pl.rails, 0.035),
  };
}

// ------------------------------------------------------------------ helpers
const vogel = (k, n) => { const r = Math.sqrt((k + 0.5) / n), t = k * 2.399963229728653; return [r * Math.cos(t), r * Math.sin(t)]; };
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const dirFrom = (azDeg, elDeg) => { const a = THREE.MathUtils.degToRad(azDeg), e = THREE.MathUtils.degToRad(elDeg); return new THREE.Vector3(Math.cos(e) * Math.cos(a), Math.sin(e), Math.cos(e) * Math.sin(a)); };
let CTEX = null;
function contactTex(D, pad) {
  if (CTEX) return CTEX; const k = 20, W = Math.round((D.card.w + 2 * pad) * k), H = Math.round((D.card.h + 2 * pad) * k);
  const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d');
  x.fillStyle = '#000'; x.fillRect(0, 0, W, H); x.filter = `blur(${(1.1 * k).toFixed(1)}px)`; x.fillStyle = '#fff';
  x.fillRect(pad * k + 0.2 * k, pad * k + 0.2 * k, D.card.w * k - 0.4 * k, D.card.h * k - 0.4 * k);
  const img = x.getImageData(0, 0, W, H); const d = img.data; for (let i = 0; i < d.length; i += 4) { d[i + 3] = d[i]; d[i] = d[i + 1] = d[i + 2] = 255; }
  x.putImageData(img, 0, 0); CTEX = new THREE.CanvasTexture(c); CTEX.colorSpace = THREE.NoColorSpace; return CTEX;
}

// ------------------------------------------------------------------ render one shot
export async function renderShot(cfg) {
  const t0 = performance.now(); const D = cfg.geom; const W = cfg.w, H = cfg.h;
  const canvas = document.createElement('canvas'); canvas.width = W; canvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, alpha: false });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = cfg.exposure ?? 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  CTEX = null; BLANK = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); BLANK.needsUpdate = true;

  const scene = new THREE.Scene();
  // environment for reflections / sheen: dark studio, big softbox top-left, a thin strip on the right
  const pm = new THREE.PMREMGenerator(renderer); const env = new THREE.Scene();
  env.add(new THREE.Mesh(new THREE.BoxGeometry(10, 6, 10), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.05, 0.045, 0.06), side: THREE.BackSide })));
  const sb = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3.2), new THREE.MeshBasicMaterial({ color: new THREE.Color(6, 5.9, 5.7), side: THREE.DoubleSide })); sb.position.set(-2.6, 2.6, -2.6); sb.lookAt(0, 0, 0); env.add(sb);
  const st = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 3.5), new THREE.MeshBasicMaterial({ color: new THREE.Color(3, 3.1, 3.4), side: THREE.DoubleSide })); st.position.set(4.5, 0.8, 0.5); st.lookAt(0, 0, 0); env.add(st);
  scene.environment = pm.fromScene(env, 0.04).texture; scene.environmentIntensity = cfg.envI ?? 0.35;
  if (cfg.envRot) scene.environmentRotation.set(0, THREE.MathUtils.degToRad(cfg.envRot), 0);
  scene.background = new THREE.Color(cfg.bg || '#0e0b16');

  const tbl = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), surfaceMaterial(cfg)); tbl.rotation.x = -Math.PI / 2; tbl.receiveShadow = true; scene.add(tbl);

  // card parts + materials
  const G = cardGeometries(D);
  const VIOLET = cfg.violet || '#2A0D6E', WARM = '#F4F1EB', INS = cfg.insertPaper || '#F2EFE8';
  const insArt = cfg.art?.insert, backArt = cfg.art?.back;
  const insTex = insArt ? await artTexture(insArt, renderer) : null, backTex = backArt ? await artTexture(backArt, renderer) : null;
  const mats = {
    front: [plyMaterial({ key: 'front', color: VIOLET, rough: cfg.violetRough ?? 0.78, sheen: cfg.violetSheen ?? 0.18, sheenColor: '#3d2585', spec: cfg.violetSpec ?? 0.5, mottle: cfg.violetMottle ?? 1.1, paperAmp: cfg.violetTooth ?? 1.7, seed: 3 }), edgeMaterial(VIOLET, { lift: cfg.edgeLift ?? 1.35, sheen: 0.3, sheenColor: '#4a2d9a', spec: 0.1, rough: 1.0 })],
    rails: [plyMaterial({ key: 'rails', color: VIOLET, rough: 0.9, seed: 9 }), edgeMaterial(VIOLET, { lift: 1.1, sheen: 0.25, sheenColor: '#3d2585', spec: 0.15 })],
    back: [plyMaterial({ key: 'back', color: WARM, rough: 0.9, sheen: 0.3, inkA: '#2A0D6E', inkRough: cfg.lpInkRough ?? 0.62, seed: 5, art: backTex ? { tex: backTex, rect: backArt.rect, face: -1, mirror: true, depth: cfg.lpDepth ?? 0.08 } : null }), edgeMaterial(WARM, { lift: 1.0 })],
    insert: [plyMaterial({ key: 'insert', color: INS, rough: 0.82, sheen: 0.25, spec: 0.3, inkA: cfg.nightInk || '#1A1033', inkB: cfg.knob || '#2563EB', inkRough: 0.72, paperAmp: 0.7, seed: 11, art: insTex ? { tex: insTex, rect: insArt.rect, face: 1 } : null }), edgeMaterial(INS, { lift: 0.98 })],
  };
  const T = D.ply.back + D.ply.rails + D.ply.front;
  for (const c of cfg.cards) {
    const inner = new THREE.Group();
    for (const k of ['back', 'rails', 'insert', 'front']) {
      const m = new THREE.Mesh(G[k], mats[k]); m.castShadow = m.receiveShadow = true;
      m.position.set(-D.card.w / 2 + (k === 'insert' ? D.insertX0 + (c.pull || 0) : 0), -D.card.h / 2, 0); inner.add(m);
    }
    const back = c.side === 'back';
    if (back) { inner.rotation.x = Math.PI / 2; inner.position.y = T; } else inner.rotation.x = -Math.PI / 2;
    const outer = new THREE.Group(); outer.add(inner);
    outer.position.set(c.x || 0, c.y || 0, c.z || 0);
    outer.rotation.set(THREE.MathUtils.degToRad(c.rx || 0), THREE.MathUtils.degToRad((c.ry || 0) + (back ? 180 : 0)), THREE.MathUtils.degToRad(c.rz || 0), 'YXZ');
    scene.add(outer);
    if ((c.y || 0) < 0.5 && !c.rx && !c.rz && cfg.contact !== 0) {
      const pad = 4; const dec = new THREE.Mesh(new THREE.PlaneGeometry(D.card.w + 2 * pad, D.card.h + 2 * pad), new THREE.MeshBasicMaterial({ map: contactTex(D, pad), color: 0x000000, transparent: true, opacity: cfg.contact ?? 0.55, depthWrite: false }));
      dec.rotation.x = -Math.PI / 2; dec.rotation.z = THREE.MathUtils.degToRad(c.ry || 0); dec.position.set(c.x || 0, 0.02, c.z || 0); dec.renderOrder = -1; scene.add(dec);
    }
  }

  // lights
  const target = new THREE.Vector3(...(cfg.lightTarget || cfg.camera.target));
  const KD = cfg.key.dist || 600;
  const key = new THREE.SpotLight(new THREE.Color(cfg.key.color || '#fff7ee'), cfg.key.i * KD * KD, 0, cfg.key.cone || 0.45, cfg.key.penumbra ?? 1, 2); key.castShadow = true;
  const fill = new THREE.DirectionalLight(new THREE.Color(cfg.fill?.color || '#e6e9f5'), cfg.fill?.i ?? 0.6); fill.castShadow = true;
  const kick = new THREE.DirectionalLight(new THREE.Color(cfg.kick?.color || '#f2f4ff'), cfg.kick?.i ?? 0); kick.castShadow = (cfg.kick?.i ?? 0) > 0;
  const LD = 500; const b = cfg.shadowBox || 120;
  for (const [L, res] of [[key, cfg.shadowRes || 4096], [fill, cfg.fillRes || 2048], [kick, cfg.kickRes || 2048]]) {
    L.shadow.mapSize.set(res, res);
    if (L.isSpotLight) { L.shadow.focus = Math.min(1, Math.atan(b * 1.2 / KD) / L.angle); Object.assign(L.shadow.camera, { near: Math.max(1, KD - 300), far: KD + 300 }); }
    else Object.assign(L.shadow.camera, { left: -b, right: b, top: b, bottom: -b, near: LD - 250, far: LD + 250 });
    L.shadow.bias = cfg.shadowBias ?? -0.00003; L.shadow.normalBias = cfg.normalBias ?? 0.008; L.target.position.copy(target); scene.add(L, L.target);
  }
  const keyDir = dirFrom(cfg.key.az, cfg.key.el);
  const keyU = new THREE.Vector3().crossVectors(keyDir, new THREE.Vector3(0, 1, 0)).normalize(), keyV = new THREE.Vector3().crossVectors(keyU, keyDir).normalize();
  const kickDir = dirFrom(cfg.kick?.az ?? 0, cfg.kick?.el ?? 12);

  // camera
  const cam = new THREE.PerspectiveCamera(cfg.camera.fov, W / H, cfg.camera.near || 5, 5000);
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
    const [vx, vy] = vogel((f * 37 + 11) % N, N); const sp = Math.tan(THREE.MathUtils.degToRad(cfg.key.spread ?? 6));
    const kd = keyDir.clone().addScaledVector(keyU, vx * sp * (cfg.key.aspect ?? 1.4)).addScaledVector(keyV, vy * sp).normalize();
    key.position.copy(target).addScaledVector(kd, KD);
    const u1 = rnd(), u2 = rnd(); const minS = Math.sin(THREE.MathUtils.degToRad(cfg.fill?.minEl ?? 20));
    const sinEl = Math.sqrt(minS * minS + (1 - minS * minS) * u1); const az = 2 * Math.PI * u2;
    fill.position.copy(target).addScaledVector(new THREE.Vector3(Math.cos(az) * Math.sqrt(1 - sinEl * sinEl), sinEl, Math.sin(az) * Math.sqrt(1 - sinEl * sinEl)), LD);
    const [kx, ky] = vogel((f * 53 + 3) % N, N); const ks = Math.tan(THREE.MathUtils.degToRad(cfg.kick?.spread ?? 2));
    kick.position.copy(target).addScaledVector(kickDir.clone().add(new THREE.Vector3(0, ky * ks, kx * ks * 3)).normalize(), LD);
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
  const out = new ImageData(W, H); const d = out.data; const vg = cfg.vignette ?? 0.22; const gr = cfg.grain ?? 1.4;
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
