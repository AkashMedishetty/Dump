"""A question and a button over a film that is already finished (tools/ending.py)."""
import os
BEAT, BAR, END = 12, 48, 99999
CUTS = (('e', 0, 99999),); NAME = {}; INK = dict(e=float(os.environ.get('INK', 0))); HITS = (); CALM = (); STILL = (); LOOK = {}; HALO = float(os.environ.get('HALO', 1))                    # HALO 0: nothing darker behind the words (flat grounds)
