"""338-520: the last long garland lies down on the blue floor in front of the case and writes the mark; three white flowers are its dots. Then the lens goes back to the tools, the lid comes down over it, and the latch snaps: the first picture."""
from ten.dasara.things import *
from ten.dasara.t01_case import latch
from ten.bathukamma.things import mum
A = START['t04_mark']; BOUNCES = (4, 2); MW, MY = 66., -118.; BACK = 482
def spots():
    """Along the strokes, evenly, first and last flower exactly at the ends; and the three dots."""
    k = MW/(LW*S); out = []
    for j, s in enumerate(LOGO['strokes']):
        q = np.array(stroke_pts(s['id'], 0, .6))[:, :2]*k; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(2, int(round(d[-1]/2.55))+1)
        for a in np.linspace(0, d[-1], n): out.append((np.interp(a, d, q[:, 0]), MY+np.interp(a, d, q[:, 1]), j))
    return out, [(L(d['x'], d['y'])[0]*k, MY+L(d['x'], d['y'])[1]*k) for d in LOGO['dots']]
def shut(f): return 100*(1-in2(ramp(f, 499, 518.5)))
def build(F):
    FR = list(F); cam = begin(38); late = FR[-1] > BACK-4; morning((0, -95, 0), FR=FR, sway=lambda f: 1.2*math.sin(f*.06), dist=190., win=(4, 4), leaves=80, shift=(-10, 4)); case(FR, shut, lambda f: 1.); tools(FR); K = flowers_on(FR); ring_on_aerial(FR, K, lambda f: 10.4); g = np.random.default_rng(6); P, D = spots(); z = ZB+.95; r = 1.98
    for i, (x, y, j) in enumerate(P):
        t0 = 349+36.*i/len(P); o = put_(K[int(g.integers(4))+(4 if i % 2 else 0)], Matrix(), name='flower'); q0 = Quaternion((1, 0, 0), g.uniform(-1, 1)); q1 = Vector((g.normal(0, .22), g.normal(0, .22), 1.)).to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), g.uniform(0, 6.28)); sc = r*(.96+.10*g.random()); M = []
        for f in FR: t = f-t0; v = clamp(-t/9.); e = v**1.7; M.append(Matrix.Translation((x*(1-.25*e)+6*math.sin(v*4+i*.2)*v, y+64*e, z+34*math.sin(math.pi*min(1, e*.8+.0))*1.+18*e+(.8*math.sin(math.pi*min(t/5., 1)) if 0 < t < 5 else 0))) @ q0.slerp(q1, 1-v).to_matrix().to_4x4() @ Matrix.Scale(sc, 4))
        bake(o, FR, M, [f > t0-11 for f in FR])
    wm = [mum(40+i, petal_mat('d-white', '#F1EDC8', '#FFFDF6', None, .3, .55, .0), 1., 130) for i in range(3)]; bed = [mum(50+i, petal_mat('d-white', '#F1EDC8', '#FFFDF6'), 1., 130) for i in range(0)]
    for i, (x, y) in enumerate(D): t0 = 390+2.5*i; o = put_(wm[i], Matrix(), name='dot'); bake(o, FR, [Matrix.Translation((x, y+20*clamp((t0-f)/7.)**2, z-.2+60*clamp((t0-f)/7.)**2+(1.4*math.sin(math.pi*clamp((f-t0)/6.)) if f > t0 else 0))) @ Matrix.Rotation(.5*i+2.*clamp((t0-f)/7.), 4, 'Z') @ Matrix.Scale(2.6, 4) for f in FR], [f > t0-8 for f in FR])
    H0 = 176.; cy = MY-.085*H0; up_ = lambda H, y: ((0, y-6, ZB+H*38/36.), (0, y, ZB))
    a0, b0 = (10., -39., 23.), (12., -9., 7.4); (a1, b1), (a2, b2) = up_(H0, cy), up_(H0*.955, cy)
    pc = shots([(335, a0, b0, 0., 51, 8., (11, -10, 9), None), (358, a1, b1, 0., 38, 11., (0, MY, ZB+1), smooth), (BACK, a2, b2, 0., 38, 11., (0, MY, ZB+1), None)])
    ins = shots([(BACK, a2, b2, 0., 38, 11., (0, MY, ZB+1), None), (506, (1., -26., 27.), (0., 9., 0.), 3., 30, 9., (0, 8, 1), smooth), (521, (2., -13., 12.), (-.5, 15., 0.), 6., 30, 9., (0, 16, 1), smooth)])
    def fn(f):
        k = pc(f) if f < BACK else ins(f); u = smooth(ramp(f, 340, 358)); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); w = Vector((0, 0, 1)).lerp(Vector((0, 1, 0)), u); k['up'] = tuple((w-d*w.dot(d)).normalized()); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.07, vig=.13, contrast=1.08, sat=1.02)
