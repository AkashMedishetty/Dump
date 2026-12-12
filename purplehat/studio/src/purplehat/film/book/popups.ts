import * as THREE from "three";
import { cutCard, type Fonts } from "./textures";
import { paperMaterial } from "./world";
import { beamGeometry, beamMaterial, buildLayers, crowd, noShadow, type Card } from "./layers";
import { clamp, ease, kelvin, lerp, rng, smoothstep } from "./util";
import { drawPhe, PHE } from "./phe";

/** A pop-up standing on one right page. Group origin = the page top at the book's centre line. */
export type Popup = {
  group: THREE.Group;
  /** 0 flat → 1 standing */
  rise: (q: number) => void;
  /** the pop-up's own story: a, b ∈ 0–1, t in seconds (for idle life) */
  act: (a: number, b: number, t: number) => void;
};

// Brand violet #2A0D6E. As a light/emissive colour it is scaled up so it carries the same energy the old violet did;
// the pale tint is the brand violet lifted toward Warm White #F4F1EB (lighting, not print).
const VIOLET = new THREE.Color(0x2a0d6e).multiplyScalar(5);
const LILAC = new THREE.Color(0x2a0d6e).multiplyScalar(5).lerp(new THREE.Color(0xf4f1eb), 0.6);
const CX = 0.8;

/** Canvas point on a card (cm, y down) → the card pivot's local space. */
const onCard = (card: Card, x: number, y: number, z = 0) => new THREE.Vector3(x - card.w / 2, card.h - y, z);

// ─────────────────────────────────────────────────────────── the v6 mark as a Path2D (unit: tile size A = 1)
/** Four tiles turned 45°, outer and inner corners rounded to petals; tile 1 is the lilac accent. */
export function markPath(A: number, gap: number) {
  const tile = (x: number, y: number, s: number, r: number[]) => {
    const [tl, tr, br, bl] = r;
    const p = new Path2D();
    p.moveTo(x + tl, y);
    p.lineTo(x + s - tr, y);
    p.arcTo(x + s, y, x + s, y + tr, tr);
    p.lineTo(x + s, y + s - br);
    p.arcTo(x + s, y + s, x + s - br, y + s, br);
    p.lineTo(x + bl, y + s);
    p.arcTo(x, y + s, x, y + s - bl, bl);
    p.lineTo(x, y + tl);
    p.arcTo(x, y, x + tl, y, tl);
    p.closePath();
    return p;
  };
  const T = [
    { sx: -1, sy: -1, r: [A, 0, A, 0] },
    { sx: 1, sy: -1, r: [0, A, 0, A] },
    { sx: 1, sy: 1, r: [A, 0, A, 0] },
    { sx: -1, sy: 1, r: [0, A, 0, A] },
  ];
  return T.map((t) => tile(t.sx < 0 ? -A - gap / 2 : gap / 2, t.sy < 0 ? -A - gap / 2 : gap / 2, A, t.r));
}

