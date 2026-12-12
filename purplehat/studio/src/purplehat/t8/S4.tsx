import React, { useLayoutEffect, useMemo, useRef } from "react";
import { F } from "./fonts";
import { NUM, glyphBounds } from "./glyph";
import { Poly, line, chain } from "./geom";
import { C, H, W, cl, inOutCubic, kick, pr, rng } from "./theme";

/** Strokes of the 4 from the glyph's bounds: diagonal + crossbar (beam A), stem (beam B). */
function fourStrokes() {
  const b = glyphBounds("4");
  const w = b.x1 - b.x0;
  const h = b.y1 - b.y0;
  const stemX = b.x0 + w * 0.7;
  const barY = b.y0 + h * 0.7;
  const A = new Poly(chain(line({ x: stemX - 20, y: b.y0 + 40 }, { x: b.x0 + 30, y: barY }, 60), line({ x: b.x0 + 30, y: barY }, { x: b.x1 - 20, y: barY }, 60)));
  const B = new Poly(line({ x: stemX, y: b.y0 + 30 }, { x: stemX, y: b.y1 - 30 }, 80));
  return { A, B, b };
}

const HEADS = [
  { x: 250, y: 130 },
  { x: 830, y: 130 },
];

/** pre-baked haze texture (seeded noise blobs), reused every frame */
let haze: HTMLCanvasElement | null = null;
function hazeTex() {
  if (haze) return haze;
  const c = document.createElement("canvas");
  c.width = W / 4;
  c.height = H / 4;
  const x = c.getContext("2d")!;
  const r = rng(404);
  for (let i = 0; i < 90; i++) {
    const cx = r() * c.width;
    const cy = r() * c.height;
    const rad = 20 + r() * 90;
    const g = x.createRadialGradient(cx, cy, 0, cx, cy, rad);
    g.addColorStop(0, `rgba(120,100,220,${0.05 + r() * 0.06})`);
    g.addColorStop(1, "rgba(120,100,220,0)");
    x.fillStyle = g;
    x.fillRect(cx - rad, cy - rad, rad * 2, rad * 2);
  }
  haze = c;
  return c;
}

