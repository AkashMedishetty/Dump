#!/usr/bin/env python3
"""
Pick the footage for the Tarang 2026 "One scan." reel (TREATMENT.md v3).

Reads data/shotlog.json (per-clip shot rows: subject, description, quality,
hero_score, camera_motion, vertical_safe, t_start, t_end) and data/music/grid.json
(the measured beat grid of Kinji "windburn", 89.1 BPM, beat 0.673 s), writes
src/tarang/picks.json.

## What this script decides

* **The clips.** v3 names them: the client's own team and the guest-side angles.
  `PLAN` below is the whole edit's footage content - clip, source window and
  intent per cut - because the beat sheet already made those choices and a
  ranking function should not be allowed to overrule them. What the ranking
  function *does* decide is the order of `alternates` behind each named cut: if
  the named clip is unusable, the next row is already vetted, ranked and cropped.
* **The cut frames.** Every segment is snapped to the nearest measured beat or
  8th from grid.json - not to a synthetic 120 BPM grid. Beat 0.673 s, 8th
  0.336 s, and the grid is the *measured* list of beat times in the file.
* **The crops.** `focus` is the 0-1 point the 16:9 cover-fill is anchored on and
  `punch` is how far past cover the shot is pushed in. Both exist for one reason:
  the locked decision to keep the client's orange FACE-shirt volunteers out of
  frame wherever a guest-side angle can carry the same beat. Rows whose
  description mentions orange *staff* are penalised in the ranking, and the four
  cuts that have to keep an orange row (there is no second angle of that moment)
  carry a hand-inferred focus point and a punch to crop past them. `orange` is
  "volunteers", "lighting" or "none" - IMG_0785's orange is stage light on the
  hall, which is the look, not a volunteer, so it is not penalised.
* **The speed ramps.** rate(t) is keyframed per segment; `consume_s` is the
  source actually used at that ramp and `worst_s` is the same segment at its
  fastest rate throughout. The script refuses a pick whose worst_s would run off
  the end of the clip, so a ramp can never ask for a frame that does not exist.

Stdlib only. Run from the project root:
    python3 src/tarang/pick_footage.py
Writes src/tarang/picks.json (next to this script; the Remotion project owns it).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARANG = os.environ.get(
    "TARANG_REEL",
    os.path.abspath(os.path.join(HERE, "..", "..", "..", "tarang-reel")),
)
DATA = os.path.join(TARANG, "data")
SHOTLOG_INDEX = os.path.join(DATA, "shotlog.json")
GRID = os.path.join(DATA, "music", "grid.json")
OUT = os.path.join(HERE, "picks.json")

FPS = 30

# ---------------------------------------------------------------- the edit ---
# Rate keyframes: (fraction of the segment, playbackRate). A ramp that reaches
# 1.0 gives the moment real time; anything above is a fast-in or a fast-out.
FULL = [(0.0, 2.0), (0.5, 1.0), (1.0, 2.0)]  # fast in -> the moment -> fast out
IN = [(0.0, 2.0), (0.65, 1.0)]               # fast in, then real time
# The montage's ramp and the phrase's, agreed on the preview: in at 1.6x, the
# moment at 1x, out at 1.6x. Every montage cut carries all three points, so no
# cut is the odd one out in a section of 19 of them.
SOFT = [(0.0, 1.6), (0.5, 1.0), (1.0, 1.6)]
FAST_IN = [(0.0, 1.6), (0.6, 1.0)]           # fast in, then real time
FLAT = [(0.0, 1.0)]                          # the moment held, no ramp

# The reel seconds each footage shot occupies, straight from the beat sheet.
# v4: the opening plate runs at 1.35x, which hands 0.7 s to the scans - so the
# phrase starts at 4.7 s rather than 5.4, and the team shot ends on the beat the
# field cuts in on (9.405) rather than on an 8th.
SHOT_WINDOWS = {
    5: (4.7, 5.4),
    6: (5.4, 7.05),
    7: (7.05, 9.0685),
    10: (17.6, 24.0),
}

# Shots whose *end* is a locked anchor rather than a beat: the montage has to
# finish on the payoff frame (24.0 s) that the counter lands on, and 24.0 is not
# on the measured grid - its nearest mark, 23.964, is a frame early. Snapping
# this one boundary would put the last cut a frame off the number it resolves to.
LOCKED_ENDS = {10: 720}

# The three portal flashes of shot 9: real footage that plays *under* Blender's
# RGBA stat plate, through the holdout, one per portal, about 0.3 s each. Their
# windows are fixed frames rather than beat snaps, because a flash is positioned
# by the portal it sits inside (the equal thirds of shot 9) and not by the music.
FLASHES = [
    # Windows are the 8th marks inside each portal: 15.674-16.069, 16.464-16.812,
    # 17.16-17.555. A flash's own edges are cuts too, so they obey the grid the
    # same way the montage's do - the portal only decides where it may start and
    # stop, not that it may land between two marks.
    {"shot": 91, "label": "portal 1 flash: the queue", "window": (470, 482),
     "clip": "IMG_0708", "in_s": 6.20, "out_s": 7.30, "why": "the queue lanes under 3,420 in one hour"},
    {"shot": 92, "label": "portal 2 flash: the hall", "window": (494, 504),
     "clip": "IMG_0793", "in_s": 0.20, "out_s": 1.30, "why": "the packed hall under 800 in ten minutes"},
    # 0702, not 0751: at 0751's punch the frame past the orange volunteer is the
    # dark side of the booth and nobody is at the desk. 0702 is the scan itself -
    # a guest holding his pass out over the counter - and its crop is already
    # verified (the same one shot 5 uses, a tenth of a second of it).
    {"shot": 93, "label": "portal 3 flash: the scan", "window": (515, 527),
     "clip": "IMG_0702", "in_s": 0.60, "out_s": 1.70, "why": "the pass held out over the counter, under 96 in one minute"},
]

# The v3 edit. Windows are source seconds into the named clip; the script
# validates every one against the clip's real duration.
#
#   shot 5  5.4-6.7   real scans          2 cuts on 8ths
#   shot 6  6.7-8.0   wristband on        3 cuts on 8ths, IMG_0717 the hero
#   shot 7  8.0-9.6   the team            2 cuts, CINEMA TICKET wall then white tees
#   shot 10 17.6-24.0 the fastest montage cuts on 8ths
PLAN = [
    # Shots 5-6 are one rhythmic phrase: four cuts on consecutive 8ths, then the
    # wristband snap landing on the beat and holding. Weights stay at 1 through
    # the four eighths so the spacing is the grid's, not the weights'.
    {"shot": 5, "label": "real scans, 8ths 1-2", "segments": [
        # 0702 (2.4 s): the guest holds the pass out at the desk. The orange FACE
        # volunteer crosses in front of the lens during this window and fills the
        # left half by 0.75 s, so this cut is a 2x punch on the guest's hands.
        {"clip": "IMG_0702", "in_s": 0.30, "out_s": 2.35, "ramp": FAST_IN, "why": "guest holds the pass out, punched past the volunteer"},
        # 0716 (3.29 s), not 0751: in 0716 the guest in pink is the subject and
        # the orange staff are only heads at the bottom of the frame, which the 2x
        # punch lifts out entirely (checked at 0.10 s).
        {"clip": "IMG_0716", "in_s": 0.10, "out_s": 2.20, "ramp": FAST_IN, "why": "guest at the booth, punched above the orange heads"},
    ]},
    {"shot": 6, "label": "wristband on, 8ths 3-4 then the snap", "segments": [
        {"clip": "IMG_0770", "in_s": 2.20, "out_s": 3.30, "ramp": FAST_IN, "weight": 1, "why": "the lean-in, 8th 3"},
        # 0705 (1.83 s) is the orange-shirt volunteer; focus and punch are set to
        # hold the wrist, not the shirt. The window is nearly all of the clip.
        {"clip": "IMG_0705", "in_s": 0.10, "out_s": 1.75, "ramp": FAST_IN, "weight": 1, "why": "the band goes on, 8th 4"},
        # The hero, and the only cut in the phrase longer than an 8th: it starts
        # on the beat at 6.038 and holds for a second. 5.0-11.0 s of 0717 is the
        # woman in white (PurpleHat team) placing the band - real time, no ramp.
        {"clip": "IMG_0717", "in_s": 6.20, "out_s": 7.60, "ramp": FLAT, "weight": 3, "why": "HERO: the team member places the band, on the beat"},
    ]},
    # The team: the crew at the console, punched in, twice - replacing the static
    # grey-wall shot the review called dead - and then the slow push into the
    # CINEMA TICKET wall, which is what the field's first frame matches out of.
    {"shot": 7, "label": "the team", "segments": [
        {"clip": "IMG_0811", "in_s": 0.10, "out_s": 1.30, "ramp": FLAT, "weight": 1.8, "why": "PhE crew at the console, working: the review's dead spot, replaced"},
        {"clip": "IMG_0812", "in_s": 0.10, "out_s": 1.30, "ramp": FLAT, "weight": 3.3, "why": "the other half of the console"},
        # Real time: the push is the plate's own move plus the 1.04 drift every
        # cut carries, and 1.0 s of wall is what motivates the field's first frame.
        {"clip": "IMG_0810", "in_s": 0.80, "out_s": 2.60, "ramp": FLAT, "weight": 4.9, "why": "the CINEMA TICKET wall, pushing in for the match cut"},
    ]},
    {"shot": 10, "label": "the montage", "segments": [
        # 19 cuts on 8ths, every one ramped 1.6x in / 1x on the moment / 1.6x out,
        # and none of them longer than 0.7 s. The mix is queue -> gates -> lanes ->
        # walking crowd -> plaza at dusk -> the packed hall, ending on the
        # passer-by that wipes back to white.
        #
        # v4, from the review: the tent/box-office shot with the out-of-focus man
        # walking across (IMG_0754) is gone, and so are two of the three repeats
        # of IMG_0748 - the one shot in the reel with a volunteer in orange
        # prominent in the foreground. The energy it freed goes to the gate
        # entrance (0765), the red-carpet corridor (0766) and a camera moving
        # forward through the hall crowd (0795), all of which hold motion of their
        # own and needed no crop to keep a shirt out of frame.
        {"clip": "IMG_0748", "in_s": 2.10, "out_s": 3.30, "ramp": SOFT, "why": "queue forming, tent lights"},
        {"clip": "IMG_0765", "in_s": 13.20, "out_s": 14.40, "ramp": SOFT, "why": "the venue entrance, glass doors"},
        {"clip": "IMG_0708", "in_s": 6.10, "out_s": 7.30, "ramp": SOFT, "why": "gated lanes 6"},
        {"clip": "IMG_0766", "in_s": 5.20, "out_s": 6.40, "ramp": SOFT, "why": "the red-carpet corridor, walking in"},
        {"clip": "IMG_0752", "in_s": 6.10, "out_s": 7.30, "ramp": SOFT, "why": "queue behind the barriers"},
        {"clip": "IMG_0765", "in_s": 14.40, "out_s": 15.60, "ramp": SOFT, "why": "the entrance again, tighter"},
        {"clip": "IMG_0766", "in_s": 6.60, "out_s": 7.80, "ramp": SOFT, "why": "stanchions, starburst ceiling"},
        {"clip": "IMG_0708", "in_s": 4.10, "out_s": 5.30, "ramp": SOFT, "why": "through the entrance lanes"},
        {"clip": "IMG_0744", "in_s": 0.10, "out_s": 1.30, "ramp": SOFT, "why": "plaza at sunset"},
        {"clip": "IMG_0744", "in_s": 1.70, "out_s": 2.90, "ramp": SOFT, "why": "crossing the plaza"},
        {"clip": "IMG_0766", "in_s": 7.20, "out_s": 8.40, "ramp": SOFT, "why": "the corridor fills up"},
        {"clip": "IMG_0785", "in_s": 0.10, "out_s": 1.30, "ramp": SOFT, "why": "the hall, pan starts"},
        {"clip": "IMG_0793", "in_s": 0.10, "out_s": 1.30, "ramp": SOFT, "why": "rows of white chairs"},
        {"clip": "IMG_0785", "in_s": 2.10, "out_s": 3.30, "ramp": SOFT, "why": "hall pan, wider"},
        {"clip": "IMG_0795", "in_s": 4.10, "out_s": 5.30, "ramp": SOFT, "why": "moving forward through the crowd"},
        {"clip": "IMG_0793", "in_s": 1.50, "out_s": 2.70, "ramp": SOFT, "why": "audience under purple"},
        {"clip": "IMG_0785", "in_s": 4.10, "out_s": 5.30, "ramp": SOFT, "why": "the packed hall"},
        {"clip": "IMG_0793", "in_s": 2.30, "out_s": 3.60, "ramp": SOFT, "why": "the hall again, tighter"},
        {"clip": "IMG_0744", "in_s": 3.10, "out_s": 4.40, "ramp": SOFT, "why": "the passer-by that wipes to white"},
    ]},
]

# Alternates: the next angle for a cut, ranked by the scorer below. Not used
# unless the director swaps one in; every one is cropped and validated already.
ALT_POOL = {
    5: ["IMG_0751", "IMG_0702", "IMG_0716"],
    6: ["IMG_0717", "IMG_0770", "IMG_0705"],
    7: ["IMG_0810", "IMG_0811", "IMG_0812", "IMG_0728", "IMG_0727"],
    10: ["IMG_0752", "IMG_0708", "IMG_0744", "IMG_0754", "IMG_0785", "IMG_0793", "IMG_0748"],
}

# Crops, read off real frames rather than inferred from the shotlog text.
# x,y are 0-1 in the source frame; the shot is scaled `punch` about that point,
# so the visible window is [x - 1/(2*punch), x + 1/(2*punch)] in x and y. The
# third element records which frame the decision was made from, because "the
# orange is on the left" is worth nothing without the timestamp it was true at.
FOCUS = {
    # 0.75 s and 1.10 s: the FACE volunteer in orange fills x < 0.45 for the full
    # height; the guest in black and his pass are at x 0.5-0.8.
    "IMG_0702": (0.69, 0.42, "the orange volunteer fills the left half at 0.75 s and 1.10 s; the guest and his pass are right of centre"),
    # 0.40-1.90 s: the man in pink works the counter at x 0.35-0.60 while two
    # orange volunteers sit in the middle distance at x > 0.65.
    "IMG_0716": (0.40, 0.40, "the guest in pink works the counter at 0.40-1.90 s; the orange volunteers are behind him at x > 0.65"),
    # 0.65 s and 1.40 s (alternate): orange volunteer at x 0.22-0.50 with the
    # laptop; the guest in the kurta is outside the booth at x 0.45-0.62.
    "IMG_0751": (0.68, 0.35, "the orange volunteer is left of centre at 0.65 s; hold the guest outside the booth"),
    # 2.20-3.20 s: two volunteers with "Volunteer" printed on orange backs fill
    # y > 0.65 across the bottom; the desk and the queue are above them.
    "IMG_0770": (0.50, 0.35, "orange volunteers' backs across the bottom at 2.50-3.20 s; hold the desk and the queue above them"),
    # 0.30-1.50 s: the volunteer in orange is the one applying the band, at the
    # left, so this cut is framed for the guest side of the desk instead - the
    # guest in red and the woman beside her. The handover itself is IMG_0717's job
    # (the hero, no orange in frame at all), which is why that one gets the long
    # hold: the band going on is the beat, and this is the face that receives it.
    "IMG_0705": (0.58, 0.36, "the orange-applied handover happens at the left at 0.30-1.50 s, so this is the guest side of the desk: the guest in red, centred"),
    # 6.80 s: the wrist moment is at x 0.45-0.62, y 0.38-0.52. No orange anywhere.
    "IMG_0717": (0.55, 0.45, "the team member placing the band, centre; no orange in frame"),
    # 1.20 s and 1.80 s: the two white polos are framed by the CINEMA TICKET
    # wall; a light fill only, no crop needed.
    "IMG_0810": (0.50, 0.55, "the two white polos at the console at 1.20-1.80 s; no orange in frame"),
    # 3.00 s and 4.20 s: a small orange figure clips the left edge of the plaza.
    "IMG_0748": (0.62, 0.50, "a small orange figure clips the left edge at 3.00 s; hold the queue right of centre"),
}

# Punch: how far past cover-fill the shot is pushed in, chosen for the 9:16
# master (the 16:9 master bounds it in punchFor - see SpeedRamp.tsx). The orange
# rows are cropped hard enough to remove a person, not just to add energy; a
# punch of 2.0 leaves half the frame's width, which is the margin the 0702
# volunteer needs. The montage is punched lightly so 19 cuts on 8ths read as cuts
# rather than as a zoom.
PUNCH = {
    "IMG_0702": 2.0,
    "IMG_0716": 2.0,
    "IMG_0751": 2.0,
    "IMG_0770": 1.9,
    "IMG_0705": 2.1,
    "IMG_0717": 1.30,
    "IMG_0810": 1.15,
    "IMG_0811": 1.30,
    "IMG_0812": 1.30,
    "IMG_0727": 1.10,
    "IMG_0748": 1.50,
}
MONTAGE_PUNCH = 1.15

# What the frames actually show, where the shotlog's description does not say it.
# IMG_0702 is described as "volunteer facing a guest in black" - no colour - and
# the frame has a FACE volunteer in orange across half the picture. The text
# classifier cannot see that, so it is recorded here by hand, and the validator
# below then *requires* a crop for it. Anything added here must name its frame.
ORANGE_SEEN = {
    "IMG_0702": "orange FACE volunteer across the left half (frame 0.75 s)",
    "IMG_0716": "orange heads at the bottom of frame (frame 0.10 s)",
    "IMG_0751": "orange volunteer left of centre (frame 0.65 s)",
    "IMG_0770": "orange volunteers' backs across the bottom (frame 2.50 s)",
    "IMG_0705": "orange volunteer is the left half (frame 0.50 s)",
    "IMG_0748": "small orange figure clipping the left edge (frame 3.00 s)",
}


def orange_kind(description: str) -> str:
    """
    'volunteers', 'lighting', 'other' or 'none'. Only volunteers are penalised.

    'other' matters: IMG_0765's venue entrance has an *orange carpet*, and
    treating every mention of the colour as a volunteer in an orange shirt would
    have sent the montage looking for a crop of a floor covering.
    """
    d = (description or "").lower()
    if "orange" not in d:
        return "none"
    if re.search(r"orange (stage |hall )?lighting|orange light", d):
        return "lighting"
    if re.search(r"orange (shirt|shirts|tees?|polo|top|uniform|dress|sari|lanyard|jacket)", d) or re.search(
        r"(staff|volunteer|crew|team)[^.]{0,24}orange|orange[^.]{0,24}(staff|volunteer|crew|team)", d
    ):
        return "volunteers"
    return "other"


def load_rows():
    """One row per logged shot, with the parent clip's metadata copied in."""
    merged = json.load(open(SHOTLOG_INDEX, encoding="utf-8"))
    rows = []
    for clip in merged["clips"]:
        for shot in clip.get("shots", []):
            duration = clip.get("duration") or 0.0
            t_start = float(shot.get("t_start", 0.0))
            t_end = min(float(shot.get("t_end", 0.0)), duration) if duration else float(shot.get("t_end", 0.0))
            rows.append({
                "clip": clip.get("clip"),
                "clip_duration": round(duration, 3),
                "orientation": clip.get("orientation"),
                "subject": shot.get("subject"),
                "description": shot.get("description", ""),
                "quality": shot.get("quality", 0) or 0,
                "hero_score": shot.get("hero_score", 0) or 0,
                "camera_motion": shot.get("camera_motion", "static"),
                "vertical_safe": bool(shot.get("vertical_safe", False)),
                "t_start": t_start,
                "t_end": t_end,
                "orange": orange_kind(shot.get("description", "")),
            })
    return rows


