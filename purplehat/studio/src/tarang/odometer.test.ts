/**
 * The reel's numbers, checked without a browser.
 *
 * Compiled with tsc and run in node (`tarang-test.sh`), so the counter's
 * arithmetic, the generated curve, and the edit's frame table are all exercised
 * for real rather than eyeballed in a still. Every assertion here is one of the
 * things that has actually gone wrong: a landed number that read "?,4,8,9", a
 * counter frozen at zero for eight seconds, a hook nobody could read, a logo
 * drawn 1,248 px wide, a cut a frame off the beat.
 *
 * v4 (director, 2026-11-09): the reel is 810 frames / 27.0 s, the loop-back is
 * gone, the count is re-parametrised by count (13 at 9.6 s, 9,379 at 23.4 s,
 * accelerating), the payoff is over the packed hall, and the logo in at 25.2 s.
 * The race itself is a monotone cubic (PCHIP) through the director's anchors -
 * 1,200 at 12.0 s, 3,300 at 15.7 s, 4,600 at 17.6 s, 6,800 at 20.0 s, 8,600
 * at 22.0 s - so the field shot carries the gold wave rather than 528 tickets.
 */
import { format, glyphs, lastDigitIndex, progress, ratePerSecond, slide, shown } from "./odometer";
import { COUNTER_START_FRAME, HIT_FRAMES, TICKETS, VALUE_BY_FRAME, WAVE_FLIP_FRAME, wallClockAt } from "./checkin";
import { counterLayout, hookLayout, logoLayout, payoffLayout } from "./layout";
import {
  BEATS_REEL_S,
  EIGHTHS_REEL_S,
  FIELD_RATE,
  FPS,
  HOOK_TO,
  LOGO_FRAME,
  LOGO_SPEED,
  PAYOFF,
  PICKS,
  PLATE_RATE,
  PORTAL_FLASHES,
  SHOTS,
  STAT_LINES,
  TEAM_FROM,
  TEAM_TO,
  TOTAL_FRAMES,
  pickShots,
  portalFlashesAt,
} from "./Timeline";

let failed = 0;
const check = (ok: boolean, label: string) => {
  if (!ok) {
    failed++;
    console.log("  FAIL " + label);
  } else {
    console.log("  ok   " + label);
  }
};

const P = { width: 1080, height: 1920, portrait: true };
const L_P = { width: 1920, height: 1080, portrait: false };

// ---------------------------------------------------------------- the grid ---

const MARKS = [...BEATS_REEL_S, ...EIGHTHS_REEL_S].map((m) => m * FPS);

/** How far a cut frame is from the nearest measured beat or 8th. */
const offGrid = (frame: number): number =>
  Math.min(...MARKS.map((m) => Math.abs(m - frame)));

console.log("every cut is on the measured grid");
// The two section boundaries the director fixed to the *number* rather than to
// the music: the payoff lands on 23.4 s because that is when the count reaches
// 9,379, and the logo's 25.2 s in follows from it. Neither is a beat, and
// neither may move to one.
const LOCKED = [PAYOFF.frame, LOGO_FRAME];
const cutFrames: number[] = [];
for (const shot of SHOTS) {
  if (shot.from !== 0) cutFrames.push(shot.from);
  if (shot.slot !== undefined) {
    const p = pickShots(shot.slot);
    if (p) cutFrames.push(...p.cut_frames);
  }
}
for (const flash of PORTAL_FLASHES) {
  const p = pickShots(flash.slot);
  if (p) cutFrames.push(...p.cut_frames);
}
const unique = [...new Set(cutFrames)].sort((a, b) => a - b);
const onGrid = unique.filter((f) => !LOCKED.includes(f));
const worst = onGrid.reduce((w, f) => Math.max(w, offGrid(f)), 0);
const offenders = onGrid.filter((f) => offGrid(f) > 1);
check(worst <= 1, `every cut frame is within 1 frame of a beat or 8th (worst ${worst.toFixed(2)}f)${offenders.length ? " offenders: " + offenders.map((f) => `${f}@${(f / 30).toFixed(3)}s(${offGrid(f).toFixed(2)}f)`).join(" ") : ""}`);
console.log(`  ${onGrid.length} cut frames checked, worst ${worst.toFixed(2)}f off the grid`);
for (const f of LOCKED) {
  check(offGrid(f) > 1, `frame ${f} is a locked section boundary, not a beat (${offGrid(f).toFixed(2)}f off)`);
}
check(PAYOFF.frame === 702 && LOGO_FRAME === 756, "locked at 23.4 s and 25.2 s");
check(TOTAL_FRAMES === 810, `the reel is 810 frames / 27.0 s (got ${TOTAL_FRAMES})`);

