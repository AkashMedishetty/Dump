#!/usr/bin/env python3
"""
PheWeek-05 · Staircase: music and foley, synthesised from nothing (numpy + scipy; no samples, no third-party audio).

Reads the cue list printed by tools/cues.mjs (the same timeline the picture reads) and writes a 48 kHz stereo WAV
normalised to -14 LUFS integrated with peaks under -1 dBTP (measured with ffmpeg's ebur128 filter).

Voices (one per dot, so the canon is audible as three registers)
  blue dot     felt piano at the written pitch, a celesta an octave up that brightens as it climbs
  second dot   felt piano an octave down, softer
  third dot    wooden marimba two octaves down
  pad + bass   the chord plan (Dmaj7 Bm7 Gmaj7 A6, A9sus4 through the fall, then IV V I as the dots land)
  landings     celesta + piano on D5, F#5, A5 and a soft rebound tick; the last one opens the D(add9)
  foley        rastrum (five nibs), clef / key / time scratches, a pen tap under each written note, the broad-nib
               pen writing the mark, a little air as each dot falls, the paper hush as the page is taken back
A synthetic room (exponentially decaying noise IR) glues it together.

  node --no-warnings src/purplehat/weeks/w05/tools/cues.mjs > /tmp/w05.cues.json
  python3 src/purplehat/weeks/w05/score.py /tmp/w05.cues.json src/purplehat/weeks/w05/score.wav
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
rng = np.random.default_rng(505)

cues = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
DUR = cues["duration"]
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
LD = np.zeros(N)  # close foley (little room)
RD = np.zeros(N)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def place(sig, t, pan=0.0, gain=1.0, dry=False):
    i0 = int(round(t * SR))
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    gl = np.cos((pan + 1) * np.pi / 4) * gain
    gr = np.sin((pan + 1) * np.pi / 4) * gain
    (LD if dry else L)[i0:i0 + n] += sig[:n] * gl
    (RD if dry else R)[i0:i0 + n] += sig[:n] * gr


# ------------------------------------------------------------------ voices

def felt_piano(midi, dur, v, bright=0.0):
    f0 = mtof(midi)
    n = int(SR * (dur + 0.5))
    t = np.arange(n) / SR
    B = 0.00032
    out = np.zeros(n)
    for k in range(1, 12):
        fk = f0 * k * np.sqrt(1 + B * k * k)
        if fk > 12000:
            break
        amp = (1 / k ** (1.25 - 0.25 * bright)) * (0.55 if k == 2 else 1.0)
        dec = 1.7 / (1 + 0.55 * (k - 1)) * (440 / f0) ** 0.25
        out += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * np.exp(-t / dec)
    out += lp(rng.standard_normal(n), 800) * np.exp(-t / 0.012) * 0.3  # felt hammer
    out *= np.clip(t / 0.004, 0, 1)
    rel = np.clip((t - dur) / 0.3, 0, 1)
    out *= (1 - rel) ** 2
    out = lp(out, 3200 + 3000 * v + 2000 * bright)
    return out * v * 0.3


def celesta(midi, v, decay=2.2):
    f0 = mtof(midi)
    n = int(SR * decay * 2.2)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for ratio, amp, dk in [(1.0, 1.0, 1.0), (2.0, 0.32, 0.55), (2.76, 0.2, 0.35), (5.40, 0.08, 0.18), (8.93, 0.03, 0.1)]:
        out += amp * np.sin(2 * np.pi * f0 * ratio * t) * np.exp(-t / (decay * dk))
    out += bp(rng.standard_normal(n), 2500, 9000) * np.exp(-t / 0.004) * 0.2
    out *= np.clip(t / 0.002, 0, 1)
    return out * v * 0.24


def marimba(midi, v):
    f0 = mtof(midi)
    n = int(SR * 1.4)
    t = np.arange(n) / SR
    out = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.55)
    out += 0.35 * np.sin(2 * np.pi * f0 * 3.93 * t) * np.exp(-t / 0.09)
    out += 0.12 * np.sin(2 * np.pi * f0 * 9.2 * t) * np.exp(-t / 0.025)
    out += bp(rng.standard_normal(n), 300, 2400) * np.exp(-t / 0.003) * 0.25  # mallet
    out *= np.clip(t / 0.0015, 0, 1)
    return lp(out, 2600) * v * 0.38


def pad_chord(root, tones, dur, v=1.0):
    n = int(SR * (dur + 1.4))
    t = np.arange(n) / SR
    out = np.zeros(n)
    for j, iv in enumerate(tones):
        m = root + iv + (12 if iv < 12 and j > 0 else 0)
        f = mtof(m)
        for det in (-0.07, 0.07):
            ff = f * 2 ** (det / 12)
            vib = 1 + 0.0025 * np.sin(2 * np.pi * (4.4 + 0.3 * j) * t + j)
            ph = 2 * np.pi * np.cumsum(ff * vib) / SR
            out += (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)) * (1.0 if m < 72 else 0.6)
    a, r = 0.5, 1.2
    e = np.clip(t / a, 0, 1) * (1 - np.clip((t - dur) / r, 0, 1)) ** 2
    out = lp(hp(out * e, 110), 1400)
    return out * v * 0.016


def bass(root, dur, v=1.0):
    f = mtof(root)
    n = int(SR * (dur + 0.6))
    t = np.arange(n) / SR
    out = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(4 * np.pi * f * t)
    out *= np.exp(-t / 1.5) * np.clip(t / 0.012, 0, 1) * (1 - np.clip((t - dur) / 0.5, 0, 1)) ** 2
    return out * v * 0.06


def scratch(dur, v, lo=2200, hi=7000, flutter=46):
    """pen nib on cotton paper: band-passed noise, fibre flutter, loudness follows pen speed"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), lo, hi)
    fl = 1 + 0.45 * np.sin(2 * np.pi * flutter * t + rng.uniform(0, 6)) * np.sin(2 * np.pi * 7.3 * t)
    grit = np.clip(1 + 0.6 * lp(rng.standard_normal(n), 60), 0.2, 2.0)
    u = t / dur
    speed = np.clip(1.4 * (1 - u) ** 1.6 + 0.1, 0, 1.3)
    e = speed * fl * grit * np.clip(t / 0.01, 0, 1) * np.clip((dur - t) / 0.03, 0, 1)
    return x * e * v * 0.06


