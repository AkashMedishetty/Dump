import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Lockup, LK, Petals } from "../Lockup";

/** Film 6 — Hyderabad, dreamed (MICE). R33's dreamed city as an ink-wash hand scroll: the Deccan's balancing granite
 *  boulders, the lake, gold light; one violet itinerary line threads every guest's journey through it; our real event
 *  photos appear as ink vignettes at each stop. Problem → one itinerary → ARRIVE · STAY · MEET · CELEBRATE → outcome →
 *  its own ending (the itinerary is sealed with the PurpleHat ink stamp). 37.5 s + 8 s at 30 fps. */
export const SCROLL_FPS = 30;
const MAIN = 37.5;
const END = 8;
export const SCROLL_FRAMES = Math.round((MAIN + END) * SCROLL_FPS);
const PAPER = "#efe8da";
const INK = "29,24,34";
const AV = '"Avenir Next", Avenir, sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const smooth = (x: number) => x * x * (3 - 2 * x);
const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const mulberry = (a: number) => () => {
  a |= 0;
  a = (a + 0x6d2b79f5) | 0;
  let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const noise1 = (seed: number) => {
  const r = mulberry(seed);
  const comps = Array.from({ length: 7 }, (_, i) => ({ f: (0.6 + r() * 0.8) * Math.pow(1.9, i), p: r() * 6.28, a: Math.pow(0.55, i) }));
  return (x: number) => comps.reduce((s, c) => s + Math.sin(x * c.f + c.p) * c.a, 0);
};

const STOPS = [
  { name: "ARRIVE", line: "Flights, transfers, a welcome at the door.", photo: "reel/photos/p10.jpg" },
  { name: "STAY", line: "Rooms, rooming lists, every guest accounted for.", photo: "reel/photos/p22.jpg" },
  { name: "MEET", line: "Halls, sessions, the stage, on time.", photo: "reel/photos/p09.jpg" },
  { name: "CELEBRATE", line: "The evening everyone remembers.", photo: "reel/photos/p20.jpg" },
];
// camera keys: [t, which stop is centred (fractional), extra drift]
const STOP_T = [8.5, 14.5, 20.5, 26.5];

type Pano = { far: HTMLCanvasElement; mid: HTMLCanvasElement; near: HTMLCanvasElement; stopX: number[]; lineY: (x: number) => number; width: number };

function mk(w: number, h: number) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  return c;
}

/** a soft ink wash ridge: many translucent passes, a dry-brush crest, mist fading below */
function ridge(g: CanvasRenderingContext2D, w: number, H: number, baseY: number, amp: number, tone: number, seed: number, freq: number) {
  const n = noise1(seed);
  const crest = (x: number) => baseY - amp * (0.55 + 0.45 * n(x * freq)) - amp * 0.25 * Math.max(0, n(x * freq * 0.37 + 3));
  for (let pass = 0; pass < 5; pass++) {
    g.save();
    g.filter = `blur(${2 + pass * 3}px)`;
    g.fillStyle = `rgba(${INK},${tone * (0.32 - pass * 0.04)})`;
    g.beginPath();
    g.moveTo(0, H);
    for (let x = 0; x <= w; x += 6) g.lineTo(x, crest(x) + pass * 4);
    g.lineTo(w, H);
    g.closePath();
    g.fill();
    g.restore();
  }
  // dry-brush crest line
  const r = mulberry(seed + 9);
  g.save();
  g.lineCap = "round";
  for (let k = 0; k < 3; k++) {
    g.strokeStyle = `rgba(${INK},${tone * (0.35 - k * 0.08)})`;
    g.lineWidth = (H / 1000) * (3.2 - k);
    g.beginPath();
    let pen = true;
    for (let x = 0; x <= w; x += 5) {
      if (r() < 0.015) pen = !pen;
      const y = crest(x) + (r() - 0.5) * 2 + k * 2;
      if (pen) g.lineTo(x, y);
      else g.moveTo(x, y);
    }
    g.stroke();
  }
  g.restore();
  // mist: paper colour rising from below the crest
  const grd = g.createLinearGradient(0, baseY - amp * 0.2, 0, baseY + amp * 0.9);
  grd.addColorStop(0, "rgba(239,232,218,0)");
  grd.addColorStop(1, "rgba(239,232,218,0.96)");
  g.fillStyle = grd;
  g.fillRect(0, baseY - amp * 0.2, w, amp * 1.1);
  g.fillStyle = "rgba(239,232,218,0.96)";
  g.fillRect(0, baseY + amp * 0.9, w, H);
}

