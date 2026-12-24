"""The frame plays along: when the big door falls shut, the knock runs through the picture."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 's05_mark' and 0 <= t < 12: return wave(A, 980, 1500, 60+120*t, 130+7*t, 26*np.exp(-t/6.), .10*np.exp(-t/5.))
    return A
