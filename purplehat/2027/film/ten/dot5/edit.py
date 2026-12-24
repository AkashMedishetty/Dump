"""Dot study 5, "Cradle": a Newton's cradle as tall as a door. The wires are 99.4 cm long, so by the law of the pendulum it clicks exactly once a second, on every second beat. 24 fps, 12 frames to a beat, 288 frames = 12 s = 12 clicks."""
BEAT, BAR, END = 12, 48, 288
CUTS = (('p01_swing', 0, 288),)
NAME = {}; HITS = (); CALM = ((-90, 500),); INK = dict(p01_swing=0); LOOK = dict(clean=1.); STILL = ()
CLICK = tuple(range(4, 288, 24))                                                          # even ones: the left ball comes in, the right one flies out
