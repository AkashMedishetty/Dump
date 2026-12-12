#!/usr/bin/env python3
"""PurpleHat launch film score ("Full stop."), 30 s, 120 BPM, 48 kHz stereo, all made in code.
Usage: python3 launch_score.py out.wav [drive_db]"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, beep, clap, hat, hit, kick, lp, pad, riser, rng, snare, sub, swoosh  # noqa: E402
from synth2 import (bell, buzz, chime, clank, clunk, crackle, duck, flaps, hum, jet, mallet, midbass, motor, noise_band, pop,  # noqa: E402
                    scribble, stab, whoop)

m = Mix(30.0)
A = m.add
B = 0.5
E4, G4, B4, D5, E5, Fs5, G5 = 329.63, 392.0, 493.88, 587.33, 659.25, 739.99, 783.99
CH = [(164.81, 196.0, 246.94), (130.81, 164.81, 196.0), (196.0, 246.94, 293.66), (146.83, 185.0, 220.0)]  # Em C G D
ROOT = [82.41, 65.41, 98.0, 73.42]
HOOK = [(0, E5), (0.375, G5), (0.75, B4), (1.25, D5)]

# ---- HOOK 0-3: the dot wakes, escapes, knocks the logo over, lands as a full stop
A(mallet(E5 * 2), 0.25, 0.3, 0.1)
A(mallet(E5 * 2), 0.5, 0.3, 0.1)
A(whoop(0.24, 260, 1100), 0.52, 0.2, 0.2)
for k, (t, f) in enumerate([(1.0, E4), (1.25, G4), (1.5, B4), (1.75, D5)]):
    A(mallet(f), t, 0.4 - k * 0.25, 0.32)
    A(pop(700 + 120 * k), t, 0.4 - k * 0.25, 0.14)
    A(noise_band(0.5, 300, 2600), t + 0.02, -0.3 + k * 0.2, 0.1)
A(sub(41.2, 0.6), 2.15, 0, 0.35)
A(chime(1318.5, 0.6), 2.15, -0.2, 0.08)
A(swoosh(0.8, 500, 3500, 3), 2.0, 0, 0.14)
A(pop(1500), 2.85, 0, 0.16)
A(pad([164.81, 196.0, 246.94, 293.66, 369.99], 3.2, 1.6, 0.4), 0.0, 0, 0.3)
A(riser(1.0), 2.0, 0, 0.2)

# ---- GROOVE 3-23: ten worlds, one bar each
beats = [3.0 + k * B for k in range(40)]
x = np.arange(m.n) / SR
for k, t in enumerate(beats):
    b = (k // 4) % 4
    A(kick(), t, 0, 0.85)
    if k % 2 == 1:
        A(clap(), t, 0.1, 0.3)
    for q in range(4):
        A(hat(0.012 if q % 2 == 0 else 0.03), t + q * B / 4, 0.3 if q % 2 else -0.3, 0.028 if q % 2 == 0 else 0.045)
    A(midbass(ROOT[b]), t + B / 2, 0, 0.24)
    A(sub(ROOT[b] / 2, 0.3), t, 0, 0.2)
    A(stab(CH[b]), t + B / 2, -0.2, 0.2)
for bar in range(10):
    t0 = 3.0 + bar * 2.0
    for dt, f in HOOK:
        A(mallet(f * (1 if bar % 2 == 0 else 1.1224)), t0 + dt, 0.35, 0.07)
    A(swoosh(0.3, 900, 6000, 3), t0 - 0.24, 0, 0.18)  # the portal
    A(pop(1200), t0, 0, 0.06)
padbed = np.zeros(m.n)
for bar in range(10):
    s = int((3.0 + bar * 2) * SR)
    p = pad(list(CH[bar % 4]), 2.1, 0.05, 0.1)
    padbed[s : s + len(p)] += p[: m.n - s]
padbed *= duck(m.n, beats, 0.75, 0.13)
m.out[:, 0] += padbed * 0.32
m.out[:, 1] += padbed * 0.32

# ---- each world's own sound
W = lambda i, t: 3.0 + 2.0 * i + t  # noqa: E731
A(scribble(0.7), W(0, 0.3), -0.2, 0.08); A(pop(500), W(0, 1.0), 0, 0.2)
for j in range(3): A(pop(1600 + 200 * j), W(0, 1.38 + 0.06 * j), 0.4, 0.08)
A(pop(2200), W(1, 0.95), 0.3, 0.2); A(chime(2637, 0.25), W(1, 0.98), 0.3, 0.05)
for j in range(9): A(hat(0.006), W(1, 1.46 + 0.035 * j), -0.3, 0.08)
A(noise_band(0.5, 200, 1500), W(2, 0.12), 0, 0.12); A(buzz(0.16), W(2, 0.82), 0, 0.05)
A(noise_band(0.9, 400, 3000, 1.2), W(2, 1.0), 0, 0.09); A(pop(400), W(2, 1.2), 0, 0.2); A(crackle(0.7), W(2, 1.22), 0, 0.05)
A(hum(1.7, 60), W(3, 0.3), 0, 0.03); A(swoosh(0.4, 2000, 8000, 2), W(3, 0.48), 0, 0.08)
for j, f in enumerate([E5, G5, B4 * 2]): A(mallet(f), W(3, 0.8 + 0.08 * j), 0.3 * (j - 1), 0.06)
A(noise_band(0.5, 800, 5000), W(3, 1.35), 0, 0.12)
A(clank(640), W(4, 0.3), 0, 0.06)
for j, h in enumerate([0.58, 0.72, 0.86, 1.0, 1.14]): A(clunk(), W(4, h), -0.6 + 0.3 * j, 0.16)
for j in range(16): A(hat(0.004), W(5, 0.6 + j * 0.0625), 0.2, 0.05)
for j, u in enumerate([0.34, 0.46, 0.78, 0.7, 1.0]): A(chime(1760 + 110 * j, 0.15), W(5, 0.6 + 0.98 * u), 0.3, 0.03)
A(beep(1000, 0.18), W(5, 1.58), 0, 0.08)
A(motor(0.48), W(6, 0.3), 0, 0.06); A(pop(300), W(6, 0.72), 0, 0.2)
A(beep(2200, 0.08), W(6, 1.1), 0.2, 0.05); A(beep(2900, 0.08), W(6, 1.2), 0.2, 0.05); A(chime(1567.98, 0.3), W(6, 1.42), 0, 0.06)
A(jet(0.9), W(7, 0.45), 0, 0.14); A(chime(659.25, 0.5), W(7, 1.3), 0, 0.05); A(chime(523.25, 0.6), W(7, 1.45), 0, 0.05)
for j, f in enumerate([0.5, 0.78, 1.06, 1.34]): A(flaps(10), W(8, f), 0.2 * (j - 1.5), 0.1)
A(clunk(), W(8, 1.0), 0, 0.12); A(pop(350), W(8, 1.3), -0.6, 0.22); A(pop(330), W(8, 1.31), 0.6, 0.22); A(crackle(0.8), W(8, 1.32), 0, 0.06)
A(bell(880, 2.0), W(9, 0.55), -0.2, 0.05)
for j in range(12): A(mallet(E5 * 2 * (1 + 0.06 * (j % 4))), W(9, 0.55 + j * 0.058), 0.3, 0.02)

# ---- MONTAGE 23-25.5: four to the floor, a shutter on every cut, snare roll into home
for k in range(5):
    A(kick(), 23.0 + k * B, 0, 0.95)
for j in range(10):
    t = 23.0 + j * 0.25
    A(hat(0.005), t, 0.4 * (-1) ** j, 0.12); A(swoosh(0.16, 1500, 7000, 2), t - 0.08, 0, 0.1)
    A(midbass(ROOT[0] if j < 6 else ROOT[3], 0.2), t, 0, 0.2)
A(riser(1.5), 24.0, 0, 0.22)
for j in range(12):
    A(snare(), 24.75 + (j * 0.0625 if j < 8 else 0.5 + (j - 8) * 0.03125), 0, 0.06 + 0.012 * j)

# ---- HOME 25.5-30: the v6 reveal's sounds on the retimed clock (tv = 1.2 + 1.25 * lt)
H = lambda tv: 25.5 + max(0.0, (tv - 1.2) / 1.25)  # noqa: E731
A(hit(), 25.5, 0, 0.55)
A(swoosh(0.8, 300, 2400, 3), H(1.85), 0.3, 0.3); A(chime(1318.51, 0.25), H(2.1), 0.4, 0.05); A(chime(1046.5, 0.7), H(2.62), -0.2, 0.1)
A(swoosh(0.7, 600, 3500, 3), H(3.0), 0, 0.28); A(sub(60, 0.4), H(3.55), 0, 0.24); A(swoosh(0.5, 800, 4000, 3), H(3.6), -0.4, 0.16)
A(pad([98.0, 146.83, 196.0, 246.94, 293.66], 4.5, 0.6, 1.5), H(3.9), 0, 0.5)
A(noise_band(0.8, 2500, 6000), H(3.95), 0, 0.12)
for i in range(15): A(hat(0.006), H(4.05) + i * 0.04, -0.7 + i * 0.1, 0.05)
A(pop(2093), H(4.9), 0.6, 0.08); A(chime(1567.98, 0.5), H(5.2), 0.2, 0.2); A(swoosh(0.6, 2500, 7000, 2), H(5.1), 0.3, 0.08)

# ---- room tone, master
air = np.repeat(lp(rng.standard_normal(m.n // 8), 700), 8)[: m.n]
m.out[:, 0] += air * 0.015
m.out[:, 1] += np.roll(air, 999) * 0.015
out = m.out
drive = 10 ** ((float(sys.argv[2]) if len(sys.argv) > 2 else 0.0) / 20)
out *= 1.35 * drive / np.abs(out).max()
knee = 0.7
o = np.abs(out) > knee
out[o] = np.sign(out[o]) * (knee + (1 - knee) * np.tanh((np.abs(out[o]) - knee) / (1 - knee)))
out[1:-1] = 0.15 * out[:-2] + 0.7 * out[1:-1] + 0.15 * out[2:]
out *= 0.84 / np.abs(out).max()
out *= (np.clip(x / 0.005, 0, 1) * np.clip((30.0 - x) / 0.25, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((out * 32767).astype("<i2").tobytes())
print(f"wrote {sys.argv[1]}: {m.n / SR:.3f} s")
