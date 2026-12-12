#!/usr/bin/env python3
"""Score for film 8, One system: Swiss and tight, 120 BPM. Problem 0–6 (a flat loop, the same bar repeated), the dot
drops at 6, chapters MARK 9 · TYPE 14 · COLOUR 19 · GRID 24 · SYSTEM 30, outcome 35, v6 at 37.5."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, pad, riser, sub, swoosh, tt  # noqa: E402
from synth2 import chime, duck, mallet, midbass, noise_band, pop, stab  # noqa: E402
DUR, B = 67.5, 0.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E2, G2, A2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, 261.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []
def groove(t0, t1, g=1.0, stabs=True):
    k = int(round(t0 / B))
    while k * B < t1 - 1e-6:
        t = k * B; ch = int(t // 2) % 4
        A(kick(), t, 0, 0.62 * g); kicks.append(t)
        A(hat(0.006), t + B / 2, 0.3, 0.08 * g); A(hat(0.004), t + B * 0.75, -0.3, 0.04 * g)
        if k % 2: A(clap(), t, 0, 0.16 * g)
        A(midbass(ROOT[ch] * 2, 0.2), t + B / 2, 0, 0.2 * g)
        if stabs and k % 4 == 2: A(stab([f * 2 for f in CH[ch][:3]], 0.14), t + B / 2, 0.3, 0.06 * g)
        k += 1
# problem: the same flat bar, over and over (a grey loop)
for j in range(12):
    A(blip(880, 0.08), j * B, 0, 0.05); A(hat(0.004), j * B + B / 2, 0, 0.04)
A(pad([E3, G3, B3], 5.6, 0.3, 0.3), 0.0, 0, 0.08)
A(riser(1.0), 5.0, 0, 0.08)
# the dot drops and floods
A(swoosh(0.4, 600, 4000, 2), 5.85, 0, 0.05); A(sub(41.2, 0.8), 6.45, 0, 0.35); A(pop(1000), 6.45, 0, 0.12)
A(pad([E3, B3, 329.63, 392.0], 2.6, 0.4, 0.6), 6.5, 0, 0.16)
groove(9.0, 37.0)
groove(41.5, 57.0)
for t0 in list(range(9, 37, 2)) + list(range(41, 57, 2)): A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.08)
for t0 in (9, 14, 19, 24, 30, 33.5, 41.5, 48.5, 52): A(hit(), t0, 0, 0.3)
# MARK: construction ticks (guides, split, corners, rotate, accent)
for tb in (9.0, 9.9, 10.6, 11.3, 12.1, 12.6): A(blip(2000, 0.04), tb, 0.3, 0.05); A(noise_band(0.08, 1000, 6000, 0.4), tb, 0, 0.04)
# TYPE: weights snap on the beats; tracking stretches
for j in range(4): A(pop(600 + 150 * j), 14.0 + j * 0.5, 0, 0.1)
A(swoosh(1.0, 400, 5000, 1.5), 16.4, 0, 0.04)
# COLOUR: cards deal, floods on the eighths
for j in range(4): A(noise_band(0.05, 800, 5000, 0.3), 19.4 + j * 0.25, 0.3 * (-1) ** j, 0.1)
for j in range(4): A(mallet([659.25, 783.99, 987.77, 1174.66][j], 0.4), 22.5 + j * 0.375, 0, 0.08)
# GRID: twelve lines, then six layouts snap
for j in range(12): A(blip(1500 + j * 40, 0.025), 24.0 + j * 0.06, 0.4 * np.sin(j), 0.03)
for j in range(6): A(noise_band(0.04, 1200, 7000, 0.3), 25.0 + j * 0.5, 0.3 * (-1) ** j, 0.1)
# ICONS (30–33.5): six strokes draw
for j in range(6): A(blip(1400 + 120 * j, 0.06), 30.2 + j * 0.18, 0.4 * (-1) ** j, 0.05); A(noise_band(0.5, 2500, 9000, 1.0), 30.2 + j * 0.18, 0, 0.012)
# MOTION (33.5–37): keyframes tick under the mark's animation
for j, tk in enumerate((0.0, 0.5, 1.19, 2.06, 3.06)): A(pop(800 + 140 * j), 33.5 + tk, 0.2, 0.08)
# FINISH (37–41.5): the beat drops out; the light rakes across the foil
A(pad([E3, B3, 329.63, 392.0], 4.8, 0.8, 1.0), 37.0, 0, 0.16)
A(noise_band(4.0, 3000, 12000, 1.5), 37.2, 0, 0.02); A(chime(987.77 * 2, 2.2), 38.6, 0.3, 0.04)
# APPLIED (41.5–48.5): the beat returns; the lanyard sways
A(swoosh(1.0, 400, 4000, 2), 41.3, 0, 0.05)
for j in range(4): A(mallet([659.25, 783.99, 987.77, 1174.66][j], 0.6), 44.0 + j * 0.5, 0.3 * (-1) ** j, 0.06)
# IN THE ROOM (48.5–52): four photos land like prints
for j in range(4): A(noise_band(0.06, 700, 4500, 0.4), 48.65 + j * 0.22, 0.3 * (-1) ** j, 0.1)
# SYSTEM (52–57): the pull-back swells
A(riser(3.5), 52.5, 0, 0.08)
A(pad([E3, B3, 329.63, 392.0, 493.88], 2.8, 0.3, 0.8), 57.0, 0, 0.2)
A(chime(987.77, 1.2), 57.3, 0.2, 0.05)
# film 8's own ending: grid hum, guides tick, the dot rolls, the lockup lands
A(pad([E3, B3, 329.63, 392.0, 493.88], 7.5, 0.6, 1.5), 59.5, 0, 0.18)
for j in range(13): A(blip(1800 + 30 * j, 0.02), 59.5 + j * 0.06, 0.4 * np.sin(j), 0.025)
A(noise_band(1.2, 300, 2500, 1.4), 61.9, 0, 0.04)
A(pop(1200), 63.1, 0, 0.1); A(mallet(987.77, 1.2), 63.15, 0, 0.08)
for j, f_ in enumerate((659.25, 783.99, 987.77)): A(mallet(f_, 0.9), 60.8 + j * 0.35, 0.2 * (-1) ** j, 0.06)
A(sub(41.2, 1.5), 62.8, 0, 0.18)
if False:
    with wave.open(sys.argv[2]) as w:
        v6 = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(float) / 32767
    s0 = int(37.5 * SR); n = min(len(v6), m.n - s0); m.out[s0:s0 + n] += v6[:n] * 0.55
m.out[: int(59.5 * SR)] *= duck(int(59.5 * SR), kicks, 0.28, 0.12)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.01, 0, 1) * np.clip((DUR - x) / 0.5, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
