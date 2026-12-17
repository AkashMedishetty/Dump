#!/usr/bin/env python3
"""
Score + foley for PheWeek-03 ("Sankranti: everyone looks up"), synthesised in numpy (no samples).
Every hit is placed on the picture's own frame from timeline.json.

Instrumentation, for a rooftop afternoon in Hyderabad: a tanpura drone (D and A, with the jivari's moving
overtone), a hammered santoor-like dulcimer for the kites, a light dholak groove, and a bansuri-like flute that
glides down with the cut kite. Foley: wind, three kite lines whipping taut (plucked strings), paper flutter, card taps
for the words, the manja sawing three times and snapping, brushed strips for the mark, paper discs for the dots,
a small bell when the kite lands, and a few rooftop claps. The paper-cut medium's foley and reverb are reused.
100 bpm, D major, mastered to -14 LUFS with true peak under -1 dBTP.

Usage: python3 score.py out.wav
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "scripts"))
from phe_score import SR, band_noise, env_ad, master, place, t_axis, write_wav  # noqa: E402  (kit helpers)

# the paper-cut medium's instruments and paper foley (imported, not copied)
_spec = importlib.util.spec_from_file_location("papercut_score", os.path.join(HERE, "..", "..", "mediums", "paper-cut", "score.py"))
PC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PC)

TL = json.load(open(os.path.join(HERE, "timeline.json")))
FPS = TL["fps"]
SPB = TL["beat"] / FPS
DUR = TL["frames"] / FPS
R = np.random.default_rng(1501)


def sec(f):
    return max(0.0, f / FPS)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


D4 = 62

# ------------------------------------------------------------------ instruments


def tanpura(f, v=1.0, length=3.4, seed=0):
    """one tanpura pluck: a bright harmonic stack whose emphasis sweeps up the series (the jivari buzz)"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.zeros(n)
    centre = 3 + 11 * (1 - np.exp(-t / 1.2))  # the moving overtone
    for h in range(1, 24):
        a = (1 / h ** 0.7) * (0.35 + np.exp(-0.5 * ((h - centre) / 2.2) ** 2))
        y += a * np.sin(2 * np.pi * f * h * (1 + 0.0002 * h) * t + R.uniform(0, 6.28))
    y *= np.clip(t / 0.01, 0, 1) * np.exp(-t / 1.6)
    return v * y / 8


