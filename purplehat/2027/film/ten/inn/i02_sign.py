"""72-120: sign in. The nib of a blue pen writes a name on the line, wet blue ink, seen from very near. The last stroke does not stop: it runs off the card."""
from ten.kit import *
A = START['i02_sign']; BOUNCES = (4, 2)
# "Zoya" in one go, in cm: the way of the tip
NAME_ = [(0., 2.45), (.55, 2.62), (1.30, 2.50), (1.95, 2.60), (1.35, 1.65), (.55, .55), (.10, .02), (.75, .12), (1.55, -.06), (2.25, .22), (2.75, .80), (3.25, 1.18), (2.95, 1.30), (2.55, .92), (2.52, .36), (2.92, .0), (3.40, .22), (3.55, .78), (3.32, 1.20), (3.45, 1.05), (3.98, 1.06), (4.32, 1.18), (4.30, .62), (4.44, .16), (4.86, .06), (5.24, .52), (5.44, 1.18), (5.38, .30), (5.16, -.92), (4.66, -1.62), (4.14, -1.42), (4.44, -.78), (5.26, -.12), (5.66, .50), (6.06, 1.08), (6.62, 1.24), (6.30, 1.26), (5.95, .98), (5.84, .46), (6.08, .04), (6.48, .16), (6.80, .70), (6.96, 1.22), (6.88, .50), (7.10, .02), (7.70, .18), (8.60, .62), (9.9, .50), (12.5, .10), (16.5, .02), (24., .0), (40., .0)]
def nib(parent, gold, dark):
    """A gold nib: ogive outline bent round the feed, slit and breather hole. The tip is the origin, the pen goes up along +z, the back of the nib looks towards -y."""
    n, m = 46, 13; Lg = 2.55; V, F = [], []
    for i in range(n):
        u = i/(n-1); z = Lg*u; hw = .030+.44*math.sin(min(1., u/.62)*math.pi/2)**1.55 if u < .62 else .47-.06*smooth((u-.62)/.38); R = .30+.34*u
        for j in range(m): a = (j/(m-1)*2-1)*hw/R; V.append((R*math.sin(a), -R*math.cos(a)+R-.05-.30*u, z))
    F = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(n-1) for j in range(m-1)]; o = mesh_obj('nib', V, F, gold, True, parent); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .035; q.offset = 0; ball('tip', .052, chrome(), (0, -.02, .03), 24, parent)
    P = np.array([(0, -.30*(z/Lg)-.075, z) for z in np.linspace(.10, 1.30, 20)]); tube('slit', P, .011, dark, 8, 2, parent); h = turned_('hole', [(0, -.01), (.085, -.01), (.085, .02), (0, .02)], dark, 24, parent, (0, -.30*(1.34/Lg)-.066, 1.34), 'y'); h.rotation_euler = (math.pi/2-.12, 0, 0)
    f = rbox('feed', .34, .34, 2.1, .1, dark, loc=(0, .16, 1.55), parent=parent); f.rotation_euler = (.10, 0, 0)
