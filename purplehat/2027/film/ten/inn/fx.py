"""The frame plays along: two white jaws close on the picture and spring open at the click; at the tap a ring runs through everything."""
from ten.fx import *
def jaws(t): h = mix(1500, 372, in3(ramp(t, 5, 16.6))**.8); return mix(960, 800, smooth(ramp(t, 5, 16))), mix(h, 1500, back(ramp(t, 17.6, 21.5), 1.1)), -9*(1-ramp(t, 18, 21))
def picture(A, s, t, P=None):
    if s == 'i06_clip' and 4 < t < 22: return bars(A, jaws, t, WHITE, P)
    if s == 'i07_tap' and 14 <= t < 27: d = t-14; return wave(A, *RING(t), 60+122*d, 95+5*d, 30*np.exp(-d/8.), .22*np.exp(-d/6.))
    return A
def RING(t): return float(np.interp(t, (14, 16, 20, 24), (507, 503, 855, 1030))), float(np.interp(t, (14, 16, 20, 24), (930, 890, 1000, 1150)))
