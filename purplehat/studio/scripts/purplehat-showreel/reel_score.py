#!/usr/bin/env python3
"""PurpleHat showreel score — 120 BPM (beat 0.5 s, bar 2 s), 52 s, 48 kHz stereo, all made in code.
The cue-07 language the user picked: sub heartbeat, snare rolls, the GO hit, four-on-the-floor with claps, short stabs.
Cued to the reel's sections:
  0–2   HOOK      heartbeat; cabinets clunk on; riser          → 2.0 the drop
  2–4   WORDS     one hit per word, each with its own sound
  4–16  MOTION    the groove; an ear-candy per 1.5 s sample
  16–22 HALL      the floor drops out: pad, crowd, filtered beat; a roll   → 22.0 the drop
  22–26 CONTENT   full groove, a stab on every cut
  26–32 DESK      half-time breather, plucks; chimes on the site changes
  32–38 SITES     the groove returns; blips as cards pop
  38–44 GROUND    groove; a chime per photo, pulse rings
  44–48 GRID      impacts on the steps; the collapse rises
  48–52 OUTRO     the hit; the grid plays; it closes; the dot pops; the tail
Usage: python3 reel_score.py out.wav"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, lp, pad, pluck, riser, rng, snare, sub, swoosh, tt  # noqa: E402
from synth2 import buzz, chime, clunk, crackle, duck, flaps, jet, mallet, midbass, motor, noise_band, pop, stab, whoop  # noqa: E402

DUR = 52.0
m = Mix(DUR)
A = m.add
x = np.arange(m.n) / SR
BEAT, BAR = 0.5, 2.0
E2, G2, A2 = 82.41, 98.0, 110.0
C3, D3, E3, G3, B3 = 130.81, 146.83, 164.81, 196.0, 246.94
C4, D4, E4, Fs4, G4, A4, B4, D5, E5, G5 = 261.63, 293.66, 329.63, 369.99, 392.0, 440.0, 493.88, 587.33, 659.25, 783.99
CHORDS = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, C4)]  # Em7 Cmaj7 Gmaj7 D7
ROOTS = [E2, 65.41, G2, 73.42]
PLUCK = [[E4, G4, B4, G4], [C4, E4, G4, E4], [G4, B4, D5, B4], [D4, Fs4, A4, Fs4]]
chord_at = lambda t: int(t // BAR) % 4  # noqa: E731
kicks = []


def groove(t0, t1, kick_g=0.7, clap_g=0.18, hat_g=0.08, bass_g=0.22, pluck_g=0.05, stabs=False, half=False):
    for k in range(int(round(t0 / BEAT)), int(round(t1 / BEAT))):
        t = k * BEAT
        ch = chord_at(t)
        if not half or k % 2 == 0:
            A(kick(), t, 0, kick_g)
            kicks.append(t)
        A(hat(0.01), t + BEAT / 2, 0.3, hat_g)
        A(hat(0.006), t + BEAT * 0.75, -0.3, hat_g * 0.5)
        if k % 2 == 1 and clap_g:
            A(clap(), t, 0, clap_g)
        A(midbass(ROOTS[ch] * 2, 0.24), t + BEAT / 2, 0, bass_g)
        for j in range(2):
            A(pluck(PLUCK[ch][(2 * k + j) % 4]), t + j * BEAT / 2, 0.35 * (-1) ** (k + j), pluck_g)
        if stabs:
            A(stab([f * 2 for f in CHORDS[ch][:3]], 0.18), t, 0.25 * (-1) ** k, 0.055)


def pads(t0, t1, g=0.14):
    t = t0
    while t < t1:
        A(pad(list(CHORDS[chord_at(t)]), BAR + 0.3, 0.3, 0.6), t, 0, g)
        t += BAR


def roll(t0, d, g0=0.03, g1=0.16):
    n = int(d / (BEAT / 4))
    for j in range(n):
        A(snare(), t0 + j * BEAT / 4, 0.1 * (-1) ** j, g0 + (g1 - g0) * j / max(1, n - 1))


# ───────── 0–2 HOOK: heartbeat in the dark; the wall clunks on, cabinet by cabinet
for k in range(4):
    A(sub(41.2, 0.42), k * BEAT, 0, 0.26 + 0.04 * k)
A(noise_band(1.8, 60, 300, 1.0), 0.0, 0, 0.05)  # room tone
for j in range(14):
    A(clunk(), 0.15 + 1.35 * (j / 14) ** 1.1, 0.6 * np.sin(j * 1.9), 0.05 + 0.02 * (j % 3 == 0))
    if j % 4 == 1:
        A(buzz(0.12), 0.18 + 1.35 * (j / 14) ** 1.1, 0.4 * np.cos(j), 0.025)
A(noise_band(1.6, 90, 180, 1.0), 0.3, 0, 0.03)  # mains hum as the wall wakes
A(riser(1.2), 0.8, 0, 0.09)
roll(1.5, 0.5, 0.04, 0.14)
# ───────── 2.0 the drop → WORDS, one hit per word
A(hit(), 2.0, 0, 0.55)
for k in range(4):
    t = 2.0 + k * BEAT
    A(kick(), t, 0, 0.8)
    kicks.append(t)
    A(sub(41.2 * (1, 1, 1.122, 1.335)[k], 0.4), t, 0, 0.2)
A(noise_band(0.4, 300, 2500, 0.8), 2.02, -0.2, 0.06)  # EVENTS: the follow-spot opening
A(jet(0.5), 2.48, 0.3, 0.09)  # MOTION: the pass-by
A(stab([E4, G4, B4, D5], 0.22), 3.0, 0, 0.1)  # CONTENT
for j in range(6):  # CODE: keys
    A(blip(1900 + 210 * (j % 3), 0.035), 3.5 + j * 0.045, 0.3 * (-1) ** j, 0.06)
A(pop(1400), 3.82, 0, 0.08)
# ───────── 4–16 MOTION RANGE: the groove; one ear-candy per 1.5 s sample
pads(4.0, 16.0, 0.12)
groove(4.0, 8.0, kick_g=0.62, clap_g=0.0, hat_g=0.07, bass_g=0.2, pluck_g=0.045)
groove(8.0, 16.0, kick_g=0.66, clap_g=0.16, hat_g=0.075, bass_g=0.21, pluck_g=0.045, stabs=False)
S = [4.0 + 1.5 * i for i in range(8)]
A(mallet(E5, 0.9), S[0], 0, 0.1)  # the dot draws
for j in range(6):
    A(clunk(), S[1] + 0.08 * j, 0.5 * np.sin(j), 0.05)  # voxels rise
A(motor(0.5), S[2] + 0.1, 0.2, 0.06)  # the badge prints
A(flaps(10), S[3] + 0.1, 0, 0.07)  # the seats sell out
A(buzz(0.2), S[4], -0.2, 0.05)  # beams burn in
A(noise_band(1.0, 400, 3500, 1.2), S[5], 0, 0.06)  # the crowd
A(crackle(0.6, 300), S[6] + 0.3, 0.2, 0.05)  # confetti
for j in range(8):
    A(blip(1600 + 180 * (j % 4), 0.04), S[7] + 0.1 + j * 0.06, 0.3 * (-1) ** j, 0.045)
for t in S[1:]:
    A(swoosh(0.18, 900, 4000, 2), t - 0.12, 0, 0.025)
# ───────── 16–22 HALL: the floor drops out
A(sub(36.7, 1.4), 16.0, 0, 0.4)
A(hit(), 16.0, 0, 0.3)
pads(16.0, 22.0, 0.17)
A(noise_band(6.0, 200, 1800, 1.0) * np.clip(tt(6.0) / 1.5, 0, 1), 16.0, 0, 0.07)  # the room, the crowd
for k in range(int(16.5 / BEAT), int(22.0 / BEAT)):
    A(lp(kick(), 400 + 300 * max(0, k * BEAT - 20)), k * BEAT, 0, 0.45 + 0.1 * (k * BEAT >= 20))  # the beat through the wall
for j in range(4):
    A(clap(), 17.0 + j * 0.8, 0.5 * (-1) ** j, 0.05)  # applause, scattered
roll(20.0, 2.0, 0.04, 0.28)
A(riser(2.0), 20.0, 0, 0.2)
# ───────── 22–26 CONTENT: the drop; a stab on every cut
A(hit(), 22.0, 0, 0.55)
pads(22.0, 26.0, 0.1)
groove(22.0, 26.0, kick_g=0.75, clap_g=0.2, hat_g=0.09, bass_g=0.24, pluck_g=0.04, stabs=True)
# ───────── 26–32 DESK: a breather — half-time, plucks, the sun
pads(26.0, 32.0, 0.15)
groove(26.0, 32.0, kick_g=0.5, clap_g=0.0, hat_g=0.05, bass_g=0.16, pluck_g=0.06, half=True)
for t in (26.0, 28.0, 30.0):
    A(chime(G5 if t != 28.0 else E5 * 1.5, 0.6), t + 0.02, 0.2, 0.05)  # a site loads
roll(31.0, 1.0, 0.02, 0.12)
# ───────── 32–38 SITES: the groove is back; cards pop on the sixteenths
groove(32.0, 38.0, kick_g=0.7, clap_g=0.18, hat_g=0.085, bass_g=0.22, pluck_g=0.045, stabs=False)
pads(32.0, 38.0, 0.1)
for k in range(11):
    A(pop(900 + 70 * k), 32.4 + k * BEAT / 4, 0.4 * np.sin(k), 0.06)
A(swoosh(0.4, 600, 3000, 2), 37.6, 0, 0.04)
# ───────── 38–44 ON THE GROUND: chimes per photo, pulse rings
groove(38.0, 44.0, kick_g=0.7, clap_g=0.18, hat_g=0.085, bass_g=0.22, pluck_g=0.04, stabs=True)
pads(38.0, 44.0, 0.1)
for i in range(4):
    t = 38.0 + 1.5 * i
    A(chime((E5, G5, D5 * 2, E5 * 2)[i], 0.5), t + 0.02, 0.3 * (-1) ** i, 0.05)
    A(noise_band(0.5, 150, 900, 1.5), t + 0.5, 0, 0.05)  # the rings
# ───────── 44–48 GRID: impacts on the steps; the collapse rises
groove(44.0, 47.5, kick_g=0.75, clap_g=0.2, hat_g=0.09, bass_g=0.24, pluck_g=0.04, stabs=True)
for t in (44.0, 45.0, 46.0):
    A(sub(41.2, 0.5), t, 0, 0.25)
    A(flaps(6), t + 0.02, 0, 0.05)
A(whoop(0.5, 200, 1400), 47.5, 0, 0.08)
A(riser(0.5), 47.5, 0, 0.08)
# ───────── 48–52 OUTRO
A(hit(), 48.0, 0, 0.5)
groove(48.0, 50.5, kick_g=0.55, clap_g=0.14, hat_g=0.07, bass_g=0.18, pluck_g=0.035)
A(swoosh(0.4, 600, 4000, 2)[::-1].copy(), 50.55, 0, 0.05)  # the grid folds back
A(sub(41.2, 1.2), 51.0, 0, 0.3)
A(pad([E3, B3, E4, G4, B4], 2.0, 0.2, 0.9), 51.0, 0, 0.18)
A(mallet(E5 * 2, 1.4), 51.5, 0, 0.12)  # the dot lands as the full stop
A(pop(1500), 51.5, 0, 0.1)

m.out *= duck(m.n, kicks, 0.3, 0.12)[:, None]
air = np.repeat(lp(rng.standard_normal(m.n // 8), 700), 8)[: m.n]
m.out[:, 0] += air * 0.01
m.out[:, 1] += np.roll(air, 999) * 0.01
out = m.out
out *= 1.3 / np.abs(out).max()
knee = 0.7
o = np.abs(out) > knee
out[o] = np.sign(out[o]) * (knee + (1 - knee) * np.tanh((np.abs(out[o]) - knee) / (1 - knee)))
out[1:-1] = 0.15 * out[:-2] + 0.7 * out[1:-1] + 0.15 * out[2:]
out *= 0.84 / np.abs(out).max()
out *= (np.clip(x / 0.01, 0, 1) * np.clip((DUR - x) / 0.6, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes((out * 32767).astype("<i2").tobytes())
print(f"wrote {sys.argv[1]}: {m.n / SR:.3f} s")
