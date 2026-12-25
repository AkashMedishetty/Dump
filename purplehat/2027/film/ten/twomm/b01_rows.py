"""0-60. 300 chairs. The lens flies along the first row, the rows open and close like a fan, and it stops dead in the middle, where everything is in line."""
from ten.twomm.things import *
A = START['b01_rows']
MID = dict(loc=(0., -980., 205.), at=(0., 1200., -9.), roll=0., lens=60., fstop=11.)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(60); dojo(); chairs(FR); E = MID
    pc = path_cam([(-4, (-560., -330., 126.), (330., 1500., 150.), -5., 34., 8.), (10, (-420., -400., 140.), (180., 1500., 120.), -3., 36., 8.), (28, (-86., -800., 190.), (20., 1300., 20.), -.6, 52., 10.), (38, (6., -985., 206.), E['at'], 0., 60.6, 11.), (42, E['loc'], E['at'], 0., 60., 11.), (64, (0., -968., 205.), E['at'], 0., 60., 11.)])
    Cam(cam, lambda f: {**pc(T_(f)), 'focus': (0, 260., 60.)}, FR); return None, lambda f: dict(bloom=.08, vig=.14, contrast=1.10, sat=1.05)
