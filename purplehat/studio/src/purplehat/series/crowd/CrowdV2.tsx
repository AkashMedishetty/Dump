import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { Lockup, LK } from "../Lockup";

/** Film 4 v2 — One of two thousand (Brand activations). Follow ONE guest (violet) through an activation: walks past →
 *  the installation switches on → turns → DRAW · FLOW · PLAY · SHARE → part of the mark → its own ending.
 *  Eye-level inside the crowd, a follow shot built from the guest's simulated path, cranes, a top-down reveal. */
export const CROWD2_FPS = 30;
const SIM_S = 44;
const END_S = 8;
export const CROWD2_FRAMES = Math.round((SIM_S + END_S) * CROWD2_FPS);
const N = 2000;
const RATE = 10;
const FLOOR = 15;
const AV = '"Avenir Next", Avenir, sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';
const CREAM = "#efe9de";

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const smooth = (x: number) => x * x * (3 - 2 * x);
const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
type V3 = [number, number, number];
const mixV = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

type Sim = { data: Float32Array; samples: number; petal: number[]; guest: number; dist: Float32Array };

function useSim(): Sim | null {
  const [sim, setSim] = useState<Sim | null>(null);
  const [h] = useState(() => delayRender("crowd sim"));
  useEffect(() => {
    Promise.all([fetch(staticFile("series/crowd.bin")).then((r) => r.arrayBuffer()), fetch(staticFile("series/crowd.json")).then((r) => r.json())]).then(([b, j]) => {
      const data = new Float32Array(b);
      // cumulative walked distance per agent per sample (drives the walk cycle)
      const dist = new Float32Array(j.samples * N);
      for (let s = 1; s < j.samples; s++) {
        for (let i = 0; i < N; i++) {
          const o0 = ((s - 1) * N + i) * 2;
          const o1 = (s * N + i) * 2;
          dist[s * N + i] = dist[(s - 1) * N + i] + Math.hypot(data[o1] - data[o0], data[o1 + 1] - data[o0 + 1]);
        }
      }
      setSim({ data, samples: j.samples, petal: j.petal, guest: j.guest, dist });
      continueRender(h);
    });
  }, [h]);
  return sim;
}

/** position (Catmull-Rom between 10 Hz samples), heading, speed, walked distance */
function at(sim: Sim, i: number, t: number) {
  const f = Math.min(sim.samples - 1.001, Math.max(0, t * RATE));
  const a = Math.floor(f);
  const u = f - a;
  const P = (s: number, c: number) => sim.data[(Math.max(0, Math.min(sim.samples - 1, s)) * N + i) * 2 + c];
  const cr = (c: number) => {
    const p0 = P(a - 1, c), p1 = P(a, c), p2 = P(a + 1, c), p3 = P(a + 2, c);
    return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u * u * u);
  };
  const x = cr(0);
  const z = cr(1);
  const dx = P(a + 1, 0) - P(a, 0);
  const dz = P(a + 1, 1) - P(a, 1);
  const sp = Math.hypot(dx, dz) * RATE;
  const d = sim.dist[a * N + i] + (sim.dist[Math.min(sim.samples - 1, a + 1) * N + i] - sim.dist[a * N + i]) * u;
  return { x, z, hd: Math.atan2(dx, dz), sp, d };
}

/** guest position smoothed over ±0.4 s, so the follow camera never jitters */
function guestSmooth(sim: Sim, t: number): V3 {
  let x = 0;
  let z = 0;
  const n = 9;
  for (let k = 0; k < n; k++) {
    const p = at(sim, sim.guest, Math.max(0, t + (k / (n - 1) - 0.5) * 0.8));
    x += p.x;
    z += p.z;
  }
  return [x / n, 0, z / n];
}

