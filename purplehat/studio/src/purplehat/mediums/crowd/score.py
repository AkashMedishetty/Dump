#!/usr/bin/env python3
"""
Score + foley for PheMedium-crowd, synthesised from the simulation's own events (numpy only, no samples).

The crowd plays the music: every scan at a gate is a soft tick and every delegate who sits down is a mallet note,
both quantised to the 16th-note grid (100 bpm). The pitch of a seat note comes from where the seat is in the
hall (left = low, right = high, F major pentatonic), so as the three halls fill you hear the mark being "written".
Under it: felt-piano chords on a slow progression, a soft root bass, shuffling footsteps whose density follows
the number of people walking, door latches, the hinge clacks of the folding partitions, pen on paper when the
plan drafts and when the master strokes ink, pops when the logo's dots bloom, a chime on the tagline.

Mastered to -14 LUFS integrated, true peak under -1 dBTP (helpers from scripts/phe_score.py).

  node --experimental-strip-types --no-warnings src/purplehat/mediums/crowd/cues.mts v > cues-v.json
  python3 src/purplehat/mediums/crowd/score.py cues-v.json score-v.wav
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../scripts"))
from phe_score import SR, place, band_noise, env_ad, t_axis, whoosh, draw_hush, chime, master, write_wav, thump, mtof  # noqa: E402

RNG = np.random.default_rng(23)
TONIC = 65  # F4
PENTA = [0, 2, 4, 7, 9]


def penta(i, base=TONIC):
    return base + PENTA[i % 5] + 12 * (i // 5)


# ------------------------------------------------------------------ instruments

def mallet(f, v=1.0, length=0.9):
    """wooden mallet / kalimba: inharmonic partials (1, 3.93, 9.1) with fast upper decays, soft felt attack"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.32)
    y += 0.28 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.06)
    y += 0.08 * np.sin(2 * np.pi * f * 9.1 * t) * np.exp(-t / 0.018)
    y *= np.clip(t / 0.0025, 0, 1)
    knock = band_noise(n, 600, 2400, seed=int(f) % 97) * env_ad(n, 0.0005, 0.006) * 0.25
    return v * (y + knock)


