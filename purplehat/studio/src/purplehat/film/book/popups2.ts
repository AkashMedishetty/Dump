import * as THREE from "three";
import { cutCard, type Fonts } from "./textures";
import { paperMaterial } from "./world";
import { buildLayers, crowd, noShadow, type Card } from "./layers";
import { type Popup } from "./popups";
import { drawPhe, PHE } from "./phe";
import { clamp, ease, lerp, rng, smoothstep } from "./util";

const CX = 0.8;
const onCard = (card: Card, x: number, y: number, z = 0) => new THREE.Vector3(x - card.w / 2, card.h - y, z);

// ─────────────────────────────────────────────────────────── Design & branding: the brand wall
export function buildBranding(fonts: Fonts, anisotropy: number): Popup {
  const wall: Card = {
    name: "B1 brand wall · the mark cut through",
    z: -7.4,
    w: 22,
    h: 11.2,
    ppc: 80,
    tint: 0x2a0d6e,
    translucency: 0.5,
    draw: (c, f) => {
      c.fillStyle = "#fff";
      c.beginPath();
      c.roundRect(0.3, 0.3, 21.4, 10.9, 0.25);
      c.fill();
      c.globalCompositeOperation = "destination-out";
      // the PhE mark cut clean through the wall (strokes and the three dots)
      drawPhe(c, 11, 5.4, 15.5);
      c.globalCompositeOperation = "source-over";
    },
  };
  const stationery: Card = {
    name: "B2 stationery",
    z: -3.0,
    w: 20,
    h: 6.4,
    ppc: 90,
    draw: (c) => {
      c.fillStyle = "#fff";
      // letterhead
      c.fillRect(1.2, 2.0, 3.4, 4.4);
      // envelope
      c.fillRect(14.4, 2.6, 5.0, 3.6);
      // business cards, standing in a little fan
      for (let k = 0; k < 4; k++) c.fillRect(7.0 + k * 1.55, 4.6 - k * 0.25, 1.3, 1.8 + k * 0.25);
      c.globalCompositeOperation = "destination-out";
      drawPhe(c, 2.9, 2.75, 2.4);
      for (let k = 0; k < 6; k++) c.fillRect(1.7, 3.5 + k * 0.42, k === 5 ? 1.4 : 2.4, 0.05);
      // envelope flap
      c.lineWidth = 0.05;
      c.strokeStyle = "#000";
      c.beginPath();
      c.moveTo(14.5, 2.7);
      c.lineTo(16.9, 4.4);
      c.lineTo(19.3, 2.7);
      c.stroke();
      for (let k = 0; k < 4; k++) {
        drawPhe(c, 7.65 + k * 1.55, 5.1 - k * 0.25, 1.0);
      }
      c.globalCompositeOperation = "source-over";
    },
  };
  const signs: Card = {
    name: "B4 wayfinding",
    z: 5.4,
    w: 23,
    h: 5.0,
    ppc: 100,
    draw: (c, f) => {
      c.fillStyle = "#fff";
      // a totem, a directional stand, a floor sign
      c.fillRect(2.0, 0.3, 2.2, 4.7);
      c.fillRect(17.0, 1.4, 3.6, 2.0);
      c.fillRect(18.6, 3.4, 0.25, 1.6);
      c.beginPath();
      c.moveTo(9.8, 5.0);
      c.lineTo(10.6, 2.6);
      c.lineTo(12.6, 2.6);
      c.lineTo(13.4, 5.0);
      c.fill();
      crowd(c, { x0: 5.2, x1: 8.6, yb: 4.95, H: 2.9, pitch: 1.6, seed: 61, props: ["tote", "phone"], rail: 0.05 });
      crowd(c, { x0: 14.4, x1: 15.6, yb: 4.95, H: 2.9, pitch: 1.4, seed: 67, props: ["lanyard"], rail: 0.05 });
      c.globalCompositeOperation = "destination-out";
      c.font = `700 0.42px ${f.mono}`;
      c.textAlign = "center";
      c.fillText("HALL A", 3.1, 1.2);
      c.fillText("REG", 3.1, 2.1);
      c.fillText("HALL A", 18.6, 2.15);
      c.fillText("WELCOME", 11.6, 3.5);
      // arrows
      const arrow = (x: number, y: number, s: number, dir: number) => {
        c.beginPath();
        c.moveTo(x - s * dir, y - s * 0.12);
        c.lineTo(x + s * 0.2 * dir, y - s * 0.12);
        c.lineTo(x + s * 0.2 * dir, y - s * 0.4);
        c.lineTo(x + s * dir, y);
        c.lineTo(x + s * 0.2 * dir, y + s * 0.4);
        c.lineTo(x + s * 0.2 * dir, y + s * 0.12);
        c.lineTo(x - s * dir, y + s * 0.12);
        c.fill();
      };
      arrow(3.1, 3.2, 0.7, 1);
      arrow(18.6, 2.75, 0.6, 1);
      c.globalCompositeOperation = "source-over";
    },
  };
  const layers = buildLayers([wall, stationery, signs], fonts, anisotropy);

  // the swatch fan: six tinted strips riveted at the foot, fanning open
  // the PhE palette: Violet, Electric Blue, Night Ink, Warm White (+ a kraft and a second violet so the fan reads)
  const cols = [0x2a0d6e, 0x2563eb, 0x1a1033, 0xf4f1eb, 0xc9a45c, 0x2a0d6e];
  const stripTex = cutCard(1.1, 4.8, (c) => {
    c.fillStyle = "#fff";
    c.beginPath();
    c.roundRect(0, 0, 1.1, 4.8, 0.18);
    c.fill();
    c.globalCompositeOperation = "destination-out";
    c.beginPath();
    c.arc(0.55, 4.3, 0.13, 0, Math.PI * 2);
    c.fill();
    c.fillRect(0.12, 0.35, 0.86, 0.02);
    c.globalCompositeOperation = "source-over";
  }, 110);
  stripTex.anisotropy = anisotropy;
  const stripGeo = new THREE.PlaneGeometry(1.1, 4.8);
  stripGeo.translate(0, 4.8 / 2 - 0.5, 0); // pivot at the rivet, near the foot
  const riser = new THREE.Group();
  riser.position.set(CX - 2.2, 0.02, 1.6);
  const fanRoot = new THREE.Group();
  fanRoot.position.y = 0.4;
  riser.add(fanRoot);
  const strips = cols.map((col, i) => {
    const m = new THREE.Mesh(
      stripGeo,
      paperMaterial({ map: stripTex, alphaTest: 0.5, side: THREE.DoubleSide, color: col, translucency: 0.35, roughness: 0.6 }),
    );
    m.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: stripTex, alphaTest: 0.5 });
    m.castShadow = m.receiveShadow = true;
    m.position.z = i * 0.012;
    fanRoot.add(m);
    return m;
  });
  const rivet = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.12, 16).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xb0b0b4, metalness: 1, roughness: 0.3 }));
  rivet.position.z = 0.04;
  fanRoot.add(rivet);
  layers.group.add(riser);

  const rise = (q: number) => {
    layers.rise(q);
    const s = clamp((q - 0.3) / 0.6);
    riser.rotation.x = lerp(Math.PI / 2 - 0.003, 0, ease.outBack(s, 1.3));
    riser.visible = q > 0.0005;
  };
  /** a: the swatch fan opens (0–1). */
  const act = (a: number, _b: number, t: number) => {
    strips.forEach((m, i) => {
      const k = (i - (strips.length - 1) / 2) / ((strips.length - 1) / 2);
      m.rotation.z = -k * 0.95 * ease.outBack(clamp(a * 1.15 - Math.abs(k) * 0.12), 1.4) + Math.sin(t * 1.3 + i) * 0.01 * a;
    });
  };
  act(0, 0, 0);
  rise(0);
  return { group: layers.group, rise, act };
}

