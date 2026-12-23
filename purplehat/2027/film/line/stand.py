"""Where the words stand, and what breaks out of the frame (see depth.py). Frames are counted from the start of the scene."""
import numpy as np
between = lambda a, b, D: (lambda t: D if a <= t <= b else 0)
AT = dict(l02_out=between(7, 13, 40.), l03_head=between(6, 15, 17.5), l08_bass=between(5, 29, 120.), l10_up=lambda t: float(np.interp(t, (0, 3), (30, 54))) if t <= 24 else 0, l11_dead=between(8, 36, 90.), l12_finish=between(9, 34, 245.))          # shot: distance of the word from the lens; what is nearer passes in front of it. 0: nothing does
ONLY = dict(l02_out=('gate',))                                                             # shot: only these things (or what hangs on them) may do so
HIDE = dict(l12_finish=('shaft', 'lens'), l05_air=('clouds',))        # light, not things
POP = dict(l06_power=(('plug', 'cable'), 2, 29), l09_life=(('hand', 'sleeve'), 8, 23), l11_dead=(('chair', 'sheet', 'chai'), 60, 74))          # these reach over the coloured bars of fx.py: names, first and last frame
