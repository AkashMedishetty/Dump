"""Launch-film instruments on top of synth.py: a mallet for the dot, house stabs, and each world's sound."""
import math

import numpy as np

from synth import SR, lp, rng, saw, sweep, tt

_c = {}


def mallet(f, d=0.6):  # the dot's voice: a soft marimba
    k = ("mallet", f)
    if k not in _c:
        x = tt(d)
        body = np.sin(2 * np.pi * f * x) * np.exp(-x / 0.16) + 0.35 * np.sin(2 * np.pi * f * 4.0 * x) * np.exp(-x / 0.03)
        _c[k] = body * np.clip(x / 0.002, 0, 1)
    return _c[k]


def stab(freqs, d=0.2):
    k = ("stab", tuple(freqs))
    if k not in _c:
        x = tt(d)
        s = sum(saw(f, d) + saw(f * 1.005, d) for f in freqs) / (2 * len(freqs))
        _c[k] = lp(s, 2400) * np.exp(-x / 0.07) * np.clip(x / 0.003, 0, 1)
    return _c[k]


def midbass(f, d=0.24):
    x = tt(d)
    return lp(saw(f, d), 700) * np.exp(-x / 0.12) * np.clip(x / 0.004, 0, 1)


def pop(f0=900):  # a landing / bubble pop
    x = tt(0.09)
    return np.sin(2 * np.pi * np.cumsum(f0 + 1400 * np.exp(-x * 60)) / SR) * np.exp(-x / 0.025)


def whoop(d=0.22, f0=300, f1=1200):  # anticipation before a jump
    x = tt(d)
    return sweep(f0 + (f1 - f0) * (x / d) ** 2) * np.sin(np.pi * x / d) * 0.6


def noise_band(d, lo, hi, shape=2.0):
    x = tt(d)
    z = rng.standard_normal(len(x))
    return (lp(z, hi) - lp(z, lo)) * np.abs(np.sin(np.pi * x / x[-1])) ** shape


def scribble(d=0.7):  # pen on paper
    x = tt(d)
    trem = 0.5 + 0.5 * np.sin(2 * np.pi * (9 + 5 * np.sin(2 * np.pi * 1.3 * x)) * x)
    return noise_band(d, 1800, 7000, 0.6) * trem


def buzz(d=0.2):  # neon flicker
    x = tt(d)
    return np.tanh(3 * np.sin(2 * np.pi * 120 * x)) * 0.4 * np.sin(np.pi * x / d)


def crackle(d=0.6, dens=240):
    x = tt(d)
    y = np.zeros_like(x)
    idx = rng.integers(0, len(x), int(dens * d))
    y[idx] = rng.uniform(-1, 1, len(idx))
    return lp(y, 7000) * np.exp(-x / (d * 0.5)) * 2.5


def hum(d, f=60):
    x = tt(d)
    return (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(4 * np.pi * f * x) + 0.2 * np.sin(6 * np.pi * f * x)) * np.clip(x / 0.2, 0, 1) * np.clip((d - x) / 0.3, 0, 1)


def clunk():  # a lamp switching on: click + low body
    x = tt(0.3)
    click = np.diff(rng.standard_normal(len(x)), prepend=0) * np.exp(-x / 0.003)
    return click * 0.6 + np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-x * 40)) / SR) * np.exp(-x / 0.08)


def clank(f=640):  # metal truss
    x = tt(0.8)
    return sum(np.sin(2 * np.pi * f * r * x) * np.exp(-x / (0.25 / r)) for r in (1, 2.76, 5.4)) / 3


def bell(f=880, d=2.4):  # temple bell: inharmonic partials
    x = tt(d)
    parts = [(1, 1), (2.0, 0.6), (2.74, 0.45), (3.76, 0.3), (5.4, 0.2)]
    return sum(a * np.sin(2 * np.pi * f * r * x) * np.exp(-x / (1.2 / r)) for r, a in parts) / 2


def jet(d=0.9):  # a pass-by: noise band sweeping down in pitch
    x = tt(d)
    z = rng.standard_normal(len(x))
    hi = lp(z, 5000) - lp(z, 1200)
    lo = lp(z, 1200) - lp(z, 300)
    k = x / d
    return (hi * (1 - k) + lo * k) * np.sin(np.pi * k) ** 1.5


def motor(d=0.5):  # badge printer
    x = tt(d)
    return lp(np.sign(np.sin(2 * np.pi * 180 * x)) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * x)), 1600) * np.sin(np.pi * x / d) * 0.4


def flaps(n=10):  # split-flap clatter
    x = tt(0.02)
    one = np.diff(rng.standard_normal(len(x)), prepend=0) * np.exp(-x / 0.004)
    out = np.zeros(int(SR * (0.012 * n + 0.05)))
    for i in range(n):
        s = int(SR * 0.012 * i)
        out[s : s + len(one)] += one * (0.6 + 0.4 * rng.random())
    return out


def duck(n, beats, depth=0.7, rel=0.12):
    """Sidechain envelope: dips on every kick time in `beats` (seconds)."""
    env = np.ones(n)
    x = np.arange(n) / SR
    for b in beats:
        s = int(b * SR)
        if s >= n:
            continue
        seg = x[s : min(n, s + int(SR * 0.5))] - b
        env[s : s + len(seg)] = np.minimum(env[s : s + len(seg)], 1 - depth * np.exp(-seg / rel))
    return env


def chime(f=1567.98, dec=0.5):
    x = tt(2.0)
    return (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)) * np.exp(-x / dec)


_ = math