/** a balanced stack of Deccan granite boulders */
function boulders(g: CanvasRenderingContext2D, cx: number, baseY: number, size: number, seed: number, tone: number) {
  const r = mulberry(seed);
  const stack: { x: number; y: number; rx: number; ry: number; rot: number }[] = [];
  // broad, low neighbours first (behind), then the main pile: a huge base, a leaning second, maybe a balanced cap
  for (let i = 0; i < 4; i++) {
    const rx = size * (0.7 + r() * 0.7);
    stack.push({ x: cx + (r() - 0.5) * size * 4.2, y: baseY - rx * 0.32, rx, ry: rx * (0.5 + r() * 0.15), rot: (r() - 0.5) * 0.3 });
  }
  const base = { x: cx, y: 0, rx: size * (1.35 + r() * 0.4), ry: 0, rot: (r() - 0.5) * 0.2 };
  base.ry = base.rx * (0.62 + r() * 0.12);
  base.y = baseY - base.ry * 0.85;
  stack.push(base);
  const lean = (r() - 0.5) * 2;
  const second = { x: cx + lean * base.rx * 0.35, y: 0, rx: base.rx * (0.62 + r() * 0.18), ry: 0, rot: lean * 0.35 };
  second.ry = second.rx * (0.7 + r() * 0.15);
  second.y = base.y - base.ry * 0.82 - second.ry * 0.78;
  stack.push(second);
  if (r() < 0.65) {
    const cap = { x: second.x - lean * second.rx * 0.2, y: 0, rx: second.rx * (0.45 + r() * 0.15), ry: 0, rot: (r() - 0.5) * 0.6 };
    cap.ry = cap.rx * 0.78;
    cap.y = second.y - second.ry * 0.86 - cap.ry * 0.82;
    stack.push(cap);
  }
  for (const b of stack) {
    const pts: [number, number][] = [];
    const n = 48;
    for (let k = 0; k < n; k++) {
      const a = (k / n) * Math.PI * 2;
      const j = 1 + (r() - 0.5) * 0.08 + Math.sin(a * 3 + seed) * 0.04;
      const px = Math.cos(a) * b.rx * j;
      const py = Math.sin(a) * b.ry * j;
      pts.push([b.x + px * Math.cos(b.rot) - py * Math.sin(b.rot), b.y + px * Math.sin(b.rot) + py * Math.cos(b.rot)]);
    }
    const path = () => {
      g.beginPath();
      pts.forEach(([px, py], i) => (i ? g.lineTo(px, py) : g.moveTo(px, py)));
      g.closePath();
    };
    // body wash: lighter on the lit (upper-right) side
    g.save();
    path();
    g.clip();
    const grd = g.createRadialGradient(b.x + b.rx * 0.35, b.y - b.ry * 0.45, b.rx * 0.1, b.x, b.y, b.rx * 1.25);
    grd.addColorStop(0, `rgba(${INK},${0.05 * tone})`);
    grd.addColorStop(1, `rgba(${INK},${0.42 * tone})`);
    g.fillStyle = PAPER;
    g.fill();
    g.fillStyle = grd;
    g.fillRect(b.x - b.rx * 1.5, b.y - b.ry * 1.5, b.rx * 3, b.ry * 3);
    // texture strokes (cun) on the shadow side
    g.strokeStyle = `rgba(${INK},${0.3 * tone})`;
    g.lineWidth = Math.max(1, size * 0.012);
    for (let k = 0; k < 26; k++) {
      const a = Math.PI * (0.55 + r() * 0.9);
      const rr = 0.4 + r() * 0.55;
      const px = b.x + Math.cos(a) * b.rx * rr;
      const py = b.y + Math.sin(a) * b.ry * rr;
      g.beginPath();
      g.moveTo(px, py);
      g.lineTo(px + (r() - 0.3) * size * 0.12, py + r() * size * 0.05);
      g.stroke();
    }
    g.restore();
    // outline: a brush that thickens on the shadow side
    g.save();
    g.lineCap = "round";
    for (let k = 0; k < pts.length; k++) {
      const [ax, ay] = pts[k];
      const [bx, by] = pts[(k + 1) % pts.length];
      const a = (k / pts.length) * Math.PI * 2;
      const shade = 0.5 + 0.5 * Math.sin(a + 0.6);
      if (r() < 0.08) continue;
      g.strokeStyle = `rgba(${INK},${(0.25 + 0.55 * shade) * tone})`;
      g.lineWidth = Math.max(1, size * (0.008 + 0.022 * shade));
      g.beginPath();
      g.moveTo(ax, ay);
      g.lineTo(bx, by);
      g.stroke();
    }
    g.restore();
  }
}

