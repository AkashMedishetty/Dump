import React, { useMemo } from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { Lockup, LK } from "../Lockup";

/** Film 3 — A venue that grows (Conferences & PCO). R23 growth × R3 voxels, in real 3D: a congress's moving parts
 *  collapse into the dot; a venue grows out of it by rules (floor → halls → seats & stages → desks, signage, posters);
 *  one delegate's journey traces through it; its own ending. 37.5 s + 8 s at 30 fps. */
export const VENUE_FPS = 30;
const MAIN = 37.5;
const END = 8;
export const VENUE_FRAMES = Math.round((MAIN + END) * VENUE_FPS);
const AV = '"Avenir Next", Avenir, sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';
const CREAM = "#efe9de";
const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const smooth = (x: number) => x * x * (3 - 2 * x);
const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const backOut = (x: number, s = 1.6) => (x <= 0 ? 0 : 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2));
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
type V3 = [number, number, number];
const mixV = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

// ── the venue plan (metres): a 48 × 32 floor, three halls along the back, a foyer in front
const TILE = 2;
const NX = 24;
const NZ = 16;
const HALLS = [
  { x0: -24, x1: -8, z0: -16, z1: 2, name: "HALL A" },
  { x0: -8, x1: 8, z0: -16, z1: 2, name: "HALL B" },
  { x0: 8, x1: 24, z0: -16, z1: 2, name: "HALL C" },
];
// the delegate's journey: entrance → registration → hall A seat → poster wall → exit
const PATH: V3[] = [
  [0, 0.15, 17], [0, 0.15, 11], [-6, 0.15, 8.5], [-10, 0.15, 6], [-14, 0.15, 3], [-16, 0.15, -4], [-16, 0.15, -8],
  [-16, 0.15, -4], [-10, 0.15, 4], [10, 0.15, 6], [16, 0.15, 9], [18, 0.15, 14], [18, 0.15, 17],
];
const STOPS = [
  { at: 1, label: "INVITE", t: 26.4 },
  { at: 2, label: "BADGE", t: 27.4 },
  { at: 6, label: "SESSION", t: 29.0 },
  { at: 9, label: "ABSTRACT", t: 30.3 },
  { at: 12, label: "CERTIFICATE", t: 31.6 },
];
const pathAt = (u: number): V3 => {
  const f = cl(u) * (PATH.length - 1);
  const i = Math.min(PATH.length - 2, Math.floor(f));
  return mixV(PATH[i], PATH[i + 1], f - i);
};

const PARTS = ["DELEGATES", "ABSTRACTS", "HALLS", "BADGES", "FACULTY", "CME POINTS", "SPONSORS", "CERTIFICATES", "PROGRAMME", "TRAVEL", "QUIZZES", "PAYMENTS"];

function label(text: string, bg: string, fg: string, w = 512, h = 160) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const g = c.getContext("2d")!;
  g.fillStyle = bg;
  g.fillRect(0, 0, w, h);
  g.fillStyle = fg;
  g.font = `700 ${h * 0.34}px ${AV}`;
  g.textBaseline = "middle";
  g.fillText(text, w * 0.08, h * 0.54);
  const tex = new THREE.CanvasTexture(c);
  tex.anisotropy = 8;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const CameraRig: React.FC<{ pos: V3; tgt: V3; fov: number }> = ({ pos, tgt, fov }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.position.set(...pos);
  camera.fov = fov;
  camera.near = 0.2;
  camera.far = 500;
  camera.lookAt(...tgt);
  camera.updateProjectionMatrix();
  return null;
};

function cameraAt(t: number, portrait: boolean) {
  const keys: { t: number; pos: V3; tgt: V3; fov: number }[] = [
    { t: 0, pos: [0, 26, 22], tgt: [0, 2, 0], fov: 40 },
    { t: 6, pos: [0, 20, 16], tgt: [0, 0, 0], fov: 40 },
    { t: 10, pos: [10, 34, 30], tgt: [0, 0, 0], fov: 36 },
    { t: 18, pos: [-26, 26, 30], tgt: [0, 0, -2], fov: 38 },
    { t: 25, pos: [8, 24, 30], tgt: [0, 0, 2], fov: 38 },
    { t: 31.5, pos: [-12, 30, 34], tgt: [0, 0, 0], fov: 40 },
    { t: 37.5, pos: [0, 64, 6], tgt: [0, 0, 0], fov: 40 },
  ];
  let i = 0;
  while (i < keys.length - 2 && t > keys[i + 1].t) i++;
  const k = smooth(pr(t, keys[i].t, keys[i + 1].t));
  return { pos: mixV(keys[i].pos, keys[i + 1].pos, k), tgt: mixV(keys[i].tgt, keys[i + 1].tgt, k), fov: (keys[i].fov + (keys[i + 1].fov - keys[i].fov) * k) * (portrait ? 1.55 : 1) };
}

