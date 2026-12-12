#!/usr/bin/env python3
"""Audios 7 "Cue 7" promo score. 30 s, 120 BPM, 48 kHz stereo, pure Python (there is no numpy on this Mac).

Every sound is placed from the shared clock src/audios7/promo/grid.json, the same file the picture reads, so a
lamp blink, a cone push or a beam snap cannot drift from its sound (agentic-motion-graphics: the beat grid drives
the picture). One signature sound per cue: sub thump, servo whir + beam snap, digital shimmer, metal clunk,
crowd swell, the drop. Mastered to -14 LUFS integrated and <= -1 dBTP, measured with ffmpeg ebur128.

Usage: python3 scripts/audios7-promo/score.py public/audios7/promo/score.wav
"""
import json
import math
import os
import random
import re
import subprocess
import sys
import wave
from array import array

SR = 48000
TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
G = json.load(open(os.path.join(PROJ, "src/audios7/promo/grid.json")))
DUR = float(G["duration"])
B = 60.0 / G["bpm"]
GO = {c["q"]: float(c["go"]) for c in G["cues"]}
R = random.Random(7)
K = 1.0 / SR


def n(d):
    return int(d * SR)


def noise(d):
    r = R.random
    return [2.0 * r() - 1.0 for _ in range(n(d))]


def lp(x, fc):
    a = 1 - math.exp(-TAU * fc / SR)
    y = 0.0
    out = [0.0] * len(x)
    for i, v in enumerate(x):
        y += a * (v - y)
        out[i] = y
    return out


def hp(x, fc):
    return [a - b for a, b in zip(x, lp(x, fc))]


def bp(x, lo, hi):
    return hp(lp(x, hi), lo)


def env(x, tau, att=0.002):
    return [v * min(1.0, i * K / att) * math.exp(-i * K / tau) for i, v in enumerate(x)]


def sweep(d, f, amp):
    """Sine whose frequency follows f(t) and amplitude amp(t)."""
    out = [0.0] * n(d)
    ph = 0.0
    for i in range(len(out)):
        t = i * K
        ph += TAU * f(t) * K
        out[i] = math.sin(ph) * amp(t)
    return out


def mixl(*parts):
    m = max(len(p) for _, p in parts)
    out = [0.0] * m
    for g, p in parts:
        for i, v in enumerate(p):
            out[i] += g * v
    return out


class Mix:
    def __init__(self, d):
        self.n = n(d)
        self.L = array("d", bytes(8 * self.n))
        self.R = array("d", bytes(8 * self.n))

    def add(self, sig, t0, pan=0.0, g=1.0):
        s0 = int(round(t0 * SR))
        if s0 >= self.n:
            return
        gl, gr = g * math.sqrt((1 - pan) / 2), g * math.sqrt((1 + pan) / 2)
        L, Rr = self.L, self.R
        for i in range(max(0, -s0), min(len(sig), self.n - s0)):
            v = sig[i]
            L[s0 + i] += v * gl
            Rr[s0 + i] += v * gr


_c = {}


def cached(key, fn):
    if key not in _c:
        _c[key] = fn()
    return _c[key]


# ---------------------------------------------------------------- instruments
def kick():
    def mk():
        body = sweep(0.38, lambda t: 47 + 150 * math.exp(-t * 36), lambda t: math.exp(-t / 0.1))
        cl = hp(noise(0.006), 2500)
        for i, v in enumerate(cl):
            body[i] += 0.35 * v * (1 - i / len(cl))
        return [math.tanh(1.7 * v) for v in body]
    return cached("kick", mk)


def subthump():  # Q1: the woofer push, felt more than heard
    return cached("thump", lambda: [math.tanh(1.5 * v) for v in sweep(
        0.6, lambda t: 39 + 75 * math.exp(-t * 20), lambda t: min(1, t / 0.004) * math.exp(-t / 0.22))])


def hat(dec=0.02):
    return cached(("hat", dec), lambda: env(hp(hp(noise(max(0.06, dec * 5)), 7000), 5000), dec, 0.0004))


def clap():
    def mk():
        z = bp(noise(0.26), 900, 3400)
        out = [0.0] * len(z)
        for i, v in enumerate(z):
            t = i * K
            e = sum(math.exp(-(t - o) / 0.006) for o in (0, 0.009, 0.018) if t >= o)
            e += 0.6 * math.exp(-(t - 0.018) / 0.07) if t >= 0.018 else 0
            out[i] = v * e * 1.6
        return out
    return cached("clap", mk)


def relay():  # the cue light's relay: a dry click and a short ping
    return cached("relay", lambda: mixl((1.0, env(hp(noise(0.02), 2500), 0.003, 0.0002)),
                                        (0.5, sweep(0.05, lambda t: 1400, lambda t: min(1, t / 0.001) * math.exp(-t / 0.014)))))