// ─────────────────────────────────────────────────────────── MICE: the paper globe
export function buildGlobe(fonts: Fonts, anisotropy: number): Popup {
  const R = 5.6;
  const N = 8;
  const C = new THREE.Vector3(CX, 1.2 + R, -2.4);
  const cards: Card[] = [
    {
      name: "skyline · Hyderabad",
      z: -9.2,
      w: 25,
      h: 4.2,
      draw: (c) => {
        c.fillStyle = "#fff";
        const r = rng(5);
        c.fillRect(0.4, 3.6, 24.2, 0.6);
        // generic towers
        for (let x = 0.6; x < 24.4; x += 0.9 + r() * 0.8) {
          const w = 0.6 + r() * 0.9;
          const h = 1.2 + r() * 2.2;
          if (x > 9.2 && x < 15.8) continue;
          c.fillRect(x, 4.0 - h, w, h);
        }
        // Charminar: four minarets, a double arcade, a cornice
        const m = 12.5;
        c.fillRect(m - 2.3, 1.7, 4.6, 2.4);
        for (const dx of [-2.3, -1.6, 1.6, 2.3]) {
          c.fillRect(m + dx - 0.18, 0.2, 0.36, 3.9);
          c.beginPath();
          c.ellipse(m + dx, 0.2, 0.26, 0.34, 0, 0, Math.PI * 2);
          c.fill();
        }
        c.fillRect(m - 2.6, 1.55, 5.2, 0.2);
        c.globalCompositeOperation = "destination-out";
        c.beginPath();
        c.moveTo(m - 0.9, 4.1);
        c.lineTo(m - 0.9, 2.8);
        c.quadraticCurveTo(m, 2.0, m + 0.9, 2.8);
        c.lineTo(m + 0.9, 4.1);
        c.fill();
        for (const dx of [-1.35, 1.35]) {
          c.beginPath();
          c.arc(m + dx, 2.3, 0.22, Math.PI, 0);
          c.lineTo(m + dx + 0.22, 2.6);
          c.lineTo(m + dx - 0.22, 2.6);
          c.fill();
        }
        // windows in the towers
        for (let i = 0; i < 90; i++) c.fillRect(0.8 + r() * 23.4, 1.2 + r() * 2.3, 0.08, 0.12);
        c.globalCompositeOperation = "source-over";
      },
    },
    {
      name: "travellers",
      z: 6.4,
      w: 24,
      h: 3.4,
      ppc: 110,
      draw: (c) => crowd(c, { x0: 1.2, x1: 22.8, yb: 3.2, H: 2.7, pitch: 1.35, seed: 17, props: ["suitcase", "suitcase", "tote", "phone", "suitcase", "backpack"] }),
    },
  ];
  const layers = buildLayers(cards, fonts, anisotropy);

  // the globe: N discs of laser-cut card sharing a vertical axis, fanning into a sphere
  const discTex = cutCard(R * 2, R * 2, (c) => {
    c.fillStyle = "#fff";
    c.beginPath();
    c.arc(R, R, R, 0, Math.PI * 2);
    c.fill();
    c.globalCompositeOperation = "destination-out";
    // latitude slots: straight chords, a solid rim and a solid spine
    for (let y = -R + 0.55; y < R - 0.5; y += 0.5) {
      const half = Math.sqrt(Math.max(0, R * R - y * y)) - 0.32;
      if (half < 0.6) continue;
      c.beginPath();
      c.roundRect(R - half, R + y - 0.1, half - 0.2, 0.2, 0.1);
      c.roundRect(R + 0.2, R + y - 0.1, half - 0.2, 0.2, 0.1);
      c.fill();
    }
    c.globalCompositeOperation = "source-over";
  }, 90);
  discTex.anisotropy = anisotropy;
  const discMat = paperMaterial({ map: discTex, alphaTest: 0.5, side: THREE.DoubleSide, translucency: 0.7 });
  const discDepth = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: discTex, alphaTest: 0.5 });
  const discGeo = new THREE.PlaneGeometry(R * 2, R * 2);
  // riser: hinged on the page at the globe's foot; the globe lies flat toward the reader until it stands
  const riser = new THREE.Group();
  riser.position.set(C.x, 0.02 + 0.06, C.z);
  const spin = new THREE.Group();
  spin.position.set(0, C.y, 0);
  riser.add(spin);
  const discs: THREE.Mesh[] = [];
  for (let k = 0; k < N; k++) {
    const m = new THREE.Mesh(discGeo, discMat);
    m.customDepthMaterial = discDepth;
    m.castShadow = m.receiveShadow = true;
    spin.add(m);
    discs.push(m);
  }
  // a rolled-card stand under the globe
  const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.7, 1.25, 28, 1, true), paperMaterial({ side: THREE.DoubleSide, translucency: 0.3 }));
  stand.position.set(0, 0.6, 0);
  riser.add(stand);
  layers.group.add(riser);

  // flight threads: violet thread from Hyderabad over the globe, a paper plane at the head
  const threadMat = new THREE.MeshStandardMaterial({ color: VIOLET, roughness: 0.55, emissive: VIOLET, emissiveIntensity: 0.25 });
  const sph = (lat: number, lon: number, r = R + 0.08) =>
    new THREE.Vector3(Math.cos(lat) * Math.sin(lon) * r, Math.sin(lat) * r, Math.cos(lat) * Math.cos(lon) * r);
  const HYD: [number, number] = [0.3, 0.35];
  const DEST: [number, number, number][] = [
    [0.33, -0.45, 0.42], // west
    [0.72, 1.15, 0.5], // north-east
    [-0.25, 1.35, 0.4], // south-east
  ];
  const threads = DEST.map(([la, lo, lift]) => {
    const a = sph(HYD[0], HYD[1]);
    const b = sph(la, lo);
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 48; i++) {
      const u = i / 48;
      const p = new THREE.Vector3().copy(a).lerp(b, u).normalize();
      pts.push(p.multiplyScalar((R + 0.08) * (1 + lift * Math.sin(Math.PI * u))));
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const geo = new THREE.TubeGeometry(curve, 96, 0.035, 6, false);
    const mesh = new THREE.Mesh(geo, threadMat);
    mesh.castShadow = true;
    spin.add(mesh);
    return { curve, geo, mesh, count: geo.index!.count };
  });
  // Hyderabad: a violet card flag on a pin
  const pin = new THREE.Group();
  const flagTex = cutCard(1.4, 0.9, (c) => {
    c.fillStyle = "#fff";
    c.beginPath();
    c.moveTo(0, 0);
    c.lineTo(1.4, 0.45);
    c.lineTo(0, 0.9);
    c.fill();
  }, 80);
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.9), paperMaterial({ map: flagTex, alphaTest: 0.5, side: THREE.DoubleSide, color: 0x2a0d6e, translucency: 0.3 }));
  flag.position.set(0.7, 1.35, 0);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.8, 6), new THREE.MeshStandardMaterial({ color: 0x9a9aa0, metalness: 1, roughness: 0.3 }));
  pole.position.y = 0.9;
  pin.add(flag, pole);
  const hp = sph(HYD[0], HYD[1], R);
  pin.position.copy(hp);
  pin.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), hp.clone().normalize());
  spin.add(pin);
  // paper planes (three triangles, a folded dart)
  const planeGeo = new THREE.BufferGeometry();
  planeGeo.setAttribute(
    "position",
    new THREE.Float32BufferAttribute([0, 0, 0.9, -0.5, 0.05, -0.4, 0, 0, -0.3, 0, 0, 0.9, 0, 0, -0.3, 0.5, 0.05, -0.4, 0, 0, 0.9, 0, -0.18, -0.3, 0, 0, -0.3], 3),
  );
  planeGeo.computeVertexNormals();
  const planeMat = paperMaterial({ side: THREE.DoubleSide, translucency: 0.4 });
  const planes = threads.map(() => {
    const m = new THREE.Mesh(planeGeo, planeMat);
    m.castShadow = true;
    spin.add(m);
    return m;
  });
  const up = new THREE.Vector3();
  const tan = new THREE.Vector3();
  const pos = new THREE.Vector3();
  const look = new THREE.Matrix4();

  const rise = (q: number) => {
    layers.rise(q);
    const s = clamp((q - 0.12) / 0.6);
    riser.rotation.x = lerp(Math.PI / 2 - 0.003, 0, ease.outBack(s, 1.2));
    riser.visible = q > 0.0005;
  };
  const act = (a: number, b: number, t: number) => {
    // fan: discs spread over half a turn; the globe turns slowly once open
    discs.forEach((m, k) => {
      m.rotation.y = ease.inOutCubic(a) * (k * Math.PI) / N;
    });
    spin.rotation.y = -0.55 + 0.22 * Math.sin(t * 0.3) * a + (t - 19) * 0.12 * a;
    threads.forEach((th, i) => {
      const p = clamp(b * 1.25 - i * 0.12);
      const n = Math.floor((p * th.count) / 3) * 3;
      th.geo.setDrawRange(0, n);
      th.mesh.visible = n > 0;
      const pl = planes[i];
      pl.visible = p > 0.02 && p < 0.995;
      if (pl.visible) {
        th.curve.getPointAt(p, pos);
        th.curve.getTangentAt(p, tan);
        up.copy(pos).normalize();
        look.lookAt(new THREE.Vector3(), tan, up);
        pl.position.copy(pos).addScaledVector(up, 0.25);
        pl.quaternion.setFromRotationMatrix(look);
        pl.scale.setScalar(1 - smoothstep(0.85, 1, p) * 0.5);
      }
    });
    pin.visible = a > 0.5;
    pin.scale.setScalar(ease.outBack(smoothstep(0.5, 0.9, a), 1.6));
  };
  act(0, 0, 0);
  rise(0);
  return { group: layers.group, rise, act };
}

