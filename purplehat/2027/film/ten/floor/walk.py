"""How a shoe moves when nobody is in it, but as if somebody were: heel, roll, toe; the sole bends over the ball, the laces come a frame late.
A track is a list of moves in time. pose(f) -> dict: p (x, y: where the ball of the foot stands), yaw (degrees, 0 = towards +x), z (height), pitch (degrees, + heel up, - toe up), flex (how much of the pitch the sole takes by bending, 0..1), roll, sq (how much it gives under the weight)."""
import math, numpy as np
from mathutils import Matrix, Vector
from remember.rig import clamp, ramp, smooth, out3, in2, mix, quint
SPEC = dict(trainer=dict(L=28.9, most=38., gap=6.6, crease=38.), oxford=dict(L=29.4, most=32., gap=6.4, crease=36.), sandal=dict(L=27.2, most=32., gap=6.6, crease=30.), pump=dict(L=26., most=24., gap=5.2, crease=26.), boot=dict(L=17.6, most=24., gap=5., crease=26.))
class Track:
    """One shoe. start: (x, y, yaw). step(...) adds one step; tap, heel, hop, turn are small things on the spot."""
    def __init__(s, x, y, yaw=0.): s.K = [(-1e6, np.array([x, y, yaw], float))]; s.S = []; s.E = []
    def step(s, on, x, y, yaw=None, air=9., rise=4., lift=7., off=52., strike=-20., land=3., ease=1.):
        """on: the frame at which the heel comes down; air: frames in the air; rise: frames in which the heel comes up before that; land: from heel to flat."""
        p0 = s.K[-1][1]; p1 = np.array([x, y, p0[2] if yaw is None else yaw], float); s.K.append((on, p1)); s.S.append((on-air, on, p0, p1, rise, lift, off, strike, land, ease)); return s
    def add(s, fn): s.E.append(fn); return s                                                     # fn(f) -> dict of additions
    def heel(s, a, b, deg=18., q=1.6):
        """The heel lifts and drops on the spot (a groove)."""
        return s.add(lambda f: dict(pitch=deg*math.sin(math.pi*clamp((f-a)/(b-a)))**q) if a < f < b else {})
    def toe(s, a, b, deg=16., q=1.3): return s.add(lambda f: dict(pitch=-deg*math.sin(math.pi*clamp((f-a)/(b-a)))**q) if a < f < b else {})
    def hop(s, a, b, h=8., deg=14.):
        """Off the ground at a, down at b, both feet the same: a real throw."""
        def fn(f):
            u = (f-a)/(b-a)
            if 0 < u < 1: return dict(z=4*h*u*(1-u), pitch=deg*(1-u)**.8*min(1, u*5)*(1-u*.4), flex=.35)
            if -4 < f-a <= 0: return dict(sq=1.2*smooth((f-a+4)/3.)*(1-ramp(f, a-1, a)), pitch=deg*.6*ramp(f, a-1.5, a))
            return dict(sq=1.5*math.exp(-(f-b)/1.7)) if 0 <= f-b < 10 else {}
        return s.add(fn)
    def turn(s, a, b, deg): return s.add(lambda f: dict(yaw=deg*smooth(ramp(f, a, b))))
    def pose(s, f):
        p = s.K[0][1]
        for t, q in s.K:
            if f >= t: p = q
        o = dict(p=np.array(p[:2]), yaw=float(p[2]), z=0., pitch=0., flex=1., roll=0., sq=0.)
        for (t0, t1, a, b, rise, lift, off, strike, land, ease) in s.S:
            if t0-rise < f <= t0: u = (f-t0+rise)/rise; o['pitch'] = off*in2(u)**.8
            elif t0 < f < t1:
                u = (f-t0)/(t1-t0); e = u+(smooth(u)-u)*ease; o['p'] = a[:2]+(b[:2]-a[:2])*e; o['yaw'] = float(mix(a[2], b[2], smooth(u))); o['z'] = lift*(math.sin(math.pi*u**.85))**1.2; o['pitch'] = float(np.interp(u, (0, .16, .45, .78, 1), (off, off*1.10, off*.42, strike*.7, strike))); o['flex'] = float(np.interp(u, (0, .3, 1), (1, .12, .0)))
            elif 0 <= f-t1 < land+7: u = f-t1; o['pitch'] = strike*(1-(u/land)**1.6) if u < land else 0.; o['sq'] = 1.*math.exp(-abs(u-land)/2.) if u > land*.4 else 0.
        for fn in s.E:
            for k, v in fn(f).items(): o[k] = o[k]+np.asarray(v) if k == 'p' else min(o[k], v) if k == 'flex' else o[k]+v
        return o
def split(kind, o):
    """Pitch -> how far the sole bends, and how far the whole shoe tips."""
    S = SPEC[kind]; t = o['pitch']; a = clamp(t, 0, S['most'])*o['flex'] if t > 0 else 0.; return a, t-a
def matrix(kind, o, xb):
    a, b = split(kind, o); L = SPEC[kind]['L']; px, pz = (L-1.2, .3) if b > 0 else (1.4, 0.); M = Matrix.Translation((px, 0, pz)) @ Matrix.Rotation(math.radians(b), 4, 'Y') @ Matrix.Translation((-px, 0, -pz)); return Matrix.Translation((o['p'][0], o['p'][1], o['z'])) @ Matrix.Rotation(math.radians(o['yaw']), 4, 'Z') @ Matrix.Translation((-xb, 0, 0)) @ M @ Matrix.Rotation(math.radians(o['roll']), 4, 'X')
def swing(kind, tr, F, xb, f0):
    """Where the bow is flung to, in the shoe's own directions, from the way it is thrown about. Worked out from f0 on, so every block of frames sees the same."""
    sub = 4; A = np.array((11.5, 0, 11.5)); T = np.arange(f0, max(F)+1.01, 1/sub); P, R = [], []
    for t in T: o = tr.pose(t); a, _ = split(kind, o); M = matrix(kind, o, xb); w = math.radians(a)*.9; q = np.array([xb-(xb-A[0])*math.cos(w), 0, A[2]*math.cos(w)+(xb-A[0])*math.sin(w)]); P.append(M @ Vector(q)); R.append(np.array(M.to_3x3()) @ np.array([[math.cos(w), 0, math.sin(w)], [0, 1, 0], [-math.sin(w), 0, math.cos(w)]]))
    P = np.array(P); acc = np.zeros_like(P); acc[1:-1] = (P[2:]-2*P[1:-1]+P[:-2])*sub*sub; v = np.zeros(3); d = np.zeros(3); out = []; dt = 1/sub; w2, c = (2*math.pi/8.5)**2, 2*.24*(2*math.pi/8.5)
    for i in range(len(T)):
        g = np.array([0, 0, -1.])*.9*w2                                                          # it also hangs: when the shoe tips, the bow keeps falling down
        a_ = R[i].T @ (-np.clip(acc[i], -6, 6)*.55+g)-np.array([0, 0, -1.])*.9*w2; v = v+dt*(a_-w2*d-c*v); d = d+dt*v; n = np.linalg.norm(d); d = d*min(1, 2.1/max(n, 1e-6)); out.append(d.copy())
    out = np.array(out); return lambda t: np.array([np.interp(t, T, out[:, j]) for j in range(3)])
