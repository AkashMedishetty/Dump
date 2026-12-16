#!/usr/bin/env python3
"""
PheMedium_onetake score: one continuous musical line for a film with no cuts.

Everything is synthesised here with numpy (no samples): a marimba-like mallet ostinato that never stops (it only
breathes when the light goes out), a bowed drone that slowly opens, a soft bass, and foley placed on the film's own
events (light switch, falling set, lanyard zip, clip snap, paper folds, plane air, keyboard, mouse, scroll wheel,
pencil hush, dot landings, sign chime). Foley and music share one synthetic room; the music ducks under the foley.
Mastered to -14 LUFS integrated, true peak under -1 dBTP (loudness helpers from scripts/phe_score.py).

Usage
  node --no-warnings scripts/phe-cues.mjs src/purplehat/mediums/onetake/timeline.ts > /tmp/onetake.cues.json
  python3 src/purplehat/mediums/onetake/score.py /tmp/onetake.cues.json public/phe/mediums/onetake.wav
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../scripts"))
from phe_score import SR, band_noise, env_ad, master, place, t_axis, write_wav, mtof  # noqa: E402

RNG = np.random.default_rng(11)
TONIC = 65  # F4
MAJ = [0, 2, 4, 5, 7, 9, 11]


def deg(n, base=TONIC):
    return base + MAJ[n % 7] + 12 * (n // 7)


# ------------------------------------------------------------------ instruments

def mallet(f, v=1.0, length=1.6, bright=1.0):
    """marimba-ish bar: modal partials 1 : 3.93 : 9.2 with fast-decaying highs, felt attack"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / (0.55 * (440 / f) ** 0.3))
    y += 0.32 * bright * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.09)
    y += 0.10 * bright * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t / 0.025)
    y += 0.06 * band_noise(n, 800, 5000, seed=int(f)) * np.exp(-t / 0.004)
    return v * y * np.clip(t / 0.0015, 0, 1)


def bowed(f, dur, v=1.0, opening=0.5, seed=0):
    """sustained bowed tone: band-limited sawtooth (harmonic count opens with `opening`), slow attack, vibrato"""
    n = int(dur * SR)
    t = t_axis(n)
    r = np.random.default_rng(seed)
    vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.1 * t + r.uniform(0, 6)) * np.clip(t / 1.2, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = np.zeros(n)
    H = int(3 + 9 * opening)
    for h in range(1, H + 1):
        y += np.sin(h * ph) / h * math.exp(-0.25 * h * (1 - opening))
    env = np.clip(t / 0.6, 0, 1) ** 1.5 * np.clip((dur - t) / 0.5, 0, 1)
    return v * y * env * 0.4


def bass(f, dur, v=1.0):
    n = int(dur * SR)
    t = t_axis(n)
    y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.2)
    return v * y * np.clip(t / 0.01, 0, 1) * np.exp(-t / (dur * 0.9))


def click(f, v=1.0, decay=0.004, seed=1):
    n = int(decay * 12 * SR)
    t = t_axis(n)
    return v * (0.6 * np.sin(2 * np.pi * f * t) + 0.7 * band_noise(n, f * 0.7, f * 2.6, seed=seed)) * env_ad(n, 0.0003, decay)


def thud(v=1.0, f0=110, f1=55, decay=0.09):
    n = int(decay * 6 * SR)
    t = t_axis(n)
    fi = f1 + (f0 - f1) * np.exp(-t / 0.02)
    return v * np.sin(2 * np.pi * np.cumsum(fi) / SR) * env_ad(n, 0.002, decay)


def noise_env(dur, lo, hi, v, shape="swell", seed=0, tilt=-2):
    n = int((dur + 0.2) * SR)
    t = t_axis(n)
    if shape == "swell":
        pk = dur * 0.65
        e = np.where(t < pk, (t / pk) ** 2, np.exp(-(t - pk) / (0.06 + dur * 0.2)))
    else:  # burst
        e = np.clip(t / 0.005, 0, 1) * np.exp(-t / max(dur * 0.4, 0.01))
    return v * band_noise(n, lo, hi, tilt=tilt, seed=seed) * e


