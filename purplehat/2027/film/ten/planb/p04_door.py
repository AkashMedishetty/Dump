"""350-434: the last chair goes in. The door shuts: click, and with the click the sky opens. Outside rain, inside every candle burns."""
from ten.planb.things import *
A = START['p04_door']; BOUNCES = (6, 2); CL_ = 42
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(30); deep_rays(6, 5); s = golden(az=207.); k = lambda f: smooth(ramp(T_(f), CL_-2, CL_+3)); garden(FR, front=False, keep=lambda x, y: y > 420); glasshouse(FR, pane=clear('g-pane', '#F2F7FF', 1., mist=(FR, lambda f: .10*k(f), '#FFB050')), door=lambda f: 1-smooth(ramp(T_(f), 22, 38))*.93-.07*in2(ramp(T_(f), 38, CL_))); storm(s, FR, k); warm(FR, lambda f: .25+.75*k(f)); dinner(FR)
    K = chair_set(); chair_at(K, FR, [pace(0, 802, 78., clamp((T_(f)+8.68)/14, 0, 2.999)) for f in FR], None, None)
    for n in ('g-step', 'g-plinth', 'g-white'): bpy.data.materials.get(n) and wet(bpy.data.materials[n], FR, lambda f: .9*smooth(ramp(T_(f), CL_, CL_+10)))
    late = FR[-1] > A+CL_-3; each = None
    if late:
        rain(FR, (-420, 420, 470, GY-12, 0, 640), 7000, t0=A+CL_-6, w=.11); rain(FR, (-60, 60, 380, 500, 40, 260), 130, t0=A+CL_-6, w=.06, seed=5, name='near')
        S1 = Splashes(lambda g, n: np.c_[g.uniform(-165, 165, n), (lambda q: q)(g.uniform(GY-82, GY-46, n)), np.full(n, 16.2)], 150, 2, r=.34, up=6., out=2.8, t0=A+CL_); S2 = Splashes(lambda g, n: np.c_[g.uniform(-134, 134, n), g.uniform(GY-42, GY-14, n), np.full(n, 32.2)], 110, 3, r=.34, up=6., out=2.8, t0=A+CL_, name='s2'); S3 = Splashes(lambda g, n: np.c_[g.uniform(-300, 300, n), g.uniform(520, GY-90, n), np.full(n, 7.)], 330, 4, r=.26, up=5., out=2., t0=A+CL_, name='s3'); S4 = Splashes(lambda g, n: (lambda x: np.c_[x, g.uniform(GY-6, GY+6, n), FL+EAVE+(RIDGE-EAVE)*(1-np.abs(x)/GW)+6])(g.uniform(-GW, GW, n)), 170, 6, r=.42, up=9., out=4., t0=A+CL_, name='s4')
        def each(f): [q(f) for q in (S1, S2, S3, S4)]
    pc = path_cam([(-3, (-74, 566, 84), (2, 950, 118), 0., 28, .05, (0, 900, 90)), (28, (-46, 588, 96), (0, 950, 122), 0., 28, .05, (0, 960, 110)), (CL_, (-28, 600, 104), (0, 950, 120), 0., 28, .05, (0, 960, 120)), (86, (0, 634, 114), (0, 950, 113), 0., 29, .05, (0, 1000, 120))])
    Cam(cam, lambda f: pc(T_(f)), FR); return each, lambda f: dict(bloom=.10+.10*k(f), vig=.14, contrast=mix(1.15, 1.10, k(f)), sat=1.05, warm=.02*(1-k(f)), ev=mix(.0, .35, k(f)))
