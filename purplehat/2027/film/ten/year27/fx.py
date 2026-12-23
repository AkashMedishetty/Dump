"""The frame plays along three times: a ring runs through the picture when the 7 locks, another when the powder bursts, a third from the fingertip on the disc."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'y00_enamel' and 36 <= t < 47: d = t-36; return wave(A, 760, 990, 60+120*d, 90+6*d, 26*np.exp(-d/7.), .14*np.exp(-d/5.))
    if s == 'y03_powder' and t < 9: return wave(A, 540, 960, 120+150*t, 110+8*t, 34*np.exp(-t/6.), .16*np.exp(-t/4.))
    if s == 'y13_planner' and 26 <= t < 37: d = t-26; return wave(A, 700, 716, 40+120*d, 80+6*d, 28*np.exp(-d/7.), .16*np.exp(-d/5.))
    return A
