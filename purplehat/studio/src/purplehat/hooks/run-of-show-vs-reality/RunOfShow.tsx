/**
 * PheHook-run-of-show-vs-reality — "Run of Show vs. Reality".
 *
 * Split screen. Left: the printed schedule delegates see (violet, warm white, never changes a character).
 * Right: what the crew is dealing with at that same minute (blue, white panel, stamps in on the kick, scrolls
 * faster and faster). The divider wipes the right side away and only the calm schedule is left, every time ticked:
 * "You only ever see this side." The full stop is the one blue dot; it hops into the PhE end card as the E dot.
 *
 * Sound is muxed after render (score.py -> ffmpeg), so the composition itself is silent.
 */
import React from "react";
import { Easing, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../../../phe/tokens";
import { PheFrame } from "../../../phe/Layout";
import { EASE, clamp01, keys, lerp, prog, dropLandAt } from "../../../phe/motion";
import { Label, TextBlock, layoutText, measure, wrap, usePheFont, type TypeSpec } from "../../../phe/Type";
import { Stroke } from "../../../phe/Stroke";
import { Dot } from "../../../phe/Dot";
import { EndCard } from "../../../phe/EndCard";
import { LEFT, RIGHT, T, DURATION, type Icon } from "./timeline";

export const RUN_OF_SHOW_FRAMES = DURATION;

// ------------------------------------------------------------------ layout

const DIV = 540; // divider
const LX = 90; // left text x
const RX = 588; // right text x
const RW = 402; // right text width (to 990)
const HEAD = 300; // header baseline
const RULE = 334; // hairline under the headers
const WIN = { top: 352, bottom: 1500 }; // the feed window (inside the safe zone)
const ROWY = (i: number) => 452 + 160 * i; // schedule rows: time baselines
const TIME: TypeSpec = { size: 84, lh: 88, weight: 500, tracking: -0.03 };
const DESC: TypeSpec = { size: 50, lh: 60, weight: 500, tracking: -0.015 };
const DESC_DY = 66;
const HOOK_DESC: TypeSpec = { size: 60, lh: 68, weight: 500, tracking: -0.02 }; // the hook line is set bigger
const HOOK_DY = 76; // time baseline -> first description baseline
const ICON_H: Record<Exclude<Icon, null>, number> = { flyover: 200, tally: 64, connector: 196, urn: 196 };
const ITEM_GAP = 128; // last baseline (or icon bottom) -> next item's time baseline

const RAMP = Easing.bezier(0.85, 0, 0.15, 1); // the speed ramp: slow, zip, slow

// ------------------------------------------------------------------ right feed geometry (needs the font)

interface Item { time: string; lines: string[]; ds: TypeSpec; dy: number; at: number; icon: Icon; row: number; y: number; iconY: number; bottom: number; target: number }

function feedLayout(): Item[] {
  let y = ROWY(0);
  const out: Item[] = [];
  RIGHT.forEach((r) => {
    const hook = out.length === 0;
    const ds = hook ? HOOK_DESC : DESC, dy = hook ? HOOK_DY : DESC_DY;
    const lines = wrap(r.text, ds, RW);
    const last = y + dy + ds.lh * (lines.length - 1);
    const iconY = last + 34;
    const bottom = r.icon ? iconY + ICON_H[r.icon] : last + 14;
    out.push({ time: r.time, lines, ds, dy, at: r.at, icon: r.icon, row: r.row, y, iconY, bottom, target: y - ROWY(r.row) });
    y = (r.icon ? bottom : last) + ITEM_GAP;
  });
  return out;
}

/** scroll offset of the feed (px up). Each item's scroll leads into its stamp; the chaos run is continuous. */
function scrollAt(f: number, items: Item[]) {
  let s = 0;
  for (let k = 1; k < items.length; k++) {
    const it = items[k], prev = items[k - 1];
    const chaos = k >= 4;
    const d = chaos ? Math.max(3, it.at - prev.at) : 10;
    const e = chaos ? (k === 4 ? EASE.drop : (u: number) => u) : RAMP;
    // the chaos run accelerates (each segment is linear in its own interval but the intervals shrink),
    // its first segment eases in and the last one slams to a stop
    const ease = k === items.length - 1 ? EASE.arrive : e;
    s += (it.target - prev.target) * prog(f, it.at - d, d, ease);
  }
  return s;
}

// ------------------------------------------------------------------ small helpers

const noise = (f: number, seed: number) => Math.sin(f * 1.7 + seed) * 0.6 + Math.sin(f * 3.1 + seed * 2.3) * 0.4;

/** stamp scale for something that lands at `at` */
const stampScale = (f: number, at: number, big = 0.34) => (f < at ? 0 : keys(f, [[at, 1 + big], [at + 3, 0.965, "arrive"], [at + 7, 1, "pulse"]]));

const Txt: React.FC<{ x: number; y: number; s: TypeSpec; color: string; children: string }> = ({ x, y, s, color, children }) => (
  <text x={x} y={y} fill={color} fontFamily="PheSans, 'DM Sans', Arial, sans-serif" fontWeight={s.weight} fontSize={s.size} letterSpacing={`${s.tracking}em`} style={{ fontKerning: "normal" }}>
    {children}
  </text>
);

// ------------------------------------------------------------------ icons (flat strokes, violet; blue only for the crisis marks)

const Auto: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  // an auto-rickshaw, side view, facing right; (x, y) = ground contact at the rear wheel's left
  <g transform={`translate(${x} ${y})`}>
    {/* bubble canopy sloping down to the nose, open doorway, small windscreen: an auto, not a van */}
    <path d="M6 -22 L6 -60 Q6 -74 22 -74 L54 -74 Q90 -74 102 -34 L104 -22 Z" fill={C.violet} />
    <path d="M30 -62 L56 -62 L56 -24 L30 -24 Z" fill={C.white} />
    <path d="M64 -62 Q80 -60 88 -44 L64 -44 Z" fill={C.white} />
    <rect x={40} y={-60} width={5} height={30} rx={2.5} fill={C.violet} />
    <rect x={0} y={-24} width={104} height={9} rx={4.5} fill={C.violet} />
    <circle cx={22} cy={-9} r={11} fill={C.violet} />
    <circle cx={22} cy={-9} r={3.5} fill={C.white} />
    <circle cx={86} cy={-9} r={11} fill={C.violet} />
    <circle cx={86} cy={-9} r={3.5} fill={C.white} />
  </g>
);

