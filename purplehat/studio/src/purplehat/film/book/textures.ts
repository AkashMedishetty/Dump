import * as THREE from "three";
import { canvasTexture, rng } from "./util";

/** All authored surfaces for the book, drawn in canvas 2D. Units on the page: centimetres → px via scale. */

export type Fonts = { hand: string; book: string; mono: string; display: string };

export const INK = "#24211d";
export const GRAPHITE = "rgba(58,56,54,0.82)";

/** Paper fibre: very low contrast mottling + a few long fibres. Used as colour on page textures. */
export function fibre(ctx: CanvasRenderingContext2D, w: number, h: number, base: string, seed: number, amount = 1) {
  ctx.fillStyle = base;
  ctx.fillRect(0, 0, w, h);
  const r = rng(seed);
  // cloudy formation
  for (let i = 0; i < 220; i++) {
    const x = r() * w;
    const y = r() * h;
    const s = (20 + r() * 90) * (w / 2048);
    const g = ctx.createRadialGradient(x, y, 0, x, y, s);
    const a = 0.018 * amount * r();
    g.addColorStop(0, r() > 0.5 ? `rgba(120,96,64,${a})` : `rgba(255,252,244,${a * 1.4})`);
    g.addColorStop(1, "rgba(0,0,0,0)");
    ctx.fillStyle = g;
    ctx.fillRect(x - s, y - s, s * 2, s * 2);
  }
  ctx.lineCap = "round";
  for (let i = 0; i < 260; i++) {
    const x = r() * w;
    const y = r() * h;
    const l = (4 + r() * 18) * (w / 2048);
    const a = r() * Math.PI * 2;
    ctx.strokeStyle = `rgba(110,90,62,${0.05 * amount * r()})`;
    ctx.lineWidth = 0.6 + r() * 0.8;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.quadraticCurveTo(x + Math.cos(a) * l * 0.5 + (r() - 0.5) * l * 0.3, y + Math.sin(a) * l * 0.5, x + Math.cos(a) * l, y + Math.sin(a) * l);
    ctx.stroke();
  }
}

export const PAPER = "#f2ece1";
export const PAPER_WARM = "#ece3d3";

/** Limewashed oak desk: pale, warm, very low contrast grain running along x. */
export function deskTexture() {
  return canvasTexture(
    1024,
    1024,
    (ctx, w, h) => {
      ctx.fillStyle = "#e2cfb4";
      ctx.fillRect(0, 0, w, h);
      const r = rng(11);
      // broad, soft value drift (the oak's figure), no streaks
      for (let i = 0; i < 26; i++) {
        const x = r() * w;
        const y = r() * h;
        const s = 120 + r() * 260;
        const g = ctx.createRadialGradient(x, y, 0, x, y, s);
        const a = 0.025 + r() * 0.03;
        g.addColorStop(0, r() > 0.5 ? `rgba(236,222,198,${a})` : `rgba(160,132,98,${a})`);
        g.addColorStop(1, "rgba(0,0,0,0)");
        ctx.fillStyle = g;
        ctx.fillRect(x - s, y - s, s * 2, s * 2);
      }
      // two wide planks per tile, subtle value shifts
      for (let p = 0; p < 2; p++) {
        const y0 = (p / 2) * h;
        ctx.fillStyle = `rgba(${p ? "240,228,206" : "150,124,92"},0.03)`;
        ctx.fillRect(0, y0, w, h / 2);
        // grain lines: very low contrast, wide spacing
        for (let i = 0; i < 34; i++) {
          const y = y0 + r() * (h / 2);
          const amp = 3 + r() * 8;
          const f = 0.0015 + r() * 0.003;
          const ph = r() * 10;
          ctx.strokeStyle = `rgba(128,100,70,${0.012 + r() * 0.022})`;
          ctx.lineWidth = 1.2 + r() * 2.4;
          ctx.beginPath();
          for (let x = 0; x <= w; x += 16) {
            const yy = y + Math.sin(x * f + ph) * amp + Math.sin(x * f * 3.1 + ph) * amp * 0.25;
            if (x === 0) ctx.moveTo(x, yy);
            else ctx.lineTo(x, yy);
          }
          ctx.stroke();
        }
        // seam
        ctx.fillStyle = "rgba(90,72,52,0.07)";
        ctx.fillRect(0, y0, w, 2);
      }
    },
    { repeat: [1, 1] },
  );
}