def paper(dur, v, seed):
    """paper fold: crinkle grains over a soft swish"""
    n = int((dur + 0.1) * SR)
    t = t_axis(n)
    r = np.random.default_rng(seed)
    grains = np.zeros(n)
    for _ in range(int(dur * 70)):
        i = int(r.uniform(0, dur) * SR)
        L = int(r.uniform(0.002, 0.012) * SR)
        if i + L < n:
            grains[i:i + L] += r.uniform(0.3, 1) * np.hanning(L)
    swish = band_noise(n, 1500, 9000, tilt=-1, seed=seed) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    crinkle = band_noise(n, 2500, 11000, seed=seed + 1) * grains
    return v * (0.5 * swish + 0.9 * crinkle)


def chime(f, v=1.0):
    n = int(2.6 * SR)
    t = t_axis(n)
    y = np.zeros(n)
    for r_, a, d in ((1.0, 1.0, 1.4), (2.0, 0.3, 0.8), (3.01, 0.12, 0.4), (5.4, 0.05, 0.25)):
        y += a * np.exp(-t / d) * np.sin(2 * np.pi * f * r_ * t)
    return v * y * np.clip(t / 0.002, 0, 1)


def room(x, seconds=1.6, mix=0.18, seed=5):
    """one shared synthetic room: exponentially decaying stereo noise IR, early reflections, FFT convolution"""
    n = int(seconds * SR)
    t = t_axis(n)
    r = np.random.default_rng(seed)
    ir = np.vstack([r.standard_normal(n), r.standard_normal(n)]) * np.exp(-t / (seconds / 6.9 * 1.0))
    # darker tail
    for ch in range(2):
        X = np.fft.rfft(ir[ch])
        f = np.fft.rfftfreq(n, 1 / SR)
        ir[ch] = np.fft.irfft(X / (1 + (f / 4500) ** 2), n)
    ir[:, : int(0.012 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2) / 2)
    out = np.zeros_like(x)
    L = x.shape[1] + n
    for ch in range(2):
        y = np.fft.irfft(np.fft.rfft(x[ch], L) * np.fft.rfft(ir[ch], L), L)[: x.shape[1]]
        out[ch] = y
    return x + mix * out


# ------------------------------------------------------------------ music

