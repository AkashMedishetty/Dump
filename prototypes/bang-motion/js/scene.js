// State-driven WebGL world. It owns no clock: render(t) reads `state`, which the timeline tweens.
import * as THREE from 'three';

export const state = {
  camZ: 18, camX: 0, camY: 0, roll: 0,   // 3D camera
  open: 0,        // gradient shapes opening (0 closed -> 1 open)
  zoom: 1,        // gradient field zoom (camera travelling through the shapes)
  hueA: .83, hueB: .07, hueBase: .72, // palette as hues (magenta / amber on indigo)
  sat: .85, bright: 0,
  flow: 0,        // tweened DISTANCE for anything that streams (never += dt)
  form: 0,        // 0 tunnel stream, 1 ring, 2 swarm body
  burst: 0,       // shockwave push
  pts: 0,         // particle opacity
  glow: 0,        // gradient shapes intensity
  ring: 0,        // shockwave ring radius (0..1+)
};

const BG_FRAG = /* glsl */`
precision highp float;
uniform vec2 uRes; uniform float uT, uOpen, uZoom, uHueA, uHueB, uHueBase, uSat, uBright, uRing, uFrame, uGlow;
varying vec2 vUv;
vec3 hsv(float h, float s, float v){ vec3 k=clamp(abs(mod(h*6.+vec3(0,4,2),6.)-3.)-1.,0.,1.); return v*mix(vec3(1.),k,s); }
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
void main(){
  vec2 uv=(vUv-.5)*vec2(uRes.x/uRes.y,1.)*2.;
  uv/=uZoom;
  vec3 col=hsv(uHueBase,.75,.07+.05*uBright);
  // four layered glowing shapes; positions are functions of t (deterministic)
  for(int i=0;i<4;i++){
    float fi=float(i);
    vec2 c=vec2(sin(uT*.21+fi*1.9),cos(uT*.17+fi*2.7))*(.25+.75*uOpen)*vec2(1.25,.7);
    float r=.55+.25*sin(uT*.3+fi);
    vec2 d=uv-c; d.x*=1.+.35*sin(fi*1.3+uT*.2);
    float g=exp(-dot(d,d)/(r*r*(.35+.65*uOpen)));
    float h = i==0 ? uHueA : i==1 ? uHueB : i==2 ? uHueA+.06 : uHueBase+.04;
    col+=hsv(h,uSat,1.)*g*(.32+.18*uOpen)*uGlow;
  }
  // soft bright core
  col+=hsv(uHueA,.5,1.)*exp(-dot(uv,uv)*9.)*.25*uOpen*uGlow;
  // shockwave ring (the visible trigger for a colour change)
  float rr=length(uv*vec2(1.,1.));
  float ring=exp(-pow((rr-uRing*2.4)*14.,2.))*step(.001,uRing)*(1.-smoothstep(.75,1.,uRing));
  col+=hsv(uHueB,.35,1.)*ring*1.4;
  // filmic shoulder + fine grain
  col=1.-exp(-col*1.6);
  col+=(hash(vUv*uRes+uFrame)-.5)*.07;
  gl_FragColor=vec4(col,1.);
}`;

