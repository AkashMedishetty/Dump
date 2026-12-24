"""The study film "Follow your dot.": wayfinding in a big venue, as the friendship between a white cabin suitcase and a dot of light on the floor. One unbroken shot at knee height.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 624 frames = 26 s = 13 bars. The last frame is the first one."""
BEAT, BAR, END = 12, 48, 624
CUTS = (('d01_lost', 0, 60), ('d02_run', 60, 216), ('d03_coffee', 216, 312), ('d04_seat', 312, 480), ('d05_mark', 480, 624))
SET = {s: 'hall' for s, a, b in CUTS if s != 'd05_mark'}          # one hall, one shot
WORD = {}; NAME = {}
STILL = ((430, 452), (530, 588))
HITS = ((132, .35), (264, .25), (408, .3)); CALM = ((0, 10), (505, 588), (612, 624))
INK = dict(d01_lost=1, d02_run=1, d03_coffee=1, d04_seat=0, d05_mark=0)
SOFT = ((140, 208, .5),)          # tools/film.sh: other cases and their shadows cross the floor here; the light is evened out a little
