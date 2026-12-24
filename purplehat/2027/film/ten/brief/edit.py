"""The film "Five lines.": the whole brief we need fits on a postcard. It is set in metal type and printed on the beat.
24 fps, 120 beats a minute: a beat is 12 frames, a bar 48. 576 frames = 24 s = 12 bars. The last frame is the first one."""
BEAT, BAR, END = 12, 48, 576
CUTS = (('b01_case', 0, 48), ('b02_why', 48, 96), ('b03_who', 96, 144), ('b04_when', 144, 192), ('b05_where', 192, 240), ('b06_much', 240, 288), ('b07_press', 288, 352), ('b08_mark', 352, 540), ('b09_in', 540, 576))
SET = dict(b09_in='b01_case')
NAME = {}
STAMP = dict(b02_why=24, b03_who=24, b04_when=24, b05_where=10, b06_much=24, b07_press=24, b08_mark=44)          # when the metal meets the card, in frames of the scene
HITS = ((24, .4), (36, .5), (72, 1.0), (120, 1.0), (168, 1.0), (202, .9), (216, .5), (264, 1.0), (292, .25), (298, .3), (304, .35), (312, 1.5), (396, .9)); CALM = ((0, 6), (420, 520), (568, 576))
STILL = ((80, 94), (128, 142), (176, 190), (222, 238), (272, 286), (330, 350), (412, 520))
INK = dict(b01_case=0, b02_why=0, b03_who=0, b04_when=0, b05_where=0, b06_much=0, b07_press='auto', b08_mark=1, b09_in=0)
SOFT = ((42, 72, .6),)          # the light is evened out over the cut from the case to the stick
