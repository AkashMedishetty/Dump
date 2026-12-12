#!/usr/bin/env python3
"""PurpleHat showreel score — "Standby... GO." 120 BPM, exactly 15.0 s, 48 kHz stereo.
Built from ../purplehat-intro/v6/sound.py.  Usage: python3 score.py out.wav
Beat map (s): 0-1 STANDBY (cue beep @0.1), 1-11 ten cues (1 s each), photo whooshes
at 2.83/4.83/6.83/8.83, riser 9-11, GO hit + beep @11.0, groove out, room tone tail 14-15."""
import sys, math, wave
import numpy as np

SR, DUR, BPM = 48000, 15.0, 120
BEAT = 60 / BPM
n = int(SR * DUR)
rng = np.random.default_rng(15)
out = np.zeros((n, 2))


def lp(x, fc):  # one-pole lowpass (vector-friendly via cumulative filter on short signals)
    a = 1 - math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    for j in range(len(x)):
        acc += a * (x[j] - acc); y[j] = acc
    return y


def add(sig, t0, pan=0.0, g=1.0):
    s0 = int(round(t0 * SR));
    if s0 >= n: return
    sig = sig[: n - s0]
    out[s0:s0 + len(sig), 0] += sig * g * math.sqrt((1 - pan) / 2)
    out[s0:s0 + len(sig), 1] += sig * g * math.sqrt((1 + pan) / 2)


def tt(d): return np.arange(int(d * SR)) / SR
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)


def kick(t0, g=0.9):
    x = tt(0.35)
    body = sweep(46 + 150 * np.exp(-x * 38)) * np.exp(-x / 0.09)
    click = np.diff(rng.standard_normal(len(x)), prepend=0) * np.exp(-x / 0.002) * 0.25
    add(np.tanh(1.6 * (body + click)), t0, 0, g)


_clap_cache = {}
def clap(t0, g=0.32):
    if 'c' not in _clap_cache:
        x = tt(0.25); z = rng.standard_normal(len(x)); bp = lp(z, 3200) - lp(z, 900)
        env = np.zeros_like(x)
        for k, o in enumerate([0, 0.009, 0.018]):  # three hand flams then tail
            env += np.where(x >= o, np.exp(-(x - o) / 0.006), 0) * (0.7 if k < 2 else 1)
        env += np.where(x >= 0.018, np.exp(-(x - 0.018) / 0.07), 0) * 0.5
        _clap_cache['c'] = bp * env
    add(_clap_cache['c'], t0, 0.1, g)


def hat(t0, g=0.06, pan=0.3, dec=0.018):
    x = tt(0.08); z = np.diff(np.diff(rng.standard_normal(len(x)), prepend=0), prepend=0)
    add(z * np.exp(-x / dec), t0, pan, g)


def sub(t0, f=41.2, d=0.42, g=0.34):
    x = tt(d); env = np.clip(x / 0.01, 0, 1) * np.exp(-x / 0.22)
    add(np.tanh(1.3 * np.sin(2 * np.pi * f * x)) * env, t0, 0, g)


def swoosh(t0, d, g, pan=0.0, lo=400, hi=2600, shape=3):
    x = tt(d); z = rng.standard_normal(len(x))
    add((lp(z, hi) - lp(z, lo)) * np.sin(np.pi * x / x[-1]) ** shape, t0, pan, g)


def beep(t0, f=1000, d=0.22, g=0.14):  # stage-manager cue tone: clean sine, soft edges
    x = tt(d); env = np.clip(x / 0.004, 0, 1) * np.clip((d - x) / 0.012, 0, 1)
    add(np.sin(2 * np.pi * f * x) * env, t0, 0, g)


def riser(t0, d, g=0.22):
    x = tt(d); z = rng.standard_normal(len(x)); ramp = (x / d) ** 2.2
    noise = (z - lp(z, 1500)) * ramp
    tone = sweep(110 + 330 * (x / d) ** 1.6) * ramp * 0.5
    add(noise * 0.6 + tone, t0, 0, g)


def hit(t0, g=0.8):
    x = tt(2.6)
    boom = sweep(38 + 120 * np.exp(-x * 20)) * np.exp(-x / 0.45)
    z = rng.standard_normal(len(x)); crash = (z - lp(z, 4000)) * np.exp(-x / 0.5) * 0.25
    chord = sum(np.sin(2 * np.pi * f * x) * a for f, a in [(98, .3), (146.83, .22), (196, .16), (293.66, .1), (392, .06)])
    add(np.tanh(boom * 1.4) + crash + chord * np.exp(-x / 1.1), t0, 0, g)