/** grass and reeds: quick vertical flicks */
function reeds(g: CanvasRenderingContext2D, x0: number, x1: number, y: number, H: number, seed: number) {
  const r = mulberry(seed);
  g.save();
  g.lineCap = "round";
  for (let x = x0; x < x1; x += 3 + r() * 9) {
    const h = (H / 1000) * (20 + r() * 70);
    g.strokeStyle = `rgba(${INK},${0.2 + r() * 0.45})`;
    g.lineWidth = (H / 1000) * (1 + r() * 1.6);
    g.beginPath();
    g.moveTo(x, y);
    g.quadraticCurveTo(x + (r() - 0.5) * h * 0.4, y - h * 0.6, x + (r() - 0.5) * h * 0.6, y - h);
    g.stroke();
  }
  g.restore();
}

/** a photo turned into an ink vignette: greyscale, contrast, ink-toned, rough feathered edge */
function vignette(g: CanvasRenderingContext2D, img: HTMLImageElement, cx: number, cy: number, w: number, h: number, seed: number) {
  const c = mk(Math.round(w), Math.round(h));
  const cg = c.getContext("2d")!;
  const s = Math.max(w / img.width, h / img.height);
  cg.filter = "grayscale(1) contrast(1.35) brightness(1.08)";
  cg.drawImage(img, (w - img.width * s) / 2, (h - img.height * s) / 2, img.width * s, img.height * s);
  cg.filter = "none";
  cg.globalCompositeOperation = "multiply";
  cg.fillStyle = "rgb(236,228,214)";
  cg.fillRect(0, 0, w, h);
  // rough feathered mask
  const m = mk(Math.round(w), Math.round(h));
  const mg = m.getContext("2d")!;
  const r = mulberry(seed);
  mg.filter = `blur(${Math.round(w * 0.025)}px)`;
  mg.fillStyle = "#000";
  mg.beginPath();
  const n = 60;
  for (let k = 0; k < n; k++) {
    const a = (k / n) * Math.PI * 2;
    const j = 0.86 + r() * 0.1 + Math.sin(a * 5 + seed) * 0.03;
    const px = w / 2 + Math.cos(a) * w * 0.47 * j;
    const py = h / 2 + Math.sin(a) * h * 0.45 * j;
    if (k) mg.lineTo(px, py);
    else mg.moveTo(px, py);
  }
  mg.closePath();
  mg.fill();
  cg.globalCompositeOperation = "destination-in";
  cg.drawImage(m, 0, 0);
  g.save();
  g.globalCompositeOperation = "multiply";
  g.drawImage(c, cx - w / 2, cy - h / 2);
  g.restore();
}

