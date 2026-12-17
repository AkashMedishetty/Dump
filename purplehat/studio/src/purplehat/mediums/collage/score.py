#!/usr/bin/env python3
"""
Score + foley for the PhE collage film, synthesised in numpy (no samples). Every hit comes from timeline.json, so
each scrap that lands, each tape, label, snip and dot is a sound on the picture's own frame.

The idea: the rhythm section is made of the collage's own materials. Kick = a palm pressing card onto the table,
snare = a sheet slapped down, hats = scissor snips. Over it, a vibraphone and a plucked upright bass in F major
(an editorial, magazine-jazz colour, unlike the kalimba of the paper-cut film). The groove drops out when the
blade starts, the clear-away is pure whooshes, the ink flood is a swell of tiny pops, and the dots and the tagline
land on the returning F major chord. 120 bpm, mixed to -14 LUFS, true peak under -1 dBTP.

Usage: python3 score.py out.wav
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "scripts"))
from phe_score import SR, band_noise, bounce_contacts, chime, env_ad, master, place, pop, t_axis, thump, whoosh, write_wav  # noqa: E402

TL = json.load(open(os.path.join(HERE, "timeline.json")))
FPS, BEAT, OFF = TL["fps"], TL["beat"], TL["offset"]
DUR = TL["frames"] / FPS
SPB = BEAT / FPS
R = np.random.default_rng(1927)

# element order as in layout.ts (both layouts use the same order): needed for the clear-away times
ELS = ["opai-scan", "opai-desk", "tape-1", "tape-2", "opai", "mbse-stage", "mbse-crew", "mbse-laminates", "tape-3", "mbse", "mbse-sub",
       "anmpicon-letters", "anmpicon", "tape-4", "anmpicon-sub", "asicon"]


def B(n):
    """beat n -> frame"""
    return OFF + n * BEAT


def S(n):
    """beat n -> seconds"""
    return B(n) / FPS


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------------ instruments

def vibes(f, v=1.0, length=2.2):
    """vibraphone: tuned bar partials 1 : 4 : 10, motor tremolo, soft mallet"""
    n = int(length * SR)
    t = t_axis(n)
    trem = 1 - 0.22 * (0.5 - 0.5 * np.cos(2 * np.pi * 5.4 * t))
    y = (np.sin(2 * np.pi * f * t) * np.exp(-t / 1.5) * trem
         + 0.22 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t / 0.35)
         + 0.05 * np.sin(2 * np.pi * f * 9.9 * t) * np.exp(-t / 0.09))
    mallet = band_noise(n, 1500, 5000, seed=21) * env_ad(n, 0.0005, 0.004) * 0.12
    y = (y + mallet) * np.clip(t / 0.002, 0, 1)
    fade = np.clip((length - t) / 0.08, 0, 1)
    return v * y * fade


def bass(f, v=1.0, length=0.9):
    """plucked upright: bright attack that darkens, finger thump"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.zeros(n)
    for h in range(1, 8):
        y += (1 / h ** 1.4) * np.sin(2 * np.pi * f * h * t + h) * np.exp(-t * (2.2 + 2.4 * h))
    y += 0.4 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.5)
    y *= np.clip(t / 0.004, 0, 1) * np.clip((length - t) / 0.06, 0, 1)
    y += band_noise(n, 80, 600, seed=31) * env_ad(n, 0.001, 0.012) * 0.25
    return v * y


def palm(v=1.0):
    """kick: a palm pressing card flat"""
    s = thump(1.0, f0=110, f1=52, decay=0.11)
    n = len(s)
    s = s + band_noise(n, 120, 900, seed=41) * env_ad(n, 0.001, 0.02) * 0.35
    return v * s


def slap(v=1.0, bright=1.0, seed=None):
    """a sheet slapped down: papery crack + soft body"""
    n = int(0.35 * SR)
    crack = band_noise(n, 700 * bright, 6500 * bright, tilt=-1, seed=seed) * env_ad(n, 0.0008, 0.035)
    rustle = band_noise(n, 2000, 9000, seed=None if seed is None else seed + 1) * env_ad(n, 0.004, 0.09) * 0.25
    body = thump(0.6, f0=180, f1=90, decay=0.05)
    m = min(n, len(body))
    out = crack + rustle
    out[:m] += body[:m]
    return v * out


