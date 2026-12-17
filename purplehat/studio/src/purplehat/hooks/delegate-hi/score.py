#!/usr/bin/env python3
"""
Score + sound design for PheHook-delegate-hi "A delegate just typed hi" (14 s, 120 bpm, A minor -> C major).

Everything is synthesised here with numpy/scipy (no samples, nothing third-party). Cue times come from
timeline.json, the file the picture reads, so every hit lands on its frame (120 bpm = 15 frames a beat).

  hook      0.0   a hard first-frame hit (kick + sub + key tap), second key tap, a suck-in, the SEND pop + whoosh,
                  a 16th-note hat fill into the groove
  replies   1.0   four-on-the-floor, claps on the backbeat, hats, a plucked bass and off-beat chord stabs
                  (Am7 | Fmaj7 | Cmaj7 | G6), side-chained to the kick; a pitched message pop on every reply;
                  QR build ticks + scan beep + check-in chime, pencil hush under the map, pin drop with the brand's
                  two rebounds, dotted-route ticks, row ticks, a toggle click, poll vote ticks rising in pitch,
                  the stamp THUD
  riser     7.5   noise + pitch riser and a snare roll (8ths -> 16ths -> 32nds) under the push-in, the speed-ramp
                  whoosh, then a 5-frame gap of silence
  drop      9.0   sub boom + crash + kick; an impact on every sentence (9.0, 9.5, 10.0), heavier groove
  end      11.5   resolve to Cmaj9 (pad + bell), three pitched dot pops with soft rebounds, tail

Master: peak limiter, then two-pass loudnorm to -14 LUFS integrated, true peak <= -1 dBTP.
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
rng = np.random.default_rng(2027)

# two buses: music (ducked by the kick) and fx/drums (not ducked)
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


# ------------------------------------------------------------------ the arrangement

H = TL["hook"]
CARDS = TL["cards"]
A = 57  # A3 = 57; key A minor -> resolves to C major at the end
chords = {  # per bar starting at beat 2 (1.0 s): roots (bass, MIDI) + stab voicing
    0: (45, [57, 60, 64, 67]),  # Am7
    1: (41, [57, 60, 64, 65]),  # Fmaj7
    2: (48, [55, 59, 60, 64]),  # Cmaj7
    3: (43, [55, 59, 62, 64]),  # G6
}
kicks = []

# --- hook (beats 0-1)
add(FX, kick(1.1, 1.2), 0.0)
add(FX, sub_boom(0.7, 70, 40) * 0.6, 0.0)
kicks.append(0.0)
add(FX, key_tap(0.9), sec(H["keyH"]), pan=-0.1)
add(FX, key_tap(0.9), sec(H["keyI"]), pan=0.1)
add(FX, pop(76, 0.35, 0.05), sec(H["keyI"]))  # the bubble growing as "i" lands
# suck-in into the send: a reversed swell
sw = whoosh(0.26, 2500, 600, 0.6, q=1.5)[::-1]
add(FX, sw, sec(H["send"]) - 0.26)
add(FX, pop(81, 1.0, 0.11), sec(H["send"]))  # SEND
add(FX, kick(0.7, 0.8), sec(H["send"]))
kicks.append(sec(H["send"]))
add(FX, whoosh(0.5, 400, 5000, 1.3, q=1.4), sec(H["send"]) + 0.02, pan=0.2)  # message flies up / camera pulls out
for k in range(8):  # 16th hat fill into the groove
    t = sec(H["send"]) + k * BEAT / 4
    add(FX, hat(0.25 + 0.06 * k), t, pan=0.25)
add(FX, snare(0.35), 1.0 - BEAT / 4)

# --- groove under the replies (beats 2..16) and again after the drop (beats 18..22)
def groove(b0, b1, heavy=False):
    for b in range(b0, b1):
        t = b * BEAT
        bar = ((b - 2) // 4) % 4
        root, voicing = chords[bar]
        add(FX, kick(1.0 if not heavy else 1.15, 1.0), t)
        kicks.append(t)
        if (b - 2) % 2 == 1:
            add(FX, clap(0.75 if not heavy else 0.9), t, pan=0.05)
        add(FX, hat(0.35, open_=heavy), t + BEAT / 2, pan=0.3)
        add(FX, hat(0.16), t + BEAT / 4, pan=-0.3)
        add(FX, hat(0.16), t + 3 * BEAT / 4, pan=-0.3)
        # bass: root on the beat + octave on the off-beat
        add(MUS, bass_note(root, BEAT * 0.45), t, 0.9)
        add(MUS, bass_note(root + 12, BEAT * 0.4), t + BEAT / 2, 0.55)
        # off-beat chord stab
        add(MUS, stab(voicing, 0.2, 2600 if heavy else 1900), t + BEAT / 2, 1.0)


groove(2, 17)
groove(18, 23, heavy=True)
# pad bed under the replies
for bar in range(4):
    t0 = 1.0 + bar * 4 * BEAT
    root, voicing = chords[bar]
    d = 4 * BEAT if bar < 3 else 3.5 * BEAT
    add(MUS, pad([m - 12 for m in voicing], d + 0.3), t0, 0.9)

# --- message pops: one per reply, climbing the A minor pentatonic
penta = [76, 79, 81, 84, 86]
for i, c in enumerate(CARDS):
    add(FX, pop(penta[i], 1.0), sec(c["at"]), pan=-0.15)
    add(FX, whoosh(0.22, 800, 3000, 0.35), sec(c["at"]) - 0.12, pan=-0.3)  # the chat scrolls
# typing indicator: three soft blips each time
for a in TL["typing"]:
    for k in range(3):
        add(FX, tick(91 + k * 2, 0.12), sec(a) + 0.04 + k * 0.07, pan=-0.4)

# --- 01 badge: QR modules build (ticks), scan beep on the beat, check-in chime
c = CARDS[0]
for k in range(12):
    add(FX, tick(98 + (k % 3), 0.12), sec(c["at"]) + 0.05 + k * 0.03, pan=0.35)
scan = np.sin(2 * np.pi * np.cumsum(np.linspace(1500, 2300, int(0.16 * SR))) / SR) * np.exp(-tt(0.16) / 0.08) * 0.3
add(FX, scan, sec(c["hits"][0]), pan=0.2)
add(FX, chime([81, 88], 0.7), sec(c["hits"][1]), pan=0.2)

# --- 02 map: pencil hush while the walls draw, pin drop with two rebounds, dotted route ticks
c = CARDS[1]
add(FX, bp(noise(0.45), 2000, 6000) * np.sin(np.pi * tt(0.45) / 0.45) * 0.12, sec(c["at"]) - 0.1, pan=-0.2)
land = sec(c["hits"][0])
for k, (dt, g) in enumerate(((0, 1.0), (0.155, 0.45), (0.245, 0.2))):
    add(FX, pop(64 - k * 0, 0.9 * g, 0.12) + 0, land + dt)
    add(FX, kick(0.35 * g, 0.4, 0.2), land + dt)
for k in range(9):
    add(FX, tick(88 + k, 0.16), sec(c["hits"][1]) + k * 0.033, pan=0.2 - k * 0.05)
add(FX, pop(83, 0.5), sec(c["hits"][1] + 9))

# --- 03 sessions: row ticks, LIVE pop, toggle click
c = CARDS[2]
for k in range(4):
    add(FX, tick(93 + 2 * k, 0.18), sec(c["at"]) - 0.05 + k * 0.066, pan=0.1)
add(FX, pop(84, 0.7), sec(c["hits"][0]), pan=0.3)
add(FX, key_tap(0.5), sec(c["hits"][1]) - 0.1)
add(FX, tick(100, 0.6), sec(c["hits"][1]), pan=0.3)
add(FX, pop(88, 0.45, 0.06), sec(c["hits"][1]) + 0.02, pan=0.3)

# --- 04 poll: a tick per vote, pitch climbing; leader flip and your vote
c = CARDS[3]
for k, vf in enumerate(TL["pollVotes"]):
    add(FX, tick(86 + k, 0.28), sec(vf), pan=-0.3 + 0.06 * k)
add(FX, whoosh(0.2, 600, 3500, 0.35), sec(c["hits"][0]) - 0.1)
add(FX, pop(86, 0.8), sec(c["hits"][1]), pan=0.2)
add(FX, chime([84, 88], 0.4), sec(c["hits"][1]) + 0.02)

# --- 05 certificate: paper swish, the stamp THUD, then the riser into the drop
c = CARDS[4]
add(FX, bp(noise(0.25), 1500, 7000) * np.exp(-tt(0.25) / 0.06) * 0.35, sec(c["at"]) - 0.04, pan=-0.2)
st = sec(TL["stamp"])
add(FX, whoosh(0.14, 3000, 500, 0.5), st - 0.14)
add(FX, thud(1.3), st)
add(FX, sub_boom(0.9, 64, 38) * 0.9, st)
add(FX, kick(0.8, 1.2), st)

drop = sec(TL["drop"])
gap0 = drop - 5 / FPS  # five frames of silence before the drop
# riser: noise + pitched saw sweeping up from the stamp to the gap
rd = gap0 - st
r = svf_sweep(noise(rd), 300, 9000, q=2.0, mode="bp", curve=1.8) * np.linspace(0.05, 1, int(rd * SR)) ** 2 * 0.5
add(FX, r, st, 0.8)
t = tt(rd)
fsw = 110 * 2 ** (3 * (t / rd) ** 1.5)
rs = np.sin(2 * np.pi * np.cumsum(fsw) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(fsw) / SR)
add(MUS, np.vstack([rs, rs]) * (t / rd) ** 2 * 0.18, st)
# snare roll: 8ths, then 16ths, then 32nds into the gap
tr = sec(TL["push"])
k = 0
while tr < gap0 - 0.01:
    u = (tr - sec(TL["push"])) / (gap0 - sec(TL["push"]))
    add(FX, snare(0.12 + 0.4 * u, 0.1), tr, pan=0.1 * np.sin(k))
    tr += BEAT / 2 if u < 0.33 else BEAT / 4 if u < 0.7 else BEAT / 8
    k += 1
# speed-ramp pull-out whoosh (slow start, violent middle)
pd = sec(TL["pull"][1] + 4) - sec(TL["pull"][0])
add(FX, whoosh(pd, 200, 7000, 1.6, curve=2.6, q=1.0), sec(TL["pull"][0]))

# --- DROP + a hit on every sentence
for i, lf in enumerate(TL["lines"]):
    t0 = sec(lf)
    add(FX, kick(1.3, 1.3), t0)
    add(FX, sub_boom(1.2 if i == 0 else 0.7, 62, 34) * (1.0 if i == 0 else 0.7), t0)
    add(FX, snare(0.7, 0.2), t0, pan=0.0)
    add(FX, bp(noise(0.3), 200, 2500) * np.exp(-tt(0.3) / 0.05) * 0.6, t0)
    # the dot hop before each landing
    if i > 0:
        add(FX, whoosh(0.18, 900, 4000, 0.35, q=2), t0 - 0.2, pan=0.3)
    add(FX, pop(72 + 3 * i, 0.5, 0.07), t0 + 0.01, pan=0.3)
add(FX, crash(2.2, 1.0), drop)
add(MUS, stab([45, 57, 60, 64], 0.6, 3000) * 1.4, drop)
# swell into the end card
add(FX, whoosh(0.5, 4000, 400, 0.7, q=1.2)[::-1], sec(TL["typeOut"]))

# --- end card: resolve to Cmaj9, three pitched dot pops with soft rebounds, bell under the tagline
E = TL["end"]
te = sec(E["head"])
add(FX, kick(0.9, 1.0), te)
add(FX, crash(2.0, 0.5), te)
add(MUS, pad([48, 55, 59, 62, 64, 67], DUR - te + 0.1, 0.05), te, 2.4)
add(MUS, bass_note(36, 1.6) * 0.8, te)
for i, df in enumerate(E["dots"]):
    t0 = sec(df)
    m = [84, 88, 91][i]
    for k, (dt, g) in enumerate(((0, 1.0), (0.11, 0.35), (0.18, 0.15))):
        add(FX, pop(m, 0.95 * g, 0.08), t0 + dt, pan=-0.3 + 0.3 * i)
add(FX, bell(79, 2.0) * 1.1, sec(E["dots"][2]) + 0.12)
add(FX, bell(84, 2.0) * 0.5, sec(E["dots"][2]) + 0.2)

# ------------------------------------------------------------------ mix

# side-chain the music bus to the kicks (the pump)
duck = np.ones(N)
tn = np.arange(N) / SR
for kt in kicks:
    i0 = int(kt * SR)
    seg = tn[i0 : i0 + int(0.3 * SR)] - kt
    duck[i0 : i0 + len(seg)] = np.minimum(duck[i0 : i0 + len(seg)], 1 - 0.65 * np.exp(-seg / 0.09))
MUS *= duck
# silence the gap before the drop (both buses), with tiny fades
g0, g1 = int(gap0 * SR), int(drop * SR)
fade = int(0.004 * SR)
for bus in (MUS, FX):
    bus[:, g0 : g0 + fade] *= np.linspace(1, 0, fade)
    bus[:, g0 + fade : g1] = 0
mix = MUS * 0.9 + reverb(FX, 0.18)
mix[:, g0 : g0 + fade] *= np.linspace(1, 0, fade)
mix[:, g0 + fade : g1] = 0  # the reverb tail must not leak into the breath before the drop
# fade the very end
tail = int(0.35 * SR)
mix[:, -tail:] *= np.linspace(1, 0, tail) ** 1.5
mix /= max(1e-9, np.abs(mix).max()) / 0.95

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "score.wav")
with tempfile.TemporaryDirectory() as td:
    raw = os.path.join(td, "raw.wav")
    with wave.open(raw, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix.T * 32767).astype("<i2").tobytes())
    # master: static gain to the loudness target, then a look-ahead limiter at -1.6 dBFS (4x oversampled so the
    # true peak stays under -1 dBTP). Iterate the gain a few times because the limiter takes a little loudness away.
    def measure(path):
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        summ = e[e.rindex("Summary:") :]
        I = float(summ.split("I:")[1].split("LUFS")[0])
        tp = float(summ.split("Peak:")[1].split("dBFS")[0])
        return I, tp
    gain, cur = 0.0, None
    for _ in range(4):
        cur = os.path.join(td, "m.wav")
        af = f"volume={gain:.3f}dB,aresample=192000,alimiter=limit=-1.6dB:attack=1.5:release=60:level=false,aresample={SR}"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-af", af, cur], check=True)
        I, tp = measure(cur)
        if abs(I + 14) < 0.15:
            break
        gain += -14 - I
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", cur, "-c:a", "pcm_s16le", out], check=True)
    print(f"master: I {I:.1f} LUFS, true peak {tp:.1f} dBTP, gain {gain:.1f} dB")
print("wrote", out)
