"""0-75: one light. The pot stands on wet old stone; its flame lies in a puddle too. The lens climbs: lime, turmeric, neem, the small pot, the flame.
462-480: out of a flame the lens falls back to the first picture."""
from ten.bonalu.things import *
A, B = START['b01_pot'], START['b05_pot']; BOUNCES = (4, 2)
def tt(f): return f if f < 240 else f-480
FL = WICK+Vector((0, 0, 3.2))
K = [(-18.5, tuple(FL+Vector((-1.5, -11., 2.2))), tuple(FL+Vector((0, 0, .6))), 16., 45, 9.), (-14, tuple(FL+Vector((-4., -24., -1.))), tuple(FL+Vector((0, 0, -1.5))), 10., 45, 8.), (-6, (-11., -112., 17.), (0, 0, 9.), 2., 45, 8.), (-1, (-13., -152., 14.5), (0, 0, 1.5), 0., 45, 8.), (3, (-13.2, -150., 14.5), (0, 0, 1.6), 0., 45, 8.), (22, (-19., -92., 13.), (0, 0, 13.), -2., 42, 7.), (42, (-18., -58., 27.), (0, 0, 24.5), 3., 42, 8.), (60, (-15.5, -49., 41.), (-.4, 0, 38.), 1., 44, 8.), (75, tuple(FL+Vector((-13., -46., -3.))), tuple(FL+Vector((0, 0, -1.2))), 0., 45, 7.), (78, tuple(FL+Vector((-13.4, -46.6, -2.6))), tuple(FL+Vector((0, 0, -1.2))), 0., 45, 7.)]
def lens(f): t = tt(f); k = path_cam(K)(t); k['focus'] = tuple(FL+Vector((0, 0, -2))) if t < -10 else (WICK.x, -13.*(1-smooth(ramp(t, 40, 62)))+WICK.y*smooth(ramp(t, 40, 62)), 24.); return k
def build(F):
    FR = list(F); cam = begin(45); evening(); lane(-420, 2600, 3, p0=118., F=FR); X, Y, Z = setts(-HALF-60, HALF+60, -300, 120, .62, 5, dips=((-8, -92, 46, 40, 2.6), (40, -30, 30, 22, 1.6), (-60, 40, 40, 26, 1.8))); X = X+0; mesh_obj('near', np.stack([X, Y, Z-2.0], -1).reshape(-1, 3), grid(*X.shape), wet_stone())
    r = bonam(); r.location = (0, 0, -.25); W = FL-Vector((0, 0, 3.45)); fl = Flames(FR, lambda f: lens(f)['loc']); fl.add('flame', 7.6, tuple(WICK-Vector((0, 0, .25))), lambda f: dict(h=1., sway=.045), px=640, k=1.15, lamp=9000., seed=0.)
    doorlight((-135, -70, 95), (0, 0, 22), 120000., 46); doorlight((120, 170, 90), (0, 0, 26), 80000., 40); global WHERE; WHERE = dict(wick=(r, tuple(WICK)))
    Cam(cam, lens, FR); return (lambda f: fl.each(tt(f)+480 if False else f)), lambda f: dict(bloom=.16, thr=1.1, halo=.03, vig=.16, contrast=1.06, ink=.03, sat=1.04)
