// Stage Crop — photoreal card renderer (three.js, headless WebGL via SwiftShader).
// World units are millimetres; the table top is y = 0. A card's local frame: x = design x - 44.5, z = design y - 25.5.
// The front artwork is NOT a texture: the shader evaluates the exact signed distance to the master centre-lines
// (lines + arcs from logo-geom.js, passed in from design.mjs), so strokes, varnish insets and the 40 µm varnish shoulder
// stay vector-sharp at any distance. Progressive accumulation gives soft light, depth of field and anti-aliasing.
import * as THREE from 'three';

const TW = 89, TH = 51;
const canvas = document.createElement('canvas'); document.body.appendChild(canvas);
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, alpha: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;

// ------------------------------------------------------------------ small utils
function mulberry(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function halton(i, b) { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }
const lin = hex => new THREE.Color(hex);

/** tileable multi-octave value noise in [0,1] */
function noiseField(N, octaves, seed, base = 8, gain = 0.5) {
  const out = new Float32Array(N * N); const R = mulberry(seed); let amp = 1, tot = 0;
  for (let o = 0; o < octaves; o++) {
    const g = base << o; const lat = new Float32Array(g * g); for (let i = 0; i < lat.length; i++) lat[i] = R();
    const sc = g / N;
    for (let y = 0; y < N; y++) {
      const fy = y * sc, y0 = Math.floor(fy), ty = fy - y0, sy = ty * ty * (3 - 2 * ty), r0 = (y0 % g) * g, r1 = ((y0 + 1) % g) * g;
      for (let x = 0; x < N; x++) {
        const fx = x * sc, x0 = Math.floor(fx), tx = fx - x0, sx = tx * tx * (3 - 2 * tx), c0 = x0 % g, c1 = (x0 + 1) % g;
        const a = lat[r0 + c0] + (lat[r0 + c1] - lat[r0 + c0]) * sx, b = lat[r1 + c0] + (lat[r1 + c1] - lat[r1 + c0]) * sx;
        out[y * N + x] += (a + (b - a) * sy) * amp;
      }
    }
    tot += amp; amp *= gain;
  }
  for (let i = 0; i < out.length; i++) out[i] /= tot; return out;
}
function texFrom(N, fill, { srgb = false, repeat = 1 } = {}) {
  const data = new Uint8Array(N * N * 4); fill(data);
  const t = new THREE.DataTexture(data, N, N, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat, repeat);
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t;
}
function normalFromHeight(h, N, k) {
  return d => { for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const i = y * N + x, hx = h[y * N + (x + 1) % N] - h[y * N + (x - 1 + N) % N], hy = h[((y + 1) % N) * N + x] - h[((y - 1 + N) % N) * N + x];
    let nx = -hx * k, ny = hy * k, nz = 1; const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l;
    d[i * 4] = (nx * 0.5 + 0.5) * 255; d[i * 4 + 1] = (ny * 0.5 + 0.5) * 255; d[i * 4 + 2] = (nz * 0.5 + 0.5) * 255; d[i * 4 + 3] = 255; } };
}