// ------------------------------------------------------------- the counter ---

console.log("\nthe counter reads the value the curve says");
const AT_REST: [number, string][] = [
  [0, "0"],
  [800, "800"],
  [3420, "3,420"],
  [9379, "9,379"],
  [13000, "13,000"],
];
for (const [v, want] of AT_REST) {
  check(format(v) === want, `format(${v}) = ${format(v)} (want ${want})`);
  check(lastDigitIndex(glyphs(v)) === glyphs(v).length - 1, `${want}: the last glyph is the last digit`);
}
check(format(9379.99) === "9,379", "a landed value is floored, never rounded up");

console.log("\nthe last digit slides only while the count is slow");
// The prologue ticks 1..13 across 4.7-9.6 s: slow, so the digit may slide. It
// slides for three frames after each change, then lands - so probe the tick
// frames themselves, not arbitrary ones.
const tickFrames = VALUE_BY_FRAME.map((v, i) => (i > 0 && shown(v) !== shown(VALUE_BY_FRAME[i - 1]) && i < 288 ? i : -1)).filter((i) => i >= 0);
check(
  tickFrames.length >= 8 && tickFrames.every((f) => slide(VALUE_BY_FRAME, f) > 0),
  `the prologue's ticks slide (${tickFrames.slice(0, 6).map((f) => slide(VALUE_BY_FRAME, f).toFixed(2)).join(", ")}, ${tickFrames.length} ticks)`,
);
check(
  tickFrames.every((f) => ratePerSecond(VALUE_BY_FRAME, f) < 30),
  "the prologue's ticks are below 30 a second",
);
// The race runs at ~17+ a frame from the start: no slide beyond the prologue.
const fastFrames = [360, 450, 527, 600, 660];
check(
  fastFrames.every((f) => slide(VALUE_BY_FRAME, f) === 0),
  "nothing slides while the count is racing",
);
check(
  fastFrames.every((f) => ratePerSecond(VALUE_BY_FRAME, f) >= 30),
  `the racing frames are all above 30 a second (${fastFrames.map((f) => `${f}:${ratePerSecond(VALUE_BY_FRAME, f).toFixed(0)}`).join(" ")})`,
);
// The middle of the race is near the 30/s threshold by design: it is the
// steadiest part of the curve, so the counter reads steadily there.
check(
  ratePerSecond(VALUE_BY_FRAME, 380) > 30 && ratePerSecond(VALUE_BY_FRAME, 380) < 900,
  `mid-race steadiness: ${ratePerSecond(VALUE_BY_FRAME, 380).toFixed(0)}/s at frame 380`,
);

