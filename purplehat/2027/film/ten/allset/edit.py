"""The film "All set." for stage, light and LED. An empty hall sets itself: truss, headsets, a wall of light, lamps, chairs. The word that stays: set.
24 fps, 120 beats a minute: a beat is 12 frames, a bar is 48. 768 frames = 32 s = 16 bars. The last frame is the first one."""
BEAT, BAR, END = 12, 48, 768
CUTS = (('s01_empty', 0, 66), ('s02_up', 66, 144), ('s03_head', 144, 204), ('s04_sun', 204, 288), ('s05_light', 288, 348), ('s06_re', 348, 432), ('s07_all', 432, 540), ('s08_mark', 540, 720), ('s09_home', 720, 768))
SET = dict(s07_all='s06_re', s08_mark='s06_re', s09_home='s01_empty')          # these go on in the set before (or come back to it)
WORD = dict(s02_up='up', s03_head='head', s04_sun='sun', s05_light='alight', s06_re='re', s07_all='all')
NAME = dict(s02_up='Rigging', s03_head='Crew', s04_sun='LED walls', s05_light='Lighting', s06_re='Changeovers', s07_all='Stage & production')
STILL = ((0, 20), (126, 143), (180, 203), (268, 287), (326, 340), (524, 539), (606, 716))          # reels/quick.py: here the final may compute more frames
HITS = ((24, .5), (36, .9), (51, .5), (80, .5), (96, .35), (102, .45), (156, .4), (252, .6), (360, .9), (372, .7), (395, .5), (408, .9), (516, .5), (528, .6)); CALM = ((0, 18), (748, 768))
_r = lambda t, a, b: float(min(1, max(0, (t-a)/(b-a))))
INK = dict(s01_empty=0, s02_up=0, s03_head=0, s04_sun=0, s05_light=lambda t: _r(t, 50, 55), s06_re=lambda t: 1-_r(t, 5, 10), s07_all=0, s08_mark=0, s09_home=0)          # ten/caps.py
FLOOR = dict(s05_light=(1130, 1330, .42))
