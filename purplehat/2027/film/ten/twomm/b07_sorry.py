"""288-372. All 300 apologise."""
from ten.twomm.things import *
A = START['b07_sorry']; DEEP = math.radians(74.)
def lean(t, r):
    u = t-(4+1.0*r); return DEEP*(smooth(ramp(u, 0, 13))+(.05*math.exp(-(u-13)/5.)*math.sin((u-13)*.75) if u > 13 else 0))
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(60); dojo(); chairs(FR, lean=lambda f, r: lean(T_(f), r))
    pc = path_cam([(-3, (-512., -150., 100.), (-60., 70., 40.), -3., 27., 8.), (18, (-500., -218., 92.), (-66., 84., 42.), -1.6, 29., 8.), (27, (-400., -500., 126.), (-28., 480., 38.), -.6, 38., 8.), (39, (-40., -1000., 242.), (0., 1200., 18.), 0., 58., 11.), (46, (0., -1012., 250.), (0., 1200., 19.), 0., 60., 11.), (90, (0., -1050., 256.), (0., 1200., 19.), 0., 60., 11.)])
    Cam(cam, lambda f: {**pc(T_(f)), 'focus': (0, 240., 60.)}, FR); return None, lambda f: dict(bloom=.08, vig=.14, contrast=1.10, sat=1.05)
