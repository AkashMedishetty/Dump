"""0-78: morning sun, leaves. A road case snaps open: the tools of a crew, worn and clean. Today they rest."""
from ten.dasara.things import *
BOUNCES = (4, 2)
def opening(f): return 100*back(ramp(f, 15, 33), .8)-1.5*math.exp(-max(f-33, 0)/5.)*math.sin(max(f-33, 0)*.7)
def latch(f): return back(ramp(f, 2, 6), 1.6)*.5+back(ramp(f, 7, 11), 1.6)*.5
def build(F):
    FR = list(F); cam = begin(35); morning((0, -30, 0), FR=FR, sway=lambda f: 1.2*math.sin(f*.06)); case(FR, opening, latch); tools(FR); flowers_on(FR)
    pc = shots([(-1, (-26., -156., 17.), (0., -36., -1.), 3., 48, 11., (0, -37, 4), None), (12, (-19., -146., 21.), (0., -36., -1.), 1.5, 48, 11., (0, -37, 4), smooth), (36, (-3., -80., 112.), (0., -18., 0.), 0., 36, 11., (0, 0, 0), smooth), (80, (1., -68., 106.), (0., -18., 0.), 0., 36.5, 11., (0, 0, 0), None)])
    Cam(cam, pc, FR); return None, lambda f: dict(bloom=.07, vig=.14, contrast=1.09, sat=1.02)
