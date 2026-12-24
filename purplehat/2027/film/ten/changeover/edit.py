"""The film "Same room, 15 minutes later." The lens goes twice round a cup of coffee that never moves; behind it a conference turns into a dinner. It stops where it began.
24 fps, 144 beats a minute: a beat is 10 frames, a bar is 40. 600 frames = 25 s = 15 bars. The last frame is the first one."""
BEAT, BAR, END = 10, 40, 600
CUTS = (('c01_cup', 0, 60), ('c02_change', 60, 320), ('c03_still', 320, 400), ('c04_mark', 400, 568), ('c05_again', 568, 600))
SET = dict(c02_change='c01_cup', c03_still='c01_cup', c04_mark='c01_cup', c05_again='c01_cup')
WORD, NAME = {}, {}
STILL = ((342, 358), (380, 396), (500, 556))
HITS = ((320, .35), (580, .2)); CALM = ((0, 20), (322, 400), (440, 562), (582, 600))
INK = {}
