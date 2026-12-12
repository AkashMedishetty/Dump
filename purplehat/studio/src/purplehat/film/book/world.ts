import * as THREE from "three";
import { ExtrudeGeometry } from "three";
import {
  cedarTexture,
  conferencePageTexture,
  coverLabelTexture,
  cutCard,
  deskTexture,
  endpaperTexture,
  laminateTexture,
  linenTextures,
  notesTexture,
  pageEdgeTexture,
  PAPER,
  taglineMask,
  titlePageTexture,
  type Fonts,
} from "./textures";
import { canvasTexture, clamp, ease, kelvin, lerp, smoothstep } from "./util";

/** Book dimensions (cm). */
export const B = {
  pageW: 28,
  pageD: 21,
  board: 0.3,
  over: 0.3,
  block: 2,
  hingeX: -14.15,
};
export const BOARD_W = B.pageW + 0.15 + B.over; // spine side flush with the joint
export const BOARD_D = B.pageD + B.over * 2;
export const HINGE_Y = (B.board * 2 + B.block) / 2; // 1.3: the spine's axis

/**
 * Paper: MeshStandardMaterial with a back-lighting term, so thin card glows where light
 * reaches its far side (shadow-aware: uses the same attenuated light colour).
 */
export function paperMaterial(params: THREE.MeshStandardMaterialParameters & { translucency?: number } = {}) {
  const { translucency = 0.55, ...rest } = params;
  const m = new THREE.MeshStandardMaterial({ color: PAPER, roughness: 0.92, metalness: 0, ...rest });
  m.onBeforeCompile = (shader) => {
    shader.uniforms.uTranslucency = { value: translucency };
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nuniform float uTranslucency;")
      .replace(
        "#include <lights_physical_pars_fragment>",
        `#include <lights_physical_pars_fragment>
void RE_Direct_Paper( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
  RE_Direct_Physical( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
  float back = saturate( dot( -geometryNormal, directLight.direction ) );
  // light scattered through the card, warmed by the fibres
  reflectedLight.directDiffuse += directLight.color * back * uTranslucency * material.diffuseColor * vec3( 1.0, 0.93, 0.8 ) * RECIPROCAL_PI;
}
#undef RE_Direct
#define RE_Direct RE_Direct_Paper`,
      );
  };
  m.customProgramCacheKey = () => `paper-${translucency}`;
  return m;
}

function roundedRect(w: number, d: number, r: number) {
  const s = new THREE.Shape();
  const x = 0;
  const y = -d / 2;
  s.moveTo(x, y + r);
  s.lineTo(x, y + d - r);
  s.quadraticCurveTo(x, y + d, x + r * 0.35, y + d); // spine side: nearly square
  s.lineTo(x + w - r, y + d);
  s.quadraticCurveTo(x + w, y + d, x + w, y + d - r);
  s.lineTo(x + w, y + r);
  s.quadraticCurveTo(x + w, y, x + w - r, y);
  s.lineTo(x + r * 0.35, y);
  s.quadraticCurveTo(x, y, x, y + r);
  return s;
}

/** Board slab lying flat: x ∈ [0, BOARD_W], y ∈ [0, board], z centred. UVs in cm. */
export function boardGeometry() {
  const shape = roundedRect(BOARD_W, BOARD_D, 0.4);
  const bevel = 0.05;
  const g = new ExtrudeGeometry(shape, {
    depth: B.board - bevel * 2,
    bevelEnabled: true,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 2,
    curveSegments: 6,
  });
  // shape lies in XY; extrude along +Z → rotate so it lies on the desk (thickness along +Y)
  g.rotateX(-Math.PI / 2);
  g.translate(0, bevel, 0);
  g.computeVertexNormals();
  return g;
}

export type World = {
  root: THREE.Group;
  desk: THREE.Mesh;
  cover: THREE.Group; // hinge pivot, rotate .rotation.z 0 → π
  coverPick: THREE.Object3D[];
  tagline: THREE.Group | null; // hinge pivot for the standing letters, rotation.x
  props: THREE.Group;
  pencil: THREE.Group;
  leaf: Leaf;
  hall: Hall;
  notes: { photoRect: { x: number; y: number; w: number; h: number }; size: readonly [number, number] };
  setGo: (p: number, show: boolean) => void;
  setTaglineFlat: (flat: boolean) => void;
};

