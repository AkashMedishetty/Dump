"""The film "2 mm.": 300 chairs in perfect rows, and one of them stands 2 mm out of line. Everybody notices, nobody says a word, it puts itself right, and all 300 apologise. In the manner of a Japanese commercial: a very small thing, taken very seriously.
24 fps, 120 beats a minute: a beat is 12 frames. 492 frames = 20.5 s. No people, no known faces, no known music: only chairs, a microphone, a lamp and a taut string."""
BEAT, BAR, END = 12, 48, 492
CUTS = (('b01_rows', 0, 60), ('b02_line', 60, 108), ('b03_page', 108, 168), ('b04_gogo', 168, 204), ('b05_sweat', 204, 228), ('b06_move', 228, 288), ('b07_sorry', 288, 372), ('b08_one', 372, 396), ('b09_mark', 396, 492))
SET = {}; NAME = {}; WORD = {}; HITS = ((38, .5), (84, 1.0), (270, .5), (384, .9)); CALM = ((40, 60), (92, 108), (312, 372), (396, 492)); STILL = ((44, 60), (322, 368), (446, 492)); LOOK = dict(clean=1.)
INK = {}
STOP, TOUCH, SHIFT = 84, 270, 442            # the lens stops at the wrong foot; the foot touches the string; the last dot of the mark puts itself right