/** the camera: authored per chapter, blended with smoothstep windows (continuous, no cuts) */
function camera(sim: Sim, t: number, portrait: boolean) {
  const g = guestSmooth(sim, t);
  const gN = guestSmooth(sim, t + 1.2);
  const dir: V3 = [gN[0] - g[0], 0, gN[2] - g[2]];
  const dl = Math.hypot(dir[0], dir[2]) || 1;
  const fwd: V3 = [dir[0] / dl, 0, dir[2] / dl];
  const keys: { t: number; pos: V3; tgt: V3; fov: number }[] = [
    { t: 0, pos: [-3.2, 1.62, 15.5], tgt: [-9, 1.3, 9.6], fov: 38 },
    { t: 6.5, pos: [-2.6, 1.66, 16.5], tgt: [-1.5, 1.6, 9.5], fov: 38 },
    { t: 9.5, pos: [-2.5, 1.9, 24], tgt: [0, 4.0, 0], fov: 40 },
    { t: 12.5, pos: [g[0] - fwd[0] * 5 - 1.5, 3.2, g[2] - fwd[2] * 5 + 1.5], tgt: [g[0] + fwd[0] * 4, 1.4, g[2] + fwd[2] * 4], fov: 40 },
    { t: 17.5, pos: [g[0] - fwd[0] * 4.5 + fwd[2] * 2.5, 2.4, g[2] - fwd[2] * 4.5 - fwd[0] * 2.5], tgt: [g[0] + fwd[0] * 3, 1.3, g[2] + fwd[2] * 3], fov: 40 },
    { t: 22, pos: [g[0] * 0.3 + 6, 30, g[2] * 0.3 + 26], tgt: [g[0] * 0.5, 0, g[2] * 0.5], fov: 34 },
    { t: 27.5, pos: [g[0] + 5.5, 3.4, g[2] + 6.5], tgt: [g[0], 0.4, g[2]], fov: 40 },
    { t: 31, pos: [g[0] + 6.5, 5.5, g[2] + 8], tgt: [g[0] * 0.6, 0.5, g[2] * 0.6], fov: 40 },
    { t: 37.5, pos: [0, 74, 0.6], tgt: [0, 0, 0], fov: 36 },
    { t: 44, pos: [0, 76, 0.6], tgt: [0, 0, 0], fov: 36 },
  ];
  let i = 0;
  while (i < keys.length - 2 && t > keys[i + 1].t) i++;
  const a = keys[i];
  const b = keys[i + 1];
  const k = smooth(pr(t, a.t, b.t));
  const pos = mixV(a.pos, b.pos, k);
  const tgt = mixV(a.tgt, b.tgt, k);
  // a breath of handheld at eye level
  const hh = t < 12 ? 1 : 1 - pr(t, 12, 14);
  pos[0] += Math.sin(t * 1.3) * 0.025 * hh;
  pos[1] += Math.sin(t * 1.9 + 1) * 0.018 * hh;
  const fov = (a.fov + (b.fov - a.fov) * k) * (portrait ? 1.5 : 1);
  return { pos, tgt, fov };
}

const PALETTE = ["#2a2433", "#3b3546", "#57505f", "#7c7468", "#a39a8c", "#c9c0b1", "#e6dfd2", "#4a3f5c", "#8f86a8"];

const CameraRig: React.FC<{ pos: V3; tgt: V3; fov: number }> = ({ pos, tgt, fov }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.position.set(pos[0], pos[1], pos[2]);
  camera.fov = fov;
  camera.near = 0.1;
  camera.far = 500;
  camera.lookAt(tgt[0], tgt[1], tgt[2]);
  camera.updateProjectionMatrix();
  return null;
};

/** the installation: the four-petal mark as a 6 m sculpture that unfolds and lights when the activation switches on */
function petalShape(a: number) {
  const s = new THREE.Shape();
  // a lens: intersection of two discs of radius a centred on opposite corners of an a×a square
  const n = 40;
  for (let k = 0; k <= n; k++) {
    const ang = Math.PI + (Math.PI / 2) * (k / n);
    const x = a + a * Math.cos(ang);
    const y = a + a * Math.sin(ang);
    if (k === 0) s.moveTo(x, y);
    else s.lineTo(x, y);
  }
  for (let k = 0; k <= n; k++) {
    const ang = (Math.PI / 2) * (k / n);
    s.lineTo(a * Math.cos(ang), a * Math.sin(ang));
  }
  return s;
}

