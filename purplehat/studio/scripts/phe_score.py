#!/usr/bin/env python3
"""
PhE score + foley generator (PurpleHat Events motion kit).

Builds an original, short score from a cue list JSON: a warm additive pad that follows a chord plan, a soft pluck
bed on the beat grid, and foley that is placed on the animation's own events (dot landings and rebounds, toggle
clicks, whooshes on wipes and hops, a pencil-like hush under stroke draw-ons, a chime when the logo signs).
Everything is synthesised here (numpy only): no samples, no third-party audio.

The mix is normalised to an integrated loudness of -14 LUFS (EBU R128 / BS.1770, measured with ffmpeg's ebur128
filter) with sample peaks held under -1 dBFS by a soft limiter.

Usage
  node --no-warnings scripts/phe-cues.mjs > public/phe/audio/kit-test.cues.json
  python3 scripts/phe_score.py public/phe/audio/kit-test.cues.json public/phe/audio/kit-test.wav

Cue list JSON
  { "duration": 6, "bpm": 150, "key": "D",
    "chords": [{"beat": 0, "chord": "IVmaj9"}, ...],          # roman numeral + quality, beats 0-based
    "plucks": {"from": 1, "to": 6, "every": 0.5, "v": 0.35},   # optional pluck bed (beats)
    "cues": [{"t": 0.4, "kind": "land", "v": 0.9, "pan": -0.2, "note": 0, "bounces": {"h1": 42, "e": 0.36}}, ...] }
  kinds: land | bounce | pop | tick | toggle | whoosh | draw | rise | sign
  t, dur in seconds; v 0..1; pan -1..1; note = major-scale degree above the key's tonic (pitched landings).
"""
import json
import math
import re
import subprocess
import sys
import tempfile
import wave
import os

import numpy as np

SR = 48000
RNG = np.random.default_rng(7)  # deterministic: the same cue list always gives the same file

KEYS = {"C": 60, "C#": 61, "Db": 61, "D": 62, "D#": 63, "Eb": 63, "E": 64, "F": 65, "F#": 66, "Gb": 66, "G": 67,
        "G#": 68, "Ab": 68, "A": 69, "A#": 70, "Bb": 70, "B": 71}
MAJOR = [0, 2, 4, 5, 7, 9, 11]
ROMAN = {"I": 0, "II": 2, "III": 4, "IV": 5, "V": 7, "VI": 9, "VII": 11}
QUALITY = {  # semitones above the chord root
    "maj9": [0, 4, 7, 11, 14], "maj7": [0, 4, 7, 11], "": [0, 4, 7], "add9": [0, 4, 7, 14],
    "6sus": [0, 5, 7, 9], "sus": [0, 5, 7], "m7": [0, 3, 7, 10], "m9": [0, 3, 7, 10, 14], "m11": [0, 3, 7, 10, 17],
}


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def degree(n, tonic):
    return tonic + MAJOR[n % 7] + 12 * (n // 7)


def parse_chord(name, tonic):
    m = re.match(r"^(VII|VI|IV|V|III|II|I)(.*)$", name)
    if not m:
        raise ValueError(f"chord {name!r}: use a roman numeral + quality, e.g. IVmaj9, V6sus, Imaj9")
    root = tonic + ROMAN[m.group(1)]
    return root, QUALITY[m.group(2)]


# ------------------------------------------------------------------ helpers

def t_axis(n):
    return np.arange(n) / SR


def place(buf, sig, t0, pan=0.0, gain=1.0):
    """add a mono or stereo signal into the stereo buffer at t0 seconds, constant-power pan"""
    i0 = int(round(t0 * SR))
    if i0 >= buf.shape[1]:
        return
    if sig.ndim == 1:
        a = (pan + 1) * math.pi / 4
        sig = np.vstack([sig * math.cos(a), sig * math.sin(a)]) * math.sqrt(2)
    s0 = max(0, -i0)
    i0 = max(0, i0)
    n = min(sig.shape[1] - s0, buf.shape[1] - i0)
    if n > 0:
        buf[:, i0:i0 + n] += gain * sig[:, s0:s0 + n]


def band_noise(n, lo, hi, tilt=0.0, seed=None):
    """noise band-limited in the FFT domain (smooth log-frequency window); tilt dB/oct"""
    r = np.random.default_rng(seed) if seed is not None else RNG
    x = r.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR) + 1e-3
    lf = np.log2(f)
    c, w = (math.log2(lo) + math.log2(hi)) / 2, (math.log2(hi) - math.log2(lo)) / 2
    win = np.exp(-0.5 * ((lf - c) / max(w, 1e-3)) ** 4) * 10 ** (tilt * (lf - c) / 20)
    y = np.fft.irfft(X * win, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def env_ad(n, attack, decay):
    t = t_axis(n)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / decay)


