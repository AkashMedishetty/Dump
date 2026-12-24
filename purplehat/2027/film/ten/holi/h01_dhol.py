"""0-44: powder on the skin of a dhol. Every beat the stick comes down and it leaps: blue, white, indigo, blue.
462-484: the last leap of the film is the first one: it covers the lens, thins out, and frame 0 is there."""
from ten.holi.things import *
from ten.miccheck import things as MC
BOUNCES = (3, 2); END_ = 484; RATE = .0085
BEATS = ((-27, BLU, 2.0), (-9, BLU, 1.55), (6, WHI, 1.45), (17, IND, 1.45), (28, BLU, 1.75))                      # stick meets skin, colour, how high
def tt(f): return f if f < 100 else f-END_
def stick(FR):
    """The bent cane of a dhol player: it whips down and springs back."""
    P = bez((0, 0, 0), (16, 0, 1.2), (34, 0, 5), (46, 0, 14), (52, 0, 26), n=14); e = empty('stick'); o = tube('cane', P, .85, principled('h-cane', '#D79A4E', rough=.35, coat=.4, coat_rough=.15), 24, 8, e); tube('grip', P[-20:], 1.35, principled('h-grip', '#1C55EE', rough=.6, sheen=.3), 24, 6, e); M = []
    for f in FR:
        t = tt(f); d = min((t-b for b, *_ in BEATS+((39, 0, 0),)), key=abs); a = 34*(1-math.exp(-abs(d)/2.2)) if d >= 0 else 34*(1-math.exp(-abs(d)/1.5)); M.append(Matrix.Translation((4, 3, 1.1)) @ Matrix.Rotation(math.radians(-24), 4, 'Z') @ Matrix.Translation((46, 0, 14)) @ Matrix.Rotation(math.radians(a), 4, 'Y') @ Matrix.Translation((-46, 0, -14)))
    bake(e, FR, M)
def build(F):
    FR = list(F); cam = begin(40); s_ = big_sun(az=212, el=30, power=5.8); wall(62, plaster()); gobo(s_, (0, 62, 40), 420, (3, 4), (70., 74.), 5., 40, 4, 50, (0, 0), 1200)
    class H_: root = empty('root')
    d = MC.dhol(H_); d.matrix_basis = Matrix.Translation((0, 0, -43.3)) @ Matrix.Rotation(-math.pi/2, 4, 'Y'); [setattr(o, 'matrix_basis', o.matrix_basis) for o in d.children]; stick(FR)
    coated([o for o in d.children if o.name.startswith('skin')], [FR[0]], BLU, (0, 0, -1), lambda f: .40, scale=.22)
    coated([o for o in d.children if o.name.startswith(('barrel', 'ropes'))], [FR[0]], BLU, (.7, .7, .1), lambda f: .30, scale=.25)
    c = sims.get('leap'); K = {i: Matrix.Rotation(i*2.1, 4, 'Z') @ Matrix.Diagonal((1.06, 1.06, 1.18*k, 1)) for i, (_, _, k) in enumerate(BEATS)}
    def what(f):
        out = []
        for i, (b, col, _) in enumerate(BEATS):
            u = tt(f)-b; g = tt(round(f))-b; out.append((c, u*RATE+.004 if 0 <= g < 30 else None, K[i], {0: col}, *thinner(1-smooth(ramp(g, 9, 24) if i else ramp(g, 14, 30)))))
        if tt(round(f)) < -5: out.append((sims.get('wall'), .11+.004*(tt(f)+24), Matrix.Translation((-8, 6, 34)) @ Matrix.Scale(.85, 4), {0: BLU}, *thinner(1-smooth(ramp(tt(round(f)), -23, -13)))))
        return out
    du = Dust(cam, s_, what, body=2.6, floor=.3)
    def fn(f):
        t = tt(f)
        return path_cam([(-24, (-8, -34, 30), (0, 0, 30), -10., 40, 64.), (-19, (-10, -44, 30), (0, 0, 29), -9., 40, 64.), (-8, (-20, -92, 24), (0, 0, 22), -5., 40, 64.), (0, (-20, -104, 20), (0, 0, 20), -3., 40, 64.), (18, (4, -102, 14), (0, 0, 20), 2., 40, 64.), (33, (16, -92, 22), (0, 0, 22), 4., 40, 64.), (44, (8, -46, 50), (0, 0, 34), 0., 40, 64.), (47, (6, -30, 56), (0, 6, 44), 0., 40, 64.)])(t)
    Cam(cam, fn, FR); return du, lambda f: dict(bloom=.06, vig=.12, contrast=1.08, sat=1.04, clean=1.)
