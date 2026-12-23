"""The film "Off the wall." for projection mapping. One plaster facade; only the light on it changes, until the wall itself comes off. The word that stays: wall.
24 fps, 96 beats a minute: a beat is 15 frames, a bar is 60. 720 frames = 30 s = 12 bars. The last frame is the first one."""
BEAT, BAR, END = 15, 60, 720
CUTS = (('a01_off', 0, 75), ('a02_brick', 75, 150), ('a03_fire', 150, 225), ('a04_flower', 225, 300), ('a05_fourth', 300, 390), ('a06_wall', 390, 465), ('a07_off', 465, 570), ('a08_dark', 570, 675), ('a09_same', 675, 720))
SET = dict(a08_dark='a07_off', a09_same='a01_off')
WORD = dict(a02_brick='brick', a03_fire='fire', a04_flower='flower', a05_fourth='fourth', a06_wall='wall to', a07_off='off the')
NAME = dict(a02_brick='3D mapping', a03_fire='Light & effects', a04_flower='Façades', a05_fourth='Stage mapping', a06_wall='Immersive rooms', a07_off='Projection mapping')
STILL = ((0, 28), (600, 673), (690, 719))
HITS = ((30, .5), (75, .5), (150, .4), (214, .9), (300, .45), (315, .7), (330, 1.3), (390, .5), (465, .35), (570, 1.0), (675, .35)); CALM = ((0, 18), (700, 720))
INK = dict(a01_off=1, a02_brick='auto', a03_fire=0, a04_flower=1, a05_fourth='auto', a06_wall=0, a07_off='auto', a08_dark=0, a09_same=1)
