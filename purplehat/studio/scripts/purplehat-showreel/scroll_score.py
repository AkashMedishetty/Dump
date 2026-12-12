#!/usr/bin/env python3
"""Score for film 6, Hyderabad dreamed: calm, pentatonic (E minor pentatonic), 80 BPM, wind and water, a temple-bell
chime at each stop (8.5, 14.5, 20.5, 26.5), the line starts at 4.8, outcome 31.4, ending 37.5 (the seal presses)."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, kick, lp, pad, rng, sub, tt  # noqa: E402
from synth2 import chime, mallet, noise_band, pop  # noqa: E402
DUR = 45.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
PENT = [329.63, 392.0, 440.0, 493.88, 587.33, 659.25, 783.99, 880.0]
def bell(t, f, g=0.06, pan=0.0):
    d = 3.2; tt_ = np.arange(int(d * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * r * tt_) * np.exp(-tt_ * k) * a for r, k, a in ((1, 0.9, 1), (2.76, 1.6, 0.5), (5.4, 3.0, 0.25), (8.9, 5.0, 0.12)))
    A(s * np.clip(tt_ / 0.004, 0, 1), t, pan, g)
wind = lp(rng.standard_normal(m.n), 600)
wind *= 0.6 + 0.4 * np.sin(x * 0.4) ** 2
m.out[:, 0] += wind * 0.03; m.out[:, 1] += np.roll(wind, 4000) * 0.03
A(pad([164.81, 246.94, 329.63], 4.8, 1.5, 1.0), 0, 0, 0.12)
for j in range(6): A(mallet(PENT[[0, 2, 1, 3, 2, 4][j]], 1.2), 0.6 + j * 0.65, 0.3 * (-1) ** j, 0.04)
A(chime(659.25, 2.0), 4.8, 0, 0.06)
r = np.random.default_rng(7)
t = 4.8; beat = 0.75
while t < 37.2:
    sec = int((t - 4.8) // 3)
    A(pad([[164.81, 246.94, 329.63], [130.81, 196.0, 329.63], [146.83, 220.0, 293.66], [123.47, 185.0, 293.66]][sec % 4], 3.4, 0.8, 1.2), t if (t - 4.8) % 3 < 0.01 else -10, 0, 0.13)
    if r.random() < 0.8: A(mallet(PENT[r.integers(0, 8)], 1.0), t, 0.5 * (r.random() - 0.5) * 2, 0.05)
    if r.random() < 0.3: A(mallet(PENT[r.integers(3, 8)] * 2, 0.6), t + beat / 2, 0.4, 0.025)
    t += beat
for t0 in (4.8 + 3 * k for k in range(11)): A(pad([[164.81, 246.94, 329.63], [130.81, 196.0, 329.63], [146.83, 220.0, 293.66], [123.47, 185.0, 293.66]][int((t0 - 4.8) // 3) % 4], 3.4, 0.8, 1.2), t0, 0, 0.13)
for k in range(int((31.4 - 8.5) / 1.5)): A(kick() * 0.5, 8.5 + k * 1.5, 0, 0.18)  # a soft heartbeat while travelling
for j, ts in enumerate((8.5, 14.5, 20.5, 26.5)):
    bell(ts, [329.63, 392.0, 440.0, 493.88][j], 0.07, 0.2 * (-1) ** j)
    A(noise_band(1.2, 400, 2400, 1.0), ts - 0.4, 0, 0.03)
A(pad([164.81, 246.94, 329.63, 392.0, 493.88], 6.0, 0.8, 1.6), 31.4, 0, 0.17)
bell(31.6, 659.25, 0.05)
A(pad([164.81, 246.94, 329.63, 392.0, 493.88], 8.0, 0.6, 1.8), 37.5, 0, 0.17)
A(sub(41.2, 1.6), 37.85, 0, 0.3); A(noise_band(0.12, 200, 1500, 0.4), 37.85, 0, 0.12)  # the seal presses
bell(38.0, 329.63, 0.08); A(pop(1100), 38.6, 0, 0.07)
for j in range(5): A(mallet(PENT[[0, 2, 4, 5, 7][j]], 1.3), 38.8 + j * 0.3, 0.3 * (-1) ** j, 0.05)
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.5, 0, 1) * np.clip((DUR - x) / 1.2, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
