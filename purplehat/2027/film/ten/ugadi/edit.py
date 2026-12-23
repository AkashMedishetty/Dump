"""The film "Six tastes, one year." for Ugadi, the Telugu new year. Six tastes go into one brass bowl, one a bar; a ladle stirs once, and the bowl is still.
24 fps, 12 frames to a beat (120 a minute), 48 to a bar, 11 bars = 528 frames = 22 s. The last frame is the first one."""
BEAT, BAR, END = 12, 48, 528
CUTS = (('u01_sweet', 0, 48), ('u02_sour', 48, 96), ('u03_salt', 96, 144), ('u04_bitter', 144, 192), ('u05_heat', 192, 240), ('u06_tang', 240, 288), ('u07_stir', 288, 352), ('u08_mark', 352, 528))
SET = dict(u08_mark='u01_sweet')
NAME = {}
STILL = ((388, 492),)
HITS = ((48, .5), (72, .7), (108, .45), (200, 1.0), (252, .7), (288, .6), (516, 1.0)); CALM = ((372, 492),)
INK = {}; FLOOR = dict(u07_stir=(1100, 1500, .42))
