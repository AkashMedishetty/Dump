"""364-434: the last chair goes in. The glass door closes: click. In the same frame the sky opens; rain hammers on the glass. Inside it is warm, set, and every candle burns."""
from ten.planb.things import *
A = START['p06_door']; BOUNCES = (4, 2); T_ = lambda f: f-A; CLICK = 28; TREE = True
def on(f): return ramp(T_(f), CLICK-.5, CLICK+3)
def last(f):
    """The chair that comes in: over the sill, round the corner of the table, to its place."""
    K = np.array([(8, 700.), (6, 790.), (10, 880.), (-60, 960.), (-96, 1030.), (-90, 1096.)]); n = (T_(f)+7)/HOP; i = int(np.clip(math.floor(n), 0, 4)); u = smooth(ramp(n-i, .12, .92)) if n < 5 else 1.; p = K[i]*(1-u)+K[i+1]*u; air = 7.5*4*(n-i)*(1-(n-i)) if 0 < n < 5 else 0.; ang = [180, 180, 180, 200, 250, 270]; a = ang[i]*(1-u)+ang[i+1]*u; return Matrix.Translation((p[0], p[1], max(ground(p[1]), 1.4)+air)) @ Matrix.Rotation(math.radians(a-180), 4, 'Z')
def build(F):
    FR = list(F); cam = begin(30); deep_rays(9, 9); dusk(.55); wet = lambda f: on(f); m = wet_stone(FR, lambda f: f, rain_=on); terrace(m); door = lambda f: 1-smooth(ramp(T_(f), CLICK-11, CLICK))+.018*math.exp(-max(0, T_(f)-CLICK)/2.)*(T_(f) > CLICK); house(FR, door, inside=1.25); lawn(y0=-460, y1=440, x0=-360, x1=360); garden_wall(); sides(); T = Table(tight=1., hats=False); T.flames(FR); bake(T.root, FR, [Matrix.Translation((0, YEND, ZT+ZF+.05)) for f in FR])
    for (sd, y) in SEATS: 
        c = chair_()
        if (sd, y) == (-1, -84): bake(c, FR, [last(f) for f in FR])
        else: c.matrix_basis = Matrix.Translation((sd*90, YEND+y, ZF)) @ Matrix.Rotation(math.radians(90*sd), 4, 'Z')
    late = max(T_(f) for f in FR) > CLICK-2; S = []
    if late:
        o, s1 = rain(FR, on, (-420, 420, 380, YG-16), 520., 6500, 3, 19., .13, 1.25); S.append((o, s1)); g = np.random.default_rng(4); P = np.c_[g.uniform(-280, 280, 300), g.uniform(560, YG-16, 300), np.full(300, 1.5)]; o, s2 = splashes(P, on, size=1.5); S.append((o, s2)); q = np.random.default_rng(5); r_ = q.uniform(0, 1, 420); xr = q.uniform(-HW, HW, 420); P2 = np.c_[xr, YG+r_*700, ZF+262+130*(1-np.abs(xr)/HW)+1]; o, s3 = splashes(P2, on, 9, size=1.8, name='roof'); S.append((o, s3))
        # water on the front panes: drops that sit, and some that run
        for i, (x0, x1, z0, z1, n) in enumerate(((-HW, -84, ZF+4, ZF+216, 420), (84, HW, ZF+4, ZF+216, 420), (-82, 82, ZF+4, ZF+214, 460), (-HW*.6, HW*.6, ZF+222, ZF+330, 300))): d = pane_drops(x0, x1, z0, z1, YG-7.6, n, 11+i, r=(.35, 1.2)); bake_vis(d, FR, [on(f) > (.35 if i % 2 else .7) for f in FR])
    area('sky', (0, 300, 700), (0, 800, 0), 700, 1.1e6, '#7FA8FF').visible_camera = False; area('table', (-60, YEND+30, ZF+250), (0, YEND, ZF+75), 70, 2.2e5, '#FFC98A').visible_glossy = False
    y = YEND; z = ZF+ZT; pc = path_cam([(-3, (92., y+128., z+42), (-34, y-250., z-22.), 2., 27, 8., (-20, y-250, z-20)), (0, (91., y+126., z+42), (-34, y-250., z-22.), 2., 27, 8., (-20, y-250, z-20)), (28, (70., y+104., z+36), (-16, y-270., z-4.), 0., 27, 8., (0, y-200, z)), (73, (40., y+86., z+30), (-6, y-290., z+14.), 0., 27, 8., (0, y-100, z))]); Cam(cam, lambda f: pc(T_(f)), FR)
    def each(f): [set_verts(o, s(f)) for o, s in S]
    return each, lambda f: dict(bloom=.16, vig=.16, contrast=1.06, ev=.35)
