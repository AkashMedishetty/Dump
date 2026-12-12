import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  Sequence,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { loadFont as loadDisplay } from "@remotion/google-fonts/BricolageGrotesque";
import { loadFont as loadMono } from "@remotion/google-fonts/SpaceMono";

/**
 * Audios 7, "One day, one rig", 45 s master (1350 frames at 30 fps, 120 BPM, 1 bar = 2 s).
 *
 * The whole picture is a pure function of time `t`. That is what makes the motion blur real: `Shutter` renders the
 * picture N times across a 180-degree shutter that opens AT the frame time and closes half a frame later, so a sample
 * never crosses a cut, and averages them with plus-lighter at 1/N opacity inside an isolated group (an exact mean of
 * the N images). N adapts to motion: wherever something moves faster than about a pixel a frame N = 5, elsewhere one
 * sample at the shutter centre, because a 180-degree blur of a slower move is under half a pixel.
 *
 * Asset paths are relative to public/audios7/day. ALWAYS render with --public-dir=public/audios7/day (keeps the
 * bundle at ~20 MB instead of the 1.4 GB shared public/).
 */
const DISP = loadDisplay("normal", { weights: ["600", "800"], subsets: ["latin"] }).fontFamily;
const MONO = loadMono("normal", { weights: ["400", "700"], subsets: ["latin"] }).fontFamily;

export const FPS = 30;
export const A7_45_FRAMES = 1350;
const GREEN = "#87BE45";
const PAPER = "#eef1e7";
const G = [135, 190, 69];

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const sm = (x: number) => x * x * (3 - 2 * x);
const outExpo = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const outCubic = (x: number) => 1 - Math.pow(1 - x, 3);
const inCubic = (x: number) => x * x * x;
const inOut = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const hash = (i: number) => {
  let h = Math.imul(i ^ 0x9e3779b9, 2654435761) >>> 0;
  h ^= h >>> 15;
  h = Math.imul(h, 2246822519) >>> 0;
  h ^= h >>> 13;
  return (h >>> 0) / 4294967296;
};

/* ------------------------------------------------------------------ timeline */

type Plate = { src: string; vt0: number; inS: number; t1: number; exp: number; fx: number; dir: number };
// vt0 = timeline start, inS = clip time at vt0 (chosen from measured luma: no blown head frames), t1 = last visible
const P: Record<string, Plate> = {
  workshop: { src: "workshop-1920.mp4", vt0: 6.0, inS: 3.5, t1: 10.4, exp: 0.88, fx: 0.52, dir: 1 },
  trucks: { src: "trucks-1920.mp4", vt0: 9.6, inS: 0.6, t1: 15.6, exp: 0.94, fx: 0.48, dir: -1 },
  rigging: { src: "rigging-1920.mp4", vt0: 16.4, inS: 0.6, t1: 22.4, exp: 1.0, fx: 0.5, dir: 1 },
  stage: { src: "stage-1920.mp4", vt0: 21.6, inS: 1.4, t1: 28.0, exp: 1.0, fx: 0.5, dir: -1 },
  house: { src: "house-1920.mp4", vt0: 29.6, inS: 0.5, t1: 35.0, exp: 1.06, fx: 0.5, dir: 1 },
};
// four craft stills on the beats 4.0-6.0, then the day in eight cuts 35.0-37.0 (frame-exact: 8,7,8,7,... frames)
const OPEN_STILLS = [
  { src: "stills/welding.webp", t0: 3.6, t1: 4.5 },
  { src: "stills/workshop-saw.webp", t0: 4.5, t1: 5.0 },
  { src: "stills/cabinet-assembly.webp", t0: 5.0, t1: 5.5 },
  { src: "stills/hands-planing.webp", t0: 5.5, t1: 6.0 },
];
const MONTAGE_F = [1050, 1058, 1065, 1073, 1080, 1088, 1095, 1103, 1110];
const MONTAGE = [
  "stills/welding.webp",
  "stills/workshop-saw.webp",
  "stills/truck-loading.webp",
  "stills/carrying-panel.webp",
  "stills/rigging-truss.webp",
  "stills/moving-lights.webp",
  "stills/stage-lit.webp",
  "stills/house-wide.webp",
].map((src, i) => ({ src, t0: MONTAGE_F[i] / FPS, t1: MONTAGE_F[i + 1] / FPS }));

type HeadDef = { text: string; t0: number; t1: number; acc: number[]; sub?: string };
const HEADS: HeadDef[] = [
  { text: "Built in our own workshop.", t0: 4.4, t1: 9.4, acc: [4], sub: "WOODWORK · FABRICATION · PRINTING · 2,500 SQ YD" },
  { text: "On our own trucks.", t0: 10.6, t1: 15.0, acc: [2], sub: "OWN TRANSPORT · 80+ PRODUCTION CREW" },
  { text: "A thousand fixtures, owned.", t0: 17.0, t1: 21.4, acc: [3], sub: "MOVING HEADS · BEAMS · WASHES · PIXEL BATTENS" },
  { text: "Heard at the back row.", t0: 22.6, t1: 25.0, acc: [3, 4], sub: "LINE ARRAYS · CARDIOID SUBS · FOH + MONITORS" },
  { text: "Screens that hold the room.", t0: 25.2, t1: 27.6, acc: [4], sub: "LED WALLS · 3,000–10,000 LUMEN PROJECTION" },
  { text: "Why settle for less?", t0: 30.5, t1: 34.6, acc: [3], sub: "3000+ EVENTS · SINCE 2011" },
];
const CUES = [
  { text: "06:00 · PLOT NO 7, MOULA ALI", t0: 0.7, t1: 3.5 },
  { text: "WORKSHOP · MOULA ALI", t0: 4.2, t1: 9.6 },
  { text: "LOAD-IN", t0: 10.4, t1: 15.2 },
  { text: "RIG · FOCUS", t0: 16.6, t1: 21.6 },
  { text: "LINE CHECK", t0: 21.9, t1: 25.0 },
  { text: "STANDBY", t0: 25.2, t1: 27.8 },
  { text: "SHOWTIME · FULL HOUSE", t0: 30.2, t1: 34.8 },
];
const STING = 37.0; // dissolve starts; the wordmark fills on the beat at 38.0 (frame 1140)