/** Linen weave for the boards: colour + normal. One tile = 1 cm, ~26 threads. */
export function linenTextures() {
  const N = 256;
  const threads = 26;
  const r = rng(7);
  const heights = new Float32Array(N * N);
  const jitterU = Array.from({ length: threads }, () => 0.75 + r() * 0.5);
  const jitterV = Array.from({ length: threads }, () => 0.75 + r() * 0.5);
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      const u = (x / N) * threads;
      const v = (y / N) * threads;
      const iu = Math.floor(u);
      const iv = Math.floor(v);
      const fu = u - iu;
      const fv = v - iv;
      const over = (iu + iv) % 2 === 0;
      const warp = Math.sin(Math.PI * fu) * jitterU[iu % threads];
      const weft = Math.sin(Math.PI * fv) * jitterV[iv % threads];
      heights[y * N + x] = over ? warp * (0.6 + 0.4 * Math.sin(Math.PI * fv)) : weft * (0.6 + 0.4 * Math.sin(Math.PI * fu));
    }
  }
  const map = canvasTexture(
    N,
    N,
    (ctx) => {
      const img = ctx.createImageData(N, N);
      for (let i = 0; i < N * N; i++) {
        const h = heights[i];
        const c = 30 + h * 16 + (r() - 0.5) * 6;
        img.data[i * 4] = c;
        img.data[i * 4 + 1] = c;
        img.data[i * 4 + 2] = c + 2;
        img.data[i * 4 + 3] = 255;
      }
      ctx.putImageData(img, 0, 0);
    },
    { repeat: [1, 1] },
  );
  const normal = canvasTexture(
    N,
    N,
    (ctx) => {
      const img = ctx.createImageData(N, N);
      const at = (x: number, y: number) => heights[((y + N) % N) * N + ((x + N) % N)];
      for (let y = 0; y < N; y++) {
        for (let x = 0; x < N; x++) {
          const dx = (at(x + 1, y) - at(x - 1, y)) * 1.6;
          const dy = (at(x, y + 1) - at(x, y - 1)) * 1.6;
          const l = Math.hypot(dx, dy, 1);
          const i = (y * N + x) * 4;
          img.data[i] = ((-dx / l) * 0.5 + 0.5) * 255;
          img.data[i + 1] = ((dy / l) * 0.5 + 0.5) * 255;
          img.data[i + 2] = ((1 / l) * 0.5 + 0.5) * 255;
          img.data[i + 3] = 255;
        }
      }
      ctx.putImageData(img, 0, 0);
    },
    { srgb: false, repeat: [1, 1] },
  );
  return { map, normal };
}

/** Fine page-edge lines for the block's three visible edges. */
export function pageEdgeTexture() {
  return canvasTexture(
    512,
    256,
    (ctx, w, h) => {
      ctx.fillStyle = PAPER_WARM;
      ctx.fillRect(0, 0, w, h);
      const r = rng(3);
      for (let y = 0; y < h; y += 1) {
        const a = r();
        ctx.fillStyle = a > 0.55 ? `rgba(110,90,64,${0.05 + r() * 0.1})` : `rgba(255,252,246,${r() * 0.12})`;
        ctx.fillRect(0, y, w, 1);
      }
      // soft grime toward the edges the thumb touches
      const g = ctx.createLinearGradient(0, 0, w, 0);
      g.addColorStop(0, "rgba(120,100,70,0.05)");
      g.addColorStop(0.5, "rgba(0,0,0,0)");
      g.addColorStop(1, "rgba(120,100,70,0.06)");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, w, h);
    },
    { anisotropy: 8 },
  );
}

