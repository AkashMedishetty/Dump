#!/usr/bin/env python3
"""Score for film 11: a calm studio bed; each material gets its own foley on impact (impacts ≈ 0.6 s after each sim
starts: jelly 7.0, clay 14.8, snow 22.7, liquid 30.6), reforms whoosh at 5.5/13.5/21.5/29.5; ending 37.5."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, hat, hit, kick, lp, pad, riser, rng, sub, swoosh, tt  # noqa: E402
from synth2 import chime, duck, mallet, midbass, noise_band, pop  # noqa: E402
DUR = 45.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E3, G3, B3, D4, C3, A2, Fs4 = 164.81, 196.0, 246.94, 293.66, 130.81, 110.0, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (146.83, 185.0, A2 * 2, 261.63)]
kicks = []
for t0 in np.arange(0, 37.5, 2.5): A(pad(list(CH[int(t0 // 2.5) % 4]), 2.9, 0.4, 0.8), t0, 0, 0.12)
for k in range(int(5.5 / 0.25)): A(noise_band(0.4, 3000, 10000, 1.2), k * 0.25, 0.5 * np.sin(k), 0.01)  # dust gathering
A(chime(783.99, 1.6), 4.0, 0, 0.05)
for t0 in (5.5, 13.5, 21.5, 29.5): A(swoosh(0.8, 400, 4000, 2)[::-1].copy(), t0, 0, 0.05)
def boing(t):  # jelly: a falling pitch wobble
    d = 1.2; tt_ = np.arange(int(d * SR)) / SR
    f = 140 + 90 * np.exp(-tt_ * 3) * np.cos(tt_ * 40)
    A(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt_ * 3), t, 0, 0.22)
boing(7.0); boing(7.9)
A(sub(55, 0.5), 14.8, 0, 0.3); A(noise_band(0.12, 100, 900, 0.4), 14.8, 0, 0.2)  # clay thud
A(noise_band(0.5, 1500, 9000, 0.6) * (rng.random(int(0.5 * SR)) > 0.6), 22.7, 0, 0.12)  # snow crunch
A(noise_band(0.4, 800, 6000, 0.4), 22.75, -0.3, 0.08)
A(noise_band(0.6, 300, 4000, 0.8), 30.6, 0, 0.16); A(sub(41.2, 0.8), 30.6, 0, 0.2)  # liquid splash
for k in range(14): A(pop(900 + 120 * (k % 5)), 30.9 + k * 0.08, 0.5 * np.sin(k), 0.03)
k = 0
while 6 + k * 0.625 < 35.5:
    t = 6 + k * 0.625; A(kick(), t, 0, 0.4); kicks.append(t); A(hat(0.006), t + 0.31, 0.3, 0.04); k += 1
A(riser(2.0), 33.6, 0, 0.06); A(pad([E3, B3, 329.63, 392.0, 493.88], 2.4, 0.3, 0.8), 35.5, 0, 0.18)
A(pad([E3, B3, 329.63, 392.0, 493.88], 8.0, 0.6, 1.8), 37.5, 0, 0.17)
A(pop(1100), 39.4, 0, 0.09); A(mallet(987.77, 1.3), 39.45, 0, 0.08); A(sub(41.2, 1.5), 39.2, 0, 0.16)
m.out[: int(37.5 * SR)] *= duck(int(37.5 * SR), kicks, 0.22, 0.14)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.3, 0, 1) * np.clip((DUR - x) / 1.2, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
