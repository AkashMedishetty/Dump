"""The film "A day off for the tools." for Dasara and Ayudha Puja: once a year the tools of a crew are garlanded and rest.
24 fps, 110.8 beats a minute: a beat is 13 frames, a bar is 52. 520 frames = 21.7 s. The last frame leads into the first one."""
BEAT, BAR, END = 13, 52, 520
CUTS = (('t01_case', 0, 78), ('t02_garlands', 78, 234), ('t03_call', 234, 338), ('t04_mark', 338, 520))
SET = {}
NAME = {}
LAND = dict(spanner=91, torch=104, drill=143, mic=156, roll=195, bit=208, measure=202)          # when each garland lands
DOTS = dict(spanner=112, drill=166, roll=0)                                                   # when a fingertip has set its dot of sandal paste
HITS = ((4, .8), (9, .6), (30, .8), (91, .35), (143, .45), (195, .35), (229, .5), (518, 1.)); CALM = ((250, 334), (400, 476))
STILL = ((44, 76), (114, 128), (168, 180), (242, 300), (312, 336), (396, 478))
INK = {}
