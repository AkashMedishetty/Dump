#!/usr/bin/env python3
"""
Score + brush foley for the PhE ink-wash film, synthesised in numpy (no samples, no models).

An evening raga for an evening gathering: Yaman, Sa = D, 75 bpm (one beat = 24 frames).
  - tanpura: four strings (Pa, Sa', Sa', Sa) plucked one per beat, each with a moving jawari buzz
    (a formant sweeping up the harmonic series as the note rings), two slightly detuned bodies;
  - bansuri: a breathy flute line with delayed vibrato and meend (glides) between notes;
  - swarmandal: a bright strum of the raga's notes when the lantern is lit;
  - foley from the picture's own brush acts (cues.json from cues.mts): hair-on-paper strokes, wet washes;
  - the PhE dots land as three drops of ink, tuned Pa, Ni, Sa' (the phrase comes home on the last).
Mixed to -14 LUFS, peaks under -1 dBTP (kit helpers in scripts/phe_score.py).

Usage: python3 score.py cues.json out.wav
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "scripts"))
from phe_score import SR, band_noise, env_ad, master, place, t_axis, write_wav  # noqa: E402

CUES = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
FPS = CUES["fps"]
BEAT = CUES["beat"]
TL = CUES["T"]
DUR = CUES["frames"] / FPS
SPB = BEAT / FPS
SA = 62  # D4
YAMAN = {"ni_": -1, "sa": 0, "re": 2, "ga": 4, "ma": 6, "pa": 7, "dha": 9, "ni": 11, "sa'": 12, "re'": 14}
R = np.random.default_rng(1102)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def sec(f):
    return f / FPS


# ------------------------------------------------------------------ instruments

def tanpura(f, length=4.2, v=1.0, seed=0):
    """plucked drone string with a jawari: a formant climbing the harmonic series while the string rings"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.zeros(n)
    centre = 3 + 15 * (1 - np.exp(-t / 1.1))  # the buzz opens up as the string settles on the bridge
    for h in range(1, 34):
        fh = f * h
        if fh > 9000:
            break
        g = (1 / h ** 0.75) * (0.35 + 1.4 * np.exp(-((h - centre) / 3.5) ** 2))
        for det in (-0.6, 0.6):  # two string bodies, a cent apart
            y += 0.5 * g * np.sin(2 * np.pi * fh * (1 + det / 1731) * t + seed * h)
    env = np.clip(t / 0.012, 0, 1) * np.exp(-t / 2.4)
    return v * y * env / 8


def bansuri(notes, n_total):
    """notes: list of (t_start s, dur s, midi). Continuous phase, glides between notes, breath noise, vibrato."""
    y = np.zeros(n_total)
    f = np.zeros(n_total)
    amp = np.zeros(n_total)
    vib = np.zeros(n_total)
    for i, (t0, d, m) in enumerate(notes):
        i0, i1 = int(t0 * SR), min(n_total, int((t0 + d) * SR))
        f[i0:i1] = mtof(m)
        # meend: glide in from the previous note over 90 ms when legato
        if i > 0 and abs(notes[i - 1][0] + notes[i - 1][1] - t0) < 0.02:
            g = min(i1 - i0, int(0.09 * SR))
            f[i0:i0 + g] = np.linspace(mtof(notes[i - 1][2]), mtof(m), g)
        tt = np.arange(i1 - i0) / SR
        a = np.clip(tt / 0.06, 0, 1) * np.clip((d - tt) / 0.12, 0, 1) ** 0.7
        legato_next = i + 1 < len(notes) and abs(t0 + d - notes[i + 1][0]) < 0.02
        if legato_next:
            a = np.clip(tt / 0.06, 0, 1) if i == 0 or not (abs(notes[i - 1][0] + notes[i - 1][1] - t0) < 0.02) else np.ones_like(tt)
        amp[i0:i1] = np.maximum(amp[i0:i1], a * (0.85 + 0.15 * np.sin(np.pi * np.clip(tt / max(d, 1e-3), 0, 1))))
        vib[i0:i1] = np.clip((tt - 0.35) / 0.4, 0, 1) * (1 if d > 0.6 else 0)
    # smooth the amplitude so notes breathe into each other
    k = int(0.02 * SR)
    amp = np.convolve(amp, np.ones(k) / k, mode="same")
    tt = np.arange(n_total) / SR
    fv = f * (1 + 0.006 * vib * np.sin(2 * np.pi * 5.2 * tt))
    ph = 2 * np.pi * np.cumsum(fv) / SR
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph) + 0.03 * np.sin(4 * ph)
    breath = band_noise(n_total, 1200, 5200, seed=31) * 0.16 + band_noise(n_total, 400, 1400, seed=32) * 0.05
    y = (tone + breath) * amp
    return y * 0.32


