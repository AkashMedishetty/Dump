#!/usr/bin/env python3
"""Audios 7 showreel score — "One day, one rig". 24 s, 120 BPM (0.5 s/beat).
Cold open 0-2 (one green work-light blink, room tone) · workshop 2-5 (saw + weld foley over a
forming groove) · load-in 5-8 (truck motor, the beat locks) · rig 8-11.5 (truss clanks, chain
hoist, fixtures homing) · standby 11.5-14 (beat thins to one pulse, a breath) · 20:00 doors 14-16
(a clunk, the house settles, riser) · the show 16-19 (full groove, crowd, stabs) · LED logo sting
19-24 (hit, a mallet arpeggio as the wordmark fills with pixels, a chime held, ease to silence).
numpy + wave only, deterministic. Usage: python3 showreel_score.py out.wav"""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, lp, pad, riser, rng, sub  # noqa: E402
from synth2 import (  # noqa: E402
    buzz, chime, clank, clunk, crackle, duck, mallet, midbass, motor, noise_band, pop, scribble, stab,
)

DUR, B = 24.0, 0.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
# E minor voicing set (industrial, green-ink cool)
E2, G2, A2, B2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 123.47, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, A2 * 2, 261.63, 329.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []

# --- room tone bed, whole piece, fading out before the sting ---
room = lp(rng.standard_normal(m.n), 280) * np.clip((19.0 - x) / 2.0, 0, 1)
m.out[:, 0] += room * 0.045; m.out[:, 1] += np.roll(room, 2400) * 0.045
A(noise_band(19.0, 90, 150, 0.5), 0.0, 0, 0.025)  # the warehouse hum

# --- 0-2 COLD OPEN: a single green work-light blink, one low breath ---
A(buzz(0.18), 0.5, 0, 0.18); A(clunk(), 0.55, 0, 0.1)   # the light clicks on
A(sub(41.2, 1.1), 0.6, 0, 0.14)
A(pad([E3, B3], 2.2, 0.8, 1.0), 0.6, 0, 0.06)
for j, tl in enumerate((0.9, 1.1, 1.35, 1.6)):           # the line drawing's blips
    A(blip(1400 + 220 * (j % 3), 0.1), tl, 0.4 * np.sin(j * 2), 0.045)

# --- 2-5 WORKSHOP: saw + weld, groove begins to form ---
A(scribble(0.8), 2.0, -0.3, 0.07)
for j in range(5):                                        # welding sparks on offbeats
    A(crackle(0.22, 300), 2.2 + j * 0.5, 0.5 * (-1) ** j, 0.05)
A(noise_band(1.4, 1800, 7000, 0.8), 2.6, 0.3, 0.05)       # the saw
A(pad([E3, G3, B3], 3.0, 0.6, 1.0), 2.0, 0, 0.08)

# --- 5-8 LOAD-IN: truck motor, the beat LOCKS at 6.0 ---
A(motor(1.6), 5.0, 0, 0.09)
A(noise_band(1.2, 60, 260, 1.0), 5.0, 0, 0.06)            # the deck rolls out
# groove from beat at t=6.0 through the whole middle to 19.0
k = int(6.0 / B)
while k * B < 19.0:
    t = k * B; ch = int(t // 2) % 4
    thin = 11.5 <= t < 14.0                               # standby: thin the kit to a single pulse
    if not thin or (k % 4 == 0):
        A(kick(), t, 0, 0.6); kicks.append(t)
    if not thin:
        A(hat(0.008), t + B / 2, 0.3, 0.07)
        if k % 2:
            A(clap(), t, 0, 0.16)
        A(midbass(ROOT[ch] * 2, 0.22), t + B / 2, 0, 0.2)
        if k % 4 == 2:
            A(stab([f * 2 for f in CH[ch][:3]], 0.16), t + B / 2, 0.3, 0.06)
    k += 1
for t0 in np.arange(6, 19, 2):                            # pad chords under the groove
    A(pad(list(CH[int(t0 // 2) % 4]), 2.3, 0.3, 0.6), float(t0), 0, 0.08)

# --- 8-11.5 RIG: truss clanks, chain hoist, fixtures home ---
for j, t0 in enumerate((8.2, 8.7, 9.3)):
    A(clank(520 + 50 * j), t0, 0.5 * (-1) ** j, 0.11)
A(motor(1.4), 9.6, 0, 0.06)                               # chain hoist
for j in range(8):                                        # fixtures homing — little servo blips
    A(blip(900 + 70 * j, 0.07), 10.0 + j * 0.18, 0.5 * (-1) ** j, 0.04)

# --- 11.5-14 STANDBY: the breath (groove already thinned above) ---
A(noise_band(2.0, 300, 2000, 1.4) * np.linspace(0.2, 1, int(2.0 * SR)), 12.0, 0, 0.03)

# --- 14-16 DOORS 20:00: a clunk, the house settles, riser into the show ---
A(clunk(), 14.0, 0, 0.12)
A(noise_band(2.0, 500, 6000, 1.2), 14.1, 0, 0.04)         # the crowd arrives
A(riser(2.0), 14.0, 0, 0.07)

# --- 16-19 THE SHOW (full groove continues); crowd wash ---
A(hit(), 16.0, 0, 0.42); A(sub(36.7, 1.5), 16.0, 0, 0.26)
A(noise_band(3.0, 700, 7000, 1.4) * np.clip(np.linspace(0, 1, int(3.0 * SR)), 0, 1), 16.1, 0, 0.05)
A(riser(1.8), 17.4, 0, 0.06)

# --- 19-24 LED LOGO STING: the hit, pixel-fill arpeggio, held chime ---
A(hit(), 19.0, 0, 0.5); A(sub(36.7, 1.8), 19.0, 0, 0.3)
for j, f_ in enumerate((659.25, 783.99, 987.77, 1318.5)):  # the pixels light, note by note
    A(mallet(f_, 1.0), 19.2 + j * 0.28, 0.25 * (-1) ** j, 0.08)
    A(pop(1000 + 120 * j), 19.2 + j * 0.28, 0.3 * (-1) ** j, 0.05)
A(pad([E3, B3, 329.63, 392.0, 493.88], 5.0, 0.6, 2.2), 19.2, 0, 0.16)  # green chord bed
A(chime(987.77, 1.8), 20.8, 0, 0.06)
A(chime(1318.5, 1.6), 21.6, 0, 0.045)

# --- sidechain duck under the groove, soft clip, master, loop-safe fades ---
m.out[: int(19 * SR)] *= duck(int(19 * SR), kicks, 0.26, 0.12)[:, None]
out = m.out; out *= 1.2 / np.abs(out).max()
o = np.abs(out) > 0.7; out[o] = np.sign(out[o]) * (0.7 + 0.3 * np.tanh((np.abs(out[o]) - 0.7) / 0.3))
out *= 0.86 / np.abs(out).max()
out *= (np.clip(x / 0.25, 0, 1) * np.clip((DUR - x) / 1.4, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", sys.argv[1], f"{DUR}s {SR}Hz")