const Flyover: React.FC<{ f: number; x: number; y: number }> = ({ f, x, y }) => {
  const road = prog(f, T.road[0], T.road[1] - T.road[0], "pen");
  const deck = y + 100;
  const pillars = [60, 200, 340].map((px, i) => {
    const p = prog(f, T.road[0] + 6 + i * 2, 8, "pen");
    return <Stroke key={i} d={`M${x + px} ${deck + 14} L${x + px} ${y + 196}`} draw={p} width={6} color={C.violet} />;
  });
  // the auto barely moves: a crawl along the deck, with an engine shudder on the 8ths
  const ax = x + lerp(6, 150, clamp01((f - T.road[0]) / 300) ** 0.9);
  const shudder = f % 8 < 2 ? -2 : 0;
  const autoIn = prog(f, T.road[0] + 6, 10, "overshoot");
  // the venue pin: drops onto the far end of the deck, its ground ring pulses on the kick
  const pinX = x + 372, pinLand = T.pin;
  const pinY = f < pinLand - 8 ? -999 : lerp(-180, 0, prog(f, pinLand - 8, 8, "drop"));
  const sq = f >= pinLand ? 1 - 0.18 * Math.max(0, 1 - (f - pinLand) / 4) : 1;
  const rings = T.pulses.map((p0, i) => {
    const u = (f - p0) / 14;
    if (u < 0 || u > 1) return null;
    const e = EASE.arrive(u);
    return <ellipse key={i} cx={pinX} cy={deck - 3} rx={12 + 54 * e} ry={4 + 14 * e} fill="none" stroke={C.blue} strokeWidth={5 * (1 - u) + 0.5} />;
  });
  return (
    <g>
      <Stroke d={`M${x} ${deck} L${x + RW} ${deck}`} draw={road} width={7} color={C.violet} />
      <Stroke d={`M${x} ${deck + 14} L${x + RW} ${deck + 14}`} draw={road} width={3} color={C.violet} />
      {pillars}
      {rings}
      {autoIn > 0 ? (
        <g transform={`translate(${ax} ${deck - 4 + shudder}) scale(${autoIn}) translate(${-ax} ${-(deck - 4)})`}>
          <Auto x={ax} y={deck - 4} />
        </g>
      ) : null}
      {pinY > -999 ? (
        <g transform={`translate(${pinX} ${deck - 6 + pinY}) scale(${2 - sq} ${sq})`}>
          <path d="M0 0 C-8 -14 -22 -28 -22 -44 A22 22 0 1 1 22 -44 C22 -28 8 -14 0 0 Z" fill={C.violet} />
          <circle cx={0} cy={-44} r={8} fill={C.white} />
        </g>
      ) : null}
      <Label text="Venue" x={pinX + 8} baseline={y + 18} frame={f} color={C.violet} anchor="end" reveal={{ start: T.pin + 2, dur: 10 }} />
    </g>
  );
};

