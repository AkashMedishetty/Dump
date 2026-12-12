#!/usr/bin/env python3
"""Score for film 3, A venue that grows: 120 BPM, R3-style precision. Problem 0–6 (cards flutter), collapse into the dot
6–7.6, floor 10, halls 14, seats 18, foyer 22, delegate 26–32 (a chime per stop), outcome 32, ending 37.5."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, pad, riser, sub, swoosh, tt  # noqa: E402
from synth2 import chime, clunk, duck, mallet, midbass, noise_band, pop, stab  # noqa: E402
DUR, B = 45.5, 0.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E2, G2, A2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, 261.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []
def groove(t0, t1, g=1.0):
    k = int(round(t0 / B))
    while k * B < t1 - 1e-6:
        t = k * B; ch = int(t // 2) % 4
        A(kick(), t, 0, 0.58 * g); kicks.append(t); A(hat(0.006), t + B / 2, 0.3, 0.07 * g)
        if k % 2: A(clap(), t, 0, 0.14 * g)
        A(midbass(ROOT[ch] * 2, 0.22), t + B / 2, 0, 0.19 * g)
        if k % 4 == 2: A(stab([f * 2 for f in CH[ch][:3]], 0.15), t + B / 2, 0.3, 0.05 * g)
        k += 1
for i in range(12): A(noise_band(0.3, 2000, 8000, 1.2), 0.2 + i * 0.18, 0.5 * np.sin(i), 0.04)
for j in range(12): A(blip(1300 + 200 * (j % 5), 0.05), 0.3 + j * 0.45, 0.4 * (-1) ** j, 0.035)
A(pad([E3, 174.61, B3, 277.18], 5.6, 1.0, 0.4), 0, 0, 0.11)
A(swoosh(1.2, 4000, 600, 2)[::-1].copy(), 5.6, 0, 0.05)
A(sub(41.2, 1.0), 7.4, 0, 0.32); A(pop(900), 7.45, 0, 0.11)
A(pad([E3, B3, 329.63, 392.0], 2.6, 0.3, 0.6), 7.4, 0, 0.15)
groove(10.0, 37.5)
for t0 in range(10, 37, 2): A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.08)
for t0 in (10, 14, 18, 22, 26): A(hit(), t0, 0, 0.26)
for j in range(24): A(noise_band(0.03, 500, 3000, 0.3), 10.1 + j * 0.13, 0.5 * np.sin(j), 0.04)  # tiles rise
A(noise_band(1.6, 200, 1500, 1.0), 14.0, 0, 0.05)  # walls extrude
for j in range(21): A(blip(1900, 0.02), 18.0 + j * 0.12, 0.4 * np.sin(j), 0.03)  # seats pop
for j in range(10): A(clunk(), 22.0 + j * 0.25, 0.4 * (-1) ** j, 0.05)  # desks, signs, posters
for j, tm in enumerate((26.4, 27.4, 29.0, 30.3, 31.6)):
    A(mallet([659.25, 783.99, 987.77, 1174.66, 1318.5][j], 0.8), tm, 0.2 * (-1) ** j, 0.08); A(pop(1000 + 120 * j), tm, 0, 0.06)
A(riser(3.0), 34.5, 0, 0.07)
A(pad([E3, B3, 329.63, 392.0, 493.88], 8.0, 0.6, 1.6), 37.5, 0, 0.18)
for j in range(6): A(blip(1600 + 50 * j, 0.03), 37.6 + j * 0.2, 0.3, 0.03)  # the plan draws
A(pop(1100), 40.3, 0, 0.09); A(mallet(987.77, 1.3), 40.35, 0, 0.08); A(sub(41.2, 1.5), 40.0, 0, 0.16)
m.out[: int(37.5 * SR)] *= duck(int(37.5 * SR), kicks, 0.28, 0.12)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.01, 0, 1) * np.clip((DUR - x) / 0.8, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
