"""The frame plays along once: the first round table hits the floor, and a ring runs through the picture."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'c02_change' and 100 <= t < 110: d = t-100; return wave(A, 500, 900, 60+115*d, 120+7*d, 22*np.exp(-d/6.), .08*np.exp(-d/5.))
    return A
