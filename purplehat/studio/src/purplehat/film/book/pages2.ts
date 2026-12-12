import { fibre, GRAPHITE, INK, PAPER, type Fonts } from "./textures";
import { canvasTexture } from "./util";
import { drawPhe, PHE } from "./phe";
import { clipPhoto, type Photos } from "./pages";

/** Pages for the two new spreads (Design & branding, Websites & apps) and the cover label's full stop. */
const W = 2048;
const H = 1536;
const L = 170;
/** page cm → canvas px (right page: x ∈ [−14, 14], z ∈ [−10.5, 10.5]) */
const px = (x: number) => ((x + 14) / 28) * W;
const pz = (z: number) => ((z + 10.5) / 21) * H;

/** Where the full stop after "PurpleHat" sits on the cover label (1000 × 600 canvas px). */
export function labelDot(f: Fonts): [number, number] {
  const c = document.createElement("canvas").getContext("2d")!;
  c.font = `400 128px ${f.display}`;
  const w = c.measureText("PurpleHat").width;
  return [500 + w / 2 + 16, 330 - 9];
}

function leftPage(ctx: CanvasRenderingContext2D, f: Fonts, seed: number, head: string) {
  fibre(ctx, W, H, PAPER, seed, 1);
  const g = ctx.createLinearGradient(W, 0, W - 170, 0);
  g.addColorStop(0, "rgba(110,88,60,0.18)");
  g.addColorStop(1, "rgba(110,88,60,0)");
  ctx.fillStyle = g;
  ctx.fillRect(W - 170, 0, 170, H);
  ctx.fillStyle = INK;
  ctx.font = `400 22px ${f.mono}`;
  ctx.letterSpacing = "8px";
  ctx.fillText(head, L, 190);
  ctx.fillStyle = "rgba(36,33,29,0.55)";
  ctx.fillText("ILLUSTRATIVE", L, 228);
  ctx.letterSpacing = "0px";
  ctx.fillStyle = "rgba(36,33,29,0.8)";
  ctx.fillRect(L, 256, 1400, 2);
}

function hand(ctx: CanvasRenderingContext2D, f: Fonts, text: string, x: number, y: number, size = 36) {
  ctx.fillStyle = GRAPHITE;
  ctx.font = `400 ${size}px ${f.hand}`;
  ctx.fillText(text, x, y);
}