def go_tone():  # GO: a clean fifth with soft edges
    d = 0.45

    def edge(t):
        return min(1, t / 0.006) * min(1, max(0, d - t) / 0.08)
    return cached("go", lambda: mixl((1.0, sweep(d, lambda t: 880, edge)),
                                     (0.45, sweep(d, lambda t: 1320, lambda t: edge(t) * math.exp(-t / 0.2)))))


def whoosh(d, lo=500, hi=4000, shape=2, rise=False):
    x = bp(noise(d), lo, hi)
    m = len(x)
    if rise:
        return [3.0 * v * (i / m) ** 2.4 for i, v in enumerate(x)]
    return [3.0 * v * math.sin(math.pi * i / m) ** shape for i, v in enumerate(x)]


def servo(d=0.7, f0=170, f1=430):  # Q2: stepper-motor whir as a head homes
    def mk():
        steps = 12

        def f(t):
            u = t / d
            q = math.floor(u * steps) / steps
            return f0 + (f1 - f0) * (0.5 - 0.5 * math.cos(math.pi * (0.6 * u + 0.4 * q)))

        def a(t):
            return min(1, t / 0.03) * min(1, max(0, d - t) / 0.1) * (0.6 + 0.4 * math.sin(TAU * 71 * t))
        s = [math.tanh(2.6 * v) * 0.55 for v in sweep(d, f, a)]
        nb = bp(noise(d), 1500, 5000)
        return [v + 0.15 * nb[i] * a(i * K) for i, v in enumerate(s)]
    return cached(("servo", d, f0, f1), mk)


def snap():  # Q2: beam snap. Crack, a falling zip, a thud
    def mk():
        d = 0.4
        return mixl((0.8, env(hp(noise(d), 3200), 0.012, 0.0002)),
                    (0.35, sweep(d, lambda t: 1400 + 7000 * math.exp(-t * 55), lambda t: math.exp(-t / 0.035))),
                    (0.7, sweep(d, lambda t: 55 + 70 * math.exp(-t * 30), lambda t: math.exp(-t / 0.09))))
    return cached("snap", mk)


def shimmer(d, notes, rate=12.0):  # Q3: square arps through a tuned comb
    out = [0.0] * n(d)
    ph = 0.0
    for i in range(len(out)):
        t = i * K
        j = int(t * rate)
        ph += notes[j % len(notes)] * K
        lt = t - j / rate
        out[i] = (0.3 if (ph % 1.0) < 0.5 else -0.3) * math.exp(-lt / 0.05) * min(1, t / 0.2) * min(1, max(0, d - t) / 0.3)
    D = int(SR / 329.63)
    for i in range(D, len(out)):
        out[i] += 0.5 * out[i - D]
    return lp(out, 6500)


def clunk():  # Q4: steel on steel. Inharmonic modes and a thud
    def mk():
        parts = [(158, 0.2, 1.0), (431, 0.1, 0.6), (887, 0.06, 0.45), (1463, 0.04, 0.32), (2207, 0.025, 0.22)]
        d = 0.7
        ring = [sum(a * math.exp(-i * K / tau) * math.sin(TAU * f * i * K) for f, tau, a in parts) for i in range(n(d))]
        th = env(lp(noise(d), 260), 0.035, 0.001)
        return [math.tanh(1.3 * (0.55 * a + 2.2 * b)) for a, b in zip(ring, th)]
    return cached("clunk", mk)


def crowd(d):  # Q5: a far crowd swelling
    x = bp(noise(d), 260, 1700)
    out = [0.0] * len(x)
    for i, v in enumerate(x):
        t = i * K
        u = t / d
        out[i] = 3.2 * v * (u ** 1.5) * min(1, max(0, d - t) / 0.25) * (0.75 + 0.25 * math.sin(TAU * 3.1 * t + 1.3 * math.sin(TAU * 0.7 * t)))
    return out


def pop(f=1200):
    return cached(("pop", f), lambda: sweep(0.08, lambda t: f * (1 + 0.6 * math.exp(-t * 80)), lambda t: math.exp(-t / 0.018)))


def crash(d=2.4):
    return cached(("crash", d), lambda: env(hp(noise(d), 4200), 0.65, 0.001))


def saw_voice(f, d, dec=0.16, fc=900):
    out = [0.0] * n(d)
    ph = 0.0
    for i in range(len(out)):
        t = i * K
        ph += f * K
        out[i] = (2 * (ph % 1.0) - 1) * min(1, t / 0.004) * math.exp(-t / dec)
    return [math.tanh(1.5 * v) for v in lp(lp(out, fc), fc * 1.5)]


