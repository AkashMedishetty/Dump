import { F } from "./fonts";
import { H, W, rng } from "./theme";

/** The numerals are set huge, centred on the frame's "stage". */
export const NUM = { cx: 540, cy: 890, size: 1180 };

type Mask = { data: Uint8ClampedArray; w: number; h: number };
const cache = new Map<string, Mask>();

/** Alpha mask of one numeral in Unbounded 900, drawn at NUM (full-frame coordinates). */
export function glyphMask(ch: string, size = NUM.size, weight = 900): Mask {
  const key = `${ch}|${size}|${weight}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  const x = c.getContext("2d", { willReadFrequently: true })!;
  x.fillStyle = "#fff";
  x.textAlign = "center";
  x.textBaseline = "middle";
  x.font = `${weight} ${size}px ${F.num}`;
  x.fillText(ch, NUM.cx, NUM.cy);
  const m = { data: x.getImageData(0, 0, W, H).data, w: W, h: H };
  cache.set(key, m);
  return m;
}

export const inside = (m: Mask, x: number, y: number) => {
  const xi = Math.round(x);
  const yi = Math.round(y);
  if (xi < 0 || yi < 0 || xi >= m.w || yi >= m.h) return false;
  return m.data[(yi * m.w + xi) * 4 + 3] > 128;
};

/** Grid points inside the numeral (optionally with jitter and a minimum inset so objects don't spill). */
export function glyphPoints(ch: string, step: number, opts: { jitter?: number; seed?: number; inset?: number; offset?: [number, number] } = {}) {
  const m = glyphMask(ch);
  const r = rng(opts.seed ?? 7);
  const inset = opts.inset ?? 0;
  const [ox, oy] = opts.offset ?? [0, 0];
  const out: { x: number; y: number; row: number; col: number }[] = [];
  for (let y = step / 2 + oy, row = 0; y < H; y += step, row++) {
    for (let x = step / 2 + ox, col = 0; x < W; x += step, col++) {
      const ok =
        inside(m, x, y) &&
        (inset <= 0 || (inside(m, x - inset, y) && inside(m, x + inset, y) && inside(m, x, y - inset) && inside(m, x, y + inset)));
      if (!ok) continue;
      const j = opts.jitter ?? 0;
      out.push({ x: x + (r() - 0.5) * j, y: y + (r() - 0.5) * j, row, col });
    }
  }
  return out;
}

/** Tight bounds of the numeral's ink. */
export function glyphBounds(ch: string) {
  const m = glyphMask(ch);
  let x0 = W;
  let y0 = H;
  let x1 = 0;
  let y1 = 0;
  for (let y = 0; y < H; y += 4)
    for (let x = 0; x < W; x += 4)
      if (m.data[(y * W + x) * 4 + 3] > 128) {
        if (x < x0) x0 = x;
        if (y < y0) y0 = y;
        if (x > x1) x1 = x;
        if (y > y1) y1 = y;
      }
  return { x0, y0, x1, y1 };
}
