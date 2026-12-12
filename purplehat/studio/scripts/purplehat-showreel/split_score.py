#!/usr/bin/env python3
"""Score for film 5 v2, Annual day behind the scenes: two worlds in one mix — the room (music, crowd) and the comms
(a radio click + the caller's 'standby… go' tone on every cue). Cues at 5, 9, 16, 24, 30; ending 37.5."""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, lp, pad, riser, rng, sub, swoosh, tt  # noqa: E402
from synth2 import chime, duck, mallet, midbass, noise_band, pop, stab  # noqa: E402
DUR, B = 45.5, 0.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E2, G2, A2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, 261.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []
def comms(t):  # a radio squelch: standby (1.2 s before) then the GO tone
    A(noise_band(0.12, 800, 3500, 0.3), t - 1.25, -0.5, 0.06); A(blip(1200, 0.08), t - 1.2, -0.5, 0.04)
    A(noise_band(0.08, 800, 3500, 0.3), t - 0.05, -0.5, 0.06); A(blip(1800, 0.14), t, -0.5, 0.06)
# preshow: walk-in murmur and a loop
mur = noise_band(5.2, 250, 2600, 1.4); A(mur, 0.0, 0.3, 0.05)
for t0 in (0, 2): A(pad(list(CH[t0 // 2]), 2.3, 0.4, 0.5), t0, 0, 0.08)
for k in range(10): A(mallet([329.63, 392.0, 493.88, 587.33][k % 4], 0.5), 0.2 + k * 0.5, 0.3, 0.035)
for c in (5, 9, 16, 24, 30): comms(c)
A(noise_band(1.2, 60, 300, 1.0), 5.0, 0, 0.05)  # house to half: the room hushes
A(pad([E3, B3], 4.0, 0.8, 1.0), 5.0, 0, 0.1)
A(hit(), 9.0, 0, 0.45); A(sub(36.7, 1.4), 9.0, 0, 0.3)
def groove(t0, t1, g=1.0):
    k = int(round(t0 / B))
    while k * B < t1 - 1e-6:
        t = k * B; ch = int(t // 2) % 4
        A(kick(), t, 0, 0.6 * g); kicks.append(t); A(hat(0.007), t + B / 2, 0.3, 0.07 * g)
        if k % 2: A(clap(), t, 0, 0.15 * g)
        A(midbass(ROOT[ch] * 2, 0.22), t + B / 2, 0, 0.2 * g)
        if k % 4 == 2: A(stab([f * 2 for f in CH[ch][:3]], 0.15), t + B / 2, 0.3, 0.05 * g)
        k += 1
groove(9.0, 15.5)
for t0 in range(9, 16, 2): A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.08)
# CUE 3: walk-on — the beat thins to a pulse, footsteps, a warm swell as the spot lands
for k in range(13): A(noise_band(0.04, 300, 2500, 0.3), 16.2 + k * 0.42, 0.2, 0.05)
A(pad([E3, G3, B3, D4], 7.6, 1.0, 1.0), 16.0, 0, 0.14)
A(chime(783.99, 1.5), 19.1, 0, 0.05)
for k in range(15): A(kick() * 0.6, 16.0 + k * 0.5, 0, 0.25); kicks.append(16.0 + k * 0.5)
# CUE 4: awards — confetti cannons, the full groove, the room cheers
A(hit(), 24.0, 0, 0.5); A(noise_band(0.25, 400, 6000, 0.4), 24.02, -0.6, 0.18); A(noise_band(0.25, 400, 6000, 0.4), 24.05, 0.6, 0.18)
for k in range(40): A(noise_band(0.05, 3000, 9000, 0.3), 24.3 + k * 0.08, 0.6 * np.sin(k), 0.02)
groove(24.0, 31.0)
for t0 in range(24, 31, 2): A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.09)
A(noise_band(9.0, 800, 7000, 1.6) * np.clip(tt(9.0) / 0.6, 0, 1) * np.clip((9.0 - tt(9.0)) / 3.0, 0, 1), 24.1, 0, 0.07)
# CUE 5: applause, house up, resolve
A(noise_band(7.0, 800, 7000, 1.6) * np.clip(tt(7.0) / 0.3, 0, 1) * np.clip((7.0 - tt(7.0)) / 3.0, 0, 1), 30.0, 0, 0.09)
A(pad([E3, B3, 329.63, 392.0, 493.88], 7.5, 0.5, 1.5), 30.5, 0, 0.17)
# ending: the GO light becomes the mark
A(blip(1800, 0.2), 37.5, 0, 0.06); A(pad([E3, B3, 329.63, 392.0, 493.88], 8.0, 0.6, 1.8), 37.6, 0, 0.18)
A(chime(987.77, 1.4), 38.9, 0, 0.06); A(pop(1100), 40.3, 0, 0.09); A(mallet(987.77, 1.3), 40.35, 0, 0.08); A(sub(41.2, 1.5), 40.0, 0, 0.16)
m.out[: int(37.5 * SR)] *= duck(int(37.5 * SR), kicks, 0.28, 0.12)[:, None]
out = m.out; out *= 1.25 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max(); out *= (np.clip(x / 0.05, 0, 1) * np.clip((DUR - x) / 1.0, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