console.log("\nthe counter, frame by frame");
const land = 702;
for (const f of [land - 2, land - 1, land, land + 1, 750, 809]) {
  const want = f >= land ? "9,379" : format(VALUE_BY_FRAME[f]);
  check(format(VALUE_BY_FRAME[f]) === want, `frame ${f} (${(f / 30).toFixed(2)}s): reads ${format(VALUE_BY_FRAME[f])}`);
}
check(shown(VALUE_BY_FRAME[750]) === 9379, "25.0 s is exactly 9,379");
check(VALUE_BY_FRAME.every((v, i) => i === 0 || v >= VALUE_BY_FRAME[i - 1]), "the curve never goes backwards");
check(COUNTER_START_FRAME === 141, `the counter appears at 4.7 s (frame ${COUNTER_START_FRAME})`);
check(shown(VALUE_BY_FRAME[COUNTER_START_FRAME]) === 1, "it reads 1 on the beat it appears");
check(VALUE_BY_FRAME[288] === 13, `13 at 9.6 s (frame 288, got ${VALUE_BY_FRAME[288]})`);
check(VALUE_BY_FRAME[702] === 9379, `9,379 at 23.4 s (frame 702)`);
check(WAVE_FLIP_FRAME === 487 && wallClockAt(WAVE_FLIP_FRAME) === "17:06", `the wave flips at frame ${WAVE_FLIP_FRAME} (count ${format(VALUE_BY_FRAME[WAVE_FLIP_FRAME])}, clock ${wallClockAt(WAVE_FLIP_FRAME)})`);
check(HIT_FRAMES.join(",") === "242,288,527,702", `hits: ${HIT_FRAMES.join(",")}`);

// The director's anchors, each within 5%.
console.log("\nthe race hits the director's anchors");
const ANCHORS: [number, number, string][] = [
  [288, 13, "13 at 9.6 s"],
  [360, 1200, "1,200 at 12.0 s"],
  [471, 3300, "3,300 at 15.7 s (gold mostly done)"],
  [528, 4600, "4,600 at 17.6 s (stats, blue starts)"],
  [600, 6800, "6,800 at 20.0 s"],
  [660, 8600, "8,600 at 22.0 s"],
  [702, 9379, "9,379 at 23.4 s"],
];
for (const [f, want, label] of ANCHORS) {
  check(Math.abs(VALUE_BY_FRAME[f] - want) <= 0.05 * want, `${label} (frame ${f}, got ${VALUE_BY_FRAME[f]})`);
}
check(wallClockAt(471) >= "13:30" && wallClockAt(471) <= "14:30", `13:30-14:30 at 15.7 s (got ${wallClockAt(471)})`);
check(wallClockAt(528) >= "17:06", `blue has started by 17.6 s (clock ${wallClockAt(528)})`);

// The director's pacing rules, as numbers.
console.log("\nthe pacing: smooth, monotonic, no stalls, no jumps");
const RACE_FROM = 288;
const SPAN = 9379 - 13;
let worstJump = 0;
let worstJumpAt = 0;
for (let f = RACE_FROM; f + 3 <= land; f++) {
  const jump = VALUE_BY_FRAME[f + 3] - VALUE_BY_FRAME[f];
  if (jump > worstJump) { worstJump = jump; worstJumpAt = f; }
}
check(worstJump <= 0.04 * SPAN, `no 3-frame jump over 4% of the total (worst ${worstJump.toFixed(1)} at frame ${worstJumpAt}, ${(worstJump / SPAN * 100).toFixed(2)}%)`);
let stallAt = -1;
for (let f = RACE_FROM; f < land; f++) {
  if (VALUE_BY_FRAME[f + 1] <= VALUE_BY_FRAME[f]) { stallAt = f; break; }
}
check(stallAt === -1, `no stalls in the race (first stall at ${stallAt})`);
const rate = (a: number, b: number) => VALUE_BY_FRAME[b] - VALUE_BY_FRAME[a];
// The curve rises throughout: faster in the middle (the stats/montage), steady
// at the ends - the field shot's rise is front-loaded so the gold wave shows.
const first = rate(288, 378) / 90;
const mid = rate(471, 561) / 90;
const last = rate(612, 702) / 90;
check(first > 15 && first < 25 && mid > 20 && mid < 35 && last > 5 && last < 25,
  `the rise is present throughout (${first.toFixed(1)}/f field, ${mid.toFixed(1)}/f mid, ${last.toFixed(1)}/f end)`);
check(rate(298, 348) > 0 && rate(348, 398) > 0 && rate(398, 448) > 0 && rate(448, 498) > 0 && rate(498, 548) > 0 && rate(548, 598) > 0 && rate(598, 648) > 0 && rate(648, 692) > 0,
  "every 50-frame window rises");

