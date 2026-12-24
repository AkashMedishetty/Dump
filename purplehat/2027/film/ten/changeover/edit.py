"""The film "Same room, 15 minutes later.": a conference hall becomes a dinner while the delegates have coffee. The lens circles a cup that never moves.
24 fps, 10 frames to a beat (144 a minute), 40 to a bar, 15 bars = 600 frames = 25 s. One set, one take. The last frame is the first one."""
BEAT, BAR, END = 10, 40, 600
CUTS = (('c01_cup', 0, 60), ('c02_change', 60, 320), ('c03_still', 320, 400), ('c04_mark', 400, 600))
SET = {s: 'room' for s, a, b in CUTS}
NAME = {}
HITS = ((40, .18), (102, .3), (135, .4), (160, .5), (246, .45), (320, .7), (580, .2)); CALM = ((0, 16), (322, 368), (446, 552), (586, 600))
INK = dict(c01_cup=0, c02_change=0, c03_still=0, c04_mark=0)
STILL = ((326, 344), (462, 548))
