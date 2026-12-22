"""0-50. The round blue seat fills the frame, swings down, clack on 6, the camera is kicked back to the poster. The line is painted on the floor.
On 42 the chair snaps shut, rocks over its front feet and falls on the lens: all blue by 48."""
from remember.world import *
FACE = math.radians(-60)
def state(f):
    """shut (1 folded, 0 open), lean over the front feet, hop."""
    q = 1-ramp(f, -1, 6)**1.6 if f < 6 else -.018*math.exp(-(f-6)/2.2)*math.sin((f-6)*1.9)
    if f >= 41: q = in2(ramp(f, 41, 44.5))
    lean = 0 if f < 42.5 else math.radians(92)*ramp(f, 42.5, 49.5)**2.1
    hop = 0 if f < 6 else 1.1*max(0, math.sin((f-6)*1.05))*math.exp(-(f-6)/2.4)
    return q, lean, hop
def under(B, q, d, dx=0., dz=0., **k):
    """A point d cm out from the middle of the seat's underside, and the direction it faces, for a chair folded by q."""
    m = B @ pose(q=q, **k)[2]; n = (m.to_3x3() @ Vector((0, 0, -1))).normalized(); return m @ Vector((dx, -1.0+dz, 43.4))+n*d, m @ Vector((dx, -1.0+dz, 43.4))
def build(F):
    w = World('blue', (), chair=True, ring=False, lit=(0, -60)); B = base(0, 0, FACE)
    for j, o in enumerate(w.chair.ob): bake(o, F, [B @ pose(q=q, lean=l, hop=h)[j] for q, l, h in map(state, F)])
    w.words(['Remember', 'this chair'], 16.4, -38.5, -91, 1.78); motes(420, (-150, 170, -300, 330, 4, 230), (.10, .30), 5, 2.2, (.34, -.16, .10), F)
    A, A_ = (np.array(v) for v in under(B, 1., 7.5)); P0, P1 = np.array([-3., -336., 106.]), np.array([2., -306., 100.]); T0_, T1_ = np.array([5., -20., 16.]), np.array([5., -21., 17.])
    qe, le, he = state(48.5); E, E_ = (np.array(v) for v in under(B, 1., 7., lean=le))
    def cam(f):
        # against the seat's blue underside, kicked back to the poster, a slow push while the words stand, then under the falling chair
        t = out5(ramp(f, .6, 12)); h = ramp(f, 6, 42); P, T = P0+(P1-P0)*h, T0_+(T1_-T0_)*h; loc = A+(P-A)*t; tgt = A_+(T-A_)*out3(ramp(f, .3, 8)); g = quint(ramp(f, 41.5, 48.5))**1.15; loc = loc+(E-loc)*g; tgt = tgt+(E_-tgt)*out3(ramp(f, 42, 48.5)); j = settle(f, 6, 2.1, 2.6, 1.6); d = np.array([drift(f, 1, .8), 0, drift(f, 2, .6)])*t*(1-g)
        return dict(loc=loc+d+np.array([0, 0, j]), at=tgt+d*.4, roll=-10*(1-t)+j*.5+14*g, lens=mix(mix(26, 40, t), 24, g), fstop=mix(mix(2., .34, t), 1.2, g), focus=tuple(np.array([0, -10, 40])*(1-g)+E_*g) if f > 5 else tuple(A_*(1-t)+np.array([0, -10, 40])*t))
    w.camera(cam, F); return None, grade(w)
