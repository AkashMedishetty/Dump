import * as THREE from "three";
import {
  coverLabelTexture,
  deskTexture,
  endpaperTexture,
  linenTextures,
  notesTexture,
  pageEdgeTexture,
  taglineMask,
  titlePageTexture,
  type Fonts,
} from "./textures";
import {
  B,
  BOARD_D,
  BOARD_W,
  HALL,
  HINGE_Y,
  LEAF_DROP,
  LEAF_TOP,
  boardGeometry,
  buildHall,
  buildHeadset,
  buildLaminate,
  buildLeaf,
  buildPencil,
  paperMaterial,
  ribbonGeometry,
  taglineGeometry,
  type Hall,
  type Leaf,
} from "./world";
import { pageTexture, miceNotes, activationNotes, cueSheet, galaNotes, type Photos } from "./pages";
import { buildGlobe, buildPavilion, buildStage, buildGala, type Popup } from "./popups";
import { drawPhe, PHE } from "./phe";
import { buildBranding, buildWeb } from "./popups2";
import { brandNotes, brandPage, labelDot, webNotes, webPage } from "./pages2";
import { canvasTexture } from "./util";

/**
 * The film's prompt book. Six spreads, five leaves that turn in order:
 *   spread 0 · endpaper | title (standing tagline)
 *   spread 1 · run of show | Conferences & PCO (the hall)
 *   spread 2 · itinerary | MICE (a paper globe)
 *   spread 3 · activation plan | Brand activations → Experiential tech (the pavilion)
 *   spread 4 · cue sheet | Production → Event management (the stage)
 *   spread 5 · running order | Corporate (awards night)
 * Leaf k: front = right page of spread k, back = left page of spread k+1. Spread 5's right page is the block top.
 */
export const N_LEAVES = 7;
const GAP = 0.012;
export const leafY = (k: number) => LEAF_TOP + (N_LEAVES - 1 - k) * GAP;
export const landY = (k: number) => LEAF_TOP - LEAF_DROP + 0.002 + k * GAP;
/** Top surface of spread s's right page. */
export const pageY = (s: number) => (s < N_LEAVES ? leafY(s) + 0.001 : B.board + B.block);

export type FilmBook = {
  root: THREE.Group;
  cover: THREE.Group;
  tagline: THREE.Group;
  leaves: Leaf[];
  hall: Hall;
  /** pop-ups by spread: 1 branding · 2 web · 4 MICE · 5 pavilion · 6 stage · 7 gala (3 is the hall) */
  pops: Record<number, Popup>;
  /** the full stop after "PurpleHat" on the cover label: graphite, then Electric Blue at the end */
  labelDot: THREE.Mesh;
  labelGlow: THREE.Mesh;
  pencil: THREE.Group;
  headset: THREE.Group;
  setTaglineFlat: (flat: boolean) => void;
  /** the pencilled GO ring on the cue sheet (spread 4, left) */
  setGo: (p: number) => void;
  goAt: THREE.Vector3;
};

