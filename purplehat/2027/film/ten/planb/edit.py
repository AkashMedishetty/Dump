"""The film "Plan B is a plan.": a garden dinner, a cloud, and furniture that has rehearsed. Things act, played straight.
24 fps, 102.9 beats a minute: a beat is 14 frames, a bar is 56. 672 frames = 28 s = 12 bars. The last frame is the first one."""
BEAT, BAR, END = 14, 56, 672
CUTS = (('p01_drop', 0, 70), ('p02_look', 70, 154), ('p03_hats', 154, 210), ('p04_lift', 210, 252), ('p05_ride', 252, 364), ('p06_door', 364, 434), ('p07_one', 434, 504), ('p08_mark', 504, 656), ('p09_again', 656, 672))
SET = dict(p09_again='p01_drop')
WORD, NAME = {}, {}
STILL = ((30, 60), (76, 110), (560, 640))
HITS = ((20, .10), (226, .25), (392, .45)); CALM = ((0, 18), (556, 640), (660, 672))
INK = dict(p01_drop=1, p02_look=0, p05_ride=0, p06_door=0, p07_one=0, p08_mark=0)
LOOK = dict(clean=.8)
