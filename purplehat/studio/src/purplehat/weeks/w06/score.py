#!/usr/bin/env python3
"""
PheWeek-06 score: "The floor that answers". The visitors' footsteps play the music.

Every footstep on the floor is a mallet note picked from the chord under it, so the melody is literally composed by
people walking (each visitor has a register; the first visitor carries the tune). Under it: a bowed pad on
Dmaj7 . Bm9 . Gmaj7 . Asus4 (spec progression, 120 bpm), a soft bass, a felt pulse from the moment the floor wakes and
off-beat shakers once the tracking starts. Foley is cut to the picture's own events: felt shoe taps, tiles waking
(wooden pops rising), the sensor's pings, tracking data ticks, the meeting's chord swell, tiles folding back into the
paper (a falling cascade), three dot landings on D, F# and A and a small sign chime.

Instruments and the room are imported from mediums/onetake/score.py so the series shares one sound family.
Mastered to -14 LUFS integrated, true peak under -1 dBTP.

  node --no-warnings src/purplehat/weeks/w06/cues.mts > /tmp/w06.cues.json
  python3 src/purplehat/weeks/w06/score.py /tmp/w06.cues.json public/phe/weeks/w06.wav
"""
import importlib.util
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("onetake_score", os.path.join(HERE, "../../mediums/onetake/score.py"))
OT = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(OT)
from phe_score import SR, band_noise, env_ad, master, place, t_axis, write_wav, mtof  # noqa: E402  (path set by onetake)

mallet, bowed, bass, click, thud, noise_env, chime, room = OT.mallet, OT.bowed, OT.bass, OT.click, OT.thud, OT.noise_env, OT.chime, OT.room

D4 = 62
# chords as midi offsets from D4; changes on the beat grid (beats from beat 0)
CHORDS = {
    "Dmaj7": [0, 4, 7, 11],
    "Bm9": [-3, 0, 4, 11],  # B D F# C#
    "Gmaj7": [-7, -3, 0, 4],  # G B D F#
    "Asus4": [-5, 0, 2, 7],  # A D E A
}
PLAN = [(0, "Dmaj7"), (4, "Bm9"), (8, "Gmaj7"), (12, "Asus4"), (16, "Dmaj7"), (20, "Bm9"), (23.5, "Gmaj7"), (26.5, "Dmaj7")]
ROOT = {"Dmaj7": 0, "Bm9": -3, "Gmaj7": -7, "Asus4": -5}


def chord_at(b):
    name = PLAN[0][1]
    for bb, nn in PLAN:
        if b >= bb - 0.01:
            name = nn
    return name


def glass(f, v=1.0, length=1.4):
    """the floor's voice: a mallet with a glassy partial on top"""
    n = int(length * SR)
    t = t_axis(n)
    y = mallet(f, 1.0, length, bright=0.8)
    y = y[:n] + 0.18 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t / 0.18)
    return v * y


