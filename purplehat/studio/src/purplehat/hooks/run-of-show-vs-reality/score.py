#!/usr/bin/env python3
"""
Score + sound design for PheHook-run-of-show-vs-reality. Numpy only, no samples: everything is synthesised here.

120 bpm in D minor. 0-10.5 s: a tight beat (kick on every line, clap on 2 and 4 from the ramp, hats that double,
a plucked sub-bass riff, a detuned stab on the big stamps), typewriter clacks for the crew's lines, an auto horn,
a whirring USB-C plug, a "nope" buzz and an adapter click; a riser under the chaos run that is cut dead by the
divider's whoosh. Then silence, quiet ticks, a soft chime, a warm pad under the payoff and the PhE end card.

The base instruments and the -14 LUFS normaliser (true peak under -1 dBTP) come from mediums/isometric/score.py.

Usage: python3 score.py cues.json out.wav     (cues.json from timeline.ts -> cues())
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("iso_score", os.path.join(HERE, "../../mediums/isometric/score.py"))
iso = importlib.util.module_from_spec(spec)
spec.loader.exec_module(iso)
SR, place, mtof, t_axis, env_exp = iso.SR, iso.place, iso.mtof, iso.t_axis, iso.env_exp
knock, tick, noise_bed, thump, bell, musicbox, bandnoise = iso.knock, iso.tick, iso.noise_bed, iso.thump, iso.bell, iso.musicbox, iso.bandnoise
RNG = np.random.default_rng(11)

KEY = 62  # D
MINOR = [0, 2, 3, 5, 7, 8, 10]
MAJOR = [0, 2, 4, 5, 7, 9, 11]


# ------------------------------------------------------------------ drums + synths

def kick(v=0.8, tau=0.22):
    n = int(0.45 * SR)
    t = t_axis(n)
    f = 46 + 120 * np.exp(-t / 0.035)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, tau, 0.0008)
    s = np.tanh(1.8 * s) / np.tanh(1.8)
    c = bandnoise(int(0.006 * SR), 2000, 9000) * env_exp(int(0.006 * SR), 0.0015, 0.0001)
    s[: len(c)] += 0.35 * c
    return s * v


def clap(v=0.5):
    n = int(0.3 * SR)
    s = np.zeros(n)
    for i, dt in enumerate([0, 0.011, 0.022]):
        i0 = int(dt * SR)
        m = n - i0
        s[i0:] += bandnoise(m, 900, 6000) * env_exp(m, 0.012 if i < 2 else 0.09, 0.0005)
    return s * v * 0.6


def hat(v=0.2, open_=False):
    n = int((0.18 if open_ else 0.05) * SR)
    return bandnoise(n, 6500, 16000) * env_exp(n, 0.05 if open_ else 0.012, 0.0003) * v


def subpluck(m, v=0.5, dur=0.24):
    n = int(dur * SR)
    t = t_axis(n)
    f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.05)
    s += 0.18 * np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t / 0.03)
    e = np.clip(t / 0.004, 0, 1) * np.exp(-t / 0.12) * np.clip((dur - t) / 0.02, 0, 1)
    return np.tanh(1.4 * s * e) * v


def stab(root, v=0.35, dur=0.5, tones=(0, 3, 7, 10, 14)):
    n = int(dur * SR)
    t = t_axis(n)
    s = np.zeros(n)
    for k in tones:
        f = mtof(root + k)
        for det in (-0.25, 0.0, 0.25):
            ph = 2 * np.pi * f * (1 + det / 100) * t + RNG.uniform(0, 6)
            s += (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.33  # saw
    # one-pole low-pass that closes (a filter "pluck")
    cut = 600 + 5000 * np.exp(-t / 0.06)
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.zeros(n)
    acc = 0.0
    for i in range(n):
        acc = (1 - a[i]) * s[i] + a[i] * acc
        y[i] = acc
    e = np.clip(t / 0.003, 0, 1) * np.exp(-t / 0.18)
    return y * e * v / len(tones)


def pad(notes, dur, v=0.05, att=0.8, rel=1.2):
    n = int(dur * SR)
    t = t_axis(n)
    s = np.zeros(n)
    for m in notes:
        f = mtof(m)
        for det in (-0.15, 0.15):
            s += np.sin(2 * np.pi * f * (1 + det / 100) * t + RNG.uniform(0, 6))
        s += 0.15 * np.sin(2 * np.pi * 2 * f * t)
    e = np.minimum(1, t / att) * np.clip((dur - t) / rel, 0, 1)
    return s * e * v / max(1, len(notes))


def sweep(dur, lo0, hi0, lo1, hi1, v, curve=2.0, steps=24, fade_in=True):
    """band of noise whose band moves from (lo0, hi0) to (lo1, hi1); built from short overlapping slices"""
    n = int(dur * SR)
    out = np.zeros(n)
    sl = n // steps
    win = np.hanning(2 * sl)
    for k in range(steps):
        u = (k / (steps - 1)) ** curve
        lo, hi = lo0 + (lo1 - lo0) * u, hi0 + (hi1 - hi0) * u
        seg = bandnoise(2 * sl, lo, hi) * win
        i0 = k * sl - sl // 2
        a, b = max(0, i0), min(n, i0 + 2 * sl)
        out[a:b] += seg[a - i0: b - i0]
    t = t_axis(n)
    e = (t / dur) ** 1.6 if fade_in else np.exp(-t / (dur * 0.35))
    return out * e * v


def typeclack(v=0.6, pitch=1.0):
    s = np.zeros(int(0.32 * SR))
    k = knock(2300 * pitch, 0.5 * v, 0.012)
    s[: len(k)] += k
    n = int(0.05 * SR)
    c = bandnoise(n, 2500, 11000) * env_exp(n, 0.006, 0.0002)
    s[: len(c)] += 0.6 * v * c
    th = thump(140, 0.35 * v)
    s[: len(th)] += th
    return s


def horn(v=0.5):
    """an auto's bulb horn: two nasal 'pom's"""
    out = []
    for f0, d in [(392, 0.13), (370, 0.17)]:
        n = int(d * SR)
        t = t_axis(n)
        f = f0 * (1 + 0.012 * np.sin(2 * np.pi * 28 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = np.tanh(3.0 * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)))
        e = np.clip(t / 0.01, 0, 1) * np.clip((d - t) / 0.03, 0, 1)
        out.append(s * e)
        out.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(out) * v * 0.35