function usePano(W: number, H: number): Pano | null {
  const [pano, setPano] = useState<Pano | null>(null);
  const [handle] = useState(() => delayRender("ink scroll"));
  useEffect(() => {
    Promise.all(
      STOPS.map(
        (s) =>
          new Promise<HTMLImageElement>((res) => {
            const im = new Image();
            im.onload = () => res(im);
            im.src = staticFile(s.photo);
          }),
      ),
    ).then((imgs) => {
      const u = H / 1000;
      const nearW = Math.round(W + 6.2 * H);
      const midW = Math.round(W + 6.2 * H * 0.7);
      const farW = Math.round(W + 6.2 * H * 0.4);
      const stopX = [1.45, 2.8, 4.15, 5.5].map((k) => W / 2 + k * H);
      const lineY = (x: number) => H * 0.7 + Math.sin(x / H * 2.1) * H * 0.035;
      // far: sun + distant hills
      const far = mk(farW, H);
      const fg = far.getContext("2d")!;
      fg.fillStyle = "#e9b864";
      fg.globalAlpha = 0.55;
      fg.filter = `blur(${8 * u}px)`;
      fg.beginPath();
      fg.arc(W * 0.72, H * 0.24, H * 0.085, 0, Math.PI * 2);
      fg.fill();
      fg.filter = "none";
      fg.globalAlpha = 1;
      ridge(fg, farW, H, H * 0.5, H * 0.14, 0.45, 3, 0.0025 / u);
      ridge(fg, farW, H, H * 0.57, H * 0.1, 0.6, 7, 0.004 / u);
      // mid: boulder hills + the lake
      const mid = mk(midW, H);
      const mg = mid.getContext("2d")!;
      ridge(mg, midW, H, H * 0.66, H * 0.1, 0.7, 11, 0.005 / u);
      for (let k = 0; k < 8; k++) boulders(mg, W * 0.25 + k * H * 0.62 + mulberry(k)() * H * 0.2, H * 0.665, H * (0.035 + mulberry(k + 50)() * 0.03), 20 + k, 0.65);
      mg.fillStyle = "rgba(239,232,218,0.85)";
      mg.fillRect(0, H * 0.67, midW, H * 0.06);
      mg.strokeStyle = `rgba(${INK},0.12)`;
      mg.lineWidth = u * 1.4;
      const rr = mulberry(5);
      for (let k = 0; k < 160; k++) {
        const x = rr() * midW;
        const y = H * (0.675 + rr() * 0.05);
        mg.beginPath();
        mg.moveTo(x, y);
        mg.lineTo(x + u * (20 + rr() * 80), y);
        mg.stroke();
      }
      // near: foreground boulders, reeds, and the four stops' vignettes
      const near = mk(nearW, H);
      const ng = near.getContext("2d")!;
      stopX.forEach((sx, i) => vignette(ng, imgs[i], sx, H * 0.45, H * 0.62, H * 0.4, 30 + i));
      for (let k = 0; k < 7; k++) boulders(ng, W * 0.1 + k * H * 0.95 + H * 0.45 + mulberry(k + 9)() * H * 0.3, H * 1.04, H * (0.085 + mulberry(k + 70)() * 0.04), 40 + k, 1.0);
      reeds(ng, 0, nearW, H * 0.98, H, 77);
      setPano({ far, mid, near, stopX, lineY, width: nearW });
      continueRender(handle);
    });
  }, [W, H, handle]);
  return pano;
}

/** the camera: x of the near layer's left edge over time; it rests on each stop */
function camX(t: number, pano: Pano, W: number, H: number) {
  const keys: [number, number][] = [[0, 0], [6.5, H * 0.35]];
  pano.stopX.forEach((sx, i) => {
    keys.push([STOP_T[i], sx - W / 2 - H * 0.08]);
    keys.push([STOP_T[i] + 4, sx - W / 2 + H * 0.08]);
  });
  keys.push([MAIN, pano.width - W]);
  let i = 0;
  while (i < keys.length - 2 && t > keys[i + 1][0]) i++;
  const k = smooth(pr(t, keys[i][0], keys[i + 1][0]));
  return keys[i][1] + (keys[i + 1][1] - keys[i][1]) * k;
}

