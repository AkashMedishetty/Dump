"""The frame plays along: when the cup tips, two blue jaws close on it and time stands still between them. The cord arrives, and they spring open."""
from ten.fx import *
def jaws(t): return 728, mix(mix(1500, 478, in3(ramp(t, 13, 24))**.8), 1600, back(ramp(t, 52, 57), 1.1)), mix(1.5, 6.5, smooth(ramp(t, 13, 26)))-9*ramp(t, 52, 56)
def picture(A, s, t, P=None):
    if s == 'g06_close' and 12 < t < 57: return bars(A, jaws, t, BLUE, P)
    if s == 'g05_conf' and 39 <= t < 52: d = t-39; return wave(A, 555, 1010, 40+118*d, 95+5*d, 24*np.exp(-d/8.), .20*np.exp(-d/6.))
    return A