// ─────────────────────────────────────────────────────────── Activations → Experiential tech: the pavilion
/** Projection content (512², drawn every frame from p ∈ 0–1): outline trace → colour waves → the mark → white sweep. */
function drawProjection(c: CanvasRenderingContext2D, p: number, t: number) {
  const S = 512;
  c.globalCompositeOperation = "source-over";
  c.fillStyle = "#000";
  c.fillRect(0, 0, S, S);
  const v = (x: number) => `rgb(${Math.round(42 * x)},${Math.round(13 * x)},${Math.round(110 * x)})`;
  const l = (x: number) => `rgba(212,199,255,${x})`;
  // 1 · trace: vertical lines grow from the centre outward, one per fin
  const tr = smoothstep(0, 0.22, p) * (1 - smoothstep(0.62, 0.72, p));
  if (tr > 0) {
    for (let i = 0; i < 24; i++) {
      const x = S / 2 + (i % 2 ? 1 : -1) * Math.floor(i / 2) * 18 + 4;
      const on = clamp(tr * 14 - Math.floor(i / 2));
      c.fillStyle = l(on * 0.9);
      const h = S * 0.7 * on;
      c.fillRect(x - 2, S * 0.62 - h, 4, h);
    }
  }
  // 2 · colour waves: violet bands rising, rings out of the centre (the dot)
  const wv = smoothstep(0.2, 0.34, p) * (1 - smoothstep(0.55, 0.64, p));
  if (wv > 0) {
    for (let i = 0; i < 7; i++) {
      const y = S - ((t * 160 + i * 90) % (S + 90));
      const g = c.createLinearGradient(0, y - 60, 0, y + 60);
      g.addColorStop(0, "rgba(0,0,0,0)");
      g.addColorStop(0.5, v(wv * 1.1));
      g.addColorStop(1, "rgba(0,0,0,0)");
      c.fillStyle = g;
      c.fillRect(0, y - 60, S, 120);
    }
    c.lineWidth = 10;
    for (let i = 0; i < 4; i++) {
      const r = ((t * 120 + i * 70) % 280) + 4;
      c.strokeStyle = l(wv * (1 - r / 284) * 0.9);
      c.beginPath();
      c.arc(S / 2, S * 0.42, r, 0, Math.PI * 2);
      c.stroke();
    }
  }
  // 3 · the mark on a violet ground
  const mk = smoothstep(0.52, 0.64, p);
  if (mk > 0) {
    c.fillStyle = v(mk * 0.85);
    c.fillRect(0, 0, S, S);
    c.save();
    const sc = 0.6 + 0.4 * ease.outCubic(smoothstep(0.52, 0.7, p));
    c.globalAlpha = mk;
    drawPhe(c, S / 2, S * 0.4, 300 * sc, PHE.warm, PHE.blue);
    c.globalAlpha = 1;
    c.restore();
  }
  // 4 · a white sweep across the fins
  const sw = smoothstep(0.78, 0.94, p);
  if (sw > 0 && sw < 1) {
    const x = -80 + sw * (S + 160);
    const g = c.createLinearGradient(x - 70, 0, x + 70, 0);
    g.addColorStop(0, "rgba(255,255,255,0)");
    g.addColorStop(0.5, "rgba(255,255,255,0.95)");
    g.addColorStop(1, "rgba(255,255,255,0)");
    c.fillStyle = g;
    c.fillRect(x - 70, 0, 140, S);
  }
  // the lens edge: a soft circular falloff
  c.globalCompositeOperation = "destination-in";
  const e = c.createRadialGradient(S / 2, S / 2, S * 0.36, S / 2, S / 2, S * 0.5);
  e.addColorStop(0, "#fff");
  e.addColorStop(1, "rgba(255,255,255,0)");
  c.fillStyle = e;
  c.fillRect(0, 0, S, S);
  c.globalCompositeOperation = "source-over";
}