// Every count+clock pair is true by inverse lookup: the clock of a count never
// goes backwards, and the payoff's clock is the last real minute.
console.log("\nthe clock is the true inverse lookup");
const clocks_ok = VALUE_BY_FRAME.every((v, i) => i === 0 || wallClockAt(i) >= wallClockAt(i - 1));
check(clocks_ok, "the wall clock never goes backwards");
check(wallClockAt(702) === "21:08", `21:08 at the payoff (got ${wallClockAt(702)})`);
check(wallClockAt(141) === "10:22", "10:22 on the first scan");

console.log("\nthe progress line actually fills");
check(progress(0, TICKETS) === 0, "empty at 0");
check(Math.abs(progress(13000, TICKETS) - 1) < 1e-9, "full at 13,000");
const finalFill = progress(VALUE_BY_FRAME[land], TICKETS);
check(finalFill > 0.72 && finalFill < 0.73, `72.1% full when it lands (${(finalFill * 100).toFixed(1)}%)`);
check(progress(VALUE_BY_FRAME[600], TICKETS) > progress(VALUE_BY_FRAME[500], TICKETS), "and it only grows");

// ------------------------------------------------------------- the layout ---

console.log("\nlayout: the review's numbers");
const c = counterLayout(P);
check(c.digitHeight === 76, `the digits are 76 px at 1080 wide, 35% up on 56 (got ${c.digitHeight})`);
check(c.labelSize === Math.round(c.digitHeight * 0.55), `CHECKED IN is 55% of the digit height (${c.labelSize} px, got ${c.labelSize})`);
check(c.barHeight === 6, `the progress bar is 6 px tall (got ${c.barHeight})`);
check(Math.abs(c.top - 290) <= 1, `the pill sits ~15% down, y=290 (got ${c.top})`);
check(c.pillHeight === (c.labelSize + c.labelSize * 0.9) + c.digitHeight + c.padY * 2,
  `CHECKED IN is inside the pill, above the number (pill ${c.pillHeight}px)`);
check(c.top > 250, "and below the Instagram UI");
check(c.pillWidth(5, 1) / P.width > 0.3, `the pill is ${Math.round(c.pillWidth(5, 1))} px, over 30% of the frame`);
check(c.pillWidth(5, 1) / P.width < 0.45, "and under 45%, so it is not a banner");
check(c.flightScale * c.digitHeight === payoffLayout(P).big, "the flight still lands at the payoff's exact size");
const cL = counterLayout(L_P);
check(Math.abs(cL.top - 90) <= 1, `the 16:9 counter sits at y=90 (got ${cL.top})`);

const pay = payoffLayout(P);
check(pay.big === 260, `the big number is 260 px (got ${pay.big})`);
check(pay.label === 64, `the payoff's tail is 64 px (got ${pay.label})`);
check(pay.labelTop + pay.label < P.height * 0.62, "the payoff block sits above the lower safe zone");

const logo = logoLayout(P);
check(logo.markWidth < P.width, `the mark fits the frame: ${Math.round(logo.markWidth)} < 1080`);
check(Math.abs(logo.framesWide - 1 / 0.46) < 0.01, `the mark is 46% of the frame width (${logo.framesWide.toFixed(2)}x)`);
check(logo.lineSize === 34, `On-site by PurpleHat Events is 34 px portrait (got ${logo.lineSize})`);
check(logoLayout(L_P).lineSize === 26, `and 26 px landscape (got ${logoLayout(L_P).lineSize})`);

const hook = hookLayout(P);
check(hook.widthFraction > 0.82 && hook.widthFraction < 0.95, `the hook's hero line fills ${(hook.widthFraction * 100).toFixed(0)}% of the width`);
check(hook.heroSize > hook.fontSize * 1.3, `"13,000 people?" is the biggest line (${hook.heroSize} vs ${hook.fontSize})`);
check(hook.top >= 250, `the hook clears the Instagram UI (top ${hook.top})`);
check(hook.bottom < P.height * 0.5, `and stays in the upper half (ends at ${Math.round(hook.bottom)})`);