export function buildWorld(
  fonts: Fonts,
  anisotropy: number,
  opts: { standingTagline: boolean; photo: HTMLImageElement | null },
): World {
  const root = new THREE.Group();

  // ─── desk
  const deskTex = deskTexture();
  deskTex.repeat.set(1 / 60, 1 / 60);
  deskTex.anisotropy = anisotropy;
  const desk = new THREE.Mesh(
    new THREE.PlaneGeometry(600, 600),
    new THREE.MeshStandardMaterial({ map: deskTex, roughness: 0.82, color: 0xffffff }),
  );
  desk.geometry.rotateX(-Math.PI / 2);
  // plane UVs 0..1 across 600 cm → texture tile 120 cm (larger, calmer figure)
  deskTex.repeat.set(5, 5);
  desk.receiveShadow = true;
  root.add(desk);

  // ─── materials
  const linen = linenTextures();
  linen.map.anisotropy = linen.normal.anisotropy = anisotropy;
  const linenMat = new THREE.MeshPhysicalMaterial({
    map: linen.map,
    normalMap: linen.normal,
    normalScale: new THREE.Vector2(0.55, 0.55),
    roughness: 0.78,
    sheen: 0.6,
    sheenRoughness: 0.55,
    sheenColor: new THREE.Color(0x8a8a90),
    color: 0xffffff,
  });
  const edgeTex = pageEdgeTexture();
  const edgeMat = paperMaterial({ map: edgeTex, translucency: 0 });
  const titleMat = paperMaterial({ map: titlePageTexture(fonts, !opts.standingTagline), translucency: 0.2 });
  titleMat.map!.anisotropy = anisotropy;
  const titleStanding = titleMat.map!;
  const titleFlat = titlePageTexture(fonts, false, true);
  titleFlat.anisotropy = anisotropy;
  const hiddenMat = paperMaterial({ translucency: 0 });
  const confMat = paperMaterial({ map: conferencePageTexture(fonts, HALL.map((l) => l.z)), translucency: 0 });
  confMat.map!.anisotropy = anisotropy;

  const book = new THREE.Group();
  root.add(book);

  // back board
  const boardGeo = boardGeometry();
  const back = new THREE.Mesh(boardGeo, linenMat);
  back.position.set(B.hingeX, 0, 0);
  book.add(back);

  // page block (its top is the conferences page; the title leaf lies on it)
  const blockGeo = new THREE.BoxGeometry(B.pageW, B.block, B.pageD, 1, 1, 1);
  const block = new THREE.Mesh(blockGeo, [edgeMat, hiddenMat, confMat, hiddenMat, edgeMat, edgeMat]);
  block.position.set(0, B.board + B.block / 2, 0);
  book.add(block);

  // the one page that turns: title page front, notes on its back
  const notes = notesTexture(fonts, opts.photo);
  notes.tex.anisotropy = anisotropy;
  const leaf = buildLeaf(titleMat, paperMaterial({ map: notes.tex, translucency: 0.15, side: THREE.BackSide }));
  book.add(leaf.group);

  // the conferences hall pop-up
  const hall = buildHall(fonts, anisotropy);
  book.add(hall.group);

  // the pencilled GO ring on the notes page: drawn by the pull (a decal lying on the turned leaf)
  const goCv = document.createElement("canvas");
  goCv.width = 256;
  goCv.height = 192;
  const goCtx = goCv.getContext("2d")!;
  const goTex = new THREE.CanvasTexture(goCv);
  goTex.colorSpace = THREE.SRGBColorSpace;
  const goGeo = new THREE.PlaneGeometry(2.19, 1.64);
  goGeo.rotateX(-Math.PI / 2);
  const goMesh = new THREE.Mesh(
    goGeo,
    new THREE.MeshStandardMaterial({ map: goTex, transparent: true, roughness: 0.6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }),
  );
  // notes canvas (1098, 734) of 2048 × 1536 → the leaf lying open on the left
  goMesh.position.set(-42 + (28 * 1098) / 2048, LEAF_TOP - LEAF_DROP + 0.004, -B.pageD / 2 + (B.pageD * 734) / 1536);
  goMesh.visible = false;
  book.add(goMesh);
  let goLast = -1;
  const setGo = (p: number, show: boolean) => {
    goMesh.visible = show && p > 0.001;
    const q = Math.round(p * 120) / 120;
    if (q === goLast) return;
    goLast = q;
    goCtx.clearRect(0, 0, 256, 192);
    if (q <= 0) return;
    goCtx.strokeStyle = "rgba(58,56,54,0.85)";
    goCtx.lineCap = "round";
    goCtx.lineWidth = 5;
    goCtx.beginPath();
    const a0 = 0.2;
    goCtx.ellipse(128, 96, 102, 70, -0.12, a0, a0 + (Math.PI * 2 + 0.3) * q);
    goCtx.stroke();
    goTex.needsUpdate = true;
  };

  // spine: a half-round of linen joining the boards
  const spineGeo = new THREE.CylinderGeometry(HINGE_Y, HINGE_Y, BOARD_D - 0.1, 28, 1, true, Math.PI, Math.PI);
  spineGeo.rotateX(Math.PI / 2);
  const spine = new THREE.Mesh(spineGeo, linenMat);
  spine.position.set(B.hingeX + 0.02, HINGE_Y, 0);
  book.add(spine);

  // front board on its hinge
  const cover = new THREE.Group();
  cover.position.set(B.hingeX, HINGE_Y, 0);
  book.add(cover);
  const front = new THREE.Mesh(boardGeo, linenMat);
  front.position.set(0, HINGE_Y - B.board, 0);
  cover.add(front);
  // endpaper pasted to the inside of the front board (faces -y while closed)
  const endGeo = new THREE.PlaneGeometry(B.pageW - 0.2, B.pageD - 0.1);
  endGeo.rotateX(Math.PI / 2); // normal → -y
  const endMat = paperMaterial({ map: endpaperTexture(fonts), translucency: 0 });
  endMat.map!.anisotropy = anisotropy;
  // flip U so the print reads correctly once the board lies open (mirror about the hinge)
  endMat.map!.wrapS = endMat.map!.wrapT = THREE.RepeatWrapping;
  endMat.map!.repeat.set(-1, -1);
  const endpaper = new THREE.Mesh(endGeo, endMat);
  endpaper.position.set(0.25 + (B.pageW - 0.2) / 2, HINGE_Y - B.board - 0.004, 0);
  cover.add(endpaper);
  // cover label
  const labelMat = paperMaterial({ map: coverLabelTexture(fonts), translucency: 0 });
  labelMat.map!.anisotropy = anisotropy;
  const labelGeo = new THREE.PlaneGeometry(10, 6);
  labelGeo.rotateX(-Math.PI / 2);
  const label = new THREE.Mesh(labelGeo, labelMat);
  label.position.set(BOARD_W * 0.5 + 0.4, HINGE_Y + 0.003, -2.2);
  cover.add(label);

  // ribbon marker: violet satin out of the tail edge, lying on the desk in a soft S
  const ribbonMat = new THREE.MeshPhysicalMaterial({
    // deep, low-saturation satin: the crew stays the violet you notice first
    color: 0x2c2150,
    roughness: 0.34,
    sheen: 0.7,
    sheenColor: new THREE.Color(0x7d7299),
    sheenRoughness: 0.28,
    specularIntensity: 0.6,
    side: THREE.DoubleSide,
  });
  const ribbon = new THREE.Mesh(
    ribbonGeometry(
      [
        [5.2, B.board + B.block * 0.55, B.pageD / 2 - 0.3],
        [5.2, B.board + B.block * 0.55, B.pageD / 2 + 0.05],
        [5.25, B.board + B.block * 0.25, B.pageD / 2 + 0.35],
        [5.35, 0.22, B.pageD / 2 + 0.9],
        [5.6, 0.04, B.pageD / 2 + 1.9],
        [6.3, 0.03, B.pageD / 2 + 3.1],
        [6.2, 0.03, B.pageD / 2 + 4.3],
      ],
      0.65,
      true,
    ),
    ribbonMat,
  );
  book.add(ribbon);

  // standing tagline (title page): letters on a hinged strip 9 cm from the tail edge
  let tagline: THREE.Group | null = null;
  if (opts.standingTagline) {
    const tw = 22;
    // matte card, no translucency (it washed the faces out); mask at 80 px/cm traced into outlines
    const letters = new THREE.Mesh(
      taglineGeometry(taglineMask(fonts, 1760), tw, 0.07),
      new THREE.MeshStandardMaterial({ color: 0xfbf6ec, roughness: 0.88, metalness: 0 }),
    );
    letters.castShadow = true;
    letters.receiveShadow = true;
    tagline = new THREE.Group();
    tagline.position.set(0, B.board + B.block + 0.012, B.pageD / 2 - 9);
    tagline.add(letters);
    book.add(tagline);
  }

  // ─── props
  const props = new THREE.Group();
  root.add(props);
  const pencil = buildPencil(anisotropy);
  props.add(pencil);
  const headset = buildHeadset();
  props.add(headset);
  const laminate = buildLaminate(fonts, anisotropy);
  props.add(laminate);

  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh || m === desk) return;
    m.castShadow = true;
    m.receiveShadow = true;
  });
  goMesh.castShadow = false;

  return {
    root,
    desk,
    cover,
    coverPick: [front, endpaper, label],
    tagline,
    props,
    pencil,
    leaf,
    hall,
    notes: { photoRect: notes.photoRect, size: notes.size },
    setGo,
    setTaglineFlat: (flat: boolean) => {
      const m = flat ? titleFlat : titleStanding;
      if (titleMat.map !== m) titleMat.map = m;
    },
  };
}

/** A flat strip along a polyline, lying with its width across the path in the horizontal plane. */
export function ribbonGeometry(pts: [number, number, number][], width: number, vCut: boolean) {
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, "centripetal");
  const n = 80;
  const pos: number[] = [];
  const uv: number[] = [];
  const idx: number[] = [];
  const up = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const p = curve.getPointAt(t);
    const tan = curve.getTangentAt(t);
    const side = new THREE.Vector3().crossVectors(tan, up).normalize().multiplyScalar(width / 2);
    let a = 0;
    let b = 0;
    if (vCut && i === n) {
      a = -width * 0.5;
      b = width * 0.5;
    }
    // V-cut end: pull the centre back by offsetting sides forward
    const pa = p.clone().add(side).addScaledVector(tan, b > 0 ? width * 0.45 : 0);
    const pb = p.clone().sub(side).addScaledVector(tan, a < 0 ? width * 0.45 : 0);
    pos.push(pa.x, pa.y, pa.z, pb.x, pb.y, pb.z);
    uv.push(0, t, 1, t);
    if (i < n) {
      const k = i * 2;
      idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  // make sure the normals face up
  const nrm = g.getAttribute("normal") as THREE.BufferAttribute;
  let sum = 0;
  for (let i = 0; i < nrm.count; i++) sum += nrm.getY(i);
  if (sum < 0) {
    g.setIndex(idx.map((_, i) => idx[i - (i % 3) + (2 - (i % 3))]));
    g.computeVertexNormals();
  }
  return g;
}

export function buildPencil(anisotropy: number) {
  const g = new THREE.Group();
  const L = 15.5;
  const r = 0.37;
  const cedar = cedarTexture();
  cedar.anisotropy = anisotropy;
  cedar.repeat.set(1, 3);
  const wood = new THREE.MeshStandardMaterial({ map: cedar, roughness: 0.62, color: 0xffffff });
  const lacquer = new THREE.MeshPhysicalMaterial({ color: 0xd9c3a0, roughness: 0.45, clearcoat: 0.4, clearcoatRoughness: 0.4 });
  const lead = new THREE.MeshStandardMaterial({ color: 0x2a2a2c, roughness: 0.35, metalness: 0.4 });
  // hex body, a flat face down
  const body = new THREE.Mesh(new THREE.CylinderGeometry(r, r, L, 6, 1), [lacquer, wood, wood]);
  body.rotation.z = Math.PI / 2;
  body.rotation.x = Math.PI / 6;
  g.add(body);
  // sharpened cone (cedar) + graphite tip
  const coneL = 2.1;
  const cone = new THREE.Mesh(new THREE.CylinderGeometry(0.1, r, coneL, 6, 1), wood);
  cone.rotation.z = -Math.PI / 2;
  cone.rotation.x = Math.PI / 6;
  cone.position.x = L / 2 + coneL / 2;
  g.add(cone);
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.55, 12), lead);
  tip.rotation.z = -Math.PI / 2;
  tip.position.x = L / 2 + coneL + 0.27;
  g.add(tip);
  // cut end: graphite core
  const core = new THREE.Mesh(new THREE.CircleGeometry(0.1, 12), lead);
  core.rotation.y = -Math.PI / 2;
  core.position.x = -L / 2 - 0.002;
  g.add(core);
  const apothem = r * Math.cos(Math.PI / 6);
  g.position.y = apothem;
  return g;
}

