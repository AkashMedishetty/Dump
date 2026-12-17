#!/usr/bin/env python3
"""
Score + sound design for PheHook-speaker-overtime "20 Minutes, They Said" (17.9 s, 100 bpm, D minor -> F major).

Everything is synthesised here with numpy/scipy (no samples, nothing third-party). Cue times come from
timeline.json, the file the picture reads, so every hit lands on its frame (100 bpm = 18 frames a beat).

  hook     0.0   first-frame slam (kick + clock tick), the zero buzzer, two electrical flicker zaps, then ONE
                 ominous tick (pitched-down wood block, long room, sub drop, low drone) on "-0:01"
  setup    1.2   a clock tick-tock on the 8ths and a pizzicato bass ostinato (Dm); impact on the giant "20",
                 a marker swipe on the strike-through
  cards    3.0   a paper SLAP + thump per cue card, each heavier, each with a stab that climbs the tension
                 (Dm, Bb, Gm, A7, Dm over a sub); claps from card 3, 16th hats from card 4, steam hiss on LUNCH
  ramp     7.0   riser + clock ticks accelerating to a buzz (the timer speed-ramps), SLAM on -8:12
  silence  9.0   hard digital silence; one bass hit at 9.6 s ("-8:13")
  board   10.0   whip pan, then the groove comes back in F major; a clack on every split-flap flip, the LUNCH row
                 rattles but holds, a marker ring, the pin's pop with the brand's two rebounds
  payoff  12.6   an impact per line, the dot hop, then the end card: three pitched dot pops, bell, F major pad

Master: peak limiter, then gain to -14 LUFS integrated, true peak <= -1 dBTP.
usage: python3 score.py [out.wav]
"""
import json, os, subprocess, sys, tempfile, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
FPS, BPM, FRAMES = TL["fps"], TL["bpm"], TL["frames"]
SR = 48000
DUR = FRAMES / FPS
N = int(DUR * SR)
BEAT = 60 / BPM
rng = np.random.default_rng(812)

MUS = np.zeros((2, N))
FX = np.zeros((2, N))


def sec(f):
    return f / FPS


def tt(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return rng.standard_normal(int(d * SR))


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="low", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, btype="high", fs=SR, output="sos"), x)


def add(bus, sig, t, gain=1.0, pan=0.0):
    """mono (or stereo 2xN) signal into a bus at t seconds, constant-power pan"""
    i = int(round(t * SR))
    if sig.ndim == 1:
        a = (pan + 1) * np.pi / 4
        sig = np.vstack([sig * np.cos(a), sig * np.sin(a)]) * np.sqrt(2)
    if i < 0:
        sig, i = sig[:, -i:], 0
    if i >= N:
        return
    sig = sig[:, : N - i]
    bus[:, i : i + sig.shape[1]] += sig * gain


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def svf_sweep(x, f0, f1, q=0.7, mode="bp", curve=2.0):
    """state-variable filter with an exponential cutoff sweep f0 -> f1 (per sample)"""
    n = len(x)
    u = (np.arange(n) / max(1, n - 1)) ** curve
    fc = f0 * (f1 / f0) ** u
    g = np.tan(np.pi * np.minimum(fc, SR * 0.45) / SR)
    k = 1 / q
    ic1 = ic2 = 0.0
    out = np.empty(n)
    for i in range(n):
        gi = g[i]
        a1 = 1 / (1 + gi * (gi + k))
        v3 = x[i] - ic2
        v1 = a1 * ic1 + gi * a1 * v3
        v2 = ic2 + gi * v1
        ic1 = 2 * v1 - ic1
        ic2 = 2 * v2 - ic2
        out[i] = v1 if mode == "bp" else v2 if mode == "lp" else x[i] - k * v1 - v2
    return out


# ------------------------------------------------------------------ instruments

def kick(gain=1.0, punch=1.0, length=0.42):
    t = tt(length)
    f = 46 + 130 * punch * np.exp(-t / 0.028) + 30 * np.exp(-t / 0.12)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / (0.16 + 0.08 * punch))
    click = hp(noise(0.006), 2500) * np.exp(-tt(0.006) / 0.0015) * 0.6
    body[: len(click)] += click
    return np.tanh(body * 1.6) * gain