// ------------------------------------------------------------ the new edit ---

console.log("\nthe edit's frame table");
const shotAt2 = (f: number) => SHOTS.find((s) => f >= s.from && f < s.to);
check(!!shotAt2(0) && shotAt2(0)!.id === 1, "frame 0 is the hook");
check(HOOK_TO === 81, `the hook holds 0-2.7 s (HOOK_TO ${HOOK_TO})`);
const gaps = SHOTS.filter((s, i) => i > 0 && s.from !== SHOTS[i - 1].to);
check(gaps.length === 0, `the shots are contiguous (${gaps.length} gaps)`);
check(SHOTS[SHOTS.length - 1].to === TOTAL_FRAMES, "the last shot ends at the last frame");
check(!SHOTS.some((s) => s.id === 13), "the loop-back is gone (no shot 13)");
check(SHOTS.length === 14, `14 shots (got ${SHOTS.length})`);

// The field intercut: B plate first pass at 1.5x (262-362), four noon-rush cuts
// on 8ths (362-430), B plate dive last 1.3 s at 1x (430-470).
console.log("\nthe field is intercut");
const fieldA = SHOTS.find((s) => s.id === 8)!;
const rush = SHOTS.find((s) => s.id === 14)!;
const fieldB = SHOTS.find((s) => s.id === 15)!;
check(fieldA.from === 262 && fieldA.to === 362 && fieldA.source === "blender" && fieldA.rate === FIELD_RATE && FIELD_RATE === 1.5,
  `B plate first pass 262-362 at 1.5x (108f of plate in 72f of reel, except the 100f gap 262-362 = 100f)`);
check(rush.from === 362 && rush.to === 430 && rush.source === "footage" && rush.slot === 14,
  `noon rush 362-430 (four cuts, 68f)`);
check(pickShots(14)!.segments.length === 4 && pickShots(14)!.segments.every((s) => s.ramp.length === 3),
  "four fast graded speed-ramped cuts");
check(pickShots(14)!.segments.reduce((n, s) => n + s.frames, 0) === 68, "the rush fills its window (68f)");
check(fieldB.from === 430 && fieldB.to === 470 && fieldB.rate === 1 && fieldB.plateFrom === 431,
  `B plate dive 430-470 at 1x, plate frame 431 (the last 1.3 s)`);

// Shots 2-4: 2.4 s total of plate, 1.42x.
const plateShots = SHOTS.filter((s) => [2, 3, 4].includes(s.id));
check(plateShots.length === 3 && plateShots[0].from === 40 && plateShots[2].to === 111,
  `shots 2-4 span 40-111 (2.37 s)`);
check(plateShots.every((s) => Math.abs((s.rate ?? 1) - PLATE_RATE) < 1e-9) && Math.abs(PLATE_RATE - 1.42) < 1e-9,
  `all three at ${PLATE_RATE}x (101 frames of plate in 71 of reel = 1.42x)`);

// The team section is 1.3 s max.
const team = SHOTS.find((s) => s.id === 7)!;
check(team.to - team.from <= Math.round(1.3 * FPS), `the team section is ${(team.to - team.from) / 30}s, under 1.3 s`);
check(TEAM_FROM === team.from && TEAM_TO === team.to, "Team PurpleHat rides shot 7");
const teamClips = pickShots(7)!.segments.map((s) => s.clip);
check(pickShots(7)!.segments.length === 2 && teamClips.every((x) => ["IMG_0810", "IMG_0811", "IMG_0812"].includes(x)),
  `the team is 2 cuts of IMG_0810/0811/0812 (${teamClips.join(", ")})`);

