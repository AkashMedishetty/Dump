"""The frame plays along once: the first round table hits the floor, and a ring runs through the picture."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'c02_change' and 75 <= t < 85: d = t-75; return wave(A, 700, 860, 60+115*d, 120+7*d, 22*np.exp(-d/6.), .08*np.exp(-d/5.))
    return A