// ─────────────────────────────────────────────────────────── Websites, apps & software: the devices
function qr(seed: number) {
  const r = rng(seed);
  const n = 21;
  const g: boolean[][] = [];
  for (let y = 0; y < n; y++) {
    g.push([]);
    for (let x = 0; x < n; x++) g[y].push(r() > 0.52);
  }
  const finder = (ox: number, oy: number) => {
    for (let y = 0; y < 7; y++)
      for (let x = 0; x < 7; x++) {
        const edge = x === 0 || y === 0 || x === 6 || y === 6;
        const core = x >= 2 && x <= 4 && y >= 2 && y <= 4;
        g[oy + y][ox + x] = edge || core;
      }
  };
  finder(0, 0);
  finder(14, 0);
  finder(0, 14);
  return g;
}
const QR = qr(42);

/** The site (1024 × 640): nav, hero, cards, CTA; built section by section; the cursor clicks Register. */
function drawSite(c: CanvasRenderingContext2D, f: Fonts, p: number, t: number) {
  const W = 1024;
  const H = 640;
  c.fillStyle = "#F4F1EB";
  c.fillRect(0, 0, W, H);
  const in_ = (a: number) => ease.outCubic(clamp((p - a) / 0.14));
  // nav
  let k = in_(0.02);
  c.globalAlpha = k;
  c.fillStyle = PHE.ink;
  c.fillRect(0, 0, W, 64 * k);
  drawPhe(c, 106, 32, 120, PHE.warm, PHE.blue);
  c.fillStyle = PHE.warm;
  for (let i = 0; i < 4; i++) c.fillRect(620 + i * 90, 30, 60, 4);
  // hero
  k = in_(0.14);
  c.globalAlpha = k;
  c.fillStyle = "#1A1033";
  c.font = `400 64px ${f.display}`;
  c.fillText("We compose", 56, 180 + (1 - k) * 20);
  c.fillText("experiences.", 56, 246 + (1 - k) * 20);
  c.font = `400 20px ${f.book}`;
  c.fillStyle = "rgba(14,11,26,0.7)";
  c.fillText("Events, conferences and brand worlds,", 56, 296);
  c.fillText("from Hyderabad.", 56, 322);
  k = in_(0.24);
  c.globalAlpha = k;
  c.fillStyle = PHE.violet;
  c.beginPath();
  c.roundRect(560, 104 + (1 - k) * 30, 410, 250, 18);
  c.fill();
  drawPhe(c, 765, 229 + (1 - k) * 30, 250 * (0.85 + 0.15 * k), PHE.warm, PHE.blue);
  // cards
  for (let i = 0; i < 3; i++) {
    k = in_(0.34 + i * 0.06);
    c.globalAlpha = k;
    c.fillStyle = "#fff";
    c.beginPath();
    c.roundRect(56 + i * 312, 400 + (1 - k) * 24, 290, 150, 14);
    c.fill();
    c.fillStyle = [PHE.violet, "#E6E1D8", PHE.blue][i];
    c.fillRect(76 + i * 312, 420 + (1 - k) * 24, 250, 70);
    c.fillStyle = "rgba(14,11,26,0.5)";
    c.fillRect(76 + i * 312, 506 + (1 - k) * 24, 180, 8);
    c.fillRect(76 + i * 312, 522 + (1 - k) * 24, 120, 8);
  }
  // CTA
  k = in_(0.5);
  c.globalAlpha = k;
  const press = smoothstep(0.8, 0.84, p) * (1 - smoothstep(0.86, 0.92, p));
  c.fillStyle = PHE.blue;
  c.beginPath();
  c.roundRect(56, 580 - 8 * 0 + press * 2, 190, 44, 22);
  c.fill();
  c.fillStyle = "#F4F1EB";
  c.font = `700 18px ${f.mono}`;
  c.fillText("Register →", 84, 608 + press * 2);
  // click ripple + cursor
  c.globalAlpha = 1;
  const rp = clamp((p - 0.82) / 0.12);
  if (rp > 0 && rp < 1) {
    c.strokeStyle = `rgba(37,99,235,${1 - rp})`;
    c.lineWidth = 4;
    c.beginPath();
    c.arc(150, 602, 10 + rp * 80, 0, Math.PI * 2);
    c.stroke();
  }
  const cm = ease.inOutCubic(clamp((p - 0.6) / 0.2));
  if (p > 0.55) {
    const cx = lerp(820, 150, cm) + Math.sin(t * 2) * 2;
    const cy = lerp(300, 604, cm);
    c.fillStyle = "#1A1033";
    c.strokeStyle = "#fff";
    c.lineWidth = 2;
    c.beginPath();
    c.moveTo(cx, cy);
    c.lineTo(cx, cy + 26);
    c.lineTo(cx + 7, cy + 20);
    c.lineTo(cx + 13, cy + 32);
    c.lineTo(cx + 17, cy + 30);
    c.lineTo(cx + 11, cy + 18);
    c.lineTo(cx + 20, cy + 18);
    c.closePath();
    c.fill();
    c.stroke();
  }
  // confirmation sheet slides up after the click
  const ok = ease.outCubic(clamp((p - 0.9) / 0.1));
  if (ok > 0) {
    c.fillStyle = "#1A1033";
    c.fillRect(0, H - ok * 90, W, 90);
    c.fillStyle = PHE.warm;
    c.font = `400 26px ${f.display}`;
    c.fillText("You're in. Your badge is on your phone.", 56, H - ok * 90 + 55);
  }
  c.globalAlpha = 1;
}

