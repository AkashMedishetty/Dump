"""The jump goes through the picture itself: one ring, from where the boots land."""
from ten.fx import *
def picture(A, s, t, P=None):
    d = t-18
    return wave(A, 420, 1010, 70+118*d, 90+5*d, 20*np.exp(-d/6.), .10*np.exp(-d/5.)) if s == 'f02_jump' and 0 <= d < 12 else A
