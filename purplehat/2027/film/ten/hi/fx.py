"""The frame plays along: a send goes out as a ring through the picture, and so does the moment when all the paper has become the mark."""
from ten.fx import *
def picture(A, s, t, P=None):
    if s == 'h01_hi' and 40 <= t < 50: d = t-40; return wave(A, 780, 1170, 230+120*d, 95+6*d, 24*np.exp(-d/6.), .06*np.exp(-d/5.))
    if s == 'h07_mark' and 13 <= t < 25: d = t-13; return wave(A, 540, 720, 90+120*d, 110+6*d, 26*np.exp(-d/6.), .20*np.exp(-d/5.))
    if s == 'h04_way' and 47 < t < 55: return A*(1-.028*np.sin(np.pi*(t-47)/8))          # a breath of shade, too little to see: keeps the walking arrow under three changes of brightness a second
    return A