const Tally: React.FC<{ f: number; x: number; y: number }> = ({ f, x, y }) => (
  <g>
    {T.tally.map((t, i) => (
      <Stroke key={i} d={`M${x + 8 + i * 26} ${y + 4} L${x + 8 + i * 26} ${y + 58}`} draw={prog(f, t, 5, "pen")} width={8} color={C.blue} />
    ))}
    <Label text="Anecdotes" x={x + 110} baseline={y + 44} frame={f} color={C.violet} reveal={{ start: T.tally[0], dur: 10 }} />
  </g>
);

const Connector: React.FC<{ f: number; x: number; y: number }> = ({ f, x, y }) => {
  const cy = y + 72;
  const portX = x + 312;
  // plug: slides in, spins (wrong way up, twice), shoves at the port, bounces back; the adapter snaps in on the beat
  let px = keys(f, [[T.plugIn, x - 60], [T.plugIn + 8, x + 120, "arrive"], [T.nope[0], x + 120], [T.nope[0] + 3, x + 196, "drop"], [T.nope[1], x + 132, "overshoot"], [T.adapter, x + 132], [T.adapter + 4, x + 170, "arrive"]]);
  if (f >= T.nope[0] + 3 && f < T.nope[1]) px += 6 * Math.sin((f - T.nope[0]) * 2.2) * (1 - (f - T.nope[0]) / 10);
  const rot = keys(f, [[T.spin[0], 0], [T.spin[1], 720, "travel"]]);
  const adapterY = f < T.adapter - 3 ? null : cy;
  const adPop = keys(f, [[T.adapter - 3, 0.2], [T.adapter, 1.25, "drop"], [T.adapter + 5, 1, "overshoot"]]);
  const adSq = 1;
  const neq = f >= T.spin[0] && f < T.adapter;
  return (
    <g>
      {/* projector port (HDMI) */}
      <g transform={`translate(${portX} ${cy - 20})`}>
        <path d="M0 0 L86 0 L86 24 L76 38 L10 38 L0 24 Z" fill={C.white} stroke={C.violet} strokeWidth={6} strokeLinejoin="round" />
        <rect x={14} y={10} width={58} height={10} rx={3} fill={C.violet} />
      </g>
      <Label text="HDMI" x={portX + 86} baseline={y + 160} frame={f} anchor="end" reveal={{ start: T.plugIn + 4, dur: 10 }} />
      {/* cable + plug (USB-C) */}
      {f >= T.plugIn ? (
        <g>
          <Stroke d={`M${x - 120} ${cy} L${px - 36} ${cy}`} draw={1} width={8} color={C.violet} />
          <g transform={`translate(${px} ${cy}) rotate(${rot})`}>
            <rect x={-40} y={-22} width={64} height={44} rx={12} fill={C.violet} />
            <rect x={22} y={-9} width={28} height={18} rx={9} fill={C.white} stroke={C.violet} strokeWidth={5} />
          </g>
          <Label text="USB-C" x={x} baseline={y + 160} frame={f} reveal={{ start: T.plugIn + 4, dur: 10 }} />
        </g>
      ) : null}
      {neq ? (
        <g transform={`translate(${x + 254} ${cy + 18}) scale(${f >= T.nope[0] ? 1 + 0.25 * Math.max(0, 1 - (f - T.nope[0]) / 6) : 1})`}>
          <Txt x={-24} y={0} s={{ size: 64, lh: 64, weight: 500, tracking: 0 }} color={C.blue}>{"\u2260"}</Txt>
        </g>
      ) : null}
      {adapterY !== null ? (
        <g transform={`translate(${x + 254} ${adapterY}) scale(${adPop * (2 - adSq)} ${adPop * adSq})`}>
          <rect x={-34} y={-26} width={68} height={52} rx={10} fill={C.violet} />
          <rect x={-26} y={-9} width={24} height={18} rx={9} fill={C.white} />
          <rect x={34} y={-12} width={26} height={24} rx={3} fill={C.violet} />
        </g>
      ) : null}
      {f >= T.adapter ? <Label text="Adapter" x={x + 254 + 66} anchor="end" baseline={y + 18} frame={f} color={C.blue} reveal={{ start: T.adapter + 2, dur: 8 }} /> : null}
    </g>
  );
};

