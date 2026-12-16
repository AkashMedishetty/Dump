/**
 * PheReel2027W01: "2027. Standby... GO." (PhE reels 2027, week 1, Moments). 1080 x 1920, 30 fps, 14 s, 120 bpm.
 *
 * One Electric Blue dot carries the film. It is the full stop of "Standby." and blinks like a show caller's cue
 * light; on the call it swells into the full stop of "Go.", launches, and stamps the year one digit per beat,
 * always landing where the full stop would be, so its fourth contact is the full stop of "2027." Fifty-two small
 * dots (the Fridays) run out under the year, the line rises, then everything drops away and the full stop leaps up
 * to become the logo's E dot.
 *
 * Warm White ground throughout, flat colour, Violet type, one accent dot (plus the logo's own three).
 * Timing lives in ./timeline.ts (shared with the score). `cover` renders the grid cover (reel-cover template p.58).
 */
import React from "react";
import { Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import {
  C,

  Dot,
  EASE,
  EndCard,
  Label,
  PheFrame,
  PheLogo,
  REST,
  SAFE,
  TextBlock,
  ToggleField,
  anticipation,
  clamp01,
  contactSquash,
  endCardTimes,
  hopPx,
  layoutText,
  lerp,
  measure,
  placeLogo,
  prog,
  restPose,
  settle,
  snap,
  squash,
  usePheFont,
  FONT_STACK,
  type DotXf,
  type EaseName,
  type TypeSpec,
} from "../../../phe";
import { TL } from "./timeline";

export { DURATION as PHE_REEL_2027_W01_FRAMES, FPS as PHE_REEL_2027_W01_FPS } from "./timeline";

const RIGHT = 1080 - SAFE.side; // 990
/** the one baseline every word of the film sits on */
const BASE = 968;
const HEADER_BASE = 300;
const DIGITS = ["2", "0", "2", "7"];
const BIG_TRACK = -0.045;
const STANDBY_SPEC: TypeSpec = { size: 184, lh: 192, weight: 500, tracking: -0.035 };

/** the year's size: "2027." (with the dot as its full stop) spans the grid, margin to margin */
function bigSpec(): TypeSpec {
  const probe: TypeSpec = { size: 100, lh: 100, weight: 500, tracking: BIG_TRACK };
  // width of "2027" + the full-stop slot, per px of size (layoutText's stop: 0.035 em gap + 2 r, r = 0.062 em)
  const perPx = (measure(DIGITS.join(""), probe) - BIG_TRACK * 100) / 100 + 0.035 + 0.124;
  const size = Math.floor((RIGHT - SAFE.side) / (perPx - 0.03)); // the -0.03 em is the optical left overhang
  return { size, lh: size, weight: 500, tracking: BIG_TRACK };
}

type G = { x: number; y: number; r: number };

/**
 * Figures (no descenders) on a baseline, clipped AT the baseline: they rise out of it and sink back into it, so
 * nothing ever shows below the line. rise 1 = hidden below, 0 = at rest, negative = overshoot above rest.
 */
let clipN = 0;
const BaselineRun: React.FC<{ text: string; x: number; y: number; s: TypeSpec; rise: number; color?: string }> = ({ text, x, y, s, rise, color = C.violet }) => {
  const [id] = React.useState(() => `w01-base-${++clipN}`);
  if (rise >= 1) return null;
  const depth = s.size * 0.8;
  return (
    <g>
      <defs>
        <clipPath id={id}>
          {/* the line sits just under the round figures' overshoot (0, o, G dip ~1.5% of the size below the baseline) */}
          <rect x={x - s.size * 0.1} y={y - s.size * 1.05} width={s.size * 3} height={s.size * 1.072} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>
        <text x={x} y={y + rise * depth} fill={color} fontFamily={FONT_STACK} fontWeight={s.weight} fontSize={s.size} letterSpacing={`${s.tracking}em`} style={{ fontKerning: "normal" }}>
          {text}
        </text>
      </g>
    </g>
  );
};
/** rise for a baseline run: in (start, dur, ease) then out (start, dur) */
const riseOf = (frame: number, inn: [number, number, EaseName] | null, out: [number, number, EaseName] | null) => {
  let r = inn ? 1 - prog(frame, inn[0], inn[1], inn[2]) : 0;
  if (out) {
    const e = prog(frame, out[0], out[1], out[2]);
    if (e > 0) r = e;
  }
  return r;
};

/** where everything sits (needs the font for real metrics) */
function computeLayout() {
  const S = bigSpec();
  const x0 = SAFE.side - 0.03 * S.size; // optical: pull the big figures onto the margin
  const r = S.size * 0.062;
  const digitX: number[] = [];
  const stops: G[] = [];
  let x = x0;
  DIGITS.forEach((d) => {
    digitX.push(x);
    const adv = measure(d, S);
    const end = x + adv - S.tracking * S.size;
    stops.push({ x: end + S.size * 0.035 + r, y: BASE - r, r });
    x += adv;
  });
  // the "7" leans away at its foot: kern the final full stop in (optical)
  stops[3] = { ...stops[3], x: stops[3].x - S.size * 0.045 };
  const standby = layoutText(["Standby."], STANDBY_SPEC, SAFE.side - 0.035 * STANDBY_SPEC.size, BASE, { stop: "dot" });
  const go = layoutText(["Go."], S, x0, BASE, { stop: "dot" });
  if (go.stop) go.stop = { ...go.stop, x: go.stop.x - S.size * 0.01 };
  // the 52 Fridays: a row of small dots under the year, the last one under the full stop
  const ruleY = BASE + 76;
  const rr = 5.5;
  const ruleX0 = SAFE.side + rr;
  const ruleX1 = stops[3].x;
  const line = layoutText(["Fifty-two Fridays.", "Every one called."], "h2", SAFE.side - 2, snap(ruleY + 132));
  return { S, x0, digitX, stops, standby, go, ruleY, rr, ruleX0, ruleX1, line };
}

/** a ballistic hop A -> B (f0..f1), with stretch in flight, then a squash on contact held `hold` frames, then settle */
function hopTo(frame: number, fps: number, a: G, b: G, f0: number, f1: number, apex: number): G & { xf: DotXf } {
  if (frame < f1) {
    const m = hopPx(frame, f0, f1, a.x, a.y, b.x, b.y, apex, fps);
    const u = clamp01((frame - f0) / (f1 - f0));
    const r = lerp(a.r, b.r, u * u * (3 - 2 * u));
    return { x: m.x, y: m.y, r, xf: { ...REST, sx: m.sx, sy: m.sy } };
  }
  const q = 0.34 * contactSquash(frame, f1, 4) + 0.3 * settle(frame, f1 + 4, fps);
  return { ...b, xf: { ...REST, ...squash(q) } };
}

/** cue-light pulse: 1 -> 1.32 -> 1 over 10 frames, sine (guidelines' pulse) */
const pulse = (frame: number, at: number, dur = 10, amp = 0.32) => {
  const u = (frame - at) / dur;
  return u >= 0 && u <= 1 ? 1 + amp * Math.sin(Math.PI * EASE.pulse(u)) : 1;
};

export const PheReel2027W01: React.FC<{ muted?: boolean; debug?: boolean | "force"; cover?: boolean }> = ({ muted = false, debug = false, cover = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();
  if (cover) return <Cover debug={debug} />;

  const L = computeLayout();
  const { stops } = L;
  const sbStop = L.standby.stop ?? { x: 640, y: BASE - 9, r: 9 };
  const goStop = L.go.stop ?? stops[0];
  const T = endCardTimes(TL.beats, fps);
  const END_MOUNT = Math.min(TL.heroDepart, Math.floor(T.strokesStart));

  // ------------------------------------------------------------ the hero dot (one object, every scene)
  let hero: React.ReactNode = null;
  if (frame < TL.swapAt) {
    // the cue light: sits as the full stop of "Standby.", blinks (pulses about its centre) on B1 and B2
    const k = TL.pulses.reduce((acc, f) => acc * pulse(frame, f - 5), 1);
    hero = <Dot x={sbStop.x} y={sbStop.y} r={sbStop.r} anchor="center" xf={{ sx: k, sy: k }} />;
  } else if (frame < TL.goAt) {
    // the call: the full stop slides along the baseline into "Go." and swells to its size; stretches as it travels
    const u = prog(frame, TL.swapAt, TL.goAt - TL.swapAt, "travel");
    const r = lerp(sbStop.r, goStop.r, prog(frame, TL.swapAt + 2, TL.goAt - TL.swapAt - 2, "overshoot"));
    const v = Math.sin(Math.PI * clamp01((frame - TL.swapAt) / (TL.goAt - TL.swapAt)));
    hero = <Dot x={lerp(sbStop.x, goStop.x, u)} y={BASE - r} r={r} xf={{ sx: 1 + 0.35 * v, sy: 1 - 0.18 * v }} />;
  } else if (frame < TL.launch) {
    // lands in place (squash + jelly), then gathers itself (anticipation squash) before the launch
    const q = 0.3 * contactSquash(frame, TL.goAt, 4) + 0.28 * settle(frame, TL.goAt + 4, fps) + anticipation(frame, TL.launch, 6, 0.22);
    hero = <Dot x={goStop.x} y={goStop.y} r={goStop.r} xf={squash(q)} />;
  } else if (frame < END_MOUNT) {
    // launch, then four contacts on the baseline: each lands where the full stop of the year-so-far would be
    const legs: Array<[G, G, number, number, number]> = [
      [goStop, stops[0], TL.launch, TL.stamps[0], 250],
      [stops[0], stops[1], TL.stamps[0] + TL.hold, TL.stamps[1], 190],
      [stops[1], stops[2], TL.stamps[1] + TL.hold, TL.stamps[2], 190],
      [stops[2], stops[3], TL.stamps[2] + TL.hold, TL.stamps[3], 190],
    ];
    let leg = legs[0];
    for (const l of legs) if (frame >= l[2]) leg = l;
    const m = hopTo(frame, fps, leg[0], leg[1], leg[2], leg[3], leg[4]);
    // while the line holds, the full stop breathes twice (a live moment)
    const k = TL.breaths.reduce((acc, f) => acc * pulse(frame, f, 14, 0.16), 1);
    const xf = k !== 1 ? { ...m.xf, sx: m.xf.sx * k, sy: m.xf.sy * k } : m.xf;
    hero = <Dot x={m.x} y={m.y} r={m.r} xf={xf} />;
  }

  // ------------------------------------------------------------ type
  const header = (
    <g>
      <Label text="Moments" x={SAFE.side} baseline={HEADER_BASE} frame={frame} exit={{ start: TL.exitAt, dur: 10, dir: "up" }} />
      <Label text="Week 01 of 52" x={RIGHT} anchor="end" baseline={HEADER_BASE} frame={frame} exit={{ start: TL.exitAt + 2, dur: 10, dir: "up" }} />
    </g>
  );

  const standby = (
    <TextBlock layout={L.standby} frame={frame} exit={{ start: TL.swapAt - 4, dur: 7, ease: "drop", dir: "up" }} />
  );
  // "Go." rises out of the baseline on the call and sinks back into it just before the dot leaves
  const go = (
    <BaselineRun text={L.go.lines[0]} x={L.go.x} y={BASE} s={L.S} rise={riseOf(frame, [TL.swapAt + 3, 10, "overshoot"], [TL.launch - 7, 8, "drop"])} />
  );
  // each contact stamps a figure up out of the baseline (already half up on the contact frame)
  const digits = DIGITS.map((d, i) => (
    <BaselineRun key={i} text={d} x={L.digitX[i]} y={BASE} s={L.S} rise={riseOf(frame, [TL.stamps[i] - 2, 9, "overshoot"], [TL.exitAt + 4 + i * 2, 9, "drop"])} />
  ));

  // ------------------------------------------------------------ the 52 Fridays
  const rule: React.ReactNode[] = [];
  for (let j = 0; j < 52; j++) {
    const x = lerp(L.ruleX0, L.ruleX1, j / 51);
    const a = prog(frame, TL.ruleAt + j * TL.ruleStep, 9, "overshoot");
    const e = prog(frame, TL.exitAt + 2 + j * 0.22, 7, "exit"); // the Fridays fold away toward the full stop
    const s = a * (1 - e);
    if (s > 0.01) rule.push(<circle key={j} cx={x} cy={L.ruleY} r={L.rr * s} fill={C.violet} />);
  }

  const line = (
    <TextBlock
      layout={L.line}
      frame={frame}
      reveal={{ start: TL.line1, stagger: TL.line2 - TL.line1, dur: 15, by: "line" }}
      exit={{ start: TL.exitAt, stagger: 3, dur: 10, ease: "drop", dir: "down", by: "line" }}
    />
  );

  return (
    <PheFrame ground="warm" debug={debug} html={muted ? null : <Html5Audio src={staticFile("phe/reels2027/w01.wav")} />}>
      {frame < TL.exitAt + 16 ? header : null}
      {frame < TL.swapAt + 10 ? standby : null}
      {frame >= TL.swapAt && frame < TL.launch + 12 ? go : null}
      {frame >= TL.stamps[0] - 2 && frame < TL.exitAt + 20 ? digits : null}
      {rule}
      {frame >= TL.line1 && frame < TL.exitAt + 20 ? line : null}
      {hero}
      {frame >= END_MOUNT ? (
        <EndCard frame={frame} fps={fps} beats={TL.beats} heroFrom={stops[3]} heroDepart={TL.heroDepart} />
      ) : null}
    </PheFrame>
  );
};

// ------------------------------------------------------------------ grid cover (guidelines p.58, reel-cover template A)

const Cover: React.FC<{ debug?: boolean | "force" }> = ({ debug }) => {
  usePheFont();
  const big: TypeSpec = { size: 400, lh: 400, weight: 500, tracking: -0.04 };
  const num = layoutText(["01"], big, SAFE.side - 0.03 * big.size, 744);
  // tracker: 52 Fridays in two rows of 26; this week is the accent, the rest are still to come (outline)
  const rows = 2, perRow = 26, trR = 6, curR = 11;
  const tx0 = SAFE.side + curR, tx1 = RIGHT - trR, ty0 = 846, tdy = 40;
  const tracker: React.ReactNode[] = [];
  for (let i = 0; i < rows * perRow; i++) {
    const r = Math.floor(i / perRow), c = i % perRow;
    const x = lerp(tx0, tx1, c / (perRow - 1)), y = ty0 + r * tdy;
    tracker.push(
      i === 0 ? <circle key={i} cx={x} cy={y} r={curR} fill={C.blue} /> : <circle key={i} cx={x} cy={y} r={trR - 1.25} fill="none" stroke={C.violet} strokeWidth={2.5} />,
    );
  }
  const title = layoutText(["2027. Standby…", "Go."], "h1", SAFE.side - 4, 1030);
  const mark = placeLogo("mark", { width: 176, left: SAFE.side, top: 1500 });
  const markBox = { x: 0, y: 1440, w: 1080, h: 200 };
  return (
    <PheFrame ground="warm" debug={debug}>
      <ToggleField x={0} y={0} w={1080} h={246} u={66} accent={false} seed={11} exclude={[]} />
      <ToggleField x={0} y={1700} w={1080} h={220} u={66} accent={false} seed={5} exclude={[markBox]} />
      <Label text="Moments" x={SAFE.side} baseline={368} frame={0} />
      <Label text="Week 01 of 52" x={RIGHT} anchor="end" baseline={368} frame={0} />
      <TextBlock layout={num} frame={0} />
      {tracker}
      <TextBlock layout={title} frame={0} />
      <PheLogo place={mark} pose={restPose()} />
      <CoverFoot />
    </PheFrame>
  );
};

const CoverFoot: React.FC = () => {
  const s: TypeSpec = { size: 32, lh: 40, weight: 400, tracking: 0 };
  const t = "New every Friday";
  const w = measure(t, s);
  return (
    <text x={RIGHT - w} y={1562} fill={C.ink} fontFamily="PheSans, 'DM Sans', sans-serif" fontSize={s.size} fontWeight={s.weight}>
      {t}
    </text>
  );
};


