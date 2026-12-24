"""0-60: a floor of dark glass, asleep. A white trainer comes in from the left, sets down its heel, and the plate under it wakes. It takes the foot back, and wakes the next one."""
from ten.floor.scene import *
BOUNCES = (4, 2)
def tracks():
    R = Track(-29, -4.5); R.step(12, 4, -4.5, air=25, rise=1, lift=10, strike=-24, land=4); R.step(30, -33, -5.5, 6, air=7, rise=2.5, lift=8, off=20, strike=26, land=2.4, ease=.5)
    R.toe(37, 44, 20, 1.); R.step(54, 6, -4.5, 0, air=8, rise=3, lift=7, off=46, strike=-22, land=3); R.add(lambda f: dict(yaw=5*math.sin(f*.5)*math.exp(-(f/9.)**2)))
    Lf = Track(-120, 6.); Lf.step(66, 48, 6., air=14, rise=2, lift=9, off=46, strike=-18); return R, Lf
def pose(f): return path_cam([(-3, (-5, -128, 27), (-4, 0, 4.), 0., 44, 13.), (13, (-5, -126, 26), (-5, 0, 4.), 0., 44, 13.), (30, (-20, -120, 25), (-20, 0, 4.), 0., 44, 13.), (44, (-19, -118, 24), (-19, 0, 4.), 0., 44, 13.), (60, (3, -118, 23), (3, 0, 4.2), 0., 44, 13.)])(f)
def build(F):
    FR = list(F); R, Lf = tracks(); col, lit = from_steps([R], [(-1, 0, 44, 48)], 26.); first = lambda i, j, f: tuple(np.maximum(col(i, j, f), np.array((.30, .72, 1.7))*(1-ramp(f, 0, 11))**1.3 if (i, j) == (0, 0) else 0))          # the last plate of the film still glows
    cam = set_up(FR, first, list(lit)+[(0, 0)], range(-9, 10), range(-8, 12)); Shoe('trainer', R, FR, -4, q=1.); Shoe('trainer', Lf, FR, -4, left=True, q=.7)
    lines_(pose(30), [('Every', 1300, 12), ('step', 1300, 16), ('is an', 1404, 30), ('input.', 1404, 34)], FR, px=96, move=lambda f: (pose(f)['loc'][0]-pose(30)['loc'][0], 0, 0))
    Cam(cam, lambda f: dict(pose(f), focus=(pose(f)['at'][0], -6, 5)), FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.10, sat=1.02)
