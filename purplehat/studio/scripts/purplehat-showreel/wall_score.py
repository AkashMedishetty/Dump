#!/usr/bin/env python3
"""Score for film 10, The wall that listens: night plaza ambience, a projector fan; MAPPING 5 (glassy line blips),
FLUID 9 (a deep pour + low groove), GROWTH 15 (organic crackle, rising pads), SWARM 21 (granular shimmer, the word
lands at ~24), TOUCH 27 (a tap → a sub drop + ripple per tap), MARK 33, projector cuts 37, ending 37.5."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, lp, pad, riser, rng, sub, swoosh, tt  # noqa: E402
from synth2 import chime, clunk, duck, mallet, midbass, motor, noise_band, pop, stab  # noqa: E402
DUR, B = 45.5, 0.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E2, G2, A2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, 261.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []
amb = lp(rng.standard_normal(m.n), 500); m.out[:, 0] += amb * 0.04; m.out[:, 1] += np.roll(amb, 7000) * 0.04
A(noise_band(32.0, 120, 260, 1.0), 5.0, 0.3, 0.025)  # projector fan
A(pad([E3, B3], 5.0, 2.0, 1.0), 0, 0, 0.08)
A(clunk(), 5.0, 0.3, 0.12); A(sub(41.2, 1.0), 5.0, 0, 0.2)
for k in range(40): A(blip(1500 + 90 * (k % 9), 0.03), 5.2 + k * 0.08, 0.5 * np.sin(k), 0.025)
A(pad([E3, G3, B3, D4], 4.0, 0.8, 0.8), 5.0, 0, 0.1)
A(noise_band(5.5, 150, 1400, 1.4) * np.clip(tt(5.5) / 0.5, 0, 1), 9.2, 0, 0.06)  # the pour
A(sub(36.7, 2.5), 9.0, 0, 0.25)
def groove(t0, t1, g=1.0):
    k = int(round(t0 / B))
    while k * B < t1 - 1e-6:
        t = k * B; ch = int(t // 2) % 4
        A(kick(), t, 0, 0.58 * g); kicks.append(t); A(hat(0.007), t + B / 2, 0.3, 0.07 * g)
        if k % 2: A(clap(), t, 0, 0.14 * g)
        A(midbass(ROOT[ch] * 2, 0.22), t + B / 2, 0, 0.2 * g)
        if k % 4 == 2: A(stab([f * 2 for f in CH[ch][:3]], 0.15), t + B / 2, 0.3, 0.05 * g)
        k += 1
groove(11.0, 33.0)
for t0 in range(11, 33, 2): A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.08)
for k in range(60): A(noise_band(0.02, 2500, 9000, 0.2), 15.0 + k * 0.09 + (k % 4) * 0.01, 0.6 * np.sin(k * 1.7), 0.03)  # growth crackle
A(riser(3.0), 18.0, 0, 0.05)
A(noise_band(5.5, 4000, 12000, 1.5), 21.0, 0, 0.02)  # swarm shimmer
A(hit(), 23.8, 0, 0.3); A(chime(783.99, 1.4), 23.85, 0, 0.05)
A(noise_band(0.4, 400, 6000, 0.6), 25.6, 0, 0.08)  # the burst
for t0 in (0.0, 1.2, 2.2, 3.2, 4.0, 4.6):  # taps
    A(pop(500), 27.0 + t0, 0, 0.12); A(sub(55, 0.8), 27.0 + t0, 0, 0.2); A(mallet(659.25 * (1 + 0.12 * t0), 1.0), 27.02 + t0, 0.3, 0.05)
A(pad([E3, B3, 329.63, 392.0, 493.88], 4.4, 0.4, 1.0), 33.0, 0, 0.18); A(chime(987.77, 1.4), 33.3, 0, 0.05)
for t0 in (36.5, 36.6, 36.75, 36.85): A(clunk(), t0, 0.3, 0.06)  # projector stutters off
A(noise_band(0.6, 120, 260, 0.6) * np.linspace(1, 0, int(0.6 * SR)), 37.0, 0.3, 0.05)
A(pad([E3, B3, 329.63, 392.0, 493.88], 8.0, 0.8, 1.8), 37.8, 0, 0.17)
A(pop(1100), 39.6, 0, 0.09); A(mallet(987.77, 1.3), 39.65, 0, 0.08); A(sub(41.2, 1.5), 39.4, 0, 0.16)
m.out[: int(33 * SR)] *= duck(int(33 * SR), kicks, 0.28, 0.12)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.3, 0, 1) * np.clip((DUR - x) / 1.2, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
