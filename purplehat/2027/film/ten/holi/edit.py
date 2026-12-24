"""The film "In our colours." for Holi. Powder on a drum skin, a white kurta, six things of an event, everything at once, and a wall that keeps one clean place.
24 fps, 11 frames to a beat (130.9 a minute), 44 to a bar, 11 bars = 484 frames = 20.2 s. The last frame is the first one."""
BEAT, BAR, END = 11, 44, 484
CUTS = (('h01_dhol', 0, 44), ('h02_kurta', 44, 132), ('h03_mic', 132, 154), ('h03_chair', 154, 176), ('h03_cup', 176, 198), ('h03_badge', 198, 220), ('h03_bell', 220, 242), ('h03_headset', 242, 264), ('h04_all', 264, 308), ('h05_wall', 308, 462), ('h06_again', 462, 484))
SET = {'h03_'+k: 'h03_things' for k in ('mic', 'chair', 'cup', 'badge', 'bell', 'headset')}; SET['h06_again'] = 'h01_dhol'
NAME = {}
HITS = ((6, .5), (17, .5), (28, .6), (55, 1.0), (88, .7), (99, .9), (136, .8), (158, .8), (180, .8), (202, .7), (224, .7), (246, .7), (275, 1.1), (341, .7), (473, .4)); CALM = ((352, 455),)
INK = dict(h01_dhol=1, h02_kurta=lambda t: 1.-min(1., max(0., (t-43)/3.)), h03_mic=1, h03_chair=1, h03_cup=0, h03_badge=0, h03_bell=1, h03_headset=1, h04_all=1, h05_wall=0, h06_again=1)
STILL = ((372, 455),)
LOOK = dict(clean=1.)