def sub_boom(length=1.6, f0=58, f1=34):
    t = tt(length)
    f = f1 + (f0 - f1) * np.exp(-t / 0.35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55) * np.minimum(1, t / 0.004)


def clap(gain=1.0):
    out = np.zeros(int(0.25 * SR))
    for d in (0, 0.009, 0.018):
        b = bp(noise(0.012), 900, 2600) * np.exp(-tt(0.012) / 0.004)
        i = int(d * SR)
        out[i : i + len(b)] += b
    tail = bp(noise(0.22), 1000, 3500) * np.exp(-tt(0.22) / 0.06) * 0.6
    out[int(0.026 * SR) : int(0.026 * SR) + len(tail)] += tail[: len(out) - int(0.026 * SR)]
    return out * gain * 0.9


def snare(gain=1.0, length=0.16):
    t = tt(length)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.03) * 0.5
    nz = bp(noise(length), 1500, 7000) * np.exp(-t / 0.05)
    return (tone + nz) * gain


def hat(gain=1.0, open_=False):
    d = 0.18 if open_ else 0.045
    t = tt(d)
    return hp(noise(d), 7500, 4) * np.exp(-t / (0.06 if open_ else 0.012)) * gain


def saw(f, d, harm=18):
    t = tt(d)
    out = np.zeros(len(t))
    for h in range(1, harm + 1):
        if f * h > SR * 0.45:
            break
        out += np.sin(2 * np.pi * f * h * t) / h
    return out * 0.6


def bass_note(m, d):
    t = tt(d)
    f = mtof(m)
    s = saw(f, d, 10) + 0.8 * np.sin(2 * np.pi * f * t)
    env = np.minimum(1, t / 0.004) * np.exp(-t / 0.22)
    return lp(s * env, 520) * 0.9


def stab(notes, d=0.22, bright=2200):
    t = tt(d)
    L = np.zeros(len(t))
    R = np.zeros(len(t))
    for m in notes:
        L += saw(mtof(m) * 1.003, d, 12)
        R += saw(mtof(m) * 0.997, d, 12)
    env = np.minimum(1, t / 0.003) * np.exp(-t / 0.07)
    return np.vstack([lp(L * env, bright), lp(R * env, bright)]) * 0.22


def pad(notes, d, att=0.25):
    t = tt(d)
    L = np.zeros(len(t))
    R = np.zeros(len(t))
    for i, m in enumerate(notes):
        f = mtof(m)
        L += np.sin(2 * np.pi * f * 1.002 * t + i) + 0.3 * np.sin(4 * np.pi * f * t)
        R += np.sin(2 * np.pi * f * 0.998 * t + 2 * i) + 0.3 * np.sin(4 * np.pi * f * t + 1)
    env = np.minimum(1, t / att) * np.minimum(1, (d - t) / 0.6)
    return np.vstack([L, R]) * env * 0.08


def bell(m, d=1.6):
    t = tt(d)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.3) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.12)
    return s * np.exp(-t / 0.5) * np.minimum(1, t / 0.002) * 0.35


def pop(m, gain=1.0, length=0.09):
    """bubbly message pop: a fast upward chirp around note m, plus a tiny click"""
    t = tt(length)
    f0 = mtof(m)
    f = f0 * (0.55 + 0.6 * (1 - np.exp(-t / 0.012)))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.028) * np.minimum(1, t / 0.0015)
    c = hp(noise(0.004), 3000) * np.exp(-tt(0.004) / 0.001) * 0.25
    s[: len(c)] += c
    return s * gain


def tick(m=96, gain=1.0):
    t = tt(0.03)
    return (np.sin(2 * np.pi * mtof(m) * t) * 0.6 + hp(noise(0.03), 4000) * 0.4) * np.exp(-t / 0.006) * gain


def key_tap(gain=1.0):
    t = tt(0.05)
    thock = np.sin(2 * np.pi * 220 * t) * np.exp(-t / 0.012) * 0.5
    clk = bp(noise(0.05), 2500, 9000) * np.exp(-t / 0.004)
    return (thock + clk) * gain