def pluck_metal(f, v=1.0, length=2.4):
    """swarmandal string: bright, slightly inharmonic, long ring"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.zeros(n)
    for h in range(1, 10):
        fh = f * h * (1 + 0.0009 * h * h)
        y += (1 / h ** 1.1) * np.sin(2 * np.pi * fh * t) * np.exp(-t * (0.9 + 0.55 * h))
    y *= np.clip(t / 0.002, 0, 1)
    return v * y * 0.4


def ink_drop(f, v=1.0):
    """a drop meeting wet paper: a pitched bubble chirp over a soft tap"""
    n = int(0.5 * SR)
    t = t_axis(n)
    fr = f * (1 + 0.9 * (1 - np.exp(-t / 0.03)))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    y = np.sin(ph) * np.exp(-t / 0.09) * np.clip(t / 0.001, 0, 1)
    tap = band_noise(n, 300, 2400, seed=int(f)) * env_ad(n, 0.001, 0.012) * 0.5
    return v * (0.8 * y + tap)


def brush(dur, v=1.0, wet=False, seed=None, band=None):
    """hair on paper: band noise shaped by the stroke's pressure (press in, travel, lift)"""
    n = int((dur + 0.12) * SR)
    t = t_axis(n)
    lo, hi = band or ((250, 1800) if wet else (1300, 5200))
    x = band_noise(n, lo, hi, seed=seed)
    u = np.clip(t / max(dur, 0.04), 0, 1)
    env = np.sin(np.pi * np.clip(u, 0, 1)) ** 0.6 * (1 - 0.4 * u)
    env *= np.clip(t / 0.015, 0, 1) * np.clip((dur + 0.12 - t) / 0.12, 0, 1)
    grain = 1 + 0.5 * band_noise(n, 8, 40, seed=(seed or 0) + 1)  # bristles catching the tooth
    return v * x * env * grain


# ------------------------------------------------------------------ composition

def main():
    n = int(math.ceil(DUR * SR))
    music = np.zeros((2, n))
    fx = np.zeros((2, n))

    # tanpura: Pa Sa' Sa' Sa, one string per beat, fading in under the first wash
    seq = [SA - 12 + 7, SA, SA, SA - 12]
    b = 0
    while b * SPB < DUR - 0.5:
        m = seq[b % 4]
        fade = min(1.0, 0.35 + b * 0.22)
        last = b * SPB > DUR - 3.0
        place(music, tanpura(mtof(m), v=0.5 * fade * (0.55 if last else 1), seed=b), b * SPB, pan=[-0.25, 0.2, 0.25, -0.2][b % 4])
        b += 1

    # bansuri: Yaman, entering with the tors, lifting to Pa as the lantern is lit, home to Sa on the last dot
    def ph(start_beat, items):
        out, tb = [], start_beat
        for sw, beats in items:
            out.append((tb * SPB, beats * SPB, SA + 12 + YAMAN[sw]))
            tb += beats
        return out
    notes = []
    notes += ph(3, [("ni_", 0.5), ("re", 0.5), ("ga", 2.0), ("re", 0.5), ("sa", 1.5)])
    notes += ph(9.5, [("ni_", 0.5), ("re", 0.5), ("ga", 0.5), ("ma", 0.5), ("dha", 1.0), ("pa", 1.0)])
    notes += ph(TL["lantern"] / BEAT, [("pa", 1.5), ("ma", 0.5), ("ga", 1.0), ("re", 0.5), ("ga", 1.5)])
    notes += ph(TL["dots"][2] / BEAT, [("sa", 3.2)])
    fl = bansuri(notes, n)
    place(music, fl, 0, pan=0.08, gain=1.0)

    # swarmandal strum as the lantern takes its blue
    lan = sec(TL["lantern"])
    for i, sw in enumerate(["ni_", "re", "ga", "ma", "pa", "dha", "ni", "sa'", "re'"]):
        place(music, pluck_metal(mtof(SA + 12 + YAMAN[sw]), v=0.35 * (0.6 + 0.4 * i / 8)), lan - 0.36 + i * 0.045, pan=-0.6 + i * 0.15)

    # the three PhE dots: ink drops tuned Pa, Ni, Sa' with a quieter rebound each (the brand's bounce)
    for i, (f, sw) in enumerate(zip(TL["dots"], ["pa", "ni", "sa'"])):
        t0 = sec(f)
        fr = mtof(SA + 24 + YAMAN[sw])
        place(fx, ink_drop(fr, v=0.55), t0, pan=-0.3 + 0.3 * i)
        place(fx, ink_drop(fr * 1.01, v=0.18), t0 + 0.21, pan=-0.3 + 0.3 * i)
        place(music, pluck_metal(mtof(SA + 12 + YAMAN[sw]), v=0.4), t0, pan=-0.3 + 0.3 * i)

    # brush foley from the painting's own acts
    for k, c in enumerate(CUES["cues"]):
        t0, d = sec(c["f"]), max(0.06, sec(c["dur"]))
        pan = max(-0.7, min(0.7, (c["x"] / 1080) * 1.4 - 0.7))
        if c["kind"] == "mark":
            place(fx, brush(d, v=0.2, seed=900 + k, band=(700, 3800)), t0, pan=pan)
        elif c["kind"] == "wash":
            place(fx, brush(min(d, 1.2), v=0.1 * c["v"], wet=True, seed=500 + k), t0, pan=pan)
        elif c["kind"] == "dab":
            if c["layer"] == "blue":
                continue
            place(fx, brush(0.08, v=0.08 * c["v"], seed=700 + k), t0, pan=pan)
        else:
            if c["v"] < 0.3:
                continue
            place(fx, brush(d, v=0.11 * c["v"], seed=300 + k), t0, pan=pan)

    mix = music + 0.85 * fx
    # gentle tail: the last half second breathes out
    tt = np.arange(n) / SR
    mix *= np.clip((DUR - tt) / 0.6, 0, 1) ** 0.5
    mix, lufs, tp = master(mix, -14.0)
    write_wav(OUT, mix)
    print(f"{OUT}: {DUR:.2f}s, {lufs:.1f} LUFS, {tp:.1f} dBTP")


main()