# ------------------------------------------------------------------ instruments

def pad(buf, chords, bpm, tonic, dur):
    """warm additive pad: harmonic stacks with a soft rolloff, two voices detuned +-4 cents, slow crossfades"""
    spb = 60 / bpm
    segs = []
    for i, c in enumerate(chords):
        t0 = c["beat"] * spb
        t1 = chords[i + 1]["beat"] * spb if i + 1 < len(chords) else dur
        segs.append((t0, t1, *parse_chord(c["chord"], tonic)))
    for t0, t1, root, ints in segs:
        xf = 0.18  # crossfade
        a0, a1 = max(0.0, t0 - xf), min(dur, t1 + xf)
        n = int((a1 - a0) * SR)
        t = t_axis(n)
        att = 0.45 if t0 == 0 else 0.22
        env = np.clip(t / att, 0, 1) ** 2
        tail = np.clip((a1 - a0 - t) / (0.5 if t1 >= dur else xf * 2), 0, 1)
        env *= tail ** 1.5
        sig = np.zeros((2, n))
        # voice the chord between D3 and D5 (bass handled separately)
        notes = []
        for k, iv in enumerate(ints):
            m = root + iv
            while m > tonic + 14:
                m -= 12
            while m < tonic - 7:
                m += 12
            notes.append(m)
        for m in notes:
            f0 = mtof(m)
            for ch, cents in ((0, -4), (1, 4)):
                f = f0 * 2 ** (cents / 1200)
                ph = RNG.uniform(0, 2 * np.pi)
                for h in range(1, 9):
                    if f * h > 6000:
                        break
                    amp = (1 / h) ** 1.6 * math.exp(-0.18 * h)
                    vib = 1 + 0.0012 * np.sin(2 * np.pi * (0.21 + 0.03 * h) * t + h)
                    sig[ch] += amp * np.sin(2 * np.pi * f * h * t * vib + ph * h)
        sig *= env / len(notes)
        place(buf, sig, a0, gain=0.42)
        # bass: chord root, soft sine + a little 2nd harmonic, low octave
        b = root
        while b > tonic - 12:
            b -= 12
        fb = mtof(b)
        bass = (np.sin(2 * np.pi * fb * t) + 0.25 * np.sin(4 * np.pi * fb * t)) * env
        place(buf, bass, a0, gain=0.16)


def pluck_tone(f, v=1.0, length=0.9):
    n = int(length * SR)
    t = t_axis(n)
    y = np.zeros(n)
    for h in range(1, 7):
        y += (1 / h ** 1.4) * np.exp(-t * (3.2 + 4.5 * h)) * np.sin(2 * np.pi * f * h * t)
    y *= np.clip(t / 0.004, 0, 1)
    return v * y / 1.6


def pluck_bed(buf, spec, chords, bpm, tonic):
    spb = 60 / bpm
    beat = spec["from"]
    k = 0
    pattern = [0, 2, 1, 3, 2, 1, 3, 0]
    while beat < spec["to"] - 1e-6:
        cur = [c for c in chords if c["beat"] <= beat][-1]
        root, ints = parse_chord(cur["chord"], tonic)
        tones = sorted({(root + iv - tonic) % 12 + tonic + 12 for iv in ints})
        m = tones[pattern[k % len(pattern)] % len(tones)]
        accent = 1.0 if abs(beat - round(beat)) < 1e-6 else 0.62
        place(buf, pluck_tone(mtof(m), spec.get("v", 0.35) * accent), beat * spb, pan=0.25 * math.sin(k * 1.7), gain=0.55)
        beat += spec.get("every", 0.5)
        k += 1


def pop(f, v=1.0, decay=0.07, body=1.0):
    """soft dot pop: pitch drops onto the note, round body, tiny click on top"""
    n = int((decay * 6 + 0.02) * SR)
    t = t_axis(n)
    fi = f * (1 + 0.9 * np.exp(-t / 0.010))
    ph = 2 * np.pi * np.cumsum(fi) / SR
    y = (np.sin(ph) + 0.22 * np.sin(2 * ph)) * env_ad(n, 0.0015, decay) * body
    click = band_noise(n, 2500, 9000, seed=11) * env_ad(n, 0.0003, 0.0025) * 0.35
    return v * (y + click)