def music(spec, n):
    spb = 60 / spec["bpm"]
    b0 = spec["beat0"]
    dur = spec["duration"]
    mk = spec["marks"]
    buf = np.zeros((2, n))
    tb = lambda b: b0 + b * spb  # noqa: E731
    # pad: one bowed chord per plan entry, opening as the film goes on
    for i, (bb, name) in enumerate(PLAN):
        t0 = tb(bb) - 0.2
        t1 = tb(PLAN[i + 1][0]) + 0.4 if i + 1 < len(PLAN) else dur
        opening = min(1.0, 0.2 + bb / 30)
        vel = 0.1 if bb < 9 else 0.13
        if name == "Gmaj7" and bb > 23:
            vel = 0.2  # the meeting swells
        if bb > 26:
            vel = 0.24  # the resolve holds under the signature
        for j, iv in enumerate(CHORDS[name]):
            place(buf, bowed(mtof(D4 - 12 + iv), t1 - max(0, t0), vel * (1.0 if j == 0 else 0.6), opening, seed=i * 5 + j), max(0, t0), pan=-0.4 + 0.27 * j)
        if bb >= 8.9 or bb == 0:
            place(buf, bass(mtof(D4 - 24 + ROOT[name]), min(2.2, t1 - t0), 0.3 if bb > 0 else 0.18), max(0, tb(bb)), pan=0)
    # felt pulse on every second beat from the wake until the meeting
    b = math.ceil((mk["wake"] - b0) / spb)
    while tb(b) < mk["pulse"] - 0.05:
        place(buf, thud(0.32, 95, 50, 0.11), tb(b), 0, 1.0)
        b += 2
    # off-beat shakers while the tracking runs
    b = math.ceil((mk["think"] - b0) / spb) + 0.5
    while tb(b) < mk["meet"] - 0.05:
        m = int(0.08 * SR)
        place(buf, 0.07 * band_noise(m, 5000, 12000, seed=int(b * 10)) * env_ad(m, 0.004, 0.03), tb(b), 0.25 * (1 if int(b) % 2 else -1), 1.0)
        b += 1
    # the signature: the floor's voice keeps answering, slowly, in the home chord (8ths thinning to quarters)
    arp = [0, 7, 4, 11, 7, 12, 4, 7, 0, 11, 7, 4]
    tw = mk["word"]
    for j, iv in enumerate(arp):
        tj = tw + 0.25 * j + 0.012 * j * j
        if tj > dur - 0.8:
            break
        place(buf, glass(mtof(D4 + 12 + iv), 0.2 * (1 - j / 16), 1.8), tj, -0.35 + 0.7 * ((j * 5) % 7) / 6, 1.0)
    place(buf, bass(mtof(D4 - 24), dur - tw, 0.28), tw - 0.2, pan=0)
    return buf


