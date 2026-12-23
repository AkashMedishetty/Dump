"""534-576. Chair 214 again. A spoon lies on the seat. It folds itself, very slowly, and the spoon tells on it."""
from ten.clicker.k02_chair import *
from ten.clicker.edit import SHUT
A = START['k09_again']
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); corner(S, True, 2); t0 = 9; fold = lambda f: .97*smooth(ramp(T_(f), t0, t0+30))**1.15; B = base(0, 0, math.radians(-90+24)); chair(FR, B, fold, lambda f: 0.); sp = spoon(); M = []; fall = 22
    for f in FR:
        t = T_(f); body, back_, seat = pose(fold(min(f, A+fall))); m = B @ seat @ Matrix.Translation((2., 4., 45.65)) @ Matrix.Rotation(math.radians(-62), 4, 'Z') @ Matrix.Scale(1.5, 4)
        if t > fall: u = t-fall; m = Matrix.Translation((1.0*u, -2.4*u, max(-1.12*u*u*.72, .8-m.translation.z))) @ m @ Matrix.Rotation(.42*u, 4, 'Y')
        M.append(m)
    bake(sp, FR, M); shoulder(cam, FR, A, S, mid=.50, size=2.15, side=6., x=.50, y=.345, lens=70., snaps=((4, 1.18, .0, .0),), fstop=1.1, seed=2.9, sway=.9, up=.34); return None, lambda f: dict(bloom=.10, vig=.16, contrast=1.10, sat=1.03)
