#!/usr/bin/env python3
"""Score for film 12: a heartbeat on the dot (0–5), a slowly building bed as it grows (5–30) with a soft pluck for
each branch (11–17.4), the bloom (28.6) as a cascade of bells, the pull-back swell, ending 37.5."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, hat, kick, pad, riser, sub, tt  # noqa: E402
from synth2 import chime, duck, mallet, noise_band, pop  # noqa: E402
DUR = 45.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E3, G3, B3, D4, C3, A2, Fs4 = 164.81, 196.0, 246.94, 293.66, 130.81, 110.0, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (146.83, 185.0, A2 * 2, 261.63)]
PENT = [329.63, 392.0, 440.0, 493.88, 587.33, 659.25, 783.99, 880.0, 987.77]
kicks = []
for t0 in (1.3, 2.3, 3.3, 4.3):  # the dot's pulse
    A(sub(55, 0.35), t0, 0, 0.3); A(sub(55, 0.25), t0 + 0.28, 0, 0.18)
A(pad([E3, B3], 5.0, 1.0, 1.0), 0, 0, 0.08)
for t0 in np.arange(5.0, 37.5, 2.5):
    g = 0.06 + 0.1 * min(1, (t0 - 5) / 20)
    A(pad(list(CH[int((t0 - 5) // 2.5) % 4]), 2.9, 0.5, 0.8), t0, 0, g)
for i in range(8): A(mallet(PENT[i], 1.0), 11.0 + i * 0.8, 0.4 * (-1) ** i, 0.07)
k = 0
while 10 + k * 0.625 < 34:
    t = 10 + k * 0.625; A(kick(), t, 0, 0.35 * min(1, (t - 10) / 8)); kicks.append(t); A(hat(0.005), t + 0.31, 0.3, 0.035); k += 1
A(riser(3.0), 25.6, 0, 0.06)
rng = np.random.default_rng(2)
for j in range(36): A(chime(PENT[rng.integers(0, 9)] * 2, 1.2), 28.6 + j * 0.13 + rng.random() * 0.05, rng.uniform(-0.6, 0.6), 0.025)
A(pad([E3, B3, 329.63, 392.0, 493.88], 5.0, 0.6, 1.2), 32.5, 0, 0.18)
A(pad([E3, B3, 329.63, 392.0, 493.88], 8.0, 0.6, 1.8), 37.5, 0, 0.17)
A(pop(1100), 39.4, 0, 0.09); A(mallet(987.77, 1.3), 39.45, 0, 0.08); A(sub(41.2, 1.5), 39.2, 0, 0.16)
m.out[: int(37.5 * SR)] *= duck(int(37.5 * SR), kicks, 0.2, 0.14)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.3, 0, 1) * np.clip((DUR - x) / 1.2, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
