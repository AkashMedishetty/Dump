"""144-216: whip pan. Dr. Fatima comes round like a cobra. Then I resign. Thunder; her card falls flat."""
from ten.committee.things import *
from ten.committee.c02_rao import file_, SMALL, AT, TURN
BOUNCES = (4, 2)
def build(F):
    FR = list(F); cam = begin(40); room(FR); stand_(FR); g = SMALL(file_()); g.matrix_basis = Matrix.Translation(AT) @ Matrix.Rotation(TURN, 4, 'Z'); h = (33, -18, 38); q = (24, -34, 5)
    K = lambda t, q, roll, fs, fo, e: (t, q[0], q[1], roll, q[2], fs, fo, e)
    pc = shots([K(141, por(1, -34, 96, 30, 175, 24), -4., 5., h, None), K(148, por(1, -34, 96, 30, 170, 24), -4., 5., h, None), K(155, por(1, -34, 82, 20, 92, 10, 1), 5., 5., h, crash), K(163, por(1, -34, 81, 20, 91, 10, 1), 4., 5., h, None), K(169, por(1, -30, 78, 19, 88, 10, 0), 2., 6.3, (28, -24, 14.), smooth), K(182, por(1, -28, 76, 20, 86, 11, 0), 1., 5.6, h, smooth), K(219, por(1, -22, 72, 21, 80, 12, 0), -1., 5.6, h, None)])
    Cam(cam, lambda f: whip(pc(f), 74*(1-out3(ramp(f, 142.5, 151)))-60*in3(ramp(f, 211, 217))*0), FR); return None, lambda f: dict(bloom=.11, vig=.17, contrast=1.10, sat=1.03)