def grid():
    """(beats, eighths, snap) from the measured grid, in seconds and frames."""
    g = json.load(open(GRID, encoding="utf-8"))
    beats = list(g["beats_reel_s"])
    eighths = [(a + b) / 2 for a, b in zip(beats, beats[1:])]
    marks = sorted(beats + eighths)

    def snap(seconds: float) -> int:
        near = min(marks, key=lambda m: abs(m - seconds))
        return int(round(near * FPS))

    return beats, eighths, snap


def split(a: int, b: int, weights, marks) -> list[int]:
    """Cut [a, b] into len(weights) segments of those relative lengths.

    Every interior cut is pulled to the nearest measured beat or 8th inside the
    shot, so a cut lands where the take actually plays rather than on a
    synthetic 0.336 s step, which drifts against a live performance. The
    weights are what keeps the hero cut (IMG_0717) twice as long as the two
    that lead into it while every cut still sits on the grid.
    """
    n = len(weights)
    if n <= 1:
        return [a, b]
    total = float(sum(weights))
    cuts = [a]
    for i in range(1, n):
        target = a + (b - a) * (sum(weights[:i]) / total)
        future = [m for m in marks if int(round(m * FPS)) > cuts[-1]]
        if future:
            target = min(future, key=lambda m: abs(m * FPS - target)) * FPS
        cuts.append(int(round(target)))
    cuts.append(b)
    out = sorted(set(cuts))
    while len(out) < n + 1:  # never let a snap collapse two cuts into one
        out.insert(-1, out[-1] - 1)
    return out


