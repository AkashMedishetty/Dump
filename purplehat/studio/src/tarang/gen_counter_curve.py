#!/usr/bin/env python3
"""
Generate src/tarang/checkin.ts: the counter's value for every frame of the reel.

The counter is not a widget and not a number that counts up at a constant rate.
It replays **the real check-in timeline of 04/11**, compressed into the reel: the
cumulative per-minute running total from data/stats.json (10:22, the first scan,
to 21:08, the last).

## The director's re-parametrisation (2026-11-09, v4)

The previous warp mapped reel *time* onto wall-clock *time* piecewise-linearly.
That produced the review's two complaints: a stall in the real lull
(3,631 -> 3,634 across a second of screen time, which reads as a glitch) and
vertical jumps where a compressed peak hour landed. The curve is now
parametrised **by count, not by clock**:

* 0-9.6 s (frames 0-288): the prologue. 0 until the first scan at 4.7 s
  (frame 141, the shot-5 cut), then 1..13, ticking slowly to 13 at 9.6 s.
  The counter pops in on the first scan, as before.
* 9.6-23.4 s (frames 288-702): count 13 -> 9,379 on a monotone cubic (PCHIP,
  Fritsch-Carlson) through the director's anchors - 1,200 at 12.0 s, 3,300 at
  15.7 s (the gold wave mostly done), 4,600 at 17.6 s, 6,800 at 20.0 s, 8,600
  at 22.0 s. The field shot (9.6-15.7 s) therefore carries ~3,300 tickets, so
  the noon gold wave is visible on the floor. The largest three-frame step is
  ~1.0% of the 9,366 total (under the 4% rule), and every frame advances the
  count - no stalls, no jumps. (v4 used an exponential ease, E(u) =
  (e^(5u) - 1)/(e^5 - 1), which was too back-loaded: only 528 by 15.7 s.)
* 23.4-27.0 s (frames 702-810): held at 9,379. The count lands over the
  packed-hall footage; the reel is 810 frames (27.0 s) and the loop-back
  segment is gone.

## The clock stays true

The floor clock in Blender is **not** a second warp. For each displayed count
the clock is the real wall-clock minute at which that many people had actually
checked in - an inverse lookup on the real cumulative curve (the first minute
whose cumulative total reaches the count). So every count+clock pair in
counter_curve.json is a pair that really occurred, even though the reel no
longer spends screen time in proportion to real time. The wave is the same
lookup: gold for counts reached before 16:39, blue after.

The real day ends at 9,372 event rows but the verified figure is 9,379 checked
in (the seven staff badges are logged but not counted). The curve is normalised
by 9379/9372 = 1.000747 so it lands on the published number, not the row count.
For the inverse lookup the normalised count is divided back by the scale, so
9,379 maps to the 21:08 minute, the last minute of the real day.

The same table is written to data/counter_curve.json as
[{reel_s, clock, count, wave}] at 30 fps, so Blender's floor clock and its ticket
flips read the identical mapping rather than approximating it. 810 entries.

Stdlib only. Run from the project root:
    python3 src/tarang/gen_counter_curve.py
"""
from __future__ import annotations

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARANG = os.environ.get(
    "TARANG_REEL",
    os.path.abspath(os.path.join(HERE, "..", "..", "..", "tarang-reel")),
)
STATS = os.path.join(TARANG, "data", "stats.json")
OUT = os.path.join(HERE, "checkin.ts")
# Blender reads this one: the floor clock and the ticket waves must not be a
# second interpretation of the same day.
CURVE_JSON = os.path.join(TARANG, "data", "counter_curve.json")
CURVE_FALLBACK = os.path.join(HERE, "counter_curve.json")

FPS = 30
TOTAL_FRAMES = 810  # 27.0 s, both masters; the loop-back is gone
GOLD = "Slot 1 (Gold)"
BLUE = "Slot 2 (Blue)"
TARGET = 9379  # verified checked in; the CSV holds 9,372 event rows