export function buildHeadset() {
  // stood up: the band arches over, the headset rests on its ear cup and the far pad,
  // the boom curls down toward the book
  const g = new THREE.Group();
  const plastic = new THREE.MeshStandardMaterial({ color: 0x1c1c1e, roughness: 0.42, metalness: 0 });
  const foam = new THREE.MeshStandardMaterial({ color: 0x2b2b2d, roughness: 0.95 });
  const steel = new THREE.MeshStandardMaterial({ color: 0x8b8b8f, roughness: 0.3, metalness: 1 });
  const R = 7.6;
  const cupR = 2.7;
  const base = cupR; // cup rests on its rim: centre height = radius
  const band = new THREE.Mesh(new THREE.TorusGeometry(R, 0.34, 10, 72, Math.PI), plastic);
  band.scale.set(1, 1.12, 1);
  band.position.y = base;
  g.add(band);
  const steelBand = new THREE.Mesh(new THREE.TorusGeometry(R + 0.3, 0.1, 6, 72, Math.PI), steel);
  steelBand.scale.copy(band.scale);
  steelBand.position.y = base;
  g.add(steelBand);
  // ear cup: axis along x, pad facing the other end
  const shell = new THREE.Mesh(new THREE.CylinderGeometry(cupR, cupR * 0.92, 1.6, 40), plastic);
  shell.rotation.z = Math.PI / 2;
  shell.position.set(R + 0.6, base, 0);
  const pad = new THREE.Mesh(new THREE.TorusGeometry(cupR * 0.78, 0.6, 14, 40), foam);
  pad.rotation.y = Math.PI / 2;
  pad.position.set(R - 0.5, base, 0);
  g.add(shell, pad);
  // the far end: a small pad resting on the desk
  const padR = 1.7;
  const pad2 = new THREE.Mesh(new THREE.CylinderGeometry(padR, padR, 0.9, 28), foam);
  pad2.rotation.z = Math.PI / 2;
  pad2.position.set(-R - 0.1, padR, 0);
  g.add(pad2);
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, base - padR + 0.6, 10), plastic);
  arm.position.set(-R, (base + padR) / 2, 0);
  g.add(arm);
  // boom mic from the cup, curling toward the book (+z) and down
  const boom = new THREE.CatmullRomCurve3([
    new THREE.Vector3(R + 1.3, base - 0.6, 0.6),
    new THREE.Vector3(R + 1.8, base - 1.2, 3.6),
    new THREE.Vector3(R + 1.1, 1.6, 6.6),
    new THREE.Vector3(R - 1.2, 0.9, 8.6),
  ]);
  g.add(new THREE.Mesh(new THREE.TubeGeometry(boom, 40, 0.14, 8), plastic));
  const tipFoam = new THREE.Mesh(new THREE.CapsuleGeometry(0.42, 1.1, 6, 14), foam);
  const end = boom.getPointAt(1);
  const dir = boom.getTangentAt(1);
  tipFoam.position.copy(end).addScaledVector(dir, 0.55);
  tipFoam.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
  g.add(tipFoam);
  return g;
}

/**
 * Real card thickness for the tagline: the anti-aliased mask traced into sub-pixel outlines (marching squares
 * with linear edge interpolation), simplified, and extruded with a small bevel so the top edges catch light.
 */
export function taglineGeometry(mask: ImageData, widthCm: number, depth: number) {
  const { width: w, height: h, data } = mask;
  const c = widthCm / w;
  const baseRow = h * (296 / 360); // bottom of the joining tab = the hinge
  const v = (x: number, y: number) => (x < 0 || y < 0 || x >= w || y >= h ? 0 : data[(y * w + x) * 4 + 3] / 255);
  // edge-point ids: horizontal edge (x,y)-(x+1,y) = 2k, vertical (x,y)-(x,y+1) = 2k+1, k = y*(w+2)+x (grid padded by 1)
  const W2 = w + 2;
  const hid = (x: number, y: number) => ((y + 1) * W2 + (x + 1)) * 2;
  const vid = (x: number, y: number) => ((y + 1) * W2 + (x + 1)) * 2 + 1;
  const pts = new Map<number, [number, number]>();
  const adj = new Map<number, number[]>();
  const link = (a: number, b: number) => {
    (adj.get(a) ?? adj.set(a, []).get(a)!).push(b);
    (adj.get(b) ?? adj.set(b, []).get(b)!).push(a);
  };
  const lerpT = (v0: number, v1: number) => clamp01((0.5 - v0) / (v1 - v0 || 1e-6));
  for (let y = -1; y < h; y++) {
    for (let x = -1; x < w; x++) {
      const a = v(x, y);
      const b = v(x + 1, y);
      const cc = v(x + 1, y + 1);
      const d = v(x, y + 1);
      const k = (a >= 0.5 ? 8 : 0) | (b >= 0.5 ? 4 : 0) | (cc >= 0.5 ? 2 : 0) | (d >= 0.5 ? 1 : 0);
      if (k === 0 || k === 15) continue;
      const T = hid(x, y);
      const R = vid(x + 1, y);
      const B2 = hid(x, y + 1);
      const L = vid(x, y);
      if ((a >= 0.5) !== (b >= 0.5)) pts.set(T, [x + lerpT(a, b), y]);
      if ((b >= 0.5) !== (cc >= 0.5)) pts.set(R, [x + 1, y + lerpT(b, cc)]);
      if ((d >= 0.5) !== (cc >= 0.5)) pts.set(B2, [x + lerpT(d, cc), y + 1]);
      if ((a >= 0.5) !== (d >= 0.5)) pts.set(L, [x, y + lerpT(a, d)]);
      const centreIn = (a + b + cc + d) / 4 >= 0.5;
      if (k === 10) {
        if (centreIn) (link(T, R), link(B2, L));
        else (link(L, T), link(R, B2));
      } else if (k === 5) {
        if (centreIn) (link(L, T), link(R, B2));
        else (link(T, R), link(B2, L));
      } else {
        const e: number[] = [];
        if ((a >= 0.5) !== (b >= 0.5)) e.push(T);
        if ((b >= 0.5) !== (cc >= 0.5)) e.push(R);
        if ((d >= 0.5) !== (cc >= 0.5)) e.push(B2);
        if ((a >= 0.5) !== (d >= 0.5)) e.push(L);
        link(e[0], e[1]);
      }
    }
  }
  // chain edge points into closed loops
  const seen = new Set<number>();
  const loops: [number, number][][] = [];
  for (const start of adj.keys()) {
    if (seen.has(start)) continue;
    const loop: [number, number][] = [];
    let prev = -1;
    let cur = start;
    while (!seen.has(cur)) {
      seen.add(cur);
      loop.push(pts.get(cur)!);
      const n = adj.get(cur)!;
      const nx = n[0] !== prev ? n[0] : n[1];
      prev = cur;
      cur = nx;
    }
    if (loop.length > 8) loops.push(simplifyLoop(loop, 0.28));
  }
  // nesting: even depth = outline, odd depth = counter (hole) of its immediate parent
  const area = (p: [number, number][]) => p.reduce((s, q, i) => s + q[0] * p[(i + 1) % p.length][1] - p[(i + 1) % p.length][0] * q[1], 0) / 2;
  const inside = (pt: [number, number], poly: [number, number][]) => {
    let r = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [xi, yi] = poly[i];
      const [xj, yj] = poly[j];
      if (yi > pt[1] !== yj > pt[1] && pt[0] < ((xj - xi) * (pt[1] - yi)) / (yj - yi) + xi) r = !r;
    }
    return r;
  };
  const areas = loops.map((l) => Math.abs(area(l)));
  const parents = loops.map((l, i) => {
    let best = -1;
    loops.forEach((o, j) => {
      if (j !== i && areas[j] > areas[i] && inside(l[0], o) && (best < 0 || areas[j] < areas[best])) best = j;
    });
    return best;
  });
  const depthOf = (i: number): number => (parents[i] < 0 ? 0 : 1 + depthOf(parents[i]));
  const toV = (p: [number, number][]) => p.map(([x, y]) => new THREE.Vector2(x * c - widthCm / 2, (baseRow - y) * c));
  const shapes = new Map<number, THREE.Shape>();
  loops.forEach((l, i) => {
    if (depthOf(i) % 2 === 0) shapes.set(i, new THREE.Shape(toV(l)));
  });
  loops.forEach((l, i) => {
    if (depthOf(i) % 2 === 1) shapes.get(parents[i])?.holes.push(new THREE.Path(toV(l)));
  });
  const bevel = 0.01;
  const g = new ExtrudeGeometry([...shapes.values()], {
    depth: depth - bevel * 2,
    bevelEnabled: true,
    bevelThickness: bevel,
    bevelSize: 0.008,
    bevelSegments: 2,
    curveSegments: 1,
  });
  g.translate(0, 0, -depth / 2 + bevel);
  g.computeVertexNormals();
  return g;
}