export function buildPavilion(fonts: Fonts, anisotropy: number): Popup & { projector: THREE.SpotLight } {
  const facade: Card = {
    name: "P1 pavilion facade · fins",
    z: -6.8,
    w: 23,
    h: 11.8,
    ppc: 72,
    draw: (c) => {
      const w = 23;
      const h = 11.8;
      const ay = 4.4;
      c.fillStyle = "#fff";
      c.beginPath();
      c.moveTo(0.3, h);
      c.lineTo(0.3, ay);
      c.ellipse(w / 2, ay, w / 2 - 0.3, ay - 0.2, 0, Math.PI, 0);
      c.lineTo(w - 0.3, h);
      c.closePath();
      c.fill();
      c.globalCompositeOperation = "destination-out";
      const archY = (x: number) => ay - (ay - 0.2) * Math.sqrt(Math.max(0, 1 - ((x - w / 2) / (w / 2 - 0.3)) ** 2));
      for (let x = 1.25; x < w - 1.1; x += 0.66) {
        const y0 = archY(x) + 0.75;
        c.beginPath();
        c.roundRect(x, y0, 0.22, h - 1.7 - y0, 0.11);
        c.fill();
      }
      // doorway
      c.beginPath();
      c.moveTo(w / 2 - 1.9, h);
      c.lineTo(w / 2 - 1.9, h - 3.4);
      c.ellipse(w / 2, h - 3.4, 1.9, 1.5, 0, Math.PI, 0);
      c.lineTo(w / 2 + 1.9, h);
      c.fill();
      // rim perforations
      for (let a = 0.08; a < Math.PI - 0.05; a += 0.075) {
        const x = w / 2 - Math.cos(a) * (w / 2 - 0.62);
        const y = ay - Math.sin(a) * (ay - 0.52);
        c.beginPath();
        c.arc(x, y, 0.09, 0, Math.PI * 2);
        c.fill();
      }
      c.globalCompositeOperation = "source-over";
    },
  };
  const cards: Card[] = [
    facade,
    {
      name: "P2 portal",
      z: -2.2,
      w: 19,
      h: 7.2,
      draw: (c) => {
        const w = 19;
        const h = 7.2;
        c.fillStyle = "#fff";
        c.beginPath();
        c.roundRect(0.2, 0.2, w - 0.4, h - 0.2, [3.2, 3.2, 0, 0]);
        c.fill();
        c.globalCompositeOperation = "destination-out";
        c.beginPath();
        c.moveTo(2.6, h);
        c.lineTo(2.6, 3.4);
        c.ellipse(w / 2, 3.4, w / 2 - 2.6, 2.4, 0, Math.PI, 0);
        c.lineTo(w - 2.6, h);
        c.fill();
        for (let y = 0.9; y < h - 0.5; y += 0.5)
          for (let x = 0.8; x < w - 0.6; x += 0.5) {
            const inFrame = x < 2.2 || x > w - 2.4 || y < 0.8;
            if (inFrame) {
              c.beginPath();
              c.arc(x, y, 0.1, 0, Math.PI * 2);
              c.fill();
            }
          }
        c.globalCompositeOperation = "source-over";
      },
    },
    {
      name: "P3 crowd back",
      z: 2.8,
      w: 24,
      h: 3.6,
      ppc: 110,
      draw: (c) => crowd(c, { x0: 1.0, x1: 23.0, yb: 3.45, H: 2.55, pitch: 0.62, seed: 23, props: ["phoneup", "cheer", "none", "phoneup", "wave", "none", "cheer"] }),
    },
    {
      name: "P4 crowd front",
      z: 5.6,
      w: 25,
      h: 4.0,
      ppc: 110,
      draw: (c) => crowd(c, { x0: 1.0, x1: 24.0, yb: 3.85, H: 2.95, pitch: 0.74, seed: 29, props: ["phoneup", "cheer", "none", "wave", "none", "phoneup"] }),
    },
  ];
  const layers = buildLayers(cards, fonts, anisotropy);

  // the projector: a graphite box on a paper tripod, front right, over the heads
  const rig = new THREE.Group();
  rig.position.set(CX + 7.6, 0.02, 8.6);
  const graphite = new THREE.MeshStandardMaterial({ color: 0x1d1c1f, roughness: 0.5 });
  const poleM = paperMaterial({ translucency: 0.2 });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.12, 6.4, 10), poleM);
  pole.position.y = 3.2;
  const legs = [0, 2.1, 4.2].map((a) => {
    const l = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1.6, 8), poleM);
    l.position.set(Math.sin(a) * 0.5, 0.65, Math.cos(a) * 0.5);
    l.rotation.set(Math.cos(a) * 0.5, 0, -Math.sin(a) * 0.5);
    return l;
  });
  const head = new THREE.Group();
  head.position.y = 6.8;
  const box = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.8, 1.8), graphite);
  const lensGeo = new THREE.CylinderGeometry(0.3, 0.34, 0.4, 20);
  lensGeo.rotateX(Math.PI / 2);
  const lensMat = new THREE.MeshBasicMaterial({ color: LILAC.clone().multiplyScalar(0.2) });
  const lens = new THREE.Mesh(lensGeo, lensMat);
  lens.position.set(0.3, 0, -1.05);
  head.add(box, lens);
  rig.add(pole, ...legs, head);
  layers.group.add(rig);
  // aim the head at the facade
  const aim = new THREE.Vector3(CX, 6.2, -6.8);
  head.lookAt(new THREE.Vector3().copy(aim).sub(rig.position).add(new THREE.Vector3(0, 0, 0)));
  head.rotateY(Math.PI);

  const projCv = document.createElement("canvas");
  projCv.width = projCv.height = 512;
  const projCtx = projCv.getContext("2d")!;
  const projTex = new THREE.CanvasTexture(projCv);
  projTex.colorSpace = THREE.SRGBColorSpace;
  const projector = new THREE.SpotLight(0xffffff, 0, 0, 0.5, 0.15, 0);
  projector.map = projTex;
  projector.castShadow = true;
  projector.shadow.mapSize.set(1024, 1024);
  projector.shadow.camera.near = 3;
  projector.shadow.camera.far = 40;
  projector.shadow.bias = -0.0004;
  projector.shadow.normalBias = 0.02;
  projector.position.set(rig.position.x + 0.1, 6.8, rig.position.z - 1.0);
  const tgt = new THREE.Object3D();
  tgt.position.copy(aim);
  projector.target = tgt;
  layers.group.add(projector, tgt);

  const rise = (q: number) => {
    layers.rise(q);
    const s = ease.outBack(smoothstep(0.55, 1, q), 1.2);
    rig.visible = q > 0.3;
    rig.scale.set(1, Math.max(0.001, s), 1);
    projector.visible = rig.visible;
  };
  let lastP = -1;
  /** a: projection progress (0 off → 1 end); b: projector power (0–1). */
  const act = (a: number, b: number, t: number) => {
    projector.intensity = b * 34;
    lensMat.color.copy(LILAC).multiplyScalar(0.2 + b * 5);
    const q = Math.round(a * 600) / 600 + Math.round(t * 60) / 1e6;
    if (q !== lastP) {
      lastP = q;
      drawProjection(projCtx, a, t);
      projTex.needsUpdate = true;
    }
  };
  act(0, 0, 0);
  rise(0);
  return { group: layers.group, rise, act, projector };
}

