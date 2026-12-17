#!/usr/bin/env python3
"""
Walkie Decoder: original sound, synthesised here (numpy + scipy), no samples.

Reads ./timeline.json (the same timing the composition uses) and writes a 48 kHz stereo WAV mastered to -14 LUFS
with peaks under -1 dBTP (master() from scripts/phe_score.py).

  static bursts + squelch      radio keying up and releasing (band-limited crackle)
  radio garble                 a formant-filtered buzz through a radio band: crew chatter you can't make out
  roger beeps                  every cut lands on one
  tension bed                  kick on each cut, hats that subdivide each line (they speed up as the cuts do)
  zips, pops, boops            the decoder's strike, the translation snapping in, the shrug
  silence                      a hard stop before the pull-back
  push + dolly                 whoosh into the radio, an impact, a long reverse whoosh out into the room
  warm pad + room murmur       the ballroom: calm. Pitched pops + a chime on the end card's logo.

  python3 src/purplehat/hooks/walkie-decoder/score.py public/phe/hooks/walkie-decoder/walkie-decoder.wav
"""
import json
import math
import os
import sys

import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "scripts"))
import phe_score as ps  # noqa: E402  (pad, pop, thump, click, whoosh, chime, place, band_noise, master, write_wav)

SR = ps.SR
TL = json.load(open(os.path.join(HERE, "timeline.json")))
FPS = TL["fps"]
DUR = TL["duration"] / FPS
TONIC = ps.KEYS[TL["key"]]
sec = lambda f: f / FPS  # noqa: E731


def tx(n):
    return np.arange(n) / SR


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="high", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="low", fs=SR, output="sos"), x)


# ------------------------------------------------------------------ radio sounds

VOWELS = [(730, 1090), (530, 1840), (300, 2250), (570, 840), (440, 1020), (660, 1700), (390, 1990)]


def radio_band(x, drive=3.5):
    y = bp(x, 380, 2900, order=3)
    y = np.tanh(drive * y / (np.max(np.abs(y)) + 1e-9))
    return y / (np.max(np.abs(y)) + 1e-9)


def garble(dur, syll, seed, f0=150.0):
    """crew chatter through a walkie: pitched buzz, a vowel per syllable, consonant ticks, radio band + drive"""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = tx(n)
    wob = lp(r.standard_normal(n), 6) * 25
    f = f0 * (1 + 0.1 * np.sin(2 * np.pi * 2.7 * t + r.uniform(0, 6)) - 0.12 * t / dur) * (1 + 0.04 * wob / (np.max(np.abs(wob)) + 1e-9))
    ph = np.cumsum(f) / SR
    src = 2 * (ph % 1) - 1 + 0.25 * r.standard_normal(n)
    w = r.uniform(0.6, 1.4, syll)
    edges = np.concatenate([[0], np.cumsum(w / w.sum())]) * n
    out = np.zeros(n)
    for k in range(syll):
        a, b = int(edges[k]), int(edges[k + 1])
        if b - a < 64:
            continue
        f1, f2 = VOWELS[r.integers(len(VOWELS))]
        seg = src[a:b]
        v = bp(seg, f1 * 0.8, f1 * 1.25) + 0.7 * bp(seg, f2 * 0.85, f2 * 1.18)
        u = np.linspace(0, 1, b - a)
        env = np.sin(np.pi * np.clip(u * 1.08, 0, 1)) ** 0.6
        out[a:b] += v * env * r.uniform(0.75, 1.0)
        # consonant: a short noise tick at the syllable start
        m = min(int(0.018 * SR), b - a)
        out[a:a + m] += bp(r.standard_normal(m), 2200, 5200) * np.linspace(1, 0, m) * 0.6
    y = radio_band(out)
    hiss = bp(r.standard_normal(n), 2000, 6500) * 0.1
    edge = np.clip(t / 0.01, 0, 1) * np.clip((dur - t) / 0.02, 0, 1)
    return (y * 0.9 + hiss) * edge


def static_burst(dur, seed, density=1.0):
    """radio static: crackle (sparse random impulses) + band noise, gated in bursts"""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = tx(n)
    noise = bp(r.standard_normal(n), 900, 7000)
    gate = (lp(r.standard_normal(n), 40) > -0.2 * density).astype(float)
    gate = lp(gate, 300)
    crackle = np.zeros(n)
    idx = r.integers(0, n, int(400 * dur * density))
    crackle[idx] = r.uniform(-1, 1, len(idx))
    crackle = hp(crackle, 1500)
    y = noise / (np.max(np.abs(noise)) + 1e-9) * gate * 0.8 + crackle * 2.2
    env = np.clip(t / 0.004, 0, 1) * np.exp(-t / (dur * 0.55))
    return y * env


