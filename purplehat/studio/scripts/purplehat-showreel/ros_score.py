#!/usr/bin/env python3
"""Score for film 2 (problem 8 s → show day 40 s → outcome 4 s → v6 8.5 s), Run-of-show in riso: 120 BPM, a riso press print on every cue, one sound per cue, then the v6
mark's own sound. Cues every 4 s: title, crew call, deliveries, soundcheck, standby, registration, house lights,
keynote, hall change, close. Usage: python3 ros_score.py out.wav v6_sound.wav"""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, lp, pad, riser, rng, sub, swoosh, tt  # noqa: E402
from synth2 import chime, clunk, clank, duck, flaps, mallet, midbass, motor, noise_band, pop, stab  # noqa: E402

OFF = 8.0  # the two problem scenes run before the show-day clock
DUR = 60.0
m = Mix(DUR)
A = lambda sig, t, pan=0.0, g=1.0: m.add(sig, max(0.0, t + OFF), pan, g)  # noqa: E731
x = np.arange(m.n) / SR
B, CUE = 0.5, 4.0
E2, G2, A2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, 261.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []


def press(t):  # a riso drum: the paper feeds, the drum turns, ka-chunk
    A(noise_band(0.18, 1500, 7000, 0.6), t - 0.18, 0.2, 0.05)
    A(clunk(), t, 0, 0.16)
    A(noise_band(0.06, 300, 2500, 0.4), t + 0.05, 0, 0.1)


def groove(t0, t1, g=1.0, stabs=False):
    k = int(round(t0 / B))
    while k * B < t1 - 1e-6:
        t = k * B
        ch = int(t // 2) % 4
        A(kick(), t, 0, 0.62 * g); kicks.append(t + OFF)
        A(hat(0.008), t + B / 2, 0.3, 0.07 * g)
        if k % 2: A(clap(), t, 0, 0.16 * g)
        A(midbass(ROOT[ch] * 2, 0.22), t + B / 2, 0, 0.2 * g)
        if stabs and k % 4 == 2: A(stab([f * 2 for f in CH[ch][:3]], 0.16), t + B / 2, 0.3, 0.06 * g)
        k += 1


for i in range(-2, 11):
    press(i * CUE)
# 0 title: three words slap on the beats; the band types
for j in range(3):
    A(pop(700 + 120 * j), (j + 1) * B, -0.2 + 0.2 * j, 0.14); A(sub(41.2, 0.3), (j + 1) * B, 0, 0.18)
for j in range(14):
    A(blip(2200, 0.02), 2.0 + j * 0.07, 0.3, 0.03)
A(pad(list(CH[0]), 4.0, 0.3, 0.5), 0, 0, 0.12)
groove(4.0, 24.0)
groove(28.0, 38.0, stabs=True)
for t0 in range(4, 24, 2):
    A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.09)