const MOVING: [number, number][] = [
  [1.6, 2.7], [3.25, 3.75],
  ...HEADS.flatMap((h) => [[h.t0, h.t0 + 1.05], [h.t1 - 0.5, h.t1 + 0.05]] as [number, number][]),
  ...[4.0, 10.0, 16.0, 22.0, 30.0].map((c) => [c - 0.45, c + 0.45] as [number, number]),
  ...Object.values(P).map((p) => [p.vt0, p.vt0 + 0.8] as [number, number]),
  [4.5, 4.9], [5.0, 5.4], [5.5, 5.9], [28.2, 28.9], [29.3, 29.7], [35.0, 37.0],
  [37.0, 37.9], [38.0, 38.75], [39.0, 40.2],
];
const samplesAt = (t: number) => (MOVING.some(([a, b]) => t >= a && t < b) ? 5 : 1);

/* ------------------------------------------------------------------ look */

const curve = (x: number) => {
  const s = x < 0.5 ? 0.5 * Math.pow(2 * x, 1.12) : 1 - 0.5 * Math.pow(2 - 2 * x, 1.55);
  return 0.03 + 0.92 * s; // lifted blacks (0.03), rolled-off highlights (0.95)
};
const table = (bias: number) =>
  Array.from({ length: 33 }, (_, i) => cl(curve(i / 32) + bias * Math.sin((Math.PI * i) / 32)).toFixed(4)).join(" ");
const GradeDefs: React.FC = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <defs>
      <filter id="a7grade" colorInterpolationFilters="sRGB">
        <feComponentTransfer>
          <feFuncR type="table" tableValues={table(-0.006)} />
          <feFuncG type="table" tableValues={table(0.022)} />
          <feFuncB type="table" tableValues={table(-0.004)} />
        </feComponentTransfer>
      </filter>
    </defs>
  </svg>
);

const Shutter: React.FC<{ t: number; n: number; render: (ts: number) => React.ReactNode }> = ({ t, n, render }) => {
  if (n <= 1) return <AbsoluteFill>{render(t + 0.25 / FPS)}</AbsoluteFill>;
  return (
    <AbsoluteFill style={{ isolation: "isolate" }}>
      {Array.from({ length: n }, (_, k) => (
        <AbsoluteFill key={k} style={{ mixBlendMode: "plus-lighter", opacity: 1 / n }}>
          {render(t + ((k + 0.5) / n) * (0.5 / FPS))}
        </AbsoluteFill>
      ))}
    </AbsoluteFill>
  );
};

type Cam = { s: number; tx: number; fx: number };
const plateCam = (p: Plate, t: number): Cam => {
  const local = t - p.vt0;
  const k = cl(local / (p.t1 - p.vt0));
  return { s: 1 + 0.06 * (1 - outCubic(cl(local / 0.8))) + 0.035 * k, tx: p.dir * 0.012 * k, fx: p.fx };
};
const stillCam = (t0: number, t: number, punch = 0.08): Cam => {
  const local = t - t0;
  return { s: 1 + punch * (1 - outCubic(cl(local / 0.5))) + 0.02 * local, tx: 0, fx: 0.5 };
};
const camCss = (c: Cam, W: number): React.CSSProperties => ({
  transform: `translateX(${c.tx * W}px) scale(${c.s})`,
  transformOrigin: `${c.fx * 100}% 50%`,
});

const PlateView: React.FC<{ p: Plate; ts: number; dark?: number }> = ({ p, ts, dark = 0 }) => {
  const { width: W } = useVideoConfig();
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <AbsoluteFill style={{ ...camCss(plateCam(p, ts), W), filter: `brightness(${p.exp * (1 - dark)}) url(#a7grade)` }}>
        <Sequence from={Math.round(p.vt0 * FPS)} layout="none">
          <OffthreadVideo
            src={staticFile(p.src)}
            muted
            trimBefore={Math.round(p.inS * FPS)}
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        </Sequence>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(8,9,7,0.28) 0%, rgba(8,9,7,0) 26%, rgba(8,9,7,0) 52%, rgba(8,9,7,0.72) 100%)" }} />
    </AbsoluteFill>
  );
};

const StillView: React.FC<{ src: string; cam: Cam; exp?: number }> = ({ src, cam, exp = 1 }) => {
  const { width: W } = useVideoConfig();
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#000" }}>
      <AbsoluteFill style={{ ...camCss(cam, W), filter: `brightness(${exp}) url(#a7grade)` }}>
        <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(8,9,7,0.28) 0%, rgba(8,9,7,0) 26%, rgba(8,9,7,0) 52%, rgba(8,9,7,0.72) 100%)" }} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ type */