/** The phone (300 × 600): the delegate's badge with a QR code; scanned → checked in. */
function drawPhone(c: CanvasRenderingContext2D, f: Fonts, p: number) {
  c.fillStyle = "#1A1033";
  c.fillRect(0, 0, 300, 600);
  const k = ease.outCubic(clamp(p / 0.25));
  c.globalAlpha = k;
  c.fillStyle = PHE.violet;
  c.fillRect(0, 0, 300, 120);
  c.fillStyle = "#F4F1EB";
  c.font = `700 16px ${f.mono}`;
  c.fillText("YOUR BADGE", 24, 50);
  c.font = `400 30px ${f.display}`;
  c.fillText("Delegate", 24, 96);
  // QR
  c.fillStyle = "#F4F1EB";
  c.fillRect(40, 160, 220, 220);
  c.fillStyle = "#1A1033";
  const cell = 200 / 21;
  QR.forEach((row, y) => row.forEach((on, x) => on && c.fillRect(50 + x * cell, 170 + y * cell, cell + 0.4, cell + 0.4)));
  // scan line
  const sc = clamp((p - 0.35) / 0.3);
  if (sc > 0 && sc < 1) {
    c.fillStyle = "rgba(37,99,235,0.9)";
    c.fillRect(34, 160 + sc * 220, 232, 4);
  }
  const ok = ease.outBack(clamp((p - 0.68) / 0.2), 1.6);
  if (ok > 0) {
    c.fillStyle = "#3ccf8e";
    c.beginPath();
    c.arc(150, 470, 34 * ok, 0, Math.PI * 2);
    c.fill();
    c.strokeStyle = "#1A1033";
    c.lineWidth = 7;
    c.beginPath();
    c.moveTo(134, 470);
    c.lineTo(146, 482);
    c.lineTo(168, 458);
    c.stroke();
    c.fillStyle = "#F4F1EB";
    c.font = `700 16px ${f.mono}`;
    c.fillText("CHECKED IN", 92, 540);
  }
  c.globalAlpha = 1;
}

