#!/usr/bin/env python3
"""
Score: the film's music and foley, synthesised from nothing (numpy + scipy; no samples, no third-party audio).

Reads the cue list printed by tools/cues.mjs (the same timeline the picture uses) and writes a 48 kHz stereo WAV
normalised to -14 LUFS integrated with peaks under -1 dBTP (measured with ffmpeg's ebur128 filter).

Voices
  felt piano   melody notes: additive partials with slight stiffness (inharmonic), per-partial decay, a felt
               hammer thump, released at the note's written length
  pad          the chord plan, slow-bow strings made of detuned partials, low-passed and very quiet
  bass         chord roots, round and short
  celesta      the blue note and the spark's three touches: bell partials (1, 2.76, 5.40), long ring
  music box    the condense: each ink note sounds again, an octave up, as it lands in the mark
  pen foley    the rastrum's five nibs (band-passed noise, fibre flutter, speed envelope), clef and mark
               scratches, a soft tap per notehead, the paper hush as the staves are pulled away
A synthetic room (exponentially decaying noise IR, 1.8 s) glues it together.

  node --no-warnings tools/cues.mjs > /tmp/score.cues.json
  python3 tools/synth.py /tmp/score.cues.json score.wav
"""
import json
import re
import subprocess
import sys
import tempfile
import os
import wave

import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
rng = np.random.default_rng(1810)

cues = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
DUR = cues["duration"]
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
L_dry_only = np.zeros(N)  # foley that should stay close (little reverb)
R_dry_only = np.zeros(N)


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
    (L_dry_only if dry else L)[i0:i0 + n] += sig[:n] * gl
    (R_dry_only if dry else R)[i0:i0 + n] += sig[:n] * gr


def env_adsr(n, a, d, s, r, hold):
    """linear-in-dB-ish envelope: attack a, decay d to level s, hold until `hold`, release r (seconds)"""
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip((t - hold) / max(r, 1e-4), 0, 1)
    return e * (1 - rel) ** 2


# ------------------------------------------------------------------ voices

def felt_piano(midi, dur, v):
    f0 = mtof(midi)
    ring = dur + 0.35
    n = int(SR * (ring + 0.1))
    t = np.arange(n) / SR
    B = 0.00035
    out = np.zeros(n)
    for k in range(1, 12):
        fk = f0 * k * np.sqrt(1 + B * k * k)
        if fk > 12000:
            break
        amp = (1 / k ** 1.15) * (0.55 if k == 2 else 1.0)
        dec = 1.6 / (1 + 0.55 * (k - 1)) * (440 / f0) ** 0.25
        out += amp * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * np.exp(-t / dec)
    # felt hammer: a soft, low thump
    th = lp(rng.standard_normal(n), 900) * np.exp(-t / 0.012) * 0.35
    out += th
    out *= np.clip(t / 0.004, 0, 1)
    # damper at the written length
    rel = np.clip((t - dur) / 0.28, 0, 1)
    out *= (1 - rel) ** 2
    out = lp(out, 3800 + 2400 * v)
    return out * v * 0.32


def celesta(midi, v, decay=2.6):
    f0 = mtof(midi)
    n = int(SR * (decay * 2.2))
    t = np.arange(n) / SR
    parts = [(1.0, 1.0, 1.0), (2.0, 0.35, 0.55), (2.76, 0.22, 0.35), (5.40, 0.10, 0.18), (8.93, 0.04, 0.1)]
    out = np.zeros(n)
    for ratio, amp, dk in parts:
        out += amp * np.sin(2 * np.pi * f0 * ratio * t) * np.exp(-t / (decay * dk))
    strike = bp(rng.standard_normal(n), 2500, 9000) * np.exp(-t / 0.004) * 0.25
    out = (out + strike) * np.clip(t / 0.002, 0, 1)
    return out * v * 0.26


