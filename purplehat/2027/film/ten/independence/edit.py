"""The film "Free to gather." for Independence Day. A lock springs open, a gate swings wide, and on an empty meadow a thousand chairs come together, all of them facing each other. No flag, no emblem, no monument.
24 fps, 14 frames to a beat (102.9 a minute), 56 to a bar, 9 bars = 504 frames = 21 s. The last frame is the first one."""
BEAT, BAR, END = 14, 56, 504
CUTS = (('i01_lock', 0, 56), ('i02_gate', 56, 112), ('i03_one', 112, 168), ('i04_many', 168, 308), ('i05_mark', 308, 490), ('i06_again', 490, 504))
SET = dict(i04_many='i03_one', i05_mark='i03_one', i06_again='i01_lock')
NAME = {}
STILL = ((0, 12), (376, 462), (498, 503))
HITS = ((14, .7), (112, .2), (126, .35), (140, .35), (154, .35), (308, .5)); CALM = ((0, 11), (366, 466), (494, 504))
FLOOR = dict(i04_many=(1100, 1300, .2))
INK = dict(i01_lock=0, i02_gate=0, i03_one=0, i04_many=0, i05_mark=0, i06_again=0)
