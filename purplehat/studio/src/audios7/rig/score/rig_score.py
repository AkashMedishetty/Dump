#!/usr/bin/env python3
"""Audios 7 — "The Rig" score. 50.4 s, 100 BPM (0.6 s/beat = 15 frames at 25 fps), 84 beats, D major.

Beat map (beats):
  0-7    COLD OPEN  a watch-movement tick per beat, air, a hairline tone; reverse swell into 8
  8-23   01 SOUND   the drop: sub + kick on every beat 8-13 (the woofer pumps on these), then half-time groove
  24-39  02 LIGHT   ignition click at 24 + 8 frames, shimmering plucked arpeggio, hats enter
  40-55  03 LED     data blips on the 16ths, pad opens, sparkle on the macro
  56-71  04 STAGE   truss clanks, chain-hoist ratchet, toms, riser 68-71
  72-83  LOGO       the hit, a held Dmaj9 with a bell as the wordmark fills, ease to silence

numpy + wave only, deterministic (seeded). Usage: /usr/bin/python3 rig_score.py out.wav
"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, hat, hit, kick, lp, pad, pluck, riser, rng, sub, swoosh  # noqa: E402
from synth2 import clank, mallet, noise_band  # noqa: E402

B = 0.6
NB = 84
DUR = NB * B
m = Mix(DUR)
A = m.add
x = np.arange(m.n) / SR


def bt(b):
    return b * B


D2, A2, B2, D3, E3, Fs3, G3, A3, B3, Cs4, D4, E4, Fs4, A4 = (
    73.42, 110.0, 123.47, 146.83, 164.81, 185.0, 196.0, 220.0, 246.94, 277.18, 293.66, 329.63, 369.99, 440.0)


def tick(f=3200):  # a watch escapement: two tiny metallic clicks
    t = np.arange(int(0.05 * SR)) / SR
    a = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.0018)
    b = np.sin(2 * np.pi * f * 1.37 * t) * np.exp(-t / 0.0012)
    out = a.copy()
    s = int(0.011 * SR)
    out[s:] += b[: len(out) - s] * 0.6
    return out


def reverse_swell(d=2.4):
    t = np.arange(int(d * SR)) / SR
    z = rng.standard_normal(len(t))
    body = (lp(z, 2600) - lp(z, 200)) * (t / d) ** 3
    tone = sum(np.sin(2 * np.pi * f * t) for f in (D3, A3, D4)) / 3 * (t / d) ** 4
    return body * 0.8 + tone * 0.5


def ratchet(n=10, gap=0.045):
    one = clank(1900)[: int(0.06 * SR)] * np.exp(-np.arange(int(0.06 * SR)) / SR / 0.01)
    out = np.zeros(int(SR * (gap * n + 0.1)))
    for i in range(n):
        s = int(SR * gap * i)
        out[s:s + len(one)] += one * (0.7 + 0.3 * rng.random())
    return out


def tom(f=98):
    t = np.arange(int(0.6 * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-t * 30)) / SR) * np.exp(-t / 0.18)


def ignite():
    t = np.arange(int(0.5 * SR)) / SR
    click = np.diff(rng.standard_normal(len(t)), prepend=0) * np.exp(-t / 0.002) * 0.8
    hum_ = np.sin(2 * np.pi * 220 * t) * np.exp(-t / 0.25) * 0.15
    return click + hum_ + swoosh(0.5, 1500, 9000, 1.0) * 0.5


kicks = []
# ── bed: air and a low D drone through the whole film, shaped per chapter ───────
air = lp(rng.standard_normal(m.n), 5000) - lp(rng.standard_normal(m.n), 1800)
air_env = 0.012 + 0.01 * np.clip((x - bt(40)) / 3, 0, 1) * np.clip((bt(56) - x) / 2, 0, 1)
m.out[:, 0] += air * air_env
m.out[:, 1] += np.roll(air, 3000) * air_env
drone = pad([D2, A2, D3], DUR - 1.0, att=3.0, rel=4.0)
A(drone, 0.4, 0, 0.5)

# ── 0-7 cold open ───────────────────────────────────────────────────────────────
for b in range(8):
    A(tick(), bt(b), -0.2 + 0.05 * b, 0.10 + 0.02 * b)
A(np.sin(2 * np.pi * Fs4 * 2 * np.arange(int(4.2 * SR)) / SR) * np.clip(np.arange(int(4.2 * SR)) / SR / 2.5, 0, 1)
  * np.clip((4.2 - np.arange(int(4.2 * SR)) / SR) / 0.6, 0, 1), 0.2, 0.3, 0.012)  # the hairline tone
A(reverse_swell(2.4), bt(8) - 2.4, 0, 0.32)

# ── 8-23 SOUND: the drop ────────────────────────────────────────────────────────
A(hit(), bt(8), 0, 0.55)
for b in range(8, 14):  # the woofer pumps on these six
    A(kick(), bt(b), 0, 0.9)
    A(sub(36.71, 0.55), bt(b), 0, 0.75)
    kicks.append(bt(b))
for b in range(14, 24, 2):  # half-time
    A(kick(), bt(b), 0, 0.8)
    kicks.append(bt(b))
for b in range(15, 24, 2):
    A(sub(36.71 if b % 4 == 3 else 41.2, 0.5), bt(b) + 0.3, 0, 0.45)
A(pad([D3, Fs3, A3, Cs4], bt(24) - bt(10), att=1.5, rel=1.8), bt(10), 0, 0.22)

# ── 24-39 LIGHT ─────────────────────────────────────────────────────────────────
A(ignite(), bt(24) + 8 / 25, 0.2, 0.5)
arp = [D4, Fs4, A4, Cs4 * 2, A4, Fs4, E4, A3]
for i in range(32):
    b = 24 + i * 0.5
    A(pluck(arp[i % 8], 0.4), bt(b), (-0.5 if i % 2 else 0.5), 0.10 + 0.04 * (i / 32))
for b in range(24, 40):
    A(kick(), bt(b), 0, 0.7 if b % 2 == 0 else 0.0)
    if b % 2 == 0:
        kicks.append(bt(b))
    A(hat(0.016), bt(b) + 0.3, 0.35, 0.10)
    A(hat(0.01), bt(b) + 0.45, -0.35, 0.05)
A(pad([D3, A3, D4, E4], bt(40) - bt(24), att=1.0, rel=1.5), bt(24), 0, 0.2)

# ── 40-55 LED ───────────────────────────────────────────────────────────────────
for i in range(64):
    b = 40 + i * 0.25
    f = [2637, 3136, 3520, 2349][(i * 3) % 4]
    t = np.arange(int(0.035 * SR)) / SR
    A(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006), bt(b), ((i * 37) % 11 - 5) / 6, 0.035)
for b in range(40, 56):
    if b % 2 == 0:
        A(kick(), bt(b), 0, 0.75)
        kicks.append(bt(b))
    A(hat(0.02), bt(b) + 0.3, 0.3, 0.09)
A(pad([B2, D3, Fs3, A3, Cs4], bt(56) - bt(40), att=1.2, rel=1.5), bt(40), 0, 0.24)
for b in (40, 44, 48, 52):
    A(mallet(Fs4 * 2, 0.9), bt(b), 0.4, 0.07)

# ── 56-71 STAGE ─────────────────────────────────────────────────────────────────
for b in (56, 58.5, 61, 64):
    A(clank(640 if b < 60 else 520), bt(b), -0.3, 0.18)
A(ratchet(12), bt(60), 0.4, 0.12)
for b in range(56, 72):
    if b % 2 == 0:
        A(kick(), bt(b), 0, 0.8)
        kicks.append(bt(b))
    if b % 4 == 3:
        A(tom(98), bt(b) + 0.3, -0.2, 0.35)
        A(tom(73), bt(b) + 0.45, 0.2, 0.3)
A(pad([G3, B3, D4, Fs4], bt(64) - bt(56), att=1.0, rel=1.0), bt(56), 0, 0.2)
A(pad([A3, Cs4, E4, A4], bt(72) - bt(64), att=1.0, rel=0.4), bt(64), 0, 0.22)
A(riser(bt(72) - bt(68)), bt(68), 0, 0.32)

# ── 72-83 LOGO ──────────────────────────────────────────────────────────────────
A(hit(), bt(72), 0, 0.8)
A(kick(), bt(72), 0, 1.0)
A(sub(36.71, 1.6), bt(72), 0, 0.7)
A(pad([D3, Fs3, A3, Cs4, E4], DUR - bt(72), att=0.2, rel=3.5), bt(72), 0, 0.3)
for i, f in enumerate((D4, Fs4, A4, Cs4 * 2, E4 * 2)):
    A(mallet(f, 2.2), bt(74) + i * 0.15, (-0.4 + 0.2 * i), 0.09)

# ── sidechain the bed under the kicks, master ───────────────────────────────────
env = np.ones(m.n)
for k in kicks:
    s = int(k * SR)
    e = int(min(m.n, s + 0.45 * SR))
    tt_ = np.arange(e - s) / SR
    env[s:e] = np.minimum(env[s:e], 1 - 0.35 * np.exp(-tt_ / 0.12))
m.out *= env[:, None] ** 0.5
fade = np.clip((DUR - x) / 2.6, 0, 1) ** 1.5
m.out *= fade[:, None]
m.out = np.tanh(m.out * 1.15) / np.tanh(1.15)
pk = np.max(np.abs(m.out))
m.out *= 10 ** (-1.0 / 20) / pk

out = sys.argv[1] if len(sys.argv) > 1 else "rig_score.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(m.out, -1, 1) * 32767).astype(np.int16).tobytes())
rms = np.sqrt(np.mean(m.out ** 2))
print(f"wrote {out}: {DUR:.1f}s, peak -1.0 dBFS, rms {20 * np.log10(rms):.1f} dBFS")
