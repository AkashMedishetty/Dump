"""518-560: the chair comes in, stops on the mat, and shakes itself, once, briefly."""
from ten.planb.things import *
from ten.season.things import link_out
A = START['p05_mat']; BOUNCES = (6, 2); YM = GY+92; LAND = 14
def coir(FR):
    """A blue door mat: bristles."""
    g = np.random.default_rng(3); n = 26000; W, D = 98., 60.; x, y = g.uniform(-W/2, W/2, n), g.uniform(-D/2, D/2, n); h = g.uniform(1.6, 2.4, n); a = g.uniform(0, 6.28, n); l = g.uniform(0, .5, n); w = .10; q = np.stack([np.cos(a)*w, np.sin(a)*w], 1); V = np.stack([np.c_[x-q[:, 0], y-q[:, 1], 0*x], np.c_[x+q[:, 0], y+q[:, 1], 0*x], np.c_[x+np.sin(a)*l, y+np.cos(a)*l, h]], 1); edge = (np.abs(x) > W/2-5) | (np.abs(y) > D/2-5); o = mesh_obj('mat', V.reshape(-1, 3), np.arange(n*3).reshape(-1, 3).tolist(), [principled('g-mat', '#1746CF', rough=.9, sheen=.4), principled('g-matw', '#F1F3F8', rough=.9, sheen=.4)], False); o.data.polygons.foreach_set('material_index', edge.astype(int)); o.location = (0, YM, FL+.3); rbox('matbase', W, D, .8, .2, principled('g-matb', '#0B2A8C', rough=.9), 2, (0, YM, FL+.5))
def shake_(t): e = smooth(ramp(t, 21, 23))*(1-smooth(ramp(t, 29, 34))); return e*math.cos(math.pi*t/2)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(32); deep_rays(6, 5); s = golden(); storm(s, FR, lambda f: 1.); garden(FR, back_=False, keep=lambda x, y: y > 200); glasshouse(FR, pane=clear('g-pane', '#F2F7FF', 1., mist=(FR, lambda f: .13, '#7FA8FF')), door=lambda f: (0., .62*(1-smooth(ramp(T_(f), 12, 24)))), plants=False); A_ = pot_tree(1); [put(me, Matrix.Translation((x, y, FL)) @ Matrix.Rotation(x, 4, 'Z'), 'pot') for me in A_ for x, y in ((-178, 1012), (178, 1012))]
    warm(FR, p=.40); coir(FR); wet(bpy.data.materials['g-step']); K = chair_set(); wet(bpy.data.materials['g-chairblue']); vs = bpy.data.materials['c-seat']; wet(vs, rough=.14); M = []
    for f in FR:
        t = T_(f); u = clamp(t/LAND); y = mix(YM-104, YM, u*u*(3-2*u)*.35+u*.65); z = 15*4*u*(1-u); q = shake_(t); p = 5*math.sin(2*math.pi*u)-(3*math.exp(-(t-LAND)/1.8)*math.cos((t-LAND)*1.5) if t > LAND else 0); M.append(Matrix.Translation((0, y, FL+2.2+z+.9*abs(q))) @ Matrix.Rotation(math.radians(20*0+11*q), 4, 'Z') @ Matrix.Rotation(math.radians(5.*q), 4, 'Y') @ Matrix.Rotation(math.radians(-p), 4, 'X'))
    r_ = chair_at(K, FR, M); g = np.random.default_rng(12); wm = principled('g-fly', '#DCE9FF', rough=.05, spec=.9, emit=.55, emit_hex='#B9D2FF'); me = link_out(ball('fly', 1., wm, seg=16)); c = Vector((0, YM, FL+2.2))
    for i in range(480):                                                                   # what flies off: a ring of drops at every turn
        t0 = 21.5+int(g.integers(0, 5))*2+g.uniform(-.5, .5); a = g.uniform(0, 6.28); h = g.choice([48., 88., 70.], p=(.6, .2, .2)); R0 = 19. if h < 60 else 16; v = g.uniform(2.6, 6.5); up_ = g.uniform(-.2, 2.6); r = g.uniform(.16, .50); o = put(me, None, 'fly'); o.visible_shadow = False; Q, vis = [], []
        for f in FR: d = max(T_(f)-t0, 0); w = a+.16*d*0; p_ = c+Vector((math.cos(a)*(R0+v*d), math.sin(a)*(R0*(1. if h < 60 else -.0)+v*d)-(24 if h > 60 else 0), h+up_*d-.21*d*d)); Q.append(Matrix.Translation(p_) @ Matrix.Rotation(math.atan2(up_-.42*d, v), 4, Vector((math.sin(a), -math.cos(a), 0))) @ Matrix.Diagonal((r*1.6, r, r, 1))); vis.append(T_(f) > t0 and p_.z > FL+.4)
        bake(o, FR, Q, vis)
    rain(FR, (-420, 420, 300, GY-16, 0, 600), 7000, w=.12, k=1.6); S1 = Splashes(lambda g, n: np.c_[g.uniform(-134, 134, n), g.uniform(GY-82, GY-14, n), np.full(n, 26.)], 200, 3, r=.32, up=7., out=2.8)
    g2 = principled('g-pud', '#BFD0F0', rough=.03, spec=.8, alpha=.35); area('sky', (0, 700, 330), (0, 1000, 60), 220, 160000., '#7FA9FF').visible_camera = False
    pc = path_cam([(-3, (70, 1262, FL+72), (-4, 1000, FL+72), 1., 30, .06, (0, YM, FL+55)), (14, (56, 1236, FL+66), (-2, 1010, FL+64), 0., 31, .06, (0, YM, FL+55)), (45, (44, 1222, FL+64), (0, 1016, FL+62), 0., 32, .06, (0, YM, FL+55))])
    Cam(cam, lambda f: pc(T_(f)), FR); return S1, lambda f: dict(bloom=.14, vig=.15, contrast=1.10, sat=1.0, ev=.25)
