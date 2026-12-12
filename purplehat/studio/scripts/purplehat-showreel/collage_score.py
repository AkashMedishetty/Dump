#!/usr/bin/env python3
"""Score for film 9, One studio: paper and tape foley over a 120 BPM beat. Problem 0–5 (scraps flutter, out of sync),
ONE STUDIO at 5.4 (it snaps into time), services every 3 s from 9, outcome 33, ending 37.5 (the strip rips, tape)."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, clap, hat, hit, kick, pad, riser, sub, swoosh, tt  # noqa: E402
from synth2 import chime, duck, mallet, midbass, noise_band, pop, stab  # noqa: E402
DUR, B = 45.5, 0.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E2, G2, A2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, 261.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []
def paper(t, g=0.1, pan=0.0): A(noise_band(0.09, 800, 6000, 0.5), t, pan, g); A(noise_band(0.25, 2500, 9000, 1.2), t - 0.2, pan, g * 0.3)
def tape(t, g=0.08): A(noise_band(0.18, 1500, 8000, 0.4) * np.linspace(1, 0.2, int(0.18 * SR)), t, 0.2, g)
def groove(t0, t1, g=1.0):
    k = int(round(t0 / B))
    while k * B < t1 - 1e-6:
        t = k * B; ch = int(t // 2) % 4
        A(kick(), t, 0, 0.58 * g); kicks.append(t)
        A(hat(0.007), t + B / 2, 0.3, 0.07 * g)
        if k % 2: A(clap(), t, 0, 0.15 * g)
        A(midbass(ROOT[ch] * 2, 0.22), t + B / 2, 0, 0.19 * g)
        if k % 4 == 2: A(stab([f * 2 for f in CH[ch][:3]], 0.15), t + B / 2, 0.3, 0.05 * g)
        k += 1
for i in range(6): paper(0.3 + i * 0.35 + 0.1, 0.12, 0.5 * np.sin(i))
for j in range(9): A(hat(0.005), 0.2 + j * 0.53, 0.3 * (-1) ** j, 0.04)  # out of time on purpose
A(pad([E3, 174.61, B3, 277.18], 4.8, 0.8, 0.4), 0.0, 0, 0.1)
A(swoosh(0.8, 600, 6000, 2), 4.8, 0, 0.06)
A(hit(), 5.4, 0, 0.4); tape(5.9); tape(6.1)
A(pad([E3, B3, 329.63, 392.0], 3.4, 0.3, 0.6), 5.6, 0, 0.16)
groove(9.0, 37.5)
for t0 in range(9, 37, 2): A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.08)
for j in range(8):
    t0 = 9 + j * 3
    paper(t0 + 0.1, 0.13, 0.3 * (-1) ** j); tape(t0 + 0.55)
    A(mallet([659.25, 783.99, 987.77, 1174.66, 987.77, 783.99, 880.0, 1318.5][j], 0.5), t0 + 0.15, 0, 0.07)
for j in range(8): paper(33 + j * 0.08, 0.06, 0.4 * np.sin(j))
A(riser(2.0), 35.5, 0, 0.07)
# the ending: the strip rips away, the lockup is taped down
A(noise_band(1.1, 400, 7000, 0.8) * np.linspace(0.3, 1, int(1.1 * SR)) ** 0.5, 37.6, 0, 0.12)
A(pad([E3, B3, 329.63, 392.0, 493.88], 7.5, 0.6, 1.5), 38.2, 0, 0.18)
A(pop(1100), 39.6, 0, 0.09); A(mallet(987.77, 1.2), 39.65, 0, 0.08)
tape(40.1, 0.1); tape(40.25, 0.1)
A(sub(41.2, 1.5), 38.5, 0, 0.18)
m.out[: int(37.5 * SR)] *= duck(int(37.5 * SR), kicks, 0.28, 0.12)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.01, 0, 1) * np.clip((DUR - x) / 0.8, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
