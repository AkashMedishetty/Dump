#!/usr/bin/env python3
"""
Score + paper foley for the PhE paper-cut film, synthesised in numpy (no samples). Timings come from timeline.json,
so every card landing, head pop, stroke and dot is a sound on the picture's own frame.

Instrumentation: a toy-like chamber set for a paper theatre. Kalimba tines (the people), a felt piano (the room),
a plucked upright bass (each card set down), and paper foley: slides, card taps, a ratchet for the flown truss,
the torn-sheet wipe, light-switch clacks, brushed strips for the mark. 112.5 bpm, D major, mixed to -14 LUFS.

Usage: python3 score.py out.wav
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "scripts"))
from phe_score import SR, band_noise, env_ad, master, place, t_axis, write_wav  # noqa: E402  (kit helpers: buffer, noise, loudness)

TL = json.load(open(os.path.join(HERE, "timeline.json")))
FPS = TL["fps"]
BEAT = TL["beat"]
DUR = TL["frames"] / FPS + 0.0
SPB = BEAT / FPS
R = np.random.default_rng(2027)


def sec(f):
    return f / FPS


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------------ instruments

def kalimba(f, v=1.0, length=1.6):
    n = int(length * SR)
    t = t_axis(n)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.55)
    y += 0.30 * np.sin(2 * np.pi * f * 5.95 * t) * np.exp(-t / 0.05)   # the tine's bright overtone
    y += 0.12 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.22)
    y *= np.clip(t / 0.002, 0, 1)
    knock = band_noise(n, 600, 2400, seed=int(f)) * env_ad(n, 0.0005, 0.006) * 0.25
    return v * (y + knock)


def felt(f, v=1.0, length=3.2):
    """felt piano: soft hammer, warm partials with decays that shorten up the series"""
    n = int(length * SR)
    t = t_axis(n)
    y = np.zeros(n)
    for h in range(1, 9):
        det = 1 + 0.0004 * h * h
        y += (0.8 / h ** 1.6) * np.sin(2 * np.pi * f * h * det * t) * np.exp(-t * (0.9 + 1.3 * h))
    y *= np.clip(t / 0.006, 0, 1)
    thud = band_noise(n, 80, 500, seed=int(f) + 3) * env_ad(n, 0.002, 0.03) * 0.15
    return v * (y + thud)


def bass(f, v=1.0, length=1.2):
    n = int(length * SR)
    t = t_axis(n)
    fi = f * (1 + 0.04 * np.exp(-t / 0.02))
    ph = 2 * np.pi * np.cumsum(fi) / SR
    y = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)) * np.exp(-t / 0.42)
    y *= np.clip(t / 0.004, 0, 1)
    return v * y


def pad_chord(notes, dur, v=0.2):
    n = int((dur + 1.5) * SR)
    t = t_axis(n)
    env = np.clip(t / 0.5, 0, 1) * np.clip((dur + 1.5 - t) / 1.5, 0, 1) ** 1.5
    y = np.zeros(n)
    for m in notes:
        f = mtof(m)
        for d in (-0.003, 0.003):
            for h, a in ((1, 1.0), (2, 0.35), (3, 0.12)):
                y += a * np.sin(2 * np.pi * f * h * (1 + d) * t + R.uniform(0, 6.28))
    return v * y * env / (len(notes) * 2)


# ------------------------------------------------------------------ paper foley

def slide(dur, v=1.0, seed=None):
    """paper sliding over paper: band noise with a fibrous crackle, rising into the contact"""
    n = int((dur + 0.05) * SR)
    t = t_axis(n)
    e = np.clip(t / max(dur, 1e-3), 0, 1) ** 1.3 * np.where(t < dur, 1, np.exp(-(t - dur) / 0.02))
    hiss = band_noise(n, 1400, 7000, tilt=-2, seed=seed)
    crk = (np.random.default_rng(seed).random(n) < 0.0025).astype(float)
    crk = np.convolve(crk, np.exp(-np.arange(80) / 12), mode="same") * band_noise(n, 2500, 9000, seed=(seed or 0) + 1)
    return v * (hiss * 0.5 + crk * 0.8) * e


def card(v=1.0, f0=150, seed=0):
    """a card set down: a low tok, a paper click and a short crinkle"""
    n = int(0.35 * SR)
    t = t_axis(n)
    fi = 70 + (f0 - 70) * np.exp(-t / 0.012)
    tok = np.sin(2 * np.pi * np.cumsum(fi) / SR) * env_ad(n, 0.001, 0.05)
    clk = band_noise(n, 1800, 7000, seed=seed) * env_ad(n, 0.0003, 0.004)
    crinkle = band_noise(n, 3000, 9000, seed=seed + 1) * env_ad(n, 0.002, 0.025) * (np.random.default_rng(seed).random(n) < 0.08)
    return v * (tok * 0.9 + clk * 0.45 + crinkle * 0.5)


def ratchet(v=1.0, seed=0):
    n = int(0.05 * SR)
    return v * band_noise(n, 1500, 5000, seed=seed) * env_ad(n, 0.0003, 0.003)


def swoosh(dur, v=1.0, seed=0):
    n = int((dur + 0.3) * SR)
    t = t_axis(n)
    pk = dur * 0.55
    e = np.where(t < pk, (t / pk) ** 2, np.exp(-(t - pk) / (dur * 0.35)))
    a = band_noise(n, 500, 5000, tilt=-1.5, seed=seed)
    crk = (np.random.default_rng(seed).random(n) < 0.004).astype(float)
    crk = np.convolve(crk, np.exp(-np.arange(60) / 10), mode="same") * band_noise(n, 2000, 9000, seed=seed + 2)
    y = (a * 0.8 + crk * 0.6) * e
    # pan right -> left over the sweep
    p = np.clip(t / dur, 0, 1)
    return v * np.vstack([y * (0.4 + 0.6 * p), y * (1.0 - 0.6 * p)])


def clack(v=1.0, seed=0):
    n = int(0.25 * SR)
    t = t_axis(n)
    body = np.sin(2 * np.pi * 220 * t) * env_ad(n, 0.0005, 0.02)
    clk = band_noise(n, 2000, 8000, seed=seed) * env_ad(n, 0.0002, 0.003)
    return v * (body * 0.5 + clk * 0.9)


def brush(dur, v=1.0, seed=0):
    n = int((dur + 0.1) * SR)
    t = t_axis(n)
    e = np.clip(t / 0.03, 0, 1) * np.clip((dur + 0.1 - t) / 0.1, 0, 1)
    return v * band_noise(n, 2200, 8000, tilt=-3, seed=seed) * e * (0.7 + 0.3 * band_noise(n, 4, 30, seed=seed + 9))


def disc(f, v=1.0):
    """a paper disc landing: a pitched wooden pop"""
    n = int(0.6 * SR)
    t = t_axis(n)
    fi = f * (1 + 0.6 * np.exp(-t / 0.008))
    y = np.sin(2 * np.pi * np.cumsum(fi) / SR) * env_ad(n, 0.001, 0.09)
    return v * (y + band_noise(n, 2500, 8000, seed=int(f)) * env_ad(n, 0.0003, 0.003) * 0.3)


def air_rise(dur, v=1.0):
    n = int((dur + 0.2) * SR)
    t = t_axis(n)
    e = np.where(t < dur, (t / dur) ** 2.4, np.exp(-(t - dur) / 0.06))
    y = band_noise(n, 900, 8000, tilt=-2, seed=77) * e
    return v * np.vstack([y, np.roll(y, int(0.004 * SR))])


# ------------------------------------------------------------------ the arrangement

D = 62  # D4
SCALE = [0, 2, 4, 7, 9]  # pentatonic for the people


def build():
    n = int((DUR + 0.5) * SR)
    mus = np.zeros((2, n))
    fol = np.zeros((2, n))
    B, HD, SH, WP, PU, EN = TL["build"], TL["heads"], TL["show"], TL["wipe"], TL["push"], TL["end"]

    # --- build: each card is a slide + a tok + a bass note (the room's walking bass line)
    lands = [("wall", B["wall"], 22, D - 24), ("screen", B["screen"], 12, D - 15), ("stage", B["stage"], 12, D - 13), ("truss", B["truss"], 20, D - 17)]
    for i, (name, f, dur, note) in enumerate(lands):
        place(fol, slide(sec(dur) * 0.8, 0.35, seed=10 + i), sec(f - dur * 0.8), pan=(-0.3 if i % 2 else 0.3))
        place(fol, card(0.9, f0=160 - i * 10, seed=20 + i), sec(f), pan=0.0)
        place(mus, bass(mtof(note), 0.8), sec(f))
    # the truss is flown in on a ratchet: one tick per held step
    for k, f in enumerate(range(B["truss"] - 20, B["truss"], 2)):
        place(fol, ratchet(0.25, seed=40 + k), sec(f), pan=0.4 * math.sin(k))
    for i in range(4):  # cans clip on
        place(fol, clack(0.25, seed=50 + i), sec(B["cans"] + i * 2), pan=-0.5 + i * 0.33)
    # seat rows slide in from alternate sides
    row_notes = [D - 22, D - 20, D - 17, D - 15]
    for i, f in enumerate(B["rows"]):
        pan = -0.6 if i % 2 == 0 else 0.6
        place(fol, slide(sec(14) * 0.9, 0.45, seed=60 + i), sec(f - 13), pan=pan)
        place(fol, card(0.8, f0=130, seed=70 + i), sec(f), pan=pan * 0.4)
        place(mus, bass(mtof(row_notes[i]), 0.75), sec(f))
    place(fol, slide(sec(12), 0.3, seed=80), sec(B["fore"] - 12))
    place(fol, card(0.7, f0=110, seed=81), sec(B["fore"]))
    # room chords on the felt piano (soft, on the bar)
    for f, chord in ((16, [D - 12, D - 5, D + 4, D + 9]), (80, [D - 15, D - 8, D + 2, D + 9]), (144, [D - 17, D - 10, D + 2, D + 7])):
        for j, m in enumerate(chord):
            place(mus, felt(mtof(m), 0.32), sec(f) + j * 0.012, pan=-0.2 + 0.13 * j)
    # labels: a paper tap
    for f in (B["places"], B["people"]):
        place(fol, card(0.45, f0=240, seed=90 + f), sec(f), pan=-0.4)
    # paper shaker on the 8ths through the build (bar 1 -> wipe)
    for k, f in enumerate(range(64, WP["in"], BEAT // 2)):
        acc = 1.0 if k % 2 == 0 else 0.6
        nn = int(0.08 * SR)
        place(fol, band_noise(nn, 3000, 10000, seed=100 + k) * env_ad(nn, 0.004, 0.02) * 0.12 * acc, sec(f), pan=0.35)

    # --- the people: each row a rising kalimba run, one tine per head
    for ri, f0 in enumerate(HD["rows"]):
        base = D + [0, 2, 4, 7][ri]
        for k in range(7):
            deg = SCALE[(k + ri) % 5] + 12 * ((k + ri) // 5)
            place(mus, kalimba(mtof(base + deg - [0, 2, 4, 7][ri]), 0.28 * (0.75 + 0.25 * (k % 2))), sec(f0 + k * 2), pan=-0.6 + k * 0.2)
            place(fol, card(0.12, f0=300, seed=200 + ri * 10 + k), sec(f0 + k * 2), pan=-0.6 + k * 0.2)
        place(mus, felt(mtof([D - 5, D - 3, D - 1, D][ri]), 0.18), sec(f0))
    # the blue one: a single clear note, alone
    place(mus, kalimba(mtof(D + 24), 0.45, length=2.2), sec(HD["hero"]))
    place(mus, kalimba(mtof(D + 19), 0.18, length=2.0), sec(HD["hero"]) + 0.004)
    # suspended chord under the people, cut by the wipe
    place(mus, pad_chord([D - 15, D - 10, D - 5, D + 2], sec(WP["in"] - HD["rows"][0]), 0.25), sec(HD["rows"][0]))

    # --- the wipe: a torn sheet pulled through; a breath of silence under it
    place(fol, swoosh(sec(WP["out"] - WP["in"]), 0.9, seed=300), sec(WP["in"]))

    # --- showtime: the downbeat, the lights, the groove
    t_show = sec(256)
    for j, m in enumerate([D - 24, D - 12, D - 5, D + 4, D + 9, D + 14]):
        place(mus, felt(mtof(m), 0.45 if j else 0.6), t_show + j * 0.008, pan=-0.3 + 0.12 * j)
    place(mus, bass(mtof(D - 24), 1.0), t_show)
    place(fol, card(1.0, f0=120, seed=310), t_show)
    for i, f in enumerate(SH["beams"]):
        place(fol, clack(0.75, seed=320 + i), sec(f), pan=-0.5 if i == 0 else 0.5)
    # groove bars 4-5: soft card kick on beats, rustle on offbeats, kalimba ostinato
    prog = [(256, [0, 4, 7, 9]), (288, [-3, 2, 7, 9]), (320, [-5, 2, 4, 7]), (352, [-3, 2, 4, 7])]
    bass_line = {256: D - 24, 288: D - 27, 320: D - 29, 352: D - 27}
    for f in range(256, PU["start"], BEAT):
        place(fol, card(0.5, f0=110, seed=400 + f), sec(f))
        nn = int(0.1 * SR)
        place(fol, band_noise(nn, 2500, 9000, seed=500 + f) * env_ad(nn, 0.006, 0.03) * 0.16, sec(f + BEAT // 2), pan=0.3)
    for f, notes in prog:
        place(mus, bass(mtof(bass_line[f]), 0.85), sec(f))
        for k in range(4):
            m = D + 12 + notes[(k * 3) % 4]
            place(mus, kalimba(mtof(m), 0.2), sec(f + k * 8), pan=0.4 * math.sin(k))
    place(mus, pad_chord([D - 12, D - 5, D + 4, D + 9], sec(PU["start"] - 256), 0.2), t_show)
    # the mark: strips brushed on, the dots land as notes (A, D, F#) and the blue one hops
    for i, (sid, (a, b)) in enumerate(SH["strokes"].items()):
        place(fol, brush(sec(b - a), 0.32, seed=600 + i), sec(a), pan=-0.3 + 0.15 * i)
    for i, (did, note) in enumerate((("P", D + 7), ("h", D + 12), ("E", D + 16))):
        f = SH["dots"][did]
        place(mus, disc(mtof(note), 0.9), sec(f), pan=-0.3 + 0.3 * i)
        place(mus, disc(mtof(note + 12), 0.25), sec(f) + 0.13, pan=-0.3 + 0.3 * i)
    place(fol, slide(sec(SH["dots"]["E"] - SH["heroDepart"]) * 0.8, 0.25, seed=650), sec(SH["heroDepart"]))

    # --- push: the room rushes past; air rises, the groove drops out
    place(fol, air_rise(sec(PU["end"] - PU["start"]), 0.6), sec(PU["start"]))
    place(mus, pad_chord([D - 10, D - 3, D + 2, D + 7], sec(PU["end"] - PU["start"]), 0.28), sec(PU["start"]))
    for k, f in enumerate(range(PU["start"], PU["end"], 4)):
        place(mus, kalimba(mtof(D + 12 + SCALE[k % 5] + 12 * (k // 5)), 0.08 + 0.012 * k), sec(f), pan=-0.7 + 0.14 * (k % 10))

    # --- the end card: resolve. Wordmark rises, three words land on three chord tones, the URL is stamped
    t_end = sec(EN["tag"][0])
    for j, m in enumerate([D - 24, D - 12, D - 5, D + 4, D + 9]):
        place(mus, felt(mtof(m), 0.42, length=4.5), t_end + j * 0.01, pan=-0.25 + 0.12 * j)
    place(mus, bass(mtof(D - 24), 0.8, length=2.0), t_end)
    place(fol, slide(0.35, 0.18, seed=700), sec(EN["word"]))
    for i, (f, m) in enumerate(zip(EN["tag"], (D + 14, D + 16, D + 21))):
        place(fol, card(0.35, f0=200, seed=710 + i), sec(f))
        place(mus, kalimba(mtof(m), 0.3, length=2.4), sec(f), pan=-0.2 + 0.2 * i)
    place(fol, card(0.3, f0=260, seed=730), sec(EN["url"]))
    place(mus, pad_chord([D - 12, D - 5, D + 2, D + 4, D + 9], DUR - t_end - 1.0, 0.55), t_end)
    # a last quiet echo of the people's motif while the card holds
    for k, m in enumerate((D + 26, D + 21, D + 19, D + 14)):
        place(mus, kalimba(mtof(m), 0.12 - 0.02 * k, length=2.0), t_end + 1.6 + k * SPB / 2, pan=0.5 - 0.3 * k)
    return mus, fol


def reverb(x, secs=1.3, wet=0.2):
    n = int(secs * SR)
    t = t_axis(n)
    ir = np.vstack([band_noise(n, 250, 7000, seed=9 + c) for c in range(2)]) * np.exp(-t / (secs / 5))
    ir[:, : int(0.012 * SR)] = 0
    out = np.zeros_like(x)
    L = x.shape[1] + n
    N = 1 << (L - 1).bit_length()
    for c in range(2):
        y = np.fft.irfft(np.fft.rfft(x[c], N) * np.fft.rfft(ir[c], N), N)[: x.shape[1]]
        out[c] = y
    out /= np.max(np.abs(out)) + 1e-9
    return x + wet * out * np.max(np.abs(x))


def main(path):
    mus, fol = build()
    mix = reverb(mus, 1.6, 0.28) + reverb(fol, 0.5, 0.12) * 0.9
    n = int(DUR * SR)
    mix = mix[:, :n]
    # high-pass at ~35 Hz (smooth FFT window): no sub rumble from toks and bass
    F = np.fft.rfft(mix, axis=1)
    fr = np.fft.rfftfreq(n, 1 / SR)
    F *= 1 / np.sqrt(1 + (35 / np.maximum(fr, 1e-3)) ** 8)
    mix = np.fft.irfft(F, n, axis=1)
    # gentle fade on the last 0.6 s
    fade = np.ones(n)
    k = int(0.6 * SR)
    fade[-k:] = np.linspace(1, 0, k) ** 2
    mix *= fade
    x, lufs, tp = master(mix, -14.0)
    write_wav(path, x)
    print(f"{path}: {DUR:.2f} s, {lufs:.1f} LUFS, true peak {tp:.1f} dBTP")


if __name__ == "__main__":
    main(sys.argv[1])
