"""The film "Off the wall." for projection mapping. One plaster facade; only the light on it changes, until the wall itself comes off. The word that stays: wall.
24 fps, 96 beats a minute: a beat is 15 frames, a bar is 60. 780 frames = 32.5 s = 13 bars. The last frame is the first one."""
BEAT, BAR, END = 15, 60, 780
CUTS = (('a01_off', 0, 75), ('a02_brick', 75, 150), ('a03_fire', 150, 225), ('a04_flower', 225, 300), ('a05_fourth', 300, 390), ('a06_wall', 390, 465), ('a07_off', 465, 570), ('a08_dark', 570, 735), ('a09_same', 735, 780))
SET = dict(a08_dark='a07_off', a09_same='a01_off')
WORD = dict(a02_brick='brick', a03_fire='fire', a04_flower='flower', a05_fourth='fourth', a06_wall='wall to', a07_off='off the')
NAME = dict(a02_brick='3D mapping', a03_fire='Light & effects', a04_flower='Façades', a05_fourth='Stage mapping', a06_wall='Immersive rooms', a07_off='Projection mapping')
STILL = ((0, 28), (600, 733), (750, 779))
HITS = ((30, .5), (75, .5), (150, .4), (214, .9), (300, .45), (315, .7), (330, 1.3), (390, .5), (465, .35), (570, 1.0), (735, .35)); CALM = ((0, 18), (760, 780))
INK = {}          # white words everywhere: ten/wall/fx.py lays a soft blue shade behind them