const Urn: React.FC<{ f: number; x: number; y: number }> = ({ f, x, y }) => {
  const p = prog(f, T.urn[0], 10, "overshoot");
  const march = -(f - T.urn[0]) * 1.2;
  const shop = prog(f, T.urn[0] + 6, 10, "overshoot");
  const route = prog(f, T.urn[0] + 4, 14, "pen");
  return (
    <g>
      {/* the urn that isn't here: a dashed ghost */}
      <g transform={`translate(${x + 70} ${y + 190}) scale(${p}) translate(${-(x + 70)} ${-(y + 190)})`} fill="none" stroke={C.violet} strokeWidth={6} strokeDasharray="14 11" strokeDashoffset={march} strokeLinecap="round" strokeLinejoin="round">
        <path d={`M${x + 22} ${y + 60} Q${x + 70} ${y + 18} ${x + 118} ${y + 60}`} />
        <rect x={x + 18} y={y + 60} width={104} height={104} rx={16} />
        <path d={`M${x + 122} ${y + 134} L${x + 148} ${y + 134} L${x + 148} ${y + 150}`} />
        <path d={`M${x + 34} ${y + 164} L${x + 28} ${y + 188} M${x + 106} ${y + 164} L${x + 112} ${y + 188}`} />
      </g>
      {/* ...it's still at the vendor */}
      <Stroke d={`M${x + 172} ${y + 118} L${x + 286} ${y + 118}`} range={[0, route]} width={5} color={C.violet} />
      {route > 0.98 ? <path d={`M${x + 274} ${y + 106} L${x + 290} ${y + 118} L${x + 274} ${y + 130}`} fill="none" stroke={C.violet} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" /> : null}
      <g transform={`translate(${x + 352} ${y + 188}) scale(${shop}) translate(${-(x + 352)} ${-(y + 188)})`}>
        <path d={`M${x + 300} ${y + 76} L${x + 404} ${y + 76} L${x + 396} ${y + 104} L${x + 308} ${y + 104} Z`} fill={C.violet} />
        <rect x={x + 310} y={y + 104} width={84} height={84} fill="none" stroke={C.violet} strokeWidth={6} />
        <rect x={x + 336} y={y + 136} width={32} height={52} fill={C.violet} />
      </g>
      <Label text="Vendor" x={x + 402} baseline={y + 52} frame={f} anchor="end" reveal={{ start: T.urn[0] + 8, dur: 10 }} />
    </g>
  );
};

const IconEl: React.FC<{ icon: Icon; f: number; x: number; y: number }> = ({ icon, f, x, y }) => {
  if (icon === "flyover") return <Flyover f={f} x={x} y={y} />;
  if (icon === "tally") return <Tally f={f} x={x} y={y} />;
  if (icon === "connector") return <Connector f={f} x={x} y={y} />;
  if (icon === "urn") return <Urn f={f} x={x} y={y} />;
  return null;
};

// ------------------------------------------------------------------ the feed (right)

const FeedText: React.FC<{ it: Item; f: number; color: string; stamp: boolean }> = ({ it, f, color, stamp }) => {
  const sc = stamp ? stampScale(f, it.at, it.at < 10 ? 0.3 : it.at >= 240 ? 0.22 : 0.34) : 1;
  if (sc <= 0) return null;
  return (
    <g transform={`translate(${RX} ${it.y}) scale(${sc}) translate(${-RX} ${-it.y})`}>
      <Txt x={RX} y={it.y} s={TIME} color={color}>{it.time}</Txt>
      {it.lines.map((l, j) => (
        <Txt key={j} x={RX} y={it.y + it.dy + it.ds.lh * j} s={it.ds} color={color}>{l}</Txt>
      ))}
    </g>
  );
};

// ------------------------------------------------------------------ composition

export const RunOfShow: React.FC<{ debug?: boolean | "force" }> = ({ debug = false }) => {
  usePheFont();
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const items = feedLayout();
  const S = scrollAt(f, items);
  const v = S - scrollAt(f - 1, items); // px per frame, for the smear


  // camera: punch-in on the cut
  const punch = keys(f, [[0, 1.1], [7, 1, "arrive"]]);

  // right panel shake: the hook stamp, every stamp, and a growing tremor through the chaos run (then dead still)
  let amp = 0;
  items.forEach((it) => {
    const d = f - it.at;
    if (d >= 0 && d < 8) amp = Math.max(amp, (it.at < 10 ? 14 : it.at >= 240 ? 5 : 7) * (1 - d / 8));
  });
  if (f >= T.chaos[0] && f < T.stop) amp = Math.max(amp, 2 + 8 * ((f - T.chaos[0]) / (T.stop - T.chaos[0])) ** 2);
  const sx = amp * noise(f, 1), sy = amp * noise(f, 4), srot = (amp / 14) * 0.9 * noise(f, 7);

  // divider wipe
  const wp = prog(f, T.wipe[0], T.wipe[1] - T.wipe[0], Easing.bezier(0.75, 0, 0.2, 1));
  const divX = lerp(DIV, 1080 + 60, wp);
  const divW = 8 + 34 * Math.sin(Math.PI * wp);
  const rightOn = wp < 1;

  // after the wipe: the schedule glides to the centre, every time gets a blue tick
  const maxW = Math.max(...LEFT.map((r) => measure(r.text, DESC)), measure("12:30", TIME));
  const blockL = LX - 84, blockR = LX + maxW;
  const K = 0.8; // the schedule settles a touch smaller to make room for the line
  const dxEnd = 540 - ((blockR - blockL) * K) / 2 - blockL;
  const dyEnd = -50;
  const rc = prog(f, T.recentre[0], T.recentre[1] - T.recentre[0], "travel");
  const k = lerp(1, K, rc);
  const leftXf = `translate(${dxEnd * rc} ${dyEnd * rc}) translate(${blockL} ${RULE}) scale(${k}) translate(${-blockL} ${-RULE})`;

  // the "now" playhead on the schedule: steps down a row on the kick; gone with the wipe

  const phY = keys(f, [[0, ROWY(0)], ...LEFT.slice(1).filter((r) => r.at < DURATION).flatMap((r, j) => [[r.at - 1, ROWY(j)], [r.at + 5, ROWY(j + 1), "overshoot"]] as Array<[number, number, "overshoot"?]>)]);
  const phOut = prog(f, T.wipe[0], 8, "exit");

  // payoff
  const payLines = ["You only ever", "see this side."];
  const payW = Math.max(...payLines.map((l) => measure(l, "h1"))) + 20;
  const pay = layoutText(payLines, "h1", Math.round(540 - payW / 2), 1240, { stop: "dot" });
  // the full stop is the reel's one blue dot: set a touch heavier than a period so it can carry the match cut
  const stop = { x: pay.stop!.x + pay.stop!.r * 0.5, y: pay.stop!.y - pay.stop!.r * 0.5, r: pay.stop!.r * 1.5 };
  const out = T.out;

  // feed window clip id
  const clipId = "ros-feed-clip";
  const showEnd = f >= out + 2;

  return (
    <PheFrame ground="warm" debug={debug}>
      <defs>
        <clipPath id={clipId}>
          <rect x={divX + divW / 2} y={0} width={1080} height={1920} />
        </clipPath>
        <clipPath id="ros-window">
          <rect x={DIV} y={WIN.top} width={540} height={WIN.bottom - WIN.top} />
        </clipPath>
      </defs>
      <g transform={`translate(540 960) scale(${punch}) translate(-540 -960)`}>
        {/* ---------------- right: reality ---------------- */}
        {rightOn ? (
          <g clipPath={`url(#${clipId})`}>
            <rect x={DIV} y={0} width={540} height={1920} fill={C.white} />
            <g transform={`translate(${sx} ${sy}) rotate(${srot} 784 900)`}>
              <Label text="Reality" x={RX} baseline={HEAD} frame={f} color={C.blue} />
              <Label text="Day 1" x={RX + RW} baseline={HEAD} frame={f} color={C.blue} anchor="end" />
              <rect x={RX} y={RULE - 1} width={RW} height={3} fill={C.blue} />
              <g clipPath="url(#ros-window)">
                <g transform={`translate(0 ${-S})`}>
                  {/* smear: flat tinted echoes trailing the scroll */}
                  {Math.abs(v) > 6 && f >= T.chaos[0] - 4
                    ? [3, 2, 1].map((k) => (
                        <g key={k} transform={`translate(0 ${v * 0.55 * k})`}>
                          {items.map((it, i) => (f >= it.at && it.y - S > WIN.top - 400 && it.y - S < WIN.bottom + 300 ? <FeedText key={i} it={it} f={f} color={k === 1 ? "#B9CCF8" : C.blue100} stamp={false} /> : null))}
                        </g>
                      ))
                    : null}
                  {items.map((it, i) =>
                    f >= it.at && it.bottom - S > WIN.top - 40 && it.y - S < WIN.bottom + 120 ? (
                      <g key={i}>
                        <FeedText it={it} f={f} color={C.blue} stamp />
                        {it.icon ? <IconEl icon={it.icon} f={f} x={RX} y={it.iconY} /> : null}
                      </g>
                    ) : null,
                  )}
                </g>
              </g>
            </g>
          </g>
        ) : null}

        {/* ---------------- left: the run of show ---------------- */}
        <g transform={leftXf}>
          <Label text="Run of show" x={LX} baseline={HEAD} frame={f} color={C.violet} exit={{ start: out, dur: 9 }} />
          {f < T.wipe[0] + 10 ? <Label text="Day 1" x={LX + 420} baseline={HEAD} frame={f} color={C.violet} anchor="end" exit={{ start: T.wipe[0], dur: 8 }} /> : null}
          <rect x={LX} y={RULE - 1} width={lerp(420, blockR - LX, rc) * (1 - prog(f, out, 10, "exit"))} height={3} fill={C.violet} />
          {phOut < 1 ? <rect x={LX - 34} y={phY - 62 + 70 * phOut} width={8} height={140 * (1 - phOut)} rx={4} fill={C.violet} /> : null}
          {LEFT.map((r, i) => {
            const y = ROWY(i);
            const tl = layoutText([r.time], TIME, LX, y);
            const dl = layoutText([r.text], DESC, LX, y + DESC_DY);
            const ex = { start: out + i, dur: 8 };
            const tick = prog(f, T.ticks[i], 8, "pen");
            const tickOut = prog(f, out + i, 7, "exit");
            const inked = f >= r.at || f >= T.ticks[i];
            const col = inked ? C.violet : C.violet200;
            return (
              <g key={i}>
                <TextBlock layout={tl} frame={f} color={col} exit={ex} />
                <TextBlock layout={dl} frame={f} color={col} exit={{ ...ex, start: ex.start + 1 }} />
                <Stroke d={`M${LX - 80} ${y - 30} L${LX - 64} ${y - 12} L${LX - 34} ${y - 52}`} range={[tickOut, tick]} width={10} color={C.blue} />
              </g>
            );
          })}
        </g>

        {/* the match: 11:00 lands level with 11:00 */}
        {f >= T.stop && f < T.wipe[0] + 2 ? (
          <Stroke d={`M${LX + 210} ${ROWY(4) - 26} L${RX - 24} ${ROWY(4) - 26}`} range={[prog(f, T.wipe[0] - 4, 6, "exit"), prog(f, T.stop + 1, 6, "pen")]} width={4} color={C.blue} />
        ) : null}

        {/* divider */}
        {rightOn ? <rect x={divX - divW / 2} y={0} width={divW} height={1920} fill={C.violet} /> : null}

        {/* payoff */}
        {f >= T.payoff && !showEnd ? <TextBlock layout={pay} frame={f} color={C.violet} reveal={{ start: T.payoff, stagger: 3, dur: 10, by: "word" }} exit={{ start: out, stagger: 1, dur: 9, by: "word" }} /> : null}
        {f >= T.dot - 10 && !showEnd ? <Dot x={stop.x} y={stop.y} r={stop.r} color={C.blue} xf={dropLandAt(f, T.dot, fps, { fromPx: 260, unit: stop.r / 12.75 })} /> : null}
      </g>

      {/* end card: the full stop hops in and becomes the E dot */}
      {showEnd ? <EndCard frame={f} fps={fps} beats={T.beats} heroFrom={stop} heroDepart={T.heroDepart} /> : null}
    </PheFrame>
  );
};