/** Cover label: an ivory card pasted onto the board. 10 × 6 cm. */
export function coverLabelTexture(f: Fonts) {
  return canvasTexture(1000, 600, (ctx, w, h) => {
    fibre(ctx, w, h, PAPER, 21, 0.6);
    ctx.strokeStyle = "rgba(36,33,29,0.75)";
    ctx.lineWidth = 2;
    ctx.strokeRect(34, 34, w - 68, h - 68);
    ctx.lineWidth = 1;
    ctx.strokeRect(46, 46, w - 92, h - 92);
    ctx.fillStyle = INK;
    ctx.textAlign = "center";
    ctx.font = `400 30px ${f.mono}`;
    ctx.letterSpacing = "10px";
    ctx.fillText("PROMPT BOOK", w / 2, 150);
    ctx.letterSpacing = "0px";
    ctx.font = `400 128px ${f.display}`;
    ctx.fillText("PurpleHat", w / 2, 330);
    ctx.fillStyle = "rgba(36,33,29,0.8)";
    ctx.fillRect(w / 2 - 60, 385, 120, 2);
    ctx.font = `400 26px ${f.mono}`;
    ctx.letterSpacing = "6px";
    ctx.fillText("HYDERABAD · 2020", w / 2, 460);
    ctx.letterSpacing = "0px";
    ctx.fillStyle = GRAPHITE;
    ctx.font = `400 34px ${f.hand}`;
    ctx.textAlign = "left";
    ctx.fillText("crew copy", 96, 540);
  });
}

/** Endpaper: inside of the front board, 28 × 21 → 2048 × 1536. */
export function endpaperTexture(f: Fonts) {
  return canvasTexture(2048, 1536, (ctx, w, h) => {
    fibre(ctx, w, h, "#efe7d9", 5, 1);
    // bookplate, lower right of the endpaper (near the gutter so it faces the title page)
    const bw = 520;
    const bh = 330;
    const bx = w - bw - 250;
    const by = h - bh - 330;
    ctx.save();
    ctx.translate(bx + bw / 2, by + bh / 2);
    ctx.rotate(-0.012);
    ctx.fillStyle = "#f6f1e7";
    ctx.shadowColor = "rgba(80,60,40,0.12)";
    ctx.shadowBlur = 6;
    ctx.fillRect(-bw / 2, -bh / 2, bw, bh);
    ctx.shadowBlur = 0;
    ctx.strokeStyle = "rgba(36,33,29,0.7)";
    ctx.lineWidth = 1.5;
    ctx.strokeRect(-bw / 2 + 18, -bh / 2 + 18, bw - 36, bh - 36);
    ctx.fillStyle = INK;
    ctx.textAlign = "center";
    ctx.font = `400 20px ${f.mono}`;
    ctx.letterSpacing = "6px";
    ctx.fillText("EX LIBRIS", 0, -bh / 2 + 70);
    ctx.letterSpacing = "0px";
    ctx.font = `italic 400 44px ${f.book}`;
    ctx.fillText("This book belongs", 0, -12);
    ctx.fillText("to the crew.", 0, 40);
    ctx.font = `400 19px ${f.mono}`;
    ctx.letterSpacing = "4px";
    ctx.fillText("PURPLEHAT · HYDERABAD · 2020", 0, bh / 2 - 56);
    ctx.restore();
    // pencil note
    ctx.save();
    ctx.translate(bx + 30, by + bh + 150);
    ctx.rotate(-0.035);
    ctx.fillStyle = GRAPHITE;
    ctx.font = `400 64px ${f.hand}`;
    ctx.fillText("Doors always at 8.", 0, 0);
    ctx.strokeStyle = GRAPHITE;
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(4, 22);
    ctx.bezierCurveTo(160, 30, 320, 16, 470, 26);
    ctx.stroke();
    ctx.restore();
  });
}

