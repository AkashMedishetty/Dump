import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { AbsoluteFill, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Lockup, LK } from "../Lockup";

/** Film 5 — The day, repainted (Corporate events). R29/R8 painterly: our real event photos repainted by ~30k
 *  brushstrokes each, strokes following the photo's edges, laid coarse → fine. Problem → solution → four moments →
 *  a gallery wall → its own ending (the lockup itself is painted). 45.5 s at 30 fps. */
export const PAINT_FPS = 30;
const MAIN = 37.5;
const END = 8;
export const PAINT_FRAMES = Math.round((MAIN + END) * PAINT_FPS);
const AV = '"Avenir Next", Avenir, sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';
const CANVAS = "#ece5d8";

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const smooth = (x: number) => x * x * (3 - 2 * x);

type Stroke = { x: number; y: number; a: number; len: number; w: number; r: number; g: number; b: number; o: number; bend: number };
const mulberry = (a: number) => () => {
  a |= 0;
  a = (a + 0x6d2b79f5) | 0;
  let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

/** strokes for an image drawn (cover-fit) into W×H: three passes, angles along edges (perpendicular to the gradient) */
function strokesFor(img: CanvasImageSource & { width: number; height: number }, W: number, H: number, seed: number, grey = false): Stroke[] {
  const aw = 360;
  const ah = Math.round((aw * H) / W);
  const c = document.createElement("canvas");
  c.width = aw;
  c.height = ah;
  const g = c.getContext("2d")!;
  const r = Math.max(aw / img.width, ah / img.height);
  g.drawImage(img, (aw - img.width * r) / 2, (ah - img.height * r) / 2, img.width * r, img.height * r);
  const d = g.getImageData(0, 0, aw, ah).data;
  const L = new Float32Array(aw * ah);
  for (let i = 0; i < aw * ah; i++) L[i] = 0.3 * d[i * 4] + 0.59 * d[i * 4 + 1] + 0.11 * d[i * 4 + 2];
  // smooth the luminance so the flow field (stroke directions) is coherent, not noisy
  const tmp = new Float32Array(aw * ah);
  for (let pass = 0; pass < 3; pass++) {
    for (let y = 0; y < ah; y++) for (let x = 0; x < aw; x++) {
      let acc = 0;
      let n = 0;
      for (let k = -2; k <= 2; k++) {
        const xx = Math.min(aw - 1, Math.max(0, x + k));
        acc += L[y * aw + xx];
        n++;
      }
      tmp[y * aw + x] = acc / n;
    }
    for (let y = 0; y < ah; y++) for (let x = 0; x < aw; x++) {
      let acc = 0;
      let n = 0;
      for (let k = -2; k <= 2; k++) {
        const yy = Math.min(ah - 1, Math.max(0, y + k));
        acc += tmp[yy * aw + x];
        n++;
      }
      L[y * aw + x] = acc / n;
    }
  }
  const rnd = mulberry(seed);
  const out: Stroke[] = [];
  const sx = W / aw;
  const passes = [
    { step: 24, len: 120, w: 34, p: 1.0, o: 0.9 },
    { step: 12, len: 60, w: 16, p: 0.75, o: 0.88 },
    { step: 7, len: 26, w: 6, p: 0.0, o: 0.92 },
  ];
  passes.forEach((ps, pi) => {
    for (let y = 1; y < ah - 1; y += ps.step / sx) {
      for (let x = 1; x < aw - 1; x += ps.step / sx) {
        const xi = Math.min(aw - 2, Math.max(1, Math.round(x + (rnd() - 0.5) * 2)));
        const yi = Math.min(ah - 2, Math.max(1, Math.round(y + (rnd() - 0.5) * 2)));
        const gx = L[yi * aw + xi + 1] - L[yi * aw + xi - 1];
        const gy = L[(yi + 1) * aw + xi] - L[(yi - 1) * aw + xi];
        const mag = Math.hypot(gx, gy);
        if (pi === 2 && mag < 7) continue; // detail strokes only on edges
        if (pi === 1 && mag < 2.5 && rnd() > ps.p) continue;
        const k = (yi * aw + xi) * 4;
        let R = d[k], G = d[k + 1], B = d[k + 2];
        if (grey) {
          const m = 0.3 * R + 0.59 * G + 0.11 * B;
          R = G = B = m * 0.9 + 18;
        }
        const j = (rnd() - 0.5) * 14;
        out.push({ x: xi * sx, y: yi * sx, a: Math.atan2(gy, gx) + Math.PI / 2 + (rnd() - 0.5) * 0.35, len: ps.len * (0.7 + rnd() * 0.6) * (mag > 30 ? 0.6 : 1), w: ps.w * (0.75 + rnd() * 0.5), r: R + j, g: G + j, b: B + j, o: ps.o, bend: (rnd() - 0.5) * 0.6 });
      }
    }
  });
  return out;
}

/** each stroke is four bristles: offset across the stroke, slightly different tone and length, so it reads as paint */
function paint(ctx: CanvasRenderingContext2D, strokes: Stroke[], upto: number) {
  const n = Math.floor(strokes.length * cl(upto));
  ctx.lineCap = "round";
  const BR = [-0.36, -0.12, 0.12, 0.36];
  const TONE = [-10, 6, -3, 12];
  for (let i = 0; i < n; i++) {
    const s = strokes[i];
    const ca = Math.cos(s.a);
    const sa = Math.sin(s.a);
    for (let k = 0; k < 4; k++) {
      const off = BR[k] * s.w;
      const ox = -sa * off;
      const oy = ca * off;
      const ln = s.len * (0.5 - Math.abs(BR[k]) * 0.35);
      const dx = ca * ln;
      const dy = sa * ln;
      const tn = TONE[k];
      ctx.strokeStyle = `rgba(${(s.r + tn) | 0},${(s.g + tn) | 0},${(s.b + tn) | 0},${s.o})`;
      ctx.lineWidth = s.w * 0.34;
      ctx.beginPath();
      ctx.moveTo(s.x + ox - dx, s.y + oy - dy);
      ctx.quadraticCurveTo(s.x + ox - dy * s.bend, s.y + oy + dx * s.bend, s.x + ox + dx, s.y + oy + dy);
      ctx.stroke();
    }
  }
}

const SHOTS = [
  { src: "reel/photos/p22.jpg", grey: true },
  { src: "reel/photos/p22.jpg" },
  { src: "reel/photos/p09.jpg" },
  { src: "reel/photos/p05.jpg" },
  { src: "reel/photos/p20.jpg" },
  { src: "reel/photos/p11.jpg" },
];
// [start, end] of each painting in seconds; strokes are laid over the first 70 % of each
const TIMES: [number, number][] = [[0, 4.5], [4.5, 8.5], [8.5, 14], [14, 19.5], [19.5, 25], [25, 30.5]];
const CAPTIONS = [
  ["", ""],
  ["", ""],
  ["01", "LAUNCHES — the room turns to the stage."],
  ["02", "RECOGNITION — the people behind it, seen."],
  ["03", "TOGETHER — one team, one frame."],
  ["04", "ENERGY — the moment the day comes alive."],
];

function useStrokes(W: number, H: number) {
  const [sets, setSets] = useState<Stroke[][] | null>(null);
  const [h] = useState(() => delayRender("paint strokes"));
  useEffect(() => {
    Promise.all(
      SHOTS.map(
        (s) =>
          new Promise<HTMLImageElement>((res) => {
            const im = new Image();
            im.onload = () => res(im);
            im.src = staticFile(s.src);
          }),
      ),
    ).then((ims) => {
      setSets(ims.map((im, i) => strokesFor(im, W, H, 11 + i, SHOTS[i].grey)));
      continueRender(h);
    });
  }, [W, H, h]);
  return sets;
}

const Painting: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const sets = useStrokes(W, H);
  const ref = useRef<HTMLCanvasElement>(null);
  useLayoutEffect(() => {
    if (!sets) return;
    const ctx = ref.current!.getContext("2d")!;
    ctx.fillStyle = CANVAS;
    ctx.fillRect(0, 0, W, H);
    const i = Math.max(0, TIMES.findIndex(([a, b]) => t >= a && t < b));
    if (t >= 30.5) {
      // the gallery wall: four paintings, framed
      const cols = 2;
      const pad = W * 0.08;
      const fw = (W - pad * 3) / cols;
      const fh = H > W ? fw * 1.25 : fw * 0.62;
      const top = H > W ? H * 0.18 : H * 0.1;
      const z = 1 + 0.03 * (1 - pr(t, 30.5, 37.5));
      [2, 3, 4, 5].forEach((k, j) => {
        const x = pad + (j % 2) * (fw + pad);
        const y = top + Math.floor(j / 2) * (fh + pad * 0.6);
        const a = expoOut(pr(t, 30.6 + j * 0.15, 31.4 + j * 0.15));
        ctx.save();
        ctx.globalAlpha = a;
        ctx.fillStyle = "#1b1622";
        ctx.fillRect(x - 10, y - 10, fw + 20, fh + 20);
        ctx.beginPath();
        ctx.rect(x, y, fw, fh);
        ctx.clip();
        ctx.translate(x, y);
        ctx.scale((fw / W) * z, (fw / W) * z);
        ctx.translate(0, (fh / (fw / W) - H) / 2);
        paint(ctx, sets[k], 1);
        ctx.restore();
      });
      return;
    }
    // the previous painting stays underneath; the new one is laid over it stroke by stroke
    if (i > 0) paint(ctx, sets[i - 1], 1);
    const [a, b] = TIMES[i];
    paint(ctx, sets[i], smooth(pr(t, a, a + (b - a) * 0.7)));
  }, [sets, t, W, H]);
  const portrait = H > W;
  const pad = portrait ? 60 : 72;
  const i = Math.max(0, TIMES.findIndex(([a, b]) => t >= a && t < b));
  const L = (s: string, t0: number, t1: number, size: number, color = "#fff", w = 700) => {
    const al = expoOut(pr(t, t0, t0 + 0.6)) * (1 - pr(t, t1, t1 + 0.4));
    if (al <= 0) return null;
    return <div style={{ fontFamily: AV, fontWeight: w, fontSize: size, letterSpacing: -size * 0.03, lineHeight: 1.0, color, opacity: al, transform: `translateY(${(1 - al) * 24}px)`, textShadow: "0 2px 18px rgba(0,0,0,0.35)" }}>{s}</div>;
  };
  const big = portrait ? 92 : 96;
  return (
    <AbsoluteFill style={{ background: CANVAS }}>
      <canvas ref={ref} width={W} height={H} style={{ width: W, height: H }} />
      {/* canvas weave */}
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0, mixBlendMode: "multiply", opacity: 0.22 }}>
        <filter id="weave">
          <feTurbulence type="fractalNoise" baseFrequency="1.4 0.9" numOctaves={2} seed={9} />
          <feColorMatrix type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.46  0 0 0 0 0.4  0 0 0 0.6 0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#weave)" />
      </svg>
      <AbsoluteFill style={{ padding: pad }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: MONO, fontSize: 17, letterSpacing: 3, color: t >= 30.5 ? LK.ink : "#fff", textShadow: t >= 30.5 ? "none" : "0 1px 8px rgba(0,0,0,0.4)" }}>
          <span>PURPLEHAT — CORPORATE EVENTS</span>
          <span>{t < 8.5 ? "" : t < 30.5 ? `MOMENT ${CAPTIONS[i][0]} / 04` : "THE WALL"}</span>
        </div>
        <div style={{ position: "absolute", left: pad, bottom: portrait ? 200 : 110, maxWidth: W - pad * 2 }}>
          {L("Annual days that feel", 0.5, 4.2, big)}
          {L("like every other year.", 1.0, 4.2, big, "#d9d4cc")}
          {L("We make the day", 5.0, 8.2, big)}
          {L("worth remembering.", 5.4, 8.2, big, LK.lilac)}
          {i >= 2 && t < 30.5 && L(CAPTIONS[i][1].split(" — ")[0], TIMES[i][0] + 0.3, TIMES[i][1] - 0.5, big * 0.9)}
          {i >= 2 && t < 30.5 && <div style={{ fontFamily: MONO, fontSize: portrait ? 22 : 20, color: "#fff", marginTop: 12, opacity: expoOut(pr(t, TIMES[i][0] + 0.8, TIMES[i][0] + 1.3)) * (1 - pr(t, TIMES[i][1] - 0.5, TIMES[i][1] - 0.1)), textShadow: "0 1px 8px rgba(0,0,0,0.5)" }}>{CAPTIONS[i][1].split(" — ")[1]}</div>}
          {L("The day ends.", 32.0, 37.3, big, LK.ink)}
          {L("The picture stays.", 32.4, 37.3, big, LK.violet)}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** film 5's own ending: the lockup itself is painted, stroke by stroke, then resolves crisp */