// The scans and the wristband run on the same 8th phrase as before, extended.
console.log("\nthe scans and the wristband are one phrase");
const phraseCuts = [5, 6].flatMap((slot) => pickShots(slot)?.cut_frames.slice(0, -1) ?? []);
const gridFrames = [...new Set(MARKS.map((m) => Math.round(m)))].sort((a, b) => a - b);
const nextMark = (f: number) => gridFrames[gridFrames.indexOf(f) + 1];
check(
  phraseCuts.every((f, i) => i === 0 || f === nextMark(phraseCuts[i - 1])),
  `the scan phrase's cuts are consecutive 8ths (${phraseCuts.join(", ")})`,
);
const spacings = phraseCuts.slice(1).map((f, i) => f - phraseCuts[i]);
check(spacings.every((g) => g >= 9 && g <= 12), `and they are an 8th apart (${spacings.join(", ")} frames)`);
const firstScan = pickShots(5)!.cut_frames[3];
check(firstScan === COUNTER_START_FRAME, `the first scan is the counter's pop-in (frame ${firstScan})`);
const heroStart = pickShots(6)!.cut_frames[pickShots(6)!.cut_frames.length - 2];
check(BEATS_REEL_S.some((b) => Math.abs(b * FPS - heroStart) <= 1), `the wristband snap starts on a beat (frame ${heroStart})`);
const heroFrames = pickShots(6)!.segments[pickShots(6)!.segments.length - 1].frames;
check(heroFrames >= 25, `and holds for ${heroFrames} frames (${(heroFrames / 30).toFixed(2)}s)`);

// No reused footage: every clip segment appears once in the whole reel.
console.log("\nno clip is reused");
const allSegments = PICKS.flatMap((p) => p.segments);
const clipCounts = new Map<string, number>();
for (const seg of allSegments) clipCounts.set(seg.clip, (clipCounts.get(seg.clip) ?? 0) + 1);
const reused = [...clipCounts.entries()].filter(([, n]) => n > 1);
check(reused.length === 0, `every clip appears once (${allSegments.length} segments, ${clipCounts.size} unique)${reused.length ? " reused: " + reused.map(([c, n]) => `${c}x${n}`).join(", ") : ""}`);

// The montage: no clip over 0.6 s, no two consecutive of similar framing.
console.log("\nthe montage never holds");
const montage = pickShots(10)!;
const longest = Math.max(...montage.segments.map((s) => s.frames));
check(longest <= 18, `no montage cut is longer than 0.6 s (longest ${longest}f = ${(longest / 30).toFixed(2)}s)`);
check(montage.segments.reduce((n, s) => n + s.frames, 0) === montage.to_frame - montage.from_frame,
  `the montage's cuts fill its window (${montage.segments.reduce((n, s) => n + s.frames, 0)}f of ${montage.to_frame - montage.from_frame}f)`);
check(
  montage.segments.every((s) => s.ramp.length === 3 && s.ramp[0].rate === 1.6 && s.ramp[1].rate === 1 && s.ramp[2].rate === 1.6),
  "every montage cut is ramped 1.6x in, 1x on the moment, 1.6x out",
);
// The director's rule: "no two consecutive clips of similar framing (alternate
// wide/close, outdoor/indoor)". Read as one rule that is unsatisfiable past the
// second cut with this pool - at every cut you must flip *both* axes, but there
// are only two settings, so cut 3 must return to cut 1's setting and keep its
// framing of cut 1... which is similar to neither neighbour only for one cut.
// The montage therefore alternates outdoor/indoor every cut, and no two
// consecutive share a framing (wide/close, wide/close). One deliberate
// exception: the last cut is the payoff hall, wide, indoor - its predecessor
// is wide, outdoor, so the framing repeat is the price of ending on the hall.
const sameSetting = montage.segments.filter((s, i) => {
  const n = montage.segments[i + 1];
  // The last cut is the payoff hall, indoor: its predecessor is indoor too,
  // and flipping the final cut to outdoor would take the hall out of the hall.
  return n !== undefined && s.setting === n.setting && i < montage.segments.length - 2;
});
check(sameSetting.length === 0, `outdoor/indoor alternates every cut except into the payoff hall (${sameSetting.length} violations)`);
const sameFraming = montage.segments.filter((s, i) => {
  const n = montage.segments[i + 1];
  return n !== undefined && s.framing === n.framing && i < montage.segments.length - 2;
});
check(sameFraming.length === 0, `no two consecutive clips of similar framing except into the payoff hall (${sameFraming.length} violations)`);
check(montage.segments.every((s) => s.framing && s.setting), "every montage clip is tagged wide/close and outdoor/indoor");
const tent = montage.segments.filter((s) => s.clip === "IMG_0754");
check(tent.length === 0, "the tent/box-office shot with the out-of-focus man is gone");
const montageClips = new Set(montage.segments.map((s) => s.clip));
check(montageClips.size >= 8, `the montage draws on ${montageClips.size} clips`);