// ─────────────────────────────────────────────────────────── Production → Event management: the stage
/** One truss run (lattice) inside a rect, cut from card. */
function truss(c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, vertical: boolean) {
  c.fillStyle = "#fff";
  c.fillRect(x, y, w, h);
  c.globalCompositeOperation = "destination-out";
  const rail = 0.2;
  const L = vertical ? h : w;
  const D = vertical ? w : h;
  const seg = D * 1.05;
  for (let s = 0; s + seg <= L - rail * 2 + 1e-3; s += seg) {
    const tri = (pts: [number, number][]) => {
      c.beginPath();
      pts.forEach(([u, v], i) => {
        const px = vertical ? x + v : x + rail + s + u;
        const py = vertical ? y + rail + s + u : y + v;
        if (i === 0) c.moveTo(px, py);
        else c.lineTo(px, py);
      });
      c.fill();
    };
    const i = 0.14;
    tri([
      [i * 1.8, rail + i],
      [seg - i * 1.8, rail + i],
      [seg / 2, D - rail - i],
    ]);
    tri([
      [i * 0.9, D - rail - i],
      [seg / 2 - i * 1.6, D - rail - i],
      [i * 0.9, rail + i * 2.6],
    ]);
    tri([
      [seg - i * 0.9, D - rail - i],
      [seg / 2 + i * 1.6, D - rail - i],
      [seg - i * 0.9, rail + i * 2.6],
    ]);
  }
  c.globalCompositeOperation = "source-over";
}

/** LED picture (512 × 208, drawn per frame): a slow violet field → the mark → a pulse on the GO. */
function drawLED(c: CanvasRenderingContext2D, on: number, show: number, t: number) {
  const W2 = 512;
  const H2 = 208;
  c.fillStyle = "#050409";
  c.fillRect(0, 0, W2, H2);
  if (on <= 0) return;
  // a flat brand-violet field (#2A0D6E), brightening with the show
  const k = 0.55 + 0.45 * show;
  c.fillStyle = `rgb(${Math.round(42 * on * k)},${Math.round(13 * on * k)},${Math.round(110 * on * k)})`;
  c.fillRect(0, 0, W2, H2);
  // horizontal scan bands
  for (let i = 0; i < 5; i++) {
    const y = ((t * 40 + i * 50) % (H2 + 40)) - 20;
    c.fillStyle = `rgba(244,241,235,${0.08 * on})`;
    c.fillRect(0, y, W2, 6);
  }
  // the mark, arriving with the show
  if (show > 0) {
    const s = 0.55 + 0.45 * ease.outCubic(show);
    c.globalAlpha = show;
    drawPhe(c, W2 / 2, H2 / 2, 250 * s, PHE.warm, PHE.blue);
    c.globalAlpha = 1;
  }
}

