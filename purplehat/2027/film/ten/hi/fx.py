"""The frame plays along: a send goes out as a ring through the picture, and so does the moment when all the paper has become the mark."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'h01_hi' and 52 <= t < 63: d = t-52; return wave(A, 730, 1130, 40+125*d, 95+6*d, 30*np.exp(-d/6.), .20*np.exp(-d/5.))
    if s == 'h07_mark' and 13 <= t < 25: d = t-13; return wave(A, 540, 720, 90+120*d, 110+6*d, 26*np.exp(-d/6.), .20*np.exp(-d/5.))
    return A
