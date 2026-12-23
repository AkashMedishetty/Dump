"""When the three balls come down on the one, a ring runs through the picture."""
from ten.fx import *
from ten.dot7.move import project, bar
def picture(A, s, t, P=None):
    k, d = bar(t)
    if 0 <= d < 10:
        x, y, z = project((0, 0, -4), t)
        if z > 5: A = wave(A, x, y, 60+140*d, 80+9*d, 26*np.exp(-d/5.), .10*np.exp(-d/3.5))
    return A