const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const ref = useRef<HTMLCanvasElement>(null);
  const [strokes, setStrokes] = useState<Stroke[] | null>(null);
  const [h] = useState(() => delayRender("lockup strokes"));
  useEffect(() => {
    // render the lockup to an image (petals + wordmark), then turn it into strokes
    const c = document.createElement("canvas");
    c.width = W;
    c.height = H;
    const g = c.getContext("2d")!;
    g.fillStyle = CANVAS;
    g.fillRect(0, 0, W, H);
    const fs = H > W ? W * 0.105 : W * 0.06;
    const cy = H / 2 - fs * 1.275; // the Lockup column: mark centre
    g.save();
    g.translate(W / 2, cy);
    g.rotate(Math.PI / 4);
    const a = fs * 2.2 * 0.36;
    const gap = fs * 2.2 * 0.04;
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([sx, sy], i) => {
      const x0 = sx < 0 ? -a - gap / 2 : gap / 2;
      const y0 = sy < 0 ? -a - gap / 2 : gap / 2;
      const outer = [x0 + (sx > 0 ? a : 0), y0 + (sy > 0 ? a : 0)];
      const inner = [x0 + (sx > 0 ? 0 : a), y0 + (sy > 0 ? 0 : a)];
      g.fillStyle = i === 1 ? LK.lilac : LK.violet;
      g.save();
      g.beginPath();
      g.rect(x0, y0, a, a);
      g.clip();
      g.beginPath();
      g.arc(outer[0], outer[1], a, 0, Math.PI * 2);
      g.clip();
      g.beginPath();
      g.arc(inner[0], inner[1], a, 0, Math.PI * 2);
      g.fill();
      g.restore();
    });
    g.restore();
    g.font = `700 ${fs}px ${AV}`;
    const w1 = g.measureText("PurpleHat").width;
    g.font = `400 ${fs}px ${AV}`;
    const w2 = g.measureText("Events").width;
    const total = w1 + fs * 0.25 + w2 + fs * 0.22;
    const x0 = W / 2 - total / 2;
    const base = H / 2 + fs * 1.2;
    g.textAlign = "left";
    g.font = `700 ${fs}px ${AV}`;
    g.fillStyle = LK.ink;
    g.fillText("PurpleHat", x0, base);
    g.font = `400 ${fs}px ${AV}`;
    g.fillStyle = LK.violet;
    g.fillText("Events", x0 + w1 + fs * 0.25, base);
    g.beginPath();
    g.arc(x0 + w1 + fs * 0.25 + w2 + fs * 0.135, base - fs * 0.085, fs * 0.085, 0, Math.PI * 2);
    g.fill();
    const img = new Image();
    img.onload = () => {
      setStrokes(strokesFor(img, W, H, 99));
      continueRender(h);
    };
    img.src = c.toDataURL();
  }, [W, H, h]);
  useLayoutEffect(() => {
    if (!strokes) return;
    const ctx = ref.current!.getContext("2d")!;
    ctx.fillStyle = CANVAS;
    ctx.fillRect(0, 0, W, H);
    paint(ctx, strokes, smooth(pr(t, 0.2, 3.6)));
  }, [strokes, t, W, H]);
  const crisp = smooth(pr(t, 4.0, 5.2));
  return (
    <AbsoluteFill style={{ background: CANVAS }}>
      <canvas ref={ref} width={W} height={H} style={{ width: W, height: H, opacity: 1 - crisp }} />
      <div style={{ opacity: crisp }}>
        <Lockup p={1} W={W} H={H} tagline="CORPORATE EVENTS" />
      </div>
    </AbsoluteFill>
  );
};

export const Paint: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: CANVAS }}>
      <Sequence durationInFrames={Math.round(MAIN * fps)}>
        <Painting />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/paint_score.wav")} />}
    </AbsoluteFill>
  );
};
