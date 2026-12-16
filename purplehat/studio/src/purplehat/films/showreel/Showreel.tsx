/**
 * "Standby… GO": PurpleHat Events brand showreel, 30 s, 30 fps, 120 bpm, 1920x1080 and 1080x1920.
 *
 * A stage manager calls the show cue by cue. One Electric Blue dot (the cue light, the composition's only accent)
 * hangs on standby, drops into the full stop of "Standby.", then hops on the beat from cue to cue. Each cue is one
 * service with its own motion idea built from the kit's dots, capsules and strokes (./scenes.tsx). The HUD calls
 * STANDBY on beat 4 and GO on every downbeat. The last call is "Go.": the dot lands as its full stop, then hops in
 * to become the logo's E dot on the end card.
 *
 * Warm White ground throughout. Flat colour, no gradients, glows or blur. Uses the PhE kit (src/phe) read-only.
 */
import React from "react";
import { AbsoluteFill, Html5Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { PheLogo, placeLogo, drawDropPose, DRAW_DROP_STING, type DotId } from "../../../phe/Logo";
import { EndCard, endCardTimes } from "../../../phe/EndCard";
import { Label, TextBlock, layoutText, usePheFont, type TypeSpec } from "../../../phe/Type";
import { Stroke, linePath } from "../../../phe/Stroke";
import { EASE, anticipation, breathe, clamp01, contactSquash, dropLandAt, prog, settle, squash } from "../../../phe/motion";
import { hopPose } from "../../../phe/Dot";
import { matchDot } from "../../../phe/Transitions";
import { SCENES, STAGE, type HeroPose } from "./scenes";
import { CUE, DURATION, FPS, LOCAL, SERVICES, TL } from "./timeline";

export { DURATION as SHOWREEL_DURATION, FPS as SHOWREEL_FPS };
export type Format = "16x9" | "9x16";

interface Fmt {
  W: number;
  H: number;
  hud: { base: number; x0: number; x1: number };
  copy: { x: number; tagBase: number; headBase: number; head: TypeSpec; wide: boolean };
  stage: { x: number; y: number; s: number };
  intro: { x: number; labelBase: number; base: number; spec: TypeSpec };
  go: { x: number; base: number; spec: TypeSpec };
}

const H1: TypeSpec = { size: 104, lh: 112, weight: 500, tracking: -0.03 };
const FORMATS: Record<Format, Fmt> = {
  "9x16": {
    W: 1080,
    H: 1920,
    hud: { base: 296, x0: 90, x1: 990 },
    copy: { x: 90, tagBase: 448, headBase: 568, head: H1, wide: false },
    stage: { x: 90, y: 800, s: 1 },
    intro: { x: 88, labelBase: 768, base: 960, spec: { size: 212, lh: 216, weight: 500, tracking: -0.045 } },
    go: { x: 76, base: 1100, spec: { size: 440, lh: 440, weight: 500, tracking: -0.05 } },
  },
  "16x9": {
    W: 1920,
    H: 1080,
    hud: { base: 136, x0: 120, x1: 1800 },
    copy: { x: 114, tagBase: 432, headBase: 552, head: H1, wide: true },
    stage: { x: 860, y: 196, s: 1 },
    intro: { x: 112, labelBase: 456, base: 664, spec: { size: 240, lh: 240, weight: 500, tracking: -0.045 } },
    go: { x: 100, base: 744, spec: { size: 480, lh: 480, weight: 500, tracking: -0.05 } },
  },
};

// ------------------------------------------------------------------ hero dot

const HeroDot: React.FC<{ p: HeroPose }> = ({ p }) => {
  if (p.r <= 0) return null;
  const sx = p.sx ?? 1, sy = p.sy ?? 1;
  if (p.anchor === "center") {
    return (
      <g transform={`translate(${p.x} ${p.y}) rotate(${p.rot ?? 0}) scale(${sx} ${sy})`}>
        <circle r={p.r} fill={C.blue} />
      </g>
    );
  }
  return (
    <g transform={`translate(${p.x} ${p.y + p.r}) scale(${sx} ${sy})`}>
      <circle cx={0} cy={-p.r} r={p.r} fill={C.blue} />
    </g>
  );
};

const toGlobal = (f: Fmt, p: HeroPose): HeroPose => ({ ...p, x: f.stage.x + p.x * f.stage.s, y: f.stage.y + p.y * f.stage.s, r: p.r * f.stage.s });

// ------------------------------------------------------------------ HUD: the stage manager's calls

type HudState = { f: number; left: string; right: string };
const HUD: HudState[] = (() => {
  const s: HudState[] = [{ f: 0, left: "Run of show", right: "Standby" }];
  CUE.forEach((S, i) => {
    const n = String(i + 1).padStart(2, "0");
    s.push({ f: S, left: `Cue ${n}`, right: "Go" });
    if (i < CUE.length - 1) s.push({ f: S + LOCAL.standby, left: `Cue ${String(i + 2).padStart(2, "0")}`, right: "Standby" });
    else s.push({ f: S + LOCAL.standby, left: "Final call", right: "Standby" });
  });
  s.push({ f: TL.go, left: "Final call", right: "Go" });
  return s;
})();

/** consecutive runs of the same text for one HUD slot */
function runs(key: "left" | "right") {
  const out: Array<{ text: string; from: number; to: number }> = [];
  HUD.forEach((h) => {
    const last = out[out.length - 1];
    if (last && last.text === h[key]) return;
    if (last) last.to = h.f;
    out.push({ text: h[key], from: h.f, to: TL.hudOut });
  });
  return out;
}
const LEFT_RUNS = runs("left");
const RIGHT_RUNS = runs("right");

const Hud: React.FC<{ f: Fmt; frame: number }> = ({ f, frame }) => {
  const { base, x0, x1 } = f.hud;
  const ruleY = base + 30;
  const cx = (x0 + x1) / 2;
  const slot = (rs: typeof LEFT_RUNS, anchor: "start" | "end") =>
    rs.map((r, i) =>
      frame >= r.from - 1 && frame < r.to + 14 ? (
        <Label
          key={i}
          text={r.text}
          x={anchor === "start" ? x0 : x1}
          anchor={anchor}
          baseline={base}
          frame={frame}
          color={r.text === "Go" ? C.blue : C.violet}
          trackFrom={i === 0 ? 0.42 : 0.3}
          reveal={{ start: i === 0 ? 4 : r.from, dur: 9 }}
          exit={r.to === TL.hudOut ? { start: r.to, dur: 7, dir: "down", ease: "drop" } : { start: r.to - 6, dur: 6, dir: "up", ease: "exit" }}
        />
      ) : null,
    );
  // seven cue pips: outline until their GO, then solid
  const pips = CUE.map((S, i) => {
    const x = cx + (i - 3) * 30;
    const sIn = (frame <= 6 + i * 1.5 ? 0 : EASE.overshoot(clamp01((frame - 6 - i * 1.5) / 10))) * (1 - EASE.drop(clamp01((frame - TL.hudOut - i) / 8)));
    if (sIn <= 0) return null;
    const fill = frame <= S ? 0 : EASE.overshoot(clamp01((frame - S) / 8));
    return (
      <g key={i} transform={`translate(${x} ${base - 11}) scale(${sIn})`}>
        {fill < 1 ? <circle r={6} fill="none" stroke={C.violet} strokeWidth={2.5} /> : null}
        {fill > 0 ? <circle r={7.25 * fill} fill={C.violet} /> : null}
      </g>
    );
  });
  return (
    <g>
      {slot(LEFT_RUNS, "start")}
      {slot(RIGHT_RUNS, "end")}
      {pips}
      <Stroke d={linePath(x0, ruleY, x1, ruleY)} range={[prog(frame, TL.hudOut, 14, "drop"), prog(frame, 0, 22, "pen")]} width={2} color={C.violet200} cap="butt" />
    </g>
  );
};

// ------------------------------------------------------------------ service copy

const Copy: React.FC<{ f: Fmt; frame: number; i: number }> = ({ f, frame, i }) => {
  const S = CUE[i];
  const sv = SERVICES[i];
  const lines = [...(f.copy.wide ? sv.wide : sv.name)];
  // a one-line name sits on the block's optical centre in 16:9 (the stage is beside it), on the top line in 9:16
  const dy = lines.length === 1 && f.copy.wide ? f.copy.head.lh / 2 : 0;
  const head = layoutText(lines, f.copy.head, f.copy.x, f.copy.headBase + dy);
  return (
    <g>
      <Label text={sv.tag} x={f.copy.x + 6} baseline={f.copy.tagBase + dy} frame={frame} reveal={{ start: S + LOCAL.textIn, dur: 12 }} exit={{ start: S + LOCAL.textOut - 2, dur: 9, dir: "down", ease: "drop" }} />
      <TextBlock
        layout={head}
        frame={frame}
        color={C.violet}
        reveal={{ start: S + LOCAL.textIn + 3, stagger: 4, dur: 15, by: "line" }}
        exit={{ start: S + LOCAL.textOut + 1, stagger: 3, dur: 10, by: "line", ease: "drop", dir: "down" }}
      />
    </g>
  );
};

// ------------------------------------------------------------------ 16:9 end card (the kit's EndCard is laid out for 9:16)

const EndCardWide: React.FC<{ frame: number; fps: number; heroFrom: { x: number; y: number; r: number } }> = ({ frame, fps, heroFrom }) => {
  const beats = TL.endBeats;
  const place = placeLogo("primary", { width: 600, left: 190, cy: 540 });
  const T = endCardTimes(beats, fps, 0.6);
  const s = DRAW_DROP_STING, sc = 0.6;
  const t = (frame - T.strokesStart) / fps;
  const strokes = Object.fromEntries(Object.entries(s.strokes).map(([k, [a, b]]) => [k, [(a - s.strokes.P[0]) * sc, (b - s.strokes.P[0]) * sc]])) as typeof s.strokes;
  const b = beats.map((f) => (f - T.strokesStart) / fps) as [number, number, number];
  const pose = drawDropPose(t, { drawEase: EASE.pen, strokes, beats: b, word: [(T.wordAt - T.strokesStart) / fps, (T.wordAt + T.wordDur - T.strokesStart) / fps], dropHeight: (place.dot("P").y + 60) / place.k });
  (["P", "h"] as DotId[]).forEach((id, i) => {
    const f0 = T.idleAt + i * 8;
    if (frame > f0) {
      const k = breathe(frame - f0, 2.4 * fps, 0.08);
      pose.dots[id] = { ...pose.dots[id], sx: pose.dots[id].sx * k, sy: pose.dots[id].sy * k };
    }
  });
  let hero: React.ReactNode = null;
  const hide: DotId[] = [];
  const e = place.dot("E");
  if (frame < beats[2]) {
    hide.push("E");
    const m = matchDot(frame, fps, heroFrom, e, TL.endDepart, beats[2], 150);
    hero = <HeroDot p={{ x: m.x, y: m.y, r: m.r, sx: m.xf.sx, sy: m.xf.sy, anchor: "bottom" }} />;
  } else {
    const q = 0.3 * contactSquash(frame, beats[2], 3) + 0.3 * settle(frame, beats[2] + 3, fps);
    const k = frame > T.idleAt + 16 ? breathe(frame - T.idleAt - 16, 2.4 * fps, 0.08) : 1;
    pose.dots.E = { x: 0, y: 0, sx: (1 + 0.75 * q) * k, sy: (1 - q) * k, o: 1 };
  }
  // right column: a hairline divider, the tagline and the URL, aligned to the lockup's top and wordmark baseline
  const colX = 1010;
  const wordBase = place.y + 238.27 * place.k;
  const tag = layoutText(["Events for a more", "connected tomorrow."], { size: 76, lh: 88, weight: 500, tracking: -0.02 }, colX, place.y + 76 * 0.72 + 4);
  const divX = 900;
  return (
    <g>
      <Stroke d={linePath(divX, place.y, divX, wordBase)} range={[0, prog(frame, T.tagAt - 6, 16, "pen")]} width={2} color={C.violet200} cap="butt" />
      <PheLogo place={place} pose={pose} hideDots={hide} />
      {hero}
      <TextBlock layout={tag} frame={frame} color={C.violet} reveal={{ start: T.tagAt, stagger: 3, dur: 13, by: "line" }} />
      <Label text="purplehatevents.in" x={colX + 2} baseline={Math.round(wordBase)} frame={frame} reveal={{ start: T.urlAt, dur: 12 }} />
    </g>
  );
};

// ------------------------------------------------------------------ the film

export const Showreel: React.FC<{ format: Format; muted?: boolean }> = ({ format, muted = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  usePheFont();
  const f = FORMATS[format];

  // intro: "Standby." with the cue light as its full stop
  const intro = layoutText(["Standby."], f.intro.spec, f.intro.x, f.intro.base, { stop: "dot" });
  const iStop = intro.stop ?? { x: 0, y: 0, r: 12 };
  // finale: "Go."
  const go = layoutText(["Go."], f.go.spec, f.go.x, f.go.base, { stop: "dot" });
  const gStop = go.stop ?? { x: 0, y: 0, r: 24 };

  const endMount = Math.min(TL.endDepart, Math.floor(endCardTimes(TL.endBeats, fps).strokesStart));

  // ---- hero pose (global px), one object through the whole film
  let hero: HeroPose | null = null;
  const gIn = (i: number) => toGlobal(f, SCENES[i].inPose);
  const gOut = (i: number) => toGlobal(f, SCENES[i].outPose);
  const hopTo = (a: HeroPose, b: HeroPose, f0: number, f1: number, apex: number): HeroPose => {
    // keep the arc's top under the HUD rule (with air): the cue light never crosses the calls
    const ceiling = f.hud.base + 30 + 34 + 2 * Math.max(a.r, b.r);
    const h = hopPose(frame, fps, a, b, f0, f1, Math.max(40, Math.min(apex, Math.min(a.y, b.y) - ceiling)));
    return { x: h.x, y: h.y, r: h.r, sx: h.xf.sx, sy: h.xf.sy, anchor: "bottom" };
  };
  if (frame < TL.introDepart) {
    // hangs on standby (blinks on beats 0 and 1), then falls with the brand's gravity onto the full stop
    const unit = iStop.r / 12.75;
    const fromPx = iStop.y - (format === "9x16" ? 420 : 250);
    const xf = dropLandAt(frame, TL.introLand, fps, { fromPx, unit, h1: 42, e: 0.36 });
    if (xf.o <= 0) {
      const blink = TL.standbyBlink.reduce((acc, b0) => acc + 0.22 * contactSquash(frame, b0, 6), 0);
      hero = { x: iStop.x, y: iStop.y - fromPx, r: iStop.r * (1 + blink), anchor: "center" };
    } else {
      hero = { x: iStop.x, y: iStop.y + xf.y, r: iStop.r, sx: xf.sx, sy: xf.sy, anchor: "bottom" };
    }
    const ant = anticipation(frame, TL.introDepart, 4, 0.16);
    if (ant > 0) hero = { ...hero, ...squash(ant), anchor: "bottom" };
  } else if (frame < CUE[0]) {
    hero = hopTo({ ...iStop }, gIn(0), TL.introDepart, CUE[0], 170);
  } else if (frame < TL.go) {
    const i = Math.min(CUE.length - 1, Math.floor((frame - CUE[0]) / (CUE[1] - CUE[0])));
    const lf = frame - CUE[i];
    if (lf < LOCAL.heroDepart) {
      hero = toGlobal(f, SCENES[i].render(lf, fps).hero);
      const ant = anticipation(lf, LOCAL.heroDepart, 4, 0.16);
      if (ant > 0) {
        const s = squash(ant);
        hero = { ...hero, sx: (hero.sx ?? 1) * s.sx, sy: (hero.sy ?? 1) * s.sy };
      }
    } else {
      const to = i < CUE.length - 1 ? gIn(i + 1) : { x: gStop.x, y: gStop.y, r: gStop.r, anchor: "bottom" as const };
      hero = hopTo(gOut(i), to, CUE[i] + LOCAL.heroDepart, i < CUE.length - 1 ? CUE[i + 1] : TL.go, 190);
    }
  } else if (frame < endMount) {
    const q = 0.34 * contactSquash(frame, TL.go, 4) + 0.34 * settle(frame, TL.go + 4, fps);
    // the cue light pulses on the beats while the call holds (grows from its baseline contact)
    const pulse = TL.goPulses.reduce((acc, b0) => acc + 0.16 * Math.sin(Math.PI * clamp01((frame - b0) / 8)) * (frame >= b0 ? 1 : 0), 0);
    const s = squash(q);
    hero = { x: gStop.x, y: gStop.y, r: gStop.r, sx: s.sx * (1 + pulse), sy: s.sy * (1 + pulse), anchor: "bottom" };
  }

  // ---- scenes alive this frame (a scene enters ~16 frames before its GO and leaves by its next GO)
  const scenes: React.ReactNode[] = [];
  CUE.forEach((S, i) => {
    const lf = frame - S;
    if (lf < -18 || lf > 88) return;
    scenes.push(
      <g key={i} transform={`translate(${f.stage.x} ${f.stage.y}) scale(${f.stage.s})`}>
        {SCENES[i].render(lf, fps).node}
      </g>,
    );
  });
  const copyI = CUE.findIndex((S) => frame >= S - 2 && frame < S + 88);

  return (
    <AbsoluteFill style={{ background: C.warm, fontFamily: FONT_STACK }}>
      <svg width={f.W} height={f.H} viewBox={`0 0 ${f.W} ${f.H}`} style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
        {frame < TL.hudOut + 24 ? <Hud f={f} frame={frame} /> : null}
        {frame < CUE[0] + 4 ? (
          <g>
            <Label text="PurpleHat Events" x={f.intro.x + 10} baseline={f.intro.labelBase} frame={frame} reveal={{ start: TL.introText - 2, dur: 12 }} exit={{ start: TL.introOut - 2, dur: 9, dir: "down", ease: "drop" }} />
            <TextBlock layout={intro} frame={frame} color={C.violet} reveal={{ start: TL.introText, dur: 16, by: "line" }} exit={{ start: TL.introOut, dur: 11, by: "line", ease: "drop", dir: "down" }} />
          </g>
        ) : null}
        {scenes}
        {copyI >= 0 ? <Copy f={f} frame={frame} i={copyI} /> : null}
        {frame >= TL.goText - 2 && frame < TL.goOut + 16 ? (
          <TextBlock layout={go} frame={frame} color={C.violet} reveal={{ start: TL.goText, dur: 12, by: "line" }} exit={{ start: TL.goOut, dur: 11, by: "line", ease: "drop", dir: "down" }} />
        ) : null}
        {hero ? <HeroDot p={hero} /> : null}
        {frame >= endMount ? (
          format === "9x16" ? (
            <EndCard frame={frame} fps={fps} beats={TL.endBeats} heroFrom={gStop} heroDepart={TL.endDepart} />
          ) : (
            <EndCardWide frame={frame} fps={fps} heroFrom={gStop} />
          )
        ) : null}
      </svg>
      {muted ? null : <Html5Audio src={staticFile("purplehat/films/showreel/showreel.wav")} />}
    </AbsoluteFill>
  );
};

export const PheShowreel16x9: React.FC<{ muted?: boolean }> = ({ muted }) => <Showreel format="16x9" muted={muted} />;
export const PheShowreel9x16: React.FC<{ muted?: boolean }> = ({ muted }) => <Showreel format="9x16" muted={muted} />;
void STAGE;