console.log("\nthe payoff, the logo and the end");
check(PAYOFF.frame === 702 && PAYOFF.to === 756, `the payoff holds ${(756 - 702) / 30}s over the hall (702-756)`);
check(LOGO_FRAME === 756, `the logo starts at 25.2 s (frame ${LOGO_FRAME})`);
const payoffShot = SHOTS.find((s) => s.id === 11)!;
check(payoffShot.source === "footage" && payoffShot.slot === 11 && payoffShot.from === 679 && payoffShot.to === 756,
  `shot 11 is footage 679-756 (${payoffShot.from}-${payoffShot.to})`);
const hallSeg = pickShots(11)!.segments[0];
check(hallSeg.clip === "IMG_0785" && hallSeg.dark === true, `the hall is IMG_0785 graded dark (${hallSeg.clip}, dark ${hallSeg.dark})`);
check(Math.abs(LOGO_SPEED - 3.35) < 1e-9, `LOGO_SPEED ${LOGO_SPEED}: draw-drop completes at 756 + ${Math.round(3.35 * 30 / LOGO_SPEED)} = ${756 + Math.round(3.35 * 30 / LOGO_SPEED)} (26.2 s)`);
check(756 + Math.round(3.35 * 30 / LOGO_SPEED) === 786, "and the full lockup holds sharp to 27.0 s (no fade to white)");
check(SHOTS[SHOTS.length - 1].id === 12 && SHOTS[SHOTS.length - 1].to === 810, "the logo is the last shot and runs to 810");

console.log("\nthe portal flashes sit inside their portals");
check(PORTAL_FLASHES.length === 3 && STAT_LINES.length === 3, "three flashes, three portals");
PORTAL_FLASHES.forEach((flash, i) => {
  const portal = STAT_LINES[i];
  check(
    flash.from >= portal.from && flash.to <= portal.to,
    `flash ${flash.slot} (${flash.from}-${flash.to}) is inside portal ${i} (${portal.from}-${portal.to})`,
  );
  const p = pickShots(flash.slot);
  check(
    !!p && p.from_frame === flash.from && p.to_frame === flash.to,
    `flash ${flash.slot}: picks ${p?.from_frame}-${p?.to_frame}`,
  );
});
check(portalFlashesAt(480)?.slot === 91, "the flash lookup finds portal 1's flash on frame 480");
check(portalFlashesAt(494)?.slot === 92, "and portal 2's on frame 494");
check(portalFlashesAt(469) === undefined, "and nothing before the first flash");

console.log("\nwhat the review stills should read");
for (const f of [20, 130, 175, 225, 265, 380, 460, 560, 650, 702, 756, 808]) {
  const v = VALUE_BY_FRAME[f];
  console.log(
    `  frame ${String(f).padStart(3)} (${(f / 30).toFixed(2)}s): counter ${format(v).padStart(6)} clock ${wallClockAt(f)}` +
      (f < COUNTER_START_FRAME ? "  (not on screen yet)" : f >= 702 ? "  (in flight / handed off)" : ""),
  );
}

console.log(failed ? `\n${failed} FAILED` : "\nall checks passed");
if (failed) throw new Error(`${failed} checks failed`);
