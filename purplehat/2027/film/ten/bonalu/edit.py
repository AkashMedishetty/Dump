"""The film "Carry the light." for Bonalu. One pot, one flame, on wet stone after the rain; then a street of them; then a city. Respectful: only the pots and their lights, no figure of the goddess, no faces.
24 fps, 96 beats a minute: a beat is 15 frames, a bar is 60. 480 frames = 20 s = 8 bars. The last frame is the first one."""
BEAT, BAR, END = 15, 60, 480
CUTS = (('b01_pot', 0, 75), ('b02_steps', 75, 180), ('b03_river', 180, 285), ('b04_mark', 285, 462), ('b05_pot', 462, 480))
SET = dict(b05_pot='b01_pot')
WORD = {}; NAME = {}
STILL = ((345, 436),)
HITS = ((180, .35), (330, .3)); CALM = ((0, 6), (338, 440), (470, 480))
INK = dict(b01_pot=0, b02_steps=0, b03_river=0, b04_mark=0, b05_pot=0)
