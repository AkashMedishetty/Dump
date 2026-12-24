"""210-252: the table lifts itself a finger's breadth and glides. The chairs fall in behind it."""
from ten.planb.things import *
A = START['p04_lift']; BOUNCES = (4, 2); T_ = lambda f: f-A; ORDER = [(1, 84), (-1, 84), (1, 0), (-1, 0), (1, -84), (-1, -84), (0, 176)]
def join(k, sd, y):
    """From its place at the table into the line, in four hops."""
    fo = follow(k); x0 = np.array([sd*88., y, 0.]); r0 = 90.*sd if sd else 180.; a0, n = GO-14+2*k*.5, 4
    def fn(f):
        n_ = (f-(GO-14))/HOP; u = min(1., max(0., n_/5)); i = math.floor(n_); e = smooth(ramp(n_-i, .12, .92)); w = min(1., max(0, (i+e)/5)); w = w*w*(3-2*w); M = fo(f); p1 = np.array(M.translation); y1 = p1[1]; side = np.array([sd*(88+34*math.sin(math.pi*min(1, w*1.1))), 0, 0]); p = x0*(1-w)+np.array([0, y1, 0])*w; p[0] += sd*46*math.sin(math.pi*w); z = 7.5*4*(n_-i)*(1-(n_-i)) if 0 < n_ else 0; r = r0*(1-w)*(1 if abs(r0) < 170 else 1); return Matrix.Translation((p[0], p[1], z)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
    return fn
def build(F):
    FR = list(F); cam = begin(32); deep_rays(8, 8); light(.85); lawn(y1=440, y0=-460); garden_wall(); sides(); cloud_plate(FR, lambda f: (20-T_(f)*.4, YW-340, 104+T_(f)*.3, 1.14+.001*T_(f))); T = Table(tight=1., hats=True); T.flames(FR); bake(T.root, FR, [table_m(f) for f in FR]); terrace()
    for M0, a, b in T.cut: a.matrix_basis = M0 @ Matrix.Translation((14.6, 0, .05))
    for k, (sd, y) in enumerate(ORDER): fn = join(k, sd, y); c = chair_(); bake(c, FR, [fn(f) for f in FR])
    dragon(FR); pc = path_cam([(-3, (178., 226., 30.), (-6, 0., 62.), 3., 27, 9., (30, 110, 60)), (0, (177., 227., 30.), (-6, 0., 62.), 3., 27, 9., (30, 110, 60)), (18, (172., 258., 36.), (-8, 0., 62.), 2., 27, 9., (30, 110, 60)), (45, (150., 420., 92.), (-6, 60., 70.), -1., 27, 9., (10, 230, 70))]); Cam(cam, lambda f: pc(T_(f)), FR); return None, lambda f: dict(bloom=.12, vig=.14, contrast=1.08, ev=.2)