def whoosh(d, f0=300, f1=4000, gain=1.0, curve=1.6, q=1.2):
    x = noise(d)
    y = svf_sweep(x, f0, f1, q=q, mode="bp", curve=curve)
    t = tt(d)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return y * env * gain * 0.5


def thud(gain=1.0):
    t = tt(0.5)
    body = np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.12)
    slap = bp(noise(0.5), 300, 3000) * np.exp(-t / 0.018) * 0.7
    return np.tanh((body + slap) * 1.8) * gain


def chime(ms, gain=1.0):
    out = np.zeros(int(0.6 * SR))
    for i, m in enumerate(ms):
        b = bell(m, 0.5)
        j = int(i * 0.07 * SR)
        out[j : j + len(b)] += b[: len(out) - j]
    return out * gain


def crash(d=1.8, gain=1.0):
    t = tt(d)
    return hp(noise(d), 4500, 2) * np.exp(-t / 0.45) * gain * 0.5


def reverb(x, mix=0.25, size=1.0):
    """small Schroeder room for the fx bus (stereo in, stereo out)"""
    out = np.zeros_like(x)
    for ch in range(2):
        acc = np.zeros(x.shape[1])
        for d, g in ((1557, 0.8), (1617, 0.79), (1491, 0.78), (1422, 0.77)):
            D = int(d * size * (1 + 0.013 * ch))
            a = np.zeros(D + 1)
            a[0], a[D] = 1, -g
            acc += lfilter([1], a, x[ch])
        for d, g in ((225, 0.5), (556, 0.5)):
            b = np.zeros(d + 1)
            b[0], b[d] = -g, 1
            a = np.zeros(d + 1)
            a[0], a[d] = 1, -g
            acc = lfilter(b, a, acc)
        out[ch] = lp(acc, 6000) * 0.12
    return x * (1 - mix) + out * mix * 4


# ------------------------------------------------------------------ extra instruments

def wood(m=79, gain=1.0, length=0.12):
    """clock tick: a pitched wood-block knock"""
    t = tt(length)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.018) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t / 0.008)
    c = bp(noise(length), 2000, 8000) * np.exp(-t / 0.003) * 0.6
    return (s + c) * gain


def pizz(m, d=0.3, gain=1.0):
    t = tt(d)
    f = mtof(m)
    s = saw(f, d, 14) * 0.6 + np.sin(2 * np.pi * f * t)
    env = np.minimum(1, t / 0.002) * np.exp(-t / 0.09)
    return lp(s * env, 1400) * gain * 0.8


def slap(gain=1.0, size=1.0):
    """paper/card slap: a sharp broadband crack, a papery body and a low thump"""
    t = tt(0.35)
    crack = hp(noise(0.35), 1800) * np.exp(-t / (0.006 * size)) * 1.2
    body = bp(noise(0.35), 400, 2500) * np.exp(-t / (0.03 * size)) * 0.8
    thump = np.sin(2 * np.pi * np.cumsum(60 + 120 * np.exp(-t / 0.015)) / SR) * np.exp(-t / (0.07 * size)) * 0.9
    return np.tanh((crack + body + thump) * 1.4) * gain


def zap(gain=1.0, length=0.07):
    """electrical flicker: a 100 Hz buzz with crackle"""
    t = tt(length)
    buzz = np.sign(np.sin(2 * np.pi * 100 * t)) * 0.4 + np.sin(2 * np.pi * 300 * t) * 0.3
    cr = hp(noise(length), 3000) * (rng.random(len(t)) > 0.7) * 0.8
    return lp((buzz + cr) * np.exp(-t / 0.03), 6000) * gain


def buzzer(gain=1.0, length=0.22):
    t = tt(length)
    s = np.sign(np.sin(2 * np.pi * 880 * t)) * 0.3 + np.sin(2 * np.pi * 1760 * t) * 0.2
    return lp(s, 4000) * np.minimum(1, t / 0.003) * np.minimum(1, (length - t) / 0.02) * gain


def clack(gain=1.0, m=0):
    """split-flap flip: a plastic click + tiny body"""
    t = tt(0.05)
    k = 2 ** (m / 12)
    c = bp(noise(0.05), 1600 * k, 6000 * k) * np.exp(-t / 0.005)
    b = np.sin(2 * np.pi * 520 * k * t) * np.exp(-t / 0.008) * 0.4
    return (c + b) * gain