def music_box(midi, v):
    f0 = mtof(midi)
    n = int(SR * 1.2)
    t = np.arange(n) / SR
    out = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.42) + 0.3 * np.sin(2 * np.pi * f0 * 3.01 * t) * np.exp(-t / 0.12)
    out += 0.12 * np.sin(2 * np.pi * f0 * 5.2 * t) * np.exp(-t / 0.04)
    out *= np.clip(t / 0.0015, 0, 1)
    return out * v * 0.24


def pad_chord(root, tones, dur, v=1.0):
    n = int(SR * (dur + 1.4))
    t = np.arange(n) / SR
    out = np.zeros(n)
    for j, iv in enumerate(tones):
        m = root + iv + (12 if iv < 12 and j > 0 else 0)
        f = mtof(m)
        for det in (-0.07, 0.07):
            ff = f * 2 ** (det / 12)
            vib = 1 + 0.0025 * np.sin(2 * np.pi * (4.6 + 0.3 * j) * t + j)
            ph = 2 * np.pi * np.cumsum(ff * vib) / SR
            # a bowed tone: a few partials, darker as they go up
            out += (np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * (1.0 if m < 72 else 0.6)
    e = env_adsr(n, 0.55, 1.0, 0.85, 1.2, dur)
    out = lp(hp(out * e, 120), 1500)
    return out * v * 0.018


def bass(root, dur, v=1.0):
    f = mtof(root)
    n = int(SR * (dur + 0.6))
    t = np.arange(n) / SR
    out = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    out *= np.exp(-t / 1.4) * np.clip(t / 0.01, 0, 1) * (1 - np.clip((t - dur) / 0.5, 0, 1)) ** 2
    return out * v * 0.065


def scratch(dur, v, lo=2200, hi=7000, speed=None, flutter=46):
    """pen nib on cotton paper: band-passed noise, fibre flutter, loudness follows pen speed"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), lo, hi)
    fl = 1 + 0.45 * np.sin(2 * np.pi * flutter * t + rng.uniform(0, 6)) * np.sin(2 * np.pi * 7.3 * t)
    grit = 1 + 0.6 * lp(rng.standard_normal(n), 60)
    if speed is None:
        u = t / dur
        speed = np.clip(1.4 * (1 - u) ** 1.6 + 0.1, 0, 1.3)  # fast off the mark, easing out
    e = speed * fl * np.clip(grit, 0.2, 2.0) * np.clip(t / 0.01, 0, 1) * np.clip((dur - t) / 0.03, 0, 1)
    return x * e * v * 0.06


def tap(v):
    n = int(SR * 0.06)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 1200, 5000) * np.exp(-t / 0.006)
    x += 0.4 * np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.01)
    return x * v * 0.12


def hush(dur, v):
    n = int(SR * dur)
    t = np.arange(n) / SR
    u = t / dur
    x = bp(rng.standard_normal(n), 500, 6000)
    e = np.sin(np.pi * u) ** 1.5
    return x * e * v * 0.05


# ------------------------------------------------------------------ score

chords = cues["chords"]
beat = 60.0 / cues["bpm"]
for i, c in enumerate(chords):
    t0 = c["t"]
    t1 = chords[i + 1]["t"] if i + 1 < len(chords) else DUR - 0.2
    last = i == len(chords) - 1
    place(pad_chord(c["root"], c["tones"], t1 - t0 + (0.0 if not last else 0), v=1.15 if last else 1.0), t0, pan=0.0)
    place(bass(c["root"] + (12 if c["root"] < 40 else 0), min(t1 - t0, 3.0), v=1.2 if last else 1.0), t0, pan=0.0)
    if c["beat"] == 16:
        # the coda: the pen's big gesture gets a soft rolled chord
        for j, iv in enumerate(c["tones"]):
            place(felt_piano(c["root"] + 12 + iv, 1.6, 0.42), t0 + 0.03 * j, pan=-0.25 + 0.12 * j)
    if last:
        # the final chord on the piano too, rolled like a hand would
        for j, iv in enumerate([0, 7, 12, 16, 19, 26]):
            place(felt_piano(c["root"] + 12 + iv, 3.2, 0.5), t0 + 0.018 * j, pan=-0.3 + 0.12 * j)

for q in cues["cues"]:
    k, t, v = q["kind"], q["t"], q.get("v", 1)
    if k == "rastrum":
        # five nibs: five slightly different scratches, a hair apart
        for j in range(5):
            place(scratch(q["dur"] + 0.05, v * 1.7, lo=1800 + 260 * j, hi=6200 + 300 * j, flutter=38 + 5 * j), t + 0.004 * j, pan=-0.5 + 0.25 * j, dry=True)
    elif k == "scratch":
        place(scratch(q["dur"], v * 1.6, lo=1500, hi=5500), t, pan=-0.35, dry=True)
    elif k == "pen":
        place(scratch(q["dur"], v * 2.2, lo=900, hi=4200, flutter=31), t, pan=0.1, dry=True)
    elif k == "tap":
        place(tap(v), t - 0.004, pan=0.0, dry=True)
    elif k == "note":
        pan = np.clip((q["midi"] - 76) / 18, -0.5, 0.5)
        place(felt_piano(q["midi"], q["dur"] * 0.92, v), t, pan=pan)
        if q.get("spark"):
            place(celesta(q["midi"] + 12, 0.9), t, pan=pan)
    elif k == "drop":
        pan = np.clip((q["midi"] - 88) / 14, -0.7, 0.7)
        place(music_box(q["midi"] - 12, v), t, pan=pan)
        place(tap(0.25), t, pan=pan, dry=True)
    elif k == "lift":
        place(hush(q["dur"] + 0.3, v), t, pan=0.0, dry=True)
    elif k == "spark":
        pan = {"P": -0.35, "h": 0.0, "E": 0.35}[q["id"]]
        place(celesta(q["midi"], v, decay=3.2 if q["id"] == "E" else 2.2), t, pan=pan)
        place(felt_piano(q["midi"], 0.6 if q["id"] != "E" else 3.0, 0.55 * v), t, pan=pan)

# ------------------------------------------------------------------ room

ir_n = int(SR * 1.8)
ti = np.arange(ir_n) / SR
irL = lp(rng.standard_normal(ir_n), 5200) * np.exp(-ti / 0.42)
irR = lp(rng.standard_normal(ir_n), 5200) * np.exp(-ti / 0.42)
irL[: int(0.012 * SR)] = 0
irR[: int(0.016 * SR)] = 0
irL /= np.sqrt((irL ** 2).sum())
irR /= np.sqrt((irR ** 2).sum())
wetL = fftconvolve(L, irL)[:N]
wetR = fftconvolve(R, irR)[:N]
dwetL = fftconvolve(L_dry_only, irL)[:N]
dwetR = fftconvolve(R_dry_only, irR)[:N]
mixL = L + 0.32 * wetL + L_dry_only + 0.08 * dwetL
mixR = R + 0.32 * wetR + R_dry_only + 0.08 * dwetR
x = np.stack([mixL, mixR], 1)
x = hp(x.T, 28).T
# gentle fade at the very end
fade = int(SR * 0.6)
x[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2


# ------------------------------------------------------------------ loudness

def write(path, y):
    y16 = np.clip(y, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y16 * 32767).astype(np.int16).tobytes())


def measure(y):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "m.wav")
        write(p, y)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
        txt = r.stderr[r.stderr.rfind("Summary:"):]
        lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", txt).group(1))
        tp = float(re.search(r"Peak:\s+(-?[\d.inf]+) dBFS", txt).group(1))
        return lufs, tp


def soft_limit(y, ceiling):
    a = np.abs(y)
    over = a > ceiling * 0.8
    y2 = y.copy()
    knee = ceiling * 0.8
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
