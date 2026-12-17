/**
 * PheHook-walkie-decoder "Walkie-Talkie Decoder". 1080x1920, 30 fps, ~17.8 s, Warm White ground.
 *
 * Subtitles for crew radio: what was said (violet) versus what it means (Electric Blue, with a blue strike through
 * the radio line). Hook: static burst, "Copy that." fills the frame, "(it is absolutely not copied)" snaps in.
 * Five decoded lines cut on radio beeps, each cut a little faster; "Doors in five." is the one line the decoder lets
 * through. A beat of silence, then the camera pushes into the radio and dollies out: the walkie is in a crew member's
 * hand at the edge of a lit ballroom of calm delegates. "They never hear the radio. That's the job." The walkie's
 * LED (the one blue dot) leaps out and becomes the logo's E dot on the end card.
 *
 * Timing: ./timeline.json (shared with ./score.py, which writes the sound). Drawing: ./world.tsx. PhE kit read-only.
 */
import React from "react";
import { Easing, Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../../../phe/tokens";
import { PheFrame, SAFE } from "../../../phe/Layout";
import { Stroke, linePath } from "../../../phe/Stroke";
import { Label, TextBlock, layoutText, measure, usePheFont, wrap, type TextLayout, type TypeSpec } from "../../../phe/Type";
import { EndCard } from "../../../phe/EndCard";
import { EASE, clamp01, keys, lerp, prog } from "../../../phe/motion";
import { Ballroom, CrewArm, CrewBody, HELD, WALKIE, Walkie } from "./world";
import TL from "./timeline.json";

export const WD_FRAMES = TL.duration;
export const WD_FPS = TL.fps;

// ------------------------------------------------------------------ helpers

const rnd = (seed: number) => {
  let t = (seed + 0x6d2b79f5) | 0;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const pulse = (f: number, t0: number, dur: number) => (f >= t0 && f <= t0 + dur ? Math.sin((Math.PI * (f - t0)) / dur) : 0);
/** speed-ramped dolly: quick out of the gate, long feathered landing */
const DOLLY = Easing.bezier(0.55, 0, 0.12, 1);
/** push-in: eases in, hits hard */
const PUSH = Easing.bezier(0.7, 0, 0.9, 0.6);

const saidSpec = (size: number): TypeSpec => ({ size, lh: Math.round(size * 0.98), weight: 500, tracking: -0.035 });
const meantSpec = (size: number): TypeSpec => ({ size, lh: Math.round(size * 1.06), weight: 500, tracking: -0.025 });
const subSpec: TypeSpec = { size: 84, lh: 96, weight: 500, tracking: -0.02 };

const MAX_W = 860;
/** tallest pair block: keeps clear of the header (bottom ~450) and the bottom safe line (1500) */
const MAX_H = 900;
function fit(text: string, mk: (s: number) => TypeSpec, sizes: number[], maxLines: number) {
  for (const s of sizes) {
    const sp = mk(s);
    const lines = wrap(text, sp, MAX_W);
    if (lines.length <= maxLines && lines.every((l) => measure(l, sp) <= MAX_W)) return { spec: sp, lines };
  }
  const sp = mk(sizes[sizes.length - 1]);
  return { spec: sp, lines: wrap(text, sp, MAX_W) };
}

// ------------------------------------------------------------------ segments

type Gag = "none" | "emph" | "tremble" | "vanish" | "scatter" | "doors" | "hook";
interface Seg {
  start: number;
  end: number;
  said: string;
  meant: string;
  strikeAt: number;
  meantAt: number;
  gag: Gag;
  emph?: number;
  /** arrival direction of the whip (unit vector the content comes from) and exit direction */
  from: [number, number];
  to: [number, number];
  rot: number;
  push: number;
}

const LINES = TL.lines;
const D = TL.doors;
const P = TL.pull;
const SEGS: Seg[] = (() => {
  const out: Seg[] = [];
  out.push({ start: 0, end: LINES[0].cut, said: "Copy that.", meant: "(it is absolutely not copied)", strikeAt: TL.hook.strike, meantAt: TL.hook.sub, gag: "hook", from: [0, 0], to: [0, -1], rot: 0, push: 0.03 });
  const from: [number, number][] = [[0, 1], [1, 0], [0, 1], [-1, 0], [0, 1]];
  const to: [number, number][] = [[-1, 0], [0, -1], [1, 0], [0, -1], [0, -1]];
  const rot = [-1.2, 1.0, -0.9, 1.1, -1.3];
  LINES.forEach((l, i) => {
    const end = i + 1 < LINES.length ? LINES[i + 1].cut : D.cut;
    const len = end - l.cut;
    const s = l.cut + Math.max(10, Math.round(0.27 * len));
    out.push({ start: l.cut, end, said: l.said, meant: l.meant, strikeAt: s, meantAt: s + 3, gag: l.gag as Gag, emph: (l as { emph?: number }).emph, from: from[i], to: to[i], rot: rot[i], push: 0.03 + 0.012 * i });
  });
  out.push({ start: D.cut, end: P.exit + 12, said: D.said, meant: D.meant, strikeAt: D.strikeTry, meantAt: D.meant_at, gag: "doors", from: [0, 1], to: [0, 0], rot: 0, push: 0.025 });
  return out;
})();
/** transmissions (walkie pulses): one per segment */
const TX = SEGS.map((s) => s.start);

const CY = 990; // optical centre of the pair, between the header and the bottom safe line

function pairLayout(seg: Seg) {
  if (seg.gag === "hook") {
    const lines = ["Copy", "that."];
    const s0 = 380;
    const sp = saidSpec(Math.min(s0, ...lines.map((l) => (s0 * MAX_W) / measure(l, saidSpec(s0)))));
    const subLines = ["(it is absolutely", "not copied)"];
    const total = sp.lh * 2 + 30 + subSpec.lh * 2;
    const top = CY - total / 2;
    const said = layoutText(lines, sp, SAFE.side, top + sp.size * 0.74);
    const meant = layoutText(subLines, subSpec, SAFE.side + 8, said.baselines[1] + 30 + subSpec.size * 1.1);
    return { said, meant, extra: null as TextLayout | null };
  }
  const gap = 56;
  const extraH = seg.gag === "doors" ? subSpec.lh + 28 : 0;
  const SAID = [300, 280, 260, 240, 220, 200, 184, 168, 152, 140];
  let a = fit(seg.said, saidSpec, SAID, 3);
  let b = fit(seg.meant, meantSpec, [170, 156, 144, 132, 120, 108, 96], 2);
  let total = 0;
  for (let k = SAID.indexOf(a.spec.size); k < SAID.length; k++) {
    a = fit(seg.said, saidSpec, SAID.slice(k), 3);
    b = fit(seg.meant, meantSpec, [170, 156, 144, 132, 120, 108, 96].filter((v) => v === 96 || v <= a.spec.size * 0.75), 2);
    total = a.lines.length * a.spec.lh + gap + b.lines.length * b.spec.lh + extraH;
    if (total <= MAX_H) break;
  }
  const top = CY - total / 2;
  const said = layoutText(a.lines, a.spec, SAFE.side, top + a.spec.size * 0.74);
  const meant = layoutText(b.lines, b.spec, SAFE.side + 4, said.baselines[said.baselines.length - 1] + gap + b.spec.size * 0.95);
  const extra = seg.gag === "doors" ? layoutText(["(that one\u2019s true)"], subSpec, SAFE.side + 6, meant.baselines[meant.baselines.length - 1] + 28 + subSpec.size) : null;
  return { said, meant, extra };
}

// ------------------------------------------------------------------ word rendering (masked, per-word control)

interface WordFx { rise: number; dx?: number; dy?: number; s?: number }
const Word: React.FC<{ id: string; text: string; x: number; y: number; w: number; sp: TypeSpec; color: string; fx: WordFx }> = ({ id, text, x, y, w, sp, color, fx }) => {
  if (Math.abs(fx.rise) >= 1) return null;
  const bandTop = y - sp.size * 0.98, bandH = sp.size * 1.3;
  const dx = fx.dx ?? 0, dy = fx.dy ?? 0, s = fx.s ?? 1;
  return (
    <g transform={`translate(${dx} ${dy})`}>
      <defs>
        <clipPath id={id}>
          <rect x={x - sp.size * 0.12} y={bandTop} width={w + sp.size * 0.3} height={bandH} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>
        <text
          x={x}
          y={y + fx.rise * bandH}
          fill={color}
          fontFamily="PheSans, 'DM Sans', Arial, sans-serif"
          fontWeight={sp.weight}
          fontSize={sp.size}
          letterSpacing={`${sp.tracking}em`}
          transform={s !== 1 ? `translate(${x + w / 2} ${y - sp.size * 0.36}) scale(${s}) translate(${-x - w / 2} ${-y + sp.size * 0.36})` : undefined}
          style={{ fontKerning: "normal" }}
        >
          {text}
        </text>
      </g>
    </g>
  );
};

const Words: React.FC<{ id: string; layout: TextLayout; color: string; fx: (i: number, n: number) => WordFx }> = ({ id, layout, color, fx }) => (
  <g>
    {layout.words.map((w) => (
      <Word key={w.index} id={`${id}-${w.index}`} text={w.text} x={w.x} y={layout.baselines[w.line]} w={w.w} sp={layout.spec} color={color} fx={fx(w.index, layout.words.length)} />
    ))}
  </g>
);

// ------------------------------------------------------------------ static (flat bars, the radio keying up)

const Static: React.FC<{ frame: number; amount: number; y0?: number; y1?: number }> = ({ frame, amount, y0 = 0, y1 = 1920 }) => {
  if (amount <= 0) return null;
  const n = Math.round(46 * amount);
  const els: React.ReactNode[] = [];
  for (let i = 0; i < n; i++) {
    const r = (k: number) => rnd(frame * 977 + i * 31 + k);
    const y = y0 + r(1) * (y1 - y0);
    const h = 3 + Math.floor(r(2) * 4) * 5;
    const w = 30 + r(3) * 520;
    const x = -60 + r(4) * 1140 - w / 2;
    els.push(<rect key={i} x={x} y={y} width={w} height={h} fill={r(5) < 0.62 ? C.violet : C.violet200} />);
  }
  return <g>{els}</g>;
};

/** horizontal slice glitch: content repeated in bands, each band offset */
const Glitch: React.FC<{ frame: number; amount: number; id: string; children: React.ReactNode }> = ({ frame, amount, id, children }) => {
  if (amount <= 0) return <>{children}</>;
  const bands = 9;
  const ys = Array.from({ length: bands + 1 }, (_, i) => (i === 0 ? 0 : i === bands ? 1920 : 380 + (i / bands) * 1100 + (rnd(frame * 13 + i) - 0.5) * 90));
  return (
    <g>
      {ys.slice(0, -1).map((y, i) => {
        const dx = (rnd(frame * 71 + i * 5) - 0.5) * 2 * 90 * amount * (rnd(frame + i * 3) < 0.6 ? 1 : 0.15);
        return (
          <g key={i}>
            <defs>
              <clipPath id={`${id}-g${i}`}>
                <rect x={-200} y={y} width={1480} height={ys[i + 1] - y} />
              </clipPath>
            </defs>
            <g clipPath={`url(#${id}-g${i})`}>
              <g transform={`translate(${dx} 0)`}>{children}</g>
            </g>
          </g>
        );
      })}
    </g>
  );
};

// ------------------------------------------------------------------ waveform (the decoder listening)

const Waveform: React.FC<{ frame: number; amp: number; out: number }> = ({ frame, amp, out }) => {
  const n = 22, bw = 9, gap = 7.5, x0 = 990 - n * (bw + gap) + gap, cy = 382;
  return (
    <g>
      {Array.from({ length: n }, (_, i) => {
        const env = Math.sin((Math.PI * (i + 0.5)) / n) ** 0.7;
        const nz = 0.35 + 0.65 * rnd(Math.floor(frame / 1) * 53 + i * 7);
        const h = Math.max(0, (bw + amp * 74 * env * nz) * (1 - out));
        if (h <= 0.5) return null;
        return <rect key={i} x={x0 + i * (bw + gap)} y={cy - h / 2} width={bw} height={h} rx={bw / 2} fill={C.violet} />;
      })}
    </g>
  );
};

// ------------------------------------------------------------------ one decoded pair

const Pair: React.FC<{ seg: Seg; idx: number; frame: number }> = ({ seg, idx, frame: f }) => {
  const L = pairLayout(seg);
  const id = `wd${idx}`;
  const hook = seg.gag === "hook";
  // said: slams in word by word (the hook is already there on frame 0)
  const saidFx = (i: number): WordFx => {
    if (hook) {
      const r = 1 - prog(f, -3 + i * 2, 6, "enter");
      return { rise: r * 0.6 };
    }
    return { rise: 1 - prog(f, seg.start - 2 + i * 1.5, 6, "enter") };
  };
  // meant: per-line gag
  const meantFx = (i: number, n: number): WordFx => {
    let delay = i * 2;
    if (seg.gag === "emph" && i === seg.emph) delay += 4;
    const t0 = seg.meantAt + delay;
    let rise = 1 - prog(f, t0, 7, "enter");
    let s = 1;
    let dx = 0, dy = 0;
    if (seg.gag === "emph" && i === seg.emph) s = 1 + 0.22 * (1 - prog(f, t0, 9, "overshoot"));
    if (seg.gag === "tremble" && f > t0) {
      dx = 3.2 * Math.sin(f * 2.7 + i * 1.9);
      dy = 2.4 * Math.sin(f * 3.9 + i);
    }
    if (seg.gag === "vanish" && i === n - 1 && f >= seg.end - 10) {
      s = Math.max(0, 1 - prog(f, seg.end - 10, 6, "anticipate"));
      if (s <= 0.01) rise = 1;
    }
    if (seg.gag === "scatter") {
      const u = 1 - prog(f, seg.meantAt + i, 10, "overshoot");
      dx = [-260, 220, -160][i % 3] * u;
      dy = [90, -120, 60][i % 3] * u;
      rise = f < seg.meantAt + i ? 1 : 0;
    }
    if (hook) {
      // the subtitle snaps down into place from above, with a small bounce
      const u = prog(f, seg.meantAt, 8, "overshoot");
      return { rise: f < seg.meantAt ? 1 : 0, dy: -60 * (1 - u) };
    }
    return { rise, s, dx, dy };
  };
  // the strike through the radio line (blue, the decoder's pen)
  const strikes: React.ReactNode[] = [];
  const nL = L.said.lines.length;
  L.said.lines.forEach((_, j) => {
    const sp = L.said.spec;
    const x0 = L.said.x - sp.size * 0.03;
    const x1 = L.said.x + L.said.lineWidths[j] - sp.tracking * sp.size + sp.size * 0.03;
    const y = L.said.baselines[j] - sp.size * 0.3;
    let p: number;
    if (seg.gag === "doors") {
      p = keys(f, [[D.strikeTry, 0], [D.strikePeak, 0.42, "pen"], [D.strikePeak + 2, 0.42], [D.strikeBack, 0, "arrive"]]);
    } else {
      const per = (hook ? 7 : 6) / nL;
      p = prog(f, seg.strikeAt + j * per, per, "pen");
    }
    if (p > 0) strikes.push(<Stroke key={j} d={linePath(x0, y, x1, y)} draw={p} width={Math.max(10, sp.size * 0.075)} color={C.blue} />);
  });
  const exitRise = (base: WordFx, i: number): WordFx => {
    if (seg.gag !== "doors") return base;
    const e = prog(f, P.exit + i * 0.7, 7, "exit");
    return e > 0 ? { ...base, rise: -e } : base;
  };
  return (
    <g>
      <Words id={`${id}s`} layout={L.said} color={C.violet} fx={(i) => exitRise(saidFx(i), i)} />
      {strikes}
      <Words id={`${id}m`} layout={L.meant} color={C.blue} fx={(i, n) => exitRise(meantFx(i, n), i + 3)} />
      {L.extra ? (
        <Words
          id={`${id}x`}
          layout={L.extra}
          color={C.blue}
          fx={(i) => {
            const u = prog(f, D.shrug + i * 1.5, 8, "overshoot");
            return exitRise({ rise: f < D.shrug + i * 1.5 ? 1 : 0, dy: 22 * (1 - u) }, i + 6);
          }}
        />
      ) : null}
    </g>
  );
};

// ------------------------------------------------------------------ camera for the decoder (per segment)

function segCam(seg: Seg, f: number) {
  const arrive = 1 - prog(f, seg.start, 8, "arrive");
  const ex = seg.gag === "doors" ? 0 : EASE.exit(clamp01((f - (seg.end - 3)) / 3));
  const fRun = seg.gag === "doors" ? Math.min(f, D.silence) : f;
  const z = 1 + 0.06 * arrive + seg.push * EASE.pulse(clamp01((fRun - seg.start) / (seg.end - seg.start)));
  const dx = seg.from[0] * 170 * arrive + seg.to[0] * 150 * ex;
  const dy = seg.from[1] * 170 * arrive + seg.to[1] * 150 * ex;
  const rot = seg.rot * (0.6 + 0.4 * prog(f, seg.start, 10, "arrive"));
  return `translate(${dx} ${dy}) translate(540 ${CY}) rotate(${rot}) scale(${z}) translate(-540 ${-CY})`;
}

// ------------------------------------------------------------------ walkie camera (header -> push -> dolly out)

const HDR = { x: 134, y: 376, k: 1.45 };
const PUSHED = { x: 540, y: 1030, k: 6.6 };
/** final framing: the world sits a little lower so the payoff line has room above the truss */
const FINAL = { x: HELD.x, y: HELD.y + 64, k: HELD.k };

function walkieCam(f: number) {
  // screen position + scale of the walkie, and a roll in degrees
  if (f <= P.push) return { x: HDR.x, y: HDR.y, k: HDR.k, rot: 0 };
  if (f <= P.pushEnd) {
    const u = PUSH(clamp01((f - P.push) / (P.pushEnd - P.push)));
    return { x: lerp(HDR.x, PUSHED.x, u), y: lerp(HDR.y, PUSHED.y, u), k: Math.exp(lerp(Math.log(HDR.k), Math.log(PUSHED.k), u)), rot: 0 };
  }
  const u = DOLLY(clamp01((f - P.dolly) / (P.dollyEnd - P.dolly)));
  return { x: lerp(PUSHED.x, FINAL.x, u), y: lerp(PUSHED.y, FINAL.y, u), k: Math.exp(lerp(Math.log(PUSHED.k), Math.log(FINAL.k), u)), rot: 6 * (1 - u) };
}

// ------------------------------------------------------------------ composition

export const WalkieDecoder: React.FC<{ muted?: boolean; debug?: boolean | "force" }> = ({ muted = false, debug = false }) => {
  usePheFont();
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();

  // which decoder segment is live
  const segIdx = SEGS.findIndex((s) => f >= s.start && f < s.end);
  const seg = segIdx >= 0 ? SEGS[segIdx] : null;

  // walkie transmit state
  const txI = TX.reduce((acc, t, i) => (f >= t ? i : acc), 0);
  const tx = TX[txI];
  const sSeg = SEGS[txI];
  const ledOn = f < D.silence ? f >= tx && f < (sSeg.gag === "doors" ? D.meant_at + 4 : sSeg.strikeAt + 2) : f >= P.grab;
  const press = f < D.silence ? pulse(f, tx, 6) : pulse(f, P.grab + 6, 6);
  const arcs = f < D.silence ? clamp01((f - tx) / 18) : f >= P.dollyEnd - 6 && f < P.headExit ? clamp01((f - (P.dollyEnd - 6)) / 22) : 0;
  const txEnd = sSeg.gag === "doors" ? D.meant_at : sSeg.strikeAt + 2;
  const amp = f < D.silence ? prog(f, tx, 2, "arrive") * (1 - prog(f, txEnd, 5, "arrive")) : 0;
  const tilt = keys(f, [[D.shrug, 0], [D.shrug + 3, -10, "arrive"], [D.shrug + 6, 8, "travel"], [D.shrug + 9, -4, "travel"], [D.shrug + 12, 0, "arrive"]]);

  // cut glitches: static flicker on every cut (and the opening burst)
  let stat = 0, glitch = 0;
  if (f < 7) {
    stat = [1, 0.95, 0.8, 0.55, 0.3, 0.12, 0.05][f];
    glitch = [1, 0.85, 0.6, 0.3, 0.12, 0, 0][f];
  }
  if (f === 9) glitch = 0.25;
  for (const t of TX.slice(1)) {
    const d = f - t;
    if (d === -1) (stat = Math.max(stat, 0.35)), (glitch = Math.max(glitch, 0.35));
    if (d === 0) (stat = Math.max(stat, 0.45)), (glitch = Math.max(glitch, 0.5));
    if (d === 1) (stat = Math.max(stat, 0.25)), (glitch = Math.max(glitch, 0.2));
  }

  const wc = walkieCam(f);
  const z = wc.k / HELD.k;
  const worldT = `translate(${wc.x} ${wc.y}) rotate(${wc.rot}) scale(${z}) translate(${-HELD.x} ${-HELD.y})`;
  const showWorld = f >= P.pushEnd;
  const armDy = keys(f, [[P.grab, 230], [P.grab + 9, 0, "overshoot"]]);
  const sink = 1750 * EASE.drop(clamp01((f - P.sink) / 12));
  const ledGone = f >= TL.end.heroDepart;
  const lamps = prog(f, P.dolly + 14, 22, "arrive");

  const ledGeom = { x: FINAL.x + WALKIE.led.x * FINAL.k, y: FINAL.y + WALKIE.led.y * FINAL.k, r: WALKIE.led.r * FINAL.k };

  const payoff: TypeSpec = { size: 124, lh: 128, weight: 500, tracking: -0.03 };
  const head = layoutText(["They never hear", "the radio."], payoff, SAFE.side, 352);
  const job = layoutText(["That\u2019s the job."], payoff, SAFE.side, 352 + 2 * 128);

  return (
    <PheFrame ground="warm" debug={debug} html={muted ? null : <Html5Audio src={staticFile("phe/hooks/walkie-decoder/walkie-decoder.wav")} />}>
      {/* the decoder */}
      {seg ? (
        <Glitch frame={f} amount={glitch} id="gl">
          <g transform={segCam(seg, f)}>
            <Pair seg={seg} idx={segIdx} frame={f} />
          </g>
        </Glitch>
      ) : null}
      {f < P.exit + 12 ? (
        <g>
          <Label text={"Crew radio \u00b7 Ch 2"} x={214} baseline={360} frame={f} color={C.violet} reveal={{ start: 1, dur: 8 }} exit={{ start: P.exit, dur: 7 }} />
          <Waveform frame={f} amp={amp} out={prog(f, P.exit, 6, "exit")} />
          <Label text="Subtitles on" x={214} baseline={404} frame={f} color={C.violet400} reveal={{ start: 4, dur: 8 }} exit={{ start: P.exit + 1, dur: 7 }} />
        </g>
      ) : null}
      <Static frame={f} amount={stat} />

      {/* the world: walkie (always), crew + ballroom once the camera is inside the radio */}
      <g transform={`translate(0 ${sink})`}>
        <g transform={worldT}>
          {showWorld ? (
            <>
              <Ballroom frame={f} lamps={lamps} />
              <CrewBody frame={f} />
              <CrewArm dy={armDy} front={false} />
            </>
          ) : null}
          <Walkie x={HELD.x} y={HELD.y} k={HELD.k} led={ledOn} ledGone={ledGone} press={press} arcs={arcs} tilt={tilt} />
          {showWorld ? <CrewArm dy={armDy} front /> : null}
        </g>
      </g>

      {/* payoff line */}
      {f >= P.head1 - 2 && f < P.headExit + 16 ? (
        <g>
          <TextBlock layout={head} frame={f} color={C.violet} reveal={{ start: P.head1, stagger: 5, dur: 14, by: "line" }} exit={{ start: P.headExit, stagger: 2, dur: 9 }} />
          <TextBlock layout={job} frame={f} color={C.blue} reveal={{ start: P.head2, dur: 14, by: "line" }} exit={{ start: P.headExit + 4, dur: 9 }} />
        </g>
      ) : null}

      {/* end card: the LED leaps out and becomes the E dot */}
      {f >= TL.end.heroDepart ? (
        <EndCard frame={f} fps={fps} beats={TL.end.beats as [number, number, number]} heroFrom={ledGeom} heroDepart={TL.end.heroDepart} />
      ) : null}
    </PheFrame>
  );
};
