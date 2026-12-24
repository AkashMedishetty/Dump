"""240-312. Third witness: the badge printer. It answers in the only way it can."""
from ten.clicker.things import *
A = START['k04_printer']; S = 25.; STEPS = ((14, .26), (20, .52), (26, .78), (32, 1.))
def out(t): v, last = 0., 0.; return next((mix(p, q, out3(ramp(t, a, a+4))) for (a, q), p in zip(STEPS[::-1], (.78, .52, .26, 0.)) if t >= a), 0.)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); corner(S, False, 8); blink = (7, 40, 60); eye = lambda f: 14.*(1-max([0]+[1.*(0 <= T_(f)-b < 3) for b in blink])); p = Printer(FR, eye, lambda f: out(T_(f))); M = []
    for f in FR: t = T_(f); k = max([0]+[math.exp(-(t-a)/2.4) for a, _ in STEPS if t >= a]); M.append(Matrix.Translation((.16*k*math.sin(t*2.6), 0, .10*k*abs(math.sin(t*2.1)))) @ Matrix.Rotation(math.radians(17+1.3*k*math.sin(t*2.3)), 4, 'Z'))
    bake(p.root, FR, M); shoulder(cam, FR, A, S, mid=.60, size=2.75, side=4., x=.5, y=.37, lens=70., snaps=((38, 1.34, .02, .04),), fstop=3., seed=5.9, sway=1., up=.10); return None, lambda f: dict(bloom=.11, vig=.16, contrast=1.10, sat=1.03)