// ------------------------------------------------------------------ surfaces
const cache = {};
function basalt(tone = '#2a2a2d', repeatMM = 180) {
  const key = 'basalt' + tone + repeatMM; if (cache[key]) return cache[key];
  const N = 1024, R = mulberry(11);
  const big = noiseField(N, 3, 3, 4, 0.55), mid = noiseField(N, 4, 5, 32, 0.6), fine = noiseField(N, 2, 7, 256, 0.6);
  const spk = new Float32Array(N * N);                       // sparse plagioclase / pore speckle
  for (let i = 0; i < N * N * 0.006; i++) { const x = (R() * N) | 0, y = (R() * N) | 0, s = R() < 0.7 ? 1 : -1, r = R() < 0.85 ? 0 : 1;
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) spk[((y + dy + N) % N) * N + (x + dx + N) % N] = s * (0.4 + R() * 0.6); }
  const c = new THREE.Color(tone); const [br, bg, bb] = [c.r, c.g, c.b].map(v => Math.pow(v, 1 / 2.2) * 255);   // back to sRGB-ish bytes
  const map = texFrom(N, d => { for (let i = 0; i < N * N; i++) {
    const v = (big[i] - 0.5) * 6 + (mid[i] - 0.5) * 7 + (fine[i] - 0.5) * 7 + spk[i] * 2.2;
    d[i * 4] = br + v; d[i * 4 + 1] = bg + v; d[i * 4 + 2] = bb + v * 1.05; d[i * 4 + 3] = 255; } }, { srgb: true });
  const rough = texFrom(N, d => { for (let i = 0; i < N * N; i++) { const r = 0.52 + (mid[i] - 0.5) * 0.1 + (big[i] - 0.5) * 0.08 + Math.max(0, -spk[i]) * 0.3 - Math.max(0, spk[i]) * 0.2; d[i * 4] = 255; d[i * 4 + 1] = Math.min(255, r * 255); d[i * 4 + 2] = 0; d[i * 4 + 3] = 255; } });
  const h = new Float32Array(N * N); for (let i = 0; i < N * N; i++) h[i] = fine[i] * 0.6 + mid[i] * 0.4 - Math.max(0, -spk[i]) * 0.5;
  const nrm = texFrom(N, normalFromHeight(h, N, 2.2));
  return (cache[key] = { map, rough, nrm, repeatMM });
}
function surfaceMesh(cfg) {
  const S = cfg.surface || {}; const B = basalt(S.tone, S.repeatMM || 180); const size = 4000, rep = size / B.repeatMM;
  for (const t of [B.map, B.rough, B.nrm]) t.repeat.set(rep, rep);
  const m = new THREE.MeshPhysicalMaterial({ map: B.map, roughnessMap: B.rough, normalMap: B.nrm, normalScale: new THREE.Vector2(S.bump ?? 0.12, S.bump ?? 0.12), roughness: S.rough ?? 1.0, metalness: 0, envMapIntensity: S.env ?? 1, specularIntensity: 0.6 });
  const g = new THREE.PlaneGeometry(size, size); g.rotateX(-Math.PI / 2);
  const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; return mesh;
}