# The race is a monotone cubic (PCHIP, Fritsch-Carlson) through these anchors,
# not a one-parameter ease: the director's 2026-11-09 note is that the v4
# exponential was too back-loaded (528 by 15.7 s, so the gold wave barely
# appears in the field shot). Anchors are (frame, count), all within +-5% of
# the director's figures: 13 at 9.6 s, ~1,200 at 12.0, ~3,300 at 15.7, ~4,600
# at 17.6, ~6,800 at 20.0, ~8,600 at 22.0, 9,379 exactly at 23.4.
RACE_ANCHORS = [
    (288, 13.0),
    (360, 1200.0),
    (471, 3300.0),
    (528, 4600.0),
    (600, 6800.0),
    (660, 8600.0),
    (702, float(TARGET)),
]


def pchip_slopes(pts: list[tuple[float, float]]) -> list[float]:
    """Fritsch-Carlson slopes: monotone between every pair of anchors."""
    n = len(pts)
    h = [pts[i + 1][0] - pts[i][0] for i in range(n - 1)]
    delta = [(pts[i + 1][1] - pts[i][1]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if delta[i - 1] * delta[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]
            w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / delta[i - 1] + w2 / delta[i])

    def endpoint(h0: float, h1: float, d0: float, d1: float) -> float:
        mm = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
        if mm * d0 <= 0:
            return 0.0
        if d0 * d1 < 0 and abs(mm) > 3 * abs(d0):
            return 3 * d0
        return mm

    m[0] = endpoint(h[0], h[1], delta[0], delta[1])
    m[-1] = endpoint(h[-1], h[-2], delta[-1], delta[-2])
    return m


RACE_SLOPES = pchip_slopes(RACE_ANCHORS)


def pchip(x: float) -> float:
    """The race curve at frame x (clamped to the anchor range)."""
    if x <= RACE_ANCHORS[0][0]:
        return RACE_ANCHORS[0][1]
    if x >= RACE_ANCHORS[-1][0]:
        return RACE_ANCHORS[-1][1]
    for i in range(len(RACE_ANCHORS) - 1):
        x0, y0 = RACE_ANCHORS[i]
        x1, y1 = RACE_ANCHORS[i + 1]
        if x0 <= x <= x1:
            hh = x1 - x0
            t = (x - x0) / hh
            h00 = 2 * t**3 - 3 * t**2 + 1
            h10 = t**3 - 2 * t**2 + t
            h01 = -2 * t**3 + 3 * t**2
            h11 = t**3 - t**2
            return h00 * y0 + hh * h10 * RACE_SLOPES[i] + h01 * y1 + hh * h11 * RACE_SLOPES[i + 1]
    return RACE_ANCHORS[-1][1]


# Locked frames.
COUNTER_START = 141  # 4.7 s: the first scan, shot 5's first cut (on the beat)
COUNTER_PROLOGUE_END = 288  # 9.6 s = 13
COUNTER_LAND = 702  # 23.4 s = 9,379
COUNTER_OUT = 756  # 25.2 s: the counter leaves with the logo
# Phase hits the counter takes its 4% kick on. 9.6, 17.6 and 23.4 stay from the
# beat sheet; 8.0 is now the team shot's first cut (232 is 7.73 s, snapped to
# the 8.058 beat at 242 the kick frame).
HITS = [242, 288, 527, 702]  # 8.06, 9.6, 17.56, 23.4 s
# First real minute that is Blue-dominant and stays that way.
WAVE_FLIP = "16:39"
PROLOGUE_COUNTS = [1, 2, 3, 3, 4, 4, 5, 6, 7, 8, 10, 11, 13]  # real 10:22-11:00 per-minute totals

SAMPLES = [0.0, 1.3, 4.0, 4.7, 9.6, 10.5, 12.0, 13.5, 15.0, 15.7, 17.6,
           18.5, 20.0, 22.0, 23.4, 25.2, 27.0]


def minutes_of_day(key: str) -> int:
    hh, mm = key.split(":")
    return int(hh) * 60 + int(mm)


def main() -> int:
    stats = json.load(open(STATS, encoding="utf-8"))
    pm = stats["event_day"]["per_minute"]
    keys = sorted(pm, key=minutes_of_day)
    idx_of = {k: i for i, k in enumerate(keys)}

    if WAVE_FLIP not in idx_of:
        raise SystemExit(f"{WAVE_FLIP} is not a minute in the data")

    cum, run = [], 0
    for k in keys:
        run += pm[k]["total"]
        cum.append(run)
    raw_end = cum[-1]
    scale = TARGET / raw_end

    # Inverse lookup: the first real minute whose cumulative total reaches the
    # (un-normalised) count. This is the clock attached to every count.
    def clock_for_count(count: float) -> str:
        raw = count / scale
        for i, c in enumerate(cum):
            if c >= raw:
                return keys[i]
        return keys[-1]

    def wave_for_count(count: float) -> str:
        return "gold" if minutes_of_day(clock_for_count(count)) < minutes_of_day(WAVE_FLIP) else "blue"

    # --- Build the count curve, frame by frame. ---
    values: list[float] = []
    for f in range(TOTAL_FRAMES):
        if f < COUNTER_START:
            v = 0.0
        elif f <= COUNTER_PROLOGUE_END:
            # The prologue ticks through the real 10:22-11:00 per-minute totals
            # (13 distinct values over 147 frames): visibly, a few frames a tick.
            span = max(1, COUNTER_PROLOGUE_END - COUNTER_START)
            frac = (f - COUNTER_START) / span
            j = min(len(PROLOGUE_COUNTS) - 1, int(frac * len(PROLOGUE_COUNTS)))
            # Smooth within each real minute rather than stepping: linear across
            # the minute the count belongs to.
            base = PROLOGUE_COUNTS[j]
            nxt = PROLOGUE_COUNTS[min(j + 1, len(PROLOGUE_COUNTS) - 1)]
            step = (frac * len(PROLOGUE_COUNTS)) - j
            v = float(base) + (nxt - base) * step
            if f == COUNTER_PROLOGUE_END:
                v = float(PROLOGUE_COUNTS[-1])
        elif f <= COUNTER_LAND:
            v = pchip(f)
        else:
            v = float(TARGET)
        values.append(min(round(v, 1), float(TARGET)))

    # Monotone, landing exactly on the locked anchors.
    for i in range(1, len(values)):
        values[i] = max(values[i], values[i - 1])
    values[COUNTER_PROLOGUE_END] = 13.0
    for i in range(COUNTER_LAND, TOTAL_FRAMES):
        values[i] = float(TARGET)

    # No stalls in the race and no jumps over 4% of the total in any 3 frames.
    # PCHIP is monotone by construction and the worst 3-frame step on these
    # anchors is ~1%; assert both so a future edit of the anchors fails loudly
    # here rather than on a phone. The anchors are also asserted against the
    # director's figures (+-5%) so they cannot drift silently.
    span_count = float(TARGET) - 13.0
    for f in range(COUNTER_PROLOGUE_END, COUNTER_LAND - 3):
        if values[f + 3] - values[f] <= 0:
            raise SystemExit(f"stall at frame {f}")
        if values[f + 3] - values[f] > 0.04 * span_count:
            raise SystemExit(f"jump over 4% at frame {f}: {values[f + 3] - values[f]}")
    for frame, want in [(288, 13), (360, 1200), (471, 3300), (528, 4600), (600, 6800), (660, 8600)]:
        got = values[frame]
        if abs(got - want) > 0.05 * want:
            raise SystemExit(f"anchor at frame {frame}: got {got}, want {want} (+-5%)")

    clocks = [clock_for_count(v) for v in values]
    waves = [wave_for_count(v) for v in values]
    flip_frame = next((i for i, w in enumerate(waves) if w == "blue"), TOTAL_FRAMES)
    # The flip is a property of the count, not the clock: 16:39 is the first
    # Blue minute, and counts past it are blue. Keep WAVE_FLIP_FRAME as the
    # frame the count first goes blue, for checkin.ts parity with the old file.
    for i in range(flip_frame, TOTAL_FRAMES):
        if waves[i] != "blue":
            raise SystemExit(f"wave flickers back at frame {i}")

    hourly: dict[str, list[int]] = {}
    for k in keys:
        acc = hourly.setdefault(k.split(":")[0], [0, 0])
        acc[0] += pm[k]["by_category"].get(GOLD, 0)
        acc[1] += pm[k]["by_category"].get(BLUE, 0)
    wave_note = ", ".join(
        f"{h} {'gold' if g >= b else 'blue'} ({g}/{b})" for h, (g, b) in sorted(hourly.items())
    )

    table = "\n".join(
        "  " + " ".join(f"{v:g}," for v in values[i : i + 12])
        for i in range(0, TOTAL_FRAMES, 12)
    )

    out = f'''/**
 * GENERATED by gen_counter_curve.py - do not edit by hand.
 *
 * The real check-in timeline of 04/11 ({keys[0]} -> {keys[-1]}, {len(keys)} minutes,
 * {raw_end} raw events), normalised to the verified {TARGET} checked in and
 * re-parametrised **by count, not by clock** (director, 2026-11-09, v4):
 *
 *   0-4.7 s       0 (the counter pops in on the first scan)
 *   4.7-9.6 s     1 -> 13, ticking through the real 10:22-11:00 minutes
 *   9.6-23.4 s    13 -> {TARGET} on a monotone cubic (PCHIP) through
 *                 1,200 at 12.0 s, 3,300 at 15.7 s, 4,600 at 17.6 s,
 *                 6,800 at 20.0 s, 8,600 at 22.0 s (no stalls, no 3-frame
 *                 jump over 4% of the total)
 *   23.4-27.0 s   held at {TARGET}
 *
 * The wall clock attached to each count (see WALL_ANCHORS / wallClockAt) is
 * the inverse lookup on the real cumulative curve: the first real minute at
 * which that count had been reached, so every count+clock pair in
 * counter_curve.json really occurred. The wave flips gold -> blue at the
 * 16:39 minute, the first Blue-dominant one.
 *
 * Hourly Gold/Blue check-ins, the evidence for the wave: {wave_note}
 */

/** Total tickets. The progress line fills toward this. */
export const TICKETS = {13000};

/** Check-ins at every frame of the reel, to one decimal. Index = frame. */
export const VALUE_BY_FRAME: number[] = [
{table}
];

/** The counter pops in at 4.7 s with the first scan and lands on {TARGET} at 23.4 s. */
export const COUNTER_START_FRAME = {COUNTER_START};
export const COUNTER_LAND_FRAME = {COUNTER_LAND};
export const COUNTER_OUT_FRAME = {COUNTER_OUT};

/** Phase hits from the beat sheet, where the counter takes its 2-frame 4% kick. */
export const HIT_FRAMES: number[] = {json.dumps(HITS)};

/** The wave dot turns from the noon wave's gold to the 5 pm wave's blue here. */
export const WAVE_FLIP_FRAME = {flip_frame};

/** Reel frame -> wall clock, by inverse lookup on the real day: the first real
 *  minute at which that frame's count had been reached. */
export const CLOCK_BY_FRAME: string[] = [{", ".join(json.dumps(c) for c in clocks)}];

/** The wall clock the counter is replaying at this frame. */
export const wallClockAt = (frame: number): string =>
  CLOCK_BY_FRAME[Math.max(0, Math.min(CLOCK_BY_FRAME.length - 1, frame))] ?? "{clocks[-1]}";
'''

    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)

    payload = json.dumps(
        [
            {
                "reel_s": round(f / FPS, 4),
                "clock": clocks[f],
                "count": int(values[f]),
                "wave": waves[f],
            }
            for f in range(TOTAL_FRAMES)
        ],
        indent=1,
    ) + "\n"
    try:
        with open(CURVE_JSON, "w", encoding="utf-8") as fh:
            fh.write(payload)
        print(f"Wrote {CURVE_JSON} ({TOTAL_FRAMES} entries)")
    except OSError as exc:
        with open(CURVE_FALLBACK, "w", encoding="utf-8") as fh:
            fh.write(payload)
        print(f"Could not write {CURVE_JSON} ({exc}).")
        print(f"Wrote {CURVE_FALLBACK} instead - copy it: cp {CURVE_FALLBACK} {CURVE_JSON}")

    print(f"Wrote {OUT}")
    print(f"raw end {raw_end} -> {TARGET} (x{scale:.6f}); wave flip {WAVE_FLIP} -> frame {flip_frame} ({clocks[flip_frame]})")
    print("reel s   frame     check-ins   wall clock   wave")
    for t in SAMPLES:
        f = min(round(t * FPS), TOTAL_FRAMES - 1)
        print(f"{t:6.1f}   {f:5d}   {values[f]:9.1f}   {clocks[f]}       {waves[f]}")
    worst = max(values[f + 3] - values[f] for f in range(COUNTER_PROLOGUE_END, COUNTER_LAND - 2))
    print(f"max 3-frame jump in the race: {worst:.1f} ({worst/span_count*100:.2f}% of {span_count:.0f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
