"""The film "The first sip." for Ramzan. One long table and one minute: everything is ready, and nobody takes a sip. Then the sun is gone, one drum, and the light runs down the table.
24 fps, 90 beats a minute: a beat is 16 frames, a sixteenth 4, a bar 64. 512 frames = 21.3 s = 8 bars. The last frame is the first one."""
BEAT, BAR, END = 16, 64, 512
CUTS = (('r01_date', 0, 64), ('r02_table', 64, 192), ('r03_wait', 192, 256), ('r04_now', 256, 320), ('r05_mark', 320, 500), ('r06_open', 500, 512))
SET = dict(r04_now='r03_wait', r06_open='r01_date')
NAME = {}
HITS = ((256, .30),); CALM = ((214, 256), (356, 512))
INK = {s: 0 for s, a, b in CUTS}
STILL = ((200, 256), (400, 492))
LOOK = dict(clean=1.)
HALO = 1.35
SOFT = ((482, 500, .5),)          # the fall back into the first picture
