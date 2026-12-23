"""The frame plays along once: when the letters snap into shape a soft ring runs through the picture."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'p05_snap' and 4 <= t < 18: d = t-4; return wave(A, 520, 660, 40+95*d, 110+4*d, 16*np.exp(-d/5.), .06*np.exp(-d/5.))
    return A