// paper tooth for the uncoated back, fibre texture for the cut edge
function paperTooth() {
  if (cache.tooth) return cache.tooth; const N = 512; const f = noiseField(N, 3, 21, 64, 0.55), g = noiseField(N, 2, 23, 16, 0.5);
  const h = new Float32Array(N * N); for (let i = 0; i < N * N; i++) h[i] = f[i] * 0.8 + g[i] * 0.2;
  return (cache.tooth = { nrm: texFrom(N, normalFromHeight(h, N, 1.6)), h });
}
function edgeTexture(T) {
  if (cache.edge) return cache.edge; const W = 1024, Hh = 128, R = mulberry(4);
  const cv = document.createElement('canvas'); cv.width = W; cv.height = Hh; const g = cv.getContext('2d');
  // v = 1 at the top of the card. Layers (top->bottom): ink+lam skin, coated board core, glue line, uncoated back ply.
  const band = (y0, y1, col) => { g.fillStyle = col; g.fillRect(0, y0 * Hh, W, (y1 - y0) * Hh + 1); };
  band(0, 0.035, '#241a36'); band(0.035, 0.07, '#cfcbc4'); band(0.07, 0.5, '#e4e1db'); band(0.5, 0.525, '#bdb8af'); band(0.525, 1, '#e9e3d8');
  const id = g.getImageData(0, 0, W, Hh); const d = id.data;
  for (let y = 0; y < Hh; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; const n = (R() - 0.5) * 22 + Math.sin(x * 0.9 + y * 0.2) * 3; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
  g.putImageData(id, 0, 0); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8;
  return (cache.edge = t);
}

// ------------------------------------------------------------------ the card front: SDF of the master geometry
const SDF = /* glsl */`
varying vec2 vCard;
uniform vec4 uL[10]; uniform int uNL;
uniform vec4 uA[6]; uniform vec2 uAM[6]; uniform vec4 uAE[6]; uniform int uNA;
uniform vec3 uD[3]; uniform int uND;
uniform float uHW, uInsetA, uHA, uShoulder, uCCR, uSheenKill, uBaseEnv, uMicro;
uniform vec3 cNight, cWarm, cBlue;
uniform mat3 uRot;
float sdStrokes(vec2 p){
  float d = 1e5;
  for (int i = 0; i < 10; i++) { if (i >= uNL) break; vec4 l = uL[i]; vec2 pa = p - l.xy, ba = l.zw - l.xy; float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0); d = min(d, length(pa - ba * h)); }
  for (int i = 0; i < 6; i++) { if (i >= uNA) break; vec4 a = uA[i]; vec2 q = p - a.xy; float L = max(length(q), 1e-6);
    float t = dot(q / L, uAM[i]) >= a.w ? abs(L - a.z) : min(length(p - uAE[i].xy), length(p - uAE[i].zw)); d = min(d, t); }
  return d - uHW;
}
float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
float sdDots(vec2 p){ float d = 1e5; for (int i = 0; i < 3; i++) { if (i >= uND) break; d = min(d, length(p - uD[i].xy) - uD[i].z); } return d; }
`;
function frontMaterial(seg, look) {
  const m = new THREE.MeshPhysicalMaterial({
    color: 0xffffff, roughness: look.softRough ?? 0.72, metalness: 0, clearcoat: 1, clearcoatRoughness: look.ccRough ?? 0.07,
    sheen: look.sheen ?? 0.35, sheenRoughness: 0.55, sheenColor: new THREE.Color(0.42, 0.40, 0.46), specularIntensity: look.softSpec ?? 0.35, envMapIntensity: 1,
  });
  const L = seg.lines.map(l => new THREE.Vector4(...l)); while (L.length < 10) L.push(new THREE.Vector4());
  const A = seg.arcs.map(a => new THREE.Vector4(a.c[0], a.c[1], a.r, Math.cos(a.half) - 1e-4)); const AM = seg.arcs.map(a => new THREE.Vector2(...a.mid)); const AE = seg.arcs.map(a => new THREE.Vector4(...a.ends));
  while (A.length < 6) { A.push(new THREE.Vector4()); AM.push(new THREE.Vector2()); AE.push(new THREE.Vector4()); }
  const D = seg.dots.map(d => new THREE.Vector3(d[0], d[1], d[2])); while (D.length < 3) D.push(new THREE.Vector3());
  const U = {
    uL: { value: L }, uNL: { value: seg.lines.length }, uA: { value: A }, uAM: { value: AM }, uAE: { value: AE }, uNA: { value: seg.arcs.length },
    uD: { value: D }, uND: { value: seg.dots.length }, uHW: { value: seg.halfW }, uInsetA: { value: look.insetA ?? 0.15 }, uHA: { value: (look.jvA ?? 0.04) * (look.reliefBoost ?? 1) },
    uShoulder: { value: look.shoulder ?? 0.11 }, uCCR: { value: look.ccRough ?? 0.07 }, uSheenKill: { value: 1 }, uBaseEnv: { value: look.baseEnv ?? 0.35 }, uMicro: { value: look.micro ?? 0.25 },
    cNight: { value: lin(look.night || '#1A1033') }, cWarm: { value: lin(look.warm || '#F4F1EB') }, cBlue: { value: lin(look.blue || '#2563EB') },
    uRot: { value: new THREE.Matrix3() },
  };
  m.userData.U = U;
  m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, U);
    sh.vertexShader = 'varying vec2 vCard;\n' + sh.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\nvCard = uv;');
    sh.fragmentShader = SDF + sh.fragmentShader
      .replace('#include <map_fragment>', `
        vec2 P = vec2(vCard.x * 89.0, (1.0 - vCard.y) * 51.0);
        float dS = sdStrokes(P), dD = sdDots(P);
        float aaS = max(fwidth(dS) * 0.7, 1e-4), aaD = max(fwidth(dD) * 0.7, 1e-4);
        float mS = 1.0 - smoothstep(-aaS, aaS, dS), mD = 1.0 - smoothstep(-aaD, aaD, dD);
        diffuseColor.rgb = mix(mix(cNight, cWarm, mS), cBlue, mD);
        // JV-A: clear gloss on the strokes, inset, with a rounded shoulder of height uHA
        float dV = dS + uInsetA;
        float aaV = max(fwidth(dV) * 0.7, 1e-4);
        float mV = 1.0 - smoothstep(-aaV, aaV, dV);
        float e = 0.012;
        vec2 gV = vec2(sdStrokes(P + vec2(e, 0.0)) - sdStrokes(P - vec2(e, 0.0)), sdStrokes(P + vec2(0.0, e)) - sdStrokes(P - vec2(0.0, e))) / (2.0 * e);
        float t = clamp(-dV / uShoulder, 0.0, 1.0);
        float slope = uHA * 6.0 * t * (1.0 - t) / uShoulder;     // dh/d(-dV)
        vec2 gH = -slope * gV;                                        // height gradient in design mm (x right, y down)
        // soft-touch film micro-texture (fades out once a pixel is larger than the grain)
        float fp = length(fwidth(P));
        float tex = (1.0 - mV) * (1.0 - smoothstep(0.012, 0.045, fp)) * uMicro;
        vec2 Q = P * 38.0; float n0 = vn(Q);
        gH += tex * vec2(vn(Q + vec2(0.35, 0.0)) - n0, vn(Q + vec2(0.0, 0.35)) - n0);
        vec3 nLocal = normalize(vec3(-gH.x, 1.0, -gH.y));
      `)
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n normal = normalize(mat3(viewMatrix) * (uRot * nLocal));')
      .replace('#include <clearcoat_normal_fragment_maps>', '#include <clearcoat_normal_fragment_maps>\n clearcoatNormal = normal;')
      .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.indirectDiffuse *= uBaseEnv; reflectedLight.indirectSpecular *= uBaseEnv;')
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
        material.clearcoat = mV;
        #ifdef USE_SHEEN
          material.sheenColor *= (1.0 - mV);
        #endif
      `);
  };
  return m;
}

// ------------------------------------------------------------------ card assembly
function domeGeometry(R, Hd, prof = {}) {
  // JETvarnish 3D dome over the printed dot: surface tension pulls the varnish into a shallow lens. The profile is a
  // super-ellipse h(u) = H (1 - u^p)^q: a gently crowned top (so a reflected light reads as a narrow line, not a sheet)
  // and a soft, rounded wetting edge (no hard rim).
  const p = prof.p ?? 2.2, q = prof.q ?? 0.6, n = 120, pts = [];
  for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - Math.pow(1 - t, 1.8);        // dense samples near the edge
    const r = R * (1 - u); pts.push(new THREE.Vector2(r, Hd * Math.pow(Math.max(0, 1 - Math.pow(r / R, p)), q))); }
  const g = new THREE.LatheGeometry(pts, 180);   // rim (r = R) -> axis
  g.computeVertexNormals(); return g;
}
const backTexCache = {};
function makeCard(c, cfg) {
  const T = cfg.thickness || 1.0; const grp = new THREE.Group(); const look = cfg.look || {};
  const top = new THREE.PlaneGeometry(TW, TH); top.rotateX(-Math.PI / 2);
  const bot = new THREE.PlaneGeometry(TW, TH); bot.rotateX(Math.PI / 2);
  const front = frontMaterial(c.seg, look);
  let backMat;
  if (cfg.backTex) {
    if (!backTexCache.t) { const tl = new THREE.TextureLoader(); backTexCache.t = tl.load(cfg.backTex); backTexCache.t.colorSpace = THREE.SRGBColorSpace; backTexCache.t.anisotropy = 8; }
    const tooth = paperTooth(); tooth.nrm.repeat.set(TW / 14, TH / 14);
    backMat = new THREE.MeshPhysicalMaterial({ map: backTexCache.t, roughness: 0.93, normalMap: tooth.nrm, normalScale: new THREE.Vector2(0.22, 0.22), specularIntensity: 0.25, sheen: 0.15, sheenRoughness: 0.9, sheenColor: new THREE.Color(0.5, 0.48, 0.45) });
  } else backMat = new THREE.MeshPhysicalMaterial({ color: '#EFEBE3', roughness: 0.93 });
  const mt = new THREE.Mesh(top, front); mt.position.y = T; mt.receiveShadow = true;
  const mb = new THREE.Mesh(bot, backMat); mb.position.y = 0.0; mb.receiveShadow = true;
  // edges: a box with only its four side faces visible
  const edgeMat = new THREE.MeshPhysicalMaterial({ map: edgeTexture(T), roughness: 0.9, specularIntensity: 0.3 });
  const hidden = new THREE.MeshBasicMaterial({ visible: false });
  const box = new THREE.BoxGeometry(TW, T, TH); const me = new THREE.Mesh(box, [edgeMat, edgeMat, hidden, hidden, edgeMat, edgeMat]); me.position.y = T / 2; me.receiveShadow = true;
  // shadow caster (slightly lower than the faces so the faces don't self-shadow)
  // (inset 0.4 mm so the lit cut edges are not self-shadowed by the caster's own side faces)
  const caster = new THREE.Mesh(new THREE.BoxGeometry(TW - 0.8, T - 0.06, TH - 0.8), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }));
  caster.position.y = (T - 0.06) / 2; caster.castShadow = true;
  grp.add(mt, mb, me, caster);
  // JV-B domes on the dots that fall on the card
  const domeR = (cfg.dotR || 5.1) - (look.insetB ?? 0.2), domeH = (look.jvB ?? 0.18) * (look.reliefBoost ?? 1);
  for (const d of c.seg.dots) {
    if (d[0] + d[2] < 0 || d[0] - d[2] > TW || d[1] + d[2] < 0 || d[1] - d[2] > TH) continue;
    const dm = new THREE.Mesh(domeGeometry(domeR, domeH, look.domeProfile), new THREE.MeshPhysicalMaterial({ color: look.blue || '#2563EB', roughness: 0.42, clearcoat: 1, clearcoatRoughness: look.domeRough ?? 0.035, specularIntensity: 0.4, side: THREE.DoubleSide, sheen: 0 }));
    dm.position.set(d[0] - TW / 2, T + 0.0005, d[1] - TH / 2); dm.castShadow = true; dm.receiveShadow = false; grp.add(dm);
  }
  if (c.side === 'back') { grp.rotation.x = Math.PI; grp.position.y = T; }    // flip about the long axis: back face up
  const outer = new THREE.Group(); outer.add(grp);
  outer.position.set(c.x || 0, c.y || 0, c.z || 0); outer.rotation.y = (c.ry || 0) * Math.PI / 180;
  if (c.rx) outer.rotation.x = c.rx * Math.PI / 180; if (c.rz) outer.rotation.z = c.rz * Math.PI / 180;
  outer.userData.front = front; outer.userData.inner = grp;
  return outer;
}

// ------------------------------------------------------------------ environment (what the gloss reflects)
function envFrom(cfg) {
  const es = new THREE.Scene();
  const amb = cfg.env?.ambient ?? 0.004;
  es.add(new THREE.Mesh(new THREE.SphereGeometry(100, 32, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(amb, amb, amb * 1.05), side: THREE.BackSide })));
  for (const p of cfg.env?.panels || []) {
    const az = p.az * Math.PI / 180, el = p.el * Math.PI / 180, d = 60;
    // soft panels (a scrim / softbox) fall off towards their edges like a real diffuser; plain panels are flat
    const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color(...(p.color || [1, 0.96, 0.9])).multiplyScalar(p.i), side: THREE.DoubleSide });
    if (p.soft) { const N = 128, cv = document.createElement('canvas'); cv.width = cv.height = N; const g = cv.getContext('2d'); const id = g.createImageData(N, N);
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = Math.abs(x / (N - 1) - 0.5) * 2, v = Math.abs(y / (N - 1) - 0.5) * 2;
        const k = Math.pow(Math.max(0, 1 - Math.pow(u, p.soft[0] || 6)), 1.5) * Math.pow(Math.max(0, 1 - Math.pow(v, p.soft[1] || 6)), 1.5) * (1 - (p.soft[2] || 0) * (y / (N - 1)));
        const b = Math.round(Math.pow(k, 1 / 2.2) * 255); const i = (y * N + x) * 4; id.data[i] = id.data[i + 1] = id.data[i + 2] = b; id.data[i + 3] = 255; }
      g.putImageData(id, 0, 0); mat.map = new THREE.CanvasTexture(cv); mat.map.colorSpace = THREE.SRGBColorSpace; }
    const m = new THREE.Mesh(new THREE.PlaneGeometry(p.w, p.h), mat);
    m.position.set(Math.sin(az) * Math.cos(el) * d, Math.sin(el) * d, Math.cos(az) * Math.cos(el) * d); m.lookAt(0, 0, 0); if (p.roll) m.rotateZ(p.roll * Math.PI / 180); es.add(m);
  }
  const pm = new THREE.PMREMGenerator(renderer); const rt = pm.fromScene(es, 0, 0.1, 300); pm.dispose(); return rt.texture;
}
/** azimuth: 0 = toward the camera side (+z), 90 = +x (right), 180 = far side, 270 = left. elevation in degrees. */
const dirAE = (az, el) => { const a = az * Math.PI / 180, e = el * Math.PI / 180; return new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)); };

// ------------------------------------------------------------------ post: accumulate, bloom, tone map, grain
const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const quadGeo = new THREE.PlaneGeometry(2, 2);
const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
function pass(fs, uniforms) { const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms, depthTest: false, depthWrite: false }); const mesh = new THREE.Mesh(quadGeo, m); const sc = new THREE.Scene(); sc.add(mesh); return { m, sc, run(target) { renderer.setRenderTarget(target); renderer.render(sc, quadCam); } }; }
const ACC = pass('uniform sampler2D a, b; varying vec2 vUv; void main(){ gl_FragColor = texture2D(a, vUv) + texture2D(b, vUv); }', { a: { value: null }, b: { value: null } });
const BRIGHT = pass('uniform sampler2D t; uniform float k, thr; varying vec2 vUv; void main(){ vec3 c = texture2D(t, vUv).rgb * k; float l = max(max(c.r,c.g),c.b); gl_FragColor = vec4(c * smoothstep(thr, thr * 3.0, l), 1.0); }', { t: { value: null }, k: { value: 1 }, thr: { value: 1 } });
const BLUR = pass(`uniform sampler2D t; uniform vec2 dir; varying vec2 vUv;
  void main(){ vec3 s = vec3(0.0); float w = 0.0; for (int i = -12; i <= 12; i++) { float g = exp(-float(i*i) / 18.0); s += texture2D(t, vUv + dir * float(i)).rgb * g; w += g; } gl_FragColor = vec4(s / w, 1.0); }`, { t: { value: null }, dir: { value: new THREE.Vector2() } });
const FINAL = pass(`uniform sampler2D t, b1, b2; uniform float k, bloom, vig, grain, seed, wb; uniform vec2 res; varying vec2 vUv;
  vec3 aces(vec3 x){ const float a=2.51, b=0.03, c=2.43, d=0.59, e=0.14; return clamp((x*(a*x+b))/(x*(c*x+d)+e), 0.0, 1.0); }
  float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + seed) * 43758.5453); }
  vec3 srgb(vec3 c){ return mix(c * 12.92, 1.055 * pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
  void main(){
    vec3 c = texture2D(t, vUv).rgb * k + (texture2D(b1, vUv).rgb + texture2D(b2, vUv).rgb) * bloom;
    vec2 q = vUv - 0.5; q.x *= res.x / res.y; c *= mix(1.0, smoothstep(1.25, 0.2, length(q)), vig);
    c *= vec3(1.0 + wb * 0.02, 1.0, 1.0 - wb * 0.03);
    c = srgb(aces(c * 0.9));
    c += (h(vUv * res) - 0.5) * grain / 255.0 * 2.0;
    gl_FragColor = vec4(c, 1.0);
  }`, { t: { value: null }, b1: { value: null }, b2: { value: null }, k: { value: 1 }, bloom: { value: 0.0 }, vig: { value: 0.3 }, grain: { value: 1.5 }, seed: { value: 1.3 }, res: { value: new THREE.Vector2() }, wb: { value: 0 } });

// ------------------------------------------------------------------ main entry
window.renderShot = async function (cfg) {
  const { w, h } = cfg; renderer.setSize(w, h, false);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(0, 0, 0);
  const envTex = envFrom(cfg);
  scene.add(surfaceMesh(cfg));
  const cards = cfg.cards.map(c => { const o = makeCard(c, cfg); scene.add(o); return o; });
  // contact occlusion: soft dark halo hugging each card
  const occTex = (() => { const N = 256, cv = document.createElement('canvas'); cv.width = cv.height = N; const g = cv.getContext('2d'); const id = g.createImageData(N, N);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = Math.abs(x / (N - 1) - 0.5) * 2, v = Math.abs(y / (N - 1) - 0.5) * 2; const k = 0.82;
      const dx = Math.max(0, u - k) / (1 - k), dy = Math.max(0, v - k) / (1 - k); const a = Math.pow(Math.max(0, 1 - Math.hypot(dx, dy)), 2.2); id.data[(y * N + x) * 4 + 3] = a * 255; }
    g.putImageData(id, 0, 0); const t = new THREE.CanvasTexture(cv); return t; })();
  for (const c of cfg.cards) {
    const pad = cfg.occPad ?? 4.5; const m = new THREE.Mesh(new THREE.PlaneGeometry(TW + pad * 2 / 0.18 * 0.18 * 2.2, TH + pad * 2.2), new THREE.MeshBasicMaterial({ color: 0x000000, alphaMap: occTex, transparent: true, opacity: cfg.occ ?? 0.55, depthWrite: false }));
    m.geometry = new THREE.PlaneGeometry(TW + pad * 2.2, TH + pad * 2.2); m.rotation.x = -Math.PI / 2; m.position.set(c.x || 0, 0.02, c.z || 0); m.rotation.z = (c.ry || 0) * Math.PI / 180; scene.add(m);
  }
  // keyed spot ("one hard narrow theatrical spot"), plus an optional soft kicker
  const K = cfg.key; const kd = dirAE(K.az, K.el); const kTarget = new THREE.Vector3(...(K.target || [0, 0, 0]));
  const spot = new THREE.SpotLight(new THREE.Color(...(K.color || [1, 0.95, 0.88])), K.i, 0, K.cone, K.penumbra ?? 0.5, 0);
  const kPos = kTarget.clone().addScaledVector(kd, K.dist || 900); spot.position.copy(kPos); spot.target.position.copy(kTarget); scene.add(spot, spot.target);
  spot.castShadow = true; spot.shadow.mapSize.set(cfg.shadowRes || 4096, cfg.shadowRes || 4096); spot.shadow.bias = -0.00002; spot.shadow.normalBias = cfg.normalBias ?? 0.01; spot.shadow.radius = 2;
  spot.shadow.camera.near = (K.dist || 900) - 400; spot.shadow.camera.far = (K.dist || 900) + 400; spot.shadow.focus = 1;
  if (cfg.fill) { const fl = cfg.fill; const d = new THREE.DirectionalLight(new THREE.Color(...(fl.color || [0.85, 0.88, 1])), fl.i); d.position.copy(dirAE(fl.az, fl.el).multiplyScalar(500)); scene.add(d); }
  if (cfg.kick) { const kk = cfg.kick; const kl = new THREE.DirectionalLight(new THREE.Color(...(kk.color || [0.8, 0.85, 1])), kk.i); kl.position.copy(dirAE(kk.az, kk.el).multiplyScalar(500)); scene.add(kl); }
  // per-material environment (scene.environment would override envMapIntensity)
  scene.traverse(o => { if (!o.material) return; for (const m of [].concat(o.material)) if (m.isMeshStandardMaterial) { m.envMap = envTex; m.needsUpdate = true; } });
  // per-card rotation uniforms
  scene.updateMatrixWorld(true);
  for (const o of cards) { const m3 = new THREE.Matrix3().setFromMatrix4(o.userData.inner.matrixWorld); o.userData.front.userData.U.uRot.value.copy(m3); }

  // camera
  const C = cfg.camera; const cam = new THREE.PerspectiveCamera(C.fov, w / h, C.near || 5, C.far || 6000);
  if (C.up) cam.up.set(...C.up);
  const basePos = new THREE.Vector3(...C.pos), target = new THREE.Vector3(...C.target), focus = new THREE.Vector3(...(C.focus || C.target));
  cam.position.copy(basePos); cam.lookAt(target); cam.updateMatrixWorld();
  const right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), upv = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1);
  // keep the original framing while jittering for DOF: shift the lens on the aperture disc and re-aim at the same target
  // point projected onto the focus plane (thin-lens approximation)
  const fwd = target.clone().sub(basePos).normalize(); const fd = focus.clone().sub(basePos).dot(fwd); const aimAt = basePos.clone().addScaledVector(fwd, fd);

  const opts = { type: THREE.HalfFloatType, depthBuffer: true, samples: 0 };
  const rtS = new THREE.WebGLRenderTarget(w, h, opts);
  const accA = new THREE.WebGLRenderTarget(w, h, { type: THREE.FloatType, depthBuffer: false }), accB = accA.clone();
  renderer.setRenderTarget(accA); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.setRenderTarget(accB); renderer.clear();
  let src = accA, dst = accB; const N = cfg.frames || 32; const kRight = new THREE.Vector3(), kUp = new THREE.Vector3();
  kRight.crossVectors(kd, new THREE.Vector3(0, 1, 0)).normalize(); kUp.crossVectors(kRight, kd).normalize();
  for (let f = 0; f < N; f++) {
    const jx = halton(f + 1, 2) - 0.5, jy = halton(f + 1, 3) - 0.5;
    const r = Math.sqrt(halton(f + 1, 5)), th = 2 * Math.PI * halton(f + 1, 7);
    const ap = C.aperture || 0; const p = basePos.clone().addScaledVector(right, Math.cos(th) * r * ap).addScaledVector(upv, Math.sin(th) * r * ap);
    cam.position.copy(p); cam.lookAt(ap ? aimAt : target); cam.setViewOffset(w, h, jx, jy, w, h); cam.updateMatrixWorld();
    const lr = Math.sqrt(halton(f + 1, 11)), lt = 2 * Math.PI * halton(f + 1, 13), sp = K.spread || 0;
    spot.position.copy(kPos).addScaledVector(kRight, Math.cos(lt) * lr * sp).addScaledVector(kUp, Math.sin(lt) * lr * sp);
    renderer.setRenderTarget(rtS); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(scene, cam);
    ACC.m.uniforms.a.value = src.texture; ACC.m.uniforms.b.value = rtS.texture; ACC.run(dst); [src, dst] = [dst, src];
    if (f === 0 || (f + 1) % 8 === 0) console.log(`frame ${f + 1}/${N}`);
    await new Promise(r => setTimeout(r, 0));
  }
  // bloom chain at 1/4 and 1/8
  const k = (cfg.exposure ?? 1) / N;
  const q1 = new THREE.WebGLRenderTarget(w >> 2, h >> 2, { type: THREE.HalfFloatType }), q1b = q1.clone();
  const q2 = new THREE.WebGLRenderTarget(w >> 3, h >> 3, { type: THREE.HalfFloatType }), q2b = q2.clone();
  BRIGHT.m.uniforms.t.value = src.texture; BRIGHT.m.uniforms.k.value = k; BRIGHT.m.uniforms.thr.value = cfg.bloomThr ?? 0.9; BRIGHT.run(q1);
  const blur = (a, b, W, H) => { BLUR.m.uniforms.t.value = a.texture; BLUR.m.uniforms.dir.value.set(1 / W, 0); BLUR.run(b); BLUR.m.uniforms.t.value = b.texture; BLUR.m.uniforms.dir.value.set(0, 1 / H); BLUR.run(a); };
  blur(q1, q1b, w >> 2, h >> 2); BLUR.m.uniforms.t.value = q1.texture; BLUR.m.uniforms.dir.value.set(0, 0); BLUR.run(q2); blur(q2, q2b, w >> 3, h >> 3); blur(q2, q2b, w >> 3, h >> 3);
  Object.assign(FINAL.m.uniforms, {}); const U = FINAL.m.uniforms;
  U.t.value = src.texture; U.b1.value = q1.texture; U.b2.value = q2.texture; U.k.value = k; U.bloom.value = cfg.bloom ?? 0.06; U.vig.value = cfg.vignette ?? 0.3; U.grain.value = cfg.grain ?? 1.4; U.res.value.set(w, h); U.wb.value = cfg.wb ?? 0;
  FINAL.run(null);
  const url = canvas.toDataURL('image/png');
  for (const t of [rtS, accA, accB, q1, q1b, q2, q2b]) t.dispose();
  scene.traverse(o => { if (o.geometry) o.geometry.dispose(); });
  return url;
};
window.__ready = true;
