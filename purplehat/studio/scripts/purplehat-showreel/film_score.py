#!/usr/bin/env python3
"""PurpleHat — "It starts with a dot." 45 s score, 48 kHz stereo, all made in code (numpy only).
Cued to the picture (src/purplehat/film/timeline.ts + book/bookTime.ts):
  0–11   the dot: glass, a mallet voice, a slow swell; digital blips as the app builds; a riser into the flood
  11–25  the book by day: a warm pad and a soft plucked pulse; page turns, the pull-tab, the globe, the crowd
  25–34  dusk → night: the filter closes, the projection pulses, the lamp clunks on, standby, the pencil on GO
  34.1   GO: the drop — the show groove under the beams
  35.6–40 the awards: warm, applause and confetti; the pencil's full stop
  40.4–45 the violet flood and the v6 lockup (its sounds on the retimed clock)
Usage: python3 film_score.py out.wav [drive_db]"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, beep, blip, clap, hat, hit, kick, lp, pad, pluck, riser, rng, snare, sub, swoosh, tt  # noqa: E402
from synth2 import chime, clunk, crackle, duck, flaps, hum, jet, mallet, midbass, noise_band, pop, scribble, stab, whoop  # noqa: E402

DUR = 47.5
m = Mix(DUR)
A = m.add


def _ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * u * (u * (u * 6 - 15) + 10)


def R(tb):
    """Book time → film time (inverse of bookClock in book/bookTime.ts: the 0.5 s hold over the closed book)."""
    if tb < 11.6:
        return tb
    lo, hi = tb, tb + 0.6
    for _ in range(50):
        mid = (lo + hi) / 2
        if mid - 0.5 * _ss(11.6, 13.0, mid) < tb:
            lo = mid
        else:
            hi = mid
    return lo


def B(sig, t0, pan=0.0, g=1.0):  # a cue placed on the book's clock
    m.add(sig, R(t0), pan, g)

x = np.arange(m.n) / SR
E3, G3, A3, B3, C4, D4, E4, Fs4, G4, A4, B4, D5, E5, G5 = 164.81, 196.0, 220.0, 246.94, 261.63, 293.66, 329.63, 369.99, 392.0, 440.0, 493.88, 587.33, 659.25, 783.99

# the show's clock: 96 BPM, the downbeat of GO at 34.1 s
BEAT = 0.625
GO = 34.1
grid = lambda k: GO + k * BEAT  # noqa: E731


def page_turn(d=1.25):
    """Paper: a soft lift, the swish through air, the land."""
    lift = noise_band(0.18, 1500, 6000, 1.0) * 0.5
    swish = noise_band(d * 0.7, 500, 4200, 1.6)
    land = noise_band(0.12, 200, 1800, 0.8) * 0.9
    out = np.zeros(int(SR * (d + 0.2)))
    out[: len(lift)] += lift
    s = int(SR * 0.1)
    out[s : s + len(swish)] += swish
    e = int(SR * (d * 0.82))
    out[e : e + len(land)] += land
    return out


def thud(f=55, d=0.5):  # the book's board landing
    t = tt(d)
    out = np.sin(2 * np.pi * np.cumsum(f + 40 * np.exp(-t * 30)) / SR) * np.exp(-t / 0.12)
    n = noise_band(0.08, 100, 900, 0.6) * 0.4
    out[: len(n)] += n
    return out


def applause(d=2.2, n=420):
    out = np.zeros(int(SR * d))
    c = clap()
    for _ in range(n):
        s = int(rng.uniform(0, d - 0.3) * SR)
        g = 0.25 + 0.75 * rng.random()
        env = np.sin(np.pi * s / len(out)) ** 0.7
        out[s : s + len(c)] += c[: len(out) - s] * g * env
    return lp(out, 5000) * 0.35


def murmur(d):
    t = tt(d)
    z = rng.standard_normal(len(t))
    band = lp(z, 900) - lp(z, 180)
    return band * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t) * np.sin(2 * np.pi * 1.9 * t)) * np.clip(t / 0.6, 0, 1) * np.clip((d - t) / 0.6, 0, 1)


# ───────────────────────── 0–11 the dot
A(pad([E3 / 2, B3 / 2, E3], 11.6, 3.0, 0.8), 0.0, 0, 0.34)  # the dark: an open fifth, low
A(mallet(E5 * 2, 1.2), 1.15, 0.2, 0.09)  # the point of light
A(mallet(B4 * 2, 1.2), 1.9, -0.2, 0.06)
A(noise_band(2.4, 3000, 9000, 2.0), 0.9, 0.3, 0.035)  # glass air as it swells
A(chime(E5 * 2, 1.2), 2.6, 0.1, 0.05)
# 4.0 the cleave: a low knock and the mark's arpeggio
A(sub(41.2, 0.7), 4.0, 0, 0.3)
A(noise_band(0.4, 600, 3000, 1.0), 4.0, 0, 0.08)
for k, f in enumerate([E4, G4, B4, E5]):
    A(mallet(f), 4.3 + 0.18 * k, -0.3 + 0.2 * k, 0.22)
A(swoosh(0.9, 400, 3000, 3), 5.0, 0.3, 0.05)  # the 45° turn
A(chime(B4 * 2, 0.7), 5.8, -0.2, 0.06)
A(pad([E3, G3, B3, D4], 5.4, 1.2, 1.2), 5.6, 0, 0.18)
# 7.9 the phone grows from a line of light; the UI builds line by line
A(whoop(0.5, 200, 900), 7.8, 0, 0.07)
for k in range(14):
    A(blip(1800 + 180 * (k % 5), 0.05), 8.6 + k * 0.12, 0.4 * ((k % 3) - 1), 0.06)
A(beep(1320, 0.14), 10.2, 0, 0.05)
# 10.3 into the screen: a riser, then the page
A(riser(0.8), 10.2, 0, 0.09)
A(swoosh(0.7, 300, 5000, 2), 10.55, 0, 0.07)

# ───────────────────────── 11–25 the book by day (book clock)
A = B
A(noise_band(0.5, 800, 5000, 0.8), 11.0, 0, 0.1)  # paper
A(pad([G3, B3, D4, G4], 6.2, 1.6, 1.4), 11.0, 0, 0.26)
A(pad([D4 / 2, Fs4 / 2, A3, D4], 6.0, 1.4, 1.4), 16.4, 0, 0.24)
A(pad([E3, G3, B3, E4], 5.4, 1.4, 1.4), 21.8, 0, 0.24)
A(thud(58), 13.7, -0.2, 0.3)  # the cover lands
A(noise_band(0.9, 400, 3000, 1.4), 12.4, -0.3, 0.05)  # the board through the air
for k in range(5):  # the tagline stands letter by letter
    A(pop(900 + 90 * k), 13.35 + 0.1 * k, -0.3 + 0.15 * k, 0.05)
A(chime(D5 * 2, 0.8), 14.1, 0.2, 0.05)
# a soft plucked pulse from the first turn (eighths on the 96 BPM grid)
PL = {(14.7, 18.5): [G4, B4, D5, B4], (18.5, 22.3): [D4 * 2, Fs4, A4, Fs4], (22.3, 25.1): [E4, G4, B4, G4]}
for (a, b), notes in PL.items():
    k0 = int(np.ceil((a - GO) / (BEAT / 2)))
    k1 = int(np.floor((b - GO) / (BEAT / 2)))
    for i, k in enumerate(range(k0, k1)):
        t = GO + k * BEAT / 2
        A(pluck(notes[i % 4]), t, 0.35 * (-1) ** i, 0.07)
for t0 in (14.7, 18.5, 22.3, 29.0, 35.6):  # page turns
    A(page_turn(1.3), t0, 0.2, 0.15)
# conferences: the pull-tab, the queue slides, the slats flip to Welcome
A(noise_band(0.9, 250, 1600, 1.0), 16.9, 0.3, 0.16)
A(flaps(12), 17.3, 0, 0.12)
A(chime(G5, 0.6), 17.9, 0.2, 0.06)
# MICE: the globe fans out, three threads fly
A(flaps(9), 19.5, -0.2, 0.08)
for k in range(3):
    A(whoop(0.8, 300, 1400), 20.4 + 0.45 * k, -0.4 + 0.4 * k, 0.035)
A(jet(1.4), 20.6, 0.2, 0.035)
A(chime(D5 * 2, 0.6), 22.0, 0, 0.05)
# brand activations: the crowd arrives, phones up
A(murmur(3.4), 23.4, 0, 0.18)
for k in range(8):
    A(pop(1400 + 80 * k), 24.1 + 0.19 * k, 0.5 * (-1) ** k, 0.025)

# ───────────────────────── 25–34 dusk → night
A(pad([E3, G3, B3, D4], 4.4, 1.2, 1.0), 25.1, 0, 0.22)
A(hum(3.6, 55), 25.6, 0, 0.03)  # the projector's fan
A(clunk(), 25.85, 0.4, 0.14)
for k in range(10):  # the projection: pulses on the grid
    A(stab([E4, G4, B4], 0.18), grid(-13 + k * 0.5), 0.3 * (-1) ** k, 0.05 + 0.006 * k)
A(swoosh(0.7, 1500, 8000, 2), 28.25, 0, 0.05)  # the white sweep
A(chime(E5, 0.9), 28.7, 0, 0.06)
A(pad([C4 / 2, E3, G3, B3], 4.8, 1.0, 1.0), 29.2, 0, 0.22)
A(clunk(), 29.9, -0.3, 0.16)  # the LED wall on
A(hum(2.6, 60), 30.0, 0, 0.04)
for k in range(-6, 0):  # a low heartbeat under the stage
    A(sub(41.2, 0.4), grid(k), 0, 0.16 + 0.02 * (k + 6))
A(beep(1000, 0.16), 32.85, 0, 0.06)  # standby
A(scribble(0.8), 33.35, -0.2, 0.2)  # the pencil round GO
A(riser(1.2), 32.9, 0, 0.11)
for j in range(8):
    A(snare(), GO - 0.5 + j * 0.0625, 0, 0.03 + 0.01 * j)

# ───────────────────────── 34.1 GO → the show, then the awards
A(hit(), GO, 0, 0.55)
show = [grid(k) for k in range(0, 9)]
for k, t in enumerate(show):
    A(kick(), t, 0, 0.8)
    A(midbass([E3 / 2, E3 / 2, C4 / 4, D4 / 4][k % 4] * 2, 0.3), t, 0, 0.3)
    A(hat(0.01), t + BEAT / 2, 0.3, 0.1)
    if k % 2:
        A(clap(), t, 0, 0.22)
A(pad([E3, B3, E4, G4], 3.2, 0.2, 1.4), GO, 0, 0.16)
for k in range(4):
    A(stab([E4, G4, B4, D5], 0.22), grid(k * 2 + 0.5), 0.3, 0.07)
A(murmur(2.0), GO + 0.1, 0, 0.12)
# the awards: warm, a fanfare-ish lift, applause, confetti sparkle
A(pad([G3, B3, D4, Fs4], 4.4, 1.0, 1.4), 36.2, 0, 0.24)
for k in range(9, 16):
    A(kick(), grid(k), 0, 0.35)
    A(hat(0.008), grid(k) + BEAT / 2, -0.3, 0.07)
for k, f in enumerate([G4, B4, D5, G5]):
    A(mallet(f), 37.4 + 0.12 * k, -0.3 + 0.2 * k, 0.16)
A(applause(2.4), 37.5, 0, 0.5)
for k in range(24):
    A(chime(2600 + 90 * (k % 7), 0.12), 37.6 + k * 0.08, 0.6 * np.sin(k), 0.02)
A(crackle(1.0, 90), 37.6, 0, 0.04)

# ───────────────────────── 39.3 the full stop, the flood, the lockup
A(page_turn(0.9) * 0.6, 39.3, 0, 0.08)  # the awards fold flat
A(pop(700), 40.05, 0, 0.12)  # the pencil taps the dot
A(noise_band(0.05, 1500, 6000, 0.5), 40.05, 0, 0.1)
A(chime(E5 * 2, 1.0), 40.12, 0, 0.06)
A(riser(0.7), 40.35, 0, 0.08)
A(swoosh(0.7, 400, 3500, 2), 40.5, 0, 0.07)
A = m.add  # the lockup runs on film time
HOME = 41.5
H = lambda tv: HOME + max(0.0, (tv - 1.2) / 1.25)  # noqa: E731  (Home's clock: tv = 1.2 + 1.25 * lt)
A(hit(), HOME, 0, 0.42)
A(swoosh(0.8, 300, 2400, 3), H(1.85), 0.3, 0.1)
A(chime(1318.51, 0.25), H(2.1), 0.4, 0.05)
A(chime(1046.5, 0.7), H(2.62), -0.2, 0.1)
A(swoosh(0.7, 600, 3500, 3), H(3.0), 0, 0.09)
A(sub(60, 0.4), H(3.55), 0, 0.22)
A(pad([98.0, 146.83, 196.0, 246.94, 293.66], 3.6, 0.6, 1.2), H(3.9), 0, 0.45)
A(noise_band(0.8, 2500, 6000), H(3.95), 0, 0.1)
for i in range(15):
    A(hat(0.006), H(4.05) + i * 0.04, -0.7 + i * 0.1, 0.045)
A(pop(2093), H(4.9), 0.6, 0.07)
A(chime(1567.98, 0.5), H(5.2), 0.2, 0.18)
# the mark blooms back above the wordmark and holds
for k, f in enumerate([E4 * 2, G4 * 2, B4 * 2, D5 * 2]):
    A(mallet(f, 1.2), HOME + 3.3 + 0.07 * k, -0.3 + 0.2 * k, 0.07)
A(pad([E3, B3, E4, G4, B4], 3.4, 0.6, 1.6), HOME + 3.3, 0, 0.2)
A(chime(E5 * 2, 1.4), HOME + 4.2, 0, 0.05)

# ───────────────────────── room tone, a light sidechain on the show, master
env = duck(m.n, [R(b) for b in show], 0.35, 0.14)
m.out *= env[:, None]
air = np.repeat(lp(rng.standard_normal(m.n // 8), 700), 8)[: m.n]
m.out[:, 0] += air * 0.012
m.out[:, 1] += np.roll(air, 999) * 0.012
out = m.out
drive = 10 ** ((float(sys.argv[2]) if len(sys.argv) > 2 else 0.0) / 20)
out *= 1.3 * drive / np.abs(out).max()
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