def snip(v=1.0, seed=None):
    """scissors: two blade clicks and a short metallic ring"""
    n = int(0.12 * SR)
    t = t_axis(n)
    a = band_noise(n, 3000, 11000, seed=seed) * env_ad(n, 0.0002, 0.003)
    k = int(0.018 * SR)
    b = np.zeros(n)
    b[k:] = a[: n - k] * 0.7
    ring = np.sin(2 * np.pi * 4700 * t) * env_ad(n, 0.0005, 0.02) * 0.18 + np.sin(2 * np.pi * 7100 * t) * env_ad(n, 0.0005, 0.012) * 0.1
    return v * (a + b + ring)


def tape(v=1.0, dur=0.22, seed=None):
    """tape pulled off the roll: crackle bursts under a rising tear"""
    n = int((dur + 0.06) * SR)
    t = t_axis(n)
    r = np.random.default_rng(seed)
    crack = np.zeros(n)
    for _ in range(int(dur * 260)):
        i = int(r.uniform(0, dur) * SR)
        crack[i] += r.uniform(0.3, 1.0)
    crack = np.convolve(crack, np.exp(-np.arange(int(0.0015 * SR)) / (0.0004 * SR)), mode="same")
    tear = band_noise(n, 1500, 9000, seed=seed) * np.clip(t / dur, 0, 1) ** 1.5 * (t < dur)
    y = crack * band_noise(n, 800, 7000, seed=None if seed is None else seed + 3) * 0.9 + tear * 0.35
    y *= np.clip((dur + 0.06 - t) / 0.06, 0, 1)
    return v * y


def slide(dur, v=1.0, seed=None):
    """a scrap slid across paper: soft, low, rising into the landing"""
    n = int(dur * SR)
    t = t_axis(n)
    e = (t / dur) ** 1.6
    return v * band_noise(n, 250, 2400, tilt=-3, seed=seed) * e


def marker(dur, v=1.0, seed=None):
    """felt marker on coated paper: a squeaky scribble with stroke pressure"""
    n = int(dur * SR)
    t = t_axis(n)
    press = 0.55 + 0.45 * np.sin(np.pi * t / dur) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * t))
    y = band_noise(n, 1800, 4200, seed=seed) * press
    sq = np.sin(2 * np.pi * (2400 + 300 * np.sin(2 * np.pi * 3 * t)) * t) * 0.08 * press
    return v * (y + sq) * np.clip(t / 0.02, 0, 1) * np.clip((dur - t) / 0.03, 0, 1)


def ink(dur, v=1.0):
    """the flood: tiny wet pops thickening into a hush, under a low swell"""
    n = int((dur + 0.4) * SR)
    t = t_axis(n)
    y = np.zeros(n)
    r = np.random.default_rng(5)
    k = 0
    while True:
        u = r.uniform(0, 1) ** 0.6  # denser towards the end
        if k > 260:
            break
        k += 1
        i = int(u * dur * SR)
        f = r.uniform(1800, 4200)
        m = int(0.012 * SR)
        if i + m >= n:
            continue
        tt = t_axis(m)
        y[i:i + m] += np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / 0.012)) * np.exp(-tt / 0.003) * r.uniform(0.2, 0.6)
    hush = band_noise(n, 300, 1800, tilt=-3, seed=6) * np.clip(t / dur, 0, 1) ** 2 * np.exp(-np.maximum(t - dur, 0) / 0.08) * 0.16
    return v * (y * 0.5 + hush)


# ------------------------------------------------------------------ harmony (F major)

F = 53  # F3
CH = [  # (beat, bass midi, chord tones for vibes)
    (0, 41, [65, 69, 72, 76]),       # Fmaj7
    (4, 38, [62, 65, 69, 72]),       # Dm7
    (8, 46, [62, 65, 69, 70]),       # Bbmaj7 (D F A Bb)
    (12, 43, [62, 65, 67, 70]),      # Gm7
    (14, 48, [65, 67, 70, 72]),      # Csus (F G Bb C)
    (16, 46, [65, 69, 70, 74]),      # Bbmaj7/F colour
    (20, 48, [64, 67, 70, 72]),      # C7
    (23.5, 41, [65, 69, 72, 76, 79]),  # Fmaj9 (resolve on "We compose")
]


