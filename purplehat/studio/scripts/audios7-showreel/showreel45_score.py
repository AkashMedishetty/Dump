#!/usr/bin/env python3
"""Audios 7, "One day, one rig", 45 s master score. 120 BPM, 1 bar = 2 s. Every event sits on its picture time.

0-4 cold open (work light buzz, line-drawing blips, a breath) | 4.0 truss wipe | 4-6 stills on each beat, hats
6.0 the kick locks | 6-10 workshop (saw, weld crackle) | 10.0 beam sweep | 10-16 load-in (truck motor)
16.0 LED dissolve (pixel cascade) | 16-22 rig (truss clanks, chain hoist, fixtures homing) | 22.0 truss wipe
22-28 line check (a tuning sweep, the kit thins to standby) | 28.0 house lights down | 28-30 doors (crowd, heartbeat, riser)
30.0 HIT, the show | 35-37 the day in eight cuts | 37.0 LED dissolve | 38.0 HIT, the wordmark fills | tail to silence.

Mastered here: K-weighted integrated loudness (BS.1770, gated) to -14 LUFS with a look-ahead limiter at
-1.5 dBFS sample peak. numpy + wave only. Usage: python3.12 showreel45_score.py out.wav"""
import os, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synth import SR, Mix, blip, clap, hat, hit, kick, lp, pad, pluck, riser, rng, sub, swoosh  # noqa: E402
from synth2 import buzz, chime, clank, clunk, crackle, duck, flaps, mallet, midbass, motor, noise_band, pop, scribble, stab  # noqa: E402

DUR, B = 45.0, 0.5
m = Mix(DUR); A = m.add; x = np.arange(m.n) / SR
E2, G2, A2, B2, C3, D3, E3, G3, B3, D4, Fs4 = 82.41, 98.0, 110.0, 123.47, 130.81, 146.83, 164.81, 196.0, 246.94, 293.66, 369.99
CH = [(E3, G3, B3, D4), (C3, E3, G3, B3), (G3, B3, D4, Fs4), (D3, A2 * 2, 261.63, 329.63)]
ROOT = [E2, 65.41, G2, 73.42]
kicks = []