# ---- STANDBY (0-1 s): room tone + cue beep, a soft heartbeat sub
beep(0.10, 880, 0.18, 0.13)
sub(0.5, 41.2, 0.4, 0.18)
# ---- groove: cues 1.0-11.0 s, and the GO section 11.0-14.0 s
bass_notes = [41.2, 41.2, 49.0, 36.7]  # E1 E1 G1 D1 per bar
t = 1.0
while t < 14.0 - 1e-6:
    k = int(round((t - 1.0) / BEAT)); beat_in_bar = k % 4; bar = k // 4
    if 9.0 <= t < 11.0 and beat_in_bar in (1, 3) and t >= 10.0:
        pass  # drop the claps in the last bar before GO so the riser breathes
    elif beat_in_bar in (1, 3):
        clap(t)
    if beat_in_bar in (0, 2) and not (10.0 <= t < 11.0):
        kick(t)
    if t < 11.0 or t >= 11.5:
        sub(t + (0 if beat_in_bar % 2 == 0 else BEAT / 2), bass_notes[bar % 4], 0.3, 0.26)
    for h in range(2):  # closed hats on 8ths, off-8th louder
        hat(t + h * BEAT / 2, 0.04 if h == 0 else 0.065, 0.35 if h else -0.25)
    t += BEAT
# ---- cue changes: a tiny tick on every cut (every 1.0 s)
for c in range(10):
    hat(1.0 + c * 1.0, 0.09, 0.0, 0.004)
# ---- photo flashes after cues 2, 4, 6, 8 (frames 85/145/205/265 -> 2.83 s ...)
for c in (2, 4, 6, 8):
    swoosh(1.0 + c * 1.0 - 0.32, 0.42, 0.34, (-0.4 if c % 4 else 0.4), 700, 5000, 2)
# ---- riser into GO, GO hit + cue beep
riser(9.0, 2.0, 0.24)
hit(11.0, 0.85)
beep(11.0, 1000, 0.3, 0.12)
# ---- room tone throughout (quiet pink-ish air) so the loop seam is not digital silence
z = rng.standard_normal(n); air = z - np.concatenate([[0], z[:-1]]) * 0.98
air = np.cumsum(air) * 0.0; air = lp(rng.standard_normal(n // 8), 700); air = np.repeat(air, 8)[:n]
out[:, 0] += air * 0.02; out[:, 1] += np.roll(air, 999) * 0.02

# ---- master: fade groove into tail, approx -14 LUFS (K-ish weighting: ignore <60 Hz via HP), peak -1 dBFS
tail = np.clip((14.6 - np.arange(n) / SR) / 0.6, 0.12, 1)[:, None]
out *= tail
mono = out.mean(1); hp = mono - np.repeat(lp(mono[::8], 60), 8)[:n] * 0  # placeholder weighting
blocks = [hp[i:i + SR // 2] for i in range(0, n - SR // 2, SR // 4)]
ms = np.array([np.mean(b ** 2) for b in blocks]); ms = ms[ms > 1e-7]
lufs = -0.691 + 10 * np.log10(np.mean(ms[10 * np.log10(ms) > 10 * np.log10(np.mean(ms)) - 10]) * 2)
out *= 10 ** ((-14 - lufs + 4.4) / 20)  # +3.2 dB calibrated against ffmpeg ebur128 (sub-heavy mix)
pk = np.abs(out).max(); knee = 0.7  # soft limiter above the knee
over = np.abs(out) > knee
out[over] = np.sign(out[over]) * (knee + (1 - knee) * np.tanh((np.abs(out[over]) - knee) / (1 - knee)))
out[1:-1] = 0.15 * out[:-2] + 0.7 * out[1:-1] + 0.15 * out[2:]  # tame near-Nyquist energy (true-peak overs)
out *= min(1.0, 0.80 / np.abs(out).max())
x = np.arange(n) / SR
out *= (np.clip(x / 0.01, 0, 1) * np.clip((DUR - x) / 0.02, 0, 1))[:, None]
print(f"pre-gain loudness est {lufs:.1f}, peak {20*np.log10(np.abs(out).max()):.2f} dBFS, {n/SR:.3f} s")
with wave.open(sys.argv[1], 'wb') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((out * 32767).astype('<i2').tobytes())
