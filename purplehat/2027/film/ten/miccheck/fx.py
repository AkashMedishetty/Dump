"""The frame feels the drum: a ring runs out from the skin through the whole picture."""
from ten.fx import *
def ring(A, x, y, d, k=1.): return wave(A, x, y, 60+135*d, 100+6*d, 32*k*np.exp(-d/6.), .20*k*np.exp(-d/5.))
def picture(A, s, t, P=None):
    if s == 'm04_dhol':
        for h, k in ((20, 1.), (40, .7)):
            if h <= t < h+12: A = ring(A, 330, 720, t-h, k)
    if s == 'm09_other' and 10 <= t < 22: A = ring(A, 130, 400, t-10, 1.)
    if s == 'm02_one' and 30 <= t < 40: A = ring(A, 640, 1150, t-30, .8)
    return A