const Head: React.FC<{ h: HeadDef; ts: number }> = ({ h, ts }) => {
  const { width: W, height: H } = useVideoConfig();
  if (ts < h.t0 - 0.05 || ts > h.t1 + 0.1) return null;
  const portrait = H > W;
  const size = portrait ? W * 0.104 : W * 0.06;
  const words = h.text.split(" ");
  const subP = sm(pr(ts, h.t0 + 0.45, h.t0 + 0.95)) * (1 - sm(pr(ts, h.t1 - 0.4, h.t1 - 0.05)));
  return (
    <div style={{ position: "absolute", left: "8%", right: portrait ? "8%" : "30%", bottom: portrait ? "23%" : "17%" }}>
      <div style={{ fontFamily: DISP, fontWeight: 800, fontSize: size, lineHeight: 0.98, letterSpacing: -size * 0.025, color: PAPER, textTransform: "uppercase" }}>
        {words.map((w, i) => {
          const a = h.t0 + i * 0.065;
          const enter = outExpo(pr(ts, a, a + 0.75));
          const b = h.t1 - 0.42 + i * 0.03;
          const exit = inCubic(pr(ts, b, b + 0.32));
          return (
            <span key={i} style={{ display: "inline-block", overflow: "hidden", verticalAlign: "top", paddingBottom: "0.1em", marginBottom: "-0.1em", marginRight: size * 0.24 }}>
              <span style={{ display: "inline-block", transform: `translateY(${(1 - enter) * 112 - exit * 112}%)`, color: h.acc.includes(i) ? GREEN : undefined }}>{w}</span>
            </span>
          );
        })}
      </div>
      {h.sub && (
        <div style={{ marginTop: size * 0.32, fontFamily: MONO, fontSize: portrait ? W * 0.021 : W * 0.0118, letterSpacing: "0.22em", color: GREEN, opacity: subP, transform: `translateY(${(1 - subP) * 14}px)` }}>
          {h.sub}
        </div>
      )}
    </div>
  );
};

const Cue: React.FC<{ c: (typeof CUES)[number]; ts: number }> = ({ c, ts }) => {
  const { width: W, height: H } = useVideoConfig();
  if (ts < c.t0 || ts > c.t1 + 0.3) return null;
  const portrait = H > W;
  const n = Math.floor(c.text.length * pr(ts, c.t0, c.t0 + c.text.length * 0.028));
  const on = 1 - sm(pr(ts, c.t1, c.t1 + 0.3));
  const cursor = Math.floor(ts * 2) % 2 === 0 || n < c.text.length; // blinks on the beat
  return (
    <div style={{ position: "absolute", top: portrait ? "12%" : "9%", left: "8%", fontFamily: MONO, fontSize: portrait ? W * 0.021 : W * 0.0115, letterSpacing: "0.16em", color: GREEN, opacity: on, textShadow: "0 0 18px rgba(135,190,69,0.45)" }}>
      {c.text.slice(0, n)}
      <span style={{ opacity: cursor ? 1 : 0 }}>▋</span>
    </div>
  );
};

/* ------------------------------------------------------------------ craft transitions */

/** A truss flies through: portrait, a beam drops top to bottom; landscape, a tower slides left to right. B is
 *  revealed behind it. */
const TrussWipe: React.FC<{ tc: number; ts: number; a: React.ReactNode; b: React.ReactNode }> = ({ tc, ts, a, b }) => {
  const { width: W, height: H } = useVideoConfig();
  const portrait = H > W;
  const band = Math.min(W, H) * 0.06;
  const L = portrait ? H : W;
  const pos = -band + inOut(pr(ts, tc - 0.4, tc + 0.4)) * (L + 2 * band);
  const clip = portrait ? `inset(0 0 ${Math.max(0, H - pos)}px 0)` : `inset(0 ${Math.max(0, W - pos)}px 0 0)`;
  const n = Math.ceil((portrait ? W : H) / band) + 1;
  const lacing = Array.from({ length: n }, (_, i) => {
    const u0 = i * band, u1 = (i + 1) * band;
    return portrait
      ? `M${u0} ${pos - band / 2} L${u1} ${pos + band / 2}`
      : `M${pos - band / 2} ${u0} L${pos + band / 2} ${u1}`;
  }).join(" ");
  const rails = portrait
    ? `M0 ${pos - band / 2} L${W} ${pos - band / 2} M0 ${pos + band / 2} L${W} ${pos + band / 2}`
    : `M${pos - band / 2} 0 L${pos - band / 2} ${H} M${pos + band / 2} 0 L${pos + band / 2} ${H}`;
  return (
    <AbsoluteFill>
      <AbsoluteFill>{a}</AbsoluteFill>
      <AbsoluteFill style={{ clipPath: clip }}>{b}</AbsoluteFill>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, filter: "drop-shadow(0 0 10px rgba(135,190,69,0.55))" }}>
        <rect x={portrait ? 0 : pos - band / 2} y={portrait ? pos - band / 2 : 0} width={portrait ? W : band} height={portrait ? band : H} fill="rgba(4,6,3,0.82)" />
        <path d={lacing} stroke={GREEN} strokeWidth={2.2} fill="none" />
        <path d={rails} stroke={PAPER} strokeWidth={3.2} fill="none" />
      </svg>
    </AbsoluteFill>
  );
};

