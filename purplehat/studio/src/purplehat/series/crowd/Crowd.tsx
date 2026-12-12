import React, { useEffect, useMemo, useState } from "react";
import { AbsoluteFill, OffthreadVideo, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";

/** Film 4 — Two thousand people (Brand activations). R3's grammar in real 3D: a simulated crowd of 2,000 maquette
 *  figures passes a booth, is drawn in, queues through four gates, plays on a floor that lights under their feet, then
 *  forms the PurpleHat four-petal mark. Problem → solution → DRAW · FLOW · PLAY · SHARE → outcome → v6. 52.5 s. */
export const CROWD_FPS = 30;
const SIM_S = 44;
export const CROWD_FRAMES = Math.round((SIM_S + 8.5) * CROWD_FPS);
const N = 2000;
const RATE = 10;
const FLOOR = 15;
const CAPS = '"Avenir Next", Avenir, sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';
const C = { cream: "#f2eee6", ink: "#1d1928", violet: "#5a2de6", lilac: "#d4c7ff" };

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const ease = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const outExpo = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const outBounce = (x: number) => {
  const n = 7.5625;
  const d = 2.75;
  if (x < 1 / d) return n * x * x;
  if (x < 2 / d) return n * (x -= 1.5 / d) * x + 0.75;
  if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + 0.9375;
  return n * (x -= 2.625 / d) * x + 0.984375;
};

type Sim = { data: Float32Array; samples: number; petal: number[] };

function useSim(): Sim | null {
  const [sim, setSim] = useState<Sim | null>(null);
  const [h] = useState(() => delayRender("crowd sim"));
  useEffect(() => {
    Promise.all([fetch(staticFile("series/crowd.bin")).then((r) => r.arrayBuffer()), fetch(staticFile("series/crowd.json")).then((r) => r.json())]).then(([b, j]) => {
      setSim({ data: new Float32Array(b), samples: j.samples, petal: j.petal });
      continueRender(h);
    });
  }, [h]);
  return sim;
}

/** agent i position at time t (linear between 10 Hz samples) + heading */
function agentAt(sim: Sim, i: number, t: number): [number, number, number] {
  const f = Math.min(sim.samples - 1.001, Math.max(0, t * RATE));
  const a = Math.floor(f);
  const k = f - a;
  const o0 = (a * N + i) * 2;
  const o1 = ((a + 1) * N + i) * 2;
  const x = sim.data[o0] + (sim.data[o1] - sim.data[o0]) * k;
  const z = sim.data[o0 + 1] + (sim.data[o1 + 1] - sim.data[o0 + 1]) * k;
  const hd = Math.atan2(sim.data[o1] - sim.data[o0], sim.data[o1 + 1] - sim.data[o0 + 1]);
  return [x, z, hd];
}

// camera path: [time, position, target, vertical fov (landscape)]
const CAM: [number, [number, number, number], [number, number, number], number][] = [
  [0, [-6, 30, 46], [4, 0, 0], 32],
  [8, [6, 24, 36], [0, 0, 0], 32],
  [13, [0, 13, 22], [0, 1, 0], 34],
  [19, [24, 22, 20], [0, 0, 0], 34],
  [25, [4, 58, 10], [0, 0, 0], 34],
  [31, [-22, 9, 22], [0, 0, 0], 36],
  [39, [0, 82, 0.5], [0, 0, 0], 34],
  [44, [0, 84, 0.5], [0, 0, 0], 34],
];

function camAt(t: number) {
  let i = 0;
  while (i < CAM.length - 2 && t > CAM[i + 1][0]) i++;
  const [t0, p0, g0, f0] = CAM[i];
  const [t1, p1, g1, f1] = CAM[i + 1];
  const k = ease(pr(t, t0, t1));
  const L = (a: number[], b: number[]) => a.map((v, j) => v + (b[j] - v) * k) as [number, number, number];
  return { pos: L(p0, p1), tgt: L(g0, g1), fov: f0 + (f1 - f0) * k };
}

const World: React.FC<{ sim: Sim; t: number; portrait: boolean }> = ({ sim, t, portrait }) => {
  const dummy = useMemo(() => new THREE.Object3D(), []);
  const ink = useMemo(() => new THREE.Color(C.ink), []);
  const violet = useMemo(() => new THREE.Color(C.violet), []);
  const tileOff = useMemo(() => new THREE.Color("#ece6da"), []);
  const tileOn = useMemo(() => new THREE.Color("#b9a6ff"), []);
  const mats = useMemo(() => ({ body: new THREE.MeshStandardMaterial({ roughness: 0.55 }), tile: new THREE.MeshStandardMaterial({ roughness: 0.6 }) }), []);
  const bodies = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.21, 0.95, 6, 12), mats.body, N);
    m.castShadow = true;
    m.setColorAt(0, new THREE.Color());
    return m;
  }, [mats]);
  const heads = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.SphereGeometry(0.13, 12, 8), mats.body, N);
    m.castShadow = true;
    m.setColorAt(0, new THREE.Color());
    return m;
  }, [mats]);
  const tiles = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.04, 1), mats.tile, 900);
    m.receiveShadow = true;
    m.setColorAt(0, new THREE.Color());
    return m;
  }, [mats]);
  const grid = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = c.height = 1024;
    const g = c.getContext("2d")!;
    g.fillStyle = C.cream;
    g.fillRect(0, 0, 1024, 1024);
    g.strokeStyle = "rgba(29,25,40,0.08)";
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
    tex.repeat.set(2, 2);
    tex.anisotropy = 8;
    return tex;
  }, []);
  // per-frame placement, done during render so it is in place before ThreeCanvas draws the frame
  const occ = new Uint8Array(30 * 30);
  const accent = t > 33 ? outExpo(pr(t, 33, 36)) : 0;
  const col = new THREE.Color();
  for (let i = 0; i < N; i++) {
    const [x, z, hd] = agentAt(sim, i, t);
    dummy.position.set(x, 0.8, z);
    dummy.rotation.set(0, hd, 0);
    dummy.scale.set(1, 1, 1);
    dummy.updateMatrix();
    bodies.setMatrixAt(i, dummy.matrix);
    dummy.position.set(x, 1.62, z);
    dummy.updateMatrix();
    heads.setMatrixAt(i, dummy.matrix);
    col.copy(ink);
    if (sim.petal[i] && accent > 0) col.lerp(violet, accent);
    bodies.setColorAt(i, col);
    heads.setColorAt(i, col);
    if (Math.abs(x) < FLOOR && Math.abs(z) < FLOOR) occ[Math.floor(z + FLOOR) * 30 + Math.floor(x + FLOOR)] = 1;
  }
  bodies.instanceMatrix.needsUpdate = true;
  heads.instanceMatrix.needsUpdate = true;
  bodies.instanceColor!.needsUpdate = true;
  heads.instanceColor!.needsUpdate = true;
  const lit = t > 24 && t < 41;
  for (let k = 0; k < 900; k++) {
    const on = lit && occ[k] === 1;
    dummy.position.set((k % 30) - FLOOR + 0.5, on ? 0.06 : 0.03, Math.floor(k / 30) - FLOOR + 0.5);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(0.94, on ? 1.6 : 1, 0.94);
    dummy.updateMatrix();
    tiles.setMatrixAt(k, dummy.matrix);
    tiles.setColorAt(k, on ? tileOn : tileOff);
  }
  tiles.instanceMatrix.needsUpdate = true;
  tiles.instanceColor!.needsUpdate = true;
  const cam = camAt(t);
  const drop = outBounce(pr(t, 8.4, 9.6));
  const pulse = pr(t, 9.4, 12.5);
  return (
    <>
      <color attach="background" args={[C.cream]} />
      <fog attach="fog" args={[C.cream, 70, 160]} />
      <CameraRig pos={cam.pos} tgt={cam.tgt} fov={portrait ? cam.fov * 1.55 : cam.fov} />
      <hemisphereLight args={["#fffaf2", "#d8cfe8", 0.9]} />
      <directionalLight
        position={[-30, 50, 24]}
        intensity={2.2}
        color="#fff3e2"
        castShadow
        shadow-mapSize-width={4096}
        shadow-mapSize-height={4096}
        shadow-camera-left={-60}
        shadow-camera-right={60}
        shadow-camera-top={60}
        shadow-camera-bottom={-60}
        shadow-bias={-0.0004}
        shadow-radius={3}
      />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[240, 240]} />
        <meshStandardMaterial map={grid} roughness={0.95} />
      </mesh>
      <primitive object={tiles} />
      <mesh position={[0, 0.3, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[4, 4, 0.6, 96]} />
        <meshStandardMaterial color="#ffffff" roughness={0.25} metalness={0.05} />
      </mesh>
      <mesh position={[0, 0.6 + 1.4 + (1 - drop) * 30, 0]} castShadow>
        <sphereGeometry args={[1.4, 64, 32]} />
        <meshPhysicalMaterial color={C.violet} roughness={0.18} clearcoat={1} clearcoatRoughness={0.1} />
      </mesh>
      {pulse > 0 && pulse < 1 && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.05, 0]}>
          <ringGeometry args={[4 + pulse * 30, 4.6 + pulse * 30, 128]} />
          <meshBasicMaterial color={C.violet} transparent opacity={0.6 * (1 - pulse)} />
        </mesh>
      )}
      <primitive object={bodies} />
      <primitive object={heads} />
    </>
  );
};