def thump(v=1.0, f0=92, f1=48, decay=0.13):
    n = int(decay * 6 * SR)
    t = t_axis(n)
    fi = f1 + (f0 - f1) * np.exp(-t / 0.03)
    return v * np.sin(2 * np.pi * np.cumsum(fi) / SR) * env_ad(n, 0.002, decay)


def click(f, v=1.0, decay=0.006):
    n = int(decay * 10 * SR)
    t = t_axis(n)
    return v * (np.sin(2 * np.pi * f * t) * 0.7 + band_noise(n, f * 0.8, f * 2.5, seed=3) * 0.5) * env_ad(n, 0.0004, decay)


def whoosh(dur, v=1.0, lo=300, hi=3500, seed=None):
    n = int((dur + 0.25) * SR)
    t = t_axis(n)
    peak = dur * 0.62
    e = np.where(t < peak, (t / peak) ** 2.2, np.exp(-(t - peak) / (0.09 + dur * 0.25)))
    a = band_noise(n, lo, hi, tilt=-2, seed=seed)
    b = band_noise(n, lo * 2, hi * 1.6, tilt=-1, seed=None if seed is None else seed + 1)
    mixu = np.clip(t / max(peak, 1e-3), 0, 1)
    y = (a * (1 - mixu) + b * mixu) * e
    st = np.vstack([y, np.roll(y, int(0.0007 * SR))])
    return v * st


def draw_hush(dur, v=1.0, seed=None):
    n = int((dur + 0.12) * SR)
    t = t_axis(n)
    e = np.clip(t / 0.03, 0, 1) * np.clip((dur + 0.12 - t) / 0.12, 0, 1)
    grain = band_noise(n, 3, 40, seed=None if seed is None else seed + 5)
    grain = 0.72 + 0.28 * grain
    return v * band_noise(n, 1800, 6500, tilt=-3, seed=seed) * e * grain


def rise(dur, f, v=1.0):
    n = int((dur + 0.15) * SR)
    t = t_axis(n)
    e = np.where(t < dur, (t / dur) ** 1.6, np.exp(-(t - dur) / 0.05))
    air = band_noise(n, 1200, 7000, tilt=-2) * e * 0.6
    fi = f * 2 ** (t / max(dur, 1e-3) * 0.25)
    tone = np.sin(2 * np.pi * np.cumsum(fi) / SR) * e * 0.25
    return v * (air + tone)


def chime(f, v=1.0):
    n = int(3.0 * SR)
    t = t_axis(n)
    y = np.zeros(n)
    for r, a, d in ((1.0, 1.0, 1.6), (2.0, 0.35, 0.9), (2.76, 0.22, 0.6), (5.40, 0.08, 0.3)):
        y += a * np.exp(-t / d) * np.sin(2 * np.pi * f * r * t)
    return v * y * np.clip(t / 0.003, 0, 1)


def bounce_contacts(h1=42.0, e=0.36, g=4200.0, v_min=40.0, hold=0.07):
    """port of brand/code/phe-logo.js bounceContacts: times (s after first impact) + strength of every contact"""
    v0 = math.sqrt(2 * g * h1)
    out = [{"t": 0.0, "hold": hold, "s": 1.0, "vOut": v0}]
    for _ in range(1, 6):
        p = out[-1]
        v_in = p["vOut"]
        s = 0.85 * (v_in / v0)
        v_out = v_in * e
        out.append({"t": p["t"] + p["hold"] + 2 * v_in / g, "hold": hold * max(0.45, s), "s": s, "vOut": 0 if v_out < v_min else v_out})
        if v_out < v_min:
            break
    return out


# ------------------------------------------------------------------ foley from cues