def marker(d, gain=1.0):
    t = tt(d)
    x = bp(noise(d), 2500, 7500) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    return x * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7 * gain * 0.4


def hiss(d, gain=1.0):
    t = tt(d)
    return bp(noise(d), 3500, 9000) * np.minimum(1, t / 0.05) * np.exp(-t / (d * 0.45)) * gain * 0.4


def drone(m, d, gain=1.0):
    t = tt(d)
    f = mtof(m)
    L = saw(f * 1.004, d, 10) + saw(f * 0.5, d, 6)
    R = saw(f * 0.996, d, 10) + saw(f * 0.5 * 1.002, d, 6)
    env = np.minimum(1, t / 0.01) * np.exp(-t / (d * 0.5))
    return np.vstack([lp(L * env, 500), lp(R * env, 500)]) * gain * 0.3


# ------------------------------------------------------------------ the arrangement

HK, SU, BD, PO, E = TL["hook"], TL["setup"], TL["board"], TL["payoff"], TL["end"]
kicks = []
D2, F2, G2, A2, Bb1, C2 = 38, 41, 43, 45, 34, 36

# --- hook
add(FX, kick(1.2, 1.3), 0.0)
add(FX, sub_boom(0.6, 72, 40) * 0.7, 0.0)
add(FX, wood(84, 0.9), 0.0, pan=0.1)
add(FX, whoosh(0.2, 4000, 500, 0.6, q=1.3), 0.0)
add(FX, wood(86, 1.0), sec(HK["zero"]), pan=0.1)
add(FX, buzzer(0.35, 0.2), sec(HK["zero"]) + 0.02)
for zf in HK["flicker"] + [HK["blue"]]:
    add(FX, zap(0.7, 0.06), sec(zf), pan=-0.2)
# the ONE ominous tick: pitched-down knock, long room, sub drop, low drone
mt = sec(HK["minus"])
add(FX, wood(55, 1.6, 0.4), mt)
add(FX, kick(1.0, 0.7, 0.6), mt)
add(FX, sub_boom(1.4, 55, 30) * 1.1, mt)
add(MUS, drone(26, 1.2, 1.4), mt)
add(FX, whoosh(0.3, 3000, 300, 0.7, q=1.5), sec(HK["shrink"][0]))

# --- setup groove: tick-tock on 8ths + pizzicato ostinato (Dm), 36 -> cards
def tick_tock(t0, t1, gain=0.35, sixteenths=False):
    t, k = t0, 0
    step = BEAT / 4 if sixteenths else BEAT / 2
    while t < t1 - 1e-6:
        add(FX, wood(91 if k % 2 == 0 else 86, gain * (1.0 if k % 2 == 0 else 0.75), 0.06), t, pan=0.35 if k % 2 == 0 else -0.35)
        t += step
        k += 1

OST = [D2, D2 + 12, F2, D2, A2, D2 + 12, G2, F2]
def ostinato(t0, t1, roots, gain=0.8):
    t, k = t0, 0
    while t < t1 - 1e-6:
        bar = int((t - t0) / (4 * BEAT))
        tr = roots[bar % len(roots)]
        add(MUS, pizz(OST[k % 8] + tr, 0.28, gain), t)
        t += BEAT / 2
        k += 1

ts, tc = sec(SU["line"]), sec(TL["cards"][0])
tick_tock(ts, sec(TL["ramp"][0]))
ostinato(ts, tc, [0])
for b in range(int(round((tc - ts) / BEAT))):
    t = ts + b * BEAT
    if b % 2 == 0:
        add(FX, kick(0.6, 0.8), t); kicks.append(t)
for k in range(3):
    add(FX, pop(74 + 3 * k, 0.35, 0.06), sec(SU["line"] + 3 * k), pan=-0.2)