/** Spread 1, left: the identity sheet — the mark's construction, the palette, type specimens. */
export function brandNotes(f: Fonts) {
  return canvasTexture(W, H, (ctx) => {
    leftPage(ctx, f, 83, "IDENTITY · THE MARK");
    // construction: the PhE mark printed in its primary colourway, with its clear-space box pencilled round it
    // (two dot diameters on every side) and the three baseline dots ringed
    const mw = 520;
    const mx = L + 300;
    const my = 600;
    const u = mw / PHE.W; // logo units → px
    ctx.strokeStyle = "rgba(58,56,54,0.35)";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(mx - mw / 2 - 51 * u, my - (PHE.H * u) / 2 - 51 * u, mw + 102 * u, PHE.H * u + 102 * u);
    ctx.beginPath();
    ctx.moveTo(mx - mw / 2 - 30, my - (PHE.H * u) / 2 + 147 * u);
    ctx.lineTo(mx + mw / 2 + 30, my - (PHE.H * u) / 2 + 147 * u);
    ctx.stroke();
    drawPhe(ctx, mx, my, mw, PHE.violet, PHE.blue);
    ctx.strokeStyle = GRAPHITE;
    ctx.lineWidth = 2.2;
    for (const [dx, dy] of [[12.75, 138.19], [276.24, 147.09], [426.24, 147.09]]) {
      ctx.beginPath();
      ctx.arc(mx - mw / 2 + dx * u, my - (PHE.H * u) / 2 + dy * u, 30, 0, Math.PI * 2);
      ctx.stroke();
    }
    hand(ctx, f, "people + places = experiences", L + 60, 930);
    // palette chips
    const chips: [string, string][] = [
      ["#2A0D6E", "VIOLET"],
      ["#2563EB", "ELECTRIC BLUE"],
      ["#F4F1EB", "WARM WHITE"],
      ["#1A1033", "NIGHT INK"],
    ];
    chips.forEach(([c, n], i) => {
      const x = L + 720 + i * 190;
      ctx.fillStyle = c;
      ctx.fillRect(x, 420, 150, 220);
      ctx.strokeStyle = "rgba(36,33,29,0.25)";
      ctx.lineWidth = 1.5;
      ctx.strokeRect(x, 420, 150, 220);
      ctx.fillStyle = INK;
      ctx.font = `400 18px ${f.mono}`;
      ctx.letterSpacing = "2px";
      ctx.fillText(n, x, 680);
      ctx.fillText(c, x, 710);
      ctx.letterSpacing = "0px";
    });
    // type specimen
    ctx.fillStyle = INK;
    ctx.font = `400 120px ${f.display}`;
    ctx.fillText("Aa", L + 720, 900);
    ctx.font = `400 40px ${f.book}`;
    ctx.fillText("We compose experiences.", L + 900, 880);
    ctx.font = `400 22px ${f.mono}`;
    ctx.fillText("KEY ART · PRINT · WAYFINDING · MOTION", L + 720, 980);
    hand(ctx, f, "blue is the spark, not the room", L + 740, 1120);
    ctx.strokeStyle = GRAPHITE;
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(L + 1030, 1100);
    ctx.quadraticCurveTo(L + 1100, 800, L + 950, 660);
    ctx.stroke();
    hand(ctx, f, "clear space = two dots", L + 60, 1260);
  });
}

