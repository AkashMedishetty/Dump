"""618-666. The same hall, the same sun, the same place. Everything is gone."""
from room.hallight import *
A = START['r13_back']
def build(F):
    w, each = empty_hall(F, [(ink_mask(['We give', 'it back.'], 172, .60, .0833, lead=1.04, al='l'), -9, 99)], lambda t: (0., .5, 1. if t >= 0 else .02), A)
    def cam(f): t = f-A; return dict(frame((0, 0, 0), 90., 21., 460.-10*ramp(t, 0, 48), .615, lens=26), fstop=2.8, focus=460.)
    w.camera(cam, F); return each, grade(w, haze=.12)
