"""The film "Five lines.": the whole brief we need fits on a postcard. It is set in metal type and printed on the beat.
24 fps, 120 beats a minute: a beat is 12 frames, a bar 48. 576 frames = 24 s = 12 bars. The last frame is the first one."""
BEAT, BAR, END = 12, 48, 576
CUTS = (('b01_case', 0, 48), ('b02_why', 48, 96), ('b03_who', 96, 144), ('b04_when', 144, 192), ('b05_where', 192, 240), ('b06_much', 240, 288), ('b07_press', 288, 352), ('b08_mark', 352, 576))
NAME = {}
STAMP = dict(b02_why=24, b03_who=24, b04_when=24, b05_where=10, b06_much=24, b07_press=30)          # when the metal meets the card, in frames of the scene
HITS = ((24, .4), (36, .5), (72, 1.0), (120, 1.0), (168, 1.0), (202, .9), (216, .5), (264, 1.0), (318, 1.5), (408, .8)); CALM = ((0, 6), (430, 492), (568, 576))
STILL = ((80, 94), (128, 142), (176, 190), (222, 238), (272, 286), (334, 350), (420, 496))
INK = dict(b01_case=0, b02_why=0, b03_who=0, b04_when=0, b05_where=0, b06_much=0, b07_press='auto', b08_mark='auto')
