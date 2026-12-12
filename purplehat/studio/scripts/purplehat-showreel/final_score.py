#!/usr/bin/env python3
"""PurpleHat — "It starts with a dot." final cut score. 96 BPM, 49.25 s, 48 kHz stereo, all made in code.
Cued to src/purplehat/film/book/bookTime.ts (film time). The language is the one the user picked out of v2's cue 07:
sub heartbeat, snare rolls, the GO hit, four-on-the-floor with claps, short stabs. Whooshes stay low.
  0–2.5   the tap: silence, a pencil on paper, the dot's ping, a sub drop; the pull back swells
  2.5–5   the heartbeat under the cover; the cover lands on the beat; the letters pop
  5–23.8  the groove by day (Em C G D), one ear-candy per spread
  23.8–28 dusk: the floor drops out, the projection pulses on the eighths
  28–32.5 the heartbeat again, standby, the pencil on GO, the roll
  32.5    GO: the drop
  35–39.4 the awards: groove, fanfare, applause
  39.4–41.4 the flip back: paper clatter on the eighths, a rising roll; the cover slams
  42.3–    the full stop glows; the flood; the lockup
Usage: python3 final_score.py out.wav [drive_db]"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, beep, blip, clap, hat, hit, kick, lp, pad, pluck, riser, rng, snare, sub, swoosh, tt  # noqa: E402
from synth2 import chime, clunk, crackle, duck, flaps, hum, jet, mallet, midbass, noise_band, pop, scribble, stab, whoop  # noqa: E402

OFF = 2.5  # the cold open + rewind run before the book's clock starts
DUR = 49.25 + OFF
m = Mix(DUR)


def A(sig, t0, pan=0.0, g=1.0):  # cues below are on the book's clock
    m.add(sig, t0 + OFF, pan, g)

x = np.arange(m.n) / SR
BEAT = 0.625
BAR = 2.5
g = lambda k: k * BEAT  # noqa: E731
E2, G2, A2, B2, C3, D3, E3, G3, B3 = 82.41, 98.0, 110.0, 123.47, 130.81, 146.83, 164.81, 196.0, 246.94
C4, D4, E4, Fs4, G4, A4, B4, D5, E5, G5 = 261.63, 293.66, 329.63, 369.99, 392.0, 440.0, 493.88, 587.33, 659.25, 783.99
# Em7 · Cmaj7 · Gmaj7 · D7, one bar each
CHORDS = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, 185.0, A2 * 2, C4)]
ROOTS = [E2, 65.41, G2, 73.42]
PLUCK = [[E4, G4, B4, G4], [C4, E4, G4, E4], [G4, B4, D5, B4], [D4, Fs4, A4, Fs4]]
chord_at = lambda t: int(max(0.0, t - 5.0) // BAR) % 4  # noqa: E731
kicks = []


def page_turn(d=1.2):
    lift = noise_band(0.16, 1500, 6000, 1.0) * 0.5
    swish = noise_band(d * 0.7, 500, 4200, 1.6)
    land = noise_band(0.12, 200, 1800, 0.8) * 0.9
    out = np.zeros(int(SR * (d + 0.2)))
    out[: len(lift)] += lift
    s = int(SR * 0.1)
    out[s : s + len(swish)] += swish
    e = int(SR * (d * 0.82))
    out[e : e + len(land)] += land
    return out


def thud(f=55, d=0.6):
    t = tt(d)
    out = np.sin(2 * np.pi * np.cumsum(f + 40 * np.exp(-t * 30)) / SR) * np.exp(-t / 0.14)
    n = noise_band(0.09, 100, 1100, 0.6) * 0.5
    out[: len(n)] += n
    return out


def applause(d=2.2, n=420):
    out = np.zeros(int(SR * d))
    c = clap()
    for _ in range(n):
        s = int(rng.uniform(0, d - 0.3) * SR)
        env = np.sin(np.pi * s / len(out)) ** 0.7
        out[s : s + len(c)] += c[: len(out) - s] * (0.25 + 0.75 * rng.random()) * env
    return lp(out, 5000) * 0.35


def murmur(d):
    t = tt(d)
    z = rng.standard_normal(len(t))
    band = lp(z, 900) - lp(z, 180)
    return band * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t) * np.sin(2 * np.pi * 1.9 * t)) * np.clip(t / 0.6, 0, 1) * np.clip((d - t) / 0.6, 0, 1)


def groove(t0, t1, kick_g=0.78, clap_g=0.2, hat_g=0.09, bass_g=0.26, pluck_g=0.06, stabs=False):
    k0 = int(np.ceil(t0 / BEAT - 1e-6))
    k1 = int(np.floor(t1 / BEAT - 1e-6))
    for k in range(k0, k1 + 1):
        t = g(k)
        if t >= t1:
            break
        ch = chord_at(t)
        A(kick(), t, 0, kick_g)
        kicks.append(t)
        A(hat(0.01), t + BEAT / 2, 0.3, hat_g)
        A(hat(0.006), t + BEAT * 0.75, -0.3, hat_g * 0.5)
        if k % 2 == 1:
            A(clap(), t, 0, clap_g)
        A(midbass(ROOTS[ch] * 2, 0.26), t + BEAT / 2, 0, bass_g)
        for j in range(2):
            A(pluck(PLUCK[ch][(2 * k + j) % 4]), t + j * BEAT / 2, 0.35 * (-1) ** (k + j), pluck_g)
        if stabs and k % 4 == 2:
            A(stab([f * 2 for f in CHORDS[ch][:3]], 0.2), t + BEAT / 2, 0.3, 0.06)


# ───────────────────────── 0–2.5 the tap
A(noise_band(0.5, 2000, 7000, 1.2), 0.1, 0.3, 0.03)  # graphite approaching paper
A(pop(1500), 0.625, 0, 0.16)
A(noise_band(0.04, 2500, 8000, 0.5), 0.625, 0, 0.14)
A(mallet(E5 * 2, 1.4), 0.63, 0, 0.12)
A(chime(E5 * 2, 1.6), 0.66, 0.1, 0.05)
A(sub(41.2, 1.2), 0.625, 0, 0.36)
A(pad([E3, B3, E4, G4, B4], 3.0, 1.6, 0.5), 0.7, 0, 0.2)  # the pull back swells
A(riser(1.4), 1.7, 0, 0.07)
# ───────────────────────── 2.5–5 the heartbeat under the cover
for k in range(4, 8):
    A(sub(41.2, 0.4), g(k), 0, 0.2 + 0.03 * (k - 4))
for j in range(8):
    A(hat(0.005), g(6) + j * BEAT / 4, 0.3 * (-1) ** j, 0.03 + 0.008 * j)
A(noise_band(0.9, 400, 3000, 1.4), 3.2, -0.3, 0.04)  # the board through the air
A(thud(58), 4.375, -0.2, 0.34)  # the cover lands, on the beat
for k in range(5):  # the letters stand
    A(pop(900 + 90 * k), 4.1 + 0.11 * k, -0.3 + 0.15 * k, 0.05)
A(chime(D5 * 2, 0.8), 4.9, 0.2, 0.05)
# ───────────────────────── 5–23.8 the groove by day
for i, t0 in enumerate([5.0, 7.5, 10.0, 12.5, 15.0, 17.5, 20.0, 22.5]):
    A(pad(list(CHORDS[i % 4]), BAR + 0.3, 0.4, 0.6), t0, 0, 0.16)
groove(5.0, 13.125, kick_g=0.5, clap_g=0.0, hat_g=0.07, bass_g=0.19, pluck_g=0.045)  # first bars: no claps yet
groove(13.125, 23.75, kick_g=0.56, clap_g=0.15, hat_g=0.075, bass_g=0.2, pluck_g=0.045, stabs=True)
for t0 in (5.625, 9.375, 13.125, 16.875, 20.625, 28.125, 35.0):
    A(page_turn(1.2), t0, 0.2, 0.11)
A(flaps(14), 7.2, 0, 0.08)  # the swatch fan
A(chime(G5, 0.6), 8.2, 0.2, 0.05)
for k in range(16):  # the site builds
    A(blip(1700 + 160 * (k % 6), 0.045), 10.7 + k * BEAT / 4, 0.35 * ((k % 3) - 1), 0.045)
A(pop(1200), 12.57, -0.2, 0.1)  # the click
A(chime(E5 * 2, 0.6), 12.5, 0.3, 0.06)  # checked in
A(noise_band(0.9, 250, 1600, 1.0), 15.0, 0.3, 0.08)  # the pull-tab
A(flaps(12), 15.4, 0, 0.09)
A(chime(G5, 0.6), 16.0, 0.2, 0.05)
A(flaps(9), 18.0, -0.2, 0.06)  # the globe fans
for k in range(3):
    A(whoop(0.8, 300, 1400), 18.8 + 0.45 * k, -0.4 + 0.4 * k, 0.03)
A(jet(1.4), 19.0, 0.2, 0.03)
A(murmur(2.6), 21.6, 0, 0.16)  # the crowd
for k in range(8):
    A(pop(1400 + 80 * k), 22.4 + 0.19 * k, 0.5 * (-1) ** k, 0.022)
# ───────────────────────── 23.8–28 dusk: the floor drops out
A(pad([E3, G3, B3, D4], 4.6, 1.0, 1.0), 23.75, 0, 0.22)
A(hum(3.4, 55), 24.4, 0, 0.025)
A(clunk(), 24.4, 0.4, 0.12)  # the projector
for k in range(40, 45):  # a filtered heartbeat keeps time
    A(sub(41.2, 0.35), g(k), 0, 0.12)
for k in range(12):
    A(stab([E4, G4, B4], 0.18), 24.375 + k * BEAT / 2, 0.3 * (-1) ** k, 0.045 + 0.004 * k)
A(swoosh(0.7, 1500, 8000, 2), 27.2, 0, 0.04)  # the white sweep
A(chime(E5, 0.9), 27.6, 0, 0.05)
A(riser(1.2), 26.9, 0, 0.08)
# ───────────────────────── 28–32.5 the heartbeat, standby, GO
A(pad([C4 / 2, E3, G3, B3], 4.6, 1.0, 1.0), 28.1, 0, 0.2)
A(clunk(), 29.2, -0.3, 0.14)  # the LED wall
A(hum(2.4, 60), 29.3, 0, 0.03)
for k in range(45, 52):
    A(sub(41.2, 0.4), g(k), 0, 0.16 + 0.02 * (k - 45))
    A(hat(0.006), g(k) + BEAT / 2, 0.2, 0.04)
A(beep(1000, 0.16), 31.25, 0, 0.06)  # standby
A(scribble(0.75), 31.75, -0.2, 0.2)  # the pencil round GO
A(riser(1.1), 31.4, 0, 0.1)
for j in range(8):
    A(snare(), 32.5 - 0.5 + j * 0.0625, 0, 0.03 + 0.012 * j)
# ───────────────────────── 32.5 GO
A(hit(), 32.5, 0, 0.55)
groove(32.5, 35.0, kick_g=0.85, clap_g=0.24, bass_g=0.3, stabs=True)
for k in range(4):
    A(stab([E4, G4, B4, D5], 0.22), 32.5 + (k * 2 + 0.5) * BEAT, 0.3, 0.07)
A(murmur(2.2), 32.6, 0, 0.12)
# ───────────────────────── 35–39.4 the awards
A(pad([G3, B3, D4, Fs4], 4.6, 1.0, 1.4), 35.0, 0, 0.2)
groove(35.0, 39.375, kick_g=0.6, clap_g=0.16, bass_g=0.22)
for k, f in enumerate([G4, B4, D5, G5]):
    A(mallet(f), 36.6 + 0.12 * k, -0.3 + 0.2 * k, 0.16)
A(applause(2.4), 36.8, 0, 0.45)
for k in range(24):
    A(chime(2600 + 90 * (k % 7), 0.12), 36.9 + k * 0.08, 0.6 * np.sin(k), 0.02)
A(crackle(1.0, 90), 36.9, 0, 0.035)
# ───────────────────────── 39.4–41.45 the flip back, the slam
for k in range(7):
    A(flaps(6), 39.375 + k * BEAT / 2, 0.4 * np.sin(k), 0.1)
    A(noise_band(0.3, 800, 5000, 1.2), 39.4 + k * BEAT / 2, 0.3 * np.cos(k), 0.05)
for k in range(8):
    A(kick(), 39.375 + k * BEAT / 2, 0, 0.45 + 0.04 * k)
for j in range(16):  # sixteenths, then thirty-seconds into the slam
    t = 40.0 + j * BEAT / 4 if j < 8 else 41.25 + (j - 8) * BEAT / 8
    A(snare(), t, 0, 0.03 + 0.01 * j)
A(riser(1.6), 39.9, 0, 0.1)
A(thud(46, 0.9), 42.2, 0, 0.5)  # the cover shuts
A(sub(36.7, 1.0), 42.2, 0, 0.35)
A(noise_band(0.5, 300, 4000, 0.6), 42.2, 0, 0.08)
# ───────────────────────── the full stop glows, the flood, the lockup
A(chime(E5 * 2, 1.4), 42.45, 0, 0.07)
A(pad([E3, B3, E4, G4, B4], 1.6, 0.8, 0.4), 42.3, 0, 0.18)
A(swoosh(0.6, 400, 3500, 2), 43.15, 0, 0.06)
HOME = 43.75
H = lambda tv: HOME + max(0.0, (tv - 1.2) / 1.25)  # noqa: E731  (Home's clock)
A(hit(), HOME, 0, 0.45)
A(swoosh(0.8, 300, 2400, 3), H(1.85), 0.3, 0.08)
A(chime(1318.51, 0.25), H(2.1), 0.4, 0.05)
A(chime(1046.5, 0.7), H(2.62), -0.2, 0.1)
A(swoosh(0.7, 600, 3500, 3), H(3.0), 0, 0.07)
A(sub(60, 0.4), H(3.55), 0, 0.22)
A(pad([98.0, 146.83, 196.0, 246.94, 293.66], 3.0, 0.6, 1.2), H(3.9), 0, 0.42)
A(noise_band(0.8, 2500, 6000), H(3.95), 0, 0.08)
for i in range(15):
    A(hat(0.006), H(4.05) + i * 0.04, -0.7 + i * 0.1, 0.045)
A(pop(2093), H(4.9), 0.6, 0.07)
for k, f in enumerate([E4 * 2, G4 * 2, B4 * 2, D5 * 2]):  # the mark blooms back
    A(mallet(f, 1.2), HOME + 3.3 + 0.07 * k, -0.3 + 0.2 * k, 0.08)
A(pad([E3, B3, E4, G4, B4], 2.4, 0.6, 1.4), HOME + 3.3, 0, 0.2)
A(chime(E5 * 2, 1.4), HOME + 4.2, 0, 0.05)

# ───────────────────────── sidechain, room tone, master
# ───────────────────────── the cold open (film 0–1.25 = book 32.72–33.97) and the rewind (1.25–2.5)
m.add(hit(), 0.0, 0, 0.36)
m.add(kick(), 0.0, 0, 0.6)
for ft in (0.405, 1.03):
    m.add(kick(), ft, 0, 0.85)
    m.add(clap(), ft, 0, 0.24)
    m.add(midbass(E2 * 2, 0.26), ft + BEAT / 2, 0, 0.3)
    m.add(hat(0.01), ft + BEAT / 2, 0.3, 0.1)
m.add(stab([E4, G4, B4, D5], 0.22), 0.1, 0.3, 0.08)
m.add(murmur(1.2), 0.05, 0, 0.14)
# the rewind: a scratch, then the whole book clattering backwards under a falling whirr
sc = tt(0.12)
m.add(noise_band(0.12, 600, 5000, 0.4) * np.sin(2 * np.pi * np.cumsum(1800 - 1500 * sc / 0.12) / SR), 1.22, 0, 0.18)
rw = tt(1.2)
u = rw / 1.2
speed = np.sin(np.pi * u) ** 0.8
whirr = np.sin(2 * np.pi * np.cumsum(180 + 1900 * speed) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (14 + 40 * speed) * rw)))
m.add(lp(whirr, 3000) * speed * 0.6, 1.28, 0, 0.12)
m.add(noise_band(1.2, 700, 6000, 1.2), 1.28, 0, 0.1)
for k in range(28):
    m.add(flaps(3), 1.3 + 1.1 * (k / 28) ** 0.9, 0.5 * np.sin(k * 1.7), 0.07)
m.add(sub(36.7, 0.5), 2.42, 0, 0.18)  # it lands; a breath of silence before the tap

m.out *= duck(m.n, [k + OFF for k in kicks] + [0.405, 1.03], 0.3, 0.12)[:, None]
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
out *= (np.clip(x / 0.01, 0, 1) * np.clip((DUR - x) / 0.8, 0, 1))[:, None]
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes((out * 32767).astype("<i2").tobytes())
print(f"wrote {sys.argv[1]}: {m.n / SR:.3f} s")
