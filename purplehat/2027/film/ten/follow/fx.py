"""The floor feels it: a ring runs through the picture where the dot lands, and where the cup stops on it."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'd01_lost' and 42 <= t < 54: d = t-42; return wave(A, 790, 1195, 40+74*d, 70+5*d, 20*np.exp(-d/5.), .14*np.exp(-d/4.))
    if s == 'd03_coffee' and 72 <= t < 86: d = t-72; return wave(A, 520, 980, 300+84*d, 80+5*d, 18*np.exp(-d/5.), .07*np.exp(-d/4.))
    return A
