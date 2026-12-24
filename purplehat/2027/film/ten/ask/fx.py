"""A ring runs through the picture twice: when our ball drops through the mouth of the glass, and when the two tubes touch."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'a02_vote' and 56 <= t < 66: d = t-56; return wave(A, 540, 900, 60+125*d, 100+6*d, 30*np.exp(-d/7.), .14*np.exp(-d/5.))
    if s == 'a04_both' and 39 <= t < 51: d = t-39; return wave(A, 540, 760, 50+105*d, 95+5*d, 26*np.exp(-d/8.), .16*np.exp(-d/5.))
    return A