const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);

/** Ramer–Douglas–Peucker on a closed loop (tolerance in mask px). */
function simplifyLoop(p: [number, number][], eps: number): [number, number][] {
  const rdp = (s: [number, number][]): [number, number][] => {
    if (s.length < 3) return s;
    const [ax, ay] = s[0];
    const [bx, by] = s[s.length - 1];
    const dx = bx - ax;
    const dy = by - ay;
    const L = Math.hypot(dx, dy) || 1e-6;
    let m = 0;
    let mi = 0;
    for (let i = 1; i < s.length - 1; i++) {
      const dd = Math.abs((s[i][0] - ax) * dy - (s[i][1] - ay) * dx) / L;
      if (dd > m) (m = dd), (mi = i);
    }
    if (m <= eps) return [s[0], s[s.length - 1]];
    const l = rdp(s.slice(0, mi + 1));
    return [...l.slice(0, -1), ...rdp(s.slice(mi))];
  };
  const half = Math.floor(p.length / 2);
  const a = rdp(p.slice(0, half + 1));
  const b = rdp([...p.slice(half), p[0]]);
  return [...a.slice(0, -1), ...b.slice(0, -1)];
}

/** Legacy run-merged boxes (kept for reference; unused). */
export function taglineBoxes(mask: ImageData, widthCm: number, depth: number) {
  const { width: w, height: h, data } = mask;
  const c = widthCm / w;
  const baseRow = h * (296 / 360);
  type Box = { x0: number; x1: number; r0: number; r1: number };
  const done: Box[] = [];
  let open = new Map<string, Box>();
  for (let r = 0; r < h; r++) {
    const next = new Map<string, Box>();
    let x = 0;
    while (x < w) {
      while (x < w && data[(r * w + x) * 4 + 3] < 128) x++;
      if (x >= w) break;
      const x0 = x;
      while (x < w && data[(r * w + x) * 4 + 3] >= 128) x++;
      const key = `${x0},${x}`;
      const b = open.get(key);
      if (b) {
        b.r1 = r + 1;
        next.set(key, b);
        open.delete(key);
      } else next.set(key, { x0, x1: x, r0: r, r1: r + 1 });
    }
    open.forEach((b) => done.push(b));
    open = next;
  }
  open.forEach((b) => done.push(b));
  const pos: number[] = [];
  const nrm: number[] = [];
  const quad = (a: number[], b: number[], cc: number[], d: number[], n: number[]) => {
    pos.push(...a, ...b, ...cc, ...a, ...cc, ...d);
    for (let i = 0; i < 6; i++) nrm.push(...n);
  };
  const z0 = -depth / 2;
  const z1 = depth / 2;
  for (const b of done) {
    const X0 = b.x0 * c - widthCm / 2;
    const X1 = b.x1 * c - widthCm / 2;
    const Y1 = (baseRow - b.r0) * c;
    const Y0 = (baseRow - b.r1) * c;
    quad([X0, Y0, z1], [X1, Y0, z1], [X1, Y1, z1], [X0, Y1, z1], [0, 0, 1]);
    quad([X1, Y0, z0], [X0, Y0, z0], [X0, Y1, z0], [X1, Y1, z0], [0, 0, -1]);
    quad([X0, Y1, z1], [X1, Y1, z1], [X1, Y1, z0], [X0, Y1, z0], [0, 1, 0]);
    quad([X0, Y0, z0], [X1, Y0, z0], [X1, Y0, z1], [X0, Y0, z1], [0, -1, 0]);
    quad([X1, Y0, z1], [X1, Y0, z0], [X1, Y1, z0], [X1, Y1, z1], [1, 0, 0]);
    quad([X0, Y0, z0], [X0, Y0, z1], [X0, Y1, z1], [X0, Y1, z0], [-1, 0, 0]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("normal", new THREE.Float32BufferAttribute(nrm, 3));
  return g;
}

/** The turning leaf: arc-length curl, 48 × 16, front + back sharing one geometry. */
export type Leaf = {
  group: THREE.Group;
  pick: THREE.Mesh[];
  /** turn 0 → 1 = θ 0 → π. */
  update: (turn: number) => void;
};
export const LEAF_TOP = B.board + B.block + 0.006;
export const LEAF_DROP = LEAF_TOP - 1.62; // lands on the open endpaper
export function buildLeaf(front: THREE.Material, back: THREE.Material, yTop = LEAF_TOP, yLand = LEAF_TOP - LEAF_DROP): Leaf {
  const NX = 48;
  const NZ = 16;
  const W = B.pageW;
  const D = B.pageD;
  const pos = new Float32Array((NX + 1) * (NZ + 1) * 3);
  const uv = new Float32Array((NX + 1) * (NZ + 1) * 2);
  const idx: number[] = [];
  for (let j = 0; j <= NZ; j++) {
    for (let i = 0; i <= NX; i++) {
      const k = j * (NX + 1) + i;
      uv[k * 2] = i / NX;
      uv[k * 2 + 1] = 1 - j / NZ;
      if (i < NX && j < NZ) {
        const a = k;
        const b = k + 1;
        const cc = k + NX + 1;
        const d = cc + 1;
        idx.push(a, cc, b, b, cc, d); // normal +y when flat
      }
    }
  }
  const geo = new THREE.BufferGeometry();
  const pAttr = new THREE.BufferAttribute(pos, 3);
  pAttr.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute("position", pAttr);
  geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  geo.setIndex(idx);
  const group = new THREE.Group();
  const f = new THREE.Mesh(geo, front);
  const b = new THREE.Mesh(geo, back);
  group.add(f, b);
  const hx = -W / 2;
  let last = -1;
  const update = (turn: number) => {
    const t = clamp(turn);
    if (Math.abs(t - last) < 1e-5) return;
    last = t;
    const th = t * Math.PI;
    const land = smoothstep(0.78 * Math.PI, Math.PI, th);
    const lift = smoothstep(0, 0.2 * Math.PI, th) * (1 - land);
    const du = W / NX;
    for (let j = 0; j <= NZ; j++) {
      const zf = -1 + (2 * j) / NZ; // −1 far edge … +1 reader edge
      const z = (zf * D) / 2;
      // the dragged (reader-side) corner leads
      const bend = 0.95 * (1 + 0.28 * zf) * lift;
      let x = hx;
      let y = yTop;
      for (let i = 0; i <= NX; i++) {
        const u = i * du;
        const k = (j * (NX + 1) + i) * 3;
        const dip = -(yTop - yLand) * land * smoothstep(0, 3.2, u);
        pos[k] = x;
        pos[k + 1] = y + dip;
        pos[k + 2] = z;
        const um = (u + du * 0.5) / W;
        const phi = th + bend * Math.sin(th) * um * um;
        x += Math.cos(phi) * du;
        y += Math.sin(phi) * du;
      }
    }
    pAttr.needsUpdate = true;
    geo.computeVertexNormals();
    geo.computeBoundingSphere();
  };
  update(0);
  return { group, pick: [f, b], update };
}

/** The conferences hall: seven card layers facing the reader, hinged at their base, rising back to front. */
export type LayerDef = {
  name: string;
  z: number;
  w: number;
  h: number;
  ppc?: number;
  tint?: number;
  draw: (c: CanvasRenderingContext2D, f: Fonts) => void;
};
export const HALL: LayerDef[] = [
  {
    name: "L7 back wall · jali",
    z: -8.3,
    w: 25,
    h: 9.5,
    draw: (c) => {
      const w = 25;
      const h = 9.5;
      c.fillStyle = "#fff";
      // cusped top edge
      c.beginPath();
      c.moveTo(0, h);
      c.lineTo(0, 0.9);
      for (let x = 0; x < w; x += 1.25) c.quadraticCurveTo(x + 0.625, -0.2, x + 1.25, 0.9);
      c.lineTo(w, h);
      c.closePath();
      c.fill();
      // laser-cut jali border: quatrefoil + diamond cells
      c.globalCompositeOperation = "destination-out";
      const cell = (cx: number, cy: number) => {
        for (let q = 0; q < 4; q++) {
          const a = (q * Math.PI) / 2;
          c.beginPath();
          c.arc(cx + Math.cos(a) * 0.16, cy + Math.sin(a) * 0.16, 0.14, 0, Math.PI * 2);
          c.fill();
        }
        c.beginPath();
        c.moveTo(cx + 0.45, cy);
        c.lineTo(cx + 0.45 + 0.07, cy - 0.07);
        c.lineTo(cx + 0.45 + 0.14, cy);
        c.lineTo(cx + 0.45 + 0.07, cy + 0.07);
        c.fill();
      };
      const s = 0.9;
      for (let y = 1.6; y < h - 0.8; y += s) {
        for (let x = 0.8; x < w - 0.6; x += s) {
          const border = y < 1.6 + s * 2 || x < 0.8 + s * 2 || x > w - 0.6 - s * 2;
          if (border) cell(x + 0.2, y);
        }
      }
      c.globalCompositeOperation = "source-over";
    },
  },
  {
    name: "L6 stage · LED wall · lectern · florals",
    z: -5.6,
    w: 22,
    h: 7.4,
    draw: (c) => {
      const h = 7.4;
      c.fillStyle = "#fff";
      c.fillRect(0.8, h - 1.3, 20.4, 1.3); // platform
      // LED wall: a frame on two legs; the slats live in the opening (their own flipping mesh)
      c.fillRect(LED.x0 - 0.4, 0.3, LED.x1 - LED.x0 + 0.8, h - 1.3 - 0.3);
      // lectern: tapered body, sloped top, a scored panel
      c.beginPath();
      c.moveTo(16.95, h - 1.3);
      c.lineTo(17.15, h - 3.55);
      c.lineTo(16.95, h - 3.8);
      c.lineTo(18.55, h - 3.95);
      c.lineTo(18.35, h - 3.55);
      c.lineTo(18.55, h - 1.3);
      c.fill();
      // florals: an urn, stems, open paper flowers
      for (const fx of [3.2, 19.9]) {
        c.beginPath();
        c.moveTo(fx - 0.55, h - 2.3);
        c.quadraticCurveTo(fx - 0.6, h - 1.4, fx - 0.3, h - 1.3);
        c.lineTo(fx + 0.3, h - 1.3);
        c.quadraticCurveTo(fx + 0.6, h - 1.4, fx + 0.55, h - 2.3);
        c.fill();
        c.lineWidth = 0.07;
        c.strokeStyle = "#fff";
        const heads: [number, number, number][] = [
          [-0.75, -4.3, 0.42], [0.1, -4.75, 0.5], [0.8, -4.2, 0.4], [-0.3, -3.55, 0.38], [0.55, -3.45, 0.34], [-1.0, -3.2, 0.3], [1.05, -3.15, 0.28],
        ];
        for (const [dx, dy, rr] of heads) {
          c.beginPath();
          c.moveTo(fx, h - 2.3);
          c.quadraticCurveTo(fx + dx * 0.3, h + dy * 0.6, fx + dx, h + dy);
          c.stroke();
          for (let i = 0; i < 6; i++) {
            const a = (i / 6) * Math.PI * 2 + dx;
            c.beginPath();
            c.ellipse(fx + dx + Math.cos(a) * rr * 0.55, h + dy + Math.sin(a) * rr * 0.55, rr * 0.5, rr * 0.3, a, 0, Math.PI * 2);
            c.fill();
          }
        }
        c.globalCompositeOperation = "destination-out";
        for (const [dx, dy, rr] of heads) {
          c.beginPath();
          c.arc(fx + dx, h + dy, rr * 0.16, 0, Math.PI * 2);
          c.fill();
        }
        c.globalCompositeOperation = "source-over";
      }
      c.globalCompositeOperation = "destination-out";
      c.fillRect(LED.x0, LED.y0, LED.x1 - LED.x0, LED.y1 - LED.y0); // the opening for the slats
      c.fillRect(1.0, h - 1.05, 20, 0.04); // platform lip score
      c.fillRect(17.35, h - 3.2, 1.0, 0.035); // lectern panel
      c.fillRect(17.35, h - 1.7, 1.0, 0.035);
      c.globalCompositeOperation = "source-over";
    },
  },
  ...[-3.0, -1.1, 0.8].map((z, r) => ({
    name: `L${5 - r} row`,
    z,
    w: 22,
    h: 1.9,
    ppc: 72,
    draw: (c: CanvasRenderingContext2D) => {
      // one strip of chair backs: scalloped tops, clear gaps between chairs, a thin seat rail joining them
      const rowW = 18.6 + r * 1.2; // rows fan out toward the reader
      const x0 = (22 - rowW) / 2;
      const pitch = 1.24;
      const cw = 0.86;
      const n = Math.floor(rowW / pitch);
      const off = x0 + (rowW - n * pitch) / 2 + (pitch - cw) / 2;
      c.fillStyle = "#fff";
      c.fillRect(x0, 1.62, rowW, 0.28);
      for (let i = 0; i < n; i++) {
        const x = off + i * pitch;
        if (Math.abs(x + cw / 2 - 11) < pitch * 0.6) continue; // centre aisle
        const top = 0.22;
        c.beginPath();
        c.moveTo(x, 1.66);
        c.lineTo(x, top + 0.28);
        // scalloped crest: two lobes and a dip
        c.quadraticCurveTo(x, top, x + cw * 0.25, top);
        c.quadraticCurveTo(x + cw * 0.5, top, x + cw * 0.5, top + 0.12);
        c.quadraticCurveTo(x + cw * 0.5, top, x + cw * 0.75, top);
        c.quadraticCurveTo(x + cw, top, x + cw, top + 0.28);
        c.lineTo(x + cw, 1.66);
        c.closePath();
        c.fill();
        // hand slot near the crest + a scored seat line
        c.globalCompositeOperation = "destination-out";
        c.beginPath();
        c.roundRect(x + cw * 0.3, top + 0.34, cw * 0.4, 0.13, 0.065);
        c.fill();
        c.fillRect(x + 0.08, 1.2, cw - 0.16, 0.035);
        c.globalCompositeOperation = "source-over";
      }
    },
  })),
  {
    name: "L2 registration backdrop",
    z: 3.3,
    w: 16,
    h: 4.6,
    draw: (c, f) => {
      c.fillStyle = "#fff";
      c.fillRect(0, 0, 16, 4.1);
      c.fillRect(1.2, 4.1, 0.5, 0.5);
      c.fillRect(14.3, 4.1, 0.5, 0.5);
      c.globalCompositeOperation = "destination-out";
      c.font = `700 1.05px ${f.mono}`;
      c.textAlign = "center";
      c.letterSpacing = "0.2px";
      c.fillText("REGISTRATION", 8, 2.55);
      c.globalCompositeOperation = "source-over";
    },
  },
  {
    name: "crew · five in violet",
    z: 4.7,
    w: 19,
    h: 2.6,
    ppc: 120,
    tint: 0x2a0d6e,
    draw: (c) => {
      const kinds: Kind[] = ["shirt", "kurta", "shirt", "sari", "shirt"];
      const xs = [2.8, 5.75, 9.5, 12.45, 16.3];
      xs.forEach((x, i) => person(c, x, 2.45, 2.2 + ((i * 37) % 5) * 0.03, kinds[i], "lanyard", i * 11 + 3));
      c.fillStyle = "#fff";
      c.fillRect(1.5, 2.43, 16, 0.17);
    },
  },
  {
    name: "L1 registration desk · six laptops",
    z: 6.3,
    w: 19,
    h: 2.7,
    ppc: 72,
    draw: (c) => {
      c.fillStyle = "#fff";
      c.fillRect(0.5, 1.2, 18, 1.5);
      for (let i = 0; i < 6; i++) {
        // a folded-card laptop: open screen on a thin base
        const x = 1.95 + i * 2.95;
        c.fillRect(x - 0.12, 1.08, 1.64, 0.14);
        c.beginPath();
        c.moveTo(x + 0.04, 1.1);
        c.lineTo(x + 0.14, 0.2);
        c.lineTo(x + 1.26, 0.2);
        c.lineTo(x + 1.36, 1.1);
        c.fill();
      }
      c.globalCompositeOperation = "destination-out";
      c.fillRect(0.5, 1.5, 18, 0.045); // counter lip score
      for (let i = 1; i < 6; i++) c.fillRect(0.5 + i * 3, 1.62, 0.035, 1.0); // desk joints
      for (let i = 0; i < 6; i++) {
        const x = 1.95 + i * 2.95;
        c.beginPath(); // screen: a cut inset leaves the bezel
        c.moveTo(x + 0.22, 1.0);
        c.lineTo(x + 0.29, 0.34);
        c.lineTo(x + 1.11, 0.34);
        c.lineTo(x + 1.18, 1.0);
        c.fill();
      }
      c.globalCompositeOperation = "source-over";
    },
  },
  {
    name: "queue · delegates",
    z: 8.1,
    w: 19,
    h: 2.4,
    ppc: 120,
    draw: (c) => {
      const kinds: Kind[] = ["suit", "sari", "shirt", "kurta"];
      const props: Prop[] = ["tote", "none", "backpack", "none", "phone"];
      let s = 5;
      for (let d = 0; d < 6; d++) {
        const cx = 2.65 + d * 2.95;
        const n = d % 2 ? 4 : 3;
        for (let k = 0; k < n; k++) {
          s = (s * 16807) % 2147483647;
          const kind = kinds[(s >> 3) % 4];
          const prop = props[(s >> 7) % 5];
          const x = cx + (k - (n - 1) / 2) * 0.62 + (((s >> 11) % 9) - 4) * 0.02;
          person(c, x, 2.26, 1.95 + ((s >> 5) % 7) * 0.035, kind, prop, s);
        }
      }
      c.fillStyle = "#fff";
      c.fillRect(0.6, 2.24, 17.8, 0.16);
    },
  },
];

/** LED wall opening on the stage layer, in that layer's canvas cm (origin top-left). */
export const LED = { x0: 6.4, x1: 15.6, y0: 0.7, y1: 5.74, n: 12 };

export type Kind = "shirt" | "suit" | "kurta" | "sari";
export type Prop = "none" | "lanyard" | "tote" | "backpack" | "phone" | "cheer" | "phoneup" | "suitcase" | "wave";
/** A papercut figure, ~8 heads tall, feet on yb. Slender illustration proportions; cut lines carry the detail. */
export function person(c: CanvasRenderingContext2D, x: number, yb: number, H: number, kind: Kind, prop: Prop, seed: number) {
  const hd = H / 8;
  const r = hd / 2;
  const top = yb - H;
  const female = kind === "sari" || (kind === "kurta" && seed % 2 === 0);
  const sw = H * (kind === "suit" ? 0.125 : female ? 0.1 : 0.115); // shoulder half-width
  const sh = top + hd * 1.45; // shoulder line
  const ww = H * (female ? 0.058 : 0.07);
  const wy = yb - H * 0.54;
  c.fillStyle = "#fff";
  // head + neck
  c.beginPath();
  c.ellipse(x, top + r, r * 0.84, r, 0, 0, Math.PI * 2);
  c.fill();
  c.fillRect(x - r * 0.32, top + hd * 0.85, r * 0.64, hd * 0.7);
  if (female) {
    c.beginPath(); // bun at the nape
    c.arc(x + r * 0.2, top + hd * 0.95, r * 0.5, 0, Math.PI * 2);
    c.fill();
  }
  // torso: rounded shoulders to the waist
  const torso = (hem: number, hemW: number) => {
    c.beginPath();
    c.moveTo(x - sw * 0.55, sh - hd * 0.12);
    c.quadraticCurveTo(x - sw, sh - hd * 0.1, x - sw, sh + hd * 0.25);
    c.lineTo(x - ww, wy);
    c.lineTo(x - hemW, hem);
    c.lineTo(x + hemW, hem);
    c.lineTo(x + ww, wy);
    c.lineTo(x + sw, sh + hd * 0.25);
    c.quadraticCurveTo(x + sw, sh - hd * 0.1, x + sw * 0.55, sh - hd * 0.12);
    c.closePath();
    c.fill();
  };
  const legs = (from: number, hipW: number, ankleW: number) => {
    c.beginPath();
    c.moveTo(x - hipW, from);
    c.lineTo(x - ankleW - H * 0.012, yb - H * 0.02);
    c.lineTo(x - H * 0.008, yb - H * 0.02);
    c.lineTo(x - H * 0.006, yb - H * 0.44);
    c.lineTo(x + H * 0.006, yb - H * 0.44);
    c.lineTo(x + H * 0.008, yb - H * 0.02);
    c.lineTo(x + ankleW + H * 0.012, yb - H * 0.02);
    c.lineTo(x + hipW, from);
    c.closePath();
    c.fill();
    c.fillRect(x - ankleW - H * 0.02, yb - H * 0.025, ankleW + H * 0.012, H * 0.025);
    c.fillRect(x + H * 0.008, yb - H * 0.025, ankleW + H * 0.012, H * 0.025);
  };
  if (kind === "sari") {
    torso(yb - H * 0.46, ww * 1.05);
    c.beginPath(); // skirt to the ankle, a slight flare
    c.moveTo(x - ww * 1.05, yb - H * 0.47);
    c.quadraticCurveTo(x - ww * 1.35, yb - H * 0.2, x - H * 0.085, yb - H * 0.015);
    c.lineTo(x + H * 0.085, yb - H * 0.015);
    c.quadraticCurveTo(x + ww * 1.35, yb - H * 0.2, x + ww * 1.05, yb - H * 0.47);
    c.fill();
    c.beginPath(); // the pallu falling from the left shoulder past the elbow
    c.moveTo(x - sw * 0.7, sh - hd * 0.1);
    c.quadraticCurveTo(x - sw * 1.45, sh + hd * 1.2, x - sw * 1.25, yb - H * 0.4);
    c.lineTo(x - sw * 0.85, yb - H * 0.42);
    c.lineTo(x - sw * 0.6, sh + hd * 0.4);
    c.fill();
  } else if (kind === "kurta") {
    torso(yb - H * 0.27, H * 0.105);
    legs(yb - H * 0.3, H * 0.06, H * 0.028);
  } else if (kind === "suit") {
    torso(yb - H * 0.42, H * 0.1);
    legs(yb - H * 0.45, H * 0.08, H * 0.04);
  } else {
    torso(yb - H * 0.46, ww * 1.1);
    legs(yb - H * 0.48, H * 0.075, H * 0.036);
  }
  // arms: slender, a hair apart from the body
  const arm = (side: number, bent: boolean) => {
    const ax = x + side * (sw + H * 0.012);
    c.beginPath();
    c.moveTo(ax - side * H * 0.03, sh + hd * 0.05);
    c.quadraticCurveTo(ax + side * H * 0.012, sh + hd * 0.1, ax + side * H * 0.008, sh + hd * 0.6);
    if (bent) {
      c.lineTo(ax - side * H * 0.02, sh - hd * 0.2);
      c.lineTo(ax - side * H * 0.045, sh - hd * 0.15);
      c.lineTo(ax - side * H * 0.03, sh + hd * 0.7);
    } else {
      c.lineTo(ax + side * H * 0.004, yb - H * 0.43);
      c.lineTo(ax - side * H * 0.026, yb - H * 0.43);
    }
    c.closePath();
    c.fill();
  };
  // raised arm: shoulder → hand above the head; lean spreads it outward
  const armUp = (side: number, lean: number, reach = 1) => {
    const ax = x + side * (sw - H * 0.012);
    const hx = ax + side * (H * 0.06 + lean);
    const hy = top - hd * 0.75 * reach + hd * (1 - reach) * 1.2;
    c.beginPath();
    c.moveTo(ax - side * H * 0.03, sh + hd * 0.3);
    c.lineTo(ax + side * H * 0.028, sh + hd * 0.05);
    c.lineTo(hx + side * H * 0.012, hy);
    c.lineTo(hx - side * H * 0.02, hy + H * 0.006);
    c.closePath();
    c.fill();
    c.beginPath();
    c.arc(hx - side * H * 0.004, hy - H * 0.008, H * 0.019, 0, Math.PI * 2);
    c.fill();
    return [hx, hy] as const;
  };
  const lean = ((seed >> 4) % 7) * H * 0.006;
  if (prop === "cheer") {
    armUp(-1, lean, 1);
    armUp(1, lean * 0.8, 0.95);
  } else if (prop === "phoneup") {
    arm(-1, false);
    const [hx, hy] = armUp(1, lean * 0.4 - H * 0.03, 0.9);
    c.fillRect(hx - H * 0.022, hy - H * 0.075, H * 0.04, H * 0.068);
  } else if (prop === "wave") {
    arm(-1, false);
    armUp(1, lean + H * 0.02, 0.8);
  } else {
    arm(-1, false);
    arm(1, prop === "phone");
  }
  if (prop === "suitcase") {
    const bx = x + sw + H * 0.07;
    c.beginPath();
    c.roundRect(bx - H * 0.02, yb - H * 0.3, H * 0.15, H * 0.28, H * 0.02);
    c.fill();
    c.fillRect(bx + H * 0.045, yb - H * 0.42, H * 0.012, H * 0.13);
    c.fillRect(bx + H * 0.02, yb - H * 0.43, H * 0.06, H * 0.012);
  }
  if (prop === "tote") {
    const tx = x + sw + H * 0.03;
    c.fillRect(tx - H * 0.02, yb - H * 0.5, H * 0.11, H * 0.12);
    c.lineWidth = H * 0.008;
    c.strokeStyle = "#fff";
    c.beginPath();
    c.moveTo(tx, yb - H * 0.5);
    c.lineTo(x + sw * 0.6, sh);
    c.stroke();
  }
  c.globalCompositeOperation = "destination-out";
  c.lineWidth = H * 0.008;
  c.strokeStyle = "#000";
  if (prop === "lanyard") {
    c.beginPath();
    c.moveTo(x - sw * 0.35, sh - hd * 0.05);
    c.lineTo(x, sh + hd * 1.0);
    c.lineTo(x + sw * 0.35, sh - hd * 0.05);
    c.stroke();
    c.fillRect(x - H * 0.024, sh + hd * 1.02, H * 0.048, H * 0.06);
  }
  if (prop === "backpack") {
    c.beginPath();
    c.roundRect(x - sw * 0.6, sh + hd * 0.25, sw * 1.2, hd * 1.6, hd * 0.3);
    c.stroke();
  }
  if (kind === "sari") {
    c.beginPath(); // the drape line across the back
    c.moveTo(x - sw * 0.5, sh);
    c.quadraticCurveTo(x, sh + hd * 0.9, x + ww, wy + hd * 0.2);
    c.stroke();
  }
  if (kind === "suit") {
    c.beginPath(); // jacket vent + collar
    c.moveTo(x, yb - H * 0.42);
    c.lineTo(x, yb - H * 0.5);
    c.moveTo(x - sw * 0.45, sh - hd * 0.05);
    c.lineTo(x, sh + hd * 0.25);
    c.lineTo(x + sw * 0.45, sh - hd * 0.05);
    c.stroke();
  }
  c.globalCompositeOperation = "source-over";
}

/** Printed back of the LED slats: "Welcome", read once every slat has flipped. */
function welcomeCanvas(f: Fonts) {
  const W = LED.x1 - LED.x0;
  const Hh = LED.y1 - LED.y0;
  const ppc = 90;
  const cv = document.createElement("canvas");
  cv.width = Math.round(W * ppc);
  cv.height = Math.round(Hh * ppc);
  const ctx = cv.getContext("2d")!;
  const glow = document.createElement("canvas");
  glow.width = cv.width;
  glow.height = cv.height;
  const gtx = glow.getContext("2d")!;
  ctx.fillStyle = "#2c2723";
  ctx.fillRect(0, 0, cv.width, cv.height);
  gtx.fillStyle = "#000";
  gtx.fillRect(0, 0, cv.width, cv.height);
  for (const t of [ctx, gtx]) {
    t.fillStyle = t === ctx ? "#f1e9dc" : "#fff";
    t.textAlign = "center";
    t.textBaseline = "middle";
    t.font = `400 ${Math.round(Hh * ppc * 0.42)}px ${f.display}`;
    t.fillText("Welcome", cv.width / 2, cv.height * 0.5);
    t.font = `400 ${Math.round(Hh * ppc * 0.06)}px ${f.mono}`;
    t.fillText("DOORS 08:00", cv.width / 2, cv.height * 0.82);
  }
  const map = new THREE.CanvasTexture(cv);
  map.colorSpace = THREE.SRGBColorSpace;
  const emissive = new THREE.CanvasTexture(glow);
  emissive.colorSpace = THREE.SRGBColorSpace;
  return { map, emissive };
}

type Slats = { mesh: THREE.Mesh; mat: THREE.MeshStandardMaterial; update: (p: number) => void };
/** The LED wall as twelve slats that each turn over on their long axis, staggered top to bottom. One mesh. */
function buildSlats(layerW: number, layerH: number, fonts: Fonts): Slats {
  const W = LED.x1 - LED.x0;
  const sh = (LED.y1 - LED.y0) / LED.n;
  const hh = sh * 0.47;
  const xL = LED.x0 - layerW / 2;
  const pos = new Float32Array(LED.n * 8 * 3);
  const uv = new Float32Array(LED.n * 8 * 2);
  const idx: number[] = [];
  const g = new THREE.BufferGeometry();
  for (let j = 0; j < LED.n; j++) {
    const b = j * 8;
    const yc = sh * (j + 0.5); // from the top of the opening
    for (let q = 0; q < 8; q++) {
      const xr = q % 4 === 0 || q % 4 === 3 ? 0 : 1;
      const top = q % 4 < 2 ? 1 : 0; // 0,1 top ; 2,3 bottom
      const v = top ? hh : -hh;
      uv[(b + q) * 2] = xr;
      // back face: texture v follows where the vertex ENDS after the flip (it swaps top ↔ bottom)
      uv[(b + q) * 2 + 1] = q < 4 ? 0.5 : 1 - (yc + v) / (LED.y1 - LED.y0);
    }
    // vertices per face: 0 TL · 1 TR · 2 BR · 3 BL
    idx.push(b, b + 2, b + 1, b, b + 3, b + 2); // front: faces +z
    idx.push(b + 4, b + 5, b + 6, b + 4, b + 6, b + 7); // back: faces −z until flipped
  }
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  // two index ranges: all fronts (paper), then all backs (printed)
  const front: number[] = [];
  const back: number[] = [];
  for (let j = 0; j < LED.n; j++) {
    front.push(...idx.slice(j * 12, j * 12 + 6));
    back.push(...idx.slice(j * 12 + 6, j * 12 + 12));
  }
  g.setIndex([...front, ...back]);
  g.clearGroups();
  g.addGroup(0, front.length, 0);
  g.addGroup(front.length, back.length, 1);
  const tex = welcomeCanvas(fonts);
  const frontMat = paperMaterial({ translucency: 0.3 });
  const mat = new THREE.MeshStandardMaterial({
    map: tex.map,
    emissiveMap: tex.emissive,
    // the LED wall reads cool white against the warm lamp
    emissive: new THREE.Color(0.86, 0.93, 1),
    emissiveIntensity: 0,
    roughness: 0.85,
  });
  const mesh = new THREE.Mesh(g, [frontMat, mat]);
  const pA = g.getAttribute("position") as THREE.BufferAttribute;
  let last = -1;
  const update = (p: number) => {
    if (Math.abs(p - last) < 1e-5) return;
    last = p;
    for (let j = 0; j < LED.n; j++) {
      const s = clamp((p - j * 0.045) / 0.5);
      const a = ease.inOutCubic(s) * Math.PI + Math.sin(s * Math.PI) * 0.12;
      const yc = layerH - (LED.y0 + sh * (j + 0.5));
      for (let q = 0; q < 8; q++) {
        const xr = q % 4 === 0 || q % 4 === 3 ? 0 : 1;
        const v = q % 4 < 2 ? hh : -hh;
        const k = (j * 8 + q) * 3;
        pos[k] = xL + xr * W;
        pos[k + 1] = yc + v * Math.cos(a);
        pos[k + 2] = 0.035 + v * Math.sin(a);
      }
    }
    pA.needsUpdate = true;
    g.computeVertexNormals();
    g.computeBoundingSphere();
  };
  update(0);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return { mesh, mat, update };
}

export type Hall = {
  group: THREE.Group;
  update: (q: number, visible: boolean) => void;
  /** pull 0 → 1: the queue slides to the desks, the slats flip; glow 0 → 1 lights the LED wall. */
  setPull: (p: number, glow: number) => void;
  tab: THREE.Mesh;
};
export function buildHall(fonts: Fonts, anisotropy: number): Hall {
  const group = new THREE.Group();
  const pivots: THREE.Group[] = [];
  const top = B.board + B.block;
  let queue: THREE.Object3D | null = null;
  let slats: Slats | null = null;
  HALL.forEach((l, k) => {
    const tex = cutCard(l.w, l.h, (c) => l.draw(c, fonts), l.ppc ?? 64);
    tex.anisotropy = anisotropy;
    const geo = new THREE.PlaneGeometry(l.w, l.h);
    geo.translate(0, l.h / 2, 0);
    const mesh = new THREE.Mesh(
      geo,
      paperMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide, translucency: l.tint ? 0.25 : 0.6, color: l.tint ?? PAPER }),
    );
    mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.5 });
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    const p = new THREE.Group();
    // flat: back layers on top of the stack
    p.position.set(0.8, top + 0.01 + (HALL.length - 1 - k) * 0.015, l.z);
    p.add(mesh);
    if (l.name.startsWith("queue")) queue = mesh;
    if (l.name.startsWith("L6")) {
      slats = buildSlats(l.w, l.h, fonts);
      p.add(slats.mesh);
    }
    group.add(p);
    pivots.push(p);
  });
  const step = 0.5 / (HALL.length - 1);
  // dusk practical: a warm strip behind the jali wall (seen through the cut cells) and the dots it throws forward
  const glowGeo = new THREE.PlaneGeometry(24, 8.2);
  glowGeo.translate(0, 4.3, 0);
  const glowMat = new THREE.MeshBasicMaterial({ color: kelvin(2600).multiplyScalar(3.2), transparent: true, opacity: 0, depthWrite: false });
  const glowStrip = new THREE.Mesh(glowGeo, glowMat);
  glowStrip.position.z = -0.7;
  pivots[0].add(glowStrip);
  const dotTex = canvasTexture(1024, 256, (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    const s = w / 25;
    const dot = (x: number, y: number, rx: number, ry: number, a: number) => {
      const g = ctx.createRadialGradient(x, y, 0, x, y, rx);
      g.addColorStop(0, `rgba(255,236,205,${a})`);
      g.addColorStop(1, "rgba(255,236,205,0)");
      ctx.save();
      ctx.translate(x, y);
      ctx.scale(1, ry / rx);
      ctx.translate(-x, -y);
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, rx, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    };
    for (let r = 0; r < 2; r++) {
      for (let x = 1.0; x < 24.4; x += 0.9) dot(x * s, (0.28 + r * 0.26) * h, 0.2 * s, (0.5 + r * 0.3) * 0.2 * s * 2.2, 0.55 - r * 0.15);
    }
    ctx.globalCompositeOperation = "destination-in";
    const fade = ctx.createLinearGradient(0, 0, 0, h);
    fade.addColorStop(0, "rgba(0,0,0,1)");
    fade.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = fade;
    ctx.fillRect(0, 0, w, h);
  });
  const dotGeo = new THREE.PlaneGeometry(25, 6.25);
  dotGeo.rotateX(-Math.PI / 2);
  const dotMat = new THREE.MeshBasicMaterial({
    map: dotTex,
    color: kelvin(2600).multiplyScalar(1.6),
    transparent: true,
    opacity: 0,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    polygonOffset: true,
    polygonOffsetFactor: -2,
  });
  const dots = new THREE.Mesh(dotGeo, dotMat);
  dots.position.set(0.8, top + 0.02, HALL[0].z + 3.3);
  group.add(dots);
  const update = (q: number, visible: boolean) => {
    group.visible = visible;
    pivots.forEach((p, k) => {
      const s = clamp((q - k * step) / 0.5);
      const a = ease.outBack(s, 1.3);
      p.rotation.x = lerp(Math.PI / 2 - 0.003, 0, a);
    });
  };
  // the pull-tab: a card tab out of the page's tail edge, printed PULL
  const tabTex = cutCard(3, 4.2, (c) => {
    c.fillStyle = "#fff";
    c.beginPath();
    c.roundRect(0, 0, 3, 4.2, [0, 0, 0.35, 0.35]);
    c.fill();
    c.globalCompositeOperation = "destination-out";
    c.beginPath();
    c.arc(1.5, 3.55, 0.22, 0, Math.PI * 2); // finger hole
    c.fill();
    c.globalCompositeOperation = "source-over";
    c.fillStyle = "#24211d";
    c.font = `700 0.44px ${fonts.mono}`;
    c.textAlign = "center";
    c.letterSpacing = "0.12px";
    c.fillText("PULL", 1.5, 2.85);
    c.fillStyle = "rgba(36,33,29,0.5)";
    c.fillRect(0.5, 2.25, 2, 0.02);
  }, 90);
  tabTex.anisotropy = anisotropy;
  const tabGeo = new THREE.PlaneGeometry(3, 4.2);
  tabGeo.rotateX(-Math.PI / 2);
  const tab = new THREE.Mesh(tabGeo, paperMaterial({ map: tabTex, alphaTest: 0.5, translucency: 0.2 }));
  tab.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: tabTex, alphaTest: 0.5 });
  tab.castShadow = tab.receiveShadow = true;
  const TAB_Z = B.pageD / 2 - 0.7; // 1.4 under the page, 2.8 out past the tail edge
  tab.position.set(10.2, top + 0.004, TAB_Z);
  group.add(tab);
  const setPull = (p: number, glow: number) => {
    if (queue) queue.position.x = lerp(3.4, 0, ease.inOutCubic(clamp(p / 0.8)));
    tab.position.z = TAB_Z + ease.outCubic(clamp(p)) * 1.8;
    slats?.update(clamp((p - 0.25) / 0.75));
    if (slats) slats.mat.emissiveIntensity = glow * 2.2;
    glowMat.opacity = glow;
    glowStrip.visible = glow > 0.01;
    dotMat.opacity = glow * 0.8;
    dots.visible = glow > 0.01 && pivots[0].rotation.x < 0.2;
  };
  update(0, false);
  setPull(0, 0);
  return { group, update, setPull, tab };
}