def music(spec, n):
    bpm = spec["bpm"]
    spb = 60 / bpm
    dur = spec["duration"]
    buf = np.zeros((2, n))
    cues = spec["cues"]
    ct = {c["kind"]: [] for c in cues}
    for c in cues:
        ct[c["kind"]].append(c["t"])
    t_off = ct["switch"][1]  # the light goes out: the line breathes for one beat
    t_clip = ct["clip"][0]
    t_land = ct["touch"][0]
    t_dots = ct["land"]
    # harmony per beat (scale degrees of chord roots, F major): I . vi . IV . V . I
    plan = [(0, 0), (8, 5), (12, 3), (17, 1), (20, 4), (26, 3), (28, 0)]  # (beat, root degree)

    def root_at(b):
        r = plan[0][1]
        for bb, rr in plan:
            if b >= bb:
                r = rr
        return r

    # the ostinato: 8ths from beat 1 (light on), four-note shape over the chord, accents on the beat
    shape = [0, 4, 2, 7, 4, 2, 0, 4]
    b = 0.5
    k = 0
    while b * spb < dur - 0.5:
        tb = b * spb
        rest = t_off - 0.02 < tb < t_clip - 0.05  # breath while the light is out
        after_dots = tb > t_dots[0] - 0.1
        if not rest and not after_dots:
            r = root_at(b)
            d = r + shape[k % len(shape)]
            density = 0.55 if b < 8 else (0.8 if b < 17 else 0.7)
            accent = 1.0 if abs(b - round(b)) < 1e-6 else 0.66
            # sparser at the start: only the beat until the clip lands
            if tb < t_clip and accent < 1:
                pass
            else:
                place(buf, mallet(mtof(deg(d, TONIC)), 0.3 * density * accent, bright=0.7 + 0.3 * accent), tb, pan=0.3 * math.sin(k * 1.3), gain=1.0)
        b += 0.5
        k += 1
    # arpeggio lift during the flight: 16ths rising, from the launch to the landing
    t_launch = ct["zip"][1]
    b = math.ceil(t_launch / spb * 4) / 4
    k = 0
    while b * spb < t_land - 0.05:
        r = root_at(b)
        d = r + [0, 2, 4, 7][k % 4] + 7 * ((k // 4) % 2)
        u = (b * spb - t_launch) / (t_land - t_launch)
        place(buf, mallet(mtof(deg(d, TONIC + 12)), 0.09 + 0.07 * math.sin(math.pi * u), length=0.6, bright=0.6), b * spb, pan=-0.5 + u, gain=1.0)
        b += 0.25
        k += 1
    # bowed drone: opens slowly over the film, one long line per chord with overlap
    for i, (bb, rr) in enumerate(plan):
        t0 = bb * spb - 0.25
        t1 = (plan[i + 1][0] * spb + 0.35) if i + 1 < len(plan) else dur
        opening = min(1.0, 0.15 + bb / 30)
        for iv, vv, pan in ((0, 1.0, -0.3), (4, 0.55, 0.3), (7, 0.45, 0.0)):
            note = deg(rr + iv, TONIC - 12)
            place(buf, bowed(mtof(note), t1 - max(0, t0), 0.16 * vv, opening, seed=i * 3 + iv), max(0, t0), pan=pan)
        place(buf, bass(mtof(deg(rr, TONIC - 24)), min(2.0, t1 - t0), 0.32), max(0, bb * spb), pan=0)
    # the resolve: three mallet notes on the dots (F A C) + a high octave on the E
    for j, td in enumerate(t_dots):
        place(buf, mallet(mtof(deg([0, 2, 4][j], TONIC)), 0.55, length=2.4), td, pan=-0.35 + 0.35 * j)
        place(buf, mallet(mtof(deg([0, 2, 4][j], TONIC + 12)), 0.18, length=1.6, bright=0.5), td + 0.01, pan=-0.35 + 0.35 * j)
    return buf


# ------------------------------------------------------------------ foley

def foley(spec, n):
    buf = np.zeros((2, n))
    for i, c in enumerate(spec["cues"]):
        k, t, v, pan = c["kind"], c["t"], c.get("v", 1.0), c.get("pan", 0.0)
        dur = c.get("dur", 0.4)
        if k == "switch":
            place(buf, click(1400, v, 0.006, seed=i), t - 0.012, pan, 0.5)
            place(buf, click(2300, v * 0.8, 0.004, seed=i + 1), t, pan, 0.45)
            place(buf, thud(v * 0.6, 160, 70, 0.07), t, 0, 0.5)
        elif k == "buzz":
            m = int(dur * SR)
            tt = t_axis(m)
            y = sum(np.sin(2 * np.pi * 100 * h * tt) / h for h in (1, 2, 3, 5)) * np.clip(tt / 0.05, 0, 1) * np.clip((dur - tt) / 0.3, 0, 1)
            place(buf, v * 0.08 * y, t, pan, 1.0)
        elif k == "fall":
            for j in range(6):
                place(buf, thud(v * (0.7 - 0.08 * j), 120 + 15 * j, 60, 0.06), t + 0.05 * j + 0.012 * (j % 2), pan + 0.08 * (j - 3), 0.5)
        elif k == "zip":
            m = int(dur * SR)
            tt = t_axis(m)
            teeth = (np.sin(2 * np.pi * (90 + 260 * tt / dur) * tt) > 0.6).astype(float)
            y = band_noise(m, 2000, 8000, seed=i) * (0.3 + 0.7 * teeth) * np.sin(np.pi * tt / dur) ** 0.5
            place(buf, v * y, t, pan, 0.3)
        elif k == "whoosh":
            place(buf, noise_env(dur, 250, 3200, v, "swell", seed=40 + i), t, pan, 0.35)
        elif k == "clip":
            place(buf, click(3200, v, 0.003, seed=i), t, pan, 0.6)
            m = int(0.25 * SR)
            tt = t_axis(m)
            ping = np.sin(2 * np.pi * 3150 * tt) * np.exp(-tt / 0.05) + 0.5 * np.sin(2 * np.pi * 4870 * tt) * np.exp(-tt / 0.03)
            place(buf, v * 0.25 * ping, t, pan, 0.5)
            place(buf, thud(v * 0.5, 140, 80, 0.05), t, 0, 0.4)
        elif k == "paper":
            place(buf, paper(dur, v, seed=60 + i), t, pan, 0.35)
        elif k == "plane":
            m = int(dur * SR)
            tt = t_axis(m)
            e = np.clip(tt / 0.4, 0, 1) * np.clip((dur - tt) / 0.6, 0, 1)
            air = band_noise(m, 700, 3800, tilt=-2, seed=80) * e * (0.8 + 0.2 * np.sin(2 * np.pi * 0.9 * tt))
            st = np.vstack([air * (0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * tt)), air * (0.5 - 0.5 * np.sin(2 * np.pi * 0.25 * tt))])
            place(buf, v * st, t, 0, 0.25)
        elif k == "touch":
            place(buf, thud(v * 0.6, 120, 70, 0.05), t, pan, 0.45)
            place(buf, paper(0.18, v * 0.6, seed=90), t + 0.01, pan, 0.3)
        elif k == "fold":
            place(buf, paper(0.3, v, seed=95), t, pan, 0.3)
        elif k == "mouse":
            place(buf, click(2800, v, 0.003, seed=i), t, pan, 0.5)
            place(buf, click(2500, v * 0.7, 0.003, seed=i + 1), t + 0.09, pan, 0.45)
        elif k == "key":
            place(buf, click(1700 + 300 * ((i * 5) % 3), v, 0.005, seed=i), t, pan + 0.05 * ((i % 3) - 1), 0.3)
            place(buf, thud(v * 0.2, 260, 160, 0.02), t, pan, 0.3)
        elif k == "scroll":
            for j in range(9):
                place(buf, click(3600, v * (1 - j / 10), 0.002, seed=200 + j), t + j * dur / 9 * (0.6 + 0.04 * j), pan, 0.3)
        elif k == "tick":
            place(buf, click(2600, v, 0.003, seed=i), t, pan, 0.25)
        elif k == "pen":
            m = int((dur + 0.08) * SR)
            tt = t_axis(m)
            e = np.clip(tt / 0.02, 0, 1) * np.clip((dur + 0.08 - tt) / 0.08, 0, 1)
            grain = 0.7 + 0.3 * band_noise(m, 15, 60, seed=300 + i)
            place(buf, v * band_noise(m, 2200, 7500, tilt=-3, seed=310 + i) * e * grain, t, pan, 0.16)
        elif k == "land":
            place(buf, thud(v * 0.8, 105, 50, 0.1), t, 0, 0.5)
        elif k == "rise":
            place(buf, noise_env(dur, 1500, 7000, v, "swell", seed=400 + i), t, pan, 0.18)
        elif k == "sign":
            place(buf, chime(mtof(TONIC + 24), v), t, -0.15, 0.16)
            place(buf, chime(mtof(TONIC + 31), v * 0.6), t + 0.05, 0.2, 0.13)
        elif k == "draw":
            m = int((dur + 0.1) * SR)
            tt = t_axis(m)
            e = np.clip(tt / 0.05, 0, 1) * np.clip((dur + 0.1 - tt) / 0.1, 0, 1)
            place(buf, v * band_noise(m, 1800, 6500, tilt=-3, seed=500 + i) * e, t, pan, 0.12)
        else:
            raise ValueError(f"unknown cue kind {k!r}")
    return buf


def main(argv):
    spec = json.load(open(argv[1]))
    dur = float(spec["duration"])
    n = int(math.ceil(dur * SR))
    mus = music(spec, n)
    fx = foley(spec, n)
    # duck the music a little under the foley (envelope follower, ~3 dB max)
    env = np.max(np.abs(fx), axis=0)
    a = math.exp(-1 / (0.15 * SR))
    sm = np.copy(env)
    for i in range(1, n):
        sm[i] = max(env[i], sm[i - 1] * a)
    duck = 1 - 0.3 * np.clip(sm / (np.max(sm) + 1e-9) * 2, 0, 1)
    mix = room(mus * duck * 0.9 + fx, mix=0.2)
    t = t_axis(n)
    mix *= np.clip(t / 0.01, 0, 1) * np.clip((dur - t) / 0.6, 0, 1) ** 1.5
    x, lufs, tp = master(mix, -14.0)
    write_wav(argv[2], x)
    print(f"{argv[2]}: {dur:.2f} s, {lufs:.1f} LUFS integrated, true peak {tp:.1f} dBTP")


if __name__ == "__main__":
    main(sys.argv)