const World: React.FC<{ t: number; portrait: boolean }> = ({ t, portrait }) => {
  const mats = useMemo(
    () => ({
      tile: new THREE.MeshStandardMaterial({ color: "#f6f2ea", roughness: 0.6 }),
      wall: new THREE.MeshStandardMaterial({ color: "#fbf9f5", roughness: 0.45 }),
      seat: new THREE.MeshStandardMaterial({ color: "#3a3346", roughness: 0.6 }),
      violet: new THREE.MeshPhysicalMaterial({ color: LK.violet, roughness: 0.25, clearcoat: 1 }),
      ink: new THREE.MeshStandardMaterial({ color: LK.ink, roughness: 0.5 }),
      lilac: new THREE.MeshStandardMaterial({ color: "#cfc2ff", roughness: 0.5, emissive: "#b49cff", emissiveIntensity: 0.25 }),
    }),
    [],
  );
  const tiles = useMemo(() => {
    const m = new THREE.InstancedMesh(new THREE.BoxGeometry(TILE * 0.96, 0.3, TILE * 0.96), mats.tile, NX * NZ);
    m.receiveShadow = true;
    m.castShadow = true;
    return m;
  }, [mats]);
  const seats = useMemo(() => {
    const list: V3[] = [];
    HALLS.forEach((h) => {
      for (let r = 0; r < 7; r++) for (let c = 0; c < 10; c++) list.push([h.x0 + 3 + c * 1.1, 0.5, h.z1 - 3.5 - r * 1.4]);
    });
    const m = new THREE.InstancedMesh(new THREE.BoxGeometry(0.7, 0.7, 0.7), mats.seat, list.length);
    m.castShadow = true;
    return { m, list };
  }, [mats]);
  const cards = useMemo(() => PARTS.map((p, i) => new THREE.MeshStandardMaterial({ map: label(p, i % 3 === 0 ? LK.violet : "#ffffff", i % 3 === 0 ? "#ffffff" : LK.ink), roughness: 0.6 })), []);
  const hallLabels = useMemo(() => HALLS.map((h) => new THREE.MeshStandardMaterial({ map: label(h.name, LK.ink, "#ffffff", 512, 128), roughness: 0.5 })), []);
  const stopLabels = useMemo(() => STOPS.map((s) => new THREE.MeshBasicMaterial({ map: label(s.label, LK.violet, "#ffffff", 512, 128) })), []);

  const dummy = new THREE.Object3D();
  // floor tiles rise outward from the dot (10–14 s)
  for (let ix = 0; ix < NX; ix++) {
    for (let iz = 0; iz < NZ; iz++) {
      const x = -24 + TILE / 2 + ix * TILE;
      const z = -16 + TILE / 2 + iz * TILE;
      const d = Math.hypot(x, z) / 29;
      const g = backOut(pr(t, 10 + d * 3.2, 10.6 + d * 3.2));
      dummy.position.set(x, -0.15 + (g - 1) * 2, z);
      dummy.scale.set(Math.max(0.001, g), 1, Math.max(0.001, g));
      dummy.updateMatrix();
      tiles.setMatrixAt(ix * NZ + iz, dummy.matrix);
    }
  }
  tiles.instanceMatrix.needsUpdate = true;
  // seats pop in, row by row (18–22 s)
  seats.list.forEach((p, i) => {
    const row = Math.floor((i % 70) / 10);
    const hall = Math.floor(i / 70);
    const g = backOut(pr(t, 18 + hall * 0.4 + row * 0.25 + (i % 10) * 0.02, 18.5 + hall * 0.4 + row * 0.25 + (i % 10) * 0.02));
    dummy.position.set(p[0], 0.35 * g, p[2]);
    dummy.scale.setScalar(Math.max(0.001, g));
    dummy.updateMatrix();
    seats.m.setMatrixAt(i, dummy.matrix);
  });
  seats.m.instanceMatrix.needsUpdate = true;

  const cam = cameraAt(t, portrait);
  const wallH = 2.6 * expoOut(pr(t, 14, 16.5));
  const dotY = t < 10 ? 0.8 : 0.8 - 2 * pr(t, 10, 10.6);
  const collapse = smooth(pr(t, 5.6, 7.4));
  const walk = pr(t, 26, 32);
  const dp = pathAt(walk);
  const trace = Math.floor(cl(walk) * 120);
  const lineGeo = useMemo(() => new THREE.BufferGeometry(), []);
  const traceLine = useMemo(() => new THREE.Line(lineGeo, new THREE.LineBasicMaterial({ color: LK.violet })), [lineGeo]);
  const pts: THREE.Vector3[] = [];
  for (let k = 0; k <= trace; k++) {
    const p = pathAt(k / 120);
    pts.push(new THREE.Vector3(p[0], 0.2, p[2]));
  }
  if (pts.length > 1) lineGeo.setFromPoints(pts);
  return (
    <>
      <color attach="background" args={[CREAM]} />
      <fog attach="fog" args={[CREAM, 80, 200]} />
      <CameraRig pos={cam.pos} tgt={cam.tgt} fov={cam.fov} />
      <hemisphereLight args={["#fff8ee", "#d6cce8", 0.85]} />
      <directionalLight position={[-40, 60, 30]} intensity={2.4} color="#fff0dc" castShadow shadow-mapSize-width={4096} shadow-mapSize-height={4096} shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={40} shadow-camera-bottom={-40} shadow-bias={-0.0004} shadow-normalBias={0.03} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.32, 0]} receiveShadow>
        <planeGeometry args={[400, 400]} />
        <meshStandardMaterial color={CREAM} roughness={0.95} />
      </mesh>
      {/* the problem: the parts of a congress, flying */}
      {t < 7.6 &&
        PARTS.map((p, i) => {
          const a = backOut(pr(t, 0.2 + i * 0.18, 0.7 + i * 0.18), 1.3);
          const ang = i * 2.399 + t * 0.35;
          const r = (5 + rnd(i) * 9) * (1 - collapse);
          return (
            <mesh key={p} position={[Math.cos(ang) * r, (3 + rnd(i + 5) * 6) * (1 - collapse) + 0.8, Math.sin(ang) * r]} rotation={[(rnd(i) - 0.5) * 1.6 + t * 0.4, ang, (rnd(i + 3) - 0.5) * 0.8]} scale={1.7 * a * (1 - collapse * 0.95)} castShadow material={cards[i]}>
              <boxGeometry args={[3.2, 1, 0.06]} />
            </mesh>
          );
        })}
      {/* the dot */}
      {t < 11 && (
        <mesh position={[0, dotY, 0]} castShadow material={mats.violet} scale={t < 5.6 ? 0.001 : backOut(pr(t, 6.8, 7.6), 2)}>
          <sphereGeometry args={[0.8, 48, 24]} />
        </mesh>
      )}
      <primitive object={tiles} />
      {/* halls: low walls extrude (14–16.5 s), each with a stage + LED panel and a label */}
      {HALLS.map((h, i) => {
        const w = h.x1 - h.x0;
        const d = h.z1 - h.z0;
        const st = backOut(pr(t, 20 + i * 0.3, 20.8 + i * 0.3));
        return (
          <group key={h.name}>
            {wallH > 0.01 && (
              <>
                <mesh position={[(h.x0 + h.x1) / 2, wallH / 2, h.z0]} castShadow receiveShadow material={mats.wall}>
                  <boxGeometry args={[w, wallH, 0.3]} />
                </mesh>
                <mesh position={[h.x0 + 0.15, wallH / 2, (h.z0 + h.z1) / 2]} castShadow receiveShadow material={mats.wall}>
                  <boxGeometry args={[0.3, wallH, d]} />
                </mesh>
                <mesh position={[h.x0 + w * 0.2, wallH / 2, h.z1]} castShadow receiveShadow material={mats.wall}>
                  <boxGeometry args={[w * 0.4, wallH, 0.3]} />
                </mesh>
                <mesh position={[h.x1 - w * 0.2, wallH / 2, h.z1]} castShadow receiveShadow material={mats.wall}>
                  <boxGeometry args={[w * 0.4, wallH, 0.3]} />
                </mesh>
              </>
            )}
            {st > 0.01 && (
              <group scale={[1, Math.max(0.001, st), 1]}>
                <mesh position={[(h.x0 + h.x1) / 2, 0.4, h.z0 + 2]} castShadow material={mats.ink}>
                  <boxGeometry args={[w * 0.6, 0.8, 3]} />
                </mesh>
                <mesh position={[(h.x0 + h.x1) / 2, 2.2, h.z0 + 0.6]} material={i === 0 && t > 28.5 && t < 30 ? mats.lilac : mats.violet}>
                  <boxGeometry args={[w * 0.5, 2.4, 0.2]} />
                </mesh>
              </group>
            )}
            {wallH > 2 && (
              <mesh position={[(h.x0 + h.x1) / 2, 3.4, h.z1 + 0.2]} material={hallLabels[i]} scale={expoOut(pr(t, 16, 16.6))}>
                <planeGeometry args={[4, 1]} />
              </mesh>
            )}
          </group>
        );
      })}
      <primitive object={seats.m} />
      {/* foyer: registration desks, signage pylons, poster boards (22–26 s) */}
      {[-6, -2, 2].map((x, i) => {
        const g = backOut(pr(t, 22 + i * 0.2, 22.6 + i * 0.2));
        return (
          <mesh key={`desk${i}`} position={[x - 4, 0.55 * g, 8.5]} scale={g > 0 ? [1, g, 1] : [0.001, 0.001, 0.001]} castShadow material={i === 1 ? mats.violet : mats.ink}>
            <boxGeometry args={[3, 1.1, 1]} />
          </mesh>
        );
      })}
      {[-12, 0, 12].map((x, i) => {
        const g = backOut(pr(t, 23 + i * 0.25, 23.6 + i * 0.25));
        return (
          <mesh key={`sign${i}`} position={[x, 1.6 * g, 12]} scale={g > 0 ? [1, g, 1] : [0.001, 0.001, 0.001]} castShadow material={mats.violet}>
            <boxGeometry args={[0.6, 3.2, 1.6]} />
          </mesh>
        );
      })}
      {[6, 9, 12, 15].map((x, i) => {
        const g = backOut(pr(t, 24 + i * 0.2, 24.6 + i * 0.2));
        return (
          <mesh key={`poster${i}`} position={[x, 1.2 * g, 5]} scale={g > 0 ? [1, g, 1] : [0.001, 0.001, 0.001]} castShadow material={i === 1 && t > 29.8 && t < 31 ? mats.lilac : mats.wall}>
            <boxGeometry args={[2.4, 2.4, 0.2]} />
          </mesh>
        );
      })}
      {/* the delegate: a violet figure walking the journey; a glowing trace; each stop pops a label */}
      {t > 25.8 && t < 37.6 && (
        <group position={[dp[0], 0, dp[2]]}>
          <mesh position={[0, 1.15, 0]} castShadow material={mats.violet}>
            <capsuleGeometry args={[0.3, 0.9, 6, 12]} />
          </mesh>
          <mesh position={[0, 2.05, 0]} castShadow material={mats.violet}>
            <sphereGeometry args={[0.22, 16, 12]} />
          </mesh>
        </group>
      )}
      {pts.length > 1 && <primitive object={traceLine} />}
      {pts.slice(0, -1).map((p, k) =>
        k % 3 === 0 ? (
          <mesh key={k} position={[p.x, 0.18, p.z]} rotation={[-Math.PI / 2, 0, 0]}>
            <circleGeometry args={[0.32, 16]} />
            <meshBasicMaterial color={LK.violet} />
          </mesh>
        ) : null,
      )}
      {STOPS.map((s, i) => {
        const a = backOut(pr(t, s.t, s.t + 0.4), 2);
        if (a <= 0) return null;
        const p = PATH[s.at];
        return (
          <mesh key={s.label} position={[p[0], 3.6, p[2]]} scale={a} material={stopLabels[i]} rotation={[-0.5, 0, 0]}>
            <planeGeometry args={[3.6, 0.9]} />
          </mesh>
        );
      })}
    </>
  );
};