t20 = sec(SU["twenty"])
add(FX, kick(1.2, 1.2), t20); kicks.append(t20)
add(FX, sub_boom(0.8, 64, 36) * 0.8, t20)
add(FX, snare(0.6, 0.2), t20)
add(FX, whoosh(0.13, 600, 3000, 0.6)[::-1], t20 - 0.13)
add(FX, pop(81, 0.4, 0.06), sec(SU["minutes"]))
add(FX, marker(0.24, 1.6), sec(SU["strike"]), pan=0.2)
add(FX, whoosh(0.22, 500, 6000, 1.0, q=1.4), sec(SU["out"][0]) - 0.02)

# --- cards
STABS = [[62, 65, 69], [58, 62, 65, 70], [55, 58, 62, 67], [57, 61, 64, 67, 70], [50, 62, 65, 69, 74]]
ROOTS = [D2, Bb1, G2 - 12, A2 - 12, D2 - 12]
for i, cf in enumerate(TL["cards"]):
    t0 = sec(cf)
    add(FX, whoosh(0.2, 300, 2500, 0.35 + 0.1 * i, q=1.2), t0 - 0.2, pan=0.1 * (i % 2 * 2 - 1))
    add(FX, slap(0.7 + 0.12 * i, 1.0 + 0.25 * i), t0, pan=0.08 * (i % 2 * 2 - 1))
    add(FX, kick(0.8 + 0.1 * i, 1.0 + 0.1 * i), t0); kicks.append(t0)
    if i >= 2:
        add(FX, sub_boom(0.7 + 0.2 * i, 60, 34) * (0.4 + 0.15 * i), t0)
        add(FX, crash(1.2, 0.3 + 0.12 * i), t0)
    add(MUS, stab(STABS[i], 0.35 + 0.05 * i, 1600 + 500 * i) * (1.0 + 0.25 * i), t0)
    add(MUS, bass_note(ROOTS[i] + 12, 0.5) * 0.9, t0)
# groove under the cards, growing
c0, r0 = sec(TL["cards"][0]), sec(TL["ramp"][0])
ostinato(c0, r0, [0, -4, -7, -5], 0.75)
b = 0
t = c0
while t < r0 - 1e-6:
    card = sum(1 for cf in TL["cards"] if sec(cf) <= t + 1e-6)
    if all(abs(t - sec(cf)) > 0.01 for cf in TL["cards"]):
        add(FX, kick(0.75, 0.9), t); kicks.append(t)
    if b % 2 == 1 and card >= 3:
        add(FX, clap(0.7), t, pan=0.05)
    if card >= 4:
        for q in (1, 3):
            add(FX, hat(0.18), t + q * BEAT / 4, pan=-0.3)
    add(FX, hat(0.28, open_=card >= 4), t + BEAT / 2, pan=0.3)
    t += BEAT
    b += 1
lunch = sec(TL["cards"][4])
add(FX, hiss(sec(TL["ramp"][1]) - lunch, 0.9), lunch + 0.05, pan=-0.15)

# --- ramp: riser + accelerating ticks, SLAM on -8:12
ra, rb = sec(TL["ramp"][0]), sec(TL["ramp"][1])
rd = rb - ra
r = svf_sweep(noise(rd), 300, 9000, q=2.0, mode="bp", curve=1.8) * np.linspace(0.05, 1, int(rd * SR)) ** 2 * 0.55
add(FX, r, ra, 0.8)
t = tt(rd)
fsw = 73 * 2 ** (2.5 * (t / rd) ** 1.6)
rs = np.sin(2 * np.pi * np.cumsum(fsw) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(fsw) / SR)
add(MUS, np.vstack([rs, rs]) * (t / rd) ** 1.5 * 0.2, ra)
tr, k = ra, 0
while tr < rb - 0.02:
    u = (tr - ra) / rd
    add(FX, wood(86 + int(8 * u), 0.25 + 0.35 * u, 0.04), tr, pan=0.3 * np.sin(k))
    tr += 0.3 * (1 - u) ** 2.2 + 0.022
    k += 1
add(FX, kick(1.4, 1.4), rb); kicks.append(rb)
add(FX, sub_boom(1.0, 60, 32) * 1.2, rb)
add(FX, crash(1.0, 1.0), rb)
add(FX, wood(60, 1.3, 0.3), rb)
add(MUS, stab([38, 50, 53, 57, 62], 0.5, 2600) * 2.0, rb)