/** Title page (top of the page block), 28 × 21 → 2048 × 1536. */
export function titlePageTexture(f: Fonts, printTagline: boolean, flatTagline = false) {
  return canvasTexture(2048, 1536, (ctx, w, h) => {
    fibre(ctx, w, h, PAPER, 9, 1);
    // gutter shade (spine on the left)
    const g = ctx.createLinearGradient(0, 0, 160, 0);
    g.addColorStop(0, "rgba(110,88,60,0.16)");
    g.addColorStop(1, "rgba(110,88,60,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 160, h);
    ctx.fillStyle = INK;
    ctx.textAlign = "center";
    ctx.font = `400 24px ${f.mono}`;
    ctx.letterSpacing = "12px";
    ctx.fillText("THE PROMPT BOOK", w / 2, 190);
    ctx.letterSpacing = "0px";
    ctx.fillRect(w / 2 - 40, 226, 80, 2);
    if (printTagline) {
      ctx.font = `400 150px ${f.display}`;
      ctx.fillText("We compose experiences.", w / 2, h * 0.55);
    } else {
      // the hinge line where the tagline strip is glued: a scored fold, printed faint
      const y = h - (9 / 21) * h;
      ctx.strokeStyle = "rgba(120,100,76,0.18)";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(w * 0.14, y);
      ctx.lineTo(w * 0.86, y);
      ctx.stroke();
      // the tagline card folded flat toward the reader (seen from its back): takes over from the
      // standing letters once they lie down, so the lifting page carries them with it
      if (flatTagline) {
      ctx.save();
      ctx.translate(w / 2, y);
      ctx.scale(1, -1);
      ctx.font = `400 ${(250 * (22 / 2048) * (w / 28)).toFixed(1)}px ${f.display}`;
      ctx.shadowColor = "rgba(80,62,44,0.32)";
      ctx.shadowBlur = 3;
      ctx.shadowOffsetY = -2;
      ctx.fillStyle = "#f6f1e8";
      ctx.fillText("We compose experiences.", 0, 0);
      ctx.restore();
      }
    }
    ctx.font = `400 22px ${f.mono}`;
    ctx.letterSpacing = "8px";
    ctx.fillText("PURPLEHAT · HYDERABAD · SINCE 2020", w / 2, h - 170);
    ctx.letterSpacing = "0px";
    ctx.font = `italic 400 34px ${f.book}`;
    ctx.fillStyle = "rgba(36,33,29,0.78)";
    ctx.fillText("Called cue by cue, from this book.", w / 2, h - 110);
    // pencil tick in the margin
    ctx.fillStyle = GRAPHITE;
    ctx.font = `400 46px ${f.hand}`;
    ctx.textAlign = "left";
    ctx.fillText("SB", w - 220, 300);
    ctx.strokeStyle = GRAPHITE;
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.ellipse(w - 196, 285, 50, 36, -0.1, 0, Math.PI * 2);
    ctx.stroke();
  });
}

/** The standing tagline: letters cut from card, alpha-masked. Returns texture + aspect. */
export function taglineTexture(f: Fonts) {
  const w = 2048;
  const h = 360;
  const tex = canvasTexture(w, h, (ctx) => {
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = PAPER;
    ctx.textAlign = "center";
    ctx.textBaseline = "alphabetic";
    ctx.font = `400 250px ${f.display}`;
    ctx.fillText("We compose experiences.", w / 2, 270);
    // the tab strip the letters are cut from: joins every letter at the base
    ctx.fillRect(90, 262, w - 180, 34);
  });
  tex.anisotropy = 8;
  return { tex, aspect: w / h };
}

/** Laminate card face, 6 × 9 cm. */
export function laminateTexture(f: Fonts) {
  return canvasTexture(600, 900, (ctx, w, h) => {
    fibre(ctx, w, h, "#f4efe6", 31, 0.4);
    ctx.fillStyle = "#2a2723";
    ctx.fillRect(0, h - 170, w, 170);
    ctx.fillStyle = "#f4efe6";
    ctx.textAlign = "center";
    ctx.font = `400 64px ${f.mono}`;
    ctx.letterSpacing = "18px";
    ctx.fillText("CREW", w / 2 + 9, h - 62);
    ctx.letterSpacing = "0px";
    ctx.fillStyle = INK;
    ctx.font = `400 84px ${f.display}`;
    ctx.fillText("PurpleHat", w / 2, 330);
    ctx.font = `400 22px ${f.mono}`;
    ctx.letterSpacing = "5px";
    ctx.fillText("ALL AREAS", w / 2, 400);
    ctx.letterSpacing = "0px";
    ctx.fillStyle = "rgba(36,33,29,0.14)";
    ctx.fillRect(w / 2 - 70, 120, 140, 6);
    ctx.beginPath();
    ctx.arc(w / 2, 60, 22, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(36,33,29,0.35)";
    ctx.fill();
  });
}

/** Cedar grain for the pencil. */
export function cedarTexture() {
  return canvasTexture(
    256,
    256,
    (ctx, w, h) => {
      ctx.fillStyle = "#c9976a";
      ctx.fillRect(0, 0, w, h);
      const r = rng(17);
      for (let i = 0; i < 70; i++) {
        ctx.strokeStyle = `rgba(${r() > 0.5 ? "140,86,48" : "230,190,150"},${0.12 + r() * 0.18})`;
        ctx.lineWidth = 0.5 + r() * 1.5;
        const x = r() * w;
        ctx.beginPath();
        ctx.moveTo(x, 0);
        ctx.bezierCurveTo(x + (r() - 0.5) * 8, h * 0.3, x + (r() - 0.5) * 8, h * 0.7, x + (r() - 0.5) * 6, h);
        ctx.stroke();
      }
    },
    { repeat: [1, 1] },
  );
}

/**
 * The window cookie: mullions + a sprig of leaves, pre-blurred once; the leaves are
 * re-composited with a small sway each frame (cheap drawImage, no per-frame blur).
 */
export class WindowCookie {
  readonly texture: THREE.CanvasTexture;
  private readonly ctx: CanvasRenderingContext2D;
  private readonly frame: HTMLCanvasElement;
  private readonly leaves: HTMLCanvasElement;
  private readonly size: number;

  constructor(size = 512) {
    this.size = size;
    const make = () => {
      const c = document.createElement("canvas");
      c.width = c.height = size;
      return c;
    };
    // window frame: light rectangle with a cross of mullions, blurred
    this.frame = make();
    {
      const raw = make();
      const c = raw.getContext("2d")!;
      c.fillStyle = "#000";
      c.fillRect(0, 0, size, size);
      c.fillStyle = "#fff";
      // a real window: 3 × 2 panes, thin mullions (1/12 of a pane), inside the cone's inscribed circle
      const x0 = size * 0.19;
      const W = size * 0.62;
      const pw = W / (3 + 2 / 12);
      const m = pw / 12;
      const H = size * 0.6;
      const y0 = (size - H) / 2;
      const ph = (H - m * 1.3) / 2;
      for (let col = 0; col < 3; col++) {
        for (let row = 0; row < 2; row++) {
          c.fillRect(x0 + col * (pw + m), y0 + row * (ph + m * 1.3), pw, ph);
        }
      }
      const fc = this.frame.getContext("2d")!;
      // window 2–3 m from the desk: 2–3 cm penumbra (~0.24 cm per cookie px)
      fc.filter = `blur(${size * 0.009}px)`;
      fc.drawImage(raw, 0, 0);
      fc.filter = "none";
    }
    // leaves: dark sprig entering from the top-left pane, blurred more (further from the glass)
    this.leaves = make();
    {
      const raw = make();
      const c = raw.getContext("2d")!;
      const r = rng(42);
      c.fillStyle = "#000";
      c.strokeStyle = "#000";
      const branch = (x0: number, y0: number, ang: number, len: number, depth: number) => {
        const x1 = x0 + Math.cos(ang) * len;
        const y1 = y0 + Math.sin(ang) * len;
        c.lineWidth = Math.max(1.2, depth * 2.2);
        c.beginPath();
        c.moveTo(x0, y0);
        c.lineTo(x1, y1);
        c.stroke();
        const n = 4 + Math.floor(r() * 3);
        for (let i = 1; i <= n; i++) {
          const t = i / (n + 1);
          const px = x0 + (x1 - x0) * t;
          const py = y0 + (y1 - y0) * t;
          for (const side of [-1, 1]) {
            const la = ang + side * (0.7 + r() * 0.5);
            const ll = size * (0.03 + r() * 0.035);
            c.save();
            c.translate(px + Math.cos(la) * ll * 0.6, py + Math.sin(la) * ll * 0.6);
            c.rotate(la);
            c.beginPath();
            c.ellipse(0, 0, ll * 0.75, ll * 0.3, 0, 0, Math.PI * 2);
            c.fill();
            c.restore();
          }
        }
        if (depth > 0) {
          branch(x1, y1, ang - 0.5 + r() * 0.2, len * 0.7, depth - 1);
          branch(x1, y1, ang + 0.4 + r() * 0.2, len * 0.6, depth - 1);
        }
      };
      void branch;
      // three soft leaf clusters overlapping the upper-left pane, outside the glass
      const cluster = (cx: number, cy: number, rad: number, n: number) => {
        for (let i = 0; i < n; i++) {
          const a = r() * Math.PI * 2;
          const d = Math.sqrt(r()) * rad;
          const ll = size * (0.018 + r() * 0.02);
          c.save();
          c.translate(cx + Math.cos(a) * d, cy + Math.sin(a) * d);
          c.rotate(r() * Math.PI);
          c.beginPath();
          c.ellipse(0, 0, ll, ll * 0.42, 0, 0, Math.PI * 2);
          c.fill();
          c.restore();
        }
      };
      c.lineWidth = size * 0.006;
      c.beginPath();
      c.moveTo(size * 0.12, size * 0.1);
      c.quadraticCurveTo(size * 0.24, size * 0.2, size * 0.33, size * 0.3);
      c.stroke();
      cluster(size * 0.25, size * 0.24, size * 0.05, 26);
      cluster(size * 0.33, size * 0.31, size * 0.04, 18);
      cluster(size * 0.2, size * 0.33, size * 0.035, 14);
      const lc = this.leaves.getContext("2d")!;
      lc.filter = `blur(${size * 0.016}px)`;
      lc.drawImage(raw, 0, 0);
      lc.filter = "none";
    }
    const canvas = make();
    this.ctx = canvas.getContext("2d")!;
    this.texture = new THREE.CanvasTexture(canvas);
    this.texture.colorSpace = THREE.SRGBColorSpace;
    this.update(0);
  }

  /** sway in radians-ish (small), drawn about the branch's root at the top-left. */
  update(sway: number) {
    const { ctx, size } = this;
    ctx.globalCompositeOperation = "source-over";
    ctx.fillStyle = "#000";
    ctx.fillRect(0, 0, size, size);
    ctx.drawImage(this.frame, 0, 0);
    ctx.globalCompositeOperation = "multiply";
    ctx.save();
    ctx.globalAlpha = 0.72;
    const s = size * 0.28;
    ctx.translate(s, s);
    ctx.rotate(sway * 0.035);
    ctx.translate(-s + sway * size * 0.01, -s + sway * size * 0.005);
    // leaves are black on transparent: draw on white to multiply
    ctx.drawImage(this.leaves, 0, 0);
    ctx.restore();
    ctx.globalCompositeOperation = "source-over";
    this.texture.needsUpdate = true;
  }
}

/** The tagline as a binary mask (letters + joining tab), for building real card thickness. */
export function taglineMask(f: Fonts, w = 1100) {
  const h = Math.round(w * (360 / 2048));
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d")!;
  const k = w / 2048;
  ctx.fillStyle = "#fff";
  ctx.textAlign = "center";
  ctx.textBaseline = "alphabetic";
  ctx.font = `400 ${250 * k}px ${f.display}`;
  ctx.fillText("We compose experiences.", w / 2, 270 * k);
  ctx.fillRect(90 * k, 262 * k, w - 180 * k, 34 * k);
  return ctx.getImageData(0, 0, w, h);
}

/** Card for a pop-up layer: paper with cut-outs. draw() works in centimetres (origin top-left). */
export function cutCard(wCm: number, hCm: number, draw: (ctx: CanvasRenderingContext2D) => void, ppc = 44) {
  const tex = canvasTexture(Math.round(wCm * ppc), Math.round(hCm * ppc), (ctx, w, h) => {
    ctx.clearRect(0, 0, w, h);
    ctx.save();
    ctx.scale(ppc, ppc);
    draw(ctx);
    ctx.restore();
    // Paper tone only where the card exists. "source-in" clears everything outside the source shape on EVERY
    // draw call, so fibre()'s ~480 small strokes and gradients erased the card down to its last stroke and
    // alphaTest dropped every layer. Paint the fibre on its own canvas, then composite it once.
    const paper = document.createElement("canvas");
    paper.width = w;
    paper.height = h;
    const pctx = paper.getContext("2d");
    if (pctx) {
      fibre(pctx, w, h, "#f3eee4", 13, 0.5);
      ctx.globalCompositeOperation = "source-in";
      ctx.drawImage(paper, 0, 0);
      ctx.globalCompositeOperation = "source-over";
    }
  });
  return tex;
}

const RUN = [
  ["06:00", "Load-in", "signage, desks, laptops"],
  ["07:00", "Crew call", "headsets on, channel 1"],
  ["07:30", "Registration opens", "six desks live"],
  ["08:00", "Doors", ""],
  ["09:30", "Plenary", "house to half"],
] as const;

/**
 * Spread 2, left: the back of the title page. Printed run of show, pencil in Kalam, a ruler plan
 * of the hall and the clipped photo. Returns the photo rect in canvas px for click hits.
 */
export function notesTexture(f: Fonts, photo: HTMLImageElement | null) {
  const w = 2048;
  const h = 1536;
  const photoRect = { x: 1180, y: 250, w: 640, h: 440 };
  const tex = canvasTexture(w, h, (ctx) => {
    fibre(ctx, w, h, PAPER, 29, 1);
    // gutter on the right of the left page
    const g = ctx.createLinearGradient(w, 0, w - 170, 0);
    g.addColorStop(0, "rgba(110,88,60,0.18)");
    g.addColorStop(1, "rgba(110,88,60,0)");
    ctx.fillStyle = g;
    ctx.fillRect(w - 170, 0, 170, h);
    const L = 170;
    ctx.fillStyle = INK;
    ctx.font = `400 22px ${f.mono}`;
    ctx.letterSpacing = "8px";
    ctx.fillText("RUN OF SHOW · DAY 1", L, 190);
    ctx.fillStyle = "rgba(36,33,29,0.55)";
    ctx.fillText("ILLUSTRATIVE", L, 228);
    ctx.letterSpacing = "0px";
    ctx.fillStyle = "rgba(36,33,29,0.8)";
    ctx.fillRect(L, 256, 820, 2);
    RUN.forEach(([t, what, note], i) => {
      const y = 350 + i * 128;
      ctx.fillStyle = INK;
      ctx.font = `400 26px ${f.mono}`;
      ctx.fillText(t, L + 70, y);
      ctx.font = `400 46px ${f.book}`;
      ctx.fillText(what, L + 230, y);
      if (note) {
        ctx.font = `italic 400 32px ${f.book}`;
        ctx.fillStyle = "rgba(36,33,29,0.66)";
        ctx.fillText(note, L + 230, y + 42);
      }
      ctx.fillStyle = "rgba(36,33,29,0.14)";
      ctx.fillRect(L, y + 70, 820, 1.5);
      // pencil: circled cue numbers
      ctx.strokeStyle = GRAPHITE;
      ctx.fillStyle = GRAPHITE;
      ctx.lineWidth = 2.6;
      ctx.font = `400 34px ${f.hand}`;
      ctx.fillText(String(i + 1), L + 14, y + 4);
      ctx.beginPath();
      ctx.ellipse(L + 24, y - 8, 30, 27, -0.2 + i * 0.1, 0.3, Math.PI * 2 + 0.1);
      ctx.stroke();
    });
    // pencil: SB standby marks, arrows into the margin, GO at doors
    ctx.font = `400 40px ${f.hand}`;
    ctx.fillText("SB", L + 900, 600);
    ctx.fillText("SB", L + 900, 350);
    const arrow = (x0: number, y0: number, x1: number, y1: number) => {
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.quadraticCurveTo((x0 + x1) / 2, y0 - 26, x1, y1);
      ctx.stroke();
      const a = Math.atan2(y1 - y0 + 26, x1 - x0);
      ctx.beginPath();
      ctx.moveTo(x1, y1);
      ctx.lineTo(x1 - 18 * Math.cos(a - 0.45), y1 - 18 * Math.sin(a - 0.45));
      ctx.moveTo(x1, y1);
      ctx.lineTo(x1 - 18 * Math.cos(a + 0.45), y1 - 18 * Math.sin(a + 0.45));
      ctx.stroke();
    };
    arrow(L + 700, 590, L + 880, 590);
    arrow(L + 720, 340, L + 880, 340);
    ctx.font = `400 58px ${f.hand}`;
    ctx.fillText("GO", L + 890, 752); // its ring is pencilled live when the show is called
    ctx.lineWidth = 3;
    ctx.font = `400 34px ${f.hand}`;
    ctx.fillText("house to half on the GO", L + 520, 1024);
    // ruler plan of the hall
    const px = L;
    const py = 1110;
    ctx.lineWidth = 1.8;
    ctx.strokeStyle = "rgba(58,56,54,0.7)";
    ctx.strokeRect(px, py, 560, 300);
    ctx.strokeRect(px + 170, py + 18, 220, 40); // stage
    for (let r = 0; r < 3; r++) {
      ctx.beginPath();
      ctx.moveTo(px + 90, py + 100 + r * 40);
      ctx.lineTo(px + 260, py + 100 + r * 40);
      ctx.moveTo(px + 300, py + 100 + r * 40);
      ctx.lineTo(px + 470, py + 100 + r * 40);
      ctx.stroke();
    }
    for (let d = 0; d < 6; d++) ctx.strokeRect(px + 110 + d * 58, py + 240, 44, 22); // desks
    ctx.font = `400 26px ${f.hand}`;
    ctx.fillText("stage", px + 400, py + 48);
    ctx.fillText("reg · 6 desks", px + 150, py + 294);
    ctx.fillText("doors", px + 580, py + 280);
    arrow(px + 640, py + 250, px + 568, py + 250);
    // the clipped photo: a real print, white border, slightly rotated, soft shadow
    ctx.save();
    const { x, y, w: pw, h: ph } = photoRect;
    ctx.translate(x + pw / 2, y + ph / 2);
    ctx.rotate(0.035);
    ctx.shadowColor = "rgba(60,44,28,0.28)";
    ctx.shadowBlur = 26;
    ctx.shadowOffsetX = 10;
    ctx.shadowOffsetY = 14;
    ctx.fillStyle = "#fbf9f4";
    ctx.fillRect(-pw / 2, -ph / 2, pw, ph);
    ctx.shadowColor = "rgba(0,0,0,0)";
    const b = 22;
    if (photo) ctx.drawImage(photo, -pw / 2 + b, -ph / 2 + b, pw - b * 2, ph - b * 2 - 20);
    // curl: a soft sheen across the lower corner
    const cg = ctx.createLinearGradient(pw / 2 - 160, ph / 2 - 160, pw / 2, ph / 2);
    cg.addColorStop(0, "rgba(255,255,255,0)");
    cg.addColorStop(1, "rgba(255,255,255,0.22)");
    ctx.fillStyle = cg;
    ctx.fillRect(-pw / 2, -ph / 2, pw, ph);
    // paperclip
    ctx.strokeStyle = "rgba(120,122,126,0.95)";
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.roundRect(-pw / 2 + 90, -ph / 2 - 40, 44, 150, 22);
    ctx.stroke();
    ctx.beginPath();
    ctx.roundRect(-pw / 2 + 100, -ph / 2 - 24, 24, 104, 12);
    ctx.stroke();
    ctx.restore();
    ctx.fillStyle = GRAPHITE;
    ctx.font = `400 32px ${f.hand}`;
    ctx.fillText("OPAI · the desk we copy", x + 40, y + ph + 70);
  });
  tex.wrapS = THREE.RepeatWrapping;
  tex.repeat.x = -1; // seen from the back once the page lies on the left
  return { tex, photoRect, size: [w, h] as const };
}

/** Spread 2, right: the page the hall stands on — scored hinge lines, gutter, a folio. */
export function conferencePageTexture(f: Fonts, hinges: number[]) {
  return canvasTexture(2048, 1536, (ctx, w, h) => {
    fibre(ctx, w, h, PAPER, 33, 1);
    const g = ctx.createLinearGradient(0, 0, 160, 0);
    g.addColorStop(0, "rgba(110,88,60,0.16)");
    g.addColorStop(1, "rgba(110,88,60,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 160, h);
    ctx.strokeStyle = "rgba(120,100,76,0.16)";
    ctx.lineWidth = 2;
    hinges.forEach((z) => {
      const y = ((z + 10.5) / 21) * h;
      ctx.beginPath();
      ctx.moveTo(w * 0.1, y);
      ctx.lineTo(w * 0.9, y);
      ctx.stroke();
    });
    ctx.fillStyle = "rgba(36,33,29,0.7)";
    ctx.textAlign = "center";
    ctx.font = `400 20px ${f.mono}`;
    ctx.letterSpacing = "8px";
    ctx.fillText("CONFERENCES & PCO · THE HALL", w / 2, h - 70);
    ctx.letterSpacing = "0px";
  });
}