def santoor(f, v=1.0, length=1.6, seed=0):
    """hammered dulcimer: three slightly detuned strings, bright hammer, a fast-then-slow decay"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.zeros(n)
    for d in (-0.0035, 0.0, 0.003):
        for h, a, tau in ((1, 1.0, 0.7), (2, 0.45, 0.35), (3, 0.22, 0.18), (4.02, 0.12, 0.09), (5.05, 0.06, 0.05)):
            y += a * np.sin(2 * np.pi * f * h * (1 + d) * t) * np.exp(-t / tau)
    y *= np.clip(t / 0.0015, 0, 1)
    knock = band_noise(n, 1500, 6000, seed=seed) * env_ad(n, 0.0004, 0.004) * 0.5
    return v * (y / 3 + knock)


def dha(v=1.0, seed=0):
    """dholak bass head: a pitch-dropping thump with skin"""
    n = int(0.45 * SR)
    t = t_axis(n)
    fi = 72 + 60 * np.exp(-t / 0.03)
    y = np.sin(2 * np.pi * np.cumsum(fi) / SR) * env_ad(n, 0.002, 0.16)
    skin = band_noise(n, 200, 900, seed=seed) * env_ad(n, 0.001, 0.02) * 0.3
    return v * (y + skin)


def ta(v=1.0, seed=0):
    """dholak treble head: a ringing slap"""
    n = int(0.25 * SR)
    t = t_axis(n)
    ring = np.sin(2 * np.pi * 410 * t) * env_ad(n, 0.0008, 0.05) + 0.4 * np.sin(2 * np.pi * 1020 * t) * env_ad(n, 0.0005, 0.02)
    slap = band_noise(n, 1200, 5000, seed=seed) * env_ad(n, 0.0004, 0.012)
    return v * (ring * 0.6 + slap * 0.7)


def flute(points, v=1.0, seed=0):
    """bansuri-like: a breathy fundamental with soft partials; pitch follows (time, midi) points with glides"""
    t_end = points[-1][0] + 0.6
    n = int(t_end * SR)
    t = t_axis(n)
    tp = np.array([p[0] for p in points])
    mp = np.array([p[1] for p in points], dtype=float)
    m = np.interp(t, tp, mp)
    vib = 0.18 * np.clip((t - 0.4) / 1.0, 0, 1) * np.sin(2 * np.pi * 5.3 * t)
    f = mtof(m + vib)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.07 * np.sin(3 * ph)
    breath = band_noise(n, 900, 3500, seed=seed) * 0.12
    env = np.clip(t / 0.25, 0, 1) * np.clip((t_end - t) / 0.6, 0, 1) * (0.85 + 0.15 * np.sin(2 * np.pi * t / 2.4))
    return v * (y + breath) * env


def pluck_string(f, v=1.0, length=0.9, bend=0.0, seed=0):
    """Karplus-Strong: a kite line snapping taut (a short bend up as it tightens)"""
    n = int(length * SR)
    p = int(SR / f)
    rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    t = t_axis(n)
    if bend:
        # resample for a quick pitch rise
        warp = np.cumsum(1 + bend * np.exp(-t / 0.05))
        warp = warp / warp[-1] * (n - 1)
        out = np.interp(np.arange(n), warp, out)
    return v * out * env_ad(n, 0.001, length / 3)


def rasp(v=1.0, seed=0):
    """manja sawing on manja: a gritty rub with a sung string resonance"""
    n = int(0.32 * SR)
    t = t_axis(n)
    saw = (t * 38) % 1.0
    grit = band_noise(n, 1500, 7000, seed=seed) * (0.4 + 0.6 * saw)
    sing = np.sin(2 * np.pi * (720 + 120 * t / 0.32) * t) * 0.35
    e = np.clip(t / 0.03, 0, 1) * np.exp(-np.maximum(t - 0.08, 0) / 0.07)
    return v * (grit + sing) * e


def snap(v=1.0):
    """the line parts: a crack, a high twang that drops, a body thump"""
    n = int(0.9 * SR)
    t = t_axis(n)
    crack = band_noise(n, 2500, 11000, seed=31) * env_ad(n, 0.0002, 0.006)
    fi = 1800 * np.exp(-t / 0.08) + 300
    tw = np.sin(2 * np.pi * np.cumsum(fi) / SR) * env_ad(n, 0.0005, 0.12) * 0.5
    thump = np.sin(2 * np.pi * 60 * t) * env_ad(n, 0.001, 0.08) * 0.5
    return v * (crack * 1.2 + tw + thump)


def bell(f, v=1.0):
    n = int(3.5 * SR)
    t = t_axis(n)
    y = np.zeros(n)
    for r, a, tau in ((1, 1.0, 1.6), (2.0, 0.5, 1.0), (2.76, 0.35, 0.7), (5.4, 0.18, 0.3), (8.93, 0.08, 0.15)):
        y += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / tau)
    return v * y * np.clip(t / 0.001, 0, 1) / 2


def clap(v=1.0, seed=0):
    n = int(0.18 * SR)
    t = t_axis(n)
    e = np.zeros(n)
    for k in range(3):  # a clap is a few fast bursts
        e += np.exp(-np.maximum(t - k * 0.009, 0) / 0.006) * (t >= k * 0.009)
    e += 0.4 * np.exp(-t / 0.04)
    return v * band_noise(n, 900, 4500, seed=seed) * e


def flutter(dur, v=1.0, seed=0):
    """paper kite skin buzzing in the wind"""
    n = int(dur * SR)
    t = t_axis(n)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * (19 + 4 * np.sin(2 * np.pi * t * 0.7)) * t)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return v * band_noise(n, 1500, 6500, seed=seed) * am * e


def wind(n, seed=0):
    t = t_axis(n)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * t / 5.3) * np.sin(2 * np.pi * t / 2.1 + 1)
    return np.vstack([band_noise(n, 180, 1400, tilt=-3, seed=seed) * lfo, band_noise(n, 180, 1400, tilt=-3, seed=seed + 1) * lfo])


# ------------------------------------------------------------------ the arrangement

CHORDS = {"D": [D4 - 12, D4, D4 + 4, D4 + 7], "G": [D4 - 7, D4 - 3, D4 + 2, D4 + 5], "Em7": [D4 - 10, D4 + 2, D4 + 5, D4 + 9],
          "A": [D4 - 5, D4 - 1, D4 + 2, D4 + 7], "Asus": [D4 - 5, D4, D4 + 2, D4 + 7]}
ARP = {"D": [62, 66, 69, 74], "G": [67, 71, 74, 79], "Em7": [64, 67, 71, 74], "A": [64, 69, 73, 76]}


def chord_at(f):
    name = TL["chords"][0][1]
    for f0, c in TL["chords"]:
        if f >= f0:
            name = c
    return name


def build():
    n = int((DUR + 0.5) * SR)
    mus = np.zeros((2, n))
    fol = np.zeros((2, n))
    snapF, ins0, ins1, E = TL["pench"]["snap"], TL["insert"][0], TL["insert"][1], TL["dots"]["E"]

    # wind under everything; it drops for the close-up and comes back after the cut
    w = wind(n, 5) * 0.05
    t = t_axis(n)
    gate = np.where((t >= sec(ins0)) & (t < sec(snapF)), 0.45, 1.0)
    fol += w * gate

    # tanpura: Pa Sa Sa Sa (A2 D3 D3 D2) on the beat, through the sky; quiet in the close-up; back for the end
    k = 0
    tt = 0.0
    while tt < DUR - 0.3:
        f = tt * FPS
        g = 0.5 if ins0 <= f < snapF else (0.25 if snapF <= f < snapF + 12 else 1.0)
        m = [45, 50, 50, 38][k % 4]
        place(mus, tanpura(mtof(m), 0.20 * g, seed=k), tt, pan=-0.25 if k % 2 else 0.2)
        k += 1
        tt += SPB

    # the three lines whip taut: a swoosh and a plucked line, rising
    for i, (wf, m) in enumerate(zip(TL["whip"], (57, 62, 66))):
        place(fol, PC.swoosh(0.32, 0.35, seed=40 + i)[:, ::-1].copy(), sec(wf), gain=1.0)
        place(fol, pluck_string(mtof(m), 0.55, length=1.0, bend=0.03, seed=50 + i), sec(wf + 6), pan=-0.4 + 0.4 * i)

    # heads pop up: little wooden ticks, a rising pentatonic
    lo, hi = TL["lookUp"]
    for j, m in enumerate((74, 76, 78, 81, 83, 86)):
        f = lo + j * (hi - lo) / 5
        place(fol, PC.disc(mtof(m), 0.10), sec(f), pan=-0.6 + 0.24 * j)

    # the tilt up: air, and paper flutter as the camera rises into the kites
    place(fol, PC.air_rise((TL["tiltUp"][1] - TL["tiltUp"][0]) / FPS * 0.8, 0.12), sec(TL["tiltUp"][0]))
    place(fol, flutter(2.4, 0.06, seed=3), sec(40), pan=0.3)
    place(fol, flutter(2.0, 0.05, seed=4), sec(110), pan=-0.3)

    # santoor arpeggio in eighths through the sky, following the chords
    pattern = [0, 1, 2, 3, 2, 1, 2, 1]
    f = 30
    j = 0
    while f < ins0:
        c = chord_at(f)
        m = ARP.get(c, ARP["D"])[pattern[j % 8]]
        acc = 1.0 if j % 4 == 0 else 0.7
        place(mus, santoor(mtof(m), 0.20 * acc, seed=j), sec(f), pan=0.35 * np.sin(j * 0.9))
        j += 1
        f += TL["beat"] / 2

    # dholak groove from the first word to the cut: dha . ta na | dha ta . na
    patt = ["dha", None, "ta", "na", "dha", "ta", None, "na"]
    f = TL["words1"][0]
    j = 0
    while f < ins0:
        h = patt[j % 8]
        if h == "dha":
            place(mus, dha(0.42, seed=j), sec(f), pan=-0.1)
        elif h:
            place(mus, ta(0.16 if h == "ta" else 0.10, seed=j), sec(f), pan=0.15)
        j += 1
        f += TL["beat"] / 2

    # pads for the harmony (soft), through the sky and the drift
    for (f0, c), nxt in zip(TL["chords"], TL["chords"][1:] + [[TL["frames"], ""]]):
        if f0 >= ins0 and f0 < snapF:
            continue
        end = min(nxt[0], ins0) if f0 < ins0 else nxt[0]
        dur = (end - f0) / FPS
        if dur <= 0.1:
            continue
        notes = CHORDS["Asus"] if c == "A" else CHORDS[c]
        place(mus, PC.pad_chord(notes, dur, 0.30 if f0 < ins0 else 0.38), sec(f0))

    # the words: card taps (stamped down)
    for f in TL["words1"] + TL["words2"]:
        place(fol, PC.card(0.42, f0=180, seed=int(f)), sec(f), pan=-0.2)
    # the loop: a paper whoosh across
    place(fol, PC.swoosh((TL["loop"][1] - TL["loop"][0]) / FPS * 0.7, 0.22, seed=12), sec(TL["loop"][0] + 4))
    # words picked off: slides
    for i in range(5):
        place(fol, PC.slide(0.14, 0.18, seed=200 + i), sec(TL["textOff"][0] + i * 2), pan=-0.5)
    # the rival swoops across
    place(fol, PC.swoosh((TL["pench"]["swoop"][1] - TL["pench"]["swoop"][0]) / FPS, 0.35, seed=14), sec(TL["pench"]["swoop"][0]))

    # the close-up: three saws (each a rasp with a dha under it, rising), then the snap
    for i, s in enumerate(TL["pench"]["saw"]):
        place(fol, rasp(0.55 + 0.12 * i, seed=300 + i), sec(s - 2), pan=0.1 * (i - 1))
        place(mus, dha(0.55, seed=400 + i), sec(s))
        place(mus, santoor(mtof(57 + i * 2), 0.16, seed=500 + i), sec(s))
    place(fol, snap(0.9), sec(snapF))

    # the drift: a flute glides down with the kite, over A then G, and lands on the D chord
    pts = [(0.0, 81), (0.55, 81), (0.75, 79), (1.25, 79), (1.45, 78), (1.95, 78), (2.1, 76), (2.35, 78), (2.5, 76),
           (2.95, 76), (3.1, 74), (3.5, 74), (3.65, 71), (3.95, 71), (4.0, 69)]
    place(mus, flute(pts, 0.16, seed=7), sec(snapF + 9), pan=0.1)
    place(fol, flutter(3.4, 0.05, seed=9), sec(snapF + 6), pan=0.4)
    place(fol, PC.air_rise((TL["tiltDown"][1] - TL["tiltDown"][0]) / FPS * 0.6, 0.06)[:, ::-1].copy(), sec(TL["tiltDown"][0]))

    # the mark: brushed strips, paper discs on the beats (A, D), the kite lands as the E's dot with a small bell
    for i, (sid, (a, b)) in enumerate(TL["strokes"].items()):
        place(fol, PC.brush((b - a) / FPS, 0.16, seed=600 + i), sec(a), pan=-0.3 + 0.15 * i)
    place(fol, PC.disc(mtof(69), 0.45), sec(TL["dots"]["P"]), pan=-0.4)
    place(fol, PC.disc(mtof(74), 0.45), sec(TL["dots"]["h"]), pan=0.0)
    place(fol, PC.disc(mtof(78), 0.40), sec(E), pan=0.35)
    place(mus, bell(mtof(86), 0.20), sec(E), pan=0.3)
    for i, m in enumerate((62, 66, 69, 74, 78)):
        place(mus, santoor(mtof(m), 0.17, length=2.2, seed=700 + i), sec(E) + i * SPB / 4, pan=-0.3 + 0.15 * i)
    place(mus, dha(0.5, seed=777), sec(E))

    # the rooftops cheer: a handful of claps, near and far
    for i in range(16):
        tc = sec(E + 3) + R.uniform(0, 1.2) + (i % 4) * 0.09
        place(fol, clap(R.uniform(0.04, 0.10), seed=800 + i), tc, pan=R.uniform(-0.8, 0.8))

    # the end card: words set down, the URL ticks on, a last santoor echo while the card holds
    place(fol, PC.card(0.25, f0=260, seed=900), sec(TL["greet"]), pan=-0.2)
    for i, f in enumerate(TL["tag"]):
        place(fol, PC.card(0.38, f0=170 + 20 * i, seed=910 + i), sec(f), pan=-0.25)
    place(fol, PC.card(0.18, f0=300, seed=920), sec(TL["url"]))
    for i, m in enumerate((86, 81, 78, 74)):
        place(mus, santoor(mtof(m), 0.09 - 0.012 * i, length=2.0, seed=950 + i), sec(TL["url"]) + 0.5 + i * SPB / 2, pan=0.4 - 0.25 * i)
    return mus, fol


def main(path):
    mus, fol = build()
    mix = PC.reverb(mus, 1.8, 0.3) + PC.reverb(fol, 0.5, 0.12) * 0.9
    n = int(DUR * SR)
    mix = mix[:, :n]
    F = np.fft.rfft(mix, axis=1)
    fr = np.fft.rfftfreq(n, 1 / SR)
    F *= 1 / np.sqrt(1 + (35 / np.maximum(fr, 1e-3)) ** 8)
    mix = np.fft.irfft(F, n, axis=1)
    fade = np.ones(n)
    k = int(0.8 * SR)
    fade[-k:] = np.linspace(1, 0, k) ** 2
    mix *= fade
    x, lufs, tp = master(mix, -14.0)
    write_wav(path, x)
    print(f"{path}: {DUR:.2f} s, {lufs:.1f} LUFS, true peak {tp:.1f} dBTP")


if __name__ == "__main__":
    main(sys.argv[1])