def whir(dur, v=0.4):
    n = int(dur * SR)
    t = t_axis(n)
    f = 500 + 900 * (t / dur) ** 1.3
    ph = 2 * np.pi * np.cumsum(f) / SR
    am = 0.6 + 0.4 * np.sin(2 * np.pi * (10 + 20 * t / dur) * t)
    s = (np.sin(ph) * 0.5 + 0.5 * bandnoise(n, 1500, 5000)) * am
    e = np.clip(t / 0.03, 0, 1) * np.clip((dur - t) / 0.05, 0, 1)
    return s * e * v * 0.3


def buzz(v=0.5):
    out = []
    for _ in range(2):
        n = int(0.085 * SR)
        t = t_axis(n)
        s = np.sign(np.sin(2 * np.pi * 116 * t)) * 0.6 + np.sin(2 * np.pi * 232 * t) * 0.4
        e = np.clip(t / 0.004, 0, 1) * np.clip((0.085 - t) / 0.01, 0, 1)
        out += [s * e, np.zeros(int(0.045 * SR))]
    return np.concatenate(out) * v * 0.3


def blip(m, v=0.3):
    n = int(0.18 * SR)
    t = t_axis(n)
    return np.sin(2 * np.pi * mtof(m) * t) * env_exp(n, 0.05, 0.002) * v


# ------------------------------------------------------------------ build

BASS_RIFF = [0, 0, 12, 0, 3, 0, 10, 7]  # semitones above D1, one bar of 8ths
STAB_HITS = ("stamp", "slam")