def pad(freqs, d, att=0.5, rel=0.8, fc=1400):
    fs = [f * c for f in freqs for c in (0.996, 1.004)]
    phs = [R.random() for _ in fs]
    out = [0.0] * n(d)
    m = len(fs)
    for i in range(len(out)):
        t = i * K
        e = min(1, t / att) * min(1, max(0, d - t) / rel)
        s = 0.0
        for j in range(m):
            phs[j] += fs[j] * K
            s += 2 * (phs[j] % 1.0) - 1
        out[i] = s * e / m
    return lp(lp(out, fc), fc)


# ---------------------------------------------------------------- arrangement
m = Mix(DUR)
A = m.add
CH = [(164.81, 196.0, 246.94), (130.81, 164.81, 196.0), (196.0, 246.94, 293.66), (146.83, 185.0, 220.0)]  # Em C G D
ROOT = [82.41, 65.41, 98.0, 73.42]
HUSH = G["hush"]
LAND = G["land7"]

A(sweep(2.0, lambda t: 50, lambda t: min(1, t / 0.4) * min(1, max(0, 2 - t) / 0.2) * 0.5), 0, 0, 0.05)  # desk hum

for q, go in GO.items():  # STANDBY blinks, the crouch, GO
    for off in G["standby"]:
        A(relay(), go + off, 0.25, 0.3 if q in (1, 7) else 0.18)
    A(whoosh(0.5, 300, 2600, rise=True), go + G["crouch"], 0, 0.1)
    if q != 6:
        A(go_tone(), go, 0, 0.2 if q in (1, 7) else 0.12)

