#!/usr/bin/env python3
"""
Week 8 "Logbook: four badges": original score + foley, synthesised from the film's own plot data (numpy + scipy).

Reuses the plotter medium's instruments (mediums/plotter/score.py: stepper voice, mallet pluck, servo click, woody
thock, chime, pad, room, mastering), so the plotter films share one sound. New here: a felt piano chord for every
badge (D major 7, B minor 9, G major 7, A sus4 at 100 bpm, one per bar), card-stock foley (slides, lands, the
cascade), the pen-swap servo, and an air move for the camera's travel up the sheet.

The plotter is the instrument: in the close-ups every pen landing steps the stepper voice to the next chord tone;
under the time-lapse it locks to an 8th/16th grid whose rate follows the ink being laid. Mastered to -14 LUFS.

Usage: python3 score.py cues.json out.wav
"""
import importlib.util
import json
import os
import sys

import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("plotter_score", os.path.join(HERE, "../../mediums/plotter/score.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
SR, place, bandnoise, mtof = P.SR, P.place, P.bandnoise, P.mtof
stepper_note, pluck, click, thock, chime, pad, reverb, master, write_wav = P.stepper_note, P.pluck, P.click, P.thock, P.chime, P.pad, P.reverb, P.master, P.write_wav
RNG = np.random.default_rng(808)

# chords (midi), one per badge, then the resolve
DMAJ7 = [50, 57, 62, 66, 69, 73]
BM9 = [47, 54, 59, 62, 66, 73]
GMAJ7 = [43, 55, 59, 62, 66, 71]
ASUS4 = [45, 57, 62, 64, 69, 74]
DMAJ9 = [50, 57, 62, 64, 66, 69, 73]
GMAJ9 = [43, 55, 59, 62, 66, 69, 71]
BADGE_CHORDS = [DMAJ7, BM9, GMAJ7, ASUS4]


def felt(f, v=1.0, length=2.6):
    """felt piano: soft hammer (slow attack, few partials), slightly stretched, lowpassed, a little thump"""
    n = int(length * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, a, d in [(1, 1.0, 1.6), (2.003, 0.38, 2.6), (3.008, 0.14, 3.8), (4.015, 0.05, 5.5)]:
        x += a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * d)
    x *= 1 - np.exp(-t * 260)
    x += 0.12 * bandnoise(n, 80, 400) * np.exp(-t / 0.015)
    x = signal.sosfilt(signal.butter(2, 1800, btype="low", fs=SR, output="sos"), x)
    return x * v * 0.42


def felt_chord(buf, notes, t, v=1.0, spread=0.018):
    for k, m in enumerate(notes):
        place(buf, felt(mtof(m + 12 if m < 52 else m), v * (0.9 if k else 0.7)), t + spread * k, pan=-0.35 + 0.7 * k / max(1, len(notes) - 1))


def swish(dur, lo=700, hi=6000, v=1.0):
    """card stock sliding over paper"""
    n = int(dur * SR)
    tt = np.linspace(0, 1, n)
    x = bandnoise(n, lo, hi) * np.clip(np.sin(np.pi * tt), 0, 1) ** 1.4 * (0.6 + 0.4 * tt)
    return x * v


def tap(v=1.0):
    """a card landing flat on the stack: papery slap + soft low body"""
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    x = bandnoise(n, 400, 5000) * np.exp(-t / 0.012) * 0.9
    x += np.sin(2 * np.pi * 110 * t) * np.exp(-t / 0.05) * 0.5
    return x * v * 0.6


def servo(dur, v=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 620 + 260 * np.sin(np.pi * t / t[-1])
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + bandnoise(n, 1500, 5000) * 0.25
    return x * np.clip(np.sin(np.pi * t / t[-1]), 0, 1) ** 0.7 * v * 0.18


def main(cue_path, out_path):
    c = json.load(open(cue_path))
    fps = c["fps"]
    beat = c["beat"] / fps
    dur = c["duration"] / fps
    N = int((dur + 0.05) * SR)
    music = np.zeros((2, N))
    fol = np.zeros((2, N))
    fr = c["frames"]
    land = c["land"]
    macro = c["macro"]
    in_macro = lambda f: any(a <= f < b for a, b in macro)

    def chord_at(f):
        if f >= 324:
            return DMAJ9
        k = sum(1 for L in land if f >= L) - 1
        return BADGE_CHORDS[max(0, k)]

    # --- the stepper voice
    step_i = 0
    last = -1.0
    for f, q in enumerate(fr):
        if not q["tool"] or (q["ink"] <= 0 and q["lands"] == 0):
            continue
        t = f / fps
        ch = chord_at(f)
        if in_macro(f):
            for k in range(min(q["lands"], 2)):
                tt = t + k / (fps * 2)
                if tt - last < 0.09:
                    continue
                m = ch[1 + (step_i % (len(ch) - 1))] + 12
                step_i += 1
                place(music, stepper_note(mtof(m), 0.22, 0.6), tt, pan=0.3 * np.sin(step_i))
                place(fol, click(0.4), tt, pan=0.3)
                last = tt
            if q["lands"] == 0 and q["ink"] > 0 and t - last > beat:
                # a long real-time stroke: the motor holds a note
                m = ch[2] + 12
                place(music, stepper_note(mtof(m), 0.5, 0.45), t, pan=0.1)
                last = t
        else:
            speed = q["ink"] + 6 * q["lands"]
            div = 2 if speed < 400 else 4 if speed < 1800 else 8
            grid = beat / div
            gg = np.ceil(t / grid) * grid
            while gg < t + 1 / fps:
                m = ch[1 + (step_i % (len(ch) - 1))] + 12 + (12 if step_i % 7 == 3 else 0)
                step_i += 1
                place(music, stepper_note(mtof(m), min(0.16, grid * 1.3), 0.42), gg, pan=0.45 * np.sin(step_i * 0.7))
                if div >= 4:
                    place(fol, click(0.15, 5200, 0.002), gg, pan=-0.3 * np.sin(step_i))
                gg += grid

    # --- nib on paper: noise shaped by the ink laid (fine-liner brighter, violet pen softer)
    env = np.zeros(N)
    tone = np.zeros(N)
    for f, q in enumerate(fr):
        rate = q["ink"]
        a = q["down"] * min(1.0, (rate / 50.0) ** 0.5) * (0.6 if in_macro(f) else 0.38 + 0.18 * min(1, rate / 3000))
        i0, i1 = int(f / fps * SR), int((f + 1) / fps * SR)
        env[i0:i1] = a
        tone[i0:i1] = 1.0 if "liner" in q["tool"] else 0.0
    sm = signal.butter(1, 30, btype="low", fs=SR, output="sos")
    env = signal.sosfilt(sm, env)
    tone = signal.sosfilt(sm, tone)
    hi = bandnoise(N, 2200, 9500, 2)
    lo = bandnoise(N, 900, 4000, 2)
    scr = (hi * tone + lo * (1 - tone) * 1.3) * env * (1 + 0.5 * bandnoise(N, 20, 120, 1))
    fol[0] += scr * 0.06
    fol[1] += scr * 0.055

    # --- pen swaps and arm moves: servo + click at each pass edge
    for p in c["passes"]:
        place(fol, click(0.55, 2600, 0.005), p["f0"] / fps, pan=0.35)
        place(fol, click(0.4, 2200, 0.005), (p["f1"] + 1) / fps, pan=0.35)
        place(fol, servo(0.22, 0.8), (p["f1"] + 1) / fps, pan=0.5)

    # --- cards: each new blank slides in and lands on the bar with a felt chord
    felt_chord(music, DMAJ7, 0.0, 0.8)
    for i, L in enumerate(land[1:], start=1):
        a = (L - c["arrive"]) / fps
        place(fol, swish(c["arrive"] / fps, v=0.22), a, pan=0.4)
        place(fol, tap(0.9), L / fps)
        place(music, thock(55 if i % 2 else 49, 0.55), L / fps)
        felt_chord(music, BADGE_CHORDS[i], L / fps, 0.85)

    # --- a soft pulse on the beats while the badges are plotted
    for b in range(2, int(304 / c["beat"])):
        t = b * beat
        if any(abs(t - L / fps) < 0.05 for L in land):
            continue
        lvl = 0.16 + 0.18 * b / 17
        place(music, thock(73.4 if b % 2 else 55, lvl), t)

    # --- the stack fans out: four slides, four taps, the chord opens to D major 9
    for i, s0 in enumerate(c["cascade"]):
        place(fol, swish(c["cascadeDur"] / fps, 600, 5000, 0.16), s0 / fps, pan=0.4 - 0.27 * i)
        place(fol, tap(0.45), (s0 + c["cascadeDur"]) / fps, pan=0.4 - 0.27 * i)
    felt_chord(music, DMAJ9, 324 / fps, 1.0, 0.03)
    place(music, thock(36.7, 0.8), 324 / fps)

    # --- the line: the blue full stop pops on beat 21
    t = c["line"]["dot"][1] / fps
    place(music, pluck(mtof(81), 0.9, 1.6, 1.3), t, pan=-0.2)
    n = int(6 / fps * SR)
    place(fol, bandnoise(n, 1200, 6000) * np.linspace(0.2, 1, n) * 0.14, t - 6 / fps)

    # --- the travel up the sheet: an air move, the arm swings in
    a, b = c["pan"]
    n = int((b - a) / fps * SR)
    tt = np.linspace(0, 1, n)
    place(fol, bandnoise(n, 250, 2200) * np.sin(np.pi * tt) ** 2 * 0.3, a / fps)
    place(fol, servo(0.35, 1.0), c["armIn"][0] / fps, pan=0.4)

    # --- pad bed
    pad(music, [
        (0.0, land[1] / fps, DMAJ7, 0.7),
        (land[1] / fps, land[2] / fps, BM9, 0.75),
        (land[2] / fps, land[3] / fps, GMAJ7, 0.75),
        (land[3] / fps, 322 / fps, ASUS4, 0.85),
        (324 / fps, c["pan"][1] / fps, DMAJ9, 0.8),
        (c["pan"][1] / fps, (c["dots"][2] - 2) / fps, GMAJ9, 0.7),
        (c["dots"][2] / fps, dur - 0.2, DMAJ9, 1.05),
    ])

    # --- the marker signs (one note per stroke), three blue dabs, the resolve on the last dot
    sign = {"P": 69, "h-stem": 74, "h-arch": 78, "E-top": 76, "E-bowl": 81}
    for k, m in enumerate(c["marker"]):
        t0, t1 = m["a"] / fps, m["b"] / fps
        place(music, pluck(mtof(sign[m["id"]]), 0.75, 1.6), t0, pan=-0.3 + 0.15 * k)
        n = int((t1 - t0 + 0.05) * SR)
        tt = np.arange(n) / SR
        place(fol, bandnoise(n, 500, 3500) * np.sin(np.pi * np.clip(tt / (t1 - t0 + 0.05), 0, 1)) ** 0.5 * 0.18, t0)
        place(fol, click(0.35, 1800, 0.006), t0)
    for i, f in enumerate(c["dots"]):
        t = f / fps
        n = int(c["dotFill"] / fps * SR)
        place(fol, bandnoise(n, 1200, 6000) * np.linspace(0.2, 1, n) * 0.15, t - c["dotFill"] / fps)
        place(music, pluck(mtof([74, 78, 81][i]), 1.0, 1.8, 1.4), t, pan=[-0.35, 0.0, 0.35][i])
        place(music, thock(73.4, 0.35), t)
    t = c["dots"][2] / fps
    place(music, thock(36.7, 0.9), t)
    felt_chord(music, [50, 62, 69, 73, 76], t + 0.01, 0.9, 0.012)
    place(music, chime(mtof(86), 0.5), t + 0.02, pan=0.2)
    a, b = c["word"]
    n = int((b - a) / fps * SR)
    place(fol, bandnoise(n, 300, 2500) * np.linspace(0, 1, n) ** 2 * 0.13, a / fps)
    for i, g in enumerate(c["glyphs"]):
        place(fol, click(0.26, 2400 + 80 * (i % 5), 0.003), g / fps, pan=-0.3 + 0.6 * i / len(c["glyphs"]))
    place(fol, click(0.4, 3000, 0.004), c["url"] / fps)

    mix = reverb(music, 1.8, 0.22) + reverb(fol, 0.7, 0.08)
    fe = int(0.7 * SR)
    mix[:, -fe:] *= np.linspace(1, 0, fe) ** 1.5
    mix = signal.sosfilt(signal.butter(2, 30, btype="high", fs=SR, output="sos"), mix)
    mix, i, pk = master(mix)
    write_wav(out_path, mix)
    print(f"wrote {out_path}: {dur:.2f}s, {i:.1f} LUFS, peak {pk:.1f} dBFS")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
