"""0-72: lunch, underlined twice. The marker still rolls. Lightning behind the blinds, then a whip round to the long table, where four microphones stand and wait.
890-912: the end of the film is the time before: the marker squeaks its second line and drops into the tray."""
from ten.committee.things import *
A = START['c01_board']; BOUNCES = (4, 2)
B_ = (WX, BY+3., 136.)
def build(F):
    FR = list(F); cam = begin(35); room(FR); stand_(FR, glass=FR[-1] < 200)
    pc = shots([(-23, (180., 22., 118.), (WX, 27., 116.), 9., 40, 11., (WX-2, 24, 116.), None), (-17, (180., 20., 118.), (WX, 25., 116.), 8., 40, 11., (WX-2, 24, 116.), None), (-8, (176., -40., 119.), (WX, -46., 118.), -5., 40, 11., (WX-2, -46., 118.), smooth), (1, (22., -8., 118.), (WX, -7., 128.), 0., 30, 9., B_, smooth), (4, (24., -8., 118.), (WX, -7., 128.), 0., 30.5, 9., B_, None), (10, (45., -7., 121.), (WX, -7.5, 126.), -1.5, 35., 9., B_, crash), (28, (48., -7.5, 121.), (WX, -7.5, 126.), -1., 35.5, 9., B_, None), (34, (49., -8., 121.), (WX, -7.5, 126.), -1., 35.5, 9., B_, None), (40, (50., -8., 121.), (WX, -7.5, 126.), -3., 34., 9., B_, None)])
    tb = shots([(38, (10., -176., 44.), (-2., 10., 22.), 3., 27, 7., (0, -30, 20.), None), (46, (7., -168., 38.), (-1., 10., 24.), 0., 28, 7., (0, -30, 20.), out3), (75, (2., -146., 30.), (0., 10., 25.), -1., 29, 7., (0, -30, 20.), None)])
    def fn(f):
        t = back_(f)
        if t < 38: return whip(pc(t), 62*in3(ramp(t, 32, 39)))
        return whip(tb(t), -46*(1-out3(ramp(t, 37, 46))))
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.10+.10*min(1, flash(back_(f)) if back_(f) >= 0 else 0), vig=.17, contrast=1.10, sat=1.03)