/** The tablet (600 × 400): a live check-in dashboard (illustrative, no numbers). */
function drawTablet(c: CanvasRenderingContext2D, f: Fonts, p: number, t: number) {
  c.fillStyle = "#15122a";
  c.fillRect(0, 0, 600, 400);
  const k = ease.outCubic(clamp(p / 0.2));
  c.globalAlpha = k;
  c.fillStyle = "#F4F1EB";
  c.font = `700 16px ${f.mono}`;
  c.fillText("CHECK-IN · LIVE", 28, 40);
  c.fillStyle = "#3ccf8e";
  c.beginPath();
  c.arc(200, 34, 5 + Math.sin(t * 6) * 1.5, 0, Math.PI * 2);
  c.fill();
  for (let i = 0; i < 9; i++) {
    const h = (40 + ((i * 53) % 110)) * ease.outCubic(clamp(p * 1.6 - i * 0.07));
    c.fillStyle = i % 3 === 1 ? PHE.blue : PHE.warm;
    c.fillRect(34 + i * 60, 340 - h * 1.6, 40, h * 1.6);
  }
  c.strokeStyle = PHE.warm;
  c.lineWidth = 3;
  c.beginPath();
  for (let i = 0; i <= 40; i++) {
    const x = 30 + i * 13.5;
    const y = 150 - Math.sin(i * 0.35 + 1) * 20 - i * 1.4 * clamp(p * 1.4);
    if (i / 40 > clamp(p * 1.3)) break;
    if (i === 0) c.moveTo(x, y);
    else c.lineTo(x, y);
  }
  c.stroke();
  c.globalAlpha = 1;
}

