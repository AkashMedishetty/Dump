"""The story film "The committee.": four microphones quarrel about lunch as if in a serial. Their organiser has counted it long ago.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 912 frames = 38 s. The last frame leads into the first one."""
BEAT, BAR, END = 12, 48, 912
CUTS = (('c01_board', 0, 72), ('c02_rao', 72, 144), ('c03_fatima', 144, 216), ('c04_menon', 216, 312), ('c05_kulkarni', 312, 408), ('c06_all', 408, 504), ('c07_door', 504, 552), ('c08_tablet', 552, 660), ('c09_who', 660, 720), ('c10_bow', 720, 768), ('c11_mark', 768, 890), ('c12_again', 890, 912))
SET = dict(c12_again='c01_board')
NAME = {}
FLASH = ((22, 1.), (46, .75), (90, .9), (162, 1.), (258, .35), (312, .5), (408, 1.), (420, .55), (432, .9), (444, .6), (456, 1.), (468, .65), (480, .9), (492, .7))          # lightning: frame, strength; never closer than 12 frames (two a second)
HITS = ((9, .5), (24, .7), (48, .5), (90, 1.4), (104, .4), (156, .7), (164, 1.1), (174, .5), (408, 1.), (432, .8), (456, 1.), (480, 1.), (504, 1.5), (598, .35), (756, .3)); CALM = ((790, 884),)
STILL = ((12, 20), (52, 71), (112, 143), (176, 215), (240, 311), (340, 407), (520, 551), (624, 659), (664, 719), (736, 760), (812, 884))
INK = dict(c07_door=0, c11_mark=0)
