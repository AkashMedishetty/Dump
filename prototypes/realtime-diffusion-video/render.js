// render.js — one full-screen WebGL2 pass that composes the whole picture:
//   · up to 4 "cells" (the live mirror is cell 0; the keepsake sheet uses all 4)
//   · each cell shows world A, world B, and a dithered "develop" front between them (the transition)
//   · world = a fallback print style computed from the camera plate (no GPU model needed),
//     or a FluxRT frame from the bridge (live, previous-world snapshot, or one quadrant of the keepsake sheet)
//   · flat overlays: hand cursors, countdown rule, shutter blink
// Everything is flat colour from the theme palette: no gradients, glows or vignettes.

const VS = `#version 300 es
in vec2 p; void main(){ gl_Position = vec4(p, 0.0, 1.0); }`;

const FS = `#version 300 es
precision highp float;
uniform vec2 uRes; uniform float uScale, uS, uT;
uniform vec4 uFrame;                 // live frame rect, output px (x, y, w, h)
uniform vec4 uCell[4];               // cell rects, output px
uniform vec4 uSrc[4];                // per cell: the window of the frame it shows (frame px) — crops for the keepsake
uniform ivec4 uStyleA, uStyleB;      // per cell: -1 blank paper · 0..4 print styles · 9 AI live · 10 AI previous · 11..14 keepsake quadrant
uniform vec4 uWipe[4];               // per cell: origin x, y (output px), radius, front width
uniform int uCellCount;
uniform sampler2D uLum, uMask, uAI, uAIPrev, uSheet;
uniform vec2 uPlate;
uniform vec3 uBg, uInk, uLight, uDark, uPri;
uniform vec4 uHands[4]; uniform int uHandCount; uniform float uHandR;
uniform vec2 uCount;                 // countdown rule: progress, alpha
uniform float uFlash;
out vec4 o;

float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }

// tone: camera/scene luminance, with the person lit like a relief (normal from the blurred mask)
float tone(vec2 uv, float lod){
  vec3 c = textureLod(uLum, uv, lod).rgb;
  float L = dot(c, vec3(0.299, 0.587, 0.114));
  float M = textureLod(uMask, uv, lod).r;
  vec2 tx = 7.0 / uPlate;
  float gx = textureLod(uMask, uv + vec2(tx.x, 0.0), 3.0).r - textureLod(uMask, uv - vec2(tx.x, 0.0), 3.0).r;
  float gy = textureLod(uMask, uv + vec2(0.0, tx.y), 3.0).r - textureLod(uMask, uv - vec2(0.0, tx.y), 3.0).r;
  vec3 n = normalize(vec3(-gx * 2.4, -gy * 2.4, 1.0));
  float dif = clamp(dot(n, normalize(vec3(-0.55, -0.7, 0.5))), 0.0, 1.0);
  return mix(L, clamp(L * (0.32 + 0.95 * dif), 0.0, 1.0), M);
}
float maskAt(vec2 uv, float lod){ return textureLod(uMask, uv, lod).r; }

// coverage of a band of half-width w (px) around the zero of a field with distance d (field units) and fw (field units / px)
float cov(float d, float fw, float w){ return clamp(w - d / max(fw, 1e-5) + 0.5, 0.0, 1.0); }

// 0 · Contour — survey-map isolines; the person in full ink, the room in a quieter flat tone
vec3 sContour(vec2 pp, vec2 uv){
  // a smooth field: 3×3 tent-weighted taps at mip 2 (mip 4 alone gives faceted lines), sharper on the person
  vec2 tx = 5.0 / uPlate; float T = 0.0, wsum = 0.0;
  for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { float w = (2.0 - abs(float(i))) * (2.0 - abs(float(j))); T += tone(uv + vec2(i, j) * tx, 2.0) * w; wsum += w; }
  T /= wsum;
  float M = maskAt(uv, 1.0);
  T = mix(T, tone(uv, 1.5), smoothstep(0.2, 0.7, maskAt(uv, 2.5)));
  float F = T * 18.0 - uv.y * 7.0 + M * 2.5 + (vnoise(pp * 0.0024 / uS) - 0.5) * 1.6 + uT * 0.06;
  float fw = fwidth(F);
  float d = abs(fract(F + 0.5) - 0.5);
  float major = step(abs(mod(floor(F + 0.5), 5.0)), 0.5);
  float w = mix(0.62, 1.25, major) * uS;
  float line = cov(d, fw, w) * step(fw, 0.6);                       // drop lines where the field is too steep to read
  float edge = cov(abs(M - 0.5), fwidth(M), 1.1 * uS);              // the person's outline
  vec3 room = mix(uDark, uLight, 0.5);
  vec3 c = mix(uDark, mix(room, uLight, step(0.5, M)), line);
  return mix(c, uLight, edge);
}

// 1 · Linocut — carved lines on paper: the room in waved horizontals, the person in diagonals that bend with the form
vec3 sLino(vec2 pp, vec2 uv){
  float T = tone(uv, 1.0), M = maskAt(uv, 0.5), mb = maskAt(uv, 3.0);
  float sp = 13.0 * uS;
  float vb = (pp.y + sin(pp.x * 0.0026 / uS + 1.3) * 11.0 * uS + T * sp * 1.6) / sp;
  float vf = (dot(pp, vec2(0.5, 0.866)) + mb * sp * 6.0) / (sp * 0.82);
  float fig = step(0.5, M);
  float v = mix(vb, vf, fig);
  float D = 1.0 - T;
  float wid = smoothstep(0.12, 0.86, D) * 0.96 + 0.035;
  float fw = fwidth(v);
  float d = abs(fract(v) - 0.5);
  float ink = clamp((wid * 0.5 - d) / max(fw, 1e-5) + 0.5, 0.0, 1.0);
  ink = max(ink, smoothstep(0.15, 0.1, T));                          // solid ink in the deepest shadows
  ink *= 1.0 - smoothstep(0.9, 0.97, T) * (1.0 - fig);                // carved-out highlights on the wall
  float edge = cov(abs(M - 0.5), fwidth(M), 1.5 * uS);
  return mix(uLight, uPri, max(ink, edge));
}

// 2 · Halftone — a 45° dot screen; dot size follows the light
vec3 sHalf(vec2 pp){
  float c = 15.0 * uS;
  mat2 R = mat2(0.7071, 0.7071, -0.7071, 0.7071);
  vec2 q = R * pp / c, cell = floor(q) + 0.5;
  vec2 cp = transpose(R) * (cell * c);
  float T = smoothstep(0.1, 0.88, tone(cp / uFrame.zw, 0.8));
  float r = 0.56 * sqrt(T);
  float d = length(q - cell), aa = fwidth(q.x) * 0.8;
  return mix(uDark, uLight, 1.0 - smoothstep(r - aa, r + aa, d));
}

// 3 · Cut paper — three flat paper layers with scissor-cut edges and flat drop shadows
vec3 sCut(vec2 pp, vec2 uv){
  vec2 off = vec2(7.0, 9.0) * uS;
  vec2 uvs = (pp - off) / uFrame.zw;
  float n = (vnoise(pp * 0.016 / uS) - 0.5) * 0.05, ns = (vnoise((pp - off) * 0.016 / uS) - 0.5) * 0.05;
  float M = maskAt(uv, 1.0), Ms = maskAt(uvs, 1.0);
  float T = tone(uv, 2.2) + 0.2 * M + n, Ts = tone(uvs, 2.2) + 0.2 * Ms + ns;
  float fw = fwidth(T) + 1e-4;
  float a1 = clamp((T - 0.27) / fw + 0.5, 0.0, 1.0), a2 = clamp((T - 0.55) / fw + 0.5, 0.0, 1.0);
  float b1 = clamp((Ts - 0.27) / fw + 0.5, 0.0, 1.0), b2 = clamp((Ts - 0.55) / fw + 0.5, 0.0, 1.0);
  vec3 c = mix(mix(uDark, uPri, a1), uLight, a2);
  float fm = clamp((M - 0.5) / (fwidth(M) + 1e-4) + 0.5, 0.0, 1.0), fs = clamp((Ms - 0.5) / (fwidth(Ms) + 1e-4) + 0.5, 0.0, 1.0);
  float sh = max(max(b1 * (1.0 - a1), b2 * (1.0 - a2)), fs * (1.0 - fm));
  c = mix(c, mix(c, uDark, 0.5), sh);
  float edge = cov(abs(M - 0.5), fwidth(M), 1.1 * uS);                 // the scissor line around the person
  return mix(c, uDark, edge);
}

// 4 · Mosaic — hand-laid square tesserae (slightly irregular, softly rounded), three tones, dark grout
vec3 sMosaic(vec2 pp){
  float c = 18.0 * uS;
  vec2 q = pp / c, id = floor(q), f = fract(q) - 0.5;
  float h = hash(id + 0.17);
  vec2 jit = (vec2(hash(id + 3.1), hash(id + 7.7)) - 0.5) * 0.1;
  float a = (hash(id + 5.3) - 0.5) * 0.16;                           // each tile set a little askew
  vec2 r = mat2(cos(a), -sin(a), sin(a), cos(a)) * (f - jit);
  vec2 cuv = (id + 0.5 + jit) * c / uFrame.zw;
  float T = tone(cuv, 1.0) - 0.18 * maskAt(cuv, 1.0);
  float v = clamp(floor(smoothstep(0.1, 0.86, T) * 2.0 + (h - 0.5) * 0.16 + 0.5), 0.0, 2.0);
  vec3 col = v < 0.5 ? uDark : (v < 1.5 ? uPri : uLight);
  float half_ = 0.5 - (1.3 + 1.0 * hash(id + 1.7)) * uS / c, rad = 0.14;
  vec2 d = abs(r) - (half_ - rad);
  float sd = length(max(d, 0.0)) + min(max(d.x, d.y), 0.0) - rad;    // rounded-square SDF, tile units
  float aa = fwidth(q.x);
  float tile = 1.0 - smoothstep(-aa, aa, sd);
  return mix(mix(uDark, uLight, 0.09), col, tile);
}

vec3 world(int s, vec2 pp, vec2 uv){
  if (s == 0) return sContour(pp, uv);
  if (s == 1) return sLino(pp, uv);
  if (s == 2) return sHalf(pp);
  if (s == 3) return sCut(pp, uv);
  if (s == 4) return sMosaic(pp);
  if (s == 9) return texture(uAI, uv).rgb;
  if (s == 10) return texture(uAIPrev, uv).rgb;
  if (s >= 11 && s <= 14) { int k = s - 11; vec2 o = vec2(float(k % 2), float(k / 2)) * 0.5; return texture(uSheet, o + clamp(uv, 0.002, 0.998) * 0.5).rgb; }
  return uBg;
}

void main(){
  vec2 op = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y) / uScale;   // output px, y down
  vec3 col = uBg;
  for (int i = 0; i < 4; i++) {
    if (i >= uCellCount) break;
    vec4 r = uCell[i];
    if (op.x < r.x || op.y < r.y || op.x >= r.x + r.z || op.y >= r.y + r.w) continue;
    vec4 sw = uSrc[i];
    vec2 pp = sw.xy + (op - r.xy) * (sw.z / r.z);                      // frame px (cells are scaled prints of a window)
    vec2 uv = pp / uFrame.zw;
    vec4 w = uWipe[i];
    int sa = uStyleA[i], sb = uStyleB[i];
    float a = 1.0;
    if (sa != sb) {
      float d = length(op - w.xy);
      float n = vnoise(op * 0.0065 / uS) * 0.75 + vnoise(op * 0.03 / uS) * 0.25;
      a = clamp((w.z - d) / max(w.w, 1.0) + (n - 0.5) * 0.9 + 0.5, 0.0, 1.0);
    }
    float g = hash(floor(op / (3.0 * uS)) + floor(uT * 15.0) * vec2(0.37, 0.71));   // animated grain: the develop front
    vec3 cb = world(sb, pp, uv);                                       // both worlds evaluated in uniform control flow (derivatives stay valid)
    vec3 ca = sa != sb ? world(sa, pp, uv) : cb;
    col = g < a ? cb : ca;
    if (i == 0) col = mix(col, uLight, uFlash);
  }
  // hand cursors: a light ring with a dark keyline (reads on any world); fills as the guest pinches
  for (int i = 0; i < 4; i++) {
    if (i >= uHandCount) break;
    vec4 h = uHands[i];
    float d = length(op - h.xy), R = uHandR;
    float ring = clamp(1.6 * uS - abs(d - R) + 0.5, 0.0, 1.0);
    float key = clamp(3.0 * uS - abs(d - R) + 0.5, 0.0, 1.0);
    float fill = clamp(R * 0.62 * h.z - d + 0.5, 0.0, 1.0);
    float keyF = clamp(R * 0.62 * h.z + 1.4 * uS - d + 0.5, 0.0, 1.0) * step(0.02, h.z);
    col = mix(col, uDark, max(key, keyF) * h.w);
    col = mix(col, uLight, max(ring, fill) * h.w);
  }
  // countdown rule under the picture
  if (uCount.y > 0.0) {
    float y0 = uFrame.y + uFrame.w + 14.0 * uS;
    float inY = step(y0, op.y) * step(op.y, y0 + 3.0 * uS);
    float x1 = uFrame.x + uFrame.z * uCount.x;
    float onX = step(uFrame.x, op.x) * clamp(x1 - op.x + 0.5, 0.0, 1.0);
    float track = step(uFrame.x, op.x) * step(op.x, uFrame.x + uFrame.z);
    col = mix(col, mix(uBg, uInk, 0.22), inY * track * uCount.y);
    col = mix(col, uInk, inY * onX * uCount.y);
  }
  o = vec4(col, 1.0);
}`;

