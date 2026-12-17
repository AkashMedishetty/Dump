#!/usr/bin/env python3
"""
Score + foley for PheWeek-04 "Doors" (Show Call 01), synthesised in numpy from the film's own cue sheet and crowd
simulation (no samples). 120 bpm, B minor resolving to D major.

The minute before doors, heard from inside the empty house:
  - the crowd murmuring behind shut doors (formant-filtered babble, muffled), a show-clock tick every second,
    a low pulse on every beat and a B/F# drone that tightens towards 19:30;
  - walk-in music on the house PA (soft keys, brushed kick, shaker) that the Q2 GO cuts dead;
  - every STANDBY is a small double pip (the cue light), every GO a clean cue tone, and each department answers:
    Q1 a dimmer sweep down, Q2 the music cut, Q3 an LED shimmer, Q4 a mic thump, Q5 four latches and the doors;
  - hats creep in from Q3 to the doors.
Doors: the murmur opens up (the filter lifts) and swells with the number of people walking, footsteps follow the
same count, the chords arrive (Bm7 - Gmaj9 - Dadd9 - A), and every person who sits down is a soft mallet note
(pentatonic, pitched by where the seat is, quantised to 16ths), so the room filling is a melody.
"You will never hear the call.": the room hushes to a held chord; the cue light relights (one pip) and lands as the
full stop; the PhE dots pop on D, F#, A and a chime signs the tagline.

  node --experimental-strip-types --no-warnings src/purplehat/weeks/w04/cues.mts > cues.json
  python3 src/purplehat/weeks/w04/score.py cues.json score.wav
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../../scripts"))
from phe_score import SR, place, band_noise, env_ad, t_axis, whoosh, chime, master, write_wav, thump, mtof, pop, click, pad  # noqa: E402

RNG = np.random.default_rng(41)
D4 = 62
B_MIN_PENTA = [0, 3, 5, 7, 10]  # B D E F# A (from B)


def lp1(x, fc):
    """one-pole low-pass; fc may be an array (time-varying)"""
    fc = np.broadcast_to(np.asarray(fc, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def lp_fast(x, fc):
    """constant cutoff low-pass via FFT (smooth 12 dB/oct-ish rolloff)"""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / fc) ** 2), len(x))


# ------------------------------------------------------------------ instruments

def mallet(f, v=1.0, length=1.1):
    n = int(length * SR)
    t = t_axis(n)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.36)
    y += 0.25 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.05)
    y += 0.06 * np.sin(2 * np.pi * f * 9.1 * t) * np.exp(-t / 0.015)
    y *= np.clip(t / 0.003, 0, 1)
    return v * y


def keys_note(f, v=1.0, length=1.4):
    """soft electric-piano-ish tone: sine + bell partial, tremolo-free, gentle decay"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.9)
    y += 0.3 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.35)
    y += 0.12 * np.sin(2 * np.pi * f * 7.0 * t) * np.exp(-t / 0.05)
    return v * y * np.clip(t / 0.004, 0, 1)


def vibes(f, v=1.0, length=2.0):
    n = int(length * SR)
    t = t_axis(n)
    trem = 1 + 0.18 * np.sin(2 * np.pi * 5.2 * t)
    y = (np.sin(2 * np.pi * f * t) + 0.18 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.2)) * np.exp(-t / 1.1) * trem
    return v * y * np.clip(t / 0.002, 0, 1)


def hat(v=1.0, decay=0.03, seed=None):
    n = int(decay * 8 * SR)
    return v * band_noise(n, 6000, 15000, seed=seed) * env_ad(n, 0.0005, decay)


def pip(f, v=1.0, length=0.09):
    n = int(length * SR)
    t = t_axis(n)
    return v * np.sin(2 * np.pi * f * t) * np.clip(t / 0.003, 0, 1) * np.clip((length - t) / 0.02, 0, 1)


def cue_tone(v=1.0):
    """GO: a clean sine 'ding' with a tiny attack click"""
    n = int(0.9 * SR)
    t = t_axis(n)
    y = np.sin(2 * np.pi * 1046.5 * t) * np.exp(-t / 0.22) + 0.25 * np.sin(2 * np.pi * 2093 * t) * np.exp(-t / 0.08)
    return v * y * np.clip(t / 0.002, 0, 1)