def foley(buf, cues, tonic):
    for i, c in enumerate(cues):
        k, t, v, pan = c["kind"], c["t"], c.get("v", 1.0), c.get("pan", 0.0)
        note = mtof(degree(c.get("note", 0), tonic + 12))
        if k in ("land", "pop"):
            place(buf, pop(note, v, decay=0.075 if k == "land" else 0.06), t, pan, 0.55)
            if k == "land":
                place(buf, thump(v * 0.9), t, 0.0, 0.5)
            b = c.get("bounces")
            if b:
                for j, bc in enumerate(bounce_contacts(b.get("h1", 42), b.get("e", 0.36))[1:]):
                    place(buf, pop(note, v * 0.5 * bc["s"], decay=0.04), t + bc["t"], pan, 0.5)
        elif k == "bounce":
            place(buf, pop(note, v * 0.5, decay=0.04), t, pan, 0.5)
        elif k == "tick":
            place(buf, click(2300, v), t, pan, 0.35)
        elif k == "toggle":
            place(buf, click(1850, v * 0.9), t - 0.03, pan, 0.4)
            place(buf, click(2600, v), t + 0.012, pan, 0.4)
            place(buf, pop(mtof(tonic + 12 + 7), v * 0.55, decay=0.05), t, pan, 0.45)
            place(buf, thump(v * 0.5, 120, 70, 0.08), t, 0.0, 0.4)
        elif k == "whoosh":
            place(buf, whoosh(c.get("dur", 0.4), v, seed=100 + i), t, pan, 0.32)
        elif k == "draw":
            place(buf, draw_hush(c.get("dur", 0.4), v, seed=200 + i), t, pan, 0.12)
        elif k == "rise":
            place(buf, rise(c.get("dur", 0.4), note, v), t, pan, 0.18)
        elif k == "sign":
            place(buf, chime(mtof(tonic + 24), v), t, -0.15, 0.22)
            place(buf, chime(mtof(tonic + 19), v * 0.7), t + 0.045, 0.2, 0.2)
        else:
            raise ValueError(f"unknown cue kind {k!r}")


# ------------------------------------------------------------------ loudness

def write_wav(path, x):
    y = np.clip(x, -1, 1)
    pcm = (y.T * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def measure(x):
    """integrated loudness (LUFS) and true peak (dBTP) via ffmpeg ebur128"""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        path = f.name
    try:
        write_wav(path, x)
        r = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True)
        txt = r.stderr[r.stderr.rfind("Summary:"):]
        lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", txt).group(1))
        tp = float(re.search(r"Peak:\s+(-?[\d.inf]+) dBFS", txt).group(1))
        return lufs, tp
    finally:
        os.unlink(path)


def soft_limit(x, ceiling=0.85):
    """smooth limiter: linear below knee, tanh shoulder up to the ceiling; gain is linked across channels"""
    knee = ceiling * 0.7
    a = np.max(np.abs(x), axis=0)
    over = a > knee
    g = np.ones_like(a)
    g[over] = (knee + (ceiling - knee) * np.tanh((a[over] - knee) / (ceiling - knee))) / a[over]
    # smooth the gain (attack ~1 ms, release ~60 ms) so the limiter does not distort
    sm = np.copy(g)
    rel = math.exp(-1 / (0.06 * SR))
    for i in range(1, len(sm)):
        sm[i] = g[i] if g[i] < sm[i - 1] else sm[i - 1] * rel + (1 - rel) * g[i]
    return x * sm


def master(x, target=-14.0):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.5
    for _ in range(5):
        lufs, tp = measure(x)
        if abs(lufs - target) < 0.15 and tp <= -1.0:
            return x, lufs, tp
        x = soft_limit(x * 10 ** ((target - lufs) / 20), ceiling=10 ** (-1.4 / 20))
    lufs, tp = measure(x)
    return x, lufs, tp


# ------------------------------------------------------------------ main

def render(spec):
    dur = float(spec["duration"])
    tonic = KEYS[spec.get("key", "D")]
    bpm = float(spec.get("bpm", 120))
    n = int(math.ceil(dur * SR))
    music = np.zeros((2, n))
    fx = np.zeros((2, n))
    chords = spec.get("chords") or [{"beat": 0, "chord": "Imaj9"}]
    pad(music, chords, bpm, tonic, dur)
    if spec.get("plucks"):
        pluck_bed(music, spec["plucks"], chords, bpm, tonic)
    foley(fx, spec.get("cues", []), tonic)
    mix = music * 0.8 + fx
    # 12 ms fade-in, 80 ms fade-out: no clicks at the edges
    t = t_axis(n)
    mix *= np.clip(t / 0.012, 0, 1) * np.clip((dur - t) / 0.08, 0, 1)
    return mix


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    spec = json.load(open(argv[1]))
    target = float(argv[argv.index("--lufs") + 1]) if "--lufs" in argv else -14.0
    x, lufs, tp = master(render(spec), target)
    write_wav(argv[2], x)
    print(f"{argv[2]}: {spec['duration']} s, {lufs:.1f} LUFS integrated, true peak {tp:.1f} dBTP")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