export function createRenderer(gl) {
  const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
  const prog = gl.createProgram();
  gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
  gl.bindAttribLocation(prog, 0, 'p'); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
  const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);

  const U = {}; const n = gl.getProgramParameter(prog, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(prog, i); U[a.name.replace(/\[0\]$/, '')] = gl.getUniformLocation(prog, a.name); }

  function tex(mip) {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255]));
    return { t, mip };
  }
  const T = { lum: tex(true), mask: tex(true), ai: tex(false), aiPrev: tex(false), sheet: tex(false) };
  const units = ['lum', 'mask', 'ai', 'aiPrev', 'sheet'];
  const uName = { lum: 'uLum', mask: 'uMask', ai: 'uAI', aiPrev: 'uAIPrev', sheet: 'uSheet' };

  /** upload a canvas / ImageBitmap into one of the textures */
  function upload(key, src) {
    const x = T[key]; gl.bindTexture(gl.TEXTURE_2D, x.t);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
    if (x.mip) gl.generateMipmap(gl.TEXTURE_2D);
  }

  const rgb = (a) => a.map(v => v / 255);
  /** draw one frame. s: { pxW, pxH, scale, S, t, frame, cells:[{rect, a, b, wipe:[x,y,r,w]}], plate:[w,h], colors:{bg,ink,light,dark,pri} (rgb 0..255), hands:[[x,y,pinch,alpha]], handR, count:[p,a], flash } */
  function draw(s) {
    gl.viewport(0, 0, s.pxW, s.pxH);
    gl.useProgram(prog); gl.bindVertexArray(vao);
    units.forEach((k, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, T[k].t); gl.uniform1i(U[uName[k]], i); });
    gl.uniform2f(U.uRes, s.pxW, s.pxH); gl.uniform1f(U.uScale, s.scale); gl.uniform1f(U.uS, s.S); gl.uniform1f(U.uT, s.t);
    gl.uniform4f(U.uFrame, ...s.frame); gl.uniform2f(U.uPlate, ...s.plate);
    const cells = s.cells.slice(0, 4), cr = new Float32Array(16), cw = new Float32Array(16), cs = new Float32Array(16), sa = new Int32Array(4).fill(-1), sb = new Int32Array(4).fill(-1);
    cells.forEach((c, i) => { cr.set(c.rect, i * 4); cw.set(c.wipe || [0, 0, 1e6, 1], i * 4); cs.set(c.src || [0, 0, s.frame[2], s.frame[3]], i * 4); sa[i] = c.a; sb[i] = c.b; });
    gl.uniform4fv(U.uCell, cr); gl.uniform4fv(U.uSrc, cs); gl.uniform4fv(U.uWipe, cw); gl.uniform4iv(U.uStyleA, sa); gl.uniform4iv(U.uStyleB, sb); gl.uniform1i(U.uCellCount, cells.length);
    const C = s.colors;
    gl.uniform3f(U.uBg, ...rgb(C.bg)); gl.uniform3f(U.uInk, ...rgb(C.ink)); gl.uniform3f(U.uLight, ...rgb(C.light)); gl.uniform3f(U.uDark, ...rgb(C.dark)); gl.uniform3f(U.uPri, ...rgb(C.pri));
    const hs = s.hands.slice(0, 4), hh = new Float32Array(16); hs.forEach((h, i) => hh.set(h, i * 4));
    gl.uniform4fv(U.uHands, hh); gl.uniform1i(U.uHandCount, hs.length); gl.uniform1f(U.uHandR, s.handR);
    gl.uniform2f(U.uCount, ...s.count); gl.uniform1f(U.uFlash, s.flash);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return { draw, upload };
}
