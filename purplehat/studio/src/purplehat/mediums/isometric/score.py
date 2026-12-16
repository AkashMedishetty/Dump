#!/usr/bin/env python3
"""
Score + foley for "The event, as a machine" (PheMedium_isometric). Everything is synthesised here with numpy:
a music box (tine model: fundamental, a fast-dying high mode at ~5.9x and a felt click), a clock escapement that
ticks while the machine runs and stops when it folds, wooden marble knocks with the brand's own bounce timing,
paper and pen-plotter textures, ratchets, relays and a small bell when the mark signs. No samples.

Usage: python3 score.py cues.json out.wav     (cues.json from: node timeline.ts -> cues())
Loudness: integrated -14 LUFS (ffmpeg ebur128), true peak held under -1 dBTP by a soft limiter.
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np

SR = 48000
RNG = np.random.default_rng(23)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def t_axis(n):
    return np.arange(n) / SR


def place(buf, sig, t0, pan=0.0, gain=1.0):
    i0 = int(round(t0 * SR))
    if sig.ndim == 1:
        a = (pan + 1) * math.pi / 4
        sig = np.vstack([sig * math.cos(a), sig * math.sin(a)]) * math.sqrt(2)
    if i0 < 0:
        sig = sig[:, -i0:]
        i0 = 0
    n = min(sig.shape[1], buf.shape[1] - i0)
    if n > 0:
        buf[:, i0:i0 + n] += sig[:, :n] * gain


def bandnoise(n, lo, hi):
    """noise band-limited in the frequency domain (fast, deterministic)"""
    x = RNG.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = ((f >= lo) & (f <= hi)).astype(float)
    # soft edges
    m = np.convolve(m, np.hanning(31) / np.hanning(31).sum(), mode="same")
    y = np.fft.irfft(X * m, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def env_exp(n, tau, attack=0.002):
    t = t_axis(n)
    a = np.clip(t / attack, 0, 1) if attack > 0 else 1
    return a * np.exp(-t / tau)


# ------------------------------------------------------------------ instruments

def musicbox(m, v=0.5, dur=2.4):
    n = int(dur * SR)
    t = t_axis(n)
    f = mtof(m)
    tau = 1.6 * (440 / f) ** 0.35
    s = np.sin(2 * np.pi * f * t) * env_exp(n, tau, 0.0015)
    s += 0.22 * np.sin(2 * np.pi * f * 2.0 * t + 0.3) * env_exp(n, tau * 0.35, 0.001)
    s += 0.30 * np.sin(2 * np.pi * f * 5.93 * t) * env_exp(n, 0.05, 0.0005)
    click = bandnoise(int(0.012 * SR), 2500, 9000) * env_exp(int(0.012 * SR), 0.0025, 0.0002)
    s[: len(click)] += 0.12 * click
    return s * v


def bass(m, v=0.5, dur=2.2):
    n = int(dur * SR)
    t = t_axis(n)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t) + 0.08 * np.sin(2 * np.pi * 3 * f * t)
    e = np.clip(t / 0.03, 0, 1) * np.exp(-t / 0.9)
    return s * e * v


def bell(m, v=0.5, dur=4.5):
    n = int(dur * SR)
    t = t_axis(n)
    f = mtof(m)
    s = np.zeros(n)
    for r, a, tau in [(1, 1, 2.4), (2.0, 0.45, 1.4), (2.76, 0.32, 0.9), (5.4, 0.16, 0.4), (8.93, 0.06, 0.2)]:
        s += a * np.sin(2 * np.pi * f * r * t) * env_exp(n, tau, 0.002)
    return s * v * 0.5


def knock(freq=1100, v=0.6, tau=0.035):
    """a hard little wooden knock (marble on wood)"""
    n = int(0.25 * SR)
    t = t_axis(n)
    s = np.sin(2 * np.pi * freq * t) * env_exp(n, tau, 0.0004)
    s += 0.6 * np.sin(2 * np.pi * freq * 2.31 * t) * env_exp(n, tau * 0.5, 0.0003)
    s += 0.35 * np.sin(2 * np.pi * freq * 0.5 * t) * env_exp(n, tau * 1.6, 0.0008)
    c = bandnoise(int(0.01 * SR), 1500, 8000) * env_exp(int(0.01 * SR), 0.002, 0.0001)
    s[: len(c)] += 0.5 * c
    return s * v


def tick(hi=True, v=0.4):
    n = int(0.06 * SR)
    f0 = 3200 if hi else 2300
    s = bandnoise(n, f0 * 0.7, f0 * 1.5) * env_exp(n, 0.006, 0.0003)
    t = t_axis(n)
    s += 0.5 * np.sin(2 * np.pi * f0 * t) * env_exp(n, 0.008, 0.0002)
    return s * v


def noise_bed(dur, lo, hi, v, am=0.0, am_rate=6.0, fade=0.05):
    n = max(1, int(dur * SR))
    s = bandnoise(n, lo, hi)
    t = t_axis(n)
    e = np.minimum(1, np.minimum(t / fade, (dur - t) / fade).clip(0))
    if am:
        e = e * (1 - am + am * (0.5 + 0.5 * np.sin(2 * np.pi * am_rate * t + RNG.uniform(0, 6))))
    return s * e * v


def thump(freq=85, v=0.7):
    n = int(0.3 * SR)
    t = t_axis(n)
    f = freq * (1 + 0.6 * np.exp(-t / 0.02))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env_exp(n, 0.07, 0.001) * v


# ------------------------------------------------------------------ the score

KEY = 62  # D
SCALE = [0, 2, 4, 5, 7, 9, 11]
CHORDS = [  # (beat, root midi, tones above root)
    (0, 62, [0, 4, 7]), (4, 59, [0, 3, 7, 10]), (8, 55, [0, 4, 7, 11]), (12, 57, [0, 5, 7]), (13.5, 57, [0, 4, 7]),
    (16, 54, [0, 3, 7, 10]), (20, 55, [0, 4, 7, 11, 14]), (24, 64, [0, 3, 7, 10]), (26, 57, [0, 5, 7, 10]),
    (27, 55, [0, 4, 7, 11]), (29, 57, [0, 5, 7]), (30.5, 62, [0, 4, 7, 11, 14]),
]
MELODY = [
    (0.5, 81, .40), (1, 86, .45), (2, 85, .35), (3, 81, .42),
    (4, 83, .50), (5, 86, .42), (5.5, 85, .32), (6, 81, .52), (7, 78, .42),
    (8, 79, .48), (8.5, 83, .38), (9, 86, .44), (10, 88, .48), (11, 86, .46), (11.5, 83, .36),
    (12, 81, .48), (13, 85, .44), (13.5, 88, .52), (14, 90, .42), (14.5, 93, .56),
    (16, 86, .50), (16.5, 90, .40), (17, 88, .46), (18, 86, .54), (18.5, 83, .36), (19, 85, .50), (19.5, 88, .40),
    (20, 79, .44), (20.5, 83, .40), (21, 86, .44), (21.5, 88, .40), (22, 90, .46), (22.5, 86, .62),
    (24, 86, .50), (25, 90, .50), (26, 93, .52),
    (27, 88, .34), (28, 86, .30), (29, 85, .32),
]


def chord_at(b):
    c = CHORDS[0]
    for ch in CHORDS:
        if ch[0] <= b + 1e-6:
            c = ch
    return c


def build(cues_path, out_path):
    cue = json.load(open(cues_path))
    dur = cue["duration"] + 1.2
    bpm = cue["bpm"]
    spb = 60.0 / bpm
    N = int(dur * SR)
    mus = np.zeros((2, N))
    fol = np.zeros((2, N))

    # melody (music box), panned a little right
    for b, m, v in MELODY:
        place(mus, musicbox(m, v), b * spb, pan=0.18)
    # accompaniment: soft 8th-note arpeggios one octave below, beats 4..26.5, sparser at the edges
    pat = [0, 2, 1, 2, 0, 2, 1, 3]
    for i in range(int(4 / 0.5), int(26.5 / 0.5)):
        b = i * 0.5
        _, root, tones = chord_at(b)
        step = pat[i % len(pat)] % len(tones)
        m = root + 12 + tones[step]
        while m > 81:
            m -= 12
        v = 0.17 + 0.05 * (i % 2 == 0)
        if 4 <= b < 7 and i % 2:
            continue
        place(mus, musicbox(m, v, 1.6), b * spb, pan=-0.22)
    # bass roots on chord changes, beats 4..27, then the final tonic
    for b, root, _ in CHORDS:
        if 4 <= b <= 27:
            place(mus, bass(root - 24 + (12 if root - 24 < 33 else 0), 0.15), b * spb)
    place(mus, bass(38, 0.18, 4.0), 32 * spb)

    # the clock: escapement tick-tock on every beat while the machine runs (beat 2.5 .. the fold)
    fold_t = next((c["t"] for c in cue["cues"] if c["kind"] == "fold"), 13.3)
    b = 3
    while b * spb < fold_t - 0.05:
        place(fol, tick(b % 2 == 1, 0.16), b * spb, pan=-0.35)
        b += 1

    for c in cue["cues"]:
        t, k, v = c["t"], c["kind"], c.get("v", 0.7)
        d = c.get("dur", 0.4)
        note = c.get("note", 0)
        if k == "pen":
            s = noise_bed(d, 2200, 7000, 0.06 * v, am=0.6, am_rate=9)
            s += noise_bed(d, 600, 900, 0.015 * v, am=0.8, am_rate=3)
            place(fol, s, t, pan=-0.1)
        elif k == "marble":
            place(fol, knock(1150, 0.55 * v), t)
        elif k == "roll":
            place(fol, noise_bed(d, 120, 700, 0.10 * v, am=0.35, am_rate=11, fade=0.08), t, pan=0.1)
        elif k == "clack":
            place(fol, knock(1700, 0.35 * v, 0.02), t)
            place(fol, knock(1500, 0.25 * v, 0.02), t + 0.07)
        elif k == "stamp":
            place(fol, thump(80, 0.5 * v), t)
            place(fol, knock(900, 0.3 * v, 0.03), t)
        elif k == "slide":
            place(fol, noise_bed(0.18, 1500, 6000, 0.12 * v, fade=0.06), t, pan=0.2)
        elif k == "tock":
            m = KEY + 12 + SCALE[note % 7]
            place(fol, knock(mtof(m) * 2, 0.22 * v / 0.3, 0.05), t, pan=-0.3 + 0.1 * (note % 7))
        elif k == "spring":
            for i in range(6):
                place(fol, tick(True, 0.12 * v), t + i * 0.018)
        elif k == "throw":
            s = noise_bed(0.42, 300, 2500, 0.16 * v, fade=0.18)
            place(fol, s, t)
            place(fol, knock(700, 0.3 * v, 0.04), t)
        elif k == "ripple":
            for i in range(12):
                place(fol, knock(1300 + 40 * i, 0.12 * v, 0.018), t + i * 0.022 + 0.01 * RNG.random(), pan=-0.4 + 0.07 * i)
        elif k == "winch":
            n = int(d / 0.035)
            for i in range(n):
                place(fol, tick(i % 2 == 0, 0.10 * v), t + i * 0.035 * (1 + 0.3 * i / n), pan=0.25)
            place(fol, thump(60, 0.3 * v), t + d)
        elif k == "relay":
            for i in range(3):
                place(fol, knock(520, 0.32 * v, 0.03), t + i * 0.067, pan=-0.3 + 0.3 * i)
                place(fol, thump(110, 0.2 * v), t + i * 0.067)
        elif k == "scan":
            for i in range(15):
                place(fol, tick(True, 0.06 * v), t + i * 0.04, pan=-0.2 + 0.03 * i)
            place(fol, noise_bed(d, 4000, 9000, 0.02 * v, fade=0.1), t)
        elif k == "seat":
            place(fol, knock(1000, 0.5 * v), t)
            place(fol, thump(70, 0.35 * v), t)
        elif k == "tick":
            place(fol, tick(True, 0.30 * v), t)
            place(fol, knock(mtof(KEY + 12 + SCALE[note % 7]) * 2, 0.20 * v, 0.05), t)
        elif k == "fold":
            for i in range(10):
                place(fol, knock(1400 - 60 * i, 0.12 * v * (1 - i / 14), 0.02), t + i * 0.05, pan=0.4 - 0.08 * i)
            place(fol, noise_bed(d, 200, 1600, 0.05 * v, fade=0.3), t)
        elif k == "ink":
            place(fol, noise_bed(d, 900, 4200, 0.05 * v, am=0.4, am_rate=4, fade=0.15), t)
        elif k == "drop":
            m = KEY + 24 + SCALE[note % 7]
            place(mus, musicbox(m, 0.55 * v), t)
            place(fol, knock(1250, 0.35 * v), t)
            for dt, g in [(0.353, 0.35), (0.515, 0.14)]:
                place(fol, knock(1250, 0.35 * v * g), t + dt)
        elif k == "sign":
            for i, m in enumerate([74, 78, 81, 85, 88]):
                place(mus, musicbox(m, 0.42 - 0.03 * i, 3.6), t + i * 0.055, pan=-0.2 + 0.1 * i)
            place(mus, bell(86, 0.32 * v), t + 0.02, pan=0.1)

    mix = mus * 0.85 + fol
    # high-pass at ~35 Hz (one-pole, in the frequency domain) so nothing sub-sonic eats the headroom
    F = np.fft.rfft(mix, axis=1)
    f = np.fft.rfftfreq(mix.shape[1], 1 / SR)
    F *= (f / np.sqrt(f * f + 35.0 ** 2))[None, :]
    mix = np.fft.irfft(F, mix.shape[1], axis=1)
    # a touch of room: two short diffuse echoes
    for dl, g in [(0.043, 0.18), (0.089, 0.10), (0.151, 0.05)]:
        i = int(dl * SR)
        mix[0, i:] += g * mix[1, :-i]
        mix[1, i:] += g * mix[0, :-i]
    mix = mix[:, : int((cue["duration"] + 0.0) * SR)]
    fade = int(0.35 * SR)
    mix[:, -fade:] *= np.linspace(1, 0, fade) ** 2
    return normalise(mix, out_path)


def write_wav(path, x):
    y = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y.T * 32767).astype("<i2").tobytes())


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return float(i[-1]), float(p[-1]) if p else 0.0


def limit(x, ceiling):
    # soft knee limiter (tanh above 70% of the ceiling)
    k = 0.7 * ceiling
    a = np.abs(x)
    over = a > k
    y = x.copy()
    y[over] = np.sign(x[over]) * (k + (ceiling - k) * np.tanh((a[over] - k) / (ceiling - k)))
    return y


def normalise(mix, out_path):
    tmp = tempfile.mktemp(suffix=".wav")
    x = mix / (np.max(np.abs(mix)) + 1e-9) * 0.5
    for _ in range(4):
        write_wav(tmp, x)
        I, _ = lufs(tmp)
        x = limit(x * 10 ** ((-14.0 - I) / 20), 10 ** (-1.6 / 20))
    write_wav(out_path, x)
    I, P = lufs(out_path)
    os.remove(tmp)
    print(f"{out_path}: {I:.1f} LUFS, true peak {P:.1f} dBTP")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