/** A moving-head beam swings across from off-frame; B is revealed wherever the beam has passed. */
const BeamSweep: React.FC<{ tc: number; ts: number; a: React.ReactNode; b: React.ReactNode; fromRight?: boolean; hit?: boolean }> = ({ tc, ts, a, b, fromRight, hit }) => {
  const { width: W, height: H } = useVideoConfig();
  const sx = fromRight ? W * 1.12 : -W * 0.12;
  const sy = -H * 0.14;
  const R = 3 * Math.max(W, H);
  const dirx = fromRight ? -1 : 1;
  const th = -8 + inOut(pr(ts, tc - 0.4, tc + 0.4)) * 106; // degrees below the horizontal
  const pt = (deg: number) => {
    const r = (deg * Math.PI) / 180;
    return `${sx + dirx * R * Math.cos(r)}px ${sy + R * Math.sin(r)}px`;
  };
  const steps = [-10, 10, 30, 50, 70, 90, 110].filter((d) => d < th);
  const poly = `polygon(${[`${sx}px ${sy}px`, ...steps.map(pt), pt(th)].join(", ")})`;
  const wedge = (w: number) => [`${sx},${sy}`, pt(th - w).replace(/px/g, "").replace(" ", ","), pt(th + w).replace(/px/g, "").replace(" ", ",")].join(" ");
  const live = ts > tc - 0.45 && ts < tc + 0.5;
  const flash = hit && ts >= tc ? Math.exp(-(ts - tc) * 7) : 0;
  return (
    <AbsoluteFill>
      <AbsoluteFill>{a}</AbsoluteFill>
      <AbsoluteFill style={{ clipPath: th > -8 ? poly : "inset(100%)" }}>{b}</AbsoluteFill>
      {live && (
        <svg width={W} height={H} style={{ position: "absolute", inset: 0, mixBlendMode: "screen" }}>
          <polygon points={wedge(9)} fill="rgba(135,190,69,0.10)" />
          <polygon points={wedge(4)} fill="rgba(135,190,69,0.28)" />
          <polygon points={wedge(1.6)} fill="rgba(238,241,231,0.55)" />
          <polygon points={wedge(0.5)} fill="rgba(255,255,255,0.9)" />
        </svg>
      )}
      {flash > 0 && <AbsoluteFill style={{ background: "#f4f8ee", opacity: flash * 0.55, mixBlendMode: "screen" }} />}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ LED canvas */

const imgCache = new Map<string, HTMLImageElement>();
const canvasCache = new Map<string, HTMLCanvasElement>();
const offscreen = (key: string, w: number, h: number) => {
  let c = canvasCache.get(key);
  if (!c) {
    c = document.createElement("canvas");
    canvasCache.set(key, c);
  }
  if (c.width !== w || c.height !== h) {
    c.width = w;
    c.height = h;
  }
  return c;
};
const loadImg = (src: string) =>
  new Promise<HTMLImageElement>((res, rej) => {
    const hit = imgCache.get(src);
    if (hit && hit.complete && hit.naturalWidth) return res(hit);
    const im = new Image();
    im.onload = () => {
      imgCache.set(src, im);
      res(im);
    };
    im.onerror = rej;
    im.src = staticFile(src);
  });

const LedCanvas: React.FC<{ srcs: string[]; draw: (ctx: CanvasRenderingContext2D, imgs: HTMLImageElement[]) => void; style?: React.CSSProperties }> = ({ srcs, draw, style }) => {
  const { width: W, height: H } = useVideoConfig();
  const ref = useRef<HTMLCanvasElement>(null);
  const [imgs, setImgs] = useState<HTMLImageElement[] | null>(() => {
    const all = srcs.map((s) => imgCache.get(s));
    return all.every((i) => i && i.complete && i.naturalWidth) ? (all as HTMLImageElement[]) : null;
  });
  const handle = useRef<number | null>(null);
  if (handle.current === null) handle.current = delayRender("led canvas");
  useEffect(() => {
    if (imgs) return;
    Promise.all(srcs.map(loadImg)).then(setImgs).catch((e) => {
      console.error(e);
      if (handle.current !== null) continueRender(handle.current);
      handle.current = -1;
    });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  useLayoutEffect(() => {
    if (!imgs || !ref.current) return;
    const ctx = ref.current.getContext("2d", { willReadFrequently: true });
    if (ctx) draw(ctx, imgs);
    if (handle.current !== null && handle.current >= 0) {
      continueRender(handle.current);
      handle.current = -1;
    }
  });
  useEffect(() => () => {
    if (handle.current !== null && handle.current >= 0) continueRender(handle.current);
  }, []);
  return <canvas ref={ref} width={W} height={H} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", ...style }} />;
};

/** sample an image, cover-fitted and moved by the same camera as its plate, into a cols x rows grid */
const sampleGrid = (img: HTMLImageElement, W: number, H: number, cam: Cam, cols: number, rows: number, key: string) => {
  const c = offscreen(key, cols, rows);
  const g = c.getContext("2d", { willReadFrequently: true })!;
  g.setTransform(cols / W, 0, 0, rows / H, 0, 0);
  g.fillStyle = "#000";
  g.fillRect(0, 0, W, H);
  const ir = img.naturalWidth / img.naturalHeight;
  const [dw, dh] = ir > W / H ? [H * ir, H] : [W, W / ir];
  g.translate(cam.tx * W + cam.fx * W, H / 2);
  g.scale(cam.s, cam.s);
  g.translate(-cam.fx * W, -H / 2);
  g.imageSmoothingQuality = "high";
  g.drawImage(img, (W - dw) / 2, (H - dh) / 2, dw, dh);
  return g.getImageData(0, 0, cols, rows);
};

/** blit a cols x rows ImageData as LED cells of pitch p: nearest upscale, then rounded black gaps */
const blitCells = (ctx: CanvasRenderingContext2D, data: ImageData, p: number, W: number, H: number, bloom = 0) => {
  const small = offscreen(`blit${data.width}x${data.height}`, data.width, data.height);
  small.getContext("2d")!.putImageData(data, 0, 0);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalCompositeOperation = "source-over";
  ctx.globalAlpha = 1;
  ctx.filter = "none";
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = "#000";
  ctx.fillRect(0, 0, W, H);
  ctx.drawImage(small, 0, 0, data.width * p, data.height * p);
  if (p >= 5) {
    const tile = offscreen(`tile${p}`, p, p);
    const tg = tile.getContext("2d")!;
    tg.globalCompositeOperation = "source-over";
    tg.fillStyle = "#000";
    tg.fillRect(0, 0, p, p);
    tg.globalCompositeOperation = "destination-out";
    const s = p * 0.8, o = (p - s) / 2;
    tg.beginPath();
    tg.roundRect(o, o, s, s, s * 0.22);
    tg.fill();
    const pat = ctx.createPattern(tile, "repeat")!;
    ctx.fillStyle = pat;
    ctx.fillRect(0, 0, W, H);
  }
  if (bloom > 0) {
    ctx.globalCompositeOperation = "lighter";
    ctx.globalAlpha = bloom;
    ctx.imageSmoothingEnabled = true;
    ctx.filter = `blur(${Math.round(p * 2.2)}px)`;
    ctx.drawImage(small, 0, 0, data.width * p, data.height * p);
    ctx.filter = "none";
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = "source-over";
  }
};

const pitchFor = (W: number, H: number) => Math.max(5, Math.round(wordmarkRect(W, H).w / 120));

/** LED-pixel dissolve A -> B around cut tc: A pixelates into cells, cells switch to B in hashed order (a brief
 *  switching flare on each), then B resolves back to full resolution. */
const LedDissolve: React.FC<{ tc: number; ts: number; a: string; b: string; camA: Cam; camB: Cam; expA: number; expB: number }> = (pp) => {
  const { width: W, height: H } = useVideoConfig();
  const u = pr(pp.ts, pp.tc - 0.4, pp.tc + 0.4);
  const Pm = Math.round(pitchFor(W, H) * 2.2);
  return (
    <LedCanvas
      srcs={[pp.a, pp.b]}
      style={{ filter: "url(#a7grade)" }}
      draw={(ctx, [ia, ib]) => {
        const rise = inOut(pr(u, 0, 0.36)), fall = inOut(pr(u, 0.64, 1));
        const p = Math.max(1, Math.round(1 + (Pm - 1) * (rise - fall)));
        if (p < 3) {
          // full resolution ends of the window: just the frame
          const img = u < 0.5 ? ia : ib;
          const cam = u < 0.5 ? pp.camA : pp.camB;
          const ir = img.naturalWidth / img.naturalHeight;
          const [dw, dh] = ir > W / H ? [H * ir, H] : [W, W / ir];
          ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.filter = `brightness(${u < 0.5 ? pp.expA : pp.expB})`;
          ctx.fillStyle = "#000";
          ctx.fillRect(0, 0, W, H);
          ctx.translate(cam.tx * W + cam.fx * W, H / 2);
          ctx.scale(cam.s, cam.s);
          ctx.translate(-cam.fx * W, -H / 2);
          ctx.drawImage(img, (W - dw) / 2, (H - dh) / 2, dw, dh);
          ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.filter = "none";
          return;
        }
        const cols = Math.ceil(W / p), rows = Math.ceil(H / p);
        const A = sampleGrid(ia, W, H, pp.camA, cols, rows, "dA");
        const Bd = sampleGrid(ib, W, H, pp.camB, cols, rows, "dB");
        const out = new ImageData(cols, rows);
        const sig = sm(pr(u, 0.28, 0.72));
        for (let j = 0; j < rows; j++)
          for (let i = 0; i < cols; i++) {
            const q = (j * cols + i) * 4;
            const hsh = hash(i * 7919 + j * 104729 + p);
            const toB = hsh < sig;
            const src = toB ? Bd.data : A.data;
            const e = toB ? pp.expB : pp.expA;
            const flare = Math.abs(sig - hsh) < 0.035 ? 1.5 : 1;
            out.data[q] = Math.min(255, src[q] * e * flare + (flare > 1 ? G[0] * 0.25 : 0));
            out.data[q + 1] = Math.min(255, src[q + 1] * e * flare + (flare > 1 ? G[1] * 0.25 : 0));
            out.data[q + 2] = Math.min(255, src[q + 2] * e * flare + (flare > 1 ? G[2] * 0.25 : 0));
            out.data[q + 3] = 255;
          }
        blitCells(ctx, out, p, W, H);
      }}
    />
  );
};

/* ------------------------------------------------------------------ the wordmark (verbatim from Logo.tsx) */

const WORDMARK = [
  "M0 24 C0 10 5 2 11.5 2 C18 2 23 10 23 24 L23 98 L14 98 L14 26 L9 26 L9 98 L0 98 Z",
  "M29 2 L38 2 L38 80 C38 85 38.9 87 40.5 87 C42.1 87 43 85 43 80 L43 2 L52 2 L52 80 C52 91 47 98 40.5 98 C34 98 29 91 29 80 Z",
  "M58 2 L75 2 C79 2 81 4 81 10 L81 90 C81 96 79 98 75 98 L58 98 Z M67 11 L67 89 L71 89 C71.7 89 72 88 72 85 L72 15 C72 12 71.7 11 71 11 Z",
  "M87 2 L96 2 L96 98 L87 98 Z",
  "M114 2 C120.5 2 125 10 125 26 L125 74 C125 90 120.5 98 114 98 C107.5 98 103 90 103 74 L103 26 C103 10 107.5 2 114 2 Z M114 11 C112.4 11 112 14 112 26 L112 74 C112 86 112.4 89 114 89 C115.6 89 116 86 116 74 L116 26 C116 14 115.6 11 114 11 Z",
  "M154 27 C154 10 149.5 2 142.5 2 C135.5 2 131 10 131 27 C131 39 133.5 45 140 50 C145.5 54.5 149 57 149 67 L149 73 C149 84 147 89 142.5 89 C138 89 136 84 136 73 L136 66 L131 66 L131 73 C131 90 135.5 98 142.5 98 C149.5 98 154 90 154 73 C154 61 151.5 55 145 50 C139.5 45.5 136 43 136 33 L136 27 C136 16 138 11 142.5 11 C147 11 149 16 149 27 L149 34 L154 34 Z",
  "M163 2 L201 2 L201 13 L184 98 L174 98 L190 13 L163 13 Z",
];
function wordmarkRect(W: number, H: number) {
  const portrait = H > W;
  const w = portrait ? W * 0.78 : Math.min(W * 0.58, 1120);
  const h = (w * 100) / 203;
  return { x: (W - w) / 2, y: H * (portrait ? 0.44 : 0.42) - h / 2, w, h };
}
const coverage = (W: number, H: number, p: number, cols: number, rows: number) => {
  const key = `cov${W}x${H}p${p}`;
  const c = offscreen(key, cols, rows);
  const g = c.getContext("2d", { willReadFrequently: true })!;
  if ((c as HTMLCanvasElement & { done?: boolean }).done) return g.getImageData(0, 0, cols, rows).data;
  const r = wordmarkRect(W, H);
  g.clearRect(0, 0, cols, rows);
  g.setTransform(r.w / 203 / p, 0, 0, r.h / 100 / p, r.x / p, r.y / p);
  g.fillStyle = "#fff";
  for (const d of WORDMARK) g.fill(new Path2D(d), "evenodd");
  g.setTransform(1, 0, 0, 1, 0, 0);
  (c as HTMLCanvasElement & { done?: boolean }).done = true;
  return g.getImageData(0, 0, cols, rows).data;
};

/** 37.0 the show dissolves into an LED wall that goes dark cell by cell; 38.0 (the beat) the wordmark's cells fill
 *  green with a flare and bloom; 44.0-45.0 everything goes dark except one cell where the 06:00 work light was. */
const LedSting: React.FC<{ s: number; cam: Cam }> = ({ s, cam }) => {
  const { width: W, height: H } = useVideoConfig();
  const Pf = pitchFor(W, H);
  const lastCell = { i: Math.floor((W * 0.5) / Pf), j: Math.floor((H * 0.24) / Pf) };
  return (
    <LedCanvas
      srcs={["stills/house-wide.webp"]}
      draw={(ctx, [img]) => {
        const steps = [Math.max(2, Math.round(Pf * 0.35)), Math.round(Pf * 0.55), Math.round(Pf * 0.8), Pf];
        const p = steps[Math.min(3, Math.floor(s / 0.08))];
        const cols = Math.ceil(W / p), rows = Math.ceil(H / p);
        const out = new ImageData(cols, rows);
        const src = s < 1.0 ? sampleGrid(img, W, H, cam, cols, rows, "sS").data : null;
        const cov = p === Pf ? coverage(W, H, Pf, cols, rows) : null;
        const fade = 1 - sm(pr(s, 7.0, 7.6));
        for (let j = 0; j < rows; j++)
          for (let i = 0; i < cols; i++) {
            const q = (j * cols + i) * 4;
            const hsh = hash(i * 7919 + j * 104729);
            let r = 9, g = 12, b = 8; // an LED that is off still reads as a cell
            if (src) {
              const d = sm(pr(s, 0.22 + 0.4 * hsh, 0.38 + 0.4 * hsh));
              r = src[q] * 1.06 * (1 - d) + r * d;
              g = src[q + 1] * 1.06 * (1 - d) + g * d;
              b = src[q + 2] * 1.06 * (1 - d) + b * d;
            }
            if (cov && s >= 1.0) {
              const c = cov[q + 3] / 255;
              if (c > 0) {
                const flare = 1 + 0.75 * Math.exp(-(s - 1) * 7);
                const boot = 1 - 0.32 * hsh * Math.exp(-(s - 1) * 3.2);
                const k = c * flare * boot * fade;
                r = Math.max(r, G[0] * k);
                g = Math.max(g, G[1] * k);
                b = Math.max(b, G[2] * k);
              }
            }
            const off = fade + (1 - fade) * 0;
            r *= off; g *= off; b *= off;
            if (p === Pf && i === lastCell.i && j === lastCell.j) {
              const lc = sm(pr(s, 6.7, 7.0)) * (1 - sm(pr(s, 7.6, 7.98)));
              r = Math.max(r, G[0] * lc); g = Math.max(g, G[1] * lc); b = Math.max(b, G[2] * lc);
            }
            out.data[q] = r; out.data[q + 1] = g; out.data[q + 2] = b; out.data[q + 3] = 255;
          }
        const bloom = s >= 1.0 ? (0.42 + 0.5 * Math.exp(-(s - 1) * 5)) * fade : 0;
        blitCells(ctx, out, p, W, H, bloom);
      }}
    />
  );
};

/** the wordmark drawn as truss lines: two green rails with lacing between them */
const TrussOutline: React.FC<{ s: number }> = ({ s }) => {
  const { width: W, height: H } = useVideoConfig();
  const r = wordmarkRect(W, H);
  const draw = outCubic(pr(s, 0.35, 0.95));
  const post = s >= 1.0 ? 0.38 : 1;
  const op = sm(pr(s, 0.33, 0.45)) * post * (1 - sm(pr(s, 6.9, 7.5)));
  if (op <= 0) return null;
  const u = 203 / r.w; // viewBox units per px
  return (
    <svg width={r.w} height={r.h} viewBox="0 0 203 100" style={{ position: "absolute", left: r.x, top: r.y, overflow: "visible", opacity: op, filter: "drop-shadow(0 0 6px rgba(135,190,69,0.7))" }}>
      {WORDMARK.map((d, i) => (
        <g key={i}>
          <path d={d} pathLength={1} fill="none" stroke={GREEN} strokeWidth={5.2 * u} strokeDasharray="1 1" strokeDashoffset={1 - draw} />
          <path d={d} pathLength={1} fill="none" stroke="#000" strokeWidth={2.6 * u} strokeDasharray="1 1" strokeDashoffset={1 - draw} />
          <path d={d} fill="none" stroke={GREEN} strokeWidth={2.6 * u} strokeDasharray={`${0.9 * u} ${3.2 * u}`} opacity={sm(pr(s, 0.6, 0.95))} />
        </g>
      ))}
    </svg>
  );
};

const StingType: React.FC<{ s: number }> = ({ s }) => {
  const { width: W, height: H } = useVideoConfig();
  const portrait = H > W;
  const r = wordmarkRect(W, H);
  const a = outExpo(pr(s, 2.0, 2.8));
  const b = outExpo(pr(s, 2.5, 3.3));
  const fade = 1 - sm(pr(s, 6.8, 7.4));
  const line = (txt: string, p: number, size: number, color: string, top: number, ls: string) => (
    <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", overflow: "hidden", paddingBottom: 6 }}>
      <span style={{ display: "inline-block", fontFamily: MONO, fontSize: size, letterSpacing: ls, color, transform: `translateY(${(1 - p) * 110}%)`, opacity: fade }}>{txt}</span>
    </div>
  );
  return (
    <>
      {line("SOUND · LIGHT · AV · PRODUCTION", a, portrait ? W * 0.034 : W * 0.019, PAPER, r.y + r.h + H * (portrait ? 0.045 : 0.06), "0.24em")}
      {line("HYDERABAD · SINCE 2011", b, portrait ? W * 0.022 : W * 0.012, GREEN, r.y + r.h + H * (portrait ? 0.085 : 0.13), "0.3em")}
    </>
  );
};

/* ------------------------------------------------------------------ cold open + doors */

const ColdOpen: React.FC<{ ts: number }> = ({ ts }) => {
  const { width: W, height: H } = useVideoConfig();
  const bw = Math.min(W * 0.84, H * 0.95);
  const bh = bw * 0.6;
  const ox = (W - bw) / 2;
  const oy = H * 0.4 - bh / 2;
  const push = 1 + 0.045 * (ts / 4.4);
  const segs: [number, number, number, number, number][] = []; // x1 y1 x2 y2 start
  const add = (x1: number, y1: number, x2: number, y2: number, st: number) => segs.push([x1, y1, x2, y2, st]);
  add(0.06, 0.86, 0.94, 0.86, 0.8); add(0.06, 0.96, 0.94, 0.96, 0.85); // deck
  for (let i = 0; i <= 6; i++) add(0.06 + i * 0.1467, 0.86, 0.06 + i * 0.1467, 0.96, 0.9 + i * 0.03);
  for (const [l, r] of [[0.03, 0.09], [0.91, 0.97]]) { // towers
    add(l, 0.05, l, 0.86, 1.0); add(r, 0.05, r, 0.86, 1.05);
    for (let i = 0; i < 10; i++) add(i % 2 ? r : l, 0.05 + i * 0.081, i % 2 ? l : r, 0.05 + (i + 1) * 0.081, 1.15 + i * 0.04);
  }
  add(0.03, 0.05, 0.97, 0.05, 1.4); add(0.03, 0.12, 0.97, 0.12, 1.45); // top beam
  for (let i = 0; i < 16; i++) add(0.03 + i * 0.0588, i % 2 ? 0.12 : 0.05, 0.03 + (i + 1) * 0.0588, i % 2 ? 0.05 : 0.12, 1.55 + i * 0.025);
  for (const side of [0, 1]) for (let i = 0; i < 5; i++) { // flown line arrays, a J curve
    const x0 = side ? 0.77 - i * 0.006 : 0.15 + i * 0.006, y0 = 0.15 + i * 0.065;
    add(x0, y0, x0 + 0.08, y0, 1.9 + i * 0.05); add(x0, y0 + 0.058, x0 + 0.08, y0 + 0.058, 1.92 + i * 0.05);
    add(x0, y0, x0, y0 + 0.058, 1.94 + i * 0.05); add(x0 + 0.08, y0, x0 + 0.08, y0 + 0.058, 1.96 + i * 0.05);
  }
  add(0.3, 0.24, 0.7, 0.24, 2.2); add(0.3, 0.74, 0.7, 0.74, 2.25); add(0.3, 0.24, 0.3, 0.74, 2.2); add(0.7, 0.24, 0.7, 0.74, 2.25);
  for (let i = 1; i < 6; i++) add(0.3 + i * 0.0667, 0.24, 0.3 + i * 0.0667, 0.74, 2.35 + i * 0.04);
  for (let i = 1; i < 5; i++) add(0.3, 0.24 + i * 0.1, 0.7, 0.24 + i * 0.1, 2.5 + i * 0.04);
  const dot = ts > 0.5 ? (ts < 0.62 ? 1 : ts < 0.7 ? 0.25 : 1) : 0;
  const titleWords = "One day, one rig.".split(" ");
  const portrait = H > W;
  const size = portrait ? W * 0.085 : W * 0.045;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: "50% 40%" }}>
        <svg width={W} height={H} style={{ position: "absolute", inset: 0, filter: "drop-shadow(0 0 5px rgba(135,190,69,0.55))" }}>
          {segs.map(([x1, y1, x2, y2, st], k) => {
            const p = outCubic(pr(ts, st, st + 0.32));
            if (p <= 0) return null;
            const X1 = ox + x1 * bw, Y1 = oy + y1 * bh, X2 = ox + x2 * bw, Y2 = oy + y2 * bh;
            return <line key={k} x1={X1} y1={Y1} x2={X1 + (X2 - X1) * p} y2={Y1 + (Y2 - Y1) * p} stroke={GREEN} strokeWidth={1.6} strokeLinecap="round" opacity={0.9} />;
          })}
        </svg>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: W * 0.5 - 6, top: H * 0.24 - 6, width: 12, height: 12, borderRadius: 3, background: GREEN, opacity: dot * (1 - sm(pr(ts, 2.6, 3.2))), boxShadow: `0 0 ${W * 0.05}px ${W * 0.012}px rgba(135,190,69,0.6)` }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: oy + bh + H * 0.05, textAlign: "center", fontFamily: DISP, fontWeight: 800, fontSize: size, color: PAPER, textTransform: "uppercase", letterSpacing: -size * 0.02 }}>
        {titleWords.map((w, i) => {
          const a = 1.7 + i * 0.08;
          const y = (1 - outExpo(pr(ts, a, a + 0.75))) * 112 - inCubic(pr(ts, 3.3 + i * 0.03, 3.62 + i * 0.03)) * 112;
          return (
            <span key={i} style={{ display: "inline-block", overflow: "hidden", verticalAlign: "top", paddingBottom: "0.1em", marginBottom: "-0.1em", margin: `0 ${size * 0.12}px` }}>
              <span style={{ display: "inline-block", transform: `translateY(${y}%)`, color: i === 3 ? GREEN : undefined }}>{w}</span>
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Doors: React.FC<{ ts: number }> = ({ ts }) => {
  const { width: W, height: H } = useVideoConfig();
  const portrait = H > W;
  const size = portrait ? W * 0.24 : W * 0.12;
  const enter = outExpo(pr(ts, 28.25, 28.95));
  const exit = inCubic(pr(ts, 29.3, 29.62));
  const beat = Math.exp(-Math.max(0, ts - 29.0) * 6) * (ts >= 29.0 ? 1 : 0);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <div style={{ position: "absolute", left: W * 0.5 - 6, top: H * 0.24 - 6, width: 12, height: 12, borderRadius: 3, background: GREEN, opacity: sm(pr(ts, 28.3, 28.6)), transform: `scale(${1 + beat * 0.8})`, boxShadow: `0 0 ${W * (0.04 + beat * 0.05)}px ${W * 0.01}px rgba(135,190,69,0.6)` }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: H * 0.38, textAlign: "center", overflow: "hidden", paddingBottom: 10 }}>
        <span style={{ display: "inline-block", fontFamily: DISP, fontWeight: 600, fontSize: size, color: PAPER, fontVariantNumeric: "tabular-nums", letterSpacing: -size * 0.03, transform: `translateY(${(1 - enter) * 110 - exit * 110}%)` }}>20:00</span>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: H * 0.38 + size * 1.12, textAlign: "center", fontFamily: MONO, fontSize: portrait ? W * 0.026 : W * 0.014, letterSpacing: "0.4em", color: GREEN, opacity: sm(pr(ts, 28.5, 28.9)) * (1 - sm(pr(ts, 29.3, 29.55))) }}>DOORS</div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ the picture at time ts */

const montageAt = (ts: number) => MONTAGE.find((m) => ts >= m.t0 && ts < m.t1);

const Picture: React.FC<{ ts: number }> = ({ ts }) => {
  const plate = (k: keyof typeof P, dark = 0) => <PlateView p={P[k]} ts={ts} dark={dark} />;
  let base: React.ReactNode = null;
  if (ts < 3.6) base = <ColdOpen ts={ts} />;
  else if (ts < 4.4) base = <TrussWipe tc={4.0} ts={ts} a={<ColdOpen ts={ts} />} b={<StillView src={OPEN_STILLS[0].src} cam={stillCam(3.6, ts)} />} />;
  else if (ts < 6.0) {
    const st = OPEN_STILLS.find((o) => ts >= o.t0 && ts < o.t1)!;
    base = <StillView src={st.src} cam={stillCam(st.t0 === 3.6 ? 3.6 : st.t0, ts, 0.06)} exp={0.92} />;
  } else if (ts < 9.6) base = plate("workshop");
  else if (ts < 10.4) base = <BeamSweep tc={10.0} ts={ts} a={plate("workshop")} b={plate("trucks")} />;
  else if (ts < 15.6) base = plate("trucks");
  else if (ts < 16.4)
    base = (
      <LedDissolve tc={16.0} ts={ts} a="frames/trucks_out.jpg" b="frames/rigging_in.jpg" camA={plateCam(P.trucks, ts)} camB={plateCam(P.rigging, Math.max(ts, 16.4))} expA={P.trucks.exp} expB={P.rigging.exp} />
    );
  else if (ts < 21.6) base = plate("rigging");
  else if (ts < 22.4) base = <TrussWipe tc={22.0} ts={ts} a={plate("rigging")} b={plate("stage")} />;
  else if (ts < 28.0) base = plate("stage", sm(pr(ts, 27.35, 28.0))); // house lights down: the one deliberate fade to black
  else if (ts < 29.6) base = <Doors ts={ts} />;
  else if (ts < 30.4) base = <BeamSweep tc={30.0} ts={ts} a={<Doors ts={ts} />} b={plate("house")} fromRight hit />;
  else if (ts < 35.0) {
    const punch = ts >= 30.0 ? 0.05 * (1 - outExpo(pr(ts, 30.0, 30.7))) : 0;
    base = <AbsoluteFill style={{ transform: `scale(${1 + punch})` }}>{plate("house")}</AbsoluteFill>;
  } else if (ts < STING) {
    const m = montageAt(ts) ?? MONTAGE[MONTAGE.length - 1];
    base = <StillView src={m.src} cam={stillCam(m.t0, ts, 0.09)} />;
  }
  const s = ts - STING;
  const hitPunch = s >= 1.0 ? 0.035 * (1 - outExpo(pr(s, 1.0, 1.7))) : 0;
  const flash30 = ts >= 30.0 && ts < 30.6 ? Math.exp(-(ts - 30.0) * 8) * 0.35 : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {base}
      {ts >= STING && (
        <AbsoluteFill style={{ transform: `scale(${1 + hitPunch})` }}>
          <LedSting s={s} cam={stillCam(MONTAGE[7].t0, ts, 0.09)} />
          <TrussOutline s={s} />
          <StingType s={s} />
        </AbsoluteFill>
      )}
      {CUES.map((c, i) => <Cue key={i} c={c} ts={ts} />)}
      {HEADS.map((h, i) => <Head key={i} h={h} ts={ts} />)}
      {flash30 > 0 && <AbsoluteFill style={{ background: GREEN, opacity: flash30, mixBlendMode: "screen" }} />}
    </AbsoluteFill>
  );
};

const Lens: React.FC = () => {
  const frame = useCurrentFrame();
  const ox = Math.floor(hash(frame * 31 + 7) * 256), oy = Math.floor(hash(frame * 17 + 3) * 256);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(125% 115% at 50% 46%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)" }} />
      <AbsoluteFill style={{ backgroundImage: `url(${staticFile("frames/grain.png")})`, backgroundSize: "256px 256px", backgroundPosition: `${ox}px ${oy}px`, mixBlendMode: "overlay", opacity: 0.1 }} />
    </AbsoluteFill>
  );
};

export const Audios7Reel45: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <GradeDefs />
      <Shutter t={t} n={samplesAt(t)} render={(ts) => <Picture ts={ts} />} />
      <Lens />
      {!muted && <Audio src={staticFile("a7_45_score.wav")} />}
    </AbsoluteFill>
  );
};