for t0 in range(28, 38, 2):
    A(pad(list(CH[(t0 // 2) % 4]), 2.3, 0.2, 0.5), t0, 0, 0.09)
# 1 crew call: truss clank, the hoist pulls on the beats
A(clank(640), 4.1, -0.3, 0.1)
for j in range(6):
    A(noise_band(0.25, 200, 1200, 1.2), 5.0 + j * B, 0.3, 0.05)
# 2 deliveries: crates land on the beats
for j in range(6):
    A(sub(55, 0.25), 8.0 + (j + 0.5) * B + 0.3, 0, 0.22); A(noise_band(0.08, 200, 1800, 0.4), 8.0 + (j + 0.5) * B + 0.3, 0.2 * (-1) ** j, 0.1)
# 3 soundcheck: mic thumps, a test tone
for j in range(6):
    A(sub(65, 0.18), 12.0 + j * B, 0, 0.16)
A(np.sin(2 * np.pi * 1000 * tt(0.6)) * np.clip(tt(0.6) / 0.02, 0, 1) * np.clip((0.6 - tt(0.6)) / 0.05, 0, 1), 13.0, 0, 0.04)
# 4 standby: badges slap
for j in range(7):
    A(noise_band(0.05, 900, 6000, 0.3), 16.0 + j * B * 0.75 + 0.05, 0.3 * np.sin(j), 0.12)
# 5 registration: scanner beeps as people reach the desk, a murmur
for j in range(7):
    A(blip(2600, 0.06), 20.3 + j * 0.55, 0.2, 0.05)
A(noise_band(4.0, 300, 2500, 1.4), 20.0, 0, 0.04)
# 6 house lights: the room goes quiet; a low swell; the spot clunks on
A(sub(36.7, 2.5), 24.1, 0, 0.3)
A(noise_band(3.6, 60, 300, 1.0), 24.2, 0, 0.05)
A(clunk(), 25.0, 0, 0.12)
A(riser(1.4), 26.6, 0, 0.08)
# 7 keynote: applause swell, the groove returns
A(hit(), 28.0, 0, 0.35)
A(noise_band(2.2, 800, 7000, 1.6) * np.clip(tt(2.2) / 0.4, 0, 1), 28.1, 0, 0.07)
# 8 hall change: chairs shuffle
for j in range(5):
    A(flaps(6), 33.0 + j * 0.45, 0.4 * (-1) ** j, 0.06)
# 9 close: applause, then the print peels away
A(noise_band(2.6, 800, 7000, 1.6) * np.clip(tt(2.6) / 0.3, 0, 1) * np.clip((2.6 - tt(2.6)) / 1.0, 0, 1), 36.1, 0, 0.08)
for j, f in enumerate((1.8, 2.3, 2.9)):
    A(swoosh(0.5, 900, 6000, 2)[::-1].copy(), 36.0 + f, 0.3 * (-1) ** j, 0.05)
A(chime(659.25 * 2, 1.0), 39.2, 0, 0.04)
# the outcome (40–44): a resolved pad, a soft pulse, the line lands
A(pad([E3, B3, 329.63, 392.0, 493.88], 4.4, 0.4, 0.8), 40.0, 0, 0.2)
for j in range(8):
    A(kick(), 40.0 + j * B, 0, 0.3); kicks.append(40.0 + j * B + OFF)
A(chime(783.99, 1.2), 41.5, 0.2, 0.05)
# the problem (−8–0): ticking, alarms, dissonance rising; one card drops; then the solution hits on the title
for j in range(32):
    A(hat(0.006), -8.0 + j * 0.25, 0.3 * (-1) ** j, 0.04 + 0.002 * j)
for j in range(4):
    A(blip(1800 + 300 * (j % 2), 0.12), -8.0 + (j * 2 + 1) * B, 0.4 * (-1) ** j, 0.06)
for j in range(14):
    A(noise_band(0.05, 900, 5000, 0.4), -8.0 + (j % 7) * B * 0.5 + (0.25 if j > 6 else 0) + 0.3, 0.3 * np.sin(j), 0.07)
A(pad([E3, 174.61, B3, 277.18], 7.5, 1.0, 0.4), -8.0, 0, 0.12)  # unresolved, a little wrong
A(riser(3.0), -4.0, 0, 0.08)
A(sub(36.7, 0.8), -4.0 + 1.5 * B + 0.5, 0, 0.3)  # the card hits the floor
A(noise_band(0.4, 200, 3000, 0.6), -4.0 + 1.5 * B + 0.5, 0, 0.1)
A(hit(), 0.0, 0, 0.45)  # we run it
# film 2's own ending (film 52–60 = score 44–52): three press passes print the lockup, then it rests
for j, (a0, a1) in enumerate(((0.2, 1.3), (1.5, 2.6), (2.8, 3.9))):
    press(44.0 + a0)
    A(noise_band(a1 - a0, 300, 2400, 1.2), 44.0 + a0, 0.3 * (j - 1), 0.05)
    A(mallet([659.25, 783.99, 987.77][j], 0.9), 44.0 + a1, 0, 0.07)
A(pad([E3, B3, 329.63, 392.0, 493.88], 8.0, 0.8, 1.6), 44.0, 0, 0.16)
A(pop(1100), 48.4, 0, 0.09); A(sub(41.2, 1.6), 48.0, 0, 0.16)
if False:
    with wave.open(sys.argv[2]) as w:
        v6 = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(float) / 32767
    s0 = int(52.0 * SR); n = min(len(v6), m.n - s0)
    m.out[s0:s0 + n] += v6[:n] * 0.55
m.out[: int(52 * SR)] *= duck(int(52 * SR), kicks, 0.28, 0.12)[:, None]
out = m.out
out *= 1.25 / np.abs(out).max()
knee = 0.7
o = np.abs(out) > knee
out[o] = np.sign(out[o]) * (knee + (1 - knee) * np.tanh((np.abs(out[o]) - knee) / (1 - knee)))
out *= 0.86 / np.abs(out).max()
out *= (np.clip(x / 0.01, 0, 1) * np.clip((DUR - x) / 0.5, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1])
