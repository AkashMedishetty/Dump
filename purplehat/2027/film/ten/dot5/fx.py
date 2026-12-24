"""Each click sends a ring through the picture from the point of contact; the one right after the lens has gone through the gap is the big one."""
from ten.fx import *
from ten.dot5.edit import CLICK
from ten.dot5.swing import project, impact
BIG = {7: 1., 0: .55}
def picture(A, s, t, P=None):
    for n, c in enumerate(CLICK):
        d = t-c
        if 0 <= d < 11:
            x, y, z = project(impact(n), t); k = BIG.get(n, .24)
            if z > 5 and -500 < x < 1580: A = wave(A, x, y, 95+(118+40*k)*d, 70+9*d, 46*k*np.exp(-d/6.), .16*k*np.exp(-d/4.))
    return A
