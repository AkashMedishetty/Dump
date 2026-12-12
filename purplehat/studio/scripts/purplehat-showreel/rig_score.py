#!/usr/bin/env python3
"""Score for film 1, The room built: empty hall 0–5 (room tone, one work light hum), the plan draws 5–11 (glassy
blips per line), the build 11–16.7 (truss clanks, chain hoist, 175 cabinets clicking in), rig 16.7–20 (fixtures
homing), standby 20–22 (silence, a breath), GO 22 (a hit, the groove), the wall builds the lockup 33–37.5, ending."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, lp, pad, riser, rng, sub, swoosh, tt  # noqa: E402
from synth2 import buzz, chime, clank, clunk, duck, mallet, midbass, motor, noise_band, pop, stab  # noqa: E402
DUR, B = 45.5, 0.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E2, G2, A2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, 261.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []
room = lp(rng.standard_normal(m.n), 300) * np.clip((20.3 - x) / 0.5, 0, 1)
m.out[:, 0] += room * 0.05; m.out[:, 1] += np.roll(room, 3000) * 0.05
A(noise_band(20.0, 95, 130, 0.5), 0.0, 0, 0.03)  # work-light hum
A(pad([E3, B3], 5.0, 2.0, 1.0), 0, 0, 0.07)
for j, tl in enumerate((5.33, 6.17, 6.5, 7.0, 7.6, 8.17, 8.4, 8.73, 9.0, 9.27)):
    A(blip(1600 + 180 * (j % 5), 0.12), tl, 0.4 * np.sin(j), 0.05); A(chime(987.77 * (1 + 0.25 * (j % 3)), 0.6), tl, 0.3, 0.02)
A(pad([E3, G3, B3, D4], 6.0, 1.0, 1.0), 5.0, 0, 0.1)
A(sub(41.2, 1.2), 11.0, 0, 0.25); A(noise_band(1.6, 60, 300, 1.0), 11.0, 0, 0.08)  # the deck rises
for j, tt0 in enumerate((12.7, 13.1)): A(clank(520 + 40 * j), tt0, 0.5 * (-1) ** j, 0.12)
A(motor(1.8), 13.7, 0, 0.07)  # chain hoist
for k in range(60): A(noise_band(0.03, 1200, 6000, 0.3), 14.3 + k * 0.04 + (k % 5) * 0.003, 0.6 * np.sin(k), 0.035)  # cabinets lock
for j in range(8): A(blip(900 + 60 * j, 0.08), 16.8 + j * 0.2, 0.5 * (-1) ** j, 0.04); A(motor(0.25), 18.0 + j * 0.1, 0.4 * (-1) ** j, 0.02)
A(riser(1.6), 18.4, 0, 0.06)
A(clunk(), 20.4, 0, 0.12)  # work light off
A(noise_band(1.6, 300, 2400, 1.4) * np.linspace(0.2, 1, int(1.6 * SR)), 20.6, 0, 0.03)  # the audience settles
A(hit(), 22.03, 0, 0.5); A(sub(36.7, 1.5), 22.03, 0, 0.3)
k = int(22 / B)
while k * B < 33.0:
    t = k * B; ch = int(t // 2) % 4
    A(kick(), t, 0, 0.66); kicks.append(t); A(hat(0.007), t + B / 2, 0.3, 0.08)
    if k % 2: A(clap(), t, 0, 0.17)
    A(midbass(ROOT[ch] * 2, 0.22), t + B / 2, 0, 0.21)
    if k % 4 == 2: A(stab([f * 2 for f in CH[ch][:3]], 0.16), t + B / 2, 0.3, 0.06)
    k += 1
for t0 in range(22, 33, 2): A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.09)
A(noise_band(10.0, 800, 7000, 1.6) * np.clip(tt(10.0) / 1.0, 0, 1) * np.clip((10.0 - tt(10.0)) / 2.0, 0, 1), 22.1, 0, 0.05)  # crowd
A(riser(2.2), 31.0, 0, 0.07)
A(pad([E3, B3, 329.63, 392.0, 493.88], 12.0, 0.6, 2.0), 33.0, 0, 0.18)
for j, f_ in enumerate((659.25, 783.99, 987.77)): A(mallet(f_, 1.0), 33.1 + j * 0.4, 0.2 * (-1) ** j, 0.07)
A(pop(1100), 35.6, 0, 0.09); A(sub(41.2, 1.6), 35.6, 0, 0.16)
A(chime(987.77, 1.6), 37.0, 0, 0.05)
m.out[: int(33 * SR)] *= duck(int(33 * SR), kicks, 0.28, 0.12)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.3, 0, 1) * np.clip((DUR - x) / 1.2, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