def rate_curve(ramp):
    """rate(fraction) with cubic in/out easing between the keyframes."""
    def ease(x):
        x = max(0.0, min(1.0, x))
        return x * x * (3 - 2 * x)

    def rate(f):
        pts = ramp
        if f <= pts[0][0]:
            return pts[0][1]
        for (a0, r0), (a1, r1) in zip(pts, pts[1:]):
            if f <= a1:
                return r0 + (r1 - r0) * ease((f - a0) / (a1 - a0))
        return pts[-1][1]

    return rate


def consumed(ramp, duration_s, steps=400):
    """Source seconds the segment uses, and the worst case at its fastest rate."""
    rate = rate_curve(ramp)
    total = 0.0
    for i in range(steps):
        total += rate((i + 0.5) / steps)
    return total / steps * duration_s, max(r for _, r in ramp) * duration_s


def score(row):
    """Ranking for the alternates. Orange volunteers are penalised hardest."""
    motion = 1 if row["camera_motion"] not in ("static", None) else 0
    vertical = 1 if row["vertical_safe"] else 0
    orange = -6 if row["orange"] == "volunteers" else 0
    return (orange, row["hero_score"], row["quality"], motion, vertical)


def best_row(rows, clip, in_s, out_s):
    """The shotlog row that covers this window; the longest one wins."""
    covering = [r for r in rows if r["clip"] == clip and r["t_start"] <= in_s and r["t_end"] >= out_s]
    if not covering:
        covering = [r for r in rows if r["clip"] == clip]
    if not covering:
        return None
    return sorted(covering, key=lambda r: (r["t_end"] - r["t_start"]), reverse=True)[0]


