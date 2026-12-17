#!/usr/bin/env python3
"""
Score + foley for PheWeek-02 "Conferences & PCO" (hairline isometric machine). Numpy only, no samples.

The instruments and the loudness pass are imported from the isometric medium's score
(mediums/isometric/score.py: music box, bass, bell, wooden knocks, ticks, noise beds, thumps, -14 LUFS normaliser)
so the series sounds like one family. New here: a soft marimba (bar model: fundamental, 3.9x and 9.2x modes with
fast decay and a mallet click), a warm sine pad on the chord plan, a felted kick, paper foley for the abstracts.

Usage: python3 score.py cues.json out.wav     (cues.json from timeline.ts -> cues())
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("iso_score", os.path.join(HERE, "../../mediums/isometric/score.py"))
iso = importlib.util.module_from_spec(spec)
spec.loader.exec_module(iso)
SR, place, mtof, t_axis, env_exp = iso.SR, iso.place, iso.mtof, iso.t_axis, iso.env_exp
knock, tick, noise_bed, thump, bell, musicbox, bass, bandnoise = iso.knock, iso.tick, iso.noise_bed, iso.thump, iso.bell, iso.musicbox, iso.bass, iso.bandnoise
RNG = np.random.default_rng(2)


def marimba(m, v=0.4, dur=1.4):
    n = int(dur * SR)
    t = t_axis(n)
    f = mtof(m)
    tau = 0.55 * (440 / f) ** 0.5
    s = np.sin(2 * np.pi * f * t) * env_exp(n, tau, 0.002)
    s += 0.18 * np.sin(2 * np.pi * f * 3.93 * t) * env_exp(n, tau * 0.18, 0.001)
    s += 0.05 * np.sin(2 * np.pi * f * 9.2 * t) * env_exp(n, 0.02, 0.0005)
    c = bandnoise(int(0.008 * SR), 800, 4000) * env_exp(int(0.008 * SR), 0.002, 0.0002)
    s[: len(c)] += 0.08 * c
    return s * v


def pad(notes, dur, v=0.05):
    n = int(dur * SR)
    t = t_axis(n)
    s = np.zeros(n)
    for m in notes:
        f = mtof(m)
        for det in (-0.12, 0.12):
            s += np.sin(2 * np.pi * f * (1 + det / 100) * t + RNG.uniform(0, 6))
        s += 0.2 * np.sin(2 * np.pi * 2 * f * t)
    a = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.8).clip(0)
    return s * a * v / max(1, len(notes))


def kick(v=0.5):
    a, b = thump(58, 0.9 * v), knock(160, 0.12 * v, 0.03)
    a[: len(b)] += b
    return a


def paper(v=0.5):
    s = noise_bed(0.09, 1800, 7000, 0.22 * v, fade=0.03)
    return s


# chord plan in beats: (beat, root, tones)
CHORDS = [
    (0, 62, [0, 4, 7, 11]), (4, 62, [0, 4, 7, 11]), (8, 59, [0, 3, 7, 10]), (12, 55, [0, 4, 7, 11]), (16, 57, [0, 4, 7, 9]),
    (20, 62, [0, 4, 7, 11]), (22, 59, [0, 3, 7, 10]), (24, 55, [0, 4, 7, 11]), (25.5, 57, [0, 5, 7, 10]), (28.5, 62, [0, 4, 7, 11, 14]),
]


def chord_at(b):
    c = CHORDS[0]
    for ch in CHORDS:
        if ch[0] <= b + 1e-6:
            c = ch
    return c


def build(cues_path, out_path):
    cue = json.load(open(cues_path))
    dur = cue["duration"] + 1.0
    spb = 60.0 / cue["bpm"]
    N = int(dur * SR)
    mus = np.zeros((2, N))
    fol = np.zeros((2, N))

    # pad: from the hook to the end, chord by chord
    for i, (b, root, tones) in enumerate(CHORDS):
        b1 = CHORDS[i + 1][0] if i + 1 < len(CHORDS) else cue["duration"] / spb
        notes = [root - 12 + x for x in tones[:4]]
        place(mus, pad(notes, (b1 - b) * spb + 0.6, 0.05 if b < 4 else 0.06), b * spb, pan=0)
    # marimba arpeggio on 8ths, beat 4 .. 25.5 (the machine runs)
    pat = [0, 1, 2, 3, 2, 1, 3, 2]
    for i in range(int(4 / 0.5), int(25.5 / 0.5)):
        b = i * 0.5
        _, root, tones = chord_at(b)
        m = root + tones[pat[i % 8] % len(tones)]
        if i % 8 == 7:
            m += 12
        v = 0.26 if i % 2 == 0 else 0.17
        place(mus, marimba(m, v), b * spb, pan=-0.25 + 0.5 * ((i % 4) / 3))
    # bass on chord changes
    for b, root, _ in CHORDS:
        if 4 <= b <= 26:
            place(mus, bass(root - 24, 0.2), b * spb)
    # kick on 1 (and the and-of-2) of every bar while the machine runs; hats on the off-beats from beat 12
    for bar in range(1, 7):
        place(mus, kick(0.55), bar * 4 * spb)
        place(mus, kick(0.3), (bar * 4 + 2.5) * spb)
    for b in range(12, 25):
        place(fol, tick(True, 0.06), (b + 0.5) * spb, pan=0.3)
    # the resolve: bass + bell on the end card
    place(mus, bass(38, 0.22, 3.5), 28.5 * spb)

    KEY, SCALE = 62, [0, 2, 4, 5, 7, 9, 11]
    for c in cue["cues"]:
        t, k, v = c["t"], c["kind"], c.get("v", 0.7)
        d = c.get("dur", 0.4)
        note = c.get("note", 0)
        if k == "stop":
            place(fol, tick(True, 0.4 * v), t)
            place(fol, thump(70, 0.7 * v), t)
            place(mus, musicbox(KEY + 24, 0.4 * v), t)
        elif k == "pen":
            s = noise_bed(d, 2200, 7000, 0.05 * v, am=0.6, am_rate=9)
            place(fol, s, t, pan=-0.1)
        elif k == "marble":
            place(fol, knock(1150, 0.5 * v), t)
            for dt, g in [(0.2, 0.3), (0.32, 0.12)]:
                place(fol, knock(1150, 0.5 * v * g), t + dt)
        elif k == "paper":
            place(fol, paper(v), t, pan=-0.3)
        elif k == "stamp":
            place(fol, thump(90, 0.35 * v), t)
            place(fol, knock(850, 0.28 * v, 0.03), t, pan=-0.2)
        elif k == "tock":
            m = KEY + 12 + SCALE[note % 7] + 12 * (note // 7)
            place(fol, knock(mtof(m) * 2, 0.2 * v / 0.3, 0.05), t, pan=-0.3)
        elif k == "roll":
            place(fol, noise_bed(d, 120, 700, 0.08 * v, am=0.35, am_rate=11, fade=0.08), t, pan=0.15)
        elif k == "slide":
            place(fol, noise_bed(0.18, 1500, 6000, 0.1 * v, fade=0.06), t, pan=0.2)
        elif k == "clack":
            place(fol, knock(1700, 0.33 * v, 0.02), t)
            place(fol, knock(1500, 0.22 * v, 0.02), t + 0.07)
        elif k == "seatfill":
            for j in range(4):
                place(fol, knock(1300 + 70 * (note % 5) + 30 * j, 0.1 * v, 0.018), t + j * 0.018, pan=-0.4 + 0.08 * note)
        elif k == "seat":
            place(fol, knock(1000, 0.45 * v), t)
            place(fol, thump(70, 0.3 * v), t)
        elif k == "scan":
            for i in range(10):
                place(fol, tick(True, 0.05 * v), t + i * 0.04, pan=-0.2 + 0.04 * i)
        elif k == "relay":
            for i in range(3):
                place(fol, knock(520, 0.28 * v, 0.03), t + i * 0.067, pan=-0.3 + 0.3 * i)
        elif k == "fold":
            for i in range(10):
                place(fol, knock(1400 - 60 * i, 0.11 * v * (1 - i / 14), 0.02), t + i * 0.05, pan=0.4 - 0.08 * i)
            place(fol, noise_bed(d, 200, 1600, 0.04 * v, fade=0.3), t)
        elif k == "drop":
            m = KEY + 24 + SCALE[note % 7]
            place(mus, musicbox(m, 0.36 * v), t)
            place(fol, knock(1250, 0.3 * v), t)
            for dt, g in [(0.353, 0.35), (0.515, 0.14)]:
                place(fol, knock(1250, 0.3 * v * g), t + dt)
        elif k == "sign":
            for i, m in enumerate([74, 78, 81, 85, 88]):
                place(mus, musicbox(m, 0.26 - 0.02 * i, 3.4), t + i * 0.055, pan=-0.2 + 0.1 * i)
            place(mus, bell(86, 0.2 * v), t + 0.02, pan=0.1)

    mix = mus * 0.8 + fol
    F = np.fft.rfft(mix, axis=1)
    f = np.fft.rfftfreq(mix.shape[1], 1 / SR)
    F *= (f / np.sqrt(f * f + 35.0 ** 2))[None, :]
    mix = np.fft.irfft(F, mix.shape[1], axis=1)
    for dl, g in [(0.043, 0.16), (0.089, 0.09), (0.151, 0.05)]:
        i = int(dl * SR)
        mix[0, i:] += g * mix[1, :-i]
        mix[1, i:] += g * mix[0, :-i]
    mix = mix[:, : int(cue["duration"] * SR)]
    fade = int(0.4 * SR)
    mix[:, -fade:] *= np.linspace(1, 0, fade) ** 2
    return iso.normalise(mix, out_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
