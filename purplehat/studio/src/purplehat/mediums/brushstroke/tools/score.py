#!/usr/bin/env python3
"""
Score + foley for the brushstroke film. Everything is synthesised here with numpy (no samples).

  felt piano   additive, slightly inharmonic partials, felt-hammer thud, damped highs; arpeggiates the chord
               plan on the eighths while the painting forms, then answers the three dots
  pad / bass   soft additive pad and a round bass that follow the chord plan (F major, 90 bpm)
  brushes      one bristle swish per broad stroke of the painting (layers 0-2), timed, panned and sized from the
               painter's own stroke list (strokes-v.json), plus a continuous fine-brush texture whose loudness
               follows how much paint the fine brushes lay down each frame
  flow         wind that follows the flow, a swarm of tiny paper taps as strokes land on the mark, pen hushes as
               the master mark inks, felt pops for the dots, a chime under the tagline

The mix is normalised to -14 LUFS integrated with true peaks under -1 dBTP (helpers from scripts/phe_score.py).

usage: python3 tools/score.py            -> writes ../score.wav
"""
import json
import math
import os
import sys

import numpy as np
from scipy.signal import fftconvolve

HERE = os.path.dirname(os.path.abspath(__file__))
MED = os.path.dirname(HERE)
STUDIO = os.path.abspath(os.path.join(MED, "../../../.."))
sys.path.insert(0, os.path.join(STUDIO, "scripts"))
import phe_score as ps  # noqa: E402

SR = ps.SR
FPS = 30
BPM = 90
SPB = 60 / BPM
BEAT = 20  # frames
TOTAL = round(26.2 * BEAT)
DUR = TOTAL / FPS
# must match timeline.ts / engine.ts
T = dict(labelIn=210, flow=280, regroup=310, regroupDur=36, pen=390, dots=(400, 410, 420), word=422, tag=424, url=430)
PEN = {"P": (0, 10), "h-stem": (4, 10), "h-arch": (8, 15), "E-top": (11, 16), "E-bowl": (13, 22)}

rng = np.random.default_rng(29)


def fr(f):
    return f / FPS


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def place(buf, sig, t0, pan=0.0, gain=1.0):
    ps.place(buf, sig, t0, pan=pan, gain=gain)

# ------------------------------------------------------------------ instruments

def felt_piano(f, v=0.7, length=2.6, bright=0.5):
    n = int(length * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    B = 0.00035
    for h in range(1, 10):
        fh = f * h * math.sqrt(1 + B * h * h)
        if fh > 9000:
            break
        amp = (1 / h ** (1.9 - 0.7 * bright)) * (1.0 if h == 1 else 0.85)
        dec = 1.0 / (0.55 + 0.42 * h + f / 900)
        y += amp * np.exp(-t / dec) * np.sin(2 * np.pi * fh * t + h * 0.3)
    # two-stage decay of a real string: a fast drop then a long tail
    y *= 0.65 * np.exp(-t / 0.35) + 0.35
    y *= np.clip(t / 0.006, 0, 1)
    thud = ps.band_noise(int(0.06 * SR), 80, 900, seed=int(f) % 97) * ps.env_ad(int(0.06 * SR), 0.001, 0.012) * 0.25
    y[: len(thud)] += thud
    rel = np.clip((length - t) / 0.4, 0, 1)
    return v * y * rel / 2.2


def pad_voice(freqs, dur, v=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f in freqs:
        for det in (-0.0025, 0.0025):
            for h, a in ((1, 1.0), (2, 0.32), (3, 0.12), (4, 0.05)):
                y += a * np.sin(2 * np.pi * f * (1 + det) * h * t + rng.random() * 6)
    att = np.clip(t / 0.9, 0, 1) ** 1.5
    rel = np.clip((dur - t) / 0.9, 0, 1)
    return v * y * att * rel / (len(freqs) * 2.5)


def bass(f, dur, v=0.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) + 0.18 * np.sin(4 * np.pi * f * t)
    e = np.clip(t / 0.05, 0, 1) * np.exp(-t / 2.5) * np.clip((dur - t) / 0.3, 0, 1)
    return v * y * e


def swish(length, v, lo, hi, seed, glide=1.0):
    """one bristle stroke on paper: band noise with a fast press, a long drag and a soft lift; bristle flutter"""
    n = int((length + 0.12) * SR)
    t = np.arange(n) / SR
    att = 0.018 + 0.03 * (length > 0.3)
    e = np.clip(t / att, 0, 1) ** 1.2 * np.exp(-np.maximum(t - att, 0) / max(0.05, length * 0.55))
    a = ps.band_noise(n, lo, hi, tilt=-2.5, seed=seed)
    b = ps.band_noise(n, lo * 1.5 * glide, hi * 1.3 * glide, tilt=-1.5, seed=seed + 1)
    u = np.clip(t / (length + 0.05), 0, 1)
    flutter = 0.75 + 0.25 * ps.band_noise(n, 12, 70, seed=seed + 2)
    return v * (a * (1 - u) + b * u) * e * flutter


def reverb(x, seconds=1.8, mix=0.22, seed=3):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    ir = np.vstack([r.standard_normal(n), r.standard_normal(n)]) * np.exp(-t / (seconds / 6.5))
    # darker tail
    k = int(0.0006 * SR)
    ir = np.cumsum(ir, axis=1)
    ir[:, k:] -= ir[:, :-k]
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True))
    wet = np.vstack([fftconvolve(x[0], ir[0])[: x.shape[1]], fftconvolve(x[1], ir[1])[: x.shape[1]]])
    return x * (1 - mix) + wet * mix * 1.6

