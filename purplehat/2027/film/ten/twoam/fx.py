"""The frame plays along: when the old backdrop hits its end, the knock runs through the whole picture; the ring of the phone at night does it very softly."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'h11_old' and 6 <= t < 19: d = t-6; return wave(A, 540, 1130, 60+118*d, 105+6*d, 34*np.exp(-d/8.), .14*np.exp(-d/5.))
    if s == 'p07_punch' and 5.4 <= t < 11: d = t-5.4; return wave(A, 520, 1010, 40+150*d, 80, 18*np.exp(-d/4.), .08*np.exp(-d/3.))
    if s == 'p04_print' and t > 28: A = np.clip(A*float(np.interp(t, (28, 30, 31, 32), (1, .96, .94, .93))), 0, 255)          # the sheet a little darker before the cut: one flash less in the rush
    return A