def felt_note(f, v=1.0, length=3.2):
    """felt piano: stretched harmonics, each decaying faster than the last, a muted hammer thud"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.zeros(n)
    for h in range(1, 9):
        fh = f * h * (1 + 0.0004 * h * h)
        if fh > 9000:
            break
        amp = (1 / h ** 1.25) * (0.55 if h == 2 else 1)
        y += amp * np.sin(2 * np.pi * fh * t + h) * np.exp(-t * (0.55 + 0.9 * h))
    y *= np.clip(t / 0.008, 0, 1)
    hammer = band_noise(n, 120, 900, seed=int(f) % 53) * env_ad(n, 0.001, 0.02) * 0.12
    return v * (y + hammer) / 2.4


def blip(v=1.0, f=3100):
    n = int(0.06 * SR)
    t = t_axis(n)
    y = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t)) * env_ad(n, 0.0006, 0.012)
    return v * y


def step(v=1.0, seed=None):
    """one footstep: a soft heel thud plus a sole scuff"""
    n = int(0.08 * SR)
    lo = band_noise(n, 90, 420, seed=seed) * env_ad(n, 0.002, 0.018)
    hi = band_noise(n, 1500, 5200, seed=None if seed is None else seed + 1) * env_ad(n, 0.004, 0.025) * 0.35
    return v * (lo + hi)


def clack(v=1.0, f=1400, seed=None):
    """a partition panel folding home: a short woody resonance"""
    n = int(0.18 * SR)
    t = t_axis(n)
    body = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.025) + 0.5 * np.sin(2 * np.pi * f * 1.61 * t) * np.exp(-t / 0.015)
    tick = band_noise(n, 2000, 7000, seed=seed) * env_ad(n, 0.0003, 0.003)
    return v * (0.7 * body + 0.6 * tick)


def latch(v=1.0):
    n = int(0.12 * SR)
    a = band_noise(n, 1800, 6000, seed=5) * env_ad(n, 0.0004, 0.004)
    b = np.roll(band_noise(n, 900, 3500, seed=6) * env_ad(n, 0.0004, 0.006), int(0.035 * SR))
    return v * (a + 0.8 * b)


# ------------------------------------------------------------------ harmony

CHORDS = [  # (beat, semitones above F, chord tones)
    (0, 0, [0, 7, 14]),          # I (open fifth + 9) while the plan drafts
    (2, 0, [0, 4, 7, 14]),       # I add9: doors open
    (6, 9, [0, 3, 7, 10]),       # vi7
    (10, 5, [0, 4, 7, 11, 14]),  # IVmaj9
    (14, 2, [0, 3, 7, 10, 14]),  # ii9
    (18, 7, [0, 5, 7, 10]),      # V7sus: the last people find their seats
    (21, 5, [0, 4, 7, 11, 14]),  # IVmaj9: the partitions fold
    (22, 0, [0, 4, 7, 11, 14]),  # Imaj9: the mark reads
    (26, 5, [0, 4, 7, 14]),      # IV add9
    (27, 0, [0, 4, 7, 11, 14]),  # Imaj9: the signature
]


def chord_at(beat):
    cur = CHORDS[0]
    for c in CHORDS:
        if c[0] <= beat + 1e-6:
            cur = c
    return cur


def voice(root, ints):
    notes = []
    for iv in ints:
        m = TONIC - 12 + root + iv
        while m < TONIC - 7:
            m += 12
        while m > TONIC + 9:
            m -= 12
        notes.append(m)
    return sorted(set(notes))


# ------------------------------------------------------------------ build

def build(c):
    fps, bpm, total = c["fps"], c["bpm"], c["total"]
    T = c["T"]
    spb = 60 / bpm
    dur = total / fps
    sixteenth = spb / 4
    N = int(math.ceil(dur * SR)) + SR
    music = np.zeros((2, N))
    fx = np.zeros((2, N))
    crowd = np.zeros((2, N))  # footsteps, scans, seat notes: ducked while the camera walks with you
    sec = lambda f: f / fps  # noqa: E731

    # felt piano: struck on every chord change, re-struck softly every 2 beats through the flow
    strikes = []
    for i, (b0, root, ints) in enumerate(CHORDS):
        b1 = CHORDS[i + 1][0] if i + 1 < len(CHORDS) else total / fps / spb
        b = b0
        k = 0
        while b < b1 - 1e-6:
            strikes.append((b, root, ints, 1.0 if k == 0 else 0.55))
            b += 2
            k += 1
    for b, root, ints, v in strikes:
        if b * spb >= dur - 0.3:
            continue
        loud = 0.55 if b < 2 else (1.35 if b in (22, 27) else 1.0)
        for j, m in enumerate(voice(root, ints)):
            # a slight roll, low to high, like a hand on the keys
            place(music, felt_note(mtof(m), v * loud * 0.5), b * spb + j * 0.012, pan=-0.3 + 0.6 * j / 4, gain=0.5)
    # bass: chord root on beats 1 and 3 from the doors opening to the last seat; then long notes
    for beat in range(2, 21, 2):
        _, root, _ = chord_at(beat)
        f = mtof(TONIC - 24 + root)
        n = int(1.4 * SR)
        t = t_axis(n)
        y = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * env_ad(n, 0.012, 0.45)
        place(music, y, beat * spb, gain=0.32)
    for beat, dur_b in ((22, 4), (27, 6)):
        _, root, _ = chord_at(beat)
        f = mtof(TONIC - 24 + root)
        n = int(dur_b * spb * SR)
        t = t_axis(n)
        y = np.sin(2 * np.pi * f * t) * np.clip(t / 0.05, 0, 1) * np.exp(-t / (dur_b * spb * 0.5))
        place(music, y, beat * spb, gain=0.3)

    # pen on paper: the plan drafting (0 - 1.4 s) and the master strokes inking
    place(fx, draw_hush(1.3, 0.9, seed=1), 0.05, -0.2, 0.22)
    place(fx, draw_hush(0.6, 0.7, seed=2), 0.5, 0.3, 0.16)
    for k in range(5):
        place(fx, draw_hush(0.22, 0.9, seed=10 + k), sec(T["strokes"]) + k * 0.11, -0.4 + 0.2 * k, 0.09)

    # footsteps: density follows the number of people walking on screen
    for f, (cnt, pan) in enumerate(c["walk"]):
        if cnt <= 0:
            continue
        lam = min(cnt, 260) * 1.25 / fps  # ~1.25 audible steps per person per second, before the room masks them
        k = RNG.poisson(lam)
        for _ in range(k):
            tt = sec(f) + RNG.uniform(0, 1 / fps)
            place(crowd, step(RNG.uniform(0.25, 0.6)), tt, float(np.clip(pan + RNG.normal(0, 0.45), -1, 1)), 0.035)

    # doors
    place(fx, latch(0.8), sec(T["entranceOpen"]) - 0.06, 0.0, 0.3)
    place(fx, thump(0.9, 80, 45, 0.18), sec(T["entranceOpen"]), 0.0, 0.45)
    place(fx, whoosh(0.7, 0.6, 200, 2200, seed=3), sec(T["entranceOpen"]) - 0.05, 0.0, 0.3)
    place(fx, latch(0.5), sec(T["hallDoorsOpen"]) - 0.03, -0.5, 0.22)
    place(fx, latch(0.45), sec(T["hallDoorsOpen"]) + 0.02, 0.1, 0.2)
    place(fx, latch(0.45), sec(T["hallDoorsOpen"]) + 0.05, 0.6, 0.2)

    # scans: ticks on the 16th grid
    slots = {}
    for s in c["scans"]:
        q = round(sec(s["f"]) / sixteenth)
        slots.setdefault(q, []).append(s["x"])
    for q, xs in slots.items():
        v = 0.28 + 0.12 * min(len(xs), 4)
        place(crowd, blip(v, 3100 if q % 4 else 3500), q * sixteenth, float(np.mean(xs)), 0.1)

    # seats: mallet notes on the 16th grid, pitch from the seat's place in the halls
    slots = {}
    for s in c["seats"]:
        q = round(sec(s["f"]) / sixteenth)
        slots.setdefault(q, []).append(s)
    for q, ss in sorted(slots.items()):
        beat = q / 4
        ss = sorted(ss, key=lambda s: s["x"])
        picks = [ss[0]] if len(ss) == 1 else [ss[0], ss[-1]]
        used = set()
        for s in picks:
            idx = int(round((s["x"] + 1) / 2 * 9 + (0.5 - s["y"]) * 2))
            idx = max(0, min(11, idx))
            if idx in used:
                continue
            used.add(idx)
            m = penta(idx, TONIC)
            # keep clear of the chord's avoid notes: nudge to the nearest chord or pentatonic tone (already penta)
            v = 0.42 + 0.1 * min(len(ss), 3)
            place(crowd, mallet(mtof(m), v), q * sixteenth, float(s["x"]) * 0.8, 0.24)

    # you: a hop and a landing on the beat (the E dot)
    place(fx, whoosh(0.4, 0.35, 500, 4000, seed=7), sec(T["youLand"] - 16), 0.5, 0.2)
    place(music, mallet(mtof(TONIC + 19), 0.9, 1.4), sec(T["youLand"]), 0.5, 0.55)
    place(fx, thump(0.6, 110, 60, 0.1), sec(T["youLand"]), 0.4, 0.35)

    # partitions fold: hinge clacks ripple top to bottom, both walls, plus a low swell
    for wall, pan in ((0, -0.35), (1, 0.35)):
        for i in range(10):
            tt = sec(T["partitions"]) + 0.08 + i * 0.045 + wall * 0.02
            place(fx, clack(0.55 - 0.03 * i, 1250 + 60 * i + 90 * wall, seed=40 + i + 10 * wall), tt, pan, 0.28)
    place(fx, whoosh(0.9, 0.5, 120, 1200, seed=9), sec(T["partitions"]) - 0.1, 0.0, 0.3)
    # trails rewind into the seats: a reversed air swell that lands on the downbeat of the reveal
    n = int(1.0 * SR)
    t = t_axis(n)
    air = band_noise(n, 2500, 9000, tilt=-2, seed=12) * (t / 1.0) ** 2.5 * np.clip((1.0 - t) / 0.03, 0, 1)
    place(fx, air, sec(T["partitions"] + 6), 0.0, 0.12)

    # the logo's dots bloom: pitched pops (F, A, C)
    for key, m, pan in (("dotP", TONIC + 12, -0.4), ("doth", TONIC + 16, 0.0), ("dotE", TONIC + 19, 0.4)):
        place(music, mallet(mtof(m), 0.85, 1.6), sec(T[key]), pan, 0.5)
        place(fx, thump(0.5, 140, 80, 0.06), sec(T[key]), pan, 0.3)
    # the signature
    place(fx, chime(mtof(TONIC + 24), 0.8), sec(T["tag"]), -0.15, 0.2)
    place(fx, chime(mtof(TONIC + 19), 0.6), sec(T["tag"]) + 0.05, 0.2, 0.18)

    # duck the crowd while the camera follows you (same easing windows as the film, smoothstep approximation)
    fol = c.get("follow")
    if fol:
        tt = t_axis(N) * fps
        ss = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))  # noqa: E731
        uf = ss((tt - fol["in"]) / 44) * (1 - ss((tt - fol["out"]) / 50))
        crowd *= 1 - 0.6 * uf
    mix = music * 0.85 + crowd * 0.85 + fx
    mix = mix[:, : int(dur * SR)]
    tt = t_axis(mix.shape[1])
    mix *= np.clip(tt / 0.01, 0, 1) * np.clip((dur - tt) / 0.6, 0, 1) ** 1.5
    return mix


def main(argv):
    c = json.load(open(argv[1]))
    x, lufs, tp = master(build(c), -14.0)
    write_wav(argv[2], x)
    print(f"{argv[2]}: {c['total'] / c['fps']:.2f} s, {lufs:.1f} LUFS, true peak {tp:.1f} dBTP")


if __name__ == "__main__":
    main(sys.argv)