# groove: Q1 is the woofer's thump; from Q2 a four-on-the-floor kick; silence in the hush; drop; stop at Q7
beats = [GO[1] + k * B for k in range(int((GO[7] - GO[1]) / B))]
duck_at = []
for k, t in enumerate(beats):
    if HUSH <= t < GO[6]:
        continue
    bar = int((t - GO[1]) // (4 * B)) % 4
    if t < GO[2]:
        A(subthump(), t, 0, 0.9)
        A(whoosh(0.45, 400, 3200, 2), t + 0.02, 0.5 if k % 2 else -0.5, 0.09)  # a ring of air
    else:
        A(kick(), t, 0, 0.85)
        A(subthump(), t, 0, 0.25)
    duck_at.append(t)
    if t >= GO[1] + 2 * B * 2:  # hats and bass from 4.0
        for qd in range(2):
            A(hat(0.012 if qd == 0 else 0.035), t + qd * B / 2, -0.3 if qd == 0 else 0.3, 0.05 if qd == 0 else 0.07)
        A(saw_voice(ROOT[bar], 0.24), t + B / 2, 0, 0.2)
    if t >= GO[3] and k % 2 == 1:
        A(clap(), t, 0.1, 0.32)

bed = array("d", bytes(8 * m.n))  # chord bed, sidechained to the kick
for bar in range(10):
    t0 = GO[2] + bar * 4 * B
    if t0 >= HUSH:
        break
    p = pad(CH[bar % 4], min(4 * B + 0.1, HUSH - t0), 0.08, 0.15, 1300)
    s = n(t0)
    for i, v in enumerate(p):
        if s + i < m.n:
            bed[s + i] += v
for i in range(m.n):
    t = i * K
    last = max((b for b in duck_at if b <= t), default=-9) if i % 64 == 0 else None
    if last is not None:
        dk = 1 - 0.7 * math.exp(-(t - last) / 0.13)
    m.L[i] += bed[i] * 0.3 * dk
    m.R[i] += bed[i] * 0.3 * dk
A(pad([41.2, 61.74, 82.41], 4.0, 0.6, 0.6, 400), GO[1], 0, 0.5)  # Q1 drone

# Q2 LIGHT: heads home (servo whirs), then fire (beam snap) and chase
for j, t in enumerate(G["q2home"]):
    A(servo(0.7, 160 + 15 * j, 400 + 20 * j), t, -0.8 + 0.4 * j, 0.16)
A(snap(), G["q2fire"], 0, 0.55)
for j, t in enumerate(G["q2fire"] + 0.03 * k for k in range(1, 5)):
    A(snap(), t, -0.6 + 0.4 * j, 0.15)
for j, t in enumerate(G["q2chase"]):
    A(snap(), t, 0.6 * (-1) ** j, 0.18)

# Q3 AV: the wall wakes in a digital shimmer
A(shimmer(4.0, [659.25, 783.99, 987.77, 1318.51, 987.77, 783.99]), GO[3], -0.35, 0.22)
A(shimmer(2.0, [1318.51, 1567.98, 1975.53, 2637.02]), GO[3] + 2.0, 0.35, 0.12)

# Q4 PRODUCTION: steel locking into place on every beat
A(clunk(), GO[4], 0, 0.5)
for k in range(1, 8):
    A(clunk(), GO[4] + k * B, 0.7 * (-1) ** k, 0.22)

# Q5 SHOW: the crowd swells, confetti pops, a riser into the hush
A(crowd(HUSH - GO[5]), GO[5], 0, 0.3)
for k in range(60):
    t = GO[5] + 0.5 + R.random() * (HUSH - GO[5] - 0.6)
    A(clap(), t, R.random() * 1.6 - 0.8, 0.03 + 0.05 * ((t - GO[5]) / 3.5))
for t0 in (GO[5], GO[5] + 2.0):
    for k in range(10):
        A(pop(900 + 900 * R.random()), t0 + 0.02 * k, R.random() * 1.6 - 0.8, 0.07)
A(whoosh(1.5, 400, 6000, rise=True), HUSH - 1.5, 0, 0.18)

# Q6 DROP: the whole rig on the downbeat
A(crash(), GO[6], -0.2, 0.3)
A(crash(), GO[6] + 0.01, 0.2, 0.3)
A(pad([82.41, 123.47, 164.81, 246.94, 329.63], 2.0, 0.005, 0.5, 2600), GO[6], 0, 0.9)
A([math.tanh(1.4 * v) for v in sweep(1.6, lambda t: 36 + 110 * math.exp(-t * 18), lambda t: math.exp(-t / 0.5))], GO[6], 0, 0.6)

# Q7: dark, the GO lamp flies home and lights the 7
A(sweep(1.4, lambda t: 30 + 60 * math.exp(-t * 3), lambda t: min(1, t / 0.01) * math.exp(-t / 0.5)), GO[7], 0, 0.45)
A(whoosh(1.2, 600, 5000, 2), LAND - 1.25, -0.3, 0.2)
A(subthump(), LAND, 0, 0.8)
A(pop(2093), LAND, 0.2, 0.08)
A(sweep(2.5, lambda t: 1318.51, lambda t: min(1, t / 0.003) * math.exp(-t / 0.7)), LAND, 0.2, 0.05)
A(pad([82.41, 164.81, 207.65, 246.94, 329.63], DUR - LAND, 0.05, 2.2, 1800), LAND, 0, 0.6)  # E major: the 7 lights

# ---------------------------------------------------------------- master to -14 LUFS / -1 dBTP
L0 = array("d", bytes(8 * m.n))
R0 = array("d", bytes(8 * m.n))
_a = 1 - math.exp(-TAU * 650 / SR)
yl = yr = 0.0
for i in range(m.n):  # room tone (two decorrelated 650 Hz lowpassed noises) and the fades, streamed
    yl += _a * ((2 * R.random() - 1) - yl)
    yr += _a * ((2 * R.random() - 1) - yr)
    f = min(1, i * K / 0.005) * min(1, (DUR - i * K) / 0.3)
    L0[i] = (m.L[i] + 0.05 * yl) * f
    R0[i] = (m.R[i] + 0.05 * yr) * f
del m.L, m.R, bed
pk = max(max(abs(v) for v in L0), max(abs(v) for v in R0)) or 1.0


def write(path, L, Rr):
    a = array("h", bytes(4 * len(L)))
    for i in range(len(L)):
        a[2 * i] = int(max(-1.0, min(1.0, L[i])) * 32767)
        a[2 * i + 1] = int(max(-1.0, min(1.0, Rr[i])) * 32767)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(a.tobytes())


def measure(path):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", s)[-1])
    tp = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", s)
    return i, (float(tp[-1]) if tp and tp[-1] != "-inf" else -99.0)


def master(gain, ceil_db):
    c = 10 ** (ceil_db / 20)
    rel = math.exp(-1 / (0.06 * SR))
    L = array("d", (v * gain for v in L0))
    Rr = array("d", (v * gain for v in R0))
    e = 0.0
    for i in range(len(L)):
        a = max(abs(L[i]), abs(Rr[i]))
        e = a if a > e else e * rel
        if e > c:
            g = c / e
            L[i] *= g
            Rr[i] *= g
    return L, Rr


out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, "public/audios7/promo/score.wav")
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
gain_db, ceil_db = 20 * math.log10(0.5 / pk), -1.8
for it in range(5):
    L, Rr = master(10 ** (gain_db / 20), ceil_db)
    write(out, L, Rr)
    I, TP = measure(out)
    print(f"pass {it}: gain {gain_db:+.2f} dB ceil {ceil_db:.1f} -> I {I:.2f} LUFS, TP {TP:.2f} dBTP", flush=True)
    ok_i, ok_tp = abs(I + 14) <= 0.3, TP <= -1.0
    if ok_i and ok_tp:
        break
    gain_db += (-14 - I) * 1.1
    if not ok_tp:
        ceil_db -= (TP + 1.0) + 0.2
print(f"wrote {out}: {DUR:.1f} s, I {I:.2f} LUFS, TP {TP:.2f} dBTP")
