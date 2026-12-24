"""The frame plays along: when the press shuts, the blow runs through the picture as a ring."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'b07_press' and 24 <= t < 34: d = t-24; return wave(A, 540, 900, 120+130*d, 110+6*d, 24*np.exp(-d/5.), .08*np.exp(-d/5.))
    return A
