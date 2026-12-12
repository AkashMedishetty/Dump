#!/usr/bin/env python3
"""Score for film 4 v2, One of two thousand (own ending at 44 s; installation unfolds at 8.6 s): crowd bed, the dot drops (8.4 s), chapters DRAW 14 · FLOW 20 · PLAY 26 ·
SHARE 32, outcome 40, v6 at 44. 120 BPM. Usage: python3 crowd_score.py out.wav v6_sound.wav"""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, pad, riser, sub, swoosh, tt  # noqa: E402
from synth2 import chime, duck, mallet, midbass, noise_band, pop  # noqa: E402
DUR, B = 52.0, 0.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E2, G2, A2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, 261.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []
def groove(t0, t1, g=1.0):
    k = int(round(t0 / B))
    while k * B < t1 - 1e-6:
        t = k * B; ch = int(t // 2) % 4
        A(kick(), t, 0, 0.6 * g); kicks.append(t)
        A(hat(0.008), t + B / 2, 0.3, 0.07 * g)
        if k % 2: A(clap(), t, 0, 0.15 * g)
        A(midbass(ROOT[ch] * 2, 0.22), t + B / 2, 0, 0.2 * g)
        k += 1
# the crowd: a murmur that swells as people arrive
mur = noise_band(44.0, 250, 2600, 1.4)
env = np.interp(np.arange(len(mur)) / SR, [0, 8, 14, 26, 32, 40, 44], [0.5, 0.5, 0.8, 1.0, 1.0, 0.7, 0.3])
A(mur * env, 0, 0, 0.05)
for j in range(80):  # footsteps
    A(noise_band(0.03, 600, 4000, 0.3), 0.2 + j * 0.1 + (j % 3) * 0.013, 0.6 * np.sin(j * 1.3), 0.025)
for t0 in range(0, 8, 2):
    A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.4, 0.6), t0, 0, 0.1)
A(riser(1.6), 6.8, 0, 0.08)
# the installation switches on: the petals unfold, the ring lights
A(swoosh(1.4, 300, 3000, 2), 8.4, 0, 0.06)
A(sub(41.2, 1.2), 8.6, 0, 0.35)
A(pad([E3, B3, 329.63, 392.0, 493.88], 3.0, 0.5, 1.0), 8.6, 0, 0.16)
for k in range(4): A(mallet([659.25, 783.99, 987.77, 1318.5][k], 0.8), 8.7 + k * 0.18, 0.3 * (-1) ** k, 0.07)
A(noise_band(1.6, 300, 3000, 1.2), 9.4, 0, 0.05)
A(chime(783.99, 1.4), 9.5, 0.2, 0.05)
groove(10.0, 40.0)
for t0 in range(10, 40, 2):
    A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.09)
for t0 in (14, 20, 26, 32):
    A(hit(), t0, 0, 0.3)
for j in range(24):  # PLAY: tiles light under feet
    A(blip(1400 + 200 * (j % 6), 0.05), 26.2 + j * 0.24, 0.5 * np.sin(j), 0.04)
for j in range(8):  # SHARE: the mark forms
    A(mallet([659.25, 783.99, 987.77, 1174.66][j % 4], 0.6), 32.5 + j * 0.5, 0.3 * (-1) ** j, 0.07)
A(riser(3.0), 36.0, 0, 0.08)
A(pad([E3, B3, 329.63, 392.0, 493.88], 4.2, 0.4, 0.8), 40.0, 0, 0.2)
A(chime(987.77, 1.4), 41.6, 0.2, 0.05)
# its own ending: the mark the crowd made becomes the lockup
A(pad([E3, B3, 329.63, 392.0, 493.88], 7.5, 0.5, 1.5), 44.0, 0, 0.18)
A(noise_band(2.0, 250, 2600, 1.4) * np.linspace(1, 0, int(2.0 * SR)), 44.0, 0, 0.04)
A(pop(1100), 45.7, 0, 0.09); A(mallet(987.77, 1.2), 45.75, 0, 0.08)
A(sub(41.2, 1.6), 44.4, 0, 0.18)
if False:
    with wave.open(sys.argv[2]) as w:
        v6 = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(float) / 32767
    s0 = int(44.0 * SR); n = min(len(v6), m.n - s0); m.out[s0:s0 + n] += v6[:n] * 0.55
m.out[: int(44 * SR)] *= duck(int(44 * SR), kicks, 0.28, 0.12)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.01, 0, 1) * np.clip((DUR - x) / 0.5, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