export function buildWeb(fonts: Fonts, anisotropy: number): Popup {
  const scr = { x0: 0.9, y0: 0.9, x1: 14.5, y1: 9.3 };
  const laptop: Card = {
    name: "W1 laptop screen",
    z: -6.2,
    w: 15.4,
    h: 10.2,
    ppc: 80,
    translucency: 0.3,
    draw: (c) => {
      c.fillStyle = "#fff";
      c.beginPath();
      c.roundRect(0, 0, 15.4, 10.2, [0.45, 0.45, 0.1, 0.1]);
      c.fill();
      c.globalCompositeOperation = "destination-out";
      c.beginPath();
      c.roundRect(scr.x0, scr.y0, scr.x1 - scr.x0, scr.y1 - scr.y0, 0.12);
      c.fill();
      c.beginPath();
      c.arc(7.7, 0.45, 0.07, 0, Math.PI * 2);
      c.fill();
      c.globalCompositeOperation = "source-over";
    },
  };
  const tab = { x0: 1.9, y0: 2.0, x1: 8.1, y1: 6.2 };
  const ph = { x0: 16.6, y0: 1.2, x1: 19.2, y1: 6.4 };
  const devices: Card = {
    name: "W2 tablet · phone",
    z: 0.4,
    w: 22,
    h: 7.4,
    ppc: 90,
    translucency: 0.3,
    draw: (c) => {
      c.fillStyle = "#fff";
      // tablet on a card easel
      c.beginPath();
      c.roundRect(tab.x0 - 0.5, tab.y0 - 0.5, tab.x1 - tab.x0 + 1, tab.y1 - tab.y0 + 1, 0.35);
      c.fill();
      c.fillRect(4.6, tab.y1 + 0.5, 0.8, 7.4 - tab.y1 - 0.5);
      c.fillRect(3.2, 7.1, 3.6, 0.3);
      // phone on a stand
      c.beginPath();
      c.roundRect(ph.x0 - 0.3, ph.y0 - 0.4, ph.x1 - ph.x0 + 0.6, ph.y1 - ph.y0 + 0.8, 0.4);
      c.fill();
      c.fillRect(17.6, ph.y1 + 0.4, 0.6, 7.4 - ph.y1 - 0.4);
      c.fillRect(16.8, 7.1, 2.2, 0.3);
      c.globalCompositeOperation = "destination-out";
      c.beginPath();
      c.roundRect(tab.x0, tab.y0, tab.x1 - tab.x0, tab.y1 - tab.y0, 0.1);
      c.roundRect(ph.x0, ph.y0, ph.x1 - ph.x0, ph.y1 - ph.y0, 0.2);
      c.fill();
      c.globalCompositeOperation = "source-over";
    },
  };
  const people: Card = {
    name: "W3 delegates, phones up · kiosk",
    z: 5.0,
    w: 24,
    h: 3.8,
    ppc: 110,
    draw: (c) => {
      crowd(c, { x0: 1.4, x1: 9.6, yb: 3.65, H: 2.85, pitch: 1.05, seed: 71, props: ["phoneup", "phone", "lanyard", "phoneup"] });
      crowd(c, { x0: 15.0, x1: 22.6, yb: 3.65, H: 2.85, pitch: 1.1, seed: 73, props: ["phoneup", "lanyard", "phone"] });
      c.fillStyle = "#fff";
      c.fillRect(11.6, 1.2, 1.8, 1.3);
      c.fillRect(12.3, 2.5, 0.4, 1.2);
      c.fillRect(11.4, 3.5, 2.2, 0.3);
      c.globalCompositeOperation = "destination-out";
      c.fillRect(11.8, 1.4, 1.4, 0.9);
      c.globalCompositeOperation = "source-over";
    },
  };
  const layers = buildLayers([laptop, devices, people], fonts, anisotropy);

  // a live screen behind each cut window: canvas → basic material, a dark backer behind it
  const screen = (card: Card, pivot: THREE.Group, r: { x0: number; y0: number; x1: number; y1: number }, cw: number, ch: number) => {
    const cv = document.createElement("canvas");
    cv.width = cw;
    cv.height = ch;
    const ctx = cv.getContext("2d")!;
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = anisotropy;
    const mat = new THREE.MeshBasicMaterial({ map: tex });
    const w = r.x1 - r.x0 + 0.1;
    const h = r.y1 - r.y0 + 0.1;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
    m.position.copy(onCard(card, (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, -0.08));
    noShadow(m);
    pivot.add(m);
    const back = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.3, h + 0.3), new THREE.MeshStandardMaterial({ color: 0x141218, roughness: 0.8 }));
    back.position.copy(m.position).setZ(-0.12);
    back.castShadow = true;
    pivot.add(back);
    return { ctx, tex, mat };
  };
  const site = screen(laptop, layers.pivots[0], scr, 1024, 640);
  const tablet = screen(devices, layers.pivots[1], tab, 600, 400);
  const phone = screen(devices, layers.pivots[1], ph, 300, 600);
  // the screens light the paper in front of them a little
  const glow = new THREE.RectAreaLight(0xc9c2e6, 0, scr.x1 - scr.x0, scr.y1 - scr.y0);
  glow.position.copy(onCard(laptop, (scr.x0 + scr.x1) / 2, (scr.y0 + scr.y1) / 2, 0.05));
  glow.lookAt(glow.position.x, glow.position.y, 20);
  layers.pivots[0].add(glow);

  let last = "";
  /** a: the site builds and the cursor registers (0–1); b: the phone scans in, the dashboard runs (0–1). */
  const act = (a: number, b: number, t: number) => {
    const key = `${a.toFixed(3)}|${b.toFixed(3)}|${Math.round(t * 30)}`;
    if (key === last) return;
    last = key;
    drawSite(site.ctx, fonts, a, t);
    site.tex.needsUpdate = true;
    drawTablet(tablet.ctx, fonts, b, t);
    tablet.tex.needsUpdate = true;
    drawPhone(phone.ctx, fonts, b);
    phone.tex.needsUpdate = true;
    const on = 0.35 + 1.1 * smoothstep(0, 0.1, a);
    site.mat.color.setScalar(on);
    tablet.mat.color.setScalar(0.35 + 1.0 * smoothstep(0, 0.1, b));
    phone.mat.color.setScalar(0.35 + 1.0 * smoothstep(0, 0.1, b));
    glow.intensity = 0.6 * smoothstep(0, 0.1, a);
  };
  act(0, 0, 0);
  const rise = (q: number) => layers.rise(q);
  rise(0);
  return { group: layers.group, rise, act };
}