def latch(v=1.0, seed=0):
    n = int(0.12 * SR)
    a = band_noise(n, 1500, 6000, seed=seed) * env_ad(n, 0.0004, 0.006)
    b = band_noise(n, 400, 1600, seed=seed + 1) * env_ad(n, 0.0008, 0.02)
    out = np.zeros(int(0.2 * SR))
    out[:n] += a
    k = int(0.045 * SR)
    out[k:k + n] += 0.8 * b
    return v * out


def babble(n, seed):
    """crowd murmur: several voices of formant-filtered noise, each gated at syllable rate"""
    r = np.random.default_rng(seed)
    t = t_axis(n)
    out = np.zeros(n)
    for k in range(14):
        f1 = r.uniform(300, 800)
        f2 = r.uniform(900, 2200)
        v = band_noise(n, f1 * 0.7, f1 * 1.4, seed=seed * 100 + k) + 0.6 * band_noise(n, f2 * 0.8, f2 * 1.25, seed=seed * 100 + 50 + k)
        rate = r.uniform(2.8, 5.5)
        ph = r.uniform(0, 2 * np.pi)
        gate = np.clip(np.sin(2 * np.pi * rate * t + ph + 0.8 * np.sin(2 * np.pi * 0.37 * t + k)), 0, 1) ** 1.5
        phrase = np.clip(np.sin(2 * np.pi * r.uniform(0.12, 0.3) * t + r.uniform(0, 6)) + 0.4, 0, 1)
        out += v * gate * phrase
    return out / (np.max(np.abs(out)) + 1e-9)


def footsteps(n, density, seed):
    """shuffling feet: random soft thuds + scuffs, density (array, events per second)"""
    r = np.random.default_rng(seed)
    out = np.zeros((2, n))
    t = 0.0
    dur = n / SR
    while t < dur:
        d = density[min(n - 1, int(t * SR))]
        if d < 0.3:
            t += 0.05
            continue
        t += r.exponential(1 / d)
        m = int(0.08 * SR)
        s = band_noise(m, 150, 900, seed=int(t * 1000) % 9973) * env_ad(m, 0.002, 0.018) + 0.4 * band_noise(m, 1500, 5000, seed=int(t * 777) % 9973) * env_ad(m, 0.004, 0.03)
        place(out, s * r.uniform(0.3, 1.0), t, pan=r.uniform(-0.7, 0.7))
    return out


# ------------------------------------------------------------------ the score

