"""The film "Follow your dot.": wayfinding in a big venue, told as the friendship between a suitcase and a blue dot of light on the floor. Installation study 3, for 21 May 2027.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 576 frames = 24 s = 12 bars. The last frame is the first one."""
BEAT, BAR, END = 12, 48, 576
CUTS = (('d01_lost', 0, 132), ('d02_run', 132, 216), ('d03_coffee', 216, 312), ('d04_seat', 312, 408), ('d05_mark', 408, 576))
SET, WORD, NAME = {}, {}, {}
STILL = ((478, 536),)
HITS = ((42, .3), (288, .35), (384, .25)); CALM = ((0, 6), (440, 540), (570, 576))
INK = dict(d01_lost=1, d02_run=1, d03_coffee=1, d04_seat=0, d05_mark=0)
SOFT = ((100, 164, .85),)          # sun, beams and the case that rushes past: at most three flashes a second