const ScrollMain: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const pano = usePano(W, H);
  const ref = useRef<HTMLCanvasElement>(null);
  const u = H / 1000;
  useLayoutEffect(() => {
    if (!pano) return;
    const g = ref.current!.getContext("2d")!;
    const cx = camX(t, pano, W, H);
    g.fillStyle = PAPER;
    g.fillRect(0, 0, W, H);
    g.drawImage(pano.far, -cx * 0.4, 0);
    g.drawImage(pano.mid, -cx * 0.7, 0);
    g.drawImage(pano.near, -cx, 0);
    // the itinerary: drawn up to where the journey has reached
    const head = cx + W * (t < 6 ? 0.1 + 0.25 * pr(t, 4.6, 6.5) : 0.5);
    const start = W * 0.08;
    if (t > 4.6) {
      g.save();
      g.strokeStyle = LK.violet;
      g.lineWidth = 5 * u;
      g.lineCap = "round";
      g.beginPath();
      for (let x = start; x <= head; x += 8) {
        const y = pano.lineY(x);
        if (x === start) g.moveTo(x - cx, y);
        else g.lineTo(x - cx, y);
      }
      g.stroke();
      g.fillStyle = LK.violet;
      g.beginPath();
      g.arc(head - cx, pano.lineY(head), 11 * u, 0, Math.PI * 2);
      g.fill();
      // stop stamps
      pano.stopX.forEach((sx) => {
        if (head < sx) return;
        g.beginPath();
        g.arc(sx - cx, pano.lineY(sx), 16 * u, 0, Math.PI * 2);
        g.fillStyle = PAPER;
        g.fill();
        g.lineWidth = 5 * u;
        g.stroke();
        g.beginPath();
        g.arc(sx - cx, pano.lineY(sx), 7 * u, 0, Math.PI * 2);
        g.fillStyle = LK.violet;
        g.fill();
      });
      g.restore();
    }
  }, [pano, t, W, H, u]);
  const portrait = H > W;
  const pad = portrait ? 60 : 72;
  const big = portrait ? 74 : 72;
  const L = (s: string, t0: number, t1: number, size: number, color = LK.ink, w = 700) => {
    const a = expoOut(pr(t, t0, t0 + 0.6)) * (1 - pr(t, t1, t1 + 0.4));
    if (a <= 0) return null;
    return <div style={{ fontFamily: AV, fontWeight: w, fontSize: size, letterSpacing: -size * 0.03, lineHeight: 1.05, color, opacity: a, transform: `translateY(${(1 - a) * 18}px)` }}>{s}</div>;
  };
  const si = STOP_T.findIndex((s, i) => t >= s - 0.3 && t < (STOP_T[i + 1] ?? 31) - 0.3);
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <canvas ref={ref} width={W} height={H} style={{ width: W, height: H }} />
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, mixBlendMode: "multiply", opacity: 0.28 }}>
        <filter id="xuan">
          <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves={3} seed={6} />
          <feColorMatrix type="matrix" values="0 0 0 0 0.55  0 0 0 0 0.5  0 0 0 0 0.42  0 0 0 0.5 0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#xuan)" />
      </svg>
      <AbsoluteFill style={{ padding: pad }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: MONO, fontSize: 17, letterSpacing: 3, color: LK.ink }}>
          <span>PURPLEHAT — MICE · HYDERABAD</span>
          <span>{si >= 0 ? `${String(si + 1).padStart(2, "0")} / 04` : ""}</span>
        </div>
        <div style={{ position: "absolute", left: pad, top: portrait ? 190 : 120 }}>
          {L("Three hundred guests.", 0.5, 4.4, big)}
          {L("Flights, hotels, halls, dinners —", 1.3, 4.4, big * 0.62, LK.ink, 500)}
          {L("in twelve different hands.", 1.9, 4.4, big * 0.62, LK.ink, 500)}
          {L("One itinerary.", 4.8, 8.0, big, LK.violet)}
          {si >= 0 && L(STOPS[si].name, STOP_T[si] - 0.1, (STOP_T[si + 1] ?? 31) - 0.6, big * 1.15)}
          {si >= 0 && L(STOPS[si].line, STOP_T[si] + 0.3, (STOP_T[si + 1] ?? 31) - 0.6, big * 0.42, LK.ink, 500)}
          {L("Every guest,", 31.4, 37.3, big)}
          {L("one journey.", 31.8, 37.3, big, LK.violet)}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** film 6's own ending: the itinerary is sealed — a violet ink stamp of the mark presses onto the paper */
const Seal: React.FC<{ t: number; size: number }> = ({ t, size }) => {
  const press = smooth(pr(t, 0.3, 0.75));
  const lift = pr(t, 0.75, 1.0);
  const s = 1.25 - 0.25 * press;
  const bleed = (1 - smooth(pr(t, 0.75, 2.2))) * 0.6;
  if (t < 0.3) return null;
  return (
    <div style={{ position: "relative", width: size, height: size, transform: `scale(${s}) rotate(-3deg)`, opacity: Math.min(1, press * 1.6) }}>
      <div style={{ position: "absolute", inset: -size * 0.04, borderRadius: size * 0.12, background: LK.violet, filter: `blur(${size * 0.05}px)`, opacity: bleed * (1 - lift * 0.3) }} />
      <div style={{ position: "absolute", inset: 0, borderRadius: size * 0.1, background: LK.violet, display: "flex", alignItems: "center", justifyContent: "center", overflow: "hidden" }}>
        <Petals size={size * 0.86} color={PAPER} accent={LK.lilac} />
        <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, mixBlendMode: "screen", opacity: 0.35 }}>
          <filter id="stampgrain">
            <feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves={2} seed={3} />
            <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.6 -0.75" />
          </filter>
          <rect width="100%" height="100%" filter="url(#stampgrain)" />
        </svg>
      </div>
    </div>
  );
};

const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const fs = H > W ? W * 0.105 : W * 0.06;
  return (
    <AbsoluteFill style={{ background: PAPER, opacity: smooth(pr(t, 0, 0.3)) }}>
      <Lockup p={pr(t, 1.0, 4.4)} W={W} H={H} tagline="MICE" mark={<Seal t={t} size={fs * 1.8} />} />
    </AbsoluteFill>
  );
};

export const Scroll: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <Sequence durationInFrames={Math.round(MAIN * fps)}>
        <ScrollMain />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/scroll_score.wav")} />}
    </AbsoluteFill>
  );
};