export function buildStage(fonts: Fonts, anisotropy: number): Popup & { practical: THREE.RectAreaLight; beams: number } {
  const wall = { x0: 4.4, x1: 20.6, y0: 3.5, y1: 10.1 };
  const back: Card = {
    name: "S1 truss · fixtures · LED wall · arrays",
    z: -8.2,
    w: 25,
    h: 12.6,
    ppc: 72,
    draw: (c) => {
      truss(c, 0.6, 0.6, 1.3, 12.0, true);
      truss(c, 23.1, 0.6, 1.3, 12.0, true);
      truss(c, 0.6, 0.6, 23.8, 1.3, false);
      c.fillStyle = "#fff";
      // moving heads under the top truss: yoke + head
      for (let i = 0; i < 8; i++) {
        const x = 3.3 + i * 2.63;
        c.fillRect(x - 0.08, 1.9, 0.16, 0.25);
        c.beginPath();
        c.moveTo(x - 0.45, 2.15);
        c.lineTo(x - 0.45, 2.75);
        c.lineTo(x - 0.33, 2.75);
        c.lineTo(x - 0.33, 2.27);
        c.lineTo(x + 0.33, 2.27);
        c.lineTo(x + 0.33, 2.75);
        c.lineTo(x + 0.45, 2.75);
        c.lineTo(x + 0.45, 2.15);
        c.fill();
        c.beginPath();
        c.arc(x, 2.72, 0.3, 0, Math.PI * 2);
        c.fill();
      }
      // line arrays hung either side of the wall: J-curves of boxes
      for (const ax of [2.35, 22.65]) {
        c.fillRect(ax - 0.05, 1.9, 0.1, 0.5);
        for (let j = 0; j < 9; j++) {
          const bend = j > 5 ? (j - 5) * 0.08 : 0;
          c.beginPath();
          c.roundRect(ax - 0.7 + (ax < 12 ? bend : -bend), 2.4 + j * 0.56, 1.4, 0.5, 0.06);
          c.fill();
        }
      }
      // LED wall frame with its grid of cells cut through (the picture glows behind)
      c.fillRect(wall.x0 - 0.3, wall.y0 - 0.3, wall.x1 - wall.x0 + 0.6, wall.y1 - wall.y0 + 0.6);
      c.fillRect(wall.x0 + 1.5, wall.y1, 0.4, 12.6 - wall.y1);
      c.fillRect(wall.x1 - 1.9, wall.y1, 0.4, 12.6 - wall.y1);
      c.globalCompositeOperation = "destination-out";
      const cell = 0.3;
      for (let y = wall.y0 + 0.05; y + cell <= wall.y1; y += 0.36)
        for (let x = wall.x0 + 0.05; x + cell <= wall.x1; x += 0.36) c.fillRect(x, y, cell, cell);
      c.globalCompositeOperation = "source-over";
    },
  };
  const cards: Card[] = [
    back,
    {
      name: "S2 deck · subs · performer",
      z: -6.4,
      w: 24,
      h: 5.6,
      ppc: 90,
      draw: (c) => {
        c.fillStyle = "#fff";
        c.fillRect(2.4, 4.0, 19.2, 1.6);
        for (const x of [0.6, 2.0, 20.6, 22.0]) {
          c.beginPath();
          c.roundRect(x, 3.4, 1.3, 2.2, 0.08);
          c.fill();
        }
        crowd(c, { x0: 11.8, x1: 11.8, yb: 4.05, H: 3.4, pitch: 1, seed: 3, props: ["wave"], rail: 0.05 });
        c.globalCompositeOperation = "destination-out";
        c.fillRect(2.6, 4.35, 18.8, 0.04);
        for (const x of [0.6, 2.0, 20.6, 22.0]) {
          c.beginPath();
          c.arc(x + 0.65, 4.2, 0.36, 0, Math.PI * 2);
          c.fill();
          c.beginPath();
          c.arc(x + 0.65, 5.05, 0.25, 0, Math.PI * 2);
          c.fill();
        }
        c.globalCompositeOperation = "source-over";
      },
    },
    {
      name: "S3 crowd rail",
      z: -3.0,
      w: 24,
      h: 3.2,
      ppc: 110,
      draw: (c) => crowd(c, { x0: 1.2, x1: 22.8, yb: 3.05, H: 2.35, pitch: 0.56, seed: 31, props: ["cheer", "cheer", "phoneup", "wave", "cheer"] }),
    },
    {
      name: "S4 crowd",
      z: 3.4,
      w: 25,
      h: 3.8,
      ppc: 110,
      draw: (c) => crowd(c, { x0: 1.0, x1: 24.0, yb: 3.65, H: 2.8, pitch: 0.66, seed: 37, props: ["cheer", "phoneup", "none", "cheer", "wave"] }),
    },
    {
      name: "S5 crowd front",
      z: 6.4,
      w: 26,
      h: 4.4,
      ppc: 110,
      draw: (c) => crowd(c, { x0: 0.8, x1: 25.2, yb: 4.25, H: 3.3, pitch: 0.8, seed: 41, props: ["cheer", "phoneup", "cheer", "none", "wave"] }),
    },
  ];
  const layers = buildLayers(cards, fonts, anisotropy);
  const backPivot = layers.pivots[0];

  // the picture behind the cells
  const ledCv = document.createElement("canvas");
  ledCv.width = 512;
  ledCv.height = 208;
  const ledCtx = ledCv.getContext("2d")!;
  const ledTex = new THREE.CanvasTexture(ledCv);
  ledTex.colorSpace = THREE.SRGBColorSpace;
  const ledMat = new THREE.MeshBasicMaterial({ map: ledTex, color: new THREE.Color(1, 1, 1) });
  const ledW = wall.x1 - wall.x0;
  const ledH = wall.y1 - wall.y0;
  const led = new THREE.Mesh(new THREE.PlaneGeometry(ledW, ledH), ledMat);
  led.position.copy(onCard(back, (wall.x0 + wall.x1) / 2, (wall.y0 + wall.y1) / 2, -0.18));
  noShadow(led);
  backPivot.add(led);
  // a dark card behind the picture so the page doesn't show round it
  const backer = new THREE.Mesh(new THREE.PlaneGeometry(ledW + 0.6, ledH + 0.6), new THREE.MeshStandardMaterial({ color: 0x0c0b10, roughness: 0.9 }));
  backer.position.copy(led.position).setZ(-0.24);
  backPivot.add(backer);

  // beams from the eight heads
  const beamCols = [LILAC, new THREE.Color(1, 0.97, 0.92), VIOLET.clone().multiplyScalar(1.6), LILAC];
  const beamList = Array.from({ length: 8 }, (_, i) => {
    const m = new THREE.Mesh(beamGeometry(15, 2.1), beamMaterial(beamCols[i % 4]));
    const pv = new THREE.Group();
    pv.position.copy(onCard(back, 3.3 + i * 2.63, 2.75, 0.45));
    pv.add(m);
    noShadow(pv);
    backPivot.add(pv);
    return { pv, mat: m.material as THREE.ShaderMaterial };
  });
  // the wall lights the room the way a screen does: an area light the size of the picture, facing the audience
  const practical = new THREE.RectAreaLight(0x5a3fd0, 0, ledW, ledH);
  practical.position.copy(led.position).setZ(0.05);
  practical.lookAt(led.position.x, led.position.y, 10);
  backPivot.add(practical);

  let lastK = "";
  /** a: LED on (0–1); b: the show (GO: beams + the mark, 0–1). */
  const act = (a: number, b: number, t: number) => {
    const key = `${a.toFixed(3)}|${b.toFixed(3)}|${Math.round(t * 60)}`;
    if (key !== lastK) {
      lastK = key;
      drawLED(ledCtx, a, b, t);
      ledTex.needsUpdate = true;
    }
    ledMat.color.setScalar(0.6 + 1.9 * a + 1.2 * b);
    led.visible = true;
    practical.intensity = a * 1.6 + b * 3.2;
    practical.color.copy(VIOLET).lerp(LILAC, 0.35 + 0.4 * b);
    beamList.forEach((bm, i) => {
      const ph = t * 0.9 + i * 0.7;
      const sweep = Math.sin(ph) * 0.35 * (0.4 + b);
      bm.pv.rotation.set(-0.55 + Math.cos(ph * 0.8) * 0.12 * b, 0, (i - 3.5) * -0.07 + sweep);
      const on = clamp(b * 1.6 - (Math.abs(i - 3.5) / 3.5) * 0.6);
      bm.mat.uniforms.uAmp.value = on * 0.65;
      bm.pv.visible = on > 0.01;
    });
  };
  act(0, 0, 0);
  const rise = (q: number) => layers.rise(q);
  rise(0);
  return { group: layers.group, rise, act, practical, beams: beamList.length };
}

