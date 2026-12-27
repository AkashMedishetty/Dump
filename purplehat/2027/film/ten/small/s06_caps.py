"""528-564. Everybody's caps in the air: seen from the middle of them, against a hard blue sky."""
from ten.small.world import *
from ten.small.stuff import *
A = START['s06_caps']; T_ = lambda f: f-A; BOUNCES = (4, 2, 3, 2, 8)
def cap(tas='#0E58F2'):
    r = empty('cap'); bk = principled('felt', '#1A1E2A', rough=.62, sheen=.6, bump=(900, .3, .0006)); rbox('board', .245, .245, .006, .0028, bk, 4, (0, 0, .062), r); n = 48; a = np.arange(n)*2*math.pi/n; V = []
    for z, k in ((.060, .078), (.030, .086), (-.018, .092), (-.030, .092)): V += [(k*1.06*math.cos(x), k*.94*math.sin(x), z-(.012 if z < 0 and abs(math.sin(x)) > .8 else 0)) for x in a]
    i = np.arange(4*n).reshape(4, n); s = np_mesh('skull', V, np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4), bk, smooth=True); so = s.modifiers.new('s', 'SOLIDIFY'); so.thickness = .004; s.parent = r; t = principled('tas'+tas, tas, rough=.5, sheen=.6); ball('knob', .008, t, (0, 0, .070), 16, r); return r
def tassel(r, g, tas='#0E58F2'):
    t = principled('tas'+tas, tas, rough=.5, sheen=.6); d = g.normal(size=2); d /= np.linalg.norm(d); up = g.uniform(.03, .13); P = [np.array([0, 0, .070])+np.array([d[0]*x*.17, d[1]*x*.17, up*math.sin(x*2.2)*(1-.3*x)]) for x in np.linspace(0, 1, 9)]; tube('cord', [tuple(p) for p in P], .0021, t, 8, 2, r); e, f = P[-1], (P[-1]-P[-2])/np.linalg.norm(P[-1]-P[-2]); b = ball('bind', .0062, t, tuple(e), 14, r); n = 70; o = g.normal(0, 1, (n, 3)); l = g.uniform(.055, .085, n)[:, None]; A_ = e+o*.0022; B_ = e+f*l*.55+o*.0062; C_ = e+f*l+o*.0125+np.array([0, 0, -.012]); q = ribbons('fringe', A_, B_, C_, np.full(n, .0008), t); q.parent = r
def build(F):
    FR = list(F); g = np.random.default_rng(17); cam = begin(24); cam.data.clip_start = .02; HD = 'goegap'; lv = level(HD); d0, _, w0 = sun_in(HD, '4k', 0.); az = 150.; rot = w0[1]-az; hdri(HD, '4k', rot, .22/lv); sun('sun', -Vector((math.cos(math.radians(az))*math.cos(math.radians(24)), math.sin(math.radians(az))*math.cos(math.radians(24)), math.sin(math.radians(24)))), 7.0, '#FFF6EA', .5); fl = area('fill', (1.2, -3.6, .6), (0, 0, 3.8), 1.4, 190, '#EAF2FF'); fl.visible_glossy = False; P = []; N = []
    path = lambda t: Vector((1.5*math.cos(math.radians(200+2.9*t)), 1.5*math.sin(math.radians(200+2.9*t)), 1.0+.020*t))
    Q = [np.array(path(t)) for t in np.linspace(-3, 36, 40)]
    while len(P) < 74:
        q = np.array([g.uniform(-3.4, 3.4), g.uniform(-3.4, 3.4), g.uniform(2.3, 8.2)])
        if all(np.linalg.norm(q-p) > .46 for p in P) and min(np.linalg.norm(q-p) for p in Q) > .55: P.append(q)
    P[0] = np.array([.05, .1, 3.62])
    for i, p in enumerate(P):
        c = '#0E58F2' if i % 3 == 0 else '#E8B021' if i % 3 == 1 else '#E9ECEF'; r = cap(c); tassel(r, g, c); r.location = p; a = g.uniform(-2.4, 2.4, 3) if i else np.array([2.25, .35, .5]); v = g.uniform(-.021, .021, 3); r.scale = (1.55 if i == 0 else 1.25,)*3
        for f in FR: t = T_(f); r.rotation_euler = a+v*t; r.location = p+np.array([0, 0, .0022*t]); r.keyframe_insert('rotation_euler', frame=f); r.keyframe_insert('location', frame=f)
    n = 2600; X = np.stack([g.uniform(-4, 4, n), g.uniform(-4, 4, n), g.uniform(1.6, 8, n)], 1); dm = np.min(np.linalg.norm(X[:, None]-np.array(Q)[None], axis=2), 1); X = X[dm > .5]; n = len(X); M = [principled('co%d' % i, h, rough=.3, metal=(.9 if i > 1 else 0.)) for i, h in enumerate(('#0E58F2', '#F2F4F6', '#D9A21B', '#AEB6C2'))]; u = g.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, g.normal(size=(n, 3))); v /= np.linalg.norm(v, axis=1)[:, None]; w_ = np.cross(u, v); a, b = .011, .007; V = np.stack([X-u*a-v*b, X+u*a*0-v*b+w_*.0035, X+u*a-v*b, X+u*a+v*b, X+v*b+w_*.0035, X-u*a+v*b], 1).reshape(-1, 3); q = np.concatenate([[[0, 1, 4, 5], [1, 2, 3, 4]]]); np_mesh('confetti', V, (q[None]+np.arange(n)[:, None, None]*6).reshape(-1, 4), M, mi=np.repeat(g.integers(0, 4, n), 2))
    def fn(f): t = T_(f); return dict(loc=tuple(path(t)), at=(.02, .05, 3.95+.004*t), lens=23, fstop=8., focus=(.05, .1, 3.62), roll=-14+.9*t)
    Cam(cam, fn, FR); return None, lambda f: dict(HARD, ev=.05)
