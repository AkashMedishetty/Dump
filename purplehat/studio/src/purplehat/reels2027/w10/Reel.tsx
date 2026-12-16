/**
 * PheReel2027W10 "Ramzan nights" (PhE reels 2027, week 10). 1080x1920, 30 fps, 17 s. Warm White ground, flat colour.
 *
 * Hyderabad's Ramzan nights, told with restraint: one Electric Blue lamp lands, strings of lamps draw out of it
 * like the lanes around the old city after iftar, the lamps light in waves, a new crescent waxes, "Ramzan Mubarak."
 * rises with the first lamp as its full stop, then the strings reel in and the full stop becomes the logo's E dot.
 *
 * Built on the PhE motion kit (src/phe, read-only). Timings: ./timeline.ts (shared with the score).
 */
import React from "react";
import { Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { PheFrame, SAFE, snap } from "../../../phe/Layout";
import { C } from "../../../phe/tokens";
import { Dot } from "../../../phe/Dot";
import { Stroke } from "../../../phe/Stroke";
import { Label, TextBlock, layoutText, usePheFont } from "../../../phe/Type";
import { EndCard, endCardTimes } from "../../../phe/EndCard";
import { matchDot } from "../../../phe/Transitions";
import { anticipation, clamp01, dropLandAt, keys, prog, squash } from "../../../phe/motion";
import { BLUE, DRAW, DURATION, FPS, HANG_DUR, LAMPS, STRINGS, TL, drawEase, hangAt, lampU, lightAt } from "./timeline";

export { DURATION as PHE_REEL_W10_FRAMES, FPS as PHE_REEL_W10_FPS };

// ------------------------------------------------------------------ geometry

const STRING_W = 7; // strings; cords are 2 px lighter
const RING_W = 5.5;
const LAMP_R = 17;
const BLUE_R = 21;

/** the three strings: anchors beyond the frame edges, sag at the middle, sway phase */
const S = [
  { a: [-40, 352], b: [1120, 404], sag: 92, phase: 0.0, amp: 5 },
  { a: [-40, 524], b: [1120, 500], sag: 128, phase: 1.9, amp: 6 },
  { a: [-40, 690], b: [1120, 736], sag: 104, phase: 3.7, amp: 5 },
] as const;
/** cord lengths (hook to lamp top): a lantern rhythm, the blue lamp hangs longest */
const CORD = [
  [26, 50, 34, 62, 40, 58, 30, 48, 36],
  [44, 30, 56, 36, 84, 38, 54, 32, 46],
  [34, 54, 28, 46, 62, 42, 56, 30, 40],
];

/** point on string s at bezier u, with the sway offset of the sag */
function stringPt(s: number, u: number, sway: number) {
  const g = S[s];
  const cx = (g.a[0] + g.b[0]) / 2, cy = (g.a[1] + g.b[1]) / 2 + 2 * (g.sag + sway);
  const v = 1 - u;
  return { x: v * v * g.a[0] + 2 * u * v * cx + u * u * g.b[0], y: v * v * g.a[1] + 2 * u * v * cy + u * u * g.b[1] };
}
function stringPath(s: number, sway: number) {
  const N = 64;
  let d = "";
  for (let k = 0; k <= N; k++) {
    const p = stringPt(s, k / N, sway);
    d += (k ? "L" : "M") + p.x.toFixed(2) + " " + p.y.toFixed(2);
  }
  return d;
}
/** arc-length fraction of bezier u along string s (so lamps vanish exactly as the pen passes them) */
function arcFrac(s: number, u: number) {
  const N = 64;
  let tot = 0, at = 0, prev = stringPt(s, 0, 0);
  for (let k = 1; k <= N; k++) {
    const p = stringPt(s, k / N, 0);
    const d = Math.hypot(p.x - prev.x, p.y - prev.y);
    if (k / N <= u + 1e-9) at += d;
    tot += d;
    prev = p;
  }
  return at / tot;
}

/** sway: a slow breath of the sag once the strings are up (sine, authored, starts from rest) */
const swayOf = (frame: number, s: number) => {
  const inP = prog(frame, TL.swayIn, 40, "pulse");
  return inP * S[s].amp * Math.sin((2 * Math.PI * (frame - TL.swayIn)) / (3.4 * FPS) + S[s].phase);
};
/** the drawn ranges of string s at a frame: draws on, then parts at its centre and runs out to both edges */
const rangesOf = (frame: number, s: number): Array<[number, number]> => {
  const d = DRAW[s];
  const p = drawEase((frame - d.start) / d.dur);
  const r = prog(frame, TL.reelIn + s * 4, TL.reelDur, "travel");
  let a = 0, b = 1;
  if (d.from === "left") b = p;
  else if (d.from === "right") a = 1 - p;
  else (a = 0.5 - p / 2), (b = 0.5 + p / 2);
  if (r <= 0) return [[a, b]];
  const gapA = 0.5 - 0.52 * r, gapB = 0.5 + 0.52 * r;
  const out: Array<[number, number]> = [];
  if (Math.min(b, gapA) - a > 1e-4) out.push([a, Math.min(b, gapA)]);
  if (b - Math.max(a, gapB) > 1e-4) out.push([Math.max(a, gapB), b]);
  return out;
};
const covered = (rs: Array<[number, number]>, f: number) => rs.some(([a, b]) => f >= a - 1e-6 && f <= b + 1e-6);

/** the camera: opens close on the first lamp, then pulls back (travel, a hair of overshoot) to the full sky */
const camOf = (frame: number) => {
  const k = keys(frame, [
    [0, 2.5],
    [26, 2.5],
    [88, 0.985, "travel"],
    [104, 1, "pulse"],
  ]);
  const u = prog(frame, 26, 62, "travel");
  return { k, u };
};

// ------------------------------------------------------------------ the crescent: a new moon waxing (two circles, flat)

const MOON = { cx: 856, cy: 268, R: 46, tilt: -28 };
const Crescent: React.FC<{ frame: number }> = ({ frame }) => {
  const p = prog(frame, TL.moonAt, TL.moonDur, "arrive");
  if (p <= 0) return null;
  const pop = keys(frame, [
    [TL.moonAt, 0.86],
    [TL.moonAt + 12, 1.04, "arrive"],
    [TL.moonAt + 22, 1, "pulse"],
  ]);
  const breath = 1 + 0.02 * Math.sin((2 * Math.PI * Math.max(0, frame - TL.moonAt - 30)) / (4 * FPS));
  // the shadow circle slides off to the left: the lit limb (right) grows from a hairline to a crescent
  const off = MOON.R * (0.06 + 0.5 * p);
  const id = "w10-moon";
  const R = MOON.R;
  return (
    <g transform={`translate(${MOON.cx} ${MOON.cy}) rotate(${MOON.tilt}) scale(${pop * breath})`}>
      <defs>
        <mask id={id} maskUnits="userSpaceOnUse" x={-R * 2} y={-R * 2} width={R * 4} height={R * 4}>
          <rect x={-R * 2} y={-R * 2} width={R * 4} height={R * 4} fill="#fff" />
          <circle cx={-off} cy={-off * 0.08} r={R * 1.0} fill="#000" />
        </mask>
      </defs>
      <circle cx={0} cy={0} r={R} fill={C.violet} mask={`url(#${id})`} />
    </g>
  );
};

// ------------------------------------------------------------------ a lamp: ring (unlit) -> solid (lit), on its cord

const Lamp: React.FC<{ frame: number; s: number; i: number; sway: number }> = ({ frame, s, i, sway }) => {
  const u = lampU(i);
  const hook = stringPt(s, u, sway);
  const h0 = hangAt(s, i);
  if (frame < h0) return null;
  const L = CORD[s][i];
  const r = LAMP_R;
  // pendulum: a few degrees, phase-shifted along the string
  const th = prog(frame, TL.swayIn, 40, "pulse") * 0.05 * Math.sin((2 * Math.PI * (frame - TL.swayIn)) / (2.6 * FPS) + S[s].phase + i * 0.7);
  const restC = { x: hook.x + Math.sin(th) * (L + r), y: hook.y + Math.cos(th) * (L + r) };
  // drop from the hook onto the end of the cord: the brand's gravity, one small rebound
  const xf = dropLandAt(frame, h0 + HANG_DUR, FPS, { fromPx: L, unit: r / 12.75, h1: 8, e: 0.28, squash: 0.22 });
  // reel-in: the lamp pops out as the pen passes its hook (anticipation swell, then gone)
  const af = arcFrac(s, u);
  const goneAt = (() => {
    // first frame the drawn range no longer covers this lamp's hook
    for (let f = TL.reelIn; f < TL.reelIn + TL.reelDur + 16; f++) if (!covered(rangesOf(f, s), af)) return f;
    return Infinity;
  })();
  const out = keys(frame, [
    [goneAt - 8, 1],
    [goneAt - 5, 1.16, "pulse"],
    [goneAt, 0, "drop"],
  ]);
  if (out <= 0.001) return null;
  // light: the fill grows from the centre with an overshoot, then one pulse 1 -> 1.25 -> 1 (guidelines p.40)
  const l0 = lightAt(s, i);
  const lit = prog(frame, l0, 7, "overshoot");
  // the switch-on ripple: one thin tint ring runs out and thins to nothing (flat, no fade)
  const ring = frame > l0 ? prog(frame, l0 + 1, 11, "arrive") : 0;
  const pulse = 1 + 0.25 * Math.sin(Math.PI * clamp01((frame - l0) / 12)) * (frame >= l0 ? 1 : 0);
  const cy = restC.y + xf.y;
  const cx = restC.x + xf.x;
  // shimmer: one slow swell runs along the lamps once the greeting has landed (left to right, string by string)
  const sh0 = TL.shimmer + s * 8 + i * 4;
  const shimmer = 1 + 0.14 * Math.sin(Math.PI * clamp01((frame - sh0) / 16)) ** 2;
  const k = out * (frame >= l0 ? pulse : 1) * shimmer;
  const top = { x: cx, y: cy - r * xf.sy * k };
  const cordD = `M${hook.x.toFixed(2)} ${hook.y.toFixed(2)}L${top.x.toFixed(2)} ${top.y.toFixed(2)}`;
  const cordLen = Math.hypot(top.x - hook.x, top.y - hook.y);
  return (
    <g>
      {cordLen > 1 && top.y > hook.y ? <Stroke d={cordD} width={STRING_W - 2} color={C.violet} cap="round" /> : null}
      <g transform={`translate(${cx} ${cy + r}) scale(${xf.sx * k} ${xf.sy * k}) translate(0 ${-r})`}>
        <circle cx={0} cy={0} r={r - RING_W / 2} fill={C.warm} stroke={lit > 0 ? C.violet : C.violet200} strokeWidth={RING_W} />
        {lit > 0 ? <circle cx={0} cy={0} r={Math.max(0, r * lit)} fill={C.violet} /> : null}
      </g>
      {ring > 0 && ring < 1 ? (
        <circle cx={cx} cy={cy} r={r * (1.25 + 0.95 * ring)} fill="none" stroke={C.violet200} strokeWidth={4.5 * (1 - ring)} />
      ) : null}
    </g>
  );
};

// ------------------------------------------------------------------ copy

const HEAD_BASE = 1208;
const HEAD = { lines: ["Ramzan", "Mubarak."], x: SAFE.side - 6, baseline: HEAD_BASE };
const LABEL_BASE = snap(HEAD_BASE - 152 * 0.74 - 52);
const SUB = { text: ["From all of us at PurpleHat Events."], baseline: snap(HEAD_BASE + 160 + 96) };

const END_MOUNT = Math.min(TL.heroDepart, Math.floor(endCardTimes(TL.beats, FPS).strokesStart));

export const PheReel2027W10: React.FC<{ muted?: boolean; debug?: boolean | "force" }> = ({ muted = false, debug = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();

  const head = layoutText(HEAD.lines, "display", HEAD.x, HEAD.baseline, { stop: "dot" });
  const stop = head.stop ?? { x: 700, y: HEAD.baseline + 150, r: 9 };
  const sub = layoutText(SUB.text, "bodyL", SAFE.side, SUB.baseline);

  // ---- strings (drawn before lamps so cords hang in front)
  const strings: React.ReactNode[] = [];
  const lamps: React.ReactNode[] = [];
  for (let s = 0; s < STRINGS; s++) {
    const sway = swayOf(frame, s);
    const d = stringPath(s, sway);
    rangesOf(frame, s).forEach((range, j) => strings.push(<Stroke key={`s${s}-${j}`} d={d} range={range} width={STRING_W} color={C.violet} />));
    for (let i = 0; i < LAMPS; i++) {
      if (s === BLUE.s && i === BLUE.i) continue;
      lamps.push(<Lamp key={`l${s}-${i}`} frame={frame} s={s} i={i} sway={sway} />);
    }
  }

  // ---- the blue lamp: one object from the first frame to the logo's E dot
  const bs = BLUE.s, bu = lampU(BLUE.i);
  const bSway = swayOf(frame, bs);
  const bHook = stringPt(bs, bu, bSway);
  const bL = CORD[bs][BLUE.i];
  const th = prog(frame, TL.swayIn, 40, "pulse") * 0.05 * Math.sin((2 * Math.PI * (frame - TL.swayIn)) / (2.6 * FPS) + S[bs].phase + BLUE.i * 0.7);
  const bRest = { x: bHook.x + Math.sin(th) * (bL + BLUE_R), y: bHook.y + Math.cos(th) * (bL + BLUE_R), r: BLUE_R };
  let blue: React.ReactNode = null;
  let blueCord: React.ReactNode = null;
  let bTop: { x: number; y: number } | null = null;
  if (frame < TL.hopOff) {
    const fromPx = 220; // world px: with the close camera this puts the lamp in frame at frame 0
    const xf = dropLandAt(frame, TL.blueLand, fps, { fromPx, unit: BLUE_R / 12.75, h1: 14, e: 0.3 });
    // before the fall it hangs at the top of the shot; a small anticipation squash, then it lets go
    const pre = anticipation(frame, 8, 6, 0.14);
    const q = xf.o <= 0 ? { ...xf, y: -fromPx, o: 1, ...squash(pre) } : xf;
    // anticipation before the hop: a quick squash against the cord
    const ant = frame >= TL.hopOff - 5 ? 0.16 * Math.sin((Math.PI * (frame - (TL.hopOff - 5))) / 5) : 0;
    const qq = ant > 0 ? { ...q, ...squash(ant) } : q;
    blue = <Dot x={bRest.x} y={bRest.y} r={BLUE_R} xf={qq} color={C.blue} />;
    bTop = { x: bRest.x + q.x, y: bRest.y + q.y - BLUE_R * qq.sy };
  } else if (frame < END_MOUNT) {
    const m = matchDot(frame, fps, bRest, stop, TL.hopOff, TL.stopLand, 120);
    // alone on the page after the words drop away: one breath, 1 -> 1.25 -> 1 (sine-squared, rests at both ends)
    const pk = 1 + 0.25 * Math.sin(Math.PI * clamp01((frame - TL.stopPulse) / TL.stopPulseDur)) ** 2;
    const mxf = pk > 1 ? { ...m.xf, sx: m.xf.sx * pk, sy: m.xf.sy * pk } : m.xf;
    blue = <Dot x={m.x} y={m.y} r={m.r} xf={mxf} color={C.blue} />;
    bTop = { x: bRest.x, y: bRest.y - BLUE_R };
  }
  // its cord draws up from the lamp to the hook, and reels back up when the lamp leaves
  const cordUp = prog(frame, TL.cordUp, TL.cordDur, "pen");
  const cordAway = prog(frame, TL.hopOff, 9, "exit");
  if (bTop && cordUp > 0 && cordAway < 1) {
    const d = `M${bTop.x.toFixed(2)} ${bTop.y.toFixed(2)}L${bHook.x.toFixed(2)} ${bHook.y.toFixed(2)}`;
    blueCord = <Stroke d={d} range={[cordAway, cordUp]} width={STRING_W - 2} color={C.violet} />;
  }

  // ---- copy: rises through masks; the words drop away while their full stop leaps into the logo
  const exit = { start: TL.exitAt, stagger: 4, dur: 11, by: "line" as const, ease: "drop" as const, dir: "down" as const };

  // ---- camera (world -> screen) for the sky: pivot on the blue lamp's rest point
  const cam = camOf(frame);
  const pivot = { x: 540, y: 760 };
  const scr = { x: pivot.x, y: 880 + (pivot.y - 880) * cam.u };
  const camXf = `translate(${scr.x} ${scr.y}) scale(${cam.k}) translate(${-pivot.x} ${-pivot.y})`;
  const blueInCam = frame < TL.hopOff;

  return (
    <PheFrame ground="warm" debug={debug} html={muted ? null : <Html5Audio src={staticFile("purplehat/reels2027/w10/score.wav")} />}>
      <Crescent frame={frame} />
      <g transform={camXf}>
        {strings}
        {blueCord}
        {lamps}
        {blueInCam ? blue : null}
      </g>
      <Label
        text="Ramzan nights · Hyderabad"
        x={SAFE.side}
        baseline={LABEL_BASE}
        frame={frame}
        color={C.violet}
        reveal={{ start: TL.label, dur: 14 }}
        exit={{ start: TL.exitAt - 4, dur: 10, ease: "drop", dir: "down" }}
      />
      <TextBlock layout={head} frame={frame} color={C.violet} reveal={{ start: TL.line1, stagger: TL.line2 - TL.line1, dur: 16, by: "line" }} exit={exit} />
      <TextBlock layout={sub} frame={frame} color={C.ink} reveal={{ start: TL.sub, dur: 14, by: "line" }} exit={{ ...exit, start: TL.exitAt - 2 }} />
      {blueInCam ? null : blue}
      {frame >= END_MOUNT ? <EndCard frame={frame} fps={fps} beats={TL.beats} heroFrom={{ x: stop.x, y: stop.y, r: stop.r }} heroDepart={TL.heroDepart} /> : null}
    </PheFrame>
  );
};
