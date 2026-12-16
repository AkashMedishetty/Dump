/** Live layer: a few birds crossing the sky, brushed fresh each frame (wings flex on a slow beat). */
const FLOCK: Record<"9x16" | "16x9", { x: number; y: number; s: number; ph: number }[]> = {
  "9x16": [
    { x: 860, y: 340, s: 15, ph: 0 },
    { x: 925, y: 372, s: 12, ph: 1.7 },
    { x: 990, y: 352, s: 10, ph: 3.1 },
  ],
  "16x9": [
    { x: 4560, y: 190, s: 15, ph: 0 },
    { x: 4625, y: 222, s: 12, ph: 1.7 },
    { x: 4690, y: 202, s: 10, ph: 3.1 },
  ],
};

export function birds(g: CanvasRenderingContext2D, f: number, cx: number, cy: number, fmt: "9x16" | "16x9") {
  g.save();
  g.globalCompositeOperation = "multiply";
  g.lineCap = "round";
  g.lineJoin = "round";
  for (const b of FLOCK[fmt]) {
    const x = b.x - f * 1.1 - cx, y = b.y - f * 0.25 + Math.sin(f * 0.05 + b.ph) * 3 - cy;
    if (x < -40 || y < -40 || x > g.canvas.width + 40 || y > g.canvas.height + 40) continue;
    const flap = Math.sin(f * 0.21 + b.ph);
    const s = b.s;
    for (const side of [-1, 1]) {
      // each wing a short tapered stroke: thick at the body, thin at the tip
      for (let k = 0; k < 3; k++) {
        g.strokeStyle = `rgba(38,16,86,${0.55 - k * 0.12})`;
        g.lineWidth = 3.2 - k * 0.9;
        g.beginPath();
        g.moveTo(x, y + 1.5);
        const tip = 1 - k * 0.18;
        g.quadraticCurveTo(x + side * s * 0.45, y - 5 - flap * 4, x + side * s * tip, y - 1 + flap * 6 * tip);
        g.stroke();
      }
    }
  }
  g.restore();
}