/** Spread 1, right: scored hinge lines and a printed grid, where the brand wall stands. */
export function brandPage(f: Fonts, hinges: number[]) {
  return canvasTexture(W, H, (ctx) => {
    fibre(ctx, W, H, PAPER, 87, 1);
    const g = ctx.createLinearGradient(0, 0, 160, 0);
    g.addColorStop(0, "rgba(110,88,60,0.16)");
    g.addColorStop(1, "rgba(110,88,60,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 160, H);
    ctx.strokeStyle = "rgba(120,100,76,0.08)";
    ctx.lineWidth = 1;
    for (let x = 200; x < W - 60; x += 64) {
      ctx.beginPath();
      ctx.moveTo(x, 80);
      ctx.lineTo(x, H - 140);
      ctx.stroke();
    }
    ctx.strokeStyle = "rgba(120,100,76,0.16)";
    ctx.lineWidth = 2;
    hinges.forEach((z) => {
      const y = pz(z);
      ctx.beginPath();
      ctx.moveTo(W * 0.1, y);
      ctx.lineTo(W * 0.9, y);
      ctx.stroke();
    });
    ctx.fillStyle = "rgba(36,33,29,0.7)";
    ctx.textAlign = "center";
    ctx.font = `400 20px ${f.mono}`;
    ctx.letterSpacing = "8px";
    ctx.fillText("PURPLEHAT  ·  DESIGN & BRANDING · THE BRAND WALL", W / 2, H - 70);
    ctx.letterSpacing = "0px";
  });
}

/** Spread 2, left: wireframes in pencil, a sitemap, the registration flow. */
export function webNotes(f: Fonts, ph: Photos = {}) {
  return canvasTexture(W, H, (ctx) => {
    leftPage(ctx, f, 89, "PLATFORM · REGISTRATION");
    ctx.strokeStyle = GRAPHITE;
    ctx.lineWidth = 2.2;
    // three wireframes: home, register, badge
    const frames = [
      [L + 20, 340, "home"],
      [L + 420, 340, "register"],
      [L + 820, 340, "badge + QR"],
    ] as const;
    frames.forEach(([x, y, n]) => {
      ctx.strokeRect(x, y, 300, 520);
      ctx.strokeRect(x + 24, y + 30, 252, 36);
      ctx.strokeRect(x + 24, y + 90, 252, 150);
      for (let k = 0; k < 4; k++) {
        ctx.beginPath();
        ctx.moveTo(x + 24, y + 280 + k * 36);
        ctx.lineTo(x + 24 + 200 - k * 30, y + 280 + k * 36);
        ctx.stroke();
      }
      ctx.strokeRect(x + 70, y + 440, 160, 44);
      hand(ctx, f, n, x + 10, y + 580, 34);
    });
    ctx.beginPath();
    ctx.moveTo(L + 330, 600);
    ctx.lineTo(L + 410, 600);
    ctx.moveTo(L + 730, 600);
    ctx.lineTo(L + 810, 600);
    ctx.stroke();
    // flow notes
    ctx.fillStyle = INK;
    ctx.font = `400 26px ${f.mono}`;
    const rows = ["01  Register in under a minute", "02  Pay, invoice, confirm", "03  Badge on the phone", "04  Scan at the door"];
    rows.forEach((r, i) => ctx.fillText(r, L + 20, 1040 + i * 64));
    hand(ctx, f, "QR at the desk → 3 s per delegate", L + 700, 1100);
    hand(ctx, f, "test on 3G", L + 700, 1190);
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.ellipse(L + 780, 1180, 110, 44, -0.08, 0, Math.PI * 2);
    ctx.stroke();
    clipPhoto(ctx, ph.scan, 1380, 300, 470, 0.045, "OPAI 2025 · QR check-in", f);
  });
}

/** Spread 2, right: the laptop's keyboard deck printed flat under its standing screen, hinge lines. */
export function webPage(f: Fonts, hinges: number[]) {
  return canvasTexture(W, H, (ctx) => {
    fibre(ctx, W, H, PAPER, 91, 1);
    const g = ctx.createLinearGradient(0, 0, 160, 0);
    g.addColorStop(0, "rgba(110,88,60,0.16)");
    g.addColorStop(1, "rgba(110,88,60,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 160, H);
    ctx.strokeStyle = "rgba(120,100,76,0.16)";
    ctx.lineWidth = 2;
    hinges.forEach((z) => {
      const y = pz(z);
      ctx.beginPath();
      ctx.moveTo(W * 0.1, y);
      ctx.lineTo(W * 0.9, y);
      ctx.stroke();
    });
    // keyboard deck: 15 × 5.4 cm in front of the screen hinge at z −6.2
    const x0 = px(0.8 - 7.5);
    const x1 = px(0.8 + 7.5);
    const y0 = pz(-6.1);
    const y1 = pz(-0.7);
    ctx.fillStyle = "rgba(36,33,29,0.05)";
    ctx.beginPath();
    ctx.roundRect(x0, y0, x1 - x0, y1 - y0, 18);
    ctx.fill();
    ctx.strokeStyle = "rgba(36,33,29,0.28)";
    ctx.lineWidth = 2;
    ctx.stroke();
    const kw = (x1 - x0 - 60) / 14;
    for (let r = 0; r < 5; r++)
      for (let k = 0; k < 14; k++) {
        const x = x0 + 30 + k * kw;
        const y = y0 + 28 + r * 44;
        ctx.strokeStyle = "rgba(36,33,29,0.22)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.roundRect(x + 3, y, kw - 6, 36, 6);
        ctx.stroke();
      }
    ctx.beginPath();
    ctx.roundRect((x0 + x1) / 2 - 140, y1 - 150, 280, 120, 12);
    ctx.stroke();
    ctx.fillStyle = "rgba(36,33,29,0.7)";
    ctx.textAlign = "center";
    ctx.font = `400 20px ${f.mono}`;
    ctx.letterSpacing = "8px";
    ctx.fillText("PURPLEHAT  ·  WEBSITES, APPS & SOFTWARE", W / 2, H - 70);
    ctx.letterSpacing = "0px";
  });
}
