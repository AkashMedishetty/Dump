"""The frame feels the drum: a ring runs through the picture when the first handful hits the kurta and when the avenue starts."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'h02_kurta' and 11 <= t < 21: d = t-11; return wave(A, 540, 800, 70+118*d, 95+6*d, 26*np.exp(-d/5.), .10*np.exp(-d/4.))
    if s == 'h01_dhol' and 28 <= t < 37: d = t-28; return wave(A, 560, 1380, 80+130*d, 100+6*d, 20*np.exp(-d/5.), .06*np.exp(-d/4.))
    return A