const World: React.FC<{ sim: Sim; t: number; portrait: boolean }> = ({ sim, t, portrait }) => {
  const mats = useMemo(() => ({ fig: new THREE.MeshStandardMaterial({ roughness: 0.75 }), tile: new THREE.MeshStandardMaterial({ roughness: 0.55 }) }), []);
  const parts = useMemo(() => {
    const mk = (geo: THREE.BufferGeometry) => {
      const m = new THREE.InstancedMesh(geo, mats.fig, N);
      m.castShadow = true;
      m.receiveShadow = true;
      m.setColorAt(0, new THREE.Color());
      return m;
    };
    const leg = new THREE.CapsuleGeometry(0.075, 0.62, 4, 8).translate(0, -0.38, 0);
    const arm = new THREE.CapsuleGeometry(0.052, 0.5, 4, 8).translate(0, -0.3, 0);
    return {
      torso: mk(new THREE.CapsuleGeometry(0.17, 0.42, 4, 10)),
      head: mk(new THREE.SphereGeometry(0.115, 14, 10)),
      legL: mk(leg),
      legR: mk(leg.clone()),
      armL: mk(arm),
      armR: mk(arm.clone()),
    };
  }, [mats]);
  const tiles = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.04, 1), mats.tile, 900);
    m.receiveShadow = true;
    m.setColorAt(0, new THREE.Color());
    return m;
  }, [mats]);
  const colors = useMemo(() => {
    const c: THREE.Color[] = [];
    for (let i = 0; i < N; i++) c.push(new THREE.Color(PALETTE[(i * 7919) % PALETTE.length]));
    return c;
  }, []);
  const heights = useMemo(() => Float32Array.from({ length: N }, (_, i) => 0.92 + ((i * 2654435761) % 1000) / 1000 * 0.16), []);
  const petalGeo = useMemo(() => new THREE.ExtrudeGeometry(petalShape(3.1), { depth: 0.5, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 4, curveSegments: 24 }).translate(0, 0, -0.25), []);
  const grid = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = c.height = 1024;
    const g = c.getContext("2d")!;
    g.fillStyle = CREAM;
    g.fillRect(0, 0, 1024, 1024);
    g.strokeStyle = "rgba(29,25,40,0.07)";
    g.lineWidth = 2;
    for (let i = 0; i <= 64; i++) {
      g.beginPath();
      g.moveTo(i * 16, 0);
      g.lineTo(i * 16, 1024);
      g.moveTo(0, i * 16);
      g.lineTo(1024, i * 16);
      g.stroke();
    }
    const tex = new THREE.CanvasTexture(c);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(3, 3);
    tex.anisotropy = 8;
    return tex;
  }, []);

  // ── crowd, placed during render (ThreeCanvas draws in a layout effect)
  const dummy = new THREE.Object3D();
  const col = new THREE.Color();
  const violet = new THREE.Color(LK.violet);
  const lilac = new THREE.Color("#a58cff");
  const accent = t > 33 ? expoOut(pr(t, 33, 36)) : 0;
  const occ = new Uint8Array(900);
  const place = (m: THREE.InstancedMesh, i: number, x: number, y: number, z: number, rx: number, hd: number, s: number) => {
    dummy.position.set(x, y, z);
    dummy.rotation.set(rx, hd, 0, "YXZ");
    dummy.scale.set(s, s, s);
    dummy.updateMatrix();
    m.setMatrixAt(i, dummy.matrix);
  };
  for (let i = 0; i < N; i++) {
    const p = at(sim, i, t);
    const s = heights[i];
    const walk = Math.min(1, p.sp / 1.2);
    const ph = p.d * 3.4;
    const sw = Math.sin(ph) * 0.55 * walk;
    const bob = Math.abs(Math.cos(ph)) * 0.03 * walk;
    const cx = Math.cos(p.hd);
    const sx = Math.sin(p.hd);
    const side = (o: number): [number, number] => [p.x + cx * o * s, p.z - sx * o * s];
    place(parts.torso, i, p.x, (1.18 + bob) * s, p.z, 0, p.hd, s);
    place(parts.head, i, p.x, (1.62 + bob) * s, p.z, 0, p.hd, s);
    const [lx, lz] = side(0.09);
    const [rx, rz] = side(-0.09);
    place(parts.legL, i, lx, (0.86 + bob) * s, lz, sw, p.hd, s);
    place(parts.legR, i, rx, (0.86 + bob) * s, rz, -sw, p.hd, s);
    const [alx, alz] = side(0.23);
    const [arx, arz] = side(-0.23);
    place(parts.armL, i, alx, (1.4 + bob) * s, alz, -sw * 0.8, p.hd, s);
    place(parts.armR, i, arx, (1.4 + bob) * s, arz, sw * 0.8, p.hd, s);
    col.copy(colors[i]);
    if (sim.petal[i] && accent > 0) col.lerp(lilac, accent * 0.85);
    if (i === sim.guest) col.copy(violet);
    for (const m of Object.values(parts)) m.setColorAt(i, col);
    if (Math.abs(p.x) < FLOOR && Math.abs(p.z) < FLOOR) occ[Math.floor(p.z + FLOOR) * 30 + Math.floor(p.x + FLOOR)] = i === sim.guest ? 2 : 1;
  }
  for (const m of Object.values(parts)) {
    m.instanceMatrix.needsUpdate = true;
    m.instanceColor!.needsUpdate = true;
  }
  const lit = t > 25.5 && t < 41;
  const tOff = new THREE.Color("#e3dccf");
  const tOn = new THREE.Color("#c3b3ff");
  for (let k = 0; k < 900; k++) {
    const on = lit && occ[k] > 0;
    dummy.position.set((k % 30) - FLOOR + 0.5, on ? 0.05 : 0.025, Math.floor(k / 30) - FLOOR + 0.5);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(0.95, on ? 1.5 : 1, 0.95);
    dummy.updateMatrix();
    tiles.setMatrixAt(k, dummy.matrix);
    tiles.setColorAt(k, on ? (occ[k] === 2 ? violet : tOn) : tOff);
  }
  tiles.instanceMatrix.needsUpdate = true;
  tiles.instanceColor!.needsUpdate = true;

  const cam = camera(sim, t, portrait);
  const on = expoOut(pr(t, 8.6, 10.4));
  const glow = on * (0.7 + 0.3 * Math.sin(t * 2.2));
  const spin = t * 0.12;
  return (
    <>
      <color attach="background" args={[CREAM]} />
      <fog attach="fog" args={[CREAM, 60, 190]} />
      <CameraRig pos={cam.pos} tgt={cam.tgt} fov={cam.fov} />
      <hemisphereLight args={["#fff6ea", "#cfc5e6", 0.75]} />
      <directionalLight position={mixV([-70, 30, 35], [-25, 90, 18], smooth(pr(t, 30, 38)))} intensity={2.6} color="#ffe2bf" castShadow shadow-mapSize-width={4096} shadow-mapSize-height={4096} shadow-camera-left={-55} shadow-camera-right={55} shadow-camera-top={55} shadow-camera-bottom={-55} shadow-bias={-0.0003} shadow-normalBias={0.02} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[400, 400]} />
        <meshStandardMaterial map={grid} roughness={0.92} />
      </mesh>
      <primitive object={tiles} />
      {/* plinth + light ring */}
      <mesh position={[0, 0.18, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[4.2, 4.4, 0.36, 128]} />
        <meshStandardMaterial color="#fbf9f5" roughness={0.3} />
      </mesh>
      <mesh position={[0, 0.37, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[4.0, 0.05, 12, 128]} />
        <meshStandardMaterial color={LK.violet} emissive={LK.violet} emissiveIntensity={0.2 + glow * 3} />
      </mesh>
      {/* the sculpture: four extruded petals, folded shut until the activation switches on, then open and turn */}
      <group position={[0, 4.4, 0]} rotation={[-0.62, -0.12 + Math.sin(spin) * 0.15, 0]}>
        {[0, 1, 2, 3].map((q) => {
          const open = 0.12 + 0.88 * on;
          return (
            <group key={q} rotation={[0, 0, Math.PI / 4 + (q * Math.PI) / 2]} scale={[open, open, 1]}>
              <mesh geometry={petalGeo} position={[0.12, 0.12, 0]} castShadow>
                <meshPhysicalMaterial color={q === 0 ? "#cbbcff" : LK.violet} roughness={0.22} clearcoat={1} clearcoatRoughness={0.12} emissive={q === 0 ? "#b59cff" : "#000"} emissiveIntensity={q === 0 ? glow * 0.8 : 0} />
              </mesh>
            </group>
          );
        })}
      </group>
      {/* a ring of light overhead, switching on with the sculpture */}
      <mesh position={[0, 9.5, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[12, 0.07, 10, 160]} />
        <meshStandardMaterial color="#f4efe6" emissive={LK.violet} emissiveIntensity={glow * 1.8} metalness={0.2} roughness={0.4} />
      </mesh>
      <pointLight position={[0, 6, 0]} intensity={on * 220} distance={40} color="#9b7dff" />
      {Object.values(parts).map((m, k) => (
        <primitive key={k} object={m} />
      ))}
    </>
  );
};

const Hud: React.FC<{ t: number; sim: Sim; portrait: boolean }> = ({ t, sim, portrait }) => {
  let around = 0;
  let floor = 0;
  for (let i = 0; i < N; i += 2) {
    const p = at(sim, i, t);
    const r = Math.hypot(p.x, p.z);
    if (r < 27) around += 2;
    if (Math.abs(p.x) < FLOOR && Math.abs(p.z) < FLOOR) floor += 2;
  }
  const pad = portrait ? 56 : 64;
  const big = portrait ? 120 : 132;
  const chapters: [string, string, string, number][] = [
    ["01", "DRAW", "A concept and a placement that pull footfall.", 14],
    ["02", "FLOW", "Queues designed so nobody waits blind.", 20],
    ["03", "PLAY", "An interaction that answers every guest.", 26],
    ["04", "SHARE", "A moment big enough to photograph.", 32],
  ];
  const chap = chapters.filter((c) => t >= c[3]).pop();
  const L = (s: string, t0: number, t1: number, size: number, color: string = LK.ink, w = 700) => {
    const a = expoOut(pr(t, t0, t0 + 0.6)) * (1 - pr(t, t1, t1 + 0.35));
    if (a <= 0) return null;
    return <div style={{ fontFamily: AV, fontWeight: w, fontSize: size, letterSpacing: -size * 0.03, lineHeight: 0.98, color, opacity: a, transform: `translateY(${(1 - a) * 24}px)` }}>{s}</div>;
  };
  const panel = (t > 0.3 && t < 13.6) || (t > 40 && t < 44);
  return (
    <AbsoluteFill style={{ padding: pad, pointerEvents: "none" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: MONO, fontSize: 17, letterSpacing: 3, color: LK.ink }}>
        <span>PURPLEHAT — BRAND ACTIVATIONS</span>
        <span>{t < 9 ? "FOLLOWING GUEST 1,764 / 2,000" : `AROUND ${String(around).padStart(4, "0")} · ON THE FLOOR ${String(floor).padStart(4, "0")}`}</span>
      </div>
      <div style={{ position: "absolute", left: pad, top: portrait ? 210 : 140, padding: panel ? "18px 22px" : 0, background: panel ? "rgba(239,233,222,0.82)" : "transparent", backdropFilter: panel ? "blur(6px)" : undefined, borderRadius: 4 }}>
        {L("Thousands walk past.", 0.5, 4.2, big * 0.6)}
        {L("Most never stop.", 4.4, 8.4, big * 0.6, LK.violet)}
        {L("Give them a reason", 9.6, 13.4, big * 0.6)}
        {L("to turn around.", 10.0, 13.4, big * 0.6, LK.violet)}
        {L("They came for a moment.", 40.2, 43.8, big * 0.52)}
        {L("They left with the brand.", 41.2, 43.8, big * 0.52, LK.violet)}
      </div>
      {chap && t < 40 && (
        <div style={{ position: "absolute", left: pad, bottom: portrait ? 170 : 120 }}>
          {L(`${chap[0]} ${chap[1]}`, chap[3] + 0.2, chap[3] + 5.6, big)}
          <div style={{ fontFamily: MONO, fontSize: portrait ? 22 : 20, letterSpacing: 1, color: LK.ink, marginTop: 10, opacity: expoOut(pr(t, chap[3] + 0.6, chap[3] + 1.1)) * (1 - pr(t, chap[3] + 5.6, chap[3] + 5.9)), background: "rgba(239,233,222,0.8)", padding: "6px 10px", display: "inline-block" }}>{chap[2]}</div>
        </div>
      )}
      <div style={{ position: "absolute", left: pad, right: pad, bottom: pad, display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div style={{ display: "flex", gap: 22, fontFamily: MONO, fontSize: 17, letterSpacing: 2 }}>
          {chapters.map(([n, w]) => (
            <span key={w} style={{ color: chap && chap[1] === w ? LK.violet : LK.ink, opacity: chap && chap[1] === w ? 1 : 0.4, fontWeight: 700 }}>{`${n} ${w}`}</span>
          ))}
        </div>
        <div style={{ width: portrait ? 220 : 380, height: 3, background: "rgba(23,17,43,0.15)" }}>
          <div style={{ height: 3, width: `${cl(t / SIM_S) * 100}%`, background: LK.violet }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Scene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const sim = useSim();
  const t = frame / fps;
  const portrait = H > W;
  if (!sim) return null;
  return (
    <AbsoluteFill style={{ background: CREAM }}>
      <ThreeCanvas width={W} height={H} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace }}>
        <World sim={sim} t={t} portrait={portrait} />
      </ThreeCanvas>
      <Hud t={t} sim={sim} portrait={portrait} />
      <AbsoluteFill style={{ background: CREAM, opacity: 1 - pr(t, 0, 0.5) }} />
    </AbsoluteFill>
  );
};

/** film 4's own ending: the mark the crowd made becomes the lockup */
const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ background: CREAM, opacity: smooth(pr(t, 0, 0.6)) }}>
      <Lockup p={pr(t, 0.3, 3.4)} W={W} H={H} tagline="BRAND ACTIVATIONS" />
    </AbsoluteFill>
  );
};

export const CrowdV2: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: CREAM }}>
      <Sequence durationInFrames={Math.round((SIM_S + 0.6) * fps)}>
        <Scene />
      </Sequence>
      <Sequence from={Math.round(SIM_S * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/crowd2_score.wav")} />}
    </AbsoluteFill>
  );
};
