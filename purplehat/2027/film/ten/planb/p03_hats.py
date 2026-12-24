"""154-210: without any hurry. The candles put on their glass hats, the cutlery slides together, the cloth pulls itself tight."""
from ten.planb.things import *
A = START['p03_hats']; BOUNCES = (4, 2); T_ = lambda f: f-A; ON = (8, 15, 22, 29); CUT = (30, 33, 36, 39, 42, 45); TIGHT = 44
def build(F):
    FR = list(F); cam = begin(40); deep_rays(10, 10); light(.9); lawn(y1=440); garden_wall(); sides(); cloud_plate(FR, lambda f: (30, YW-380, 100+8*math.sin(f*.05), 1.08))
    pull = lambda f: back(ramp(T_(f), TIGHT, TIGHT+6), 1.6); T = Table(FR=FR, cloth=pull, hats=True); T.flames(FR)
    for i, (h, (x, y)) in enumerate(zip(T.hat, CANDLES)):
        M = []
        for f in FR: u = ramp(T_(f), ON[i]-9, ON[i]); e = smooth(u); dy = -13.*(1-e); z = 21.*math.sin(math.pi*min(1, u*1.0))**.8*(u < 1)+.8+(.5*math.exp(-(T_(f)-ON[i])/2.)*abs(math.sin((T_(f)-ON[i])*1.6)) if u >= 1 else 0); M.append(Matrix.Translation((x+9*(1-e), y+dy, z if u > 0 else .2)) @ Matrix.Rotation(.20*math.sin(math.pi*u), 4, 'X'))
        bake(h, FR, M)
    for i, (M0, a, b) in enumerate(T.cut):
        for o, x0, x1 in ((a, -17.2, 14.6), (b, 17., 17.)):
            q = []
            for f in FR: e = smooth(ramp(T_(f), CUT[i]-6, CUT[i])); q.append(M0 @ Matrix.Translation((mix(x0, x1, e), -17.*math.sin(math.pi*e)*(x0 < 0), .05+.5*math.sin(math.pi*e)*(x0 < 0))))
            bake(o, FR, q)
    for sd, y in SEATS+[(0, 176)]: c = chair_(); c.matrix_basis = Matrix.Translation((sd*88, y, 0) if sd else (0, y, 0)) @ Matrix.Rotation(math.radians(90*sd if sd else 180), 4, 'Z')
    for a, b in (((-150, -250, 258), (170, 230, 258)), ((150, -250, 258), (-170, 230, 258))): bulbs([(a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u, 258-34*4*u*(1-u)) for u in np.linspace(0, 1, 50)], 11)
    z = ZT; pc = path_cam([(-3, (25., 172., z+40), (-2, 70., z+9.), 3., 40, 9., (-3, 104, z+14)), (0, (24., 168., z+39), (-2, 70., z+9.), 3., 40, 9., (-3, 104, z+14)), (22, (17., 124., z+35), (0, 10., z+8.), 1., 38, 9., (4, 40, z+12)), (40, (26., 70., z+40), (4, -30., z+2.), -2., 36, 9., (0, 0, z+4)), (58, (52., 150., z+44), (2, 0., z-12.), -3., 34, 9., (10, 70, z))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.12, vig=.14, contrast=1.08, ev=.15)
