#!/usr/bin/env python3
"""Score for the PurpleHat R32 film (46 s, 48 kHz stereo, all in code). R32's pace: a soft bed (pads + mallet) with
sound design on every object; the room "gets big" with the cue-07 groove when the miniature stage lights up; the v6
mark's own sound closes it. Cued to src/purplehat/r32/Film.tsx (shot starts 0, 3, 6, 9, 12.5, 17, 21, 27, 30.5, 34).
Usage: python3 r32_score.py out.wav v6_sound.wav"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, lp, pad, riser, rng, sub, swoosh, tt  # noqa: E402
from synth2 import buzz, chime, clunk, duck, mallet, midbass, noise_band, pop, stab  # noqa: E402

DUR = 46.0
m = Mix(DUR)
A = m.add
x = np.arange(m.n) / SR
E2, G2, A2 = 82.41, 98.0, 110.0
C3, D3, E3, G3, B3 = 130.81, 146.83, 164.81, 196.0, 246.94
C4, D4, E4, Fs4, G4, A4, B4, D5, E5, G5 = 261.63, 293.66, 329.63, 369.99, 392.0, 440.0, 493.88, 587.33, 659.25, 783.99
CHORDS = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, C4)]
ROOTS = [E2, 65.41, G2, 73.42]
ARP = [[E4, G4, B4, D5], [C4, E4, G4, B4], [G4, B4, D5, Fs4 * 2], [D4, Fs4, A4, C4 * 2]]
BEAT = 0.625  # 96 BPM
BAR = 2.5
kicks = []


def bed(t0, t1, g_pad=0.13, g_arp=0.05):
    t = t0
    while t < t1 - 0.1:
        ch = int(t // BAR) % 4
        d = min(BAR + 0.4, t1 - t + 0.4)
        A(pad(list(CHORDS[ch]), d, 0.5, 0.7), t, 0, g_pad)
        for j in range(8):
            tj = t + j * BEAT / 2
            if tj < t1:
                A(mallet(ARP[ch][j % 4], 0.5), tj, 0.4 * (-1) ** j, g_arp * (0.8 + 0.2 * (j % 2 == 0)))
        t += BAR


def beat(t0, t1, g_k=0.5, g_h=0.05, g_c=0.0, g_b=0.0, stabs=False):
    k0 = int(np.ceil(t0 / BEAT))
    k = k0
    while k * BEAT < t1:
        t = k * BEAT
        ch = int(t // BAR) % 4
        A(kick(), t, 0, g_k)
        kicks.append(t)
        A(hat(0.008), t + BEAT / 2, 0.3, g_h)
        if g_c and k % 2:
            A(clap(), t, 0, g_c)
        if g_b:
            A(midbass(ROOTS[ch] * 2, 0.26), t + BEAT / 2, 0, g_b)
        if stabs and k % 4 == 2:
            A(stab([f * 2 for f in CHORDS[ch][:3]], 0.2), t + BEAT / 2, 0.3, 0.06)
        k += 1


def whoosh(t, d=0.5, g=0.05, pan=0.0):  # a petal past the lens: soft, airy
    A(noise_band(d, 500, 4000, 1.4), t, pan, g)


# ───── s1–s2 (0–6): the desk; the card
bed(0.0, 21.0, g_pad=0.24, g_arp=0.1)
A(chime(E5 * 2, 0.9), 0.15, 0.2, 0.04)
A(noise_band(2.5, 2000, 9000, 1.0), 0.0, 0, 0.012)  # air in the room
whoosh(2.7, 0.55, 0.06, -0.3)
A(pop(1300), 3.95, 0.1, 0.08)
A(chime(G5, 0.6), 4.0, 0.1, 0.05)
whoosh(5.7, 0.5, 0.05, 0.3)
# ───── s3 (6–9): the pencil ticks down the plan
for k in range(8):
    tk = 6.0 + k * (11 / 30)
    A(noise_band(0.03, 1800, 6000, 0.3), tk, 0.2, 0.16)
    A(blip(2600, 0.02), tk, 0.2, 0.025)
# ───── s4 (9–12.5): badges drop and bounce; a soft pulse starts
beat(9.375, 21.0, g_k=0.38, g_h=0.0)
for i in range(6):
    tl = (285 + 9 * i) / 30
    A(noise_band(0.05, 900, 5000, 0.4), tl, 0.4 * np.sin(i), 0.11)  # card on the mat
    A(noise_band(0.03, 1200, 6000, 0.3), tl + 0.27, 0.4 * np.sin(i), 0.05)  # the little bounce
    A(noise_band(0.4, 3000, 9000, 0.9), tl - 0.3, 0.4 * np.sin(i), 0.02)  # the fall through the air
# ───── s5 (12.5–17): whip pans across six sites
beat(12.5, 21.0, g_k=0.0, g_h=0.05)
for k in range(1, 6):
    A(swoosh(0.22, 900, 5000, 2), 12.5 + k * 0.75 - 0.12, 0.5 * (-1) ** k, 0.05)
    A(blip(1700 + 140 * k, 0.04), 12.5 + k * 0.75, 0, 0.035)
whoosh(16.7, 0.5, 0.06)
# ───── s6 (17–21): prints land
for i in range(6):
    tl = (530 + 8 * i) / 30
    A(noise_band(0.06, 700, 4500, 0.5), tl, 0.4 * np.cos(i), 0.1)
    A(noise_band(0.35, 2500, 8000, 0.9), tl - 0.3, 0.4 * np.cos(i), 0.025)
A(chime(D5 * 2, 0.8), 17.7, 0.2, 0.04)
# ───── s7 (21–27): the light goes out; the stage wakes; the room gets big
A(sub(36.7, 1.2), 21.05, 0, 0.3)
A(clunk(), 21.1, -0.2, 0.12)
A(noise_band(5.6, 70, 200, 1.0), 21.3, 0, 0.04)  # mains hum in the dark hall
for j in range(14):
    A(clunk(), 21.95 + 0.06 * j, 0.5 * np.sin(j * 1.7), 0.045)
    if j % 3 == 0:
        A(buzz(0.1), 22.0 + 0.06 * j, 0.3, 0.02)
A(riser(1.2), 22.2, 0, 0.1)
A(hit(), 23.37, 0, 0.5)  # the moving heads on
beat(23.4, 26.8, g_k=0.75, g_h=0.09, g_c=0.2, g_b=0.24, stabs=True)
A(pad([E3, B3, E4, G4, B4], 3.6, 0.2, 0.6), 23.37, 0, 0.18)
A(noise_band(3.4, 300, 3000, 1.2) * np.clip(tt(3.4) / 0.6, 0, 1), 23.4, 0, 0.06)  # the crowd
A(clunk(), 26.85, 0, 0.12)  # the wall goes dark
# ───── s8 (27–30.5): the void — the day floats away
A(pad([E3, B3, D4, G4], 3.8, 1.2, 1.2), 27.0, 0, 0.24)
for j, f_ in enumerate((E5, B4 * 2, G5)):
    A(chime(f_, 1.4), 27.4 + j * 1.0, 0.4 * (-1) ** j, 0.035)
A(noise_band(3.5, 4000, 12000, 1.2), 27.0, 0, 0.01)  # dust shimmer
# ───── s9 (30.5–34): one beam; the ball grows
A(sub(41.2, 2.0), 30.5, 0, 0.18)
A(noise_band(1.2, 300, 2500, 1.0), 30.6, -0.3, 0.04)  # the beam switching on through haze
for j, (tb, f_) in enumerate(((32.5, E5 * 2), (32.83, G5 * 2), (33.17, B4 * 4), (32.83, D5 * 2))):
    A(mallet(f_, 0.8), tb, 0.3 * (-1) ** j, 0.07)
A(pad([G3, B3, D4, Fs4], 3.6, 1.0, 0.8), 30.5, 0, 0.24)
# ───── s10 (34–37.5): the whole desk; dive into the ball → the mark
bed(34.0, 37.5, g_pad=0.26, g_arp=0.1)
A(riser(2.6), 34.9, 0, 0.09)
A(swoosh(0.7, 600, 5000, 2), 36.85, 0, 0.06)
# ───── 37.5–46: the v6 mark's own sound
if len(sys.argv) > 2:
    with wave.open(sys.argv[2]) as w:
        v6 = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(float) / 32767
    s0 = int(37.5 * SR)
    n = min(len(v6), m.n - s0)
    m.out[s0 : s0 + n] += v6[:n] * 0.55

m.out[: int(37.5 * SR)] *= duck(int(37.5 * SR), kicks, 0.25, 0.12)[:, None]
air = np.repeat(lp(rng.standard_normal(m.n // 8), 700), 8)[: m.n]
m.out[:, 0] += air * 0.008
m.out[:, 1] += np.roll(air, 999) * 0.008
out = m.out
out *= 1.25 / np.abs(out).max()
knee = 0.7
o = np.abs(out) > knee
out[o] = np.sign(out[o]) * (knee + (1 - knee) * np.tanh((np.abs(out[o]) - knee) / (1 - knee)))
out *= 0.86 / np.abs(out).max()
out *= (np.clip(x / 0.02, 0, 1) * np.clip((DUR - x) / 0.5, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes((out * 32767).astype("<i2").tobytes())
print(f"wrote {sys.argv[1]}: {m.n / SR:.2f} s")