# ------------------------------------------------------------------ the arrangement

F2, F3 = 41, 53
CHORDS = [  # (beat, root midi, chord tones as midi)
    (0, 41, [53, 57, 60, 64, 67]),      # Fmaj9
    (4, 38, [50, 53, 57, 60, 64]),      # Dm9
    (8, 46, [50, 53, 57, 58, 60]),      # Bbmaj9
    (12, 43, [50, 53, 55, 57, 58]),     # Gm9
    (16, 48, [53, 55, 58, 60, 62]),     # C9sus4
    (20, 41, [53, 55, 57, 60, 64]),     # Fadd9 / maj9
    (26.2, 41, []),
]


def chord_at(beat):
    c = CHORDS[0]
    for ch in CHORDS:
        if ch[0] <= beat:
            c = ch
    return c


def music():
    buf = np.zeros((2, int(DUR * SR) + SR))
    # pad + bass under each chord
    for (b0, root, tones), (b1, _, _) in zip(CHORDS[:-1], CHORDS[1:]):
        dur = (b1 - b0) * SPB + 0.9
        lvl = 0.10 if b0 < 14 else 0.15
        place(buf, pad_voice([mtof(m) for m in tones[:4]], dur, lvl), b0 * SPB)
        place(buf, bass(mtof(root), dur, 0.13), b0 * SPB)
    # felt piano: the painter's tempo. one note a beat at first, eighths once the small brushes are busy
    pattern = [0, 2, 4, 1, 3, 2, 4, 3]
    k = 0
    beat = 0.0
    while beat < 10.0 - 1e-6:
        dens = 1.0 if beat < 2 else (0.5 if beat >= 4 else 1.0)
        if beat < 2 or abs((beat / dens) - round(beat / dens)) < 1e-6:
            _, _, tones = chord_at(beat)
            m = tones[pattern[k % len(pattern)] % len(tones)] + 12
            downbeat = abs(beat - round(beat)) < 1e-6
            v = (0.5 if downbeat else 0.32) * (0.8 + 0.2 * math.sin(k * 0.9))
            place(buf, felt_piano(mtof(m), v, 2.2, 0.45), beat * SPB, pan=0.35 * math.sin(k * 1.3))
            k += 1
        beat += 0.5
    # the hold: a two-note answer as the label rises, then space
    for bt, m, v in ((10.5, 72, 0.42), (11.0, 69, 0.36), (12.0, 67, 0.3), (13.0, 65, 0.26)):
        place(buf, felt_piano(mtof(m), v, 3.0, 0.4), bt * SPB, pan=-0.1)
    # dots: three rising notes on the beat, then the signature chord
    for i, (f, m) in enumerate(zip(T["dots"], (69, 72, 77))):
        place(buf, felt_piano(mtof(m), 0.55, 3.2, 0.55), fr(f), pan=(-0.25, 0.0, 0.25)[i])
    for m, v in ((41, 0.45), (53, 0.32), (60, 0.26), (64, 0.22), (67, 0.2)):
        place(buf, felt_piano(mtof(m), v, 5.0, 0.35), fr(T["tag"]))
    return buf


