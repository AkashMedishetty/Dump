"""The frame plays along twice: a small ring runs out from the glass that was hit, and a big one from the door when it clicks."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'p01_drop' and 14 <= t < 27: d = t-14; return wave(A, 645, 975, 20+58*d, 60+5*d, 13*np.exp(-d/6.), .10*np.exp(-d/5.))
    if s == 'p04_door' and 42 <= t < 53: d = t-42; return wave(A, 540, 1010, 60+120*d, 120+6*d, 24*np.exp(-d/5.), .10*np.exp(-d/4.))
    return A