def squelch(seed):
    r = np.random.default_rng(seed)
    n = int(0.09 * SR)
    t = tx(n)
    return bp(r.standard_normal(n), 1200, 6000) * np.exp(-t / 0.03) * np.clip(t / 0.003, 0, 1)


def beep(v=1.0):
    """roger beep: two short tones, a little square, through the radio band"""
    out = []
    for f, d in ((1250, 0.055), (940, 0.07)):
        n = int(d * SR)
        t = tx(n)
        x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 3 * f * t)
        out.append(x * np.clip(t / 0.003, 0, 1) * np.clip((d - t) / 0.006, 0, 1))
    y = np.concatenate(out)
    return v * bp(y, 400, 4000) * 1.2


def zip_(dur=0.17, v=1.0, seed=5, rev=False):
    """the decoder's pen: a fast rising zip"""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    t = tx(n)
    f = 700 * 2 ** (2.2 * t / dur)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35
    nz = hp(r.standard_normal(n), 2500) * 0.5
    env = (t / dur) ** 0.7 * np.clip((dur - t) / 0.015, 0, 1)
    y = (tone + nz) * env
    return v * (y[::-1] if rev else y)


def hat(v=1.0, seed=1, decay=0.025):
    r = np.random.default_rng(seed)
    n = int(decay * 8 * SR)
    t = tx(n)
    return v * hp(r.standard_normal(n), 7000) * np.exp(-t / decay)


def murmur(dur, seed=9):
    """a room of people, calm: low band noise with slow syllabic wobble"""
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    a = bp(r.standard_normal(n), 220, 1300)
    mod = 0.55 + 0.45 * np.clip(lp(r.standard_normal(n), 5) * 30, -1, 1)
    return a / (np.max(np.abs(a)) + 1e-9) * mod


def thud(v=1.0):
    """impact: low sine drop + a noise slap"""
    return ps.thump(v, 120, 38, 0.22)


# ------------------------------------------------------------------ the score

