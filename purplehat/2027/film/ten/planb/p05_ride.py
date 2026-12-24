"""252-364: the lens rides on the table between the glasses. First it looks back: chairs in line, hopping in step, the bulbs flying after them, and the cloud. Then forward: across the terrace, up two steps, into the glasshouse. Not a drop is spilled."""
from ten.planb.things import *
A = START['p05_ride']; BOUNCES = (4, 2); T_ = lambda f: f-A
def sun_(f): return .85-.45*smooth(ramp(T_(f), 10, 100))
def build(F):
    FR = list(F); cam = begin(28); deep_rays(9, 9); s = light(.85); bake_value(s.data, 'energy', FR, [8.6*sun_(f) for f in FR]); fwd = T_(max(FR)) > 40; lawn(y0=-460, y1=440, x0=-360, x1=360); garden_wall(); sides(); terrace(); T = Table(tight=1., hats=True); T.flames(FR); bake(T.root, FR, [table_m(f) for f in FR])
    cloud_plate(FR, lambda f: (-10, YW-300+ty(f)*.80, 110+T_(f)*.9, 1.2+.0012*T_(f)))
    for M0, a, b in T.cut: a.matrix_basis = M0 @ Matrix.Translation((14.6, 0, .05))
    for k in range(7): c = chair_(); fn = follow(k); bake(c, FR, [fn(f) for f in FR])
    dragon(FR)
    if fwd: house(FR, lambda f: 1.); backdrop()
    # poses in the space of the table
    K = [(-3, (17., 60., 52.), (-2., -300., -14.), 2., 25, 9., 220.), (0, (17., 58., 52.), (-2., -300., -14.), 2., 25, 9., 220.), (30, (14., 26., 50.), (2., -300., -8.), -1., 25, 9., 220.), (46, (13., 0., 46.), (190., -240., 4.), -3., 25, 9., 190.), (58, (14., -30., 42.), (300., 60., 8.), -5., 24, 9., 190.), (70, (15., -56., 38.), (60., 300., 14.), -2., 24, 9., 190.), (84, (15., -64., 34.), (0., 300., 26.), 0., 24, 9., 200.), (115, (13., -60., 30.), (-2., 300., 34.), 0., 25, 9., 190.)]; pc = path_cam(K)
    def fn(f): k = pc(T_(f)); M = Matrix.Translation((0, ty(f), ZT+tz(f))); fd = float(np.interp(T_(f), [q[0] for q in K], [q[6] for q in K])); k['loc'] = tuple(M @ Vector(k['loc'])); k['at'] = tuple(M @ Vector(k['at'])); k['focus'] = fd; return k
    pc = path_cam([q[:6] for q in K]); Cam(cam, fn, FR); return None, lambda f: dict(bloom=.13, vig=.14, contrast=1.07, ev=.25)
