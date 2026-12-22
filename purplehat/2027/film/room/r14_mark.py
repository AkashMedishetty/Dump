"""666-720. The sun moves on, and what it writes now is the mark. Then a cloud: the light goes soft, and the film begins again."""
from room.hallight import *
A = START['r14_mark']
def build(F):
    m = np.maximum(mark_mask(640, .600), np.maximum(ink_mask(['PurpleHat Events'], 74, .708, .5), ink_mask(['We compose experiences.'], 56, .752, .5, face='ExpandedMedium')))
    w, each = empty_hall(F, [(m, -9, 99)], lambda t: (9*(1-out5(ramp(t, -1, 9)))-5*in2(ramp(t, 46, 56)), .5+5*(1-out3(ramp(t, -1, 9)))+7*in2(ramp(t, 45, 55)), 1-.65*in2(ramp(t, 45, 55))), A, glass=.95, outside='#8FBBFF')
    def cam(f): t = f-A; return dict(frame((0, 0, 0), 90., 21., 450.-12*ramp(t, 0, 54), .615, lens=26), fstop=2.8, focus=450.)
    w.camera(cam, F); return each, grade(w, haze=.12)
