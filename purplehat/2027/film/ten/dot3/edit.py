"""Dot study 3, "Up": three steel balls climb an endless spiral of drums. 24 fps, 12 frames to a beat, 24 beats = 288 frames = 12 s.
The set is a screw: one turn (seven drums and a long flight) takes 8 beats, and three turns later everything stands where it stood, three turns higher. So the last frame runs into the first."""
BEAT, BAR, END = 12, 48, 288
CUTS = (('u01_climb', 0, 288),)
NAME = {}; HITS = (); CALM = ((-60, 400),); INK = dict(u01_climb=0); LOOK = dict(clean=1.); STILL = ()