export function buildLaminate(fonts: Fonts, anisotropy: number) {
  const g = new THREE.Group();
  const tex = laminateTexture(fonts);
  tex.anisotropy = anisotropy;
  const card = new THREE.Mesh(
    new THREE.BoxGeometry(6, 0.06, 9),
    [
      new THREE.MeshPhysicalMaterial({ color: 0xece6db, roughness: 0.3, transmission: 0 }),
      new THREE.MeshPhysicalMaterial({ color: 0xece6db, roughness: 0.3 }),
      new THREE.MeshPhysicalMaterial({ map: tex, roughness: 0.55, clearcoat: 1, clearcoatRoughness: 0.12 }),
      new THREE.MeshPhysicalMaterial({ color: 0xece6db, roughness: 0.3 }),
      new THREE.MeshPhysicalMaterial({ color: 0xece6db, roughness: 0.3 }),
      new THREE.MeshPhysicalMaterial({ color: 0xece6db, roughness: 0.3 }),
    ],
  );
  card.position.y = 0.03;
  g.add(card);
  // lanyard: no coil. A short straight strap of graphite webbing runs from the card's top hole out of frame.
  const fabric = new THREE.MeshPhysicalMaterial({
    color: 0x55514b,
    roughness: 0.85,
    sheen: 0.6,
    sheenColor: new THREE.Color(0x5a5860),
    sheenRoughness: 0.6,
    side: THREE.DoubleSide,
  });
  const pts: [number, number, number][] = [[0, 0.1, -4.1], [0, 0.16, -4.9], [0.05, 0.05, -6.2], [0.15, 0.035, -12], [0.3, 0.035, -40]];
  const lan = new THREE.Mesh(ribbonGeometry(pts, 0.8, false), fabric);
  lan.receiveShadow = true;
  g.add(lan);
  // metal clip
  const clip = new THREE.Mesh(
    new THREE.TorusGeometry(0.35, 0.08, 8, 20),
    new THREE.MeshStandardMaterial({ color: 0xb5b5b8, roughness: 0.25, metalness: 1 }),
  );
  clip.rotation.x = Math.PI / 2 - 0.3;
  clip.position.set(0, 0.2, -4.4);
  g.add(clip);
  return g;
}
