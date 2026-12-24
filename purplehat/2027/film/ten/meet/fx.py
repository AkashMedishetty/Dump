"""When the two clink together like glasses, a ring runs through the picture."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'm04_clink' and 65 <= t < 77: d = t-65; return wave(A, 540, 1150, 40+112*d, 80+6*d, 24*np.exp(-d/6.), .10*np.exp(-d/5.))
    return A