/** T–4 · lighting & experiential: two moving heads write the 4 in light through haze; it burns in, strobes on the beat. */
export const S4: React.FC<{ t: number }> = ({ t }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const strokes = useMemo(fourStrokes, []);
  useLayoutEffect(() => {
    const c = ref.current;
    if (!c) return;
    const x = c.getContext("2d")!;
    x.globalCompositeOperation = "source-over";
    x.fillStyle = "#07050f";
    x.fillRect(0, 0, W, H);
    // drifting haze
    const hz = hazeTex();
    x.globalAlpha = 0.9;
    x.drawImage(hz, -40 + Math.sin(t * 0.7) * 30, -20, W + 80, H + 40);
    x.globalAlpha = 1;
    x.globalCompositeOperation = "lighter";
    const draw = inOutCubic(pr(t, 0.08, 0.92));
    const sA = draw * strokes.A.len;
    const sB = inOutCubic(pr(t, 0.2, 0.86)) * strokes.B.len;
    const spots = [strokes.A.at(sA), strokes.B.at(sB)];
    const burn = pr(t, 0.9, 1.2);
    const strobe = kick(t, 1.17, 16) + kick(t, 1.41, 16) + kick(t, 1.64, 20);
    const converge = pr(t, 1.62, 1.875);
    // the light-painted trace (long exposure)
    const trace = (p: Poly, s: number) => {
      if (s <= 1) return;
      x.beginPath();
      const p0 = p.at(0);
      x.moveTo(p0.x, p0.y);
      for (let d = 0; d <= s; d += 6) {
        const q = p.at(d);
        x.lineTo(q.x, q.y);
      }
      x.lineCap = "round";
      x.lineJoin = "round";
      x.shadowColor = C.purple;
      x.shadowBlur = 60;
      x.strokeStyle = "rgba(94,68,232,0.85)";
      x.lineWidth = 120;
      x.stroke();
      x.shadowBlur = 24;
      x.shadowColor = C.lavender;
      x.strokeStyle = "rgba(215,207,255,0.9)";
      x.lineWidth = 34;
      x.stroke();
      x.shadowBlur = 0;
      x.strokeStyle = "rgba(255,255,255,0.95)";
      x.lineWidth = 10;
      x.stroke();
    };
    x.globalAlpha = 1 - burn * 0.55;
    trace(strokes.A, sA);
    trace(strokes.B, sB);
    x.globalAlpha = 1;
    // burn-in: the 4 becomes a neon sign — a glowing tube outline with a faint fill
    if (burn > 0) {
      x.save();
      x.globalCompositeOperation = "source-over";
      x.globalAlpha = burn;
      x.font = `900 ${NUM.size}px ${F.num}`;
      x.textAlign = "center";
      x.textBaseline = "middle";
      x.fillStyle = "rgba(94,68,232,0.28)";
      x.fillText("4", NUM.cx, NUM.cy);
      x.lineJoin = "round";
      x.shadowColor = C.purple;
      x.shadowBlur = 50;
      x.strokeStyle = "rgba(124,100,255,0.95)";
      x.lineWidth = 26;
      x.strokeText("4", NUM.cx, NUM.cy);
      x.shadowBlur = 18;
      x.shadowColor = C.lavender;
      x.strokeStyle = `rgba(235,230,255,${0.75 + 0.25 * cl(strobe)})`;
      x.lineWidth = 8;
      x.strokeText("4", NUM.cx, NUM.cy);
      x.restore();
    }
    // the beams: cones from each head to its spot, additive
    HEADS.forEach((hd, i) => {
      let sp = spots[i];
      if (burn > 0) {
        // after the burn-in the heads sweep, then converge on the centre for the cut
        const ph = t * 3.1 + i * Math.PI;
        sp = { x: NUM.cx + Math.sin(ph) * 330 * (1 - converge), y: NUM.cy + 120 + Math.cos(ph * 0.7) * 200 * (1 - converge) };
      }
      const on = cl(pr(t, 0.0, 0.08) * 1) * (draw < 1 || burn > 0 ? 1 : 1);
      const dx = sp.x - hd.x;
      const dy = sp.y - hd.y;
      const len = Math.hypot(dx, dy);
      const nx = -dy / len;
      const ny = dx / len;
      const spread = 70 + 30 * cl(strobe);
      const g = x.createLinearGradient(hd.x, hd.y, sp.x, sp.y);
      const a = (0.22 + 0.5 * cl(strobe)) * on;
      g.addColorStop(0, `rgba(235,230,255,${a * 1.6})`);
      g.addColorStop(0.5, `rgba(150,130,250,${a * 0.6})`);
      g.addColorStop(1, `rgba(94,68,232,${a * 0.35})`);
      x.fillStyle = g;
      x.beginPath();
      x.moveTo(hd.x + nx * 10, hd.y + ny * 10);
      x.lineTo(sp.x + nx * spread, sp.y + ny * spread);
      x.lineTo(sp.x - nx * spread, sp.y - ny * spread);
      x.lineTo(hd.x - nx * 10, hd.y - ny * 10);
      x.closePath();
      x.fill();
      // hot spot at the end
      const rg = x.createRadialGradient(sp.x, sp.y, 0, sp.x, sp.y, 150);
      rg.addColorStop(0, `rgba(255,255,255,${0.7 * on})`);
      rg.addColorStop(0.25, `rgba(215,207,255,${0.35 * on})`);
      rg.addColorStop(1, "rgba(94,68,232,0)");
      x.fillStyle = rg;
      x.fillRect(sp.x - 150, sp.y - 150, 300, 300);
      // the fixture lens
      const lg = x.createRadialGradient(hd.x, hd.y, 0, hd.x, hd.y, 60 + 80 * cl(strobe));
      lg.addColorStop(0, "rgba(255,255,255,0.95)");
      lg.addColorStop(0.3, "rgba(215,207,255,0.5)");
      lg.addColorStop(1, "rgba(94,68,232,0)");
      x.fillStyle = lg;
      x.fillRect(hd.x - 140, hd.y - 140, 280, 280);
    });
    x.globalCompositeOperation = "source-over";
    // fixture bodies (moving-head yokes) drawn over the lens glow
    HEADS.forEach((hd) => {
      x.fillStyle = "#1a1530";
      x.fillRect(hd.x - 46, hd.y - 92, 92, 26);
      x.fillRect(hd.x - 40, hd.y - 70, 12, 50);
      x.fillRect(hd.x + 28, hd.y - 70, 12, 50);
    });
    // white-out as the beams converge into the cut
    if (converge > 0.6) {
      x.fillStyle = `rgba(255,255,255,${(converge - 0.6) / 0.4})`;
      x.fillRect(0, 0, W, H);
    }
  }, [t, strokes]);
  return <canvas ref={ref} width={W} height={H} style={{ position: "absolute", inset: 0, width: W, height: H }} />;
};