def foley(spec, n):
    spb = 60 / spec["bpm"]
    b0 = spec["beat0"]
    buf = np.zeros((2, n))
    reg = [12, 19, 7, 24, 14]  # each visitor's register (semitones above D3)
    vel = [0.5, 0.32, 0.32, 0.22, 0.22]
    for i, c in enumerate(spec["cues"]):
        k, t, v, pan = c["kind"], c["t"], c.get("v", 1.0), c.get("pan", 0.0)
        dur = c.get("dur", 0.4)
        if k == "step":
            # the shoe: a felt tap with a little heel click
            place(buf, thud(0.22 * v, 150, 80, 0.035), t, pan, 1.0)
            place(buf, click(1800, 0.08 * v, 0.003, seed=i), t + 0.004, pan, 1.0)
            if c["floor"] and not c["together"]:
                b = (t - b0) / spb
                ch = CHORDS[chord_at(b)]
                vo = c["voice"]
                tone = ch[(c["idx"] * (2 if vo == 0 else 1) + vo) % len(ch)]
                note = 50 + reg[vo] + tone
                # keep each voice inside its band
                while note > 50 + reg[vo] + 9:
                    note -= 12
                place(buf, glass(mtof(note), vel[vo] * (1.15 if b < 9 else 1.0)), t, pan * 0.8, 1.0)
        elif k == "wake":
            r = np.random.default_rng(3)
            for j in range(26):
                tj = t + dur * (j / 26) ** 1.3
                place(buf, click(700 + 60 * j, 0.25 + 0.2 * r.random(), 0.008, seed=600 + j), tj, r.uniform(-0.6, 0.6), 0.5)
                place(buf, thud(0.08, 260 + 10 * j, 180, 0.02), tj, 0, 0.5)
            place(buf, glass(mtof(D4 + 12), 0.35, 2.0), t, 0, 1.0)
        elif k == "draw":
            m = int((dur + 0.1) * SR)
            tt = t_axis(m)
            e = np.clip(tt / 0.05, 0, 1) * np.clip((dur + 0.1 - tt) / 0.1, 0, 1)
            place(buf, v * band_noise(m, 1800, 6500, tilt=-3, seed=500 + i) * e, t, pan, 0.14)
        elif k == "ping":
            m = int(0.9 * SR)
            tt = t_axis(m)
            f = mtof(D4 + 24 + [0, 4, 7, 11, 14][c["note"]])
            place(buf, v * np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.25) * np.clip(tt / 0.002, 0, 1), t, pan, 0.16)
        elif k == "data":
            r = np.random.default_rng(9)
            tt = t
            while tt < t + dur:
                place(buf, click(4200 + 900 * r.random(), 0.05 + 0.05 * r.random(), 0.0015, seed=int(tt * 1000)), tt, r.uniform(-0.5, 0.5), 1.0)
                tt += 1 / 15
        elif k == "pulse":
            place(buf, noise_env(0.9, 300, 5000, 0.5, "swell", seed=77), t - 0.55, 0, 0.3)
            for j, iv in enumerate([-7, -3, 0, 4, 12]):
                place(buf, glass(mtof(D4 + iv), 0.3, 2.4), t + 0.012 * j, -0.4 + 0.2 * j, 1.0)
            place(buf, thud(0.6, 90, 45, 0.18), t, 0, 1.0)
        elif k == "clear":
            r = np.random.default_rng(12)
            for j in range(30):
                tj = t + dur * (j / 30) ** 0.8
                place(buf, click(2400 - 50 * j, 0.18 * (1 - j / 34), 0.004, seed=700 + j), tj, r.uniform(-0.6, 0.6), 0.5)
            place(buf, noise_env(dur, 600, 4000, 0.25, "burst", seed=78), t, 0, 0.4)
        elif k == "pen":
            m = int((dur + 0.08) * SR)
            tt = t_axis(m)
            e = np.clip(tt / 0.02, 0, 1) * np.clip((dur + 0.08 - tt) / 0.08, 0, 1)
            place(buf, v * band_noise(m, 2200, 7500, tilt=-3, seed=310 + i) * e, t, pan, 0.14)
        elif k == "land":
            note = D4 + [0, 4, 7][c["note"]]
            place(buf, glass(mtof(note), 0.6, 2.6), t, pan, 1.0)
            place(buf, glass(mtof(note + 12), 0.18, 1.6), t + 0.01, pan, 1.0)
            place(buf, thud(0.5, 105, 50, 0.1), t, 0, 0.6)
        elif k == "rise":
            place(buf, noise_env(dur, 1500, 7000, v, "swell", seed=400 + i), t - dur * 0.6, pan, 0.16)
        elif k == "sign":
            place(buf, chime(mtof(D4 + 24), v), t, -0.15, 0.15)
            place(buf, chime(mtof(D4 + 31), v * 0.6), t + 0.05, 0.2, 0.12)
        elif k == "tick":
            place(buf, click(2600, v, 0.003, seed=i), t, pan, 0.2)
        else:
            raise ValueError(f"unknown cue kind {k!r}")
    return buf


def main(argv):
    spec = json.load(open(argv[1]))
    dur = float(spec["duration"])
    n = int(math.ceil(dur * SR))
    mus = music(spec, n)
    fx = foley(spec, n)
    env = np.max(np.abs(fx), axis=0)
    a = math.exp(-1 / (0.15 * SR))
    sm = np.copy(env)
    for i in range(1, n):
        sm[i] = max(env[i], sm[i - 1] * a)
    duck = 1 - 0.25 * np.clip(sm / (np.max(sm) + 1e-9) * 2, 0, 1)
    mix = room(mus * duck + fx, mix=0.22)
    t = t_axis(n)
    mix *= np.clip(t / 0.01, 0, 1) * np.clip((dur - t) / 0.7, 0, 1) ** 1.5
    x, lufs, tp = master(mix, -14.0)
    write_wav(argv[2], x)
    print(f"{argv[2]}: {dur:.2f} s, {lufs:.1f} LUFS integrated, true peak {tp:.1f} dBTP")


if __name__ == "__main__":
    main(sys.argv)