def build():
    n = int(math.ceil(DUR * SR))
    fx = np.zeros((2, n))
    bed = np.zeros((2, n))
    music = np.zeros((2, n))
    place = ps.place
    note = lambda d, o=12: ps.mtof(ps.degree(d, TONIC + o))  # noqa: E731

    lines = TL["lines"]
    D = TL["doors"]
    P = TL["pull"]
    E = TL["end"]

    # segments: (start, end, strike, meant, syllables)
    segs = []
    for i, l in enumerate(lines):
        end = lines[i + 1]["cut"] if i + 1 < len(lines) else D["cut"]
        ln = end - l["cut"]
        s = l["cut"] + max(10, round(0.27 * ln))
        syl = max(2, round(len(l["said"]) / 3.2))
        segs.append(dict(start=l["cut"], end=end, strike=s, meant=s + 3, syl=syl, gag=l["gag"], emph=l.get("emph"), meant_words=len(l["meant"].split())))

    # --- hook: static burst + impact on frame 0, "Copy that." on the radio, the subtitle, the strike
    place(fx, static_burst(0.34, 1, 1.4), 0.0, 0.0, 0.55)
    place(fx, thud(1.0), 0.0, 0.0, 0.75)
    place(fx, garble(0.42, 3, 11, 158), 0.06, -0.05, 0.42)
    place(fx, squelch(2), 0.5, 0.1, 0.18)
    place(fx, ps.pop(note(4), 0.9, decay=0.06), sec(TL["hook"]["sub"]), 0.15, 0.5)
    place(fx, ps.click(2600, 0.7), sec(TL["hook"]["sub"]), 0.15, 0.3)
    place(fx, zip_(0.2, 0.8, 3), sec(TL["hook"]["strike"]), -0.2, 0.32)

    # --- decoded lines: each cut is a roger beep + key-up static + kick; chatter; strike zip; the meaning pops
    hats_per = [4, 4, 6, 6, 8]
    for i, s in enumerate(segs):
        c = sec(s["start"])
        place(fx, beep(0.95), c - 0.01, 0.0, 0.3)
        place(fx, static_burst(0.09, 20 + i, 0.9), c, 0.0, 0.3)
        place(bed, ps.thump(1.0, 110, 44, 0.15), c, 0.0, 0.85)
        gdur = min(0.075 * s["syl"] + 0.2, (s["end"] - s["start"]) / FPS - 0.25)
        place(fx, garble(gdur, s["syl"], 40 + i, 140 + 12 * (i % 3)), c + 0.05, -0.05 + 0.1 * (i % 2), 0.4)
        place(fx, squelch(60 + i), c + 0.05 + gdur, 0.1, 0.16)
        place(fx, zip_(0.16, 0.8, 70 + i), sec(s["strike"]), -0.2, 0.3)
        place(fx, ps.pop(note([4, 2, 5, 3, 6][i]), 0.85, decay=0.055), sec(s["meant"]), 0.15, 0.48)
        place(fx, ps.click(2400, 0.5), sec(s["meant"]), 0.15, 0.25)
        if s["gag"] == "emph":
            place(fx, ps.pop(note(7), 0.8, decay=0.05), sec(s["meant"] + 2 * s["emph"] + 4), 0.2, 0.45)
        if s["gag"] == "vanish":
            place(fx, ps.whoosh(0.16, 0.7, 1500, 6000, seed=81), sec(s["end"] - 9), 0.3, 0.3)
            place(fx, ps.pop(note(1, 0), 0.6, decay=0.04), sec(s["end"] - 5), 0.3, 0.4)
        if s["gag"] == "scatter":
            for w in range(s["meant_words"]):
                place(fx, ps.whoosh(0.12, 0.5, 900, 5000, seed=90 + w), sec(s["meant"] + w), -0.4 + 0.4 * w, 0.22)
        # tension bed: hats subdivide the line, a bass pluck on the half
        L = s["end"] - s["start"]
        k = hats_per[i]
        for h in range(k):
            place(bed, hat(0.9 if h % 2 == 0 else 0.55, seed=100 + i * 10 + h), sec(s["start"] + h * L / k), 0.25 * (-1) ** h, 0.35)
        place(bed, ps.pluck_tone(ps.mtof(TONIC - 24), 1.0, 0.5), c, 0.0, 0.5)
        place(bed, ps.pluck_tone(ps.mtof(TONIC - 24 + [3, 5, 3, 7, 8][i]), 0.9, 0.4), sec(s["start"] + L / 2), 0.0, 0.45)

    # --- "Doors in five.": beep, chatter, the strike tries and backs off, the meaning, the shrug, silence
    c = sec(D["cut"])
    place(fx, beep(0.95), c - 0.01, 0.0, 0.3)
    place(fx, static_burst(0.09, 31, 0.9), c, 0.0, 0.3)
    place(bed, ps.thump(1.0, 110, 44, 0.15), c, 0.0, 0.85)
    place(bed, ps.pluck_tone(ps.mtof(TONIC - 24), 1.0, 0.6), c, 0.0, 0.5)
    place(fx, garble(0.42, 3, 77, 150), c + 0.05, 0.0, 0.4)
    place(fx, squelch(78), c + 0.47, 0.1, 0.16)
    place(fx, zip_(0.15, 0.7, 79), sec(D["strikeTry"]), -0.2, 0.28)
    place(fx, zip_(0.18, 0.6, 80, rev=True), sec(D["strikePeak"] + 2), -0.2, 0.24)
    place(fx, ps.pop(note(4), 0.85, decay=0.055), sec(D["meant_at"]), 0.15, 0.48)
    place(fx, ps.pop(note(4), 0.7, decay=0.07), sec(D["shrug"]), 0.0, 0.45)
    place(fx, ps.pop(note(1), 0.7, decay=0.09), sec(D["shrug"] + 4), 0.0, 0.45)
    silence = int(sec(D["silence"]) * SR)

    # --- push into the radio: whoosh, impact; the grab; dolly out into the room
    place(fx, ps.whoosh(sec(P["pushEnd"] - P["push"]), 1.0, 250, 4200, seed=120), sec(P["push"]), 0.0, 0.55)
    place(fx, thud(0.9), sec(P["pushEnd"]), 0.0, 0.7)
    place(fx, ps.click(1800, 0.8), sec(P["grab"] + 7), 0.0, 0.35)
    place(fx, ps.click(2600, 0.7), sec(P["grab"] + 8), 0.0, 0.3)
    dd = sec(P["dollyEnd"] - P["dolly"])
    w = ps.whoosh(dd, 1.0, 150, 2600, seed=121)
    place(fx, w[:, ::-1][:, : w.shape[1]], sec(P["dolly"]) - 0.1, 0.0, 0.42)
    # the radio still chirps, small and far away: the room never hears it
    place(fx, beep(0.5) * 0.5, sec(P["dollyEnd"] - 6), -0.5, 0.18)
    m = murmur(DUR - sec(P["dolly"]))
    mt = tx(len(m))
    m *= np.clip(mt / 1.2, 0, 1) * np.clip((sec(P["sink"]) - sec(P["dolly"]) + 0.4 - mt) / 0.6, 0, 1)
    place(fx, m, sec(P["dolly"]), 0.0, 0.06)
    # warm pad from the dolly to the end (D major after the D-minor tension)
    chords = [
        {"beat": sec(P["dolly"]) * 2, "chord": "Imaj9"},
        {"beat": sec(P["head2"]) * 2, "chord": "IVmaj9"},
        {"beat": sec(P["sink"]) * 2, "chord": "V6sus"},
        {"beat": sec(E["beats"][0]) * 2, "chord": "Imaj9"},
    ]
    ps.pad(music, chords, 120, TONIC, DUR)
    tt = tx(n)
    swell = np.clip((tt - sec(P["dolly"]) + 0.1) / 1.4, 0, 1) ** 1.5
    music *= swell
    # headline ticks
    place(fx, ps.click(2300, 0.45), sec(P["head1"]), 0.0, 0.25)
    place(fx, ps.click(2300, 0.45), sec(P["head2"]), 0.0, 0.25)
    place(fx, ps.pop(note(4), 0.55, decay=0.05), sec(P["head2"]), 0.1, 0.35)

    # --- end card: the room drops away, the LED hops, P h E land, the chime
    place(fx, ps.whoosh(0.5, 0.8, 300, 3500, seed=130), sec(P["sink"]), 0.0, 0.35)
    for j, (b, d) in enumerate(zip(E["beats"], (0, 2, 4))):
        land = ps.pop(note(d), 0.95, decay=0.075)
        place(fx, land, sec(b), -0.2 + 0.2 * j, 0.55)
        place(fx, ps.thump(0.7), sec(b), 0.0, 0.4)
        for bc in ps.bounce_contacts()[1:]:
            place(fx, ps.pop(note(d), 0.45 * bc["s"], decay=0.04), sec(b) + bc["t"], -0.2 + 0.2 * j, 0.45)
    place(fx, ps.chime(ps.mtof(TONIC + 24), 1.0), sec(E["beats"][2] + 4), -0.15, 0.24)
    place(fx, ps.chime(ps.mtof(TONIC + 19), 0.7), sec(E["beats"][2] + 5.4), 0.2, 0.2)

    # under the decoder: open-channel hiss + a low pulsing drone (D minor), so only the beat of silence is silent
    tt0 = tx(silence)
    r = np.random.default_rng(321)
    hiss = bp(r.standard_normal(silence), 1500, 6500)
    hiss = hiss / np.max(np.abs(hiss)) * (0.6 + 0.4 * np.clip(lp(r.standard_normal(silence), 8) * 20, -1, 1))
    place(bed, hiss * np.clip(tt0 / 0.3, 0, 1), 0.0, 0.0, 0.05)
    fd = ps.mtof(TONIC - 24)
    drone = np.sin(2 * np.pi * fd * tt0) + 0.5 * np.sin(2 * np.pi * fd * 1.5 * tt0) + 0.3 * np.sin(2 * np.pi * fd * 2 * tt0 * 1.003)
    rise_ = np.clip(tt0 / sec(D["silence"]), 0, 1)
    wob = 0.75 + 0.25 * np.sin(2 * np.pi * (1.2 + 2.2 * rise_) * tt0)
    place(bed, hp(drone, 50) * wob * (0.5 + 0.5 * rise_) * np.clip(tt0 / 0.5, 0, 1), 0.0, 0.0, 0.06)

    mix = fx + bed * 0.8 + music * 0.85
    # the beat of silence: everything stops (short fade to avoid a click) until the push
    s0, s1 = silence, int(sec(P["push"]) * SR)
    fade = int(0.04 * SR)
    mix[:, s0:s0 + fade] *= np.linspace(1, 0, fade)
    mix[:, s0 + fade:s1] = 0
    mix *= np.clip(tt / 0.004, 0, 1) * np.clip((DUR - tt) / 0.25, 0, 1)
    return mix


def master(x, target=-14.0):
    """as phe_score.master, with more headroom so the AAC encode still peaks under -1 dBTP"""
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.5
    for _ in range(6):
        lufs, tp = ps.measure(x)
        if abs(lufs - target) < 0.15 and tp <= -1.9:
            break
        x = ps.soft_limit(x * 10 ** ((target - lufs) / 20), ceiling=10 ** (-2.3 / 20))
    lufs, tp = ps.measure(x)
    return x, lufs, tp


def main(argv):
    out = argv[1] if len(argv) > 1 else os.path.join(HERE, "..", "..", "..", "..", "public", "phe", "hooks", "walkie-decoder", "walkie-decoder.wav")
    x, lufs, tp = master(build(), -14.0)
    ps.write_wav(out, x)
    print(f"{out}: {DUR:.2f} s, {lufs:.1f} LUFS integrated, true peak {tp:.1f} dBTP")


if __name__ == "__main__":
    main(sys.argv)
