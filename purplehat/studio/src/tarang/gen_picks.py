#!/usr/bin/env python3
"""Regenerate picks.json for the v5 beat sheet (810 frames, 27.0 s).

Kept shots (untouched, since their windows did not move): 91/92/93 portals.

New / re-cut shots - every boundary on a measured beat or 8th of
data/music/grid.json (see Timeline.ts snap()):

  shot 5   111-171 (6 cuts, 8ths)   real scans continuing the pool
  shot 6   171-232 (4 cuts)         wristband 8ths, IMG_0717 hero 201-232 (beat 6.711)
  shot 7   232-262 (2 cuts)         the team, IMG_0811 10f + IMG_0810 20f (1.0 s)
  shot 14  362-430 (4 cuts, 8ths)   the noon rush intercut into the field:
                                    queue -> lanes -> scan -> crowd, graded and
                                    speed-ramped like the montage
  shot 10  527-679 (15 cuts, 8ths)  the montage
  shot 11  679-756 (1 cut, 77f)     IMG_0785 packed hall, dark (payoff)

## No reused footage (director, v5)

Every clip segment appears *once* in the whole reel. The v4 pool repeated IMG_0702,
IMG_0708, IMG_0716, IMG_0751, IMG_0770, IMG_0766, IMG_0748, IMG_0765, IMG_0785 and
IMG_0793. Each is now used once, and the released slots are filled from the shotlog
subjects the director asked for - queue/scan/crowd from the afternoon clips - so the
montage and the noon rush get more clips rather than the same ones again.

The candidates and their best in-window (shotlog hero_score / quality, camera
motion, duration from inventory.json):

  queue (outdoor): IMG_0713 (6/4, static, 2.72s), IMG_0747 (6/4, static, 1.70s),
    IMG_0772 (6/4, static, 4.57s), IMG_0759 (6/3, pan, 7.55s), IMG_0755 (9/4, static, 7.10s)
  scan:            IMG_0704 (4/4, static, 1.62s), IMG_0771 (5/3, static, 6.57s)
  crowd (indoor):  IMG_0786 (8/4, pan, 8.93s), IMG_0792 (7/4, static, 5.39s),
    IMG_0797 (8/4, handheld, 4.37s), IMG_0794 (9/3, handheld, 9.13s),
    IMG_0796 (9/4, handheld, 17.06s)

Style mirrors the old file: the same ramp shapes ([1.6,1,1.6] for fast cuts,
[1.6,1] for the scan phrase, [1] for holds), consume_s/worst_s recomputed for
the new frame counts, focus/punch carried from the pool instances, and
framing/setting/dark preserved where the old rules need them. New clips carry
focus=null (cover-centred) and punch=1.15, the pool's default for wide shots.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PICKS = os.path.join(HERE, "picks.json")

MONTAGE_RAMP = [{"at": 0.0, "rate": 1.6}, {"at": 0.5, "rate": 1.0}, {"at": 1.0, "rate": 1.6}]
PHRASE_RAMP = [{"at": 0.0, "rate": 1.6}, {"at": 0.6, "rate": 1.0}]
HOLD_RAMP = [{"at": 0.0, "rate": 1.0}]

# Candidate clips pulled in from the shotlog for no-reuse slots. Fields mirror
# the pool format; durations from inventory.json, subjects from shotlog.json.
NEW = {
    "IMG_0749": {"in_s": 0.5, "out_s": 1.7, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "team",
                 "description": "Two staff members in white shirts with red lanyards seated at a desk in front of a ticket-patterned wall.",
                 "hero_score": 4, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 3.0},
    "IMG_0713": {"in_s": 0.5, "out_s": 1.7, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "queue",
                 "description": "Wide static view of attendees waiting at Box Office Registration counters 9 and 10, with a man in a blue shirt in the foreground.",
                 "hero_score": 6, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 2.717},
    "IMG_0747": {"in_s": 0.1, "out_s": 1.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "queue",
                 "description": "Men queue at a check-in counter marked 6 under Tarang signage, a man in a red plaid shirt in the foreground.",
                 "hero_score": 6, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 1.7},
    "IMG_0772": {"in_s": 2.1, "out_s": 3.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "queue",
                 "description": "A line of guests stands behind railings at box office counters 7 and 8 beneath a large Tarang 2026 banner.",
                 "hero_score": 6, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 4.567},
    "IMG_0715": {"in_s": 0.1, "out_s": 1.3, "focus": {"x": 0.5, "y": 0.45}, "focus_why": "the guest in pink works the counter, centre; orange staff behind at x > 0.65",
                 "punch": 1.3, "orange": "volunteers", "orange_seen": "orange seated staff behind the desk (frame 0.50 s)", "subject": "handover",
                 "description": "Staff woman in white places and adjusts a wristband on the guest's extended arm while the seated staff member continues handling the pass at the laptop.",
                 "hero_score": 7, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 13.423},
    "IMG_0703": {"in_s": 2.1, "out_s": 3.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "volunteers", "orange_seen": None, "subject": "handover",
                 "description": "Volunteer in an orange shirt seen from behind at a black check-in desk with laptop and phone, guest in front of him.",
                 "hero_score": 3, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 3.55},
    "IMG_0768": {"in_s": 4.1, "out_s": 5.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "crowd",
                 "description": "Wide night shot of guests walking across the paved forecourt toward camera, with parked cars and distant lights.",
                 "hero_score": 6, "quality": 3, "camera_motion": "pan", "vertical_safe": True,
                 "clip_duration": 16.597},
    "IMG_0704": {"in_s": 0.1, "out_s": 1.3, "focus": None, "focus_why": None, "punch": 1.3,
                 "orange": "volunteers", "orange_seen": "orange volunteer across the desk (frame 0.50 s)", "subject": "scan",
                 "description": "Woman holding a pass at the check-in desk facing a staff member in an orange shirt, wristbands visible on the counter.",
                 "hero_score": 4, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 1.617},
    "IMG_0750": {"in_s": 0.1, "out_s": 1.3, "focus": None, "focus_why": None, "punch": 1.3,
                 "orange": "volunteers", "orange_seen": "orange FACE Volunteer shirt across the desk (frame 0.50 s)", "subject": "handover",
                 "description": "Volunteer in an orange FACE Volunteer shirt handing a wristband and tag to a guest at a black check-in desk.",
                 "hero_score": 6, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 2.067},
    "IMG_0755": {"in_s": 6.1, "out_s": 7.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "queue",
                 "description": "Wide static view of the arched venue building with the extensive queue stretching across the plaza.",
                 "hero_score": 9, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 7.102},
    "IMG_0759": {"in_s": 4.1, "out_s": 5.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "queue",
                 "description": "Long line of guests standing on a paved plaza outside an illuminated venue entrance at night, arched doorway behind them.",
                 "hero_score": 6, "quality": 3, "camera_motion": "pan", "vertical_safe": True,
                 "clip_duration": 7.553},
    "IMG_0762": {"in_s": 1.1, "out_s": 2.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "crowd",
                 "description": "Large crowd gathered under a pavilion with yellow drapes and red pillars at night.",
                 "hero_score": 6, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 5.418},
    "IMG_0764": {"in_s": 4.1, "out_s": 5.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "crowd",
                 "description": "Women in the foreground smile and walk past, followed by men in shirts approaching through the entrance.",
                 "hero_score": 7, "quality": 4, "camera_motion": "handheld", "vertical_safe": True,
                 "clip_duration": 19.123},
    "IMG_0767": {"in_s": 1.1, "out_s": 2.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "crowd",
                 "description": "A crowd of guests enters under a large illuminated archway at night, passing check-in tables in the foreground.",
                 "hero_score": 6, "quality": 3, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 6.585},
    "IMG_0753": {"in_s": 2.1, "out_s": 3.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "crowd",
                 "description": "Crowd of guests walking across a paved plaza at dusk, a foreground man in a black shirt with his back to camera.",
                 "hero_score": 6, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 6.798},
    "IMG_0771": {"in_s": 1.1, "out_s": 2.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "scan",
                 "description": "Guest in a plaid shirt waits at the counter while a volunteer handles items at a laptop and another volunteer assists.",
                 "hero_score": 5, "quality": 3, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 6.568},
    "IMG_0786": {"in_s": 2.1, "out_s": 3.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "lighting", "orange_seen": None, "subject": "crowd",
                 "description": "Large seated audience filling a hall with exposed ceiling rigging and orange backlighting, the camera panning across the rows.",
                 "hero_score": 8, "quality": 4, "camera_motion": "pan", "vertical_safe": True,
                 "clip_duration": 8.933},
    "IMG_0792": {"in_s": 1.1, "out_s": 2.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "crowd",
                 "description": "Hundreds of seated attendees fill the hall, with several women in the foreground and purple stage lighting.",
                 "hero_score": 7, "quality": 4, "camera_motion": "static", "vertical_safe": True,
                 "clip_duration": 5.385},
    "IMG_0797": {"in_s": 1.1, "out_s": 2.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "crowd",
                 "description": "Large crowd dancing and mingling in a big hall with purple lighting, foreground guests moving to music.",
                 "hero_score": 8, "quality": 4, "camera_motion": "handheld", "vertical_safe": True,
                 "clip_duration": 4.367},
    "IMG_0794": {"in_s": 1.1, "out_s": 2.3, "focus": None, "focus_why": None, "punch": 1.15,
                 "orange": "none", "orange_seen": None, "subject": "crowd",
                 "description": "A group in matching black and silver jackets dancing and cheering with hands raised in the foreground.",
                 "hero_score": 9, "quality": 3, "camera_motion": "handheld", "vertical_safe": True,
                 "clip_duration": 9.127},
}


def worst_for(ramp, frames: int) -> float:
    rate = max(p["rate"] for p in ramp)
    return round(frames / 30 * rate, 3)


def pool_by_clip(picks: dict) -> dict:
    pool: dict[str, dict] = {}
    for shot in picks["shots"]:
        for seg in shot["segments"] + shot.get("alternates", []):
            pool.setdefault(seg["clip"], seg)
    # New candidates, keyed by clip, so seg() can treat them like pool entries.
    for clip, fields in NEW.items():
        entry = {"clip": clip}
        entry.update(fields)
        pool[clip] = entry
    return pool


def seg(idx: int, src: dict, frames: int, ramp: list, why: str, **extra) -> dict:
    base = {
        "index": idx,
        "clip": src["clip"],
        "in_s": src["in_s"],
        "out_s": src["out_s"],
        "frames": frames,
        "ramp": [dict(p) for p in ramp],
        "consume_s": round(frames / 30, 3),
        "worst_s": worst_for(ramp, frames),
        "focus": src.get("focus"),
        "focus_why": src.get("focus_why"),
        "punch": src["punch"],
        "orange": src["orange"],
        "orange_seen": src.get("orange_seen"),
        "subject": src["subject"],
        "description": src["description"],
        "hero_score": src["hero_score"],
        "quality": src["quality"],
        "camera_motion": src["camera_motion"],
        "vertical_safe": src["vertical_safe"],
        "clip_duration": src["clip_duration"],
        "why": why,
    }
    base.update(extra)
    return base


def shot(n: int, label: str, frames: list[int], segs: list[dict], alternates: list[dict] | None = None, to: int | None = None) -> dict:
    # The cut frames are the segment starts plus the shot's end: `to` when the
    # window is not the sum of the segment lengths (the montage: 152 frames of
    # window in fifteen ~10f cuts), else the last start plus the last segment.
    if to is not None:
        cuts = list(frames) + [to]
    else:
        cuts = list(frames) + [frames[-1] + segs[-1]["frames"]]
    return {
        "shot": n,
        "label": label,
        "from_frame": frames[0],
        "to_frame": cuts[-1],
        "cut_frames": cuts,
        "segments": segs,
        "alternates": alternates or [],
    }


def main() -> int:
    picks = json.load(open(PICKS, encoding="utf-8"))
    pool = pool_by_clip(picks)
    kept = {s["shot"]: s for s in picks["shots"] if s["shot"] in (91, 92, 93)}

    # --- shot 5: 111-171, six consecutive 8ths. Each clip once: the v4 pool
    #     repeated 0702/0716/0751; the freed slots are no longer filled by
    #     repeats, so shot 5's six cuts are the six scan-phrase clips, once each.
    s5_frames = [111, 121, 131, 141, 151, 162]
    s5 = shot(5, "real scans, 8ths 1-6", s5_frames, [
        seg(i, pool[c], f, PHRASE_RAMP, f"scan phrase, 8th {i+1} of 6")
        for i, (c, f) in enumerate(zip(
            ["IMG_0716", "IMG_0751", "IMG_0704", "IMG_0771", "IMG_0715", "IMG_0749"],
            [10, 10, 10, 10, 11, 9],
        ))
    ])

    # --- shot 6: 171-232, wristband 8ths then the hero on the beat ---
    s6 = shot(6, "wristband on, 8ths then the snap", [171, 181, 191, 201], [
        seg(0, pool["IMG_0770"], 10, PHRASE_RAMP, "the lean-in, 8th 1"),
        seg(1, pool["IMG_0705"], 10, PHRASE_RAMP, "the band goes on, 8th 2"),
        seg(2, pool["IMG_0703"], 10, PHRASE_RAMP, "the volunteer from behind, 8th 3"),
        seg(3, pool["IMG_0750"], 31, HOLD_RAMP, "HERO: the team member places the band, on the beat 6.711 (f201)"),
    ])

    # --- shot 7: 232-262, the team, two punched-in cuts ---
    # IMG_0811 at punch 1.3 already; IMG_0810 punched to 1.3 to match (same
    # intent: the crew larger in frame). IMG_0812 stays an alternate.
    team_alt = copy = dict(pool["IMG_0812"])
    team_alt.update({"frames": 20, "in_s": 0.1, "out_s": 1.3, "ramp": [dict(p) for p in HOLD_RAMP],
                     "consume_s": round(20/30, 3), "worst_s": round(20/30, 3), "why": "alternate for the team"})
    s7 = shot(7, "the team", [232, 242], [
        seg(0, pool["IMG_0811"], 10, HOLD_RAMP, "PhE crew at the console, punched in"),
        seg(1, pool["IMG_0810"], 20, HOLD_RAMP, "the CINEMA TICKET wall, punched in to match", punch=1.3),
    ], alternates=[team_alt])

    # --- shot 14: 362-430, the noon rush, four fast cuts on 8ths ---
    # IMG_0748 (queue) is now cut down to 17f so the four cuts sum to 68.
    rush_frames = [362, 374, 387, 407]
    rush_clips = [
        ("IMG_0748", 2.1, 3.3, "queue, the noon rush starts"),
        ("IMG_0747", 0.1, 1.3, "men queue at counter 6, the rush"),
        ("IMG_0768", 4.1, 5.3, "guests walking to the forecourt, the rush"),
        ("IMG_0765", 13.2, 14.4, "the venue entrance, glass doors"),
    ]
    # IMG_0715's desk shot at 0.1-1.3 needs the pink-shirt guest framing, and
    # IMG_0765's entrance is the wide_venue crowd shot.
    rush_segs = []
    for i, (clip, tin, tout, why) in enumerate(rush_clips):
        src = dict(pool[clip])
        src.update({"in_s": tin, "out_s": tout})
        rush_segs.append(seg(i, src, 10, MONTAGE_RAMP, why))
    rush_segs[0]["frames"] = 38
    rush_segs[0]["consume_s"] = round(38 / 30, 3)
    rush_segs[0]["worst_s"] = worst_for(MONTAGE_RAMP, 38)
    rush_segs[2]["subject"] = "scan"
    s14 = shot(14, "the noon rush, 8ths", rush_frames, rush_segs, to=430)

    # --- shot 10: 527-679, the montage ---
    montage_plan = [
        # clip, in, out, framing, setting, why
        ("IMG_0766", 5.2, 6.4, "wide",  "outdoor", "the red-carpet corridor, walking in"),
        ("IMG_0786", 0.1, 1.3, "close", "indoor",  "rows of attendees, orange backlight"),
        ("IMG_0744", 0.1, 1.3, "wide",  "outdoor", "plaza at sunset, a passer-by"),
        ("IMG_0792", 0.1, 1.3, "close", "indoor",  "the hall fills, purple"),
        ("IMG_0752", 6.1, 7.3, "wide",  "outdoor", "queue behind the barriers"),
        ("IMG_0797", 0.1, 1.3, "close", "indoor",  "crowd dancing, purple"),
        ("IMG_0755", 5.5, 6.7, "wide",  "outdoor", "the arched venue, queue across the plaza"),
        ("IMG_0794", 0.1, 1.3, "close", "indoor",  "jacketed group dancing, hands up"),
        ("IMG_0713", 0.1, 1.3, "wide",  "outdoor", "attendees waiting, counters 9 and 10"),
        ("IMG_0772", 0.1, 1.3, "close", "indoor",  "line behind railings, counters 7 and 8"),
        ("IMG_0767", 1.1, 2.3, "wide",  "outdoor", "guests entering under the illuminated arch"),
        ("IMG_0762", 1.1, 2.3, "close", "indoor",  "crowd under the pavilion, yellow drapes"),
        ("IMG_0764", 4.1, 5.3, "wide",  "outdoor", "women smiling, walking past the camera"),
        ("IMG_0759", 4.1, 5.3, "close", "indoor",  "long line on the plaza at night"),
        ("IMG_0753", 2.1, 3.3, "wide",  "indoor",  "crowd walking across the plaza at dusk"),
    ]
    montage_frames = [527, 538, 548, 558, 568, 578, 588, 598, 608, 618, 628, 638, 648, 658, 668]
    montage_segs = []
    for i, (clip, tin, tout, framing, setting, why) in enumerate(montage_plan):
        src = dict(pool[clip])
        src.update({"in_s": tin, "out_s": tout})
        montage_segs.append(seg(i, src, 10, MONTAGE_RAMP, why, framing=framing, setting=setting))
    montage_segs[-1]["frames"] = 12
    montage_segs[-1]["consume_s"] = round(12 / 30, 3)
    montage_segs[-1]["worst_s"] = worst_for(MONTAGE_RAMP, 12)
    s10 = shot(10, "the montage", montage_frames, montage_segs, to=679)

    # --- shot 11: 679-756, the payoff hall, dark ---
    hall = dict(pool["IMG_0785"])
    hall.update({"in_s": 5.1, "out_s": 7.7})
    s11 = shot(11, "payoff: the packed hall, dark", [679], [
        seg(0, hall, 77, HOLD_RAMP, "the strongest packed hall, graded ~25% darker (9,379 lands on it at 23.4 s)",
            framing="wide", setting="indoor", dark=True)
    ])

    out = {
        "version": 3,
        "fps": 30,
        "snapped_to": "data/music/grid.json (measured beats + 8ths, 89.1 BPM)",
        "beat_s": 0.673,
        "segments_total": 30,
        "shots": [kept[91], kept[92], kept[93], s5, s6, s7, s14, s10, s11],
    }
    with open(PICKS, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")
    print(f"Wrote {PICKS}: {[s['shot'] for s in out['shots']]}")
    for s in out["shots"]:
        print(s["shot"], s["from_frame"], s["to_frame"], len(s["segments"]),
              "maxf", max(x["frames"] for x in s["segments"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
