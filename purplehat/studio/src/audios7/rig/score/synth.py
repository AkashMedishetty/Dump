"""Instruments for the PurpleHat showreel scores. numpy only (no scipy on this machine).
Every function returns a mono signal; Mix.add places it in time and in the stereo field."""
import math
import numpy as np

SR = 48000
rng = np.random.default_rng(30)


def tt(d):
    return np.arange(int(d * SR)) / SR


def sweep(f):
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def lp(x, fc):
    """One-pole lowpass, run as an FFT convolution with its truncated impulse response."""
    a = 1 - math.exp(-2 * math.pi * fc / SR)
    n = min(len(x), int(math.log(1e-5) / math.log(1 - a)) + 1)
    h = a * (1 - a) ** np.arange(n)
    size = 1 << (len(x) + n - 2).bit_length()
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(h, size), size)[: len(x)]


class Mix:
    def __init__(self, dur):
        self.n = int(SR * dur)
        self.out = np.zeros((self.n, 2))

    def add(self, sig, t0, pan=0.0, g=1.0):
        s0 = int(round(t0 * SR))
        if s0 >= self.n:
            return
        sig = sig[: self.n - s0]
        self.out[s0 : s0 + len(sig), 0] += sig * g * math.sqrt((1 - pan) / 2)
        self.out[s0 : s0 + len(sig), 1] += sig * g * math.sqrt((1 + pan) / 2)


def kick():
    x = tt(0.35)
    body = sweep(46 + 150 * np.exp(-x * 38)) * np.exp(-x / 0.09)
    click = np.diff(rng.standard_normal(len(x)), prepend=0) * np.exp(-x / 0.002) * 0.25
    return np.tanh(1.6 * (body + click))


_cache = {}


def clap():
    if "clap" not in _cache:
        x = tt(0.25)
        z = rng.standard_normal(len(x))
        env = np.zeros_like(x)
        for k, o in enumerate([0, 0.009, 0.018]):  # three hand flams, then the tail
            env += np.where(x >= o, np.exp(-(x - o) / 0.006), 0) * (0.7 if k < 2 else 1)
        env += np.where(x >= 0.018, np.exp(-(x - 0.018) / 0.07), 0) * 0.5
        _cache["clap"] = (lp(z, 3200) - lp(z, 900)) * env
    return _cache["clap"]


def hat(dec=0.018):
    x = tt(max(0.08, dec * 5))
    z = np.diff(np.diff(rng.standard_normal(len(x)), prepend=0), prepend=0)
    return z * np.exp(-x / dec)


def sub(f=41.2, d=0.42):
    x = tt(d)
    return np.tanh(1.3 * np.sin(2 * np.pi * f * x)) * np.clip(x / 0.01, 0, 1) * np.exp(-x / 0.22)


def swoosh(d, lo=700, hi=5000, shape=2):
    x = tt(d)
    z = rng.standard_normal(len(x))
    return (lp(z, hi) - lp(z, lo)) * np.sin(np.pi * x / x[-1]) ** shape


def beep(f=1000, d=0.22):  # stage-manager cue tone: a clean sine with soft edges
    x = tt(d)
    return np.sin(2 * np.pi * f * x) * np.clip(x / 0.004, 0, 1) * np.clip((d - x) / 0.012, 0, 1)


def blip(f=2400, d=0.04):  # a cue-sheet line being called
    x = tt(d)
    return np.sin(2 * np.pi * f * x) * np.exp(-x / 0.009)


def riser(d):
    x = tt(d)
    z = rng.standard_normal(len(x))
    ramp = (x / d) ** 2.2
    return (z - lp(z, 1500)) * ramp * 0.6 + sweep(110 + 330 * (x / d) ** 1.6) * ramp * 0.5


def snare():
    x = tt(0.18)
    z = rng.standard_normal(len(x))
    return (lp(z, 6000) - lp(z, 300)) * np.exp(-x / 0.045) * 0.8 + np.sin(2 * np.pi * 190 * x) * np.exp(-x / 0.03) * 0.5


def hit():  # GO: sub boom, air, and an open E5 chord
    x = tt(2.6)
    boom = sweep(38 + 120 * np.exp(-x * 20)) * np.exp(-x / 0.45)
    z = rng.standard_normal(len(x))
    crash = (z - lp(z, 4000)) * np.exp(-x / 0.5) * 0.25
    chord = sum(np.sin(2 * np.pi * f * x) * a for f, a in [(82.41, 0.3), (123.47, 0.22), (164.81, 0.16), (246.94, 0.1), (329.63, 0.06)])
    return np.tanh(boom * 1.4) + crash + chord * np.exp(-x / 1.1)


def saw(f, d):
    key = ("saw", round(f, 3), d)
    if key not in _cache:
        x = tt(d)
        K = max(1, int(8000 / f))
        _cache[key] = sum(((-1) ** (k + 1)) * np.sin(2 * np.pi * k * f * x) / k for k in range(1, K + 1)) * (2 / np.pi)
    return _cache[key]


def pluck(f, d=0.28):
    key = ("pluck", f)
    if key not in _cache:
        x = tt(d)
        s = saw(f, d)
        _cache[key] = lp(s * np.exp(-x / 0.035), 4200) * 0.7 + lp(s * np.exp(-x / 0.16), 1100)
    return _cache[key]


def pad(freqs, d, att=0.6, rel=0.9):
    x = tt(d)
    env = np.clip(x / att, 0, 1) * np.clip((d - x) / rel, 0, 1)
    sig = sum(saw(f * c, d) for f in freqs for c in (0.997, 1.003))
    return lp(sig, 1500) * env / (len(freqs) * 2)
