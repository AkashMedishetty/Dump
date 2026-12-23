"""The film "First, this." for Ganesh Chaturthi. Before the stage, before the sound, before the lights: a floor is washed and drawn on. The deity is never shown, not even as a shadow.
24 fps, 14 frames to a beat (102.9 a minute), 56 to a bar, 9 bars = 504 frames = 21 s. The last frame is the first one."""
BEAT, BAR, END = 14, 56, 504
CUTS = (('g01_line', 0, 84), ('g02_pattern', 84, 196), ('g03_gifts', 196, 308), ('g04_mark', 308, 504))
SET = dict(g02_pattern='g01_line', g03_gifts='g01_line', g04_mark='g01_line')
NAME = {}
STILL = ((0, 14), (266, 300), (372, 458), (494, 503))
HITS = ((238, .25),); CALM = ((0, 10), (366, 460), (494, 504))
INK = {}
