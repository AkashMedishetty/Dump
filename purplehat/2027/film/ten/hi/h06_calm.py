"""442-520: everything stands there, and nothing moves. The glass of chai is lifted out of the picture. A slurp. It is set down again."""
from ten.hi.things import *
A = START['h06_calm']; BOUNCES = (4, 2); UP, DOWN = 465, 506
def lift(f): z = 44*in2(ramp(f, UP, UP+13)) if f < UP+20 else 44*(1-out3(ramp(f, DOWN-13, DOWN)))**1.; return Matrix.Translation((-9.*ramp(z, 4, 44)**1.5, -6*ramp(z, 4, 44), z)) @ Matrix.Rotation(math.radians(10*ramp(z, 2, 20)), 4, 'Y')
def pose(t): return path_cam([(-3, (3., -35., 58.), (.4, 29.5, 3.), 0., 33, 11., (0, 24, 2)), (40, (2.4, -35., 57.), (.4, 29.5, 3.), 0., 33, 11., (0, 24, 2)), (81, (1.8, -34.5, 56.), (.4, 27.4, 3.), 0., 33, 11., (0, 24, 2))])(t)
def scene(FR, **k):
    room(az=222, el=44, at_=(0, 22, 0), leaves=30, pitch=(44., 44.), bar=2., shift=(6, 14), spread=40, power=5.6, dist=150); cloth(); phone_(FR, (('s3', -99),)); spectacles(); biscuits(); marigold(); area('sky', (20, -50, 90), (0, 20, 0), 60, 30000., '#EAF0FF')
    chai_(FR, lift=k.get('lift'), flag=k.get('flag', lambda f: Matrix()))
def build(F):
    FR = list(F); cam = begin(33); scene(FR, lift=lift); everything(FR); Cam(cam, lambda f: pose(f-A), FR); return None, lambda f: dict(bloom=.05, vig=.13, contrast=1.08, sat=1.03)