export function buildFilmBook(fonts: Fonts, anisotropy: number, photo: HTMLImageElement | null, photos: Photos = {}): FilmBook {
  const root = new THREE.Group();

  // ─── desk
  const deskTex = deskTexture();
  deskTex.anisotropy = anisotropy;
  deskTex.repeat.set(5, 5);
  const desk = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshStandardMaterial({ map: deskTex, roughness: 0.82 }));
  desk.geometry.rotateX(-Math.PI / 2);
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
  });
  const edgeMat = paperMaterial({ map: pageEdgeTexture(), translucency: 0 });
  const hiddenMat = paperMaterial({ translucency: 0 });
  const aniso = <T extends THREE.Texture>(t: T) => ((t.anisotropy = anisotropy), t);

  const book = new THREE.Group();
  root.add(book);
  const back = new THREE.Mesh(boardGeometry(), linenMat);
  back.position.set(B.hingeX, 0, 0);
  book.add(back);

  // page block: its top is spread 5's right page (Corporate)
  const lastPage = paperMaterial({ map: aniso(pageTexture(fonts, "CORPORATE · AWARDS NIGHT", [-7.6, -4.6, 1.2, 4.4, 7.4], 51)), translucency: 0 });
  const block = new THREE.Mesh(new THREE.BoxGeometry(B.pageW, B.block, B.pageD), [edgeMat, hiddenMat, lastPage, hiddenMat, edgeMat, edgeMat]);
  block.position.set(0, B.board + B.block / 2, 0);
  book.add(block);

  // ─── leaves
  const titleStanding = aniso(titlePageTexture(fonts, false));
  const titleFlat = aniso(titlePageTexture(fonts, false, true));
  const titleMat = paperMaterial({ map: titleStanding, translucency: 0.2 });
  const backMat = (tex: THREE.Texture) => {
    tex.wrapS = THREE.RepeatWrapping;
    tex.repeat.x = -1;
    return paperMaterial({ map: aniso(tex), translucency: 0.15, side: THREE.BackSide });
  };
  const notes = notesTexture(fonts, photo);
  const cue = cueSheet(fonts, photos);
  const gala = galaNotes(fonts, photos);
  const fronts: THREE.Material[] = [
    titleMat,
    paperMaterial({ map: aniso(brandPage(fonts, [-7.4, -3.0, 1.6, 5.4])), translucency: 0.15 }),
    paperMaterial({ map: aniso(webPage(fonts, [-6.2, 0.4, 5.0])), translucency: 0.15 }),
    paperMaterial({ map: aniso(pageTexture(fonts, "CONFERENCES & PCO · THE HALL", HALL.map((l) => l.z), 33)), translucency: 0.15 }),
    paperMaterial({ map: aniso(pageTexture(fonts, "MICE · ONE ITINERARY", [0.5], 37)), translucency: 0.15 }),
    paperMaterial({ map: aniso(pageTexture(fonts, "BRAND ACTIVATIONS · THE PAVILION", [-6.8, -2.2, 2.8, 5.6], 41)), translucency: 0.15 }),
    paperMaterial({ map: aniso(pageTexture(fonts, "PRODUCTION · THE SHOW", [-8.2, -6.4, -3.2, 3.8, 6.2], 47)), translucency: 0.15 }),
  ];
  const backs = [
    backMat(brandNotes(fonts)),
    backMat(webNotes(fonts, photos)),
    backMat(notes.tex),
    backMat(miceNotes(fonts)),
    backMat(activationNotes(fonts, photos)),
    backMat(cue.tex),
    backMat(gala.tex),
  ];
  const leaves: Leaf[] = [];
  for (let k = 0; k < N_LEAVES; k++) {
    const leaf = buildLeaf(fronts[k], backs[k], leafY(k), landY(k));
    book.add(leaf.group);
    leaves.push(leaf);
  }

  // ─── pop-ups
  const hall = buildHall(fonts, anisotropy);
  hall.group.position.y = pageY(3) - (B.board + B.block);
  book.add(hall.group);
  const pops: Record<number, Popup> = {
    1: buildBranding(fonts, anisotropy),
    2: buildWeb(fonts, anisotropy),
    4: buildGlobe(fonts, anisotropy),
    5: buildPavilion(fonts, anisotropy),
    6: buildStage(fonts, anisotropy),
    7: buildGala(fonts, anisotropy),
  };
  Object.entries(pops).forEach(([s, p]) => {
    p.group.position.y = pageY(Number(s));
    book.add(p.group);
  });

  // the pencilled GO ring on the cue sheet: drawn live as the show is called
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
  const goAt = new THREE.Vector3(-42 + (28 * cue.go[0]) / 2048, landY(5) + 0.006, -B.pageD / 2 + (B.pageD * cue.go[1]) / 1536);
  goMesh.position.copy(goAt);
  goMesh.visible = false;
  book.add(goMesh);
  let goLast = -1;
  const setGo = (p: number) => {
    goMesh.visible = p > 0.001;
    const q = Math.round(p * 120) / 120;
    if (q === goLast) return;
    goLast = q;
    goCtx.clearRect(0, 0, 256, 192);
    if (q <= 0) return;
    goCtx.strokeStyle = "rgba(58,56,54,0.9)";
    goCtx.lineCap = "round";
    goCtx.lineWidth = 5;
    goCtx.beginPath();
    goCtx.ellipse(128, 96, 102, 70, -0.12, 0.2, 0.2 + (Math.PI * 2 + 0.3) * q);
    goCtx.stroke();
    goTex.needsUpdate = true;
  };

  // spine, front board, endpaper, label
  const spineGeo = new THREE.CylinderGeometry(HINGE_Y, HINGE_Y, BOARD_D - 0.1, 28, 1, true, Math.PI, Math.PI);
  spineGeo.rotateX(Math.PI / 2);
  const spine = new THREE.Mesh(spineGeo, linenMat);
  spine.position.set(B.hingeX + 0.02, HINGE_Y, 0);
  book.add(spine);
  const cover = new THREE.Group();
  cover.position.set(B.hingeX, HINGE_Y, 0);
  book.add(cover);
  const front = new THREE.Mesh(boardGeometry(), linenMat);
  front.position.set(0, HINGE_Y - B.board, 0);
  cover.add(front);
  const endGeo = new THREE.PlaneGeometry(B.pageW - 0.2, B.pageD - 0.1);
  endGeo.rotateX(Math.PI / 2);
  const endMat = paperMaterial({ map: aniso(endpaperTexture(fonts)), translucency: 0 });
  endMat.map!.wrapS = endMat.map!.wrapT = THREE.RepeatWrapping;
  endMat.map!.repeat.set(-1, -1);
  const endpaper = new THREE.Mesh(endGeo, endMat);
  endpaper.position.set(0.25 + (B.pageW - 0.2) / 2, HINGE_Y - B.board - 0.004, 0);
  cover.add(endpaper);
  const labelGeo = new THREE.PlaneGeometry(10, 6);
  labelGeo.rotateX(-Math.PI / 2);
  const label = new THREE.Mesh(labelGeo, paperMaterial({ map: aniso(coverLabelTexture(fonts)), translucency: 0 }));
  label.position.set(BOARD_W * 0.5 + 0.4, HINGE_Y + 0.003, -2.2);
  cover.add(label);
  // the PhE mark hot-foil stamped into the linen above the label: warm-white foil strokes, Electric Blue dots
  const foilTex = canvasTexture(1024, 384, (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    drawPhe(ctx, w / 2, h / 2, 900, "#ffffff", PHE.blue);
  });
  foilTex.anisotropy = anisotropy;
  const foilGeo = new THREE.PlaneGeometry(5.6, 2.1);
  foilGeo.rotateX(-Math.PI / 2);
  const foil = new THREE.Mesh(
    foilGeo,
    new THREE.MeshPhysicalMaterial({ map: foilTex, color: 0xf4f1eb, metalness: 0.85, roughness: 0.32, envMapIntensity: 4.5, alphaTest: 0.5, clearcoat: 0.5, clearcoatRoughness: 0.2 }),
  );
  foil.position.set(BOARD_W * 0.5 + 0.4, HINGE_Y + 0.004, -7.6);
  cover.add(foil);
  // the full stop the pencil adds after "PurpleHat" (canvas 1000 × 600 → the 10 × 6 cm label)
  const [dcx, dcy] = labelDot(fonts);
  const dotPos = new THREE.Vector3(label.position.x + (dcx / 1000 - 0.5) * 10, HINGE_Y + 0.006, label.position.z + (dcy / 600 - 0.5) * 6);
  const labelDotMesh = new THREE.Mesh(
    new THREE.CircleGeometry(0.085, 24).rotateX(-Math.PI / 2),
    new THREE.MeshStandardMaterial({ color: 0x2a2826, roughness: 0.45, metalness: 0.35, polygonOffset: true, polygonOffsetFactor: -3 }),
  );
  labelDotMesh.position.copy(dotPos);
  labelDotMesh.visible = false;
  cover.add(labelDotMesh);
  const glowTex = canvasTexture(256, 256, (ctx, w, h) => {
    const g = ctx.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    g.addColorStop(0, "rgba(255,255,255,1)");
    g.addColorStop(0.12, "rgba(255,255,255,0.95)");
    g.addColorStop(0.2, "rgba(255,255,255,0.45)");
    g.addColorStop(0.45, "rgba(255,255,255,0.12)");
    g.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, w, h);
  });
  const labelGlow = new THREE.Mesh(
    new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ map: glowTex, color: 0x2563eb, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }),
  );
  labelGlow.position.copy(dotPos).setY(dotPos.y + 0.01);
  labelGlow.visible = false;
  labelGlow.userData.noShadow = true;
  cover.add(labelGlow);

  const ribbon = new THREE.Mesh(
    ribbonGeometry(
      [
        [5.2, B.board + B.block * 0.55, B.pageD / 2 - 0.3],
        [5.2, B.board + B.block * 0.55, B.pageD / 2 + 0.05],
        [5.25, B.board + B.block * 0.25, B.pageD / 2 + 0.35],
        [5.35, 0.22, B.pageD / 2 + 0.8],
        [5.7, 0.04, B.pageD / 2 + 1.5],
        [6.4, 0.03, B.pageD / 2 + 2.2],
      ],
      0.65,
      true,
    ),
    new THREE.MeshPhysicalMaterial({
      color: 0x2c2150,
      roughness: 0.34,
      sheen: 0.7,
      sheenColor: new THREE.Color(0x7d7299),
      sheenRoughness: 0.28,
      specularIntensity: 0.6,
      side: THREE.DoubleSide,
    }),
  );
  book.add(ribbon);

  // standing tagline on the title page
  const letters = new THREE.Mesh(
    taglineGeometry(taglineMask(fonts, 1760), 22, 0.07),
    new THREE.MeshStandardMaterial({ color: 0xfbf6ec, roughness: 0.88 }),
  );
  const tagline = new THREE.Group();
  tagline.position.set(0, leafY(0) + 0.006, B.pageD / 2 - 9);
  tagline.add(letters);
  book.add(tagline);

  // ─── props, placed for their shadows
  const props = new THREE.Group();
  root.add(props);
  const pencil = buildPencil(anisotropy);
  props.add(pencil);
  const headset = buildHeadset();
  headset.position.set(-36, 0, -27);
  headset.rotation.y = 0.5;
  props.add(headset);
  const laminate = buildLaminate(fonts, anisotropy);
  laminate.position.set(20, 0, 6.5);
  laminate.rotation.y = -1.5;
  props.add(laminate);

  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh || m === desk || m === goMesh || m.userData.noShadow) return;
    m.castShadow = true;
    m.receiveShadow = true;
  });

  return {
    root,
    cover,
    tagline,
    leaves,
    hall,
    pops,
    labelDot: labelDotMesh,
    labelGlow,
    pencil,
    headset,
    setTaglineFlat: (flat) => {
      const m = flat ? titleFlat : titleStanding;
      if (titleMat.map !== m) {
        titleMat.map = m;
        titleMat.needsUpdate = true;
      }
    },
    setGo,
    goAt,
  };
}