def build(cues_path, out_path):
    cue = json.load(open(cues_path))
    dur = cue["duration"] + 1.0
    spb = 60.0 / cue["bpm"]
    N = int(dur * SR)
    drums = np.zeros((2, N))
    mus = np.zeros((2, N))
    fol = np.zeros((2, N))
    t_wipe = 315 / 30.0  # the divider: the beat stops dead here

    # ---- the beat: 0 .. 10.5 s
    nbeats = int(round(t_wipe / spb))  # 21
    for b in range(nbeats):
        t = b * spb
        place(drums, kick(0.95 if b in (0, 8, 16) else 0.8), t)
        if b >= 8 and b % 2 == 1:
            place(drums, clap(0.55), t, pan=0.05)
        if b >= 18:  # 8th-note kicks into the halt
            place(drums, kick(0.55, 0.12), t + spb / 2)
    # hats: 8th offbeats from 1 s, 16ths from the ramp (4 s), 32nds through the last bar of chaos
    for i in range(int(t_wipe / (spb / 2))):
        t = i * spb / 2
        if 1.0 <= t < 4.0 and i % 2 == 1:
            place(drums, hat(0.16), t, pan=0.3)
    for i in range(int(4.0 / (spb / 4)), int(t_wipe / (spb / 4))):
        t = i * spb / 4
        acc = 0.17 if i % 2 == 0 else 0.09
        place(drums, hat(acc, open_=(i % 8 == 6)), t, pan=0.3 if i % 2 else -0.2)
    for i in range(int(9.0 / (spb / 8)), int(10.0 / (spb / 8))):
        place(drums, hat(0.06 + 0.06 * (i % 2)), i * spb / 8, pan=-0.3)
    # snare roll into the halt (9.5 .. 10.0 s), getting faster
    tt = 9.5
    step = spb / 4
    while tt < 10.0:
        place(drums, clap(0.25 + 0.5 * (tt - 9.5)), tt, pan=-0.05)
        tt += step
        step = max(spb / 12, step * 0.82)

    # sub-bass riff on the 8ths from 1 s to the wipe (rests on the hook beat so the stamp reads)
    for i in range(int(1.0 / (spb / 2)), int(t_wipe / (spb / 2))):
        t = i * spb / 2
        bar = int(t / (4 * spb))
        root = 38 + (5 if bar in (3, 7) else 0)  # D1, up to G1 on bars 4 and 8 for a lift
        place(mus, subpluck(root + BASS_RIFF[i % 8], 0.42), t)
    # a low drone pad under the beat, thickening into the chaos
    place(mus, pad([50, 57, 62, 65], 8.0, 0.035, 1.5, 1.0), 0.0)
    place(mus, pad([50, 57, 60, 65, 69], t_wipe - 8.0 + 0.02, 0.05, 0.5, 0.02), 8.0)

    # ---- the riser under the chaos run, cut dead by the whoosh
    for c in cue["cues"]:
        if c["kind"] == "riser":
            d = c["dur"]
            r = sweep(d, 300, 1200, 4000, 12000, 0.35 * c.get("v", 1), curve=1.6)
            n = len(r)
            t = t_axis(n)
            f = 180 * 2 ** (3.0 * (t / d) ** 1.4)
            tone = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
            r = r + 0.12 * tone * (t / d) ** 2
            r[-int(0.01 * SR):] *= np.linspace(1, 0, int(0.01 * SR))
            place(fol, r, c["t"])

    # ---- after the wipe: silence, then the chime and a warm major pad (D major: the calm side)
    t_chime = next(c["t"] for c in cue["cues"] if c["kind"] == "chime")
    place(mus, pad([38, 50, 57, 62, 66, 69, 76], cue["duration"] - t_chime + 0.5, 0.032, 1.8, 1.0), t_chime)

    for c in cue["cues"]:
        t, k, v = c["t"], c["kind"], c.get("v", 0.7)
        d = c.get("dur", 0.4)
        note = c.get("note", 0)
        if k == "impact":
            place(fol, thump(52, 0.9 * v), t)
            place(fol, noise_bed(0.6, 2500, 12000, 0.12 * v, fade=0.004) * np.exp(-t_axis(int(0.6 * SR)) / 0.15), t)
            place(mus, stab(50, 0.5 * v), t)
        elif k == "stamp":
            place(fol, typeclack(0.95 * v, 1.0), t, pan=0.25)
            place(fol, thump(70, 0.6 * v), t)
            place(mus, stab(50 + (0 if note % 2 == 0 else 5), 0.42 * v), t)
        elif k == "clack":
            place(fol, typeclack(v, 0.85 + 0.05 * (note % 5)), t, pan=0.2 + 0.05 * (note % 3))
        elif k == "slam":
            place(fol, typeclack(1.0, 0.9), t, pan=0.2)
            place(fol, thump(48, 1.0), t)
            place(mus, stab(50, 0.55, 0.8), t)
        elif k == "pen":
            place(fol, knock(1650, 0.12 * v, 0.02), t, pan=-0.3)
            place(fol, noise_bed(0.06, 2500, 7000, 0.05 * v, fade=0.01), t, pan=-0.3)
        elif k == "draw":
            place(fol, noise_bed(d, 2500, 7500, 0.06 * v, am=0.5, am_rate=11), t, pan=0.25)
        elif k == "blip":
            place(fol, blip(KEY + 24 + 7, 0.25 * v), t, pan=0.35)
        elif k == "horn":
            place(fol, horn(0.8 * v), t, pan=0.3)
        elif k == "scratch":
            place(fol, noise_bed(0.07, 1800, 6000, 0.22 * v, am=0.7, am_rate=60, fade=0.01), t, pan=0.2)
        elif k == "swish":
            place(fol, sweep(0.22, 800, 3000, 3000, 9000, 0.22 * v, steps=10), t, pan=0.2)
        elif k == "slide":
            place(fol, noise_bed(0.18, 1200, 5000, 0.12 * v, fade=0.05), t, pan=0.1)
        elif k == "whir":
            place(fol, whir(d, v), t, pan=0.2)
        elif k == "nope":
            place(fol, buzz(v), t, pan=0.2)
        elif k == "snap":
            place(fol, knock(3100, 0.5 * v, 0.008), t, pan=0.25)
            place(fol, knock(1400, 0.35 * v, 0.015), t + 0.012, pan=0.25)
            place(fol, thump(110, 0.35 * v), t)
        elif k == "whoosh":
            w = sweep(d, 2000, 9000, 150, 1200, 0.9 * v, curve=0.7, steps=20, fade_in=False)
            n = len(w)
            w *= np.clip(t_axis(n) / 0.04, 0, 1)
            place(fol, w, t, pan=0.0)
            place(fol, thump(44, 0.5 * v), t + 0.1)
        elif k == "tick":
            place(fol, knock(2600 + 90 * note, 0.07 * v / 0.35, 0.01), t, pan=-0.2 + 0.08 * note)
        elif k == "chime":
            for i, m in enumerate([74, 78, 81, 86]):
                place(mus, musicbox(m, 0.22 - 0.02 * i, 3.0), t + i * 0.07, pan=-0.2 + 0.13 * i)
            place(mus, bell(86, 0.18 * v), t + 0.02, pan=0.1)
        elif k == "word":
            m = KEY + 12 + MAJOR[[0, 2, 4, 4, 5, 7][note % 6] % 7] + (12 if note == 5 else 0)
            place(mus, musicbox(m, 0.16 * v / 0.4, 1.6), t, pan=-0.15 + 0.06 * note)
        elif k == "pop":
            place(fol, knock(1250, 0.35 * v), t)
            for dt, g in [(0.2, 0.3), (0.33, 0.12)]:
                place(fol, knock(1250, 0.35 * v * g), t + dt)
            place(mus, musicbox(KEY + 24 + 9, 0.3 * v), t)
        elif k == "drop":
            m = KEY + 24 + MAJOR[note % 7]
            place(mus, musicbox(m, 0.34 * v), t)
            place(fol, knock(1250, 0.3 * v), t)
            for dt, g in [(0.353, 0.35), (0.515, 0.14)]:
                place(fol, knock(1250, 0.3 * v * g), t + dt)
        elif k == "sign":
            for i, m in enumerate([74, 78, 81, 85, 88]):
                place(mus, musicbox(m, 0.24 - 0.02 * i, 3.4), t + i * 0.055, pan=-0.2 + 0.1 * i)
            place(mus, bell(86, 0.2 * v), t + 0.02, pan=0.1)

    # the beat and the music stop dead at the wipe (the whoosh carries over)
    cutN = int((t_wipe + 0.02) * SR)
    fadeN = int(0.03 * SR)
    for buf in (drums, mus):
        tail = buf[:, cutN:]
        keep = buf[:, :cutN].copy()
        keep[:, -fadeN:] *= np.linspace(1, 0, fadeN)
        post = tail.copy()
        # music after the chime survives; drums never return
        if buf is mus:
            post[:, : max(0, int((t_chime - 0.01) * SR) - cutN)] = 0
        else:
            post[:] = 0
        buf[:, :cutN] = keep
        buf[:, cutN:] = post

    mix = drums * 0.9 + mus * 0.75 + fol
    # gentle high-pass at 30 Hz
    F = np.fft.rfft(mix, axis=1)
    fr = np.fft.rfftfreq(mix.shape[1], 1 / SR)
    F *= (fr / np.sqrt(fr * fr + 30.0 ** 2))[None, :]
    mix = np.fft.irfft(F, mix.shape[1], axis=1)
    # a small room on the music after the wipe only
    for dl, g in [(0.047, 0.14), (0.097, 0.08), (0.163, 0.05)]:
        i = int(dl * SR)
        a = int(t_wipe * SR)
        mix[0, a + i:] += g * mix[1, a:-i]
        mix[1, a + i:] += g * mix[0, a:-i]
    mix = mix[:, : int(cue["duration"] * SR)]
    fade = int(0.4 * SR)
    mix[:, -fade:] *= np.linspace(1, 0, fade) ** 2
    return iso.normalise(mix, out_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
