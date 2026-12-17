#!/usr/bin/env python3
"""
Score + foley for PheWeek-07 (MICE, letter by letter), synthesised in numpy: no samples.

The rhythm section is the collage's own materials, imported from the collage medium's score
(mediums/collage/score.py: palm = card pressed flat, slap = sheet slapped down, snip = scissors, tape, slide,
upright bass, ink): the series sounds like one table. New here: a marimba (wooden bars, soft yarn mallets)
that plays one motif per letter, each on its own chord of D - Bm7 - Gmaj7 - A, in 5/4, because every
letter gets five beats.

Hook: four palm slams, the marimba stacking D, F#, A, D. Sections: sheet slide-in, scissors and lift, label slaps,
tape, a pitched pop for the blue dot sticker. Collapse: four sheets pulled off, a rising marimba run as the four
words are stuck on, D major. End: scraps cleared, the ink flood, the logo's dots land A - D - F# with the brand's
two soft rebounds, tagline laid down on Dmaj9, a bell on the url. 120 bpm, -14 LUFS, true peak under -1 dBTP.

Usage: python3 score.py [out.wav]
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "scripts"))
from phe_score import SR, band_noise, bounce_contacts, chime, env_ad, master, place, pop, t_axis, whoosh, write_wav  # noqa: E402

_spec = importlib.util.spec_from_file_location("collage_score", os.path.join(HERE, "..", "..", "mediums", "collage", "score.py"))
CS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(CS)
palm, slap, snip, tape, slide, bass, ink = CS.palm, CS.slap, CS.snip, CS.tape, CS.slide, CS.bass, CS.ink

TL = json.load(open(os.path.join(HERE, "timeline.json")))
FPS, BEAT, OFF = TL["fps"], TL["beat"], TL["offset"]
DUR = TL["frames"] / FPS
R = np.random.default_rng(707)


def S(n):
    """beat n -> seconds"""
    return (OFF + n * BEAT) / FPS


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def marimba(f, v=1.0, length=1.2):
    """rosewood bar: fundamental + the tuned 4th and ~10th partials, yarn mallet, short woody decay"""
    n = int(length * SR)
    t = t_axis(n)
    dec = 0.42 * (440 / max(f, 110)) ** 0.35
    y = (np.sin(2 * np.pi * f * t) * np.exp(-t / dec)
         + 0.32 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / (dec * 0.22))
         + 0.06 * np.sin(2 * np.pi * f * 9.3 * t) * np.exp(-t / 0.03))
    # resonator: a hollow body under the fundamental
    y += 0.25 * np.sin(2 * np.pi * f * t + 0.6) * np.exp(-t / (dec * 1.4)) * (1 - np.exp(-t / 0.01))
    mallet = band_noise(n, 300, 2400, tilt=-2, seed=int(f) % 997) * env_ad(n, 0.0008, 0.008) * 0.3
    y = (y + mallet) * np.clip(t / 0.0015, 0, 1) * np.clip((length - t) / 0.05, 0, 1)
    return v * y


def kick(v=1.0):
    """the slam: a palm on the table, and a deep body under it"""
    s = palm(1.0)
    n = len(s)
    t = t_axis(n)
    sub = np.sin(2 * np.pi * (62 - 18 * np.clip(t / 0.2, 0, 1)) * t) * np.exp(-t / 0.18) * 0.7
    return v * (s + sub)


# harmony: D, Bm7, Gmaj7, A (one chord per letter), voicings for the marimba and the bass root
CHORDS = [
    (38, [62, 66, 69, 74, 78]),   # D
    (35, [62, 66, 69, 71, 74]),   # Bm7
    (31, [62, 66, 67, 71, 74]),   # Gmaj7
    (33, [61, 64, 69, 71, 76]),   # A (add9)
]
# a 5/4 motif in eighths: (beat offset, chord-tone index, velocity)
MOTIF = [(0, 0, 0.9), (0.5, 2, 0.6), (1, 1, 0.7), (1.5, 3, 0.55), (2, 4, 0.8), (3, 3, 0.6), (3.5, 2, 0.5), (4, 1, 0.55), (4.5, 2, 0.45)]


def main(path):
    n = int((DUR + 0.5) * SR)
    mus = np.zeros((2, n))
    fol = np.zeros((2, n))
    rel = TL["rel"]

    # ---------------- hook: four slams, the D chord stacked bar by bar
    for i, (b, m) in enumerate(zip(TL["hook"]["letters"], [50, 54, 57, 62])):
        t = S(b)
        place(fol, kick(0.85), t)
        place(fol, slap(0.6, bright=0.8, seed=10 + i), t, pan=(-0.3, 0.3, -0.2, 0.2)[i])
        place(fol, slide(5 / FPS, 0.12, seed=20 + i), t - 5 / FPS)
        place(mus, marimba(mtof(m), 0.55, length=1.6), t, pan=-0.2 + 0.13 * i)
        place(mus, marimba(mtof(m + 12), 0.3, length=1.2), t + 0.004, pan=0.2 - 0.13 * i)
    place(mus, bass(mtof(38), 0.8, length=2.2), S(0))
    place(fol, snip(0.3, seed=31), S(TL["hook"]["fig"]) - 0.1, pan=-0.2)
    place(fol, slap(0.3, bright=1.3, seed=32), S(TL["hook"]["fig"]))

    # ---------------- sections: groove in 5/4, one chord and one motif per letter
    for k, s0 in enumerate(TL["sections"]):
        root, tones = CHORDS[k]
        for b in np.arange(0, 5, 0.5):
            t = S(s0 + b)
            if b in (0, 3):
                place(mus, palm(0.5), t)
            if b in (2, 4):
                place(mus, slap(0.2, bright=0.8, seed=int((s0 + b) * 10)), t, pan=0.1)
            if b % 1 == 0.5:
                place(mus, snip(0.1, seed=int((s0 + b) * 10) + 1), t, pan=0.35 if int(b) % 2 else -0.35)
        for off, m, v in ((0, root, 0.9), (1.5, root + 7, 0.55), (3, root + 12, 0.5), (4, root + 7, 0.5), (4.5, root + 10 if k < 3 else root + 11, 0.4)):
            place(mus, bass(mtof(m), v), S(s0 + off))
        for off, idx, v in MOTIF:
            place(mus, marimba(mtof(tones[idx] + 12), 0.34 * v), S(s0 + off), pan=-0.3 + 0.15 * idx)
        # soft chord bed under the section: two bars, low marimba roll
        for j, m in enumerate(tones[:3]):
            place(mus, marimba(mtof(m), 0.12, length=1.8), S(s0) + 0.02 * j, pan=-0.2 + 0.2 * j)

        # foley
        sd = 100 * (k + 1)
        t = S(s0)
        place(fol, whoosh(8 / FPS + 0.05, 0.28, lo=200, hi=3200, seed=sd), t - 8 / FPS - 0.05, pan=(0.5, 0.0, -0.5, 0.0)[k])
        place(fol, slap(0.8, bright=0.7, seed=sd + 1), t)
        # scissors go in, the letter is lifted out and put down
        place(fol, snip(0.55, seed=sd + 2), S(s0 + rel["lift"]) - 0.06, pan=0.15)
        place(fol, snip(0.45, seed=sd + 3), S(s0 + rel["lift"]) + 0.07, pan=0.2)
        place(fol, whoosh(0.22, 0.12, lo=600, hi=5000, seed=sd + 4), S(s0 + rel["lift"]) + 0.05)
        place(fol, slap(0.6, bright=0.9, seed=sd + 5), S(s0 + rel["land"]))
        place(fol, palm(0.3), S(s0 + rel["land"]))
        for key, v, br in (("num", 0.25, 1.5), ("word", 0.5, 1.1)):
            tt = S(s0 + rel[key])
            place(fol, slide(6 / FPS, 0.14, seed=sd + 10 + len(key)), tt - 6 / FPS, pan=-0.3)
            place(fol, slap(v, bright=br, seed=sd + 12 + len(key)), tt, pan=-0.2)
        for i, d in enumerate(rel["desc"]):
            place(fol, slap(0.3, bright=1.3, seed=sd + 20 + i), S(s0 + d), pan=-0.25)
        if k in (1, 2, 3):
            tt = S(s0 + rel["accent"])
            place(fol, slide(8 / FPS, 0.22, seed=sd + 30), tt - 8 / FPS, pan=0.4 if k != 3 else -0.4)
            place(fol, slap(0.55, bright=0.9, seed=sd + 31), tt, pan=0.3 if k != 3 else -0.3)
        if k in (0, 2, 3):
            tt = S(s0 + rel["credit"])
            place(fol, snip(0.25, seed=sd + 40), tt - 0.1, pan=0.3)
            place(fol, slap(0.3, bright=1.4, seed=sd + 41), tt, pan=0.3)
        tt = S(s0 + rel["tape"])
        place(fol, tape(0.38, seed=sd + 50), tt - 0.24, pan=R.uniform(-0.4, 0.4))
        place(fol, slap(0.18, bright=1.6, seed=sd + 51), tt)
        if k in (0, 3):  # the blue dot sticker: a pitched pop, a fifth over the chord root
            tt = S(s0 + rel["tape"]) - (6 / FPS if k == 0 else 0)
            place(fol, pop(mtof(root + 43), 0.42), tt, pan=0.1)

    # ---------------- collapse: the four sheets pulled off, the words stuck on, D major
    for i, b in enumerate(TL["collapse"]):
        place(fol, whoosh(0.3, 0.24, lo=250, hi=3800, seed=600 + i), S(b) - 0.02, pan=(-0.5, 0.5, -0.4, 0.4)[i])
    run = [62, 66, 69, 74]
    for i, b in enumerate(TL["labels"]):
        place(fol, slap(0.42, bright=1.1, seed=620 + i), S(b), pan=-0.3 + 0.2 * i)
        place(mus, marimba(mtof(run[i] + 12), 0.4, length=1.4), S(b), pan=-0.3 + 0.2 * i)
    for j, m in enumerate([50, 57, 62, 66, 69]):
        place(mus, marimba(mtof(m), 0.16, length=2.2), S(TL["labels"][0]) + 0.025 * j, pan=-0.3 + 0.15 * j)
    place(mus, bass(mtof(38), 0.9, length=2.4), S(TL["labels"][0]))
    place(mus, kick(0.5), S(TL["labels"][0]))

    # ---------------- end: clear, ink, dots, wordmark, tagline, url
    c0, c1 = TL["clear"]
    for i in range(9):
        place(fol, whoosh(0.28, 0.14, lo=250, hi=3800, seed=700 + i), S(c0) + i * (S(c1) - S(c0)) / 8, pan=R.uniform(-0.6, 0.6))
    f0, f1 = TL["flood"]
    place(fol, ink(S(f1) - S(f0), 0.55), S(f0))
    place(mus, bass(mtof(33), 0.6, length=2.0), S(f0))
    for j, m in enumerate([57, 61, 64, 69]):
        place(mus, marimba(mtof(m + 12), 0.1 + 0.03 * j, length=1.6), S(f0) + j * 0.25, pan=-0.3 + 0.2 * j)
    for i, (bb, m) in enumerate(zip(TL["dots"], [81, 86, 90])):
        for c in bounce_contacts():
            place(fol, pop(mtof(m), 0.6 * c["s"]), S(bb) + c["t"], pan=-0.3 + 0.3 * i)
    place(fol, whoosh(0.25, 0.1, lo=800, hi=6000, seed=801), S(TL["word"]) - 0.12)
    for i, bb in enumerate(TL["tag"]):
        place(fol, slide(7 / FPS, 0.16, seed=820 + i), S(bb) - 7 / FPS)
        place(fol, slap(0.5, bright=1.1, seed=830 + i), S(bb), pan=-0.2 + 0.2 * i)
    # resolve: Dmaj9 on the first tagline word, low D, ring out
    t0 = S(TL["tag"][0])
    for j, m in enumerate([50, 57, 61, 64, 66, 69]):
        place(mus, marimba(mtof(m + 12), 0.22, length=3.0), t0 + 0.035 * j, pan=-0.35 + 0.14 * j)
    place(mus, bass(mtof(38), 1.0, length=3.2), t0)
    place(mus, palm(0.45), t0)
    for off, m in ((1.0, 81), (1.5, 78), (2.5, 74)):
        place(mus, marimba(mtof(m), 0.2, length=2.2), t0 + off * BEAT / FPS * 1.0, pan=0.25)
    place(fol, slap(0.25, bright=1.5, seed=840), S(TL["url"]))
    place(fol, chime(mtof(81), 0.22), S(TL["url"]))

    mix = mus * 0.8 + fol
    for d, g in ((0.021, 0.16), (0.039, 0.1)):  # a small wooden room
        k = int(d * SR)
        mix[:, k:] += g * mix[::-1, :-k]
    mix = mix[:, : int(DUR * SR)]
    tail = int(0.5 * SR)
    mix[:, -tail:] *= np.linspace(1, 0, tail) ** 1.5
    x, lufs, tp = master(mix, -14.0)
    write_wav(path, x)
    print(f"{path}: {DUR:.2f} s, {lufs:.1f} LUFS, true peak {tp:.1f} dBTP")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "score.wav"))