const PT_VERT = /* glsl */`
attribute vec4 aSeed;
uniform float uFlow, uForm, uBurst, uPx, uT;
varying float vMix; varying float vA;
vec3 tunnel(vec4 s){
  float a=s.x*6.2832+uFlow*(.06+s.y*.12);
  float r=2.2+s.z*8.;
  float z=mod(s.w*70.+uFlow*1.6,70.)-58.;
  return vec3(cos(a)*r*1.5,sin(a)*r,z);
}
vec3 ring(vec4 s){
  float a=s.x*6.2832+uFlow*.05;
  float r=5.2+(s.z-.5)*1.1+sin(a*5.+uFlow*.4)*.12*(s.w+.5);
  return vec3(cos(a)*r,sin(a)*r,(s.y-.5)*1.2);
}
vec3 body(vec4 s){
  float th=s.x*6.2832, ph=acos(2.*s.y-1.);
  vec3 dir=vec3(sin(ph)*cos(th),sin(ph)*sin(th),cos(ph));
  float r=5.4*pow(s.z,.33);
  vec3 p=dir*r*vec3(1.7,.8,1.);
  p+=.9*vec3(sin(p.y*.8+uFlow*.21),sin(p.z*.9+uFlow*.17),sin(p.x*.6+uFlow*.19));
  return p;
}
void main(){
  float f1=smoothstep(0.,1.,clamp(uForm*1.4-aSeed.y*.4,0.,1.));
  float f2=smoothstep(0.,1.,clamp((uForm-1.)*1.4-aSeed.w*.4,0.,1.));
  vec3 p=mix(mix(tunnel(aSeed),ring(aSeed),f1),body(aSeed),f2);
  p+=normalize(p+vec3(.001))*uBurst*(1.5+aSeed.z*5.);
  vec4 mv=modelViewMatrix*vec4(p,1.);
  gl_Position=projectionMatrix*mv;
  gl_PointSize=(1.4+aSeed.z*aSeed.z*6.)*uPx*(14./max(1.,-mv.z));
  vMix=aSeed.x; vA=smoothstep(-60.,-30.,mv.z)*(.55+.45*sin(uT*2.+aSeed.w*40.));
}`;
const PT_FRAG = /* glsl */`
precision highp float;
uniform float uHueA, uHueB, uOp;
varying float vMix; varying float vA;
vec3 hsv(float h, float s, float v){ vec3 k=clamp(abs(mod(h*6.+vec3(0,4,2),6.)-3.)-1.,0.,1.); return v*mix(vec3(1.),k,s); }
void main(){
  float d=length(gl_PointCoord-.5);
  float a=smoothstep(.5,0.,d), core=smoothstep(.18,0.,d);
  vec3 c=hsv(mix(uHueA,uHueB,step(.55,vMix)),.6,1.);
  gl_FragColor=vec4(c*(a*.55+core*1.2)*uOp*vA,1.);
}`;

export function createScene(canvas, W, H) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  renderer.setClearColor(0x05030c, 1);
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(50, W / H, .1, 200);

  // background quad (drawn first, no depth)
  const bgU = { uRes: { value: new THREE.Vector2(W, H) }, uT: { value: 0 }, uOpen: { value: 0 }, uZoom: { value: 1 },
    uHueA: { value: 0 }, uHueB: { value: 0 }, uHueBase: { value: 0 }, uSat: { value: 1 }, uBright: { value: 0 }, uRing: { value: 0 }, uFrame: { value: 0 }, uGlow: { value: 0 } };
  const bg = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: bgU, depthTest: false, depthWrite: false,
    vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }',
    fragmentShader: BG_FRAG }));
  bg.frustumCulled = false; bg.renderOrder = -1; scene.add(bg);

  // particles
  const N = 9000, seeds = new Float32Array(N * 4);
  let s = 1337; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < N * 4; i++) seeds[i] = rnd();
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
  g.setAttribute('aSeed', new THREE.BufferAttribute(seeds, 4));
  const ptU = { uFlow: { value: 0 }, uForm: { value: 0 }, uBurst: { value: 0 }, uPx: { value: 1 }, uT: { value: 0 },
    uHueA: { value: 0 }, uHueB: { value: 0 }, uOp: { value: 0 } };
  const pts = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: ptU, vertexShader: PT_VERT, fragmentShader: PT_FRAG,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  pts.frustumCulled = false; scene.add(pts);

  let frame = 0;
  function resize(pxW, pxH) {
    renderer.setPixelRatio(1);
    renderer.setSize(pxW, pxH, false);
    bgU.uRes.value.set(pxW, pxH);
    ptU.uPx.value = pxH / 720;
    cam.aspect = pxW / pxH; cam.updateProjectionMatrix();
  }
  function render(t) {
    const S = state;
    bgU.uT.value = t; bgU.uOpen.value = S.open; bgU.uZoom.value = S.zoom;
    bgU.uHueA.value = S.hueA; bgU.uHueB.value = S.hueB; bgU.uHueBase.value = S.hueBase; bgU.uSat.value = S.sat;
    bgU.uBright.value = S.bright; bgU.uRing.value = S.ring; bgU.uGlow.value = S.glow; bgU.uFrame.value = (frame++ % 64);
    ptU.uFlow.value = S.flow; ptU.uForm.value = S.form; ptU.uBurst.value = S.burst; ptU.uT.value = t;
    ptU.uHueA.value = S.hueA; ptU.uHueB.value = S.hueB; ptU.uOp.value = S.pts;
    cam.position.set(S.camX, S.camY, S.camZ); cam.lookAt(S.camX * .3, S.camY * .3, 0); cam.rotation.z += S.roll;
    renderer.render(scene, cam);
  }
  return { resize, render };
}