const Hud: React.FC<{ t: number; portrait: boolean }> = ({ t, portrait }) => {
  const pad = portrait ? 56 : 64;
  const big = portrait ? 74 : 80;
  const chapters: [string, string, string, number][] = [
    ["01", "FLOOR", "Venue, layout, flow — planned first.", 10],
    ["02", "HALLS", "Every session, room and stage.", 14],
    ["03", "SEATS & STAGES", "Capacity, AV and the programme.", 18],
    ["04", "FOYER", "Registration, signage, posters.", 22],
    ["05", "DELEGATE", "Invite → badge → session → abstract → certificate.", 26],
  ];
  const chap = chapters.filter((c) => t >= c[3]).pop();
  const L = (s: string, t0: number, t1: number, size: number, color: string = LK.ink) => {
    const a = expoOut(pr(t, t0, t0 + 0.6)) * (1 - pr(t, t1, t1 + 0.35));
    if (a <= 0) return null;
    return <div style={{ fontFamily: AV, fontWeight: 700, fontSize: size, letterSpacing: -size * 0.03, lineHeight: 1.02, color, opacity: a, transform: `translateY(${(1 - a) * 22}px)` }}>{s}</div>;
  };
  return (
    <AbsoluteFill style={{ padding: pad, pointerEvents: "none" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: MONO, fontSize: 17, letterSpacing: 3, color: LK.ink }}>
        <span>PURPLEHAT — CONFERENCES & PCO</span>
        <span>{chap ? `${chap[0]} / 05` : ""}</span>
      </div>
      <div style={{ position: "absolute", left: pad, top: portrait ? 200 : 130 }}>
        {L("A congress has", 0.4, 5.4, big)}
        {L("a hundred moving parts.", 0.8, 5.4, big, LK.violet)}
        {L("One team runs", 6.4, 9.6, big)}
        {L("every one of them.", 6.8, 9.6, big, LK.violet)}
        {L("From the first invite", 32.2, 37.3, big)}
        {L("to the last certificate.", 32.6, 37.3, big, LK.violet)}
      </div>
      {chap && t < 32 && (
        <div style={{ position: "absolute", left: pad, bottom: portrait ? 170 : 110 }}>
          {L(`${chap[0]} ${chap[1]}`, chap[3] + 0.15, (chapters[chapters.indexOf(chap) + 1]?.[3] ?? 32) - 0.35, big * 1.1)}
          <div style={{ fontFamily: MONO, fontSize: portrait ? 22 : 20, color: LK.ink, marginTop: 10, background: "rgba(239,233,222,0.85)", display: "inline-block", padding: "6px 10px", opacity: expoOut(pr(t, chap[3] + 0.5, chap[3] + 1)) * (1 - pr(t, (chapters[chapters.indexOf(chap) + 1]?.[3] ?? 32) - 0.35, (chapters[chapters.indexOf(chap) + 1]?.[3] ?? 32))) }}>{chap[2]}</div>
        </div>
      )}
      <div style={{ position: "absolute", left: pad, right: pad, bottom: pad, height: 3, background: "rgba(23,17,43,0.12)" }}>
        <div style={{ height: 3, width: `${cl(t / MAIN) * 100}%`, background: LK.violet }} />
      </div>
    </AbsoluteFill>
  );
};