def foley():
    buf = np.zeros((2, int(DUR * SR) + SR))
    data = json.load(open(os.path.join(MED, "strokes-v.json")))
    W = data["w"]
    S = np.array(data["strokes"], dtype=np.float64)
    x, L, w, o, layer, t0, d = S[:, 0], S[:, 3], S[:, 4], S[:, 8], S[:, 9], S[:, 10], S[:, 11]
    ink = S[:, 7]
    # broad strokes: one swish each (paper-white glazes are quieter: thinner paint)
    for i in np.where(layer <= 2)[0]:
        if layer[i] == 2 and rng.random() > 0.35:
            continue
        size = math.sqrt(L[i] * w[i])
        v = (0.010 + 0.0019 * size) * (0.6 + 0.6 * o[i]) * (0.6 if ink[i] == 3 else 1.0)
        lo = 260 + 9000 / (w[i] + 20)
        hi = lo * 7
        length = max(0.08, d[i] / FPS * 1.5 + L[i] / 900)
        place(buf, swish(length, v, lo, hi, seed=int(i) % 991, glide=1.1), fr(t0[i]), pan=float(np.clip((x[i] / W) * 2 - 1, -1, 1) * 0.7))
    # fine brushes: a continuous dry texture following the paint laid per frame
    nfr = TOTAL + 30
    energy = np.zeros(nfr)
    for i in np.where(layer >= 3)[0]:
        f0 = int(t0[i])
        for k in range(int(d[i])):
            if f0 + k < nfr:
                energy[f0 + k] += L[i] * w[i] * o[i] / d[i]
    energy = np.sqrt(energy / (energy.max() + 1e-9))
    env = np.interp(np.arange(buf.shape[1]) / SR, np.arange(nfr) / FPS, energy)
    tex = ps.band_noise(buf.shape[1], 2400, 11000, tilt=-2, seed=41)
    grain = 0.6 + 0.4 * ps.band_noise(buf.shape[1], 20, 160, seed=43)
    buf[0] += 0.07 * tex * env * grain
    buf[1] += 0.07 * np.roll(tex, 37) * env * grain
    # the flow: wind that swells with the current and narrows into the regroup
    fl0, fl1 = fr(T["flow"]), fr(T["pen"])
    n = int((fl1 - fl0 + 0.6) * SR)
    t = np.arange(n) / SR
    span = fl1 - fl0
    e = np.clip(t / 0.9, 0, 1) ** 2 * np.clip((span + 0.4 - t) / 0.7, 0, 1)
    lo_sweep = ps.band_noise(n, 250, 1400, tilt=-3, seed=51)
    hi_sweep = ps.band_noise(n, 900, 5200, tilt=-2, seed=52)
    u = np.clip(t / span, 0, 1)
    wind = (lo_sweep * (1 - u) + hi_sweep * u) * e * (0.75 + 0.25 * ps.band_noise(n, 0.5, 3, seed=53))
    place(buf, np.vstack([wind, np.roll(wind, int(0.011 * SR))]), fl0, gain=0.30)
    # landing taps: each stroke that lands on the mark (arrivals spread along the pen order)
    for j in range(170):
        gs = j / 170
        fa = T["regroup"] + gs * 36 + rng.random() * 8 + T["regroupDur"] * 0.9
        place(buf, swish(0.05, 0.035 + 0.02 * rng.random(), 1800, 9000, seed=600 + j), fr(fa), pan=-0.6 + 1.2 * gs)
    # the master pen
    for k, (sid, (a, b)) in enumerate(PEN.items()):
        place(buf, ps.draw_hush(fr(b - a), 0.10, seed=70 + k), fr(T["pen"] + a), pan=-0.4 + 0.2 * k)
    # dots: felt pops pitched to the notes
    for i, (f, m) in enumerate(zip(T["dots"], (69, 72, 77))):
        place(buf, ps.pop(mtof(m), 0.32, decay=0.06), fr(f), pan=(-0.25, 0.0, 0.25)[i])
    # word + tagline + url
    place(buf, ps.whoosh(0.35, 0.05, 600, 4000, seed=81), fr(T["word"]) - 0.1)
    place(buf, ps.chime(mtof(89), 0.10), fr(T["tag"]))
    place(buf, ps.chime(mtof(84), 0.05), fr(T["url"]), pan=0.2)
    return buf


def main():
    m = music()
    f = foley()
    n = int(DUR * SR)
    mix = reverb(m[:, :n] * 1.0, 2.2, 0.28) + reverb(f[:, :n], 1.0, 0.12, seed=5) * 2.2
    # fade the very end
    tail = int(0.6 * SR)
    mix[:, -tail:] *= np.linspace(1, 0, tail) ** 1.5
    out, lufs, tp = ps.master(mix)
    ps.write_wav(os.path.join(MED, "score.wav"), out)
    print(f"score.wav: {DUR:.2f} s, {lufs:.1f} LUFS, true peak {tp:.1f} dBTP")


if __name__ == "__main__":
    main()
