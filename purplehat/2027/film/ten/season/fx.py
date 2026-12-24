"""The frame plays along once: a ring runs out from the dot when it sits down on the tip."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 's04_top' and 65 <= t < 76: d = t-65; return wave(A, 540, 760, 50+115*d, 85+6*d, 26*np.exp(-d/7.), .12*np.exp(-d/5.))
    return A