def segment(rows, clip, in_s, out_s, ramp, frames, why, punch_hint):
    duration_s = frames / FPS
    consume_s, worst_s = consumed(ramp, duration_s)
    row = best_row(rows, clip, in_s, out_s)
    if row is None:
        raise SystemExit(f"{clip} is not in the shotlog")
    # The text classifier's answer, overridden by what was actually seen.
    orange = "volunteers" if clip in ORANGE_SEEN else row["orange"]
    seen = ORANGE_SEEN.get(clip)
    focus = FOCUS.get(clip)
    return {
        "clip": clip,
        "in_s": round(in_s, 2),
        "out_s": round(out_s, 2),
        "frames": frames,
        "ramp": [{"at": a, "rate": r} for a, r in ramp],
        "consume_s": round(consume_s, 3),
        "worst_s": round(worst_s, 3),
        "focus": {"x": focus[0], "y": focus[1]} if focus else None,
        "focus_why": focus[2] if focus else None,
        "punch": round(punch_hint, 3),
        "orange": orange,
        "orange_seen": seen,
        "subject": row["subject"],
        "description": row["description"],
        "hero_score": row["hero_score"],
        "quality": row["quality"],
        "camera_motion": row["camera_motion"],
        "vertical_safe": row["vertical_safe"],
        "clip_duration": row["clip_duration"],
        "why": why,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DATA)
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()

    global SHOTLOG_INDEX, GRID
    SHOTLOG_INDEX = os.path.join(args.data, "shotlog.json")
    GRID = os.path.join(args.data, "music", "grid.json")

    rows = load_rows()
    beats, eighths, snap = grid()

    # The portal flashes first, in their own slot numbers, so the loop below only
    # has to carry the beat-snapped shots.
    shots = []
    for flash in FLASHES:
        f0, f1 = flash["window"]
        segs = [
            dict(
                index=0,
                **segment(rows, flash["clip"], flash["in_s"], flash["out_s"], SOFT, f1 - f0,
                          flash["why"], PUNCH.get(flash["clip"], 1.15)),
            )
        ]
        if segs[0]["worst_s"] > segs[0]["out_s"] - segs[0]["in_s"] + 1e-9:
            notes_flash = f"flash {flash['clip']}: {segs[0]['worst_s']:.2f}s of source in a {segs[0]['out_s']-segs[0]['in_s']:.2f}s window"
        else:
            notes_flash = None
        shots.append({
            "shot": flash["shot"],
            "label": flash["label"],
            "from_frame": f0,
            "to_frame": f1,
            "cut_frames": [f0, f1],
            "segments": segs,
            "alternates": [],
            "flash": True,
        })
        if notes_flash:
            print("note:", notes_flash)

    fails, notes = [], []
    for plan in PLAN:
        shot_no = plan["shot"]
        lo, hi = SHOT_WINDOWS[shot_no]
        marks = [t for t in sorted(beats + eighths) if lo < t < hi]
        weights = [spec.get("weight", 1) for spec in plan["segments"]]
        start = snap(lo)
        end = LOCKED_ENDS.get(shot_no, snap(hi))
        cuts = split(start, end, weights, marks)
        if len(cuts) != len(plan["segments"]) + 1:
            notes.append(f"shot {shot_no}: {len(cuts) - 1} cuts for {len(plan['segments'])} segments")

        segs = []
        for i, spec in enumerate(plan["segments"]):
            frames = cuts[i + 1] - cuts[i]
            punch = PUNCH.get(spec["clip"], MONTAGE_PUNCH if shot_no == 10 else 1.0)
            s = segment(rows, spec["clip"], spec["in_s"], spec["out_s"], spec["ramp"], frames, spec["why"], punch)
            if s["worst_s"] > s["out_s"] - s["in_s"] + 1e-9:
                fails.append(
                    f"{spec['clip']} cut {i}: worst case {s['worst_s']:.2f}s of source "
                    f"does not fit the {s['out_s']-s['in_s']:.2f}s window"
                )
            if s["out_s"] > s["clip_duration"] + 1e-9:
                fails.append(f"{spec['clip']} cut {i}: out {s['out_s']} past the {s['clip_duration']}s clip")
            if s["orange"] == "volunteers" and s["focus"] is None:
                fails.append(f"{spec['clip']} cut {i}: orange volunteers in shot but no focus crop inferred")
            segs.append(dict(index=i, **s))

        # One alternate per unused clip in the shot's pool, ranked. Cut-shaped so
        # it can be dropped straight in, and validated the same way.
        used = {spec["clip"] for spec in plan["segments"]}
        median = sorted(cuts[i + 1] - cuts[i] for i in range(len(plan["segments"])))[len(plan["segments"]) // 2]
        alts = []
        for clip in ALT_POOL.get(shot_no, []):
            if clip in used:
                continue
            cand = [r for r in rows if r["clip"] == clip]
            if not cand:
                continue
            row = sorted(cand, key=score, reverse=True)[0]
            in_s = round(row["t_start"] + 0.1, 2)
            out_s = round(min(in_s + 1.3, row["clip_duration"]), 2)
            if out_s - in_s < 0.7:
                continue
            punch = PUNCH.get(clip, MONTAGE_PUNCH if shot_no == 10 else 1.0)
            # Alternates are real time: an unramped window always fits its clip.
            s = segment(rows, clip, in_s, out_s, FLAT, median, f"alternate for {plan['label']}", punch)
            if s["worst_s"] > s["out_s"] - s["in_s"] + 1e-9:
                notes.append(f"alternate {clip}: {s['worst_s']:.2f}s of source in a {s['out_s']-s['in_s']:.2f}s window")
            alts.append(s)
        alts.sort(key=lambda s: (s["orange"] == "volunteers", -s["hero_score"], -s["quality"]))

        shots.append({
            "shot": shot_no,
            "label": plan["label"],
            "from_frame": cuts[0],
            "to_frame": cuts[-1],
            "cut_frames": cuts,
            "segments": segs,
            "alternates": alts,
        })

    out = {
        "version": 3,
        "fps": FPS,
        "snapped_to": "data/music/grid.json (measured beats + 8ths, 89.1 BPM)",
        "beat_s": 0.673,
        "segments_total": sum(len(s["segments"]) for s in shots),
        "shots": shots,
    }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")

    print(f"Wrote {args.out}: {out['segments_total']} cuts across {len(shots)} footage shots")
    for s in shots:
        span = s["to_frame"] - s["from_frame"]
        print(f"\nshot {s['shot']:2d}  {s['label']:14s} frames {s['from_frame']}-{s['to_frame']} "
              f"({span}f, {span/FPS:.2f}s)")
        for seg in s["segments"]:
            o = "" if seg["orange"] == "none" else f"  ORANGE:{seg['orange']}"
            f = "" if not seg["focus"] else f"  focus({seg['focus']['x']},{seg['focus']['y']}) punch{seg['punch']}"
            print(f"   {seg['index']:2d} {seg['clip']} {seg['in_s']:>5.2f}-{seg['out_s']:>5.2f} "
                  f"{seg['frames']:>2d}f  uses {seg['consume_s']:.2f}s (worst {seg['worst_s']:.2f})  "
                  f"{seg['subject'] or '-':10s}{o}{f}")
    if notes:
        print("\nnotes:")
        for n in notes:
            print("  " + n)
    if fails:
        print("\nFAILED CHECKS:")
        for f in fails:
            print("  " + f)
        return 1
    print("\nall picks validated: source windows fit, every orange cut has a crop")
    return 0


if __name__ == "__main__":
    sys.exit(main())