def pen():
    root = empty('pen'); gold = brass('i-gold', '#E8B65A', .16); dark = principled('i-dark', '#07060F', rough=.35, coat=.5); lac = principled('i-lac', '#1C55EE', rough=.14, spec=.5, coat=1., coat_rough=.04); wh = principled('i-penw', '#F6F7FB', rough=.18, coat=1., coat_rough=.05); g = empty('grip', (0, .12, 0), root); nib(root, gold, dark)
    turned_('section', [(0, 2.25), (.40, 2.25), (.50, 2.4), (.52, 2.7), (.55, 3.6), (.62, 4.9), (.62, 5.0)], lac, 72, g); turned_('ring', [(.62, 5.0), (.67, 5.02), (.67, 5.32), (.62, 5.34)], gold, 72, g); turned_('barrel', [(.62, 5.34), (.70, 5.5), (.76, 7.5), (.78, 10.), (.74, 14.), (.60, 16.5), (.30, 17.2), (0, 17.3)], wh, 72, g); return root
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(60); s_ = daylight(az=150, el=26, power=5.6, hex_='#FFE6C4', angle=.5); gobo(s_, (4., 0, 0), 60, (2, 3), (11., 12.), .8, 20, 8, 9, (2, 1), 200)
    pp = paper('i-page', '#FBFAF6', '#F2EFE7', scale=1.6, rough=.85); mesh_obj('page', [(-60, -9.3, 0), (90, -9.3, 0), (90, 26, 0), (-60, 26, 0)], [(0, 1, 2, 3)], pp, False); mesh_obj('desk', [(-200, -200, -.3), (200, -200, -.3), (200, 200, -.3), (-200, 200, -.3)], [(0, 1, 2, 3)], paper('l-bluecard', '#1F5BEA', '#1A50D6', scale=.35), False)
    ik = principled('i-print', '#1B0850', rough=.6, spec=.2); mesh_obj('rule', [(-.6, -.30, .004), (90, -.30, .004), (90, -.265, .004), (-.6, -.265, .004)], [(0, 1, 2, 3)], ik, False)
    P = bez(*[(x, y, .012) for x, y in NAME_], n=14); P, u = along(P, .03); Lw = u[-1]; ink = principled('i-ink-wet', '#1546E0', rough=.05, spec=.6, coat=1., coat_rough=.02)
    c = lambda k: float(np.interp(k, np.arange(len(NAME_)), [u[np.argmin(np.hypot(P[:, 0]-x, P[:, 1]-y))] for x, y in NAME_]))
    head = lambda t: float(spline(t, [(-3, 0.), (1, .4), (7, c(7)), (10, c(9.5)), (16, c(17)), (18, c(20)), (24, c(27)), (29, c(33)), (34, c(41)), (38, c(44)), (43, c(46.5)), (48, c(48.6)), (52, Lw)]))
    T = np.gradient(P, u, axis=0); wd = lambda q: .058+.040*np.clip(-np.interp(q, u, T[:, 1]), 0, 1)+.010*np.sin(np.asarray(q)*2.1); Line('ink', P, wd, ink, FR, lambda f: head(T_(f)), flat=.42, seg=12, step=.03)
    pn = pen(); M = []
    for f in FR:
        t = T_(f); h = head(t); p = np.array([np.interp(h, u, P[:, i]) for i in range(3)]); lift = .5*max(0, 1-(t+3)/4.) if t < 1 else 0; M.append(Matrix.Translation((p[0], p[1], .03+lift)) @ Matrix.Rotation(math.radians(-38+3.*math.sin(t*.35)), 4, 'Z') @ Matrix.Rotation(math.radians(38+2.*math.sin(t*.5+1)), 4, 'Y') @ Matrix.Rotation(math.radians(-14), 4, 'X') @ Matrix.Rotation(math.radians(28), 4, 'Z'))
    bake(pn, FR, M); area('soft', (-16, -20, 18), (3, 0, 0), 14, 2600., '#DCE8FF'); area('strip', (6, 26, 14), (3, 0, 1), 4, 2600., '#FFFFFF', 30)
    pc = path_cam([(-3, (-2.4, -8.6, 7.4), (1.0, 1.1, .2), -14., 50, 11.), (6, (-2.6, -8.2, 5.4), (1.4, 1.0, .35), -9., 50, 11.), (18, (.2, -8.8, 4.0), (3.3, .5, .45), 3., 50, 10.), (30, (3.2, -8.4, 3.4), (5.4, .2, .5), 9., 48, 10.), (38, (4.6, -8.0, 3.2), (7.4, .3, .4), 5., 44, 10.), (44, (7.6, -7.0, 2.6), (12., .3, .4), -4., 38, 10.), (52, (22., -5.4, 1.8), (34., .2, .2), -16., 32, 10.)])
    def fn(f): t = T_(f); k = pc(t); h = head(t); k['focus'] = tuple(np.interp(h, u, P[:, i]) for i in range(3)); return k
    Cam(cam, fn, FR); return None, lambda f: dict(bloom=.08, vig=.15, contrast=1.08, sat=1.02)