// ─────────────────────────────────────────────────────────── Corporate: awards night
function trophyShape() {
  const s = new THREE.Shape();
  // a cup on a stem on a stepped base, 3.4 tall, centred on x
  s.moveTo(-0.9, 0);
  s.lineTo(0.9, 0);
  s.lineTo(0.9, 0.28);
  s.lineTo(0.62, 0.28);
  s.lineTo(0.62, 0.52);
  s.lineTo(0.22, 0.6);
  s.lineTo(0.14, 1.5);
  s.quadraticCurveTo(0.95, 1.7, 1.02, 3.3);
  s.lineTo(-1.02, 3.3);
  s.quadraticCurveTo(-0.95, 1.7, -0.14, 1.5);
  s.lineTo(-0.22, 0.6);
  s.lineTo(-0.62, 0.52);
  s.lineTo(-0.62, 0.28);
  s.lineTo(-0.9, 0.28);
  s.closePath();
  return s;
}

export function buildGala(fonts: Fonts, anisotropy: number): Popup & { trophyAt: THREE.Vector3 } {
  const drape: Card = {
    name: "G1 drapes · swags · banner",
    z: -7.6,
    w: 25,
    h: 11.4,
    ppc: 72,
    draw: (c, f) => {
      const w = 25;
      const h = 11.4;
      c.fillStyle = "#fff";
      // side drapes, gathered at tie-backs
      for (const side of [-1, 1]) {
        const x0 = side < 0 ? 0.3 : w - 0.3;
        c.beginPath();
        c.moveTo(x0, 0.6);
        c.lineTo(x0 + side * -4.2, 0.6);
        c.quadraticCurveTo(x0 + side * -2.4, 5.4, x0 + side * -1.3, 6.4);
        c.quadraticCurveTo(x0 + side * -2.3, 8.6, x0 + side * -3.0, h);
        c.lineTo(x0, h);
        c.closePath();
        c.fill();
      }
      // valance with three swags
      c.fillRect(0.3, 0.3, w - 0.6, 0.9);
      for (let i = 0; i < 3; i++) {
        const x = 0.3 + (i * (w - 0.6)) / 3;
        const sw = (w - 0.6) / 3;
        c.beginPath();
        c.moveTo(x, 1.1);
        c.quadraticCurveTo(x + sw / 2, 3.4, x + sw, 1.1);
        c.fill();
      }
      // banner
      c.beginPath();
      c.moveTo(8.2, 3.0);
      c.lineTo(16.8, 3.0);
      c.lineTo(16.8, 5.0);
      c.lineTo(12.5, 5.5);
      c.lineTo(8.2, 5.0);
      c.closePath();
      c.fill();
      c.fillRect(8.4, 1.1, 0.06, 1.9);
      c.fillRect(16.54, 1.1, 0.06, 1.9);
      c.globalCompositeOperation = "destination-out";
      c.font = `400 1.25px ${f.display}`;
      c.textAlign = "center";
      c.fillText("Awards Night", 12.5, 4.45);
      // pleats
      c.lineWidth = 0.035;
      c.strokeStyle = "#000";
      for (const side of [-1, 1]) {
        for (let k = 1; k < 5; k++) {
          const x0 = side < 0 ? 0.3 + k * 0.8 : w - 0.3 - k * 0.8;
          c.beginPath();
          c.moveTo(x0, 0.7);
          c.quadraticCurveTo(x0 + side * 0.9, 5.8, x0 + side * (0.3 + k * 0.1), h - 0.2);
          c.stroke();
        }
      }
      c.globalCompositeOperation = "source-over";
    },
  };
  const deck: Card = {
    name: "G2 stage · podium · plinth",
    z: -4.6,
    w: 22,
    h: 5.8,
    ppc: 90,
    draw: (c) => {
      c.fillStyle = "#fff";
      c.fillRect(1.5, 4.3, 19, 1.5);
      // podium, right
      c.beginPath();
      c.moveTo(16.2, 4.3);
      c.lineTo(16.4, 2.2);
      c.lineTo(16.1, 1.95);
      c.lineTo(18.1, 1.8);
      c.lineTo(17.9, 2.2);
      c.lineTo(18.1, 4.3);
      c.fill();
      crowd(c, { x0: 17.2, x1: 17.2, yb: 4.3, H: 3.2, pitch: 1, seed: 7, props: ["none"], rail: 0.05 });
      // plinth for the award
      c.fillRect(10.1, 3.1, 1.8, 1.25);
      c.globalCompositeOperation = "destination-out";
      c.fillRect(1.7, 4.62, 18.6, 0.04);
      c.fillRect(10.3, 3.35, 1.4, 0.035);
      c.fillRect(16.6, 2.6, 1.1, 0.035);
      c.globalCompositeOperation = "source-over";
    },
  };
  const tables = (z: number, w: number, h: number, n: number, tw: number, seed: number, props: ("none" | "wave" | "cheer")[]): Card => ({
    name: `tables ${z}`,
    z,
    w,
    h,
    ppc: 110,
    draw: (c) => {
      const r = rng(seed);
      const pitch = (w - 1) / n;
      for (let i = 0; i < n; i++) {
        const cx = 0.5 + pitch * (i + 0.5);
        const top = h - 1.35;
        // guests round the far side: upper bodies over the cloth
        for (let g = 0; g < 4; g++) {
          const gx = cx - tw * 0.36 + (g * tw * 0.72) / 3 + (r() - 0.5) * 0.12;
          crowd(c, { x0: gx, x1: gx, yb: top + 1.3, H: 2.3 + r() * 0.2, pitch: 1, seed: seed * 7 + i * 5 + g, props, rail: 0 });
        }
        // the cloth: an ellipse top and a skirt
        c.fillStyle = "#fff";
        c.beginPath();
        c.ellipse(cx, top, tw / 2, 0.28, 0, 0, Math.PI * 2);
        c.fill();
        c.beginPath();
        c.moveTo(cx - tw / 2, top);
        c.quadraticCurveTo(cx - tw / 2 - 0.1, h - 0.3, cx - tw / 2 + 0.1, h);
        c.lineTo(cx + tw / 2 - 0.1, h);
        c.quadraticCurveTo(cx + tw / 2 + 0.1, h - 0.3, cx + tw / 2, top);
        c.fill();
        // candle
        c.fillRect(cx - 0.05, top - 0.55, 0.1, 0.5);
        c.globalCompositeOperation = "destination-out";
        c.lineWidth = 0.04;
        c.strokeStyle = "#000";
        c.beginPath();
        c.ellipse(cx, top, tw / 2 - 0.02, 0.26, 0, 0, Math.PI);
        c.stroke();
        for (let k = 1; k < 4; k++) {
          const x = cx - tw / 2 + (k * tw) / 4;
          c.beginPath();
          c.moveTo(x, top + 0.35);
          c.lineTo(x + (x - cx) * 0.05, h - 0.1);
          c.stroke();
        }
        c.globalCompositeOperation = "source-over";
      }
    },
  });
  const cards: Card[] = [drape, deck, tables(1.2, 24, 3.6, 5, 3.2, 11, ["none", "wave", "none"]), tables(4.4, 26, 4.2, 4, 4.4, 13, ["none", "cheer", "wave", "none"])];
  const layers = buildLayers(cards, fonts, anisotropy);

  // the award: gold on the plinth
  const gold = new THREE.MeshPhysicalMaterial({ color: 0xe0b764, metalness: 1, roughness: 0.2, clearcoat: 0.6, clearcoatRoughness: 0.15 });
  const tg = new THREE.ExtrudeGeometry(trophyShape(), { depth: 0.36, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 3, curveSegments: 18 });
  tg.translate(0, 0, -0.18);
  const trophy = new THREE.Mesh(tg, gold);
  const deckPivot = layers.pivots[1];
  trophy.position.copy(onCard(deck, 11, 3.1, 0.3));
  trophy.scale.setScalar(0.95);
  deckPivot.add(trophy);
  const trophyAt = new THREE.Vector3(CX, 4.4, -4.3);

  // festoon: warm bulbs along the swags
  const bulbs = new THREE.InstancedMesh(new THREE.SphereGeometry(0.1, 10, 8), new THREE.MeshBasicMaterial({ color: kelvin(2500).multiplyScalar(4) }), 36);
  const m4 = new THREE.Matrix4();
  for (let i = 0; i < 36; i++) {
    const k = Math.floor(i / 12);
    const u = (i % 12) / 11;
    const sw = (25 - 0.6) / 3;
    const x = 0.3 + k * sw + u * sw;
    const y = 1.1 + (3.4 - 1.1) * 2 * u * (1 - u) * 0.98 + 0.12;
    m4.makeTranslation(x - 12.5, 11.4 - y, 0.12);
    bulbs.setMatrixAt(i, m4);
  }
  noShadow(bulbs);
  layers.pivots[0].add(bulbs);
  const bulbMat = bulbs.material as THREE.MeshBasicMaterial;

  // confetti: gold and ivory flakes falling over the room at the award
  const NC = 180;
  const conf = new THREE.InstancedMesh(
    new THREE.PlaneGeometry(0.28, 0.16),
    new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 0.6, roughness: 0.35, side: THREE.DoubleSide }),
    NC,
  );
  const cr = rng(99);
  const seeds = Array.from({ length: NC }, () => [cr(), cr(), cr(), cr(), cr()]);
  const goldC = new THREE.Color(0xe0b764);
  const ivory = new THREE.Color(0xf6efe2);
  seeds.forEach((s, i) => conf.setColorAt(i, s[4] > 0.4 ? goldC : ivory));
  conf.castShadow = true;
  conf.visible = false;
  layers.group.add(conf);
  const q = new THREE.Quaternion();
  const e = new THREE.Euler();
  const v = new THREE.Vector3();
  const one = new THREE.Vector3(1, 1, 1);
  const TINY = new THREE.Vector3(1e-4, 1e-4, 1e-4);

  /** a: the award moment (spot, confetti clock 0–1); b: festoon glow. */
  const act = (a: number, b: number, t: number) => {
    bulbMat.color.copy(kelvin(2500)).multiplyScalar(0.4 + 4 * b * (0.92 + 0.08 * Math.sin(t * 7)));
    conf.visible = a > 0.001 && a < 0.999;
    if (!conf.visible) return;
    seeds.forEach((s, i) => {
      const fall = clamp(a * 1.25 - s[0] * 0.25);
      v.set(CX - 11 + s[1] * 22 + Math.sin(fall * 9 + s[2] * 6) * 0.7, 15 - fall * 15.5, -6 + s[3] * 13);
      e.set(fall * 14 * (s[2] - 0.5) + s[0] * 6, fall * 9 + s[1] * 6, fall * 11 * (s[3] - 0.5));
      q.setFromEuler(e);
      m4.compose(v, q, fall <= 0 || v.y < 0.05 ? TINY : one);
      conf.setMatrixAt(i, m4);
    });
    conf.instanceMatrix.needsUpdate = true;
  };
  act(0, 0, 0);
  const rise = (q2: number) => layers.rise(q2);
  rise(0);
  return { group: layers.group, rise, act, trophyAt };
}