def main(cues_path, out_path):
    C = json.load(open(cues_path))
    fps, bpm = C["fps"], C["bpm"]
    spb = 60 / bpm
    dur = C["total"] / fps
    n = int(math.ceil(dur * SR))
    t = t_axis(n)
    fr = lambda f: f / fps  # noqa: E731
    T = C["T"]
    doors = fr(T["doors"])
    line = fr(T["line"])
    cues = C["cues"]
    go = [fr(c["go"]) for c in cues]
    music = np.zeros((2, n))
    fx = np.zeros((2, n))

    # ---- crowd murmur: muffled behind the doors, opens with them, swells with the walkers, hushes for the line
    inside = np.array([c[0] for c in C["crowd"]], float)
    outside = np.array([c[1] for c in C["crowd"]], float)
    per = lambda arr: np.interp(t, np.arange(len(arr)) / fps, arr)  # noqa: E731
    walking = per(inside + outside)
    opened = np.clip((t - doors) / 0.35, 0, 1)
    level = (0.55 * (1 - opened) + opened * (0.35 + 0.65 * np.clip(walking / 140, 0, 1)))
    hush = np.clip(1 - (t - (line - 0.6)) / 1.6, 0, 1)
    level *= np.where(t > line - 0.6, hush, 1.0)
    level *= np.clip(t / 0.25, 0, 1)
    mu = opened ** 0.7
    chans = []
    for sd in (3, 4):
        raw = babble(n, sd)
        shut, open_ = lp_fast(raw, 480), lp_fast(raw, 3200)
        shut /= np.max(np.abs(shut)) + 1e-9
        open_ /= np.max(np.abs(open_)) + 1e-9
        chans.append(shut * (1 - mu) * 1.25 + open_ * mu)
    murmur = np.vstack(chans) * level
    fx += murmur * 0.22

    # feet: after the doors, following the walkers
    steps = footsteps(n, np.clip(per(inside) * 0.35, 0, 60) * (t > doors), 9)
    fx += steps * 0.16

    # ---- countdown bed (0 -> doors)
    pre = t < doors + 0.05
    # low pulse every beat, rising a little
    for b in range(int(doors / spb) + 1):
        tb = b * spb
        place(music, thump(0.5 + 0.35 * tb / doors, 70, 46, 0.16), tb, 0.0, 0.38)
    # drone B + F#, tightening (filter opens) towards the doors
    dr = np.zeros(n)
    for m, a in ((47, 1.0), (54, 0.6), (59, 0.35)):
        f0 = mtof(m)
        for h in range(1, 6):
            dr += a / h ** 1.3 * np.sin(2 * np.pi * f0 * h * t * (1 + 0.0007 * h) + h)
    dr = lp1(dr, 300 + 900 * np.clip(t / doors, 0, 1)) * np.clip(t / 1.2, 0, 1) * np.clip((doors + 0.25 - t) / 0.25, 0, 1)
    music += np.vstack([dr, np.roll(dr, 40)]) * 0.05
    # show clock: a dry tick every second
    for s in range(int(dur) + 1):
        if s / 1.0 > line - 0.4:
            break
        place(fx, click(2900, 0.5), float(s), 0.12, 0.45)
        place(fx, click(1400, 0.25, 0.01), float(s), 0.12, 0.45)
    # walk-in music on the house PA until the Q2 GO: keys on Bm / G, brushed kick, shaker (slightly boxy)
    wi = np.zeros((2, n))
    chords = [[59, 62, 66, 69], [55, 59, 62, 66]]
    for b in range(-2, int(go[1] / spb) + 2):
        tb = b * spb
        if tb >= go[1]:
            break
        ch = chords[(b // 4) % 2]
        if b % 2 == 0:
            for k, m in enumerate(ch):
                place(wi, keys_note(mtof(m), 0.22, 1.2), tb + 0.008 * k, -0.2 + 0.13 * k)
        place(wi, thump(0.5, 110, 55, 0.09), tb, 0.0)
        for h in range(2):
            th = tb + h * spb / 2
            if th < go[1]:
                place(wi, hat(0.12 if h else 0.07, 0.04, seed=1000 + b * 2 + h), th, 0.3)
    cut = np.clip((go[1] + 0.03 - t) / 0.03, 0, 1)
    wi *= cut
    wi = np.vstack([lp_fast(wi[0], 2600), lp_fast(wi[1], 2600)])
    music += wi * 1.25
    # PA tail after the cut (a little room)
    tail = np.zeros((2, n))
    seg = wi[:, int((go[1] - 0.25) * SR):int(go[1] * SR)]
    for k, d in enumerate((0.07, 0.13, 0.21, 0.33)):
        place(tail, seg * 0.35 * 0.6 ** k, go[1] - 0.25 + d)
    music += tail
    # hats creep in from the Q3 GO to the doors
    b0 = int(math.ceil(go[2] / (spb / 4)))
    for q in range(b0, int(doors / (spb / 4))):
        tq = q * spb / 4
        u = (tq - go[2]) / (doors - go[2])
        place(music, hat(0.05 + 0.12 * u * (1.0 if q % 2 == 0 else 0.6), 0.025, seed=500 + q), tq, 0.35 if q % 2 else -0.25)

    # ---- the call: standby pips (the cue light), GO tones, and each department's answer
    for i, c in enumerate(cues):
        sb = 0.0 if i == 0 else fr(c["standby"])
        place(fx, pip(1568, 0.22), sb, 0.35, 1)
        place(fx, pip(1568, 0.16), sb + 0.11, 0.35, 1)
        place(fx, cue_tone(0.36), go[i], 0.0)
    # Q1 dimmer: a soft sweep down
    sw = np.zeros(int(0.9 * SR))
    ts = t_axis(len(sw))
    fsw = 1400 * 2 ** (-ts * 3.0)
    sw = band_noise(len(sw), 400, 3000, seed=21) * np.exp(-ts / 0.35) * np.clip(ts / 0.04, 0, 1)
    sw = lp1(sw, fsw)
    place(fx, sw * 0.9, go[0] + 0.02, -0.3)
    # Q3 LED shimmer: a fast rising sparkle of pips, centre out
    for k in range(14):
        m = 83 + [0, 3, 5, 7, 10][k % 5] + 12 * (k // 10)
        place(fx, pip(mtof(m), 0.06, 0.05), go[2] + k * 0.016, (k % 2) * 0.6 - 0.3)
    # Q4 mic live: a low mic thump and a breath of hum
    place(fx, thump(0.6, 140, 60, 0.07), go[3] + 0.02, 0.25)
    hum_n = int(0.6 * SR)
    th = t_axis(hum_n)
    place(fx, (np.sin(2 * np.pi * 100 * th) * 0.4 + np.sin(2 * np.pi * 200 * th) * 0.2) * np.exp(-th / 0.2) * np.clip(th / 0.01, 0, 1) * 0.12, go[3] + 0.02, 0.25)
    # Q5 doors: four latches, the swing, the hit and the chord
    for k, (dt, pan) in enumerate(((0.067, -0.6), (0.0, -0.2), (0.0, 0.2), (0.067, 0.6))):
        place(fx, latch(0.55, seed=60 + k), doors - 0.05 + dt, pan)
    place(fx, whoosh(0.45, 0.5, 250, 2200, seed=77), doors - 0.05, 0.0, 0.5)
    place(music, thump(1.0, 85, 40, 0.3), doors, 0.0, 0.9)

    # ---- after the doors: chords (Bm7 Gmaj9 Dadd9 A), vibes arpeggio, seat notes
    db = T["doors"] / fps / spb  # beat of the doors (16)
    lb = line / spb
    prog = [
        {"beat": 0, "chord": "VIm7"},  # placeholder before the doors (silenced below)
        {"beat": db, "chord": "VIm9"},
        {"beat": db + 3, "chord": "IVmaj9"},
        {"beat": db + 6, "chord": "Iadd9"},
        {"beat": db + 8.5, "chord": "V"},
        {"beat": max(db + 10.5, round(lb)), "chord": "IVmaj9"},
        {"beat": T["end"][0] / fps / spb - 1, "chord": "Imaj9"},
    ]
    padbuf = np.zeros((2, n))
    pad(padbuf, prog, bpm, D4, dur)
    padbuf *= np.clip((t - doors + 0.05) / 0.12, 0, 1)
    music += padbuf * 1.25
    # vibes arpeggio on the beats from the doors to the line
    arp = [71, 74, 78, 81, 79, 78, 74, 71]
    for k, b in enumerate(np.arange(db, lb, 1.0)):
        place(music, vibes(mtof(arp[k % len(arp)]), 0.16), b * spb, 0.25 * math.sin(k))
    # seats: one mallet note per person sitting down, quantised to 16ths, pitch from where the seat is
    sx = 1 / (4 / spb)  # 16th in seconds
    taken = {}
    for s in sorted(C["seats"], key=lambda s: s["f"]):
        ts = round(fr(s["f"]) / sx) * sx
        idx = int(round((s["x"] + 1) * 4.5)) + (1 if s["d"] > 0.5 else 0)
        m = 71 + B_MIN_PENTA[idx % 5] + 12 * (idx // 5) - 12
        key = (round(ts / sx), m)
        cnt = taken.get(key, 0)
        taken[key] = cnt + 1
        if cnt:
            continue
        crowd_at = np.interp(ts, np.arange(len(inside)) / fps, inside)
        v = 0.2 * (0.55 + 0.45 * min(1, crowd_at / 60))
        place(music, mallet(mtof(m), v), ts, s["x"] * 0.7)

    # ---- the last call: relight pip, the light lands as the full stop, the mark's dots, the chime
    place(fx, pip(1568, 0.2), fr(C["relight"]), 0.35)
    place(fx, pop(mtof(74 + 12), 0.5, 0.06), fr(C["hop"]), 0.2, 0.5)
    for k, f in enumerate(C["end"]["beats"]):
        place(fx, pop(mtof([74, 78, 81][k]), 0.75, 0.075), fr(f), [-0.3, 0.0, 0.3][k], 0.55)
        place(fx, thump(0.45), fr(f), 0.0, 0.4)
    place(fx, whoosh(0.35, 0.18, 1500, 7000, seed=88), fr(C["end"]["strokes"]), 0.0, 0.25)
    place(fx, chime(mtof(86), 0.6), fr(C["end"]["tag"]), -0.15, 0.22)
    place(fx, chime(mtof(81), 0.42), fr(C["end"]["tag"]) + 0.045, 0.2, 0.2)

    mix = music * 0.8 + fx
    mix *= np.clip(t / 0.01, 0, 1) * np.clip((dur - t) / 0.35, 0, 1)
    out, lufs, tp = master(mix, -14.0)
    write_wav(out_path, out)
    print(f"[w04 score] {dur:.2f} s, {lufs:.2f} LUFS, true peak {tp:.2f} dBTP -> {out_path}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
