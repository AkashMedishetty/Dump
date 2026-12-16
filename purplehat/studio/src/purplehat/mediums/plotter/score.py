#!/usr/bin/env python3
"""
Plotter film: original score + foley, synthesised from the film's own plot data (numpy + scipy, no samples).

The plotter is the instrument. Every time the pen lands, the stepper "voice" steps to the next note of the current
chord (D major, 90 bpm), so the drawing plays its own arpeggio; while the plot is time-lapsed the arpeggiator locks to
the beat grid and speeds up with the pen, building to the moment the last line closes. Then silence, a felt marker
signs the mark (one note per stroke), three blue dabs pop on the beat, and the cut lands on a full D major 9 chord.

Foley: servo clicks on pen landings, fine-liner scratch on paper (noise shaped by how much ink is being laid), felt
marker hush, glyph taps under the tagline. Mastered to -14 LUFS integrated, peaks under -1 dBTP.

Usage: python3 score.py cues-9x16.json out.wav
"""
import json
import subprocess
import sys
import tempfile
import wave
import os
import re

import numpy as np
from scipy import signal

SR = 48000
RNG = np.random.default_rng(2027)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


D = 62  # D4
# chord tones (midi) per bar of 80 frames
CHORDS = [
    [50, 57, 62, 66, 69, 73, 76],   # bar 0  Dmaj9
    [47, 54, 59, 62, 66, 69, 76],   # bar 1  Bm11
    [43, 55, 59, 62, 66, 69, 71],   # bar 2  Gmaj9
    [45, 57, 62, 64, 69, 71, 74],   # bar 3  A sus
    [43, 55, 59, 62, 66, 69, 71],   # bar 4  Gmaj9
    [50, 57, 62, 64, 66, 69, 73],   # bar 5+ Dmaj9 (resolve)
    [50, 57, 62, 64, 66, 69, 73],
]


