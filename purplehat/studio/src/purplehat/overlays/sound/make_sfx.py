#!/usr/bin/env python3
"""
One-shot SFX for the overlay templates, synthesised with the PhE score's own voices (scripts/phe_score.py: no
samples, no third-party audio). Each file is peak-normalised to -3 dBFS so the templates' `sfx` layer sits under
music; the full TemplateDemo soundtrack is mixed and mastered to -14 LUFS separately (see README).

Usage (from purplehat/studio):
  python3 src/purplehat/overlays/sound/make_sfx.py public/overlays/sfx
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../../../scripts")))
import phe_score as S  # noqa: E402

TONIC = S.KEYS["D"]


def buf(sec):
    return np.zeros((2, int(sec * S.SR)))


def finish(x, peak_db=-3.0):
    n = x.shape[1]
    t = S.t_axis(n)
    x = x * np.clip((n / S.SR - t) / 0.03, 0, 1)
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)


def note(deg, octave=1):
    return S.mtof(S.degree(deg, TONIC + 12 * octave))


def make():
    out = {}
    # letterbox bars + card slam: thump + a tight click
    b = buf(0.7)
    S.place(b, S.thump(1.0, 110, 46, 0.16), 0.0)
    S.place(b, S.click(1900, 0.6), 0.0)
    S.place(b, S.whoosh(0.12, 0.35, seed=3), 0.0)
    out["slam"] = finish(b)
    # checklist tick: click + pitched pop
    b = buf(0.5)
    S.place(b, S.click(2400, 0.8), 0.0)
    S.place(b, S.pop(note(4), 0.7, decay=0.05), 0.004)
    out["tick"] = finish(b)
    # mission complete stamp: heavy land, toggle clicks, chime
    b = buf(2.4)
    S.place(b, S.thump(1.0, 96, 40, 0.2), 0.0)
    S.place(b, S.pop(note(0), 0.9, decay=0.08), 0.0)
    S.place(b, S.click(1850, 0.6), 0.0)
    S.place(b, S.chime(S.mtof(TONIC + 24), 0.35), 0.05)
    S.place(b, S.chime(S.mtof(TONIC + 19), 0.25), 0.09, pan=0.2)
    out["stamp"] = finish(b)
    # callout pin pop
    b = buf(0.6)
    S.place(b, S.pop(note(2), 0.9, decay=0.06), 0.0)
    S.place(b, S.draw_hush(0.25, 0.25, seed=9), 0.02)
    out["pop"] = finish(b)
    # whooshes for the speed ramp: the peak (62% of dur) is the cut; a soft thump marks it
    for name, dur in (("whoosh-short", 0.45), ("whoosh", 0.7), ("whoosh-long", 1.0)):
        b = buf(dur + 0.6)
        S.place(b, S.whoosh(dur, 1.0, lo=220, hi=4200, seed=21), 0.0)
        S.place(b, S.thump(0.55, 80, 44, 0.12), dur * 0.62)
        out[name] = finish(b)
    # exit: a short reversed-feel rise
    b = buf(0.6)
    S.place(b, S.whoosh(0.25, 0.7, lo=500, hi=6000, seed=33), 0.0)
    out["out"] = finish(b, -6.0)
    return out


def main(argv):
    dest = argv[1] if len(argv) > 1 else "public/overlays/sfx"
    os.makedirs(dest, exist_ok=True)
    for name, x in make().items():
        S.write_wav(os.path.join(dest, name + ".wav"), x)
        print(f"{dest}/{name}.wav  {x.shape[1] / S.SR:.2f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