const CameraRig: React.FC<{ pos: number[]; tgt: number[]; fov: number }> = ({ pos, tgt, fov }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.position.set(pos[0], pos[1], pos[2]);
  camera.fov = fov;
  camera.near = 0.5;
  camera.far = 400;
  camera.lookAt(tgt[0], tgt[1], tgt[2]);
  camera.updateProjectionMatrix();
  return null;
};

/** R3's Swiss layer: corner labels, chapter list, a live count from the sim, a progress bar, one big word per chapter */
const Hud: React.FC<{ t: number; sim: Sim; portrait: boolean }> = ({ t, sim, portrait }) => {
  const chapters = [
    ["01", "DRAW", 14],
    ["02", "FLOW", 20],
    ["03", "PLAY", 26],
    ["04", "SHARE", 32],
  ] as const;
  let count = 0;
  for (let i = 0; i < N; i += 1) {
    const [x, z] = agentAt(sim, i, t);
    if (Math.hypot(x, z) < 27) count++;
  }
  const pad = portrait ? 56 : 64;
  const big = portrait ? 150 : 170;
  const line = (s: string, t0: number, t1: number, size: number, style: React.CSSProperties = {}) => {
    const a = outExpo(pr(t, t0, t0 + 0.5)) * (1 - pr(t, t1, t1 + 0.3));
    if (a <= 0) return null;
    return <div style={{ fontFamily: CAPS, fontWeight: 700, fontSize: size, letterSpacing: -size * 0.03, lineHeight: 0.95, color: C.ink, opacity: a, transform: `translateY(${(1 - a) * 30}px)`, ...style }}>{s}</div>;
  };
  const chap = chapters.filter(([, , at]) => t >= at).pop();
  return (
    <AbsoluteFill style={{ padding: pad, pointerEvents: "none" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: MONO, fontSize: 18, letterSpacing: 3, color: C.ink }}>
        <span>PURPLEHAT — BRAND ACTIVATIONS</span>
        <span>{`AT THE BOOTH ${String(count).padStart(4, "0")}`}</span>
      </div>
      <div style={{ position: "absolute", left: pad, top: portrait ? 260 : 150, maxWidth: portrait ? 900 : 1100 }}>
        {line("THOUSANDS", 0.6, 3.6, big)}
        {line("WALK PAST.", 1.2, 3.6, big)}
        {line("MOST NEVER", 4.2, 7.6, big)}
        {line("STOP.", 4.7, 7.6, big, { color: C.violet })}
        {line("GIVE THEM", 9.8, 13.5, big)}
        {line("A REASON.", 10.3, 13.5, big, { color: C.violet })}
        {chapters.map(([n, w, at]) => (
          <React.Fragment key={w}>{line(w + ".", at + 0.3, at + 3.2, big * 1.25, { color: w === "SHARE" ? C.violet : C.ink })}</React.Fragment>
        ))}
        {line("THEY CAME FOR", 40.2, 44, big * 0.7)}
        {line("A MOMENT.", 40.5, 44, big * 0.7)}
        {line("THEY LEFT WITH", 41.6, 44, big * 0.7)}
        {line("THE BRAND.", 41.9, 44, big * 0.7, { color: C.violet })}
      </div>
      <div style={{ position: "absolute", left: pad, right: pad, bottom: pad, display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div style={{ display: "flex", gap: 22, fontFamily: MONO, fontSize: 18, letterSpacing: 2 }}>
          {chapters.map(([n, w]) => (
            <span key={w} style={{ color: chap && chap[1] === w ? C.violet : C.ink, opacity: chap && chap[1] === w ? 1 : 0.4, fontWeight: 700 }}>{`${n} ${w}`}</span>
          ))}
        </div>
        <div style={{ width: portrait ? 260 : 420 }}>
          <div style={{ fontFamily: MONO, fontSize: 14, letterSpacing: 2, color: C.ink, opacity: 0.6, textAlign: "right", marginBottom: 8 }}>SIMULATION · 2,000 GUESTS · 1 BOOTH</div>
          <div style={{ height: 3, background: "rgba(29,25,40,0.15)" }}>
            <div style={{ height: 3, width: `${cl(t / SIM_S) * 100}%`, background: C.violet }} />
          </div>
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
    <AbsoluteFill style={{ background: C.cream }}>
      <ThreeCanvas width={W} height={H} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace }}>
        <World sim={sim} t={t} portrait={portrait} />
      </ThreeCanvas>
      <Hud t={t} sim={sim} portrait={portrait} />
      <AbsoluteFill style={{ background: C.cream, opacity: 1 - pr(t, 0, 0.4) }} />
    </AbsoluteFill>
  );
};

export const Crowd: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps, width: W, height: H } = useVideoConfig();
  const f = H > W ? "portrait" : "landscape";
  return (
    <AbsoluteFill style={{ background: C.cream }}>
      <Sequence durationInFrames={Math.round(SIM_S * fps)}>
        <Scene />
      </Sequence>
      <Sequence from={Math.round(SIM_S * fps)}>
        <OffthreadVideo src={staticFile(`r32/v6_${f}.mp4`)} muted style={{ width: "100%", height: "100%" }} />
      </Sequence>
      {!muted && <Audio src={staticFile("series/crowd_score.wav")} />}
    </AbsoluteFill>
  );
};
