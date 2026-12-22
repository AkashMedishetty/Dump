"""342-360. On the hit: white hall, full daylight. Where the hairs stood up, 335 name badges stand up: same line up the frame, same wave, now indigo on white."""
from remember.world import *
UP = lambda f: float(keys(f, [(340, -8), (344, 40, in2), (372, 665, lambda t: t)]))            # the wave that lifts; s11 carries on with it
def rise(b, f):
    d = np.clip((UP(f)-b.s-4*b.jit[:, 0])/70., 0, 1); t = d-1; return b.REST+(90-b.REST)*(1+2.9*t**3+1.9*t**2)
def build(F):
    w = World('white', ('badges',), ring=False, lit=(-396, 10), fill=1.5); b = w.badges; b.bake(F, lambda f: rise(b, f))
    K = [(342, (-389, -124, 74, -396, -6, 2, 30)), (350, (-388, -112, 82, -392, 22, 2, 29)), (360, (-380, -92, 104, -376, 56, 0, 27))]
    def cam(f): v = spline(f, K); h = settle(f, 342, 1.9, 2.4, 1.6)*(f >= 342); return dict(loc=v[:3]+np.array([0, 0, h]), at=v[3:6], lens=v[6], roll=float(keys(f, [(342, -15), (360, -3)], smooth)), fstop=.9, focus=float(np.linalg.norm(v[:3]-np.array([-396, -30, 8]))))
    w.camera(cam, F); return None, grade(w)