def tap(v):
    n = int(SR * 0.06)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 1200, 5000) * np.exp(-t / 0.006)
    x += 0.4 * np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.01)
    return x * v * 0.11


def air(dur, v):
    """a dot falling past the page: a soft band of air that rises and darkens as it gathers speed"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    u = t / dur
    x = rng.standard_normal(n)
    lo = bp(x, 400, 1800)
    hi = bp(x, 1800, 5000)
    e = (u ** 2) * np.clip((1 - u) / 0.08, 0, 1)
    return (lo * u + hi * (1 - u) * 0.6) * e * v * 0.05


def hush(dur, v):
    n = int(SR * dur)
    t = np.arange(n) / SR
    u = t / dur
    x = bp(rng.standard_normal(n), 500, 6000)
    return x * np.sin(np.pi * u) ** 1.5 * v * 0.05


# ------------------------------------------------------------------ score

chords = cues["chords"]
for i, c in enumerate(chords):
    t0 = c["t"]
    t1 = chords[i + 1]["t"] if i + 1 < len(chords) else DUR - 0.3
    last = i == len(chords) - 1
    place(pad_chord(c["root"], c["tones"], t1 - t0, v=1.2 if last else 1.0), t0)
    place(bass(c["root"] - (12 if c["root"] >= 47 else 0), min(t1 - t0, 3.0), v=1.2 if last else 1.0), t0)
    if last:
        # the final chord on the piano too, rolled like a hand would
        for j, iv in enumerate([0, 7, 12, 16, 19, 26]):
            place(felt_piano(c["root"] + 12 + iv, 3.4, 0.42), t0 + 0.02 * j, pan=-0.3 + 0.12 * j)

for q in cues["cues"]:
    k, t, v = q["kind"], q["t"], q.get("v", 1)
    if k == "rastrum":
        for j in range(5):
            place(scratch(q["dur"] + 0.05, v * 1.6, lo=1800 + 260 * j, hi=6200 + 300 * j, flutter=38 + 5 * j), t + 0.004 * j, pan=-0.5 + 0.25 * j, dry=True)
    elif k == "scratch":
        place(scratch(q["dur"], v * 1.6, lo=1500, hi=5500), t, pan=-0.35, dry=True)
    elif k == "pen":
        place(scratch(q["dur"], v * 2.0, lo=900, hi=4200, flutter=31), t, pan=0.0, dry=True)
    elif k == "tap":
        place(tap(v), t - 0.004, dry=True)
    elif k == "note":
        voice, m, kk = q["voice"], q["midi"], q["k"]
        grow = kk / 14
        pan = [0.25, -0.15, -0.35][voice] + 0.25 * (grow - 0.5) * (1 if voice == 0 else -1)
        if voice == 0:
            place(felt_piano(m, q["dur"] * 0.95, v, bright=grow), t, pan=pan)
            place(celesta(m + 12, 0.25 + 0.45 * grow, decay=1.6 + 1.2 * grow), t, pan=pan + 0.1)
        elif voice == 1:
            place(felt_piano(m, q["dur"] * 0.9, v * 0.85), t, pan=pan)
        else:
            place(marimba(m, v), t, pan=pan)
    elif k == "air":
        place(air(q["dur"], v), t, pan=0.0, dry=True)
    elif k == "land":
        pan = {"P": -0.35, "h": 0.0, "E": 0.35}[q["id"]]
        place(celesta(q["midi"], v, decay=3.2 if q["id"] == "E" else 2.2), t, pan=pan)
        place(felt_piano(q["midi"], 0.7 if q["id"] != "E" else 3.0, 0.5 * v), t, pan=pan)
        place(tap(0.5), t, pan=pan, dry=True)
    elif k == "rebound":
        pan = 0.0
        place(celesta(q["midi"], v, decay=0.6), t, pan=pan)
    elif k == "lift":
        place(hush(q["dur"] + 0.3, v), t, dry=True)

# ------------------------------------------------------------------ room

ir_n = int(SR * 1.9)
ti = np.arange(ir_n) / SR
irL = lp(rng.standard_normal(ir_n), 5000) * np.exp(-ti / 0.45)
irR = lp(rng.standard_normal(ir_n), 5000) * np.exp(-ti / 0.45)
irL[: int(0.012 * SR)] = 0
irR[: int(0.017 * SR)] = 0
irL /= np.sqrt((irL ** 2).sum())
irR /= np.sqrt((irR ** 2).sum())
mixL = L + 0.34 * fftconvolve(L, irL)[:N] + LD + 0.08 * fftconvolve(LD, irL)[:N]
mixR = R + 0.34 * fftconvolve(R, irR)[:N] + RD + 0.08 * fftconvolve(RD, irR)[:N]
x = np.stack([mixL, mixR], 1)
x = hp(x.T, 28).T
fade = int(SR * 0.6)
x[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2


# ------------------------------------------------------------------ loudness

def write(path, y):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())


def measure(y):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "m.wav")
        write(p, y)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
        txt = r.stderr[r.stderr.rfind("Summary:"):]
        return float(re.search(r"I:\s+(-?[\d.]+) LUFS", txt).group(1)), float(re.search(r"Peak:\s+(-?[\d.inf]+) dBFS", txt).group(1))


def soft_limit(y, ceiling):
    a = np.abs(y)
    knee = ceiling * 0.8
    over = a > knee
    y2 = y.copy()
    y2[over] = np.sign(y[over]) * (knee + (ceiling - knee) * np.tanh((a[over] - knee) / (ceiling - knee)))
    return y2


target = -14.0
for _ in range(6):
    lufs, tp = measure(x)
    if abs(lufs - target) < 0.15 and tp <= -1.0:
        break
    x = soft_limit(x * 10 ** ((target - lufs) / 20), 10 ** (-1.3 / 20))
lufs, tp = measure(x)
write(OUT, x)
print(f"{OUT}: {DUR:.2f} s, {lufs:.1f} LUFS, true peak {tp:.1f} dBTP")