def chord_at(b):
    cur = CH[0]
    for c in CH:
        if b >= c[0]:
            cur = c
    return cur


def main(path):
    n = int((DUR + 0.5) * SR)
    buf = np.zeros((2, n))
    mus = np.zeros((2, n))

    # ---------------- groove (beats 0..12): paper kit + bass + vibes
    for b in np.arange(0, 12, 0.5):
        t = S(b)
        bar_beat = b % 4
        if bar_beat in (0, 2):
            place(mus, palm(0.55), t)
        if bar_beat in (1, 3) and b >= 2:
            place(mus, slap(0.22, bright=0.8, seed=int(b * 10)), t, pan=0.1)
        if b % 1 == 0.5 and b >= 4:
            place(mus, snip(0.12, seed=int(b * 10) + 1), t, pan=0.35 if int(b) % 2 else -0.35)
    # bass line: root on 1, fifth-ish on the and of 2, approach on 4
    for bar in range(0, 3):
        b0 = bar * 4
        _, root, _ = chord_at(b0)
        nxt = chord_at(b0 + 4)[1]
        for off, m, v in ((0, root, 0.9), (1.5, root + 7, 0.6), (2, root + 12, 0.45), (3.5, nxt - 1 if nxt > root else nxt + 2, 0.5)):
            place(mus, bass(mtof(m), v), S(b0 + off))
    # vibes motif: a rising answer each bar (8ths), voiced from the chord
    motif = [(0.5, 0), (1, 1), (1.5, 2), (2.5, 3), (3, 2)]
    for bar in range(0, 3):
        b0 = bar * 4
        tones = chord_at(b0)[2]
        for off, i in motif:
            place(mus, vibes(mtof(tones[i % len(tones)] + 12), 0.32), S(b0 + off), pan=-0.25 + 0.12 * i)
    # bar 4 (beats 12..16): the full collage is held; vibes chord only, bass pedal, then the blade
    for b0 in (12, 14):
        tones = chord_at(b0)[2]
        for i, m in enumerate(tones):
            place(mus, vibes(mtof(m + 12), 0.2, length=2.4), S(b0) + i * 0.035, pan=-0.3 + 0.2 * i)
        place(mus, bass(mtof(chord_at(b0)[1]), 0.8, length=1.6), S(b0))
    # bars 5-6: clear + flood: a rising vibes roll over Bb, then C7 under the dots
    roll = [65, 69, 70, 74, 77, 81, 82, 86]
    for i, m in enumerate(roll):
        place(mus, vibes(mtof(m), 0.16 + 0.02 * i, length=1.6), S(18 + i * 0.1875), pan=-0.4 + 0.1 * i)
    place(mus, bass(mtof(46), 0.7, length=1.8), S(16))
    place(mus, bass(mtof(48), 0.8, length=1.8), S(20))
    for i, m in enumerate(chord_at(20)[2]):
        place(mus, vibes(mtof(m + 12), 0.15, length=2.4), S(20) + i * 0.03, pan=-0.3 + 0.2 * i)
    # resolve: Fmaj9 on the first tagline word, low F, a last motif answer, ring out
    for i, m in enumerate(chord_at(23.5)[2]):
        place(mus, vibes(mtof(m + 12), 0.26, length=3.6), S(23.5) + i * 0.04, pan=-0.35 + 0.17 * i)
    place(mus, bass(mtof(41), 1.0, length=3.0), S(23.5))
    place(mus, palm(0.5), S(23.5))
    for off, m in ((1.5, 81), (2, 84), (3, 88)):
        place(mus, vibes(mtof(m), 0.18, length=2.6), S(23.5 + off), pan=0.2)

    # ---------------- foley
    els = {}
    import re
    lay = open(os.path.join(HERE, "layout.ts")).read()
    for m in re.finditer(r'kind: "(photo|strip|tape)", id: "([a-z0-9-]+)".*?beat: ([0-9.]+)', lay[lay.index("SPEC_9x16"):lay.index("SPEC_16x9")]):
        els[m.group(2)] = (m.group(1), float(m.group(3)))
    for k, (kind, beat) in els.items():
        t = S(beat)
        sd = sum((i + 1) * ord(ch) for i, ch in enumerate(k)) % 10000
        if kind == "photo":
            place(buf, slide(8 / FPS, 0.30, seed=sd), t - 8 / FPS, pan=R.uniform(-0.3, 0.3))
            place(buf, slap(0.75, bright=0.9, seed=sd), t, pan=R.uniform(-0.2, 0.2))
            place(buf, palm(0.35), t)
        elif kind == "strip":
            place(buf, slide(7 / FPS, 0.16, seed=sd), t - 7 / FPS, pan=R.uniform(-0.3, 0.3))
            place(buf, snip(0.25, seed=sd), t - 0.12, pan=0.2)
            place(buf, slap(0.4, bright=1.3, seed=sd), t)
        else:
            place(buf, tape(0.42, seed=sd), t - 0.24, pan=R.uniform(-0.4, 0.4))
            place(buf, slap(0.18, bright=1.6, seed=sd), t)
    m0, m1 = TL["marker"]
    place(buf, marker(S(m1) - S(m0), 0.22, seed=77), S(m0), pan=0.15)
    # the blade: snips on 8ths across the cut, quieter 16ths between
    c0, c1 = TL["cut"]
    b = c0
    i = 0
    while b <= c1 + 1e-6:
        place(buf, snip(0.55 if i % 2 == 0 else 0.3, seed=500 + i), S(b), pan=-0.3 + 0.6 * ((b - c0) / (c1 - c0)))
        b += 0.25
        i += 1
    place(buf, whoosh(0.3, 0.25, lo=600, hi=5000, seed=9), S(c0) - 0.05)  # the scrap lifts
    # clear-away: every scrap whooshes off, top-most first (same schedule as scene.ts leave())
    k0, k1 = TL["clear"]
    nn = len(ELS)
    for idx, e in enumerate(ELS):
        f0 = B(k0) + round(((nn - 1 - idx) / (nn - 1)) * (B(k1) - B(k0) - 8))
        place(buf, whoosh(0.28, 0.22 if els.get(e, ("tape",))[0] != "tape" else 0.1, lo=250, hi=3800, seed=600 + idx), f0 / FPS, pan=R.uniform(-0.6, 0.6))
    # the mark settles and floods
    place(buf, slap(0.45, bright=0.8, seed=700), S(TL["settle"]))
    f0, f1 = TL["flood"]
    place(buf, ink(S(f1) - S(f0), 0.55), S(f0))
    # dots: pitched pops with the brand's rebounds (A, C, F above the chord)
    for i, (bb, m) in enumerate(zip(TL["dots"], [81, 84, 89])):
        for c in bounce_contacts():
            place(buf, pop(mtof(m), 0.6 * c["s"]), S(bb) + c["t"], pan=-0.3 + 0.3 * i)
    # wordmark rise, tagline words laid down, url
    place(buf, whoosh(0.25, 0.12, lo=800, hi=6000, seed=801), S(TL["word"]) - 0.12)
    for i, bb in enumerate(TL["tag"]):
        place(buf, slide(7 / FPS, 0.16, seed=820 + i), S(bb) - 7 / FPS)
        place(buf, slap(0.5, bright=1.1, seed=830 + i), S(bb), pan=-0.2 + 0.2 * i)
    place(buf, slap(0.25, bright=1.5, seed=840), S(TL["url"]))
    place(buf, chime(mtof(77), 0.22), S(TL["url"]))

    mix = mus * 0.85 + buf
    # gentle room: two short reflections
    for d, g in ((0.023, 0.18), (0.041, 0.12)):
        k = int(d * SR)
        mix[:, k:] += g * mix[::-1, :-k]
    tail = int(0.4 * SR)
    mix[:, -tail:] *= np.linspace(1, 0, tail)
    mix = mix[:, : int(DUR * SR)]
    x, lufs, tp = master(mix, -14.0)
    write_wav(path, x)
    print(f"{path}: {DUR:.2f} s, {lufs:.1f} LUFS, true peak {tp:.1f} dBTP")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "collage.wav"))
