#!/usr/bin/env python3
"""Score for film 7, From click to check-in: R32 pace (96 BPM bed), sound on every object. Forms fall 0.3–4.4,
laptop 10, card lifts 12–14, flies to phone 14–17, printer 18.3–21.7 (badge lands 21.7), dashboard 25–29, wide 32,
ending 37.5 (the tick draws, becomes the full stop)."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, hat, hit, kick, lp, pad, riser, rng, sub, swoosh, tt  # noqa: E402
from synth2 import chime, clunk, duck, mallet, midbass, motor, noise_band, pop  # noqa: E402
DUR, B = 45.5, 0.625
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E3, G3, B3, D4, C3, A2, Fs4 = 164.81, 196.0, 246.94, 293.66, 130.81, 110.0, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (146.83, 185.0, A2 * 2, 261.63)]
ARP = [[329.63, 392.0, 493.88, 587.33], [261.63, 329.63, 392.0, 493.88], [392.0, 493.88, 587.33, 739.99], [293.66, 369.99, 440.0, 523.25]]
ROOT = [82.41, 65.41, 98.0, 73.42]
kicks = []
# problem: forms fall and slap, a dull queue murmur, no music yet
for i in range(9):
    tf = (8 + i * 12) / 30
    A(noise_band(0.6, 2500, 8000, 1.4), tf, 0.4 * np.sin(i), 0.025)
    A(noise_band(0.07, 600, 4000, 0.4), tf + 0.8, 0.4 * np.sin(i), 0.1)
A(noise_band(7.0, 250, 2400, 1.4) * np.clip(tt(7.0) / 1.5, 0, 1) * np.clip((7.0 - tt(7.0)) / 1.5, 0, 1), 0.5, 0, 0.05)
A(pad([E3, 174.61, B3], 7.2, 1.5, 1.0), 0.0, 0, 0.1)
A(swoosh(1.2, 500, 4000, 2), 6.8, 0, 0.05)
# solution: the bed comes in on the laptop
t0 = 8.0
while t0 < 37.5:
    ch = int((t0 - 8.0) // 2.5) % 4
    A(pad(list(CH[ch]), 2.8, 0.3, 0.6), t0, 0, 0.16)
    for j in range(8): A(mallet(ARP[ch][j % 4], 0.5), t0 + j * B / 2, 0.4 * (-1) ** j, 0.07)
    t0 += 2.5
k = int(12.5 / B)
while k * B < 32.0:
    t = k * B; ch = int((t - 8.0) // 2.5) % 4
    A(kick(), t, 0, 0.44); kicks.append(t); A(hat(0.006), t + B / 2, 0.3, 0.05)
    A(midbass(ROOT[ch] * 2, 0.3), t + B / 2, 0, 0.16)
    k += 1
A(sub(41.2, 1.0), 8.0, 0, 0.25)
A(pop(1300), 12.27, 0.1, 0.09); A(chime(783.99, 0.8), 12.3, 0.1, 0.05)  # card appears
A(swoosh(1.0, 600, 5000, 2), 14.0, -0.2, 0.05)  # card flies
A(blip(2600, 0.08), 16.5, 0.2, 0.06); A(blip(3200, 0.1), 16.62, 0.2, 0.06)  # QR scanned
A(motor(1.6), 18.4, 0.3, 0.06)  # printer feeds
for j in range(10): A(noise_band(0.02, 2000, 7000, 0.3), 18.5 + j * 0.15, 0.3, 0.03)
A(noise_band(0.08, 700, 4500, 0.4), 21.7, 0, 0.12); A(noise_band(0.03, 1200, 6000, 0.3), 21.9, 0, 0.05)  # badge lands
for j in range(6): A(blip(1800 + 200 * j, 0.03), 25.4 + j * 0.5, 0.3 * (-1) ** j, 0.04)  # dashboard ticks
A(riser(2.4), 29.6, 0, 0.07); A(hit(), 32.0, 0, 0.25)
A(pad([E3, B3, 329.63, 392.0, 493.88], 5.4, 0.4, 1.0), 32.0, 0, 0.17)
# ending: the tick draws, shrinks into the dot, the lockup lands
A(pad([E3, B3, 329.63, 392.0, 493.88], 8.0, 0.6, 1.6), 37.5, 0, 0.18)
A(noise_band(0.5, 1500, 7000, 0.8), 37.7, 0, 0.04); A(chime(987.77, 1.2), 38.4, 0, 0.06)
A(pop(1100), 40.2, 0, 0.09); A(mallet(987.77, 1.3), 40.25, 0, 0.08); A(sub(41.2, 1.5), 40.0, 0, 0.16)
m.out[: int(32 * SR)] *= duck(int(32 * SR), kicks, 0.22, 0.14)[:, None]
air = np.repeat(lp(rng.standard_normal(m.n // 8), 700), 8)[: m.n]
m.out[:, 0] += air * 0.007; m.out[:, 1] += np.roll(air, 999) * 0.007
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.02, 0, 1) * np.clip((DUR - x) / 0.8, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
