#!/usr/bin/env python3
"""Score for film 5, The day, repainted: warm and human, 96 BPM. Problem 0–4.5 (a thin, grey bed), colour floods at
4.5, four moments every 5.5 s from 8.5, the gallery 30.5, ending 37.5 (the lockup is painted). Brush whispers on strokes."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, hat, kick, pad, riser, sub, swoosh, tt  # noqa: E402
from synth2 import chime, duck, mallet, midbass, noise_band, pop  # noqa: E402
DUR, B = 45.5, 0.625
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E3, G3, B3, D4, C3, A2, Fs4 = 164.81, 196.0, 246.94, 293.66, 130.81, 110.0, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (146.83, 185.0, A2 * 2, 261.63)]
ARP = [[329.63, 392.0, 493.88, 587.33], [261.63, 329.63, 392.0, 493.88], [392.0, 493.88, 587.33, 739.99], [293.66, 369.99, 440.0, 523.25]]
ROOT = [82.41, 65.41, 98.0, 73.42]
kicks = []
def brush(t, d=0.6, g=0.03, pan=0.0): A(noise_band(d, 1500, 7000, 1.6), t, pan, g)
A(pad([E3, B3, D4], 4.6, 1.0, 0.6), 0, 0, 0.12)
for j in range(10): brush(0.2 + j * 0.42, 0.4, 0.02, 0.4 * np.sin(j))
A(swoosh(0.9, 400, 5000, 2), 4.0, 0, 0.05)
A(sub(41.2, 1.0), 4.5, 0, 0.3); A(chime(659.25 * 2, 1.2), 4.55, 0.1, 0.05)
t0 = 4.5
while t0 < 30.5:
    ch = int((t0 - 4.5) // 2.5) % 4
    A(pad(list(CH[ch]), 2.8, 0.3, 0.6), t0, 0, 0.14)
    for j in range(8): A(mallet(ARP[ch][j % 4], 0.5), t0 + j * B / 2, 0.4 * (-1) ** j, 0.06 if t0 > 8 else 0.04)
    t0 += 2.5
k = int(8.5 / B)
while k * B < 30.5:
    t = k * B; ch = int((t - 4.5) // 2.5) % 4
    A(kick(), t, 0, 0.42); kicks.append(t); A(hat(0.006), t + B / 2, 0.3, 0.05)
    A(midbass(ROOT[ch] * 2, 0.3), t + B / 2, 0, 0.16)
    k += 1
for j, tm in enumerate((8.5, 14, 19.5, 25)):
    A(sub(55, 0.6), tm, 0, 0.18); A(chime([783.99, 987.77, 659.25 * 2, 1174.66][j], 0.9), tm + 0.05, 0.2, 0.05)
    for q in range(14): brush(tm + 0.1 + q * 0.27, 0.5, 0.025, 0.5 * np.sin(q + j))
A(pad([E3, B3, 329.63, 392.0, 493.88], 7.2, 0.6, 1.2), 30.5, 0, 0.17)
for j in range(4): A(noise_band(0.12, 300, 2500, 0.5), 30.6 + j * 0.15, 0.3 * (-1) ** j, 0.07)  # frames on the wall
A(riser(2.0), 35.4, 0, 0.06)
# ending: the lockup is painted, then resolves crisp
A(pad([E3, B3, 329.63, 392.0, 493.88], 7.8, 0.8, 1.5), 37.5, 0, 0.18)
for q in range(16): brush(37.7 + q * 0.21, 0.4, 0.03, 0.5 * np.sin(q))
A(pop(1100), 41.6, 0, 0.09); A(mallet(987.77, 1.4), 41.65, 0, 0.08); A(sub(41.2, 1.5), 41.6, 0, 0.16)
m.out[: int(30.5 * SR)] *= duck(int(30.5 * SR), kicks, 0.22, 0.14)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.02, 0, 1) * np.clip((DUR - x) / 0.8, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
