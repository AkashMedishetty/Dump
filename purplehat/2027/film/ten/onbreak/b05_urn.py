"""264-324. The witness: the urn. It has seen everything, and poured all of it."""
from ten.onbreak.things import *
A = START['b05_urn']; S = 36.; SAY = (8, 13, 18, 24)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(70); corner(S, False, 9); r, L_ = urn(FR); M, LM = [], []
    for f in FR: t = T_(f); puff = sum(math.sin(math.pi*ramp(t, a, a+4)) for a in SAY); sh = .22*math.sin(t*2.7)*ramp(t, 4, 8)*(1-ramp(t, 32, 40)); M.append(Matrix.Translation((0, 0, .06*abs(sh))) @ Matrix.Rotation(math.radians(-16+.5*sh), 4, 'Z') @ Matrix.Rotation(math.radians(.5*sh), 4, 'Y')); LM.append(Matrix.Translation((0, 0, 26.9+1.5*puff)) @ Matrix.Rotation(math.radians(5.*puff*(-1)**int(t//6)), 4, 'Y'))
    bake(r, FR, M); bake(L_, FR, LM); steam(FR, (0, 0, 27.), 34., 4, 8, 1.7, lambda f: .15+1.*min(1, sum(math.exp(-max(0, T_(f)-a)/9.)*(T_(f) >= a) for a in SAY)), 15.)
    for i, (x, y, a) in enumerate(((21, -9, 40), (-20, -12, 160), (28, 3, 20))): o = cup(level=5.); o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(a), 4, 'Z')
    shoulder(cam, FR, A, S, mid=.44, size=2.35, side=5., x=.5, y=.36, lens=70., snaps=((30, 1.28, .0, .05),), fstop=2.8, seed=6.6, sway=1., up=.12); return None, lambda f: dict(bloom=.10, vig=.16, contrast=1.10, sat=1.03)