# --- silence, then one bass hit
sil = sec(TL["silence"])
tb = sec(TL["bass"])
add(FX, sub_boom(1.3, 48, 36) * 1.7, tb)
add(FX, kick(0.7, 0.5, 0.5), tb)
add(FX, wood(57, 0.5, 0.2), tb)

# --- whip pan
wa, wb = sec(TL["whip"][0]), sec(TL["whip"][1])
wh = whoosh(wb - wa + 0.06, 200, 7000, 1.8, curve=1.2, q=0.9)
pans = np.linspace(-0.8, 0.8, len(wh))
a = (pans + 1) * np.pi / 4
add(FX, np.vstack([wh * np.cos(a), wh * np.sin(a)]) * np.sqrt(2), wa)
add(FX, kick(0.9, 1.0), wb); kicks.append(wb)

# --- board: groove in F major, a clack on every flip
F_CH = {0: (41, [57, 60, 64, 65]), 1: (36, [55, 60, 64, 67]), 2: (38, [57, 60, 62, 65]), 3: (34, [58, 62, 65, 69])}  # Fmaj7 C Dm Bb
b0 = wb
bend = sec(PO["lines"][0])
t, bt = b0, 0
while t < bend - 1e-6:
    root, voicing = F_CH[(bt // 4) % 4]
    add(FX, kick(0.8, 0.9), t); kicks.append(t)
    if bt % 2 == 1:
        add(FX, clap(0.55), t, pan=0.05)
    add(FX, hat(0.25), t + BEAT / 2, pan=0.3)
    add(FX, hat(0.12), t + BEAT / 4, pan=-0.3)
    add(FX, hat(0.12), t + 3 * BEAT / 4, pan=-0.3)
    add(MUS, bass_note(root, BEAT * 0.45), t, 0.85)
    add(MUS, bass_note(root + 12, BEAT * 0.4), t + BEAT / 2, 0.5)
    add(MUS, stab(voicing, 0.18, 2400), t + BEAT / 2, 0.8)
    t += BEAT
    bt += 1

def strip(s):
    return s.replace("|", "")
nclack = 0
for rI, row in enumerate(BD["before"]):
    a_, b_ = strip(row), strip(BD["after"][rI])
    for c in range(len(a_)):
        if a_[c] == b_[c]:
            continue
        cycles = 3 + ((rI * 7 + c * 3) % 4)
        start = BD["rowStart"][rI] + c * BD["stagger"]
        for k in range(cycles):
            fr = start + k * BD["step"]
            add(FX, clack(0.5 if k < cycles - 1 else 0.75, (c % 5) - 2 + (k == cycles - 1) * 3), sec(fr) + rng.uniform(0, 0.012), pan=-0.6 + 1.2 * c / 12)
            nclack += 1
# the lunch row rattles but holds
j0, j1 = BD["jitter"]
for fr in range(j0, j1, 2):
    add(FX, clack(0.12, -5), sec(fr) + rng.uniform(0, 0.02), pan=0.0)
add(FX, marker(sec(BD["ring"][1]) - sec(BD["ring"][0]), 1.2), sec(BD["ring"][0]), pan=0.1)
# pin: pop + the brand's two rebounds
pt = sec(BD["pin"])
for k, (dt, g) in enumerate(((0, 1.0), (0.155, 0.4), (0.245, 0.16))):
    add(FX, pop(77, 0.95 * g, 0.1), pt + dt, pan=0.25)
add(FX, chime([84, 89], 0.5), pt + 0.03, pan=0.25)
add(FX, whoosh(0.22, 400, 5000, 0.9, q=1.3), sec(PO["lines"][0] - 6))

# --- payoff: an impact per line, the dot hop, the landing
for i, lf in enumerate(PO["lines"]):
    t0 = sec(lf)
    add(FX, kick(1.2, 1.2), t0); kicks.append(t0)
    add(FX, sub_boom(0.9 if i == 0 else 0.5, 60, 34) * (1.0 if i == 0 else 0.6), t0)
    add(FX, snare(0.55, 0.18), t0)
    add(FX, bp(noise(0.25), 200, 2500) * np.exp(-tt(0.25) / 0.04) * 0.5, t0)
add(FX, crash(1.8, 0.8), sec(PO["lines"][0]))
add(MUS, stab([41, 53, 57, 60, 64], 0.6, 3000) * 1.4, sec(PO["lines"][0]))
add(MUS, pad([53, 57, 60, 64], sec(E["heroDepart"]) - sec(PO["lines"][0]) + 0.3, 0.05), sec(PO["lines"][0]), 1.6)
add(FX, whoosh(0.4, 600, 4000, 0.5, q=2), sec(PO["hop"][0]), pan=0.2)
for k, (dt, g) in enumerate(((0, 1.0), (0.12, 0.3))):
    add(FX, pop(81, 0.8 * g, 0.08), sec(PO["hop"][1]) + dt, pan=0.3)
add(FX, whoosh(0.35, 4000, 400, 0.6, q=1.2)[::-1], sec(PO["out"]))

# --- end card: resolve to Fmaj9, three pitched dot pops with soft rebounds, bell under the tagline
te = sec(E["heroDepart"])
add(FX, kick(0.9, 1.0), sec(E["dots"][0])); kicks.append(sec(E["dots"][0]))
add(FX, crash(2.0, 0.45), sec(E["dots"][0]))
add(MUS, pad([41, 48, 55, 57, 60, 64, 67], DUR - te + 0.1, 0.08), te, 2.4)
add(MUS, bass_note(29, 1.8) * 0.8, sec(E["dots"][0]))
for i, df in enumerate(E["dots"]):
    t0 = sec(df)
    m = [77, 81, 84][i]
    for k, (dt, g) in enumerate(((0, 1.0), (0.11, 0.35), (0.18, 0.15))):
        add(FX, pop(m, 0.95 * g, 0.08), t0 + dt, pan=-0.3 + 0.3 * i)
add(FX, bell(77, 2.2) * 1.1, sec(E["dots"][2]) + 0.12)
add(FX, bell(84, 2.2) * 0.5, sec(E["dots"][2]) + 0.2)

# ------------------------------------------------------------------ mix

duck = np.ones(N)
tn = np.arange(N) / SR
for kt in kicks:
    i0 = int(kt * SR)
    seg = tn[i0 : i0 + int(0.3 * SR)] - kt
    duck[i0 : i0 + len(seg)] = np.minimum(duck[i0 : i0 + len(seg)], 1 - 0.6 * np.exp(-seg / 0.09))
MUS *= duck
mix = MUS * 0.9 + reverb(FX, 0.2)
# the room for the ominous tick: extra long tail on the hook
# hard silence: everything off from the cut to the bass hit (tiny fades, no reverb leak)
g0, g1 = int(sil * SR), int(tb * SR)
fade = int(0.004 * SR)
mix[:, g0 - fade : g0] *= np.linspace(1, 0, fade)
mix[:, g0:g1] = 0
# fade the very end
tail = int(0.4 * SR)
mix[:, -tail:] *= np.linspace(1, 0, tail) ** 1.5
mix /= max(1e-9, np.abs(mix).max()) / 0.95
print("clacks:", nclack)

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "score.wav")
with tempfile.TemporaryDirectory() as td:
    raw = os.path.join(td, "raw.wav")
    with wave.open(raw, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix.T * 32767).astype("<i2").tobytes())

    def measure(path):
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        summ = e[e.rindex("Summary:") :]
        I = float(summ.split("I:")[1].split("LUFS")[0])
        tp = float(summ.split("Peak:")[1].split("dBFS")[0])
        return I, tp

    gain, cur = 0.0, None
    for _ in range(5):
        cur = os.path.join(td, "m.wav")
        af = f"volume={gain:.3f}dB,aresample=192000,alimiter=limit=-2.2dB:attack=1.5:release=60:level=false,aresample={SR}"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af", af, cur], check=True)
        I, tp = measure(cur)
        if abs(I + 14) < 0.15:
            break
        gain += -14 - I
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", cur, "-c:a", "pcm_s16le", out], check=True)
    print(f"master: I {I:.1f} LUFS, true peak {tp:.1f} dBTP, gain {gain:.1f} dB")
print("wrote", out)