def ch_at(t):
    return int(t // 2) % 4

# room tone and warehouse hum under the whole day, gone before the sting
room = lp(rng.standard_normal(m.n), 280) * np.clip((37.0 - x) / 1.5, 0, 1) * np.clip(x / 0.6, 0, 1)
m.out[:, 0] += room * 0.04; m.out[:, 1] += np.roll(room, 2400) * 0.04
A(noise_band(37.0, 90, 150, 0.4), 0.0, 0, 0.022)

# 0-4 COLD OPEN
A(buzz(0.16), 0.5, 0, 0.16); A(clunk(), 0.5, 0, 0.09); A(buzz(0.08), 0.72, 0, 0.08)
A(sub(41.2, 1.4), 0.55, 0, 0.12)
A(pad([E3, B3], 3.6, 1.0, 1.2), 0.6, 0, 0.07)
for j in range(14):  # one blip per line group as the stage is drawn
    tl = 0.9 + j * 0.18
    A(blip(1300 + 160 * (j % 5), 0.09), tl, 0.5 * np.sin(j * 1.7), 0.035)
A(riser(1.2), 2.8, 0, 0.05)
A(swoosh(0.8, 300, 4000), 3.6, -0.2, 0.12); A(clank(560), 4.0, 0, 0.07)  # the truss flies through

# 4-6 four stills, one per beat: hats and a mallet arrive with them
for j, tc in enumerate((4.0, 4.5, 5.0, 5.5)):
    A(hat(0.012), tc, 0.3, 0.06); A(mallet(659.25 * (1, 1.122, 1.26, 1.5)[j], 0.4), tc, 0.2 * (-1) ** j, 0.035)
A(crackle(0.4, 320), 4.0, 0.4, 0.06)                        # weld sparks on the welding still
A(noise_band(0.45, 1800, 7000, 0.7), 4.5, -0.3, 0.05)       # the saw still
A(pad([E3, G3, B3], 2.2, 0.4, 0.8), 4.0, 0, 0.07)

# 6-37 the groove: locks at 6.0, thins for standby (25-28), drops out for doors (28-30), returns on the hit
k = int(6.0 / B)
while k * B < 37.0:
    t = k * B; c = ch_at(t)
    doors = 28.0 <= t < 30.0
    thin = 25.0 <= t < 28.0
    if doors:
        k += 1; continue
    if not thin or k % 4 == 0:
        A(kick(), t, 0, 0.6); kicks.append(t)
    if not thin:
        A(hat(0.008), t + B / 2, 0.3, 0.065)
        if k % 2:
            A(clap(), t, 0, 0.15)
        A(midbass(ROOT[c] * 2, 0.22), t + B / 2, 0, 0.19)
        if k % 4 == 2:
            A(stab([f * 2 for f in CH[c][:3]], 0.16), t + B / 2, 0.3, 0.05)
    k += 1
for t0 in range(6, 28, 2):
    A(pad(list(CH[ch_at(t0)]), 2.3, 0.3, 0.6), float(t0), 0, 0.075)
for t0 in range(30, 37, 2):
    A(pad(list(CH[ch_at(t0)]), 2.3, 0.2, 0.6), float(t0), 0, 0.09)

# 6-10 WORKSHOP foley
for j in range(7):
    A(crackle(0.2, 300), 6.25 + j * 0.5, 0.5 * (-1) ** j, 0.04)
A(noise_band(1.6, 1800, 7000, 0.8), 7.0, 0.3, 0.045)
A(clank(700), 8.5, -0.4, 0.05)
A(swoosh(0.8, 600, 6000), 9.6, 0.2, 0.13)                   # 10.0 beam sweep

# 10-16 LOAD-IN
A(motor(2.4), 10.2, 0, 0.07); A(noise_band(1.6, 60, 260, 1.0), 10.4, 0, 0.06)
A(clunk(), 12.5, -0.3, 0.06); A(clunk(), 14.0, 0.3, 0.05)
# 16.0 LED dissolve: a pixel cascade
A(flaps(28), 15.65, -0.3, 0.12); A(flaps(22), 15.95, 0.3, 0.10)
for j in range(10):
    A(blip(2600 - 120 * j, 0.03), 15.6 + j * 0.08, 0.6 * np.sin(j), 0.03)

# 16-22 RIG
for j, t0 in enumerate((16.5, 17.0, 18.0)):
    A(clank(520 + 50 * j), t0, 0.5 * (-1) ** j, 0.09)
A(motor(1.4), 18.6, 0, 0.05)                                # chain hoist
for j in range(10):                                         # fixtures homing
    A(blip(900 + 70 * j, 0.06), 19.6 + j * 0.15, 0.5 * (-1) ** j, 0.035)
A(swoosh(0.8, 300, 4000), 21.6, -0.2, 0.12); A(clank(600), 22.0, 0, 0.06)  # 22.0 truss wipe

# 22-28 LINE CHECK: a tuning sweep through the system, then standby
xs = np.arange(int(1.6 * SR)) / SR
sweep_sig = np.sin(2 * np.pi * 40 * (np.exp(xs * np.log(400) / 1.6) - 1) * 1.6 / np.log(400)) * np.sin(np.pi * xs / 1.6) ** 2
A(sweep_sig, 22.8, 0, 0.025)
A(noise_band(0.5, 200, 9000, 1.2), 24.6, 0, 0.03)           # pink-noise burst
A(riser(2.4), 25.6, 0, 0.04)

# 28-30 DOORS: house lights down, the room fills, one heartbeat, a breath before the hit
A(clunk(), 28.0, 0, 0.12)
A(noise_band(2.0, 400, 5000, 1.0) * np.linspace(0.3, 1, int(2.0 * SR)), 28.1, 0, 0.05)
A(kick(), 29.0, 0, 0.35); A(sub(41.2, 0.6), 29.0, 0, 0.12)
A(riser(1.6), 28.3, 0, 0.08)
A(swoosh(0.7, 500, 7000), 29.55, 0, 0.12)

# 30 THE SHOW
A(hit(), 30.0, 0, 0.42); A(sub(36.7, 1.6), 30.0, 0, 0.26)
A(noise_band(5.0, 700, 7000, 1.2), 30.1, 0, 0.045)          # the crowd
for j in range(16):                                         # a lead line over the show
    f = (E3 * 4, G3 * 4, B3 * 2 * 2, D4 * 2)[j % 4] * (1 if j < 8 else 1.122)
    A(pluck(f, 0.26), 31.0 + j * 0.25, 0.3 * np.sin(j), 0.035)
# 35-37 the day in eight cuts
for j, tc in enumerate((35.0, 35.267, 35.5, 35.767, 36.0, 36.267, 36.5, 36.767)):
    A(stab([f * 2 for f in CH[j % 4][:3]], 0.12), tc, 0.4 * (-1) ** j, 0.045); A(hat(0.01), tc, -0.3, 0.05)
A(riser(2.0), 35.0, 0, 0.07)

# 37 LED dissolve, 38 the wordmark fills (the hit lands exactly on 38.000)
A(flaps(40), 37.0, -0.3, 0.12); A(flaps(30), 37.3, 0.3, 0.10)
A(scribble(0.55), 37.4, 0, 0.05)                            # the truss outline draws
A(hit(), 38.0, 0, 0.5); A(sub(36.7, 2.0), 38.0, 0, 0.3)
for j, f_ in enumerate((659.25, 783.99, 987.77, 1318.5)):
    A(mallet(f_, 1.0), 38.25 + j * 0.25, 0.25 * (-1) ** j, 0.07)
A(pad([E3, B3, 329.63, 392.0, 493.88], 6.6, 0.5, 3.0), 38.0, 0, 0.15)
A(pop(1100), 39.0, 0, 0.06); A(chime(987.77, 1.8), 39.6, 0, 0.05); A(chime(1318.5, 1.6), 40.4, 0.2, 0.035)

m.out[: int(37 * SR)] *= duck(int(37 * SR), kicks, 0.26, 0.12)[:, None]
pre = m.out * (np.clip(x / 0.2, 0, 1) * np.clip((DUR - x) / 1.6, 0, 1))[:, None]


def k_weight(y):
    """BS.1770 K-weighting (48 kHz biquads), applied in the frequency domain."""
    n = len(y); size = 1 << (n + 4096).bit_length()
    w = np.exp(-1j * np.linspace(0, np.pi, size // 2 + 1))
    def H(b, a):
        return (b[0] + b[1] * w + b[2] * w * w) / (1 + a[0] * w + a[1] * w * w)
    h = H((1.53512485958697, -2.69169618940638, 1.19839281085285), (-1.69065929318241, 0.73248077421585))
    h *= H((1.0, -2.0, 1.0), (-1.99004745483398, 0.99007225036621))
    return np.fft.irfft(np.fft.rfft(y, size) * h, size)[:n]


def lufs(st):
    yw = np.stack([k_weight(st[:, c]) for c in range(2)], 1)
    e = np.concatenate([[0.0], np.cumsum((yw ** 2).sum(1))])
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    starts = np.arange(0, len(yw) - blk, hop)
    z = (e[starts + blk] - e[starts]) / blk
    lj = -0.691 + 10 * np.log10(z + 1e-12)
    z1 = z[lj > -70]
    rel = -0.691 + 10 * np.log10(z1.mean()) - 10
    z2 = z[(lj > -70) & (lj > rel)]
    return -0.691 + 10 * np.log10(z2.mean())


def tp_env(st):
    """Per-sample true-peak estimate from a 4x band-limited upsample."""
    n = len(st); size = 1 << (n - 1).bit_length(); env = np.zeros(n)
    for c in range(2):
        up = np.fft.irfft(np.fft.rfft(st[:, c], size), size * 4) * 4
        env = np.maximum(env, np.abs(up[: n * 4]).reshape(n, 4).max(1))
    return env


def limit(st, ceil):
    pk = tp_env(st)
    bs = 32; nb = len(pk) // bs + 1
    blocks = np.pad(pk, (0, nb * bs - len(pk))).reshape(nb, bs).max(1)
    # window covers the previous block too, so the gain interpolated between two block starts is safe for both
    look = np.max(np.stack([np.roll(blocks, -i) for i in range(-1, 5)]), 0)
    tgt = np.minimum(1.0, ceil / np.maximum(look, 1e-9))
    g = np.empty_like(tgt); rel = 1 - np.exp(-bs / (0.08 * SR)); cur = 1.0
    for i, v in enumerate(tgt):
        cur = v if v < cur else cur + (v - cur) * rel
        g[i] = cur
    g = np.convolve(g, np.ones(3) / 3, mode="same"); g = np.minimum(g, tgt)
    gs = np.interp(np.arange(len(pk)), np.arange(nb) * bs, g)
    out = st * gs[:, None]
    return np.clip(out, -ceil, ceil)


TARGET, CEIL = -14.0, 10 ** (-2.0 / 20)
out = pre / np.abs(pre).max()
knee = 0.55  # round the transients first so the limiter works less
o = np.abs(out) > knee
out[o] = np.sign(out[o]) * (knee + (1 - knee) * np.tanh((np.abs(out[o]) - knee) / (1 - knee)))
out *= 0.5 / np.abs(out).max()
for _ in range(4):
    L = lufs(limit(out, CEIL))
    out = out * 10 ** ((TARGET - L) / 20)
out = limit(out, CEIL)
L = lufs(out)
with wave.open(sys.argv[1], "wb") as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((out * 32767).astype("<i2").tobytes())
print(f"wrote {sys.argv[1]}  {DUR}s  integrated {L:.2f} LUFS  sample peak {20*np.log10(np.abs(out).max()):.2f} dBFS")
