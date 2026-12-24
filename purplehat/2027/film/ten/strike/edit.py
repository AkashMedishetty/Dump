"""The story film "Handed back.": after the applause a full hall takes itself apart in the right order and gives the room back. One take, backwards through everything.
24 fps, 96 beats a minute: a beat is 15 frames, a bar is 60. 600 frames = 25 s = 10 bars. The last frame is the first one."""
BEAT, BAR, END = 15, 60, 600
CUTS = (('s01_last', 0, 60), ('s02_down', 60, 300), ('s03_empty', 300, 400), ('s04_dot', 400, 460), ('s05_mark', 460, 600))
SET = {s: 'hall' for s, a, b in CUTS}
NAME = {}
STILL = ((44, 58), (376, 402), (480, 556))
HITS = ((40, .10), (60, .25), (120, .35), (150, .35), (195, .35), (240, .35), (460, .8)); CALM = ((0, 12), (404, 418), (590, 600))
INK = dict(s01_last=0, s02_down=0, s03_empty=0, s04_dot=0, s05_mark=0)