def chord_at(frame):
    return CHORDS[min(len(CHORDS) - 1, int(frame // 80))]


def env_adsr(n, a, d, s, r, hold):
    """a, d, r, hold in samples; s level"""
    e = np.zeros(n)
    i = 0
    seg = min(a, n)
    e[:seg] = np.linspace(0, 1, seg, endpoint=False)
    i = seg
    seg = min(d, n - i)
    e[i:i + seg] = np.linspace(1, s, seg, endpoint=False)
    i += seg
    seg = min(max(0, hold - i), n - i)
    e[i:i + seg] = s
    i += seg
    seg = min(r, n - i)
    e[i:i + seg] = np.linspace(s, 0, seg)
    return e


def place(buf, sig, t, pan=0.0, gain=1.0):
    i = int(round(t * SR))
    if i >= buf.shape[1] or i + len(sig) <= 0:
        return
    j0 = max(0, -i)
    sig = sig[j0:]
    i = max(0, i)
    n = min(len(sig), buf.shape[1] - i)
    l = np.cos((pan + 1) * np.pi / 4)
    r = np.sin((pan + 1) * np.pi / 4)
    buf[0, i:i + n] += sig[:n] * gain * l * 1.414
    buf[1, i:i + n] += sig[:n] * gain * r * 1.414


def bandnoise(n, lo, hi, order=2):
    x = RNG.standard_normal(n)
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


# ------------------------------------------------------------------ voices

def stepper_note(f, dur, v=1.0):
    """a stepper motor singing: buzzy pulse wave + step ripple, band-limited, short attack"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * f * t
    x = np.zeros(n)
    for k, a in [(1, 1.0), (2, 0.45), (3, 0.5), (4, 0.18), (5, 0.28), (7, 0.15), (9, 0.08)]:
        if f * k < 12000:
            x += a * np.sin(ph * k + 0.3 * k)
    x *= 1 + 0.18 * np.sign(np.sin(2 * np.pi * f * 0.5 * t))  # microstep ripple
    sos = signal.butter(2, [380, 4200], btype="band", fs=SR, output="sos")
    x = signal.sosfilt(sos, x)
    e = env_adsr(n, int(0.004 * SR), int(0.05 * SR), 0.55, int(0.035 * SR), n - int(0.035 * SR))
    return x * e * v * 0.35


def pluck(f, v=1.0, length=1.4, bright=1.0):
    """warm mallet pluck (additive, inharmonic touch)"""
    n = int(length * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, a, dk in [(1, 1.0, 2.2), (2, 0.35 * bright, 4.0), (3, 0.12 * bright, 6.5), (4.02, 0.06 * bright, 9.0)]:
        x += a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * dk)
    x *= 1 - np.exp(-t * 900)
    return x * v * 0.5


def click(v=1.0, f=3200, decay=0.004):
    n = int(0.03 * SR)
    t = np.arange(n) / SR
    x = bandnoise(n, f * 0.6, min(f * 1.8, 20000), 2) * np.exp(-t / decay)
    x += 0.4 * np.sin(2 * np.pi * 140 * t) * np.exp(-t / 0.012)
    return x * v * 0.6


def thock(f=73.4, v=1.0):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    fs = f * (1 + 1.2 * np.exp(-t / 0.02))
    ph = 2 * np.pi * np.cumsum(fs) / SR
    x = np.sin(ph) * np.exp(-t / 0.18)
    x += 0.3 * bandnoise(n, 600, 3000) * np.exp(-t / 0.01)
    return x * v * 0.8


def chime(f, v=1.0, length=3.5):
    n = int(length * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, a, d in [(1, 1, 1.3), (2.0, 0.5, 2.0), (2.76, 0.32, 2.8), (5.4, 0.15, 4.5), (8.93, 0.06, 6)]:
        x += a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d)
    x *= 1 - np.exp(-t * 600)
    return x * v * 0.35


def pad(buf, segments):
    """segments: list of (t0, t1, notes, level) with slow crossfades"""
    for t0, t1, notes, lvl in segments:
        n = int((t1 - t0 + 1.2) * SR)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for i, m in enumerate(notes):
            fr = mtof(m)
            for det in (-0.12, 0.12):
                f2 = fr * 2 ** (det / 12)
                x += (0.6 if m < 52 else 0.32) * (np.sin(2 * np.pi * f2 * t + i) + 0.18 * np.sin(4 * np.pi * f2 * t))
        x *= 0.06
        a = int(0.5 * SR)
        e = np.ones(n)
        e[:a] = np.linspace(0, 1, a) ** 2
        r = int(1.2 * SR)
        e[-r:] = np.linspace(1, 0, r) ** 2
        sos = signal.butter(2, 2400, btype="low", fs=SR, output="sos")
        x = signal.sosfilt(sos, x) * e * lvl
        place(buf, x, t0, 0.0)


def reverb(x, seconds=1.6, mix=0.18):
    n = int(seconds * SR)
    t = np.arange(n) / SR
    out = np.zeros_like(x)
    for ch in range(2):
        ir = RNG.standard_normal(n) * np.exp(-t * 4.2)
        sos = signal.butter(1, 5000, btype="low", fs=SR, output="sos")
        ir = signal.sosfilt(sos, ir)
        ir /= np.sqrt(np.sum(ir ** 2))
        out[ch] = signal.fftconvolve(x[ch], ir)[: x.shape[1]]
    return x * (1 - mix) + out * mix * 1.6


# ------------------------------------------------------------------ mastering

def write_wav(path, x):
    y = np.clip(x, -1, 1)
    pcm = (y.T * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def loudness(x):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "m.wav")
        write_wav(p, x)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
        s = r.stderr
        i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", s)[-1])
        pk = float(re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", s)[-1])
        return i, pk


def soft_limit(x, ceil=0.84):
    a = np.abs(x)
    over = a > ceil * 0.7
    y = x.copy()
    k = ceil * 0.7
    y[over] = np.sign(x[over]) * (k + (ceil - k) * np.tanh((a[over] - k) / (ceil - k)))
    return y


def master(x, target=-14.0):
    for _ in range(4):
        i, pk = loudness(x)
        x = soft_limit(x * 10 ** ((target - i) / 20))
    i, pk = loudness(x)
    return x, i, pk


# ------------------------------------------------------------------ the score

def main(cue_path, out_path):
    c = json.load(open(cue_path))
    fps = c["fps"]
    dur = c["duration"] / fps
    N = int((dur + 0.05) * SR)
    music = np.zeros((2, N))
    fol = np.zeros((2, N))
    fr = c["frames"]
    plot_end = c["plotEnd"]
    cut = c["cuts"][2]
    beat = c["beat"] / fps

    # --- the stepper voice: one note per landing (real time), locked to a 16th / 32nd grid once time-lapsed
    step_i = 0
    last_note_t = -1
    for f, q in enumerate(fr):
        if f >= plot_end:
            break
        t = f / fps
        ch = chord_at(f)
        if f < c["cuts"][1]:
            # real time: each landing is a note, the drawn ink decides how long the motor sings
            for k in range(min(q["lands"], 3)):
                tt = t + k / (fps * 3)
                if tt - last_note_t < 0.07:
                    continue
                m = ch[2 + (step_i % 5)] + 12
                step_i += 1
                place(music, stepper_note(mtof(m), 0.24, 0.75), tt, pan=0.25 * np.sin(step_i))
                place(fol, click(0.5), tt, pan=0.3)
                last_note_t = tt
        else:
            # time-lapse: arpeggiator on the grid, rate follows the plot's speed
            speed = q["ink"] + 6 * q["lands"]
            div = 4 if speed < 1500 else 8 if speed < 6000 else 16
            grid = beat / div * 2 if div == 16 else beat / div
            g0 = np.ceil(t / grid) * grid
            gg = g0
            while gg < t + 1 / fps:
                m = ch[1 + (step_i % 6)] + (12 if f > 230 else 0) + 12
                step_i += 1
                lvl = 0.35 + 0.5 * min(1, (f - c["cuts"][1]) / (plot_end - c["cuts"][1]))
                place(music, stepper_note(mtof(m), min(0.16, grid * 1.4), lvl), gg, pan=0.45 * np.sin(step_i * 0.7))
                if div >= 8:
                    place(fol, click(0.18, 5200, 0.002), gg, pan=-0.3 * np.sin(step_i))
                gg += grid

    # --- paper scratch: noise shaped by the ink being laid
    env = np.zeros(N)
    for f, q in enumerate(fr):
        if f >= plot_end:
            break
        rate = q["ink"]
        a = q["down"] * min(1.0, (rate / 60.0) ** 0.5) * (0.55 if f < c["cuts"][1] else 0.42 + 0.2 * min(1, rate / 9000))
        i0, i1 = int(f / fps * SR), int((f + 1) / fps * SR)
        env[i0:i1] = a
    env = signal.sosfilt(signal.butter(1, 30, btype="low", fs=SR, output="sos"), env)
    scr = bandnoise(N, 1800, 9000, 2) * env * (1 + 0.5 * bandnoise(N, 20, 120, 1))
    fol[0] += scr * 0.055
    fol[1] += scr * 0.05

    # --- cuts on the beat: a woody low hit
    for f in c["cuts"][:2]:
        place(music, thock(73.4, 0.7), f / fps)
    # --- pulse that builds under the time-lapse (beats from bar 2)
    for b in range(8, int(plot_end / c["beat"])):
        t = b * beat
        lvl = 0.25 + 0.6 * (b - 8) / (plot_end / c["beat"] - 8)
        place(music, thock(55 if b % 4 == 0 else 73.4, lvl * (1 if b % 2 == 0 else 0.55)), t)
    # last line: the plate edge rips round in one breath, then the pen lifts
    a, b = c["plateLine"]
    n = int((b - a) / fps * SR)
    tt = np.arange(n) / SR
    sw = bandnoise(n, 900, 7000) * np.sin(np.pi * tt / tt[-1]) ** 0.6
    place(fol, sw * 0.22, a / fps)
    place(fol, click(0.9, 2600, 0.006), plot_end / fps)
    place(music, thock(36.7, 0.9), plot_end / fps)

    # --- pad bed
    pad(music, [
        (0.0, 80 / fps, CHORDS[0], 0.8),
        (80 / fps, 160 / fps, CHORDS[1], 0.85),
        (160 / fps, 240 / fps, CHORDS[2], 0.8),
        (240 / fps, (plot_end - 4) / fps, CHORDS[3], 1.0),
        ((plot_end + 14) / fps, (cut - 2) / fps, CHORDS[4], 0.7),
        (cut / fps, dur - 0.2, CHORDS[5], 1.15),
    ])

    # --- the marker signs: one note per stroke + felt hush
    sign_notes = {"P": 69, "h-stem": 74, "h-arch": 78, "E-top": 76, "E-bowl": 81}
    for m in c["marker"]:
        t0, t1 = m["a"] / fps, m["b"] / fps
        place(music, pluck(mtof(sign_notes[m["id"]]), 0.8, 1.6), t0, pan=-0.3 + 0.15 * list(sign_notes).index(m["id"]))
        n = int((t1 - t0 + 0.05) * SR)
        tt = np.arange(n) / SR
        h = bandnoise(n, 500, 3500) * np.sin(np.pi * np.clip(tt / (t1 - t0 + 0.05), 0, 1)) ** 0.5
        place(fol, h * 0.18, t0)
        place(fol, click(0.35, 1800, 0.006), t0)
    # --- three blue dabs on the beat
    for i, f in enumerate(c["dots"]):
        t = f / fps
        n = int(c["dotFill"] / fps * SR)
        place(fol, bandnoise(n, 1200, 6000) * np.linspace(0.2, 1, n) * 0.15, t - c["dotFill"] / fps)
        place(music, pluck(mtof([74, 78, 81][i]), 1.0, 1.8, 1.4), t, pan=[-0.35, 0.0, 0.35][i])
        place(music, thock(73.4, 0.35), t)
    # --- the cut: the chord resolves, a chime signs off
    t = cut / fps
    place(music, thock(36.7, 1.0), t)
    for k, m in enumerate([50, 62, 69, 73, 76]):
        place(music, pluck(mtof(m), 0.55, 3.5, 0.8), t + 0.012 * k, pan=-0.4 + 0.2 * k)
    place(music, chime(mtof(86), 0.55), t + 0.02, pan=0.2)
    # wordmark rise: a soft air swell
    a, b = c["word"]
    n = int((b - a) / fps * SR)
    place(fol, bandnoise(n, 300, 2500) * np.linspace(0, 1, n) ** 2 * 0.15, a / fps)
    # tagline: the pen taps each glyph
    for i, g in enumerate(c["glyphs"]):
        place(fol, click(0.28, 2400 + 80 * (i % 5), 0.003), g / fps, pan=-0.3 + 0.6 * i / len(c["glyphs"]))
    place(fol, click(0.4, 3000, 0.004), c["url"] / fps)

    mix = reverb(music, 1.8, 0.22) + reverb(fol, 0.7, 0.08)
    # gentle fade at the very end
    fe = int(0.6 * SR)
    mix[:, -fe:] *= np.linspace(1, 0, fe) ** 1.5
    mix = signal.sosfilt(signal.butter(2, 30, btype="high", fs=SR, output="sos"), mix)
    mix, i, pk = master(mix)
    write_wav(out_path, mix)
    print(f"wrote {out_path}: {dur:.2f}s, {i:.1f} LUFS, peak {pk:.1f} dBFS")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
