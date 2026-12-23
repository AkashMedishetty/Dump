"""324-372. Whatever went out on the other side has to come up some time, too: now the lectern is stuck."""
from ten.pivot.things import *
A = START['s06_again']
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(38); sunlight(); B = empty('building'); stairs(B); pivot_wall(B); le = lectern(); M = []
    for f in FR: t = T_(f); u = ramp(t, 12, 18); a = mix(-7, 8, in2(u)); d = t-18; a -= 3*math.exp(-d/2.2)*abs(math.sin(d*1.1)) if d > 0 else 0; k = math.exp(-d/2.)*math.cos(d*2.1) if d > 0 else 0; M.append(Matrix.Translation((-6, CY-105., 70+.6*k)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(math.radians(56+k), 4, 'Y') @ Matrix.Rotation(math.radians(6), 4, 'X') @ Matrix.Scale(1.32, 4) @ Matrix.Translation((0, 0, -58)))
    bake(le, FR, M); dust(FR, (HW-1.5, CY-80., 110.), A+18, 40, 77); pc = path_cam([(-3, (-30., -660., 22.), (0., -150., 86.), -1., 40, 9.), (50, (-22., -600., 14.), (0., -150., 84.), 1., 41, 9.)]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.07, vig=.16, contrast=1.08, sat=1.04)
