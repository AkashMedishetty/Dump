#!/usr/bin/env python3
"""PurpleHat showreel score, 30 s cut. 120 BPM, 48 kHz stereo, original and code-made.
Usage: python3 score30.py out.wav [drive_db]
Map (s): 0-2 STANDBY (cue beep 0.1, cue-list roll ticks 0.87-1.77, flood swoosh into 2.0)
2-22 ten cues, one bar each: A (cues 1-5) drums + sub; B (cues 6-10) adds a pluck arp + open hats.
Cue-sheet lines blip as they are called; whooshes on the four proof photos.
22-26 montage: four-on-the-floor, 16th hats, a shutter tick per cut, riser 24-26, snare roll 25-26.
26.0 GO hit + cue beep. 26-29.5 lockup: pad + a soft pulse. 29.5 standby beep (loop)."""
import math
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, beep, blip, clap, hat, hit, kick, lp, pad, pluck, riser, rng, snare, sub, swoosh  # noqa: E402

DUR, BEAT = 30.0, 0.5
m = Mix(DUR)
A = m.add
BASS = [41.2, 41.2, 49.0, 36.71]  # E1 E1 G1 D1, one chord per bar
ARPS = [
    [164.81, 246.94, 329.63, 392.0],
    [164.81, 246.94, 329.63, 392.0],
    [196.0, 293.66, 392.0, 493.88],
    [146.83, 220.0, 293.66, 369.99],
]
PAT = [0, 1, 2, 3, 2, 1, 2, 3, 0, 1, 2, 3, 2, 3, 2, 1]

# ---- STANDBY
A(beep(880, 0.18), 0.10, 0, 0.13)
for i in range(10):
    A(hat(0.003), (26 + i * 3) / 30, 0.25 * (-1) ** i, 0.09)
A(sub(41.2, 0.5), 1.0, 0, 0.16)
A(swoosh(0.8, 300, 2400, 3), 1.25, 0, 0.2)


def cue_bar(t0, b, section):
    root = BASS[b % 4]
    for k in range(4):
        t = t0 + k * BEAT
        if k in (0, 2):
            A(kick(), t, 0, 0.9)
        if k in (1, 3):
            A(clap(), t, 0.1, 0.32)
        A(sub(root, 0.3), t + (0 if k % 2 == 0 else BEAT / 2), 0, 0.26)
        A(hat(0.018), t, -0.25, 0.04)
        A(hat(0.06 if section == "B" else 0.018), t + BEAT / 2, 0.35, 0.06)
    if section == "B":
        arp = ARPS[b % 4]
        for s in range(16):
            A(pluck(arp[PAT[s]]), t0 + s * BEAT / 4, 0.35 * math.sin(s * 1.3), 0.075)
    A(hat(0.004), t0, 0, 0.09)  # the cut
    for i in range(4):  # the cue sheet's four called lines
        A(blip(2400 + 200 * i), t0 + (16 + i * 7.5) / 30, 0.3 * (i - 1.5), 0.035)


for c in range(10):
    cue_bar(2.0 + 2.0 * c, c, "A" if c < 5 else "B")
for after in (2, 4, 6, 8):  # proof photos land 10 frames before the next cue
    A(swoosh(0.5, 700, 5000, 2), (60 + after * 60 - 10) / 30 - 0.3, 0.4 if after % 4 else -0.4, 0.34)

# ---- MONTAGE 22-26
for k in range(8):
    t = 22.0 + k * BEAT
    root = 41.2 if k < 4 else 36.71
    A(kick(), t, 0, 0.95)
    if k in (1, 3, 5):
        A(clap(), t, 0.1, 0.34)
    for h in range(2):
        A(sub(root, 0.22), t + h * BEAT / 2, 0, 0.24)
    for q in range(4):
        A(hat(0.012), t + q * BEAT / 4, 0.3 if q % 2 else -0.3, 0.05 if q % 2 else 0.035)
    arp = ARPS[0] if k < 4 else ARPS[3]
    for s in range(4):
        A(pluck(arp[PAT[(k * 4 + s) % 16]]), t + s * BEAT / 4, 0.35 * math.sin(s * 1.3), 0.075)
for j in range(16):  # one shutter tick per cut
    A(hat(0.005), 22.0 + j * 0.25, 0.4 * (-1) ** j, 0.08)
A(riser(2.0), 24.0, 0, 0.26)
for j in range(12):  # snare roll: sixteenths, then thirty-seconds
    t = 25.0 + (j * 0.125 if j < 4 else 0.5 + (j - 4) * 0.0625)
    A(snare(), t, 0, 0.08 + 0.02 * j)

# ---- GO 26.0
A(hit(), 26.0, 0, 0.85)
A(beep(1000, 0.3), 26.0, 0, 0.12)
A(pad([164.81, 196.0, 246.94, 293.66, 369.99], 3.6), 26.2, 0, 0.5)
for t in (27.0, 28.0):
    A(kick(), t, 0, 0.45)
    A(sub(41.2, 0.4), t, 0, 0.18)
for j in range(12):
    A(hat(0.02), 26.5 + j * 0.25, 0.3 * (-1) ** j, 0.03)

# ---- room tone throughout, so the loop seam is never digital silence
air = np.repeat(lp(rng.standard_normal(m.n // 8), 700), 8)[: m.n]
m.out[:, 0] += air * 0.02
m.out[:, 1] += np.roll(air, 999) * 0.02

# ---- master: tail, drive into a soft limiter, peak to about -1.5 dBFS, edge fades
x = np.arange(m.n) / SR
m.out *= np.clip((29.4 - x) / 0.6, 0.12, 1)[:, None]
A(beep(880, 0.18), 29.5, 0, 0.1)  # standby again: the loop point
out = m.out
drive = 10 ** ((float(sys.argv[2]) if len(sys.argv) > 2 else 0.0) / 20)
out *= 1.35 * drive / np.abs(out).max()
knee = 0.7
over = np.abs(out) > knee
out[over] = np.sign(out[over]) * (knee + (1 - knee) * np.tanh((np.abs(out[over]) - knee) / (1 - knee)))
out[1:-1] = 0.15 * out[:-2] + 0.7 * out[1:-1] + 0.15 * out[2:]  # tame near-Nyquist energy
out *= 0.84 / np.abs(out).max()
out *= (np.clip(x / 0.01, 0, 1) * np.clip((DUR - x) / 0.02, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes((out * 32767).astype("<i2").tobytes())
print(f"wrote {sys.argv[1]}: {m.n / SR:.3f} s, peak {20 * np.log10(np.abs(out).max()):.2f} dBFS")
