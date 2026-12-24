"""360-520: the lens turns back in the air. The avenues full of light are the PhE mark, its dots round squares lit in blue, the dark roofs of the city between them. From 498 everything sinks back towards one light, and the lens falls to it. 1 unit is 1 metre."""
from ten.diwali.d04_city import *
A = START['d05_mark']; BOUNCES = (3, 1); U = .80; OUT = 138; C0 = np.array([-61.7*.80, 20.])          # U: metres for one unit of the mark; C0: the last light, on the stem of the h
RUN = dict(P=(2, 20), **{'h-stem': (10, 20), 'h-arch': (15, 25), 'E-top': (18, 25), 'E-bowl': (18, 31)})
def avenues():
    """Every light of the avenues: place, when, how strong; and the middle lines, to keep the houses off."""
    g = np.random.default_rng(4); P, T, G_, L_ = [], [], [], []
    for n, (a, b) in RUN.items():
        u, q, t, nn = mark_path(n, 2.); L_.append(q*U); m = int(u[-1]/5.2)
        for r in range(8):
            off = (r-3.5)*MW/8*.98; ins = MW/2-math.sqrt(max(0, (MW/2)**2-off**2)) if False else 0
            for i in range(-4, m+5):
                d = i*5.2+(r % 2)*2.6; e = max(0., -d, d-u[-1])
                if e > 0 and math.hypot(off, e) > MW*.5: continue
                dc = clamp(d, 0, u[-1]); k = min(int(np.interp(dc, u, np.arange(len(u)))), len(u)-1); p = q[k]+nn[k]*(off+g.normal(0, .7))+t[k]*(d-dc+g.normal(0, .8)); P.append(p*U); T.append(a+(b-a)*dc/u[-1]+g.uniform(0, 1.6)); G_.append(g.uniform(.55, 1.35))
    B, TB = [], []
    for j, (n, c) in enumerate(DOT.items()):
        for k in range(150): rr = RD*math.sqrt((k+.5)/150)*.98; a = k*2.39996; B.append((np.array(c)+rr*np.array([math.cos(a), math.sin(a)]))*U); TB.append(22+j*4+rr*.12)
    return np.array(P), np.array(T), np.array(G_), np.array(B), np.array(TB), np.vstack(L_)
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); cam.data.clip_start = .5; sky(.46); g = np.random.default_rng(23); P, T, G_, B, TB, MID = avenues(); fall = lambda Q: OUT+15*(1-np.clip(np.hypot(Q[:, 0]-C0[0], Q[:, 1]-C0[1])/760., 0, 1))**.8+g.uniform(0, 1.2, len(Q))
    gnd = plane('ground', -5200, 5200, -3200, 9000, 0, principled('m-ground', '#081A56', rough=.4)); gl = Glow(gnd, (-800., 800.), (-1050., 600.), 3., base='#0A2688', rough=.10, near=.036, w=(9., 26., 80.)); nodes(gnd.data.materials[0]).inputs['Coat Weight'].default_value = .5
    from scipy.spatial import cKDTree as KD
    ax = KD(MID); ab = KD(np.array([np.array(c)*U for c in DOT.values()])); H = [[], [], []]; roof, TR = [], []; px, py = np.meshgrid(np.arange(-560, 560, 12.5), np.arange(-330, 330, 12.5)); px, py = px.ravel(), py.ravel(); q = np.c_[px, py]+g.normal(0, 2.8, (len(px), 2)); dm = ax.query(q)[0]; dd = ab.query(q)[0]; cor = np.cos(q[:, 0]/21/6*2*math.pi) > -.97
    for (x, y), d1, d2, c_ in zip(q, dm, dd, cor):
        if d1 < MW*U*.5+7 or d2 < RD*U+9 or g.random() > math.exp(-max(0, min(d1-MW*U*.5, d2-RD*U)-9)/17.): continue
        w, d, h = g.uniform(6, 11), g.uniform(6, 11), 4+4.5*g.gamma(1.6, .8); t = -60; H[int(g.integers(3))].append((x, y, w, d, h, 0, g.uniform(-.6, .6), t))
        for _ in range(int(g.integers(0, 3))): roof.append((x+g.uniform(-w, w)*.48, y+g.uniform(-d, d)*.48, h+.8)); TR.append(t)
        for _ in range(int(g.integers(0, 3))): roof.append((x+10.5+g.uniform(-1, 1), y+g.uniform(-10, 10), 2.5)); TR.append(t)
    fm = [facade('m-f%d' % i, h, FR, T_, 9000., cell=(2.6, 3.3), win=(.5, .5), lit=.55, k=4.2) for i, h in enumerate(('#1E3A8C', '#142C74', '#2B4AA2'))]
    for i in range(3): houses('m%d' % i, H[i], fm[i])
    Q = np.c_[P, np.full(len(P), 4.)]; points('avenue', Q, 1.3, GOLD*[1, 1.05, 1.1], T, FR, T_, gain=G_, k=8.5, off=fall(P), seg=6); points('squares', np.c_[B, np.full(len(B), 4.)], 1.7, ICE*[1.2, 1.15, 1], TB, FR, T_, k=10., off=fall(B), seg=6); roof = np.array(roof); points('roofs', roof, .95, WARM, TR, FR, T_, gain=g.gamma(1.4, .35, len(roof)), k=9., off=fall(roof), seg=5); points('last', [(*C0, 5.)], 1.6, GOLD*[1, 1.1, 1.3], [0], FR, T_, k=34., seg=12)
    s1 = np.c_[g.uniform(-2600, 2600, 1500), 2250+g.gamma(1.3, 260, 1500), g.uniform(4, 60, 1500)]; points('shore2', s1, 3.6, WARM, np.full(1500, -60.), FR, T_, gain=g.gamma(1.5, .5, 1500), k=9., off=np.full(1500, OUT+1.)+g.uniform(0, 5, 1500), seg=5); bt = np.c_[g.uniform(-900, 900, 60), g.uniform(-900, 1500, 60), np.full(60, 1.5)]; bt = bt[ax.query(bt[:, :2])[0] > 150]; points('boats', bt, 1.5, GOLD, np.full(len(bt), -60.), FR, T_, k=9., off=fall(bt), seg=6)
    off_ = fall(P); offb = fall(B); xy = np.vstack([P, B])
    pc = path_cam([(-3, (-640., -500., 150.), (-150., 60., 0.), -24., 26, 16., (-200, 0, 0)), (10, (-380., -640., 420.), (-90., 0., 0.), -13., 29, 16., (0, 0, 0)), (30, (-30., -760., 1210.), (0., -120., 0.), -2., 34, 16., (0, 0, 0)), (60, (0., -735., 1290.), (0., -118., 0.), 0., 35, 16., (0, 0, 0)), (OUT, (0., -700., 1215.), (0., -108., 0.), 0., 35, 16., (0, 0, 0)), (148, (C0[0]*.8, -330., 640.), (C0[0]*.8, C0[1]-30, 0.), 2., 36, 16., (*C0, 0)), (161, (C0[0]-8., C0[1]-46., 17.), (C0[0], C0[1], 5.), 5., 44, 16., (*C0, 5))]); fn = lambda f: pc(T_(f)); Cam(cam, fn, FR); sun('dusk', Vector((.4, .5, -.7)), .16, '#6E9BFF', 25.)
    eye_ = lambda f: fn(f)['loc']
    def each(f):
        t = T_(f); on = lambda T_0, O: np.clip((t-T_0)/3., 0, 1)*np.clip((O-t)/4., 0, 1); a, b = on(T, off_)*G_, on(TB, offb); gl.show(P[::3], a[::3]*3, np.array(eye_(f)), .06, t/24., L=460.); im = gl.im; n = im.size[0]*im.size[1]*4; z = np.empty(n, np.float32); im.pixels.foreach_get(z); z = z.reshape(im.size[1], im.size[0], 4); k = np.zeros(z.shape[:2], np.float32); np.add.at(k, (((B[:, 1]-gl.Y[0])/gl.res).astype(int), ((B[:, 0]-gl.X[0])/gl.res).astype(int)), b); z[..., :3] += (cv2.GaussianBlur(k, (0, 0), 3.)*8+cv2.GaussianBlur(k, (0, 0), 9.)*30)[..., None]*np.float32([.02, .16, 1.])*.10; im.pixels.foreach_set(z.ravel()); im.update()
    return each, lambda f: dict(bloom=.08, thr=1.0, vig=.20, contrast=1.12, sat=1.05, ev=-1.2*smooth(ramp(T_(f), 142, 158)))
