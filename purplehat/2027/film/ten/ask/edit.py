"""The film "Ask the room.": an installation study. Every seat has one white ball, the stage has two glass tubes, five metres high. A vote you can see, hear and nearly touch; and what a room says when it is asked properly.
24 fps, 110.8 beats a minute: a beat is 13 frames, a bar is 52. 520 frames = 21.7 s = 10 bars. The last frame is the first one."""
BEAT, BAR, END = 13, 52, 520
CUTS = (('a01_question', 0, 52), ('a02_vote', 52, 208), ('a03_last', 208, 312), ('a04_both', 312, 364), ('a05_mark', 364, 520))
SET = {s: 'hall' for s, a, b in CUTS}
NAME = {}
STILL = ((4, 44), (268, 284), (296, 311), (420, 478))
HITS = ((52, .35), (118, .8), (222, .35), (351, .5), (364, .9), (390, .4)); CALM = ((0, 12), (412, 484), (508, 520))
INK = {s: 0 for s, a, b in CUTS}
SOFT = ((88, 128, .6), (160, 206, .6))          # white balls close to the lens: there the light of large areas is evened out a little
