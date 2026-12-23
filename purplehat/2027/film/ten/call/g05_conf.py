"""312-416: conference call. Microphones asleep on a dark table. One after another they lift their heads, their rings light up, they all look at us. From above they are a flower, and the light goes round it like a dial."""
from ten.call.things import *
A = START['g05_conf']; BOUNCES = (4, 2); RINGS_ = ((58., 20, 0.), (92., 30, .5)); N_ = 26; LG = 34.                                    # rows round the table: radius, how many, turned by half a step; joints of a neck; its length
def awake(t, k): return back(ramp(t, 3+k, 15+k), 1.5)
def neck(open_, sway=0.):
    """The neck in its own plane (outwards from the table's middle = +x): points and the direction of the head. open_ 0: bowed down over the table, 1: up and looking inwards."""
    a = np.linspace(0, 1, N_); th = math.pi/2+(1-open_)*(-2.15*a**1.6)+open_*(.62*a**2.0)+sway*a**1.5; ds = LG/(N_-1); x = np.r_[0, np.cumsum(np.cos((th[1:]+th[:-1])/2)*ds)]; z = np.r_[0, np.cumsum(np.sin((th[1:]+th[:-1])/2)*ds)]; return np.stack([x, np.zeros(N_), z], 1), th[-1]
def ringmat(name, FR, fn):
    m = glow(name, '#4F8BFF', FR, fn); return m
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(28); world('#1E45D8', '#0A1040', 1.1); tb = principled('g-tabled', '#0B1250', rough=.16, spec=.6); turned_('table', [(0, -3), (118, -3), (120, -2), (120, -.6), (119, 0), (0, 0)], tb, 200); fl = principled('g-floord', '#060A2C', rough=.35, spec=.5); mesh_obj('floor', [(-1500, -1500, -75), (1500, -1500, -75), (1500, 1500, -75), (-1500, 1500, -75)], [(0, 1, 2, 3)], fl, False)
    wh = coat('g-micw', '#F4F6FC', .30, .05, spec=.5); fo = pile_('g-foam'); fb = coat('g-micf', '#1C55EE', .28, .05, spec=.5); dk = principled('g-micd', '#0E0A5E', rough=.4); st = chrome('g-neck', '#E8EBF4', .16)
    # a wall of light a long way off, that the table can mirror
    for i in range(18): a = 2*math.pi*i/18; e = emission('g-wall%d' % (i % 2), ('#2D6BFF', '#8FB2FF')[i % 2], (2.4, 1.5)[i % 2]); c, s = math.cos(a), math.sin(a); w = mesh_obj('panel', [(-46, 0, -10), (46, 0, -10), (46, 0, 190), (-46, 0, 190)], [(0, 1, 2, 3)], e, False); w.location = (c*430, s*430, 0); w.rotation_euler = (0, 0, a+math.pi/2); w.visible_diffuse = False
    k = 0; H_ = []
    for R_, n, off in RINGS_:
        for i in range(n):
            a = 2*math.pi*(i+off)/n; g = empty('mic', (R_*math.cos(a), R_*math.sin(a), 0)); g.rotation_euler = (0, 0, a); d0 = ((math.degrees(a)+90) % 360)/360; rbox('foot', 11, 8.5, 2.6, 1.0, fb, 5, loc=(0, 0, 1.3), parent=g); kn = turned_('key', [(0, 2.6), (1.15, 2.6), (1.15, 2.85), (.95, 2.95), (0, 2.95)], dk, 28, g, (-2.6, 0, 0)); lg = (R_ > 70)
            wakes = lambda t, d0=d0, lg=lg: awake(t, 26*abs((d0*2) % 2-1)*0+20*min(d0, 1-d0)*2*.9+(6 if lg else 0)); sway = lambda t, a=a: .16*math.sin(t*.30-a*2)*smooth(ramp(t, 30, 44))
            P0 = [neck(wakes(T_(f)), sway(T_(f))) for f in FR]; tb_ = [tube_mesh_(p+np.array([1.2, 0, 2.6]), .34) for p, th in P0]; o = mesh_obj('neck', tb_[0][0], tb_[0][1], st, True, g)
            if len(FR) > 1: shape_anim(o, FR, [q[0] for q in tb_])
            hd = empty('head', (0, 0, 0), g); M = []
            for p, th in P0: M.append(Matrix.Translation(Vector(p[-1])+Vector((1.2, 0, 2.6))) @ Matrix.Rotation(-(th-math.pi/2), 4, 'Y'))
            bake(hd, FR, M); turned_('capsule', [(0, 0), (.5, 0), (.75, .5), (.95, 1.4), (.95, 2.0), (.6, 2.0)], wh, 28, hd); turned_('foam', [(.7, 2.55), (1.45, 2.7), (1.75, 3.6), (1.75, 5.6), (1.35, 6.8), (.6, 7.3), (0, 7.4)], fo, 32, hd)
            lit = lambda f, d0=d0, lg=lg: (0. if wakes(T_(f)) < .35 else 1.)*(3.+22.*max(0, math.cos(2*math.pi*(d0-(T_(f)-46)/44.*(1 if not lg else -1))))**14*smooth(ramp(T_(f), 40, 52))+9.*math.exp(-abs(T_(f)-39)/3.)); m = glow('g-ring%d' % k, '#4F8BFF', FR, lit); r = turned_('ring', [(.85, 2.0), (1.12, 2.0), (1.12, 2.5), (.85, 2.5)], m, 28, hd); r.visible_diffuse = False; k += 1; H_.append(hd); h_ = turned_('halo', [(2.3, 2.62), (3.3, 2.62), (3.3, 2.80), (2.3, 2.80)], m, 40, g, (1.2, 0, 0)); h_.visible_diffuse = False
    # in the middle: the telephone everybody talks to
    ph, wl = telephone(); ph.location = (0, 0, 0); hd2, cp = handset(blue(), principled('g-hole', '#0A0830', rough=.6)); hd2.matrix_world = Matrix.Translation(REST); bake(wl, FR, [Matrix.Rotation(-2*math.pi*(T_(f)-46)/44.*smooth(ramp(T_(f), 40, 52)), 4, 'Z') for f in FR])
    q_ = [area('top', (0, 0, 240), (0, 0, 0), 150, 5.2e5, '#CFE0FF'), area('key', (-160, -200, 170), (0, 0, 0), 70, 3.4e5, '#FFFFFF'), area('gold', (200, 120, 90), (0, 0, 10), 60, 2.6e5, '#FFB55E')]; q_[0].data.shape = 'DISK'
    for l_ in q_[1:]: l_.visible_glossy = False                                                                             # their squares would stand mirrored on the table
    pc = path_cam([(-3, (10., -98., 9.), (-6, -40, 14.), -10., 26, 4.5, (0, -58, 20.)), (14, (4., -104., 12.), (0, -40, 20.), -4., 26, 4.5, (0, -58, 26.)), (34, (-3., -128., 26.), (0, -30, 24.), 2., 27, 5., (0, -58, 28.)), (44, (-6., -132., 38.), (0, -26, 22.), 0., 27, 5.6, (0, -58, 26.)), (64, (-20., -112., 200.), (0, -14, 8.), -10., 28, 7., (0, 0, 8.)), (84, (-10., -46., 288.), (0, -30, 0.), -34., 28, 8., (0, 0, 8.)), (107, (0., -30., 232.), (0, -26, 0.), -62., 29, 8., (0, 0, 8.))])
    def fn(f): t = T_(f); k = pc(t); e = smooth(ramp(t, 48, 72)); d = (Vector(k['at'])-Vector(k['loc'])).normalized(); u = Vector((0, 0, 1)).lerp(Vector((0, 1, 0)), e); k['up'] = tuple((u-d*u.dot(d)).normalized()); return k
    Cam(cam, fn, FR); lift(cam, FR, lambda f: .05+.09*smooth(ramp(T_(f), 48, 74))); return None, lambda f: dict(bloom=.16, thr=1.1, vig=.16, contrast=1.08, sat=1.02)
def pile_(name): m, k = fresh(name, '#1C55EE', rough=.95, spec=.1); b, N, K, M, rng, noise, mix_, mapping, attr, bump, flakes = k; P = N('ShaderNodeTexCoord').outputs['Object']; K(bump(noise(P, 6., 3, .7), .7, .6), b.inputs['Normal']); return m
def tube_mesh_(P, r, m=10):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; B = np.array([0, 1., 0]); n = len(P); g = np.linspace(0, 2*np.pi, m, endpoint=False); U = np.cross(T, B); V = (P[:, None]+r*(np.cos(g)[None, :, None]*U[:, None]+np.sin(g)[None, :, None]*B[None, None])).reshape(-1, 3); return V, [(i*m+j, (i+1)*m+j, (i+1)*m+(j+1) % m, i*m+(j+1) % m) for i in range(n-1) for j in range(m)]
