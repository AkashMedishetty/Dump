"""The frame plays along once: when the dot becomes a number, the knock runs through the picture."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'd04_seat' and 96 <= t < 108: d = t-96; return wave(A, 335, 690, 60+118*d, 95+6*d, 24*np.exp(-d/6.), .14*np.exp(-d/5.))
    return A