const Scene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  return (
    <AbsoluteFill style={{ background: CREAM }}>
      <ThreeCanvas width={W} height={H} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, outputColorSpace: THREE.SRGBColorSpace }}>
        <World t={t} portrait={portrait} />
      </ThreeCanvas>
      <Hud t={t} portrait={portrait} />
      <AbsoluteFill style={{ background: CREAM, opacity: 1 - pr(t, 0, 0.4) }} />
    </AbsoluteFill>
  );
};

/** film 3's own ending: the venue, seen from above, gives way to its plan; the plan's lines draw the lockup */
const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const draw = smooth(pr(t, 0.1, 1.6)) * (1 - smooth(pr(t, 2.6, 3.6)));
  const s = Math.min(W, H) * 0.8;
  return (
    <AbsoluteFill style={{ background: CREAM, opacity: smooth(pr(t, 0, 0.5)) }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <g transform={`translate(${W / 2 - s / 2} ${H / 2 - s / 3})`} stroke={LK.violet} strokeWidth={1.5} fill="none" opacity={draw}>
          <rect width={s} height={(s * 2) / 3} strokeDasharray={`${s * 4 * draw} ${s * 4}`} />
          {[1, 2].map((k) => (
            <line key={k} x1={(s * k) / 3} y1={0} x2={(s * k) / 3} y2={(s * 2) / 3 * 0.56} />
          ))}
          <line x1={0} y1={(s * 2) / 3 * 0.56} x2={s} y2={(s * 2) / 3 * 0.56} />
          <text x={8} y={-10} fontFamily={MONO} fontSize={16} fill={LK.violet} stroke="none">PLAN · GROUND FLOOR · HALLS A–C · FOYER</text>
        </g>
      </svg>
      <Lockup p={pr(t, 2.2, 5.4)} W={W} H={H} tagline="CONFERENCES & PCO" />
    </AbsoluteFill>
  );
};

export const Venue: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: CREAM }}>
      <Sequence durationInFrames={Math.round((MAIN + 0.5) * fps)}>
        <Scene />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/venue_score.wav")} />}
    </AbsoluteFill>
  );
};
