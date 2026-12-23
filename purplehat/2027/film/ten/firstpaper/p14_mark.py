"""768-800: nine hundred seats flip up in waves: that is the applause. 896-1072: seen from high above the stage; the seats fold down again, except those that are the mark. Then those too, and the hall goes dark."""
from ten.firstpaper.hall import *
A = START['p14_mark']; WV = START['p12_wave']; BOUNCES = (3, 1); PX_, PY_, RK = 54., 74., 26.; NC, NR = 78, 74; R0_ = 16; NW = 48          # columns, rows; the mark begins at this row and is so many seats wide
FORM, FOLD = 964, 1052
def grid():
    c, r = np.meshgrid(np.arange(NC), np.arange(NR)); return c.ravel(), r.ravel(), np.stack([(c-(NC-1)/2).ravel()*PX_, -(r.ravel()*PY_), r.ravel()*RK], 1)
ROWS = None
def coverage(px):
    """How much of the mark covers each seat, 0..1. The lens stands over the stage and looks back, so right in the picture is -x and up is further back."""
    global ROWS
    from PIL import ImageDraw; J = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'type', 'mark.json'))); S = 6; im = Image.new('L', (439*S+S, 160*S+S), 0); d = ImageDraw.Draw(im)
    for V, F, kind in flat_mark(439., 0, 0):
        q = np.asarray(V, float)
        for f in F: d.polygon([((q[i][0]+219.5)*S, (80-q[i][1])*S) for i in f], fill=255)
    a = np.asarray(im, np.float32)/255; h = NW*PX_*160/439; n = h/px; ROWS = n; c, r, P = grid(); U = ((-(P[:, 0]))/(NW*PX_)+.5)*439; W_ = (n-(r-R0_)-.0)/n*160; out = np.zeros(len(c)); du, dw = 439/NW/2, 160/n/2
    for i in np.nonzero((U > -du) & (U < 439+du) & (W_ > -dw) & (W_ < 160+3*dw))[0]: x0, x1, y0, y1 = [int(max(0, v*S)) for v in (U[i]-du*.8, U[i]+du*.8, W_[i]-dw*2+dw*.2, W_[i]-dw*.2)]; w = a[y0:y1+1, x0:x1+1]; out[i] = w.mean() if w.size else 0
    return out
def state(f, P, cov, jit):
    """0 down .. 1 up for every seat."""
    if f < 860: d = np.hypot(P[:, 0]-30, (P[:, 1]+2*PY_)*1.15); t0 = WV-3+(d/3300.)**.82*27+jit*4.5; t = f-t0; u = t/4.2; return np.where(t <= 0, 0, np.where(u < 1, u*u, 1-.085*np.abs(np.sin((t-4.2)*1.05))*np.exp(-np.maximum(t-4.2, 0)/3.2)))
    keep = cov > .34; d = np.hypot(P[:, 0], P[:, 1]+P[:, 1].mean()*-1); t1 = FORM+(d/3600.)*15+jit*7; a = 1-np.clip((f-t1)/6., 0, 1)**2; a2 = 1-np.clip((f-(FOLD+jit*9))/6., 0, 1)**2; return np.where(keep, a2, np.minimum(a, a2))
def lens(f):
    if f < 860: return path_cam([(WV-3, (150, 560, 250), (10, -420, 130), 5., 24, 11.), (WV, (140, 580, 270), (10, -420, 130), 4., 24, 11.), (WV+35, (20, 760, 760), (0, -900, 250), -2., 24, 11.)])(f)
    return path_cam([(A-3, (-160, 700, 900), (0, -1000, 300), 4., 25, 11.), (A, (-155, 710, 920), (0, -1000, 300), 4., 25, 11.), (A+56, (-60, 860, 1700), (0, -1300, 470), 1.5, 25, 11.), (A+96, (0, 1060, 3000), (0, -1560, 590), 0., 24.3, 11.), (A+176, (0, 1060, 3080), (0, -1560, 590), 0., 24.3, 11.)])(f)
WHERE = {}
def build(F):
    FR = list(F); cam = begin(25); mid = FR[len(FR)//2]; on = lambda f: 1. if f < 860 else 1-smooth(ramp(f, FOLD+2, FOLD+16)); wd = world('#1C46C0', '#081048', .30); bake_value(wd.node_tree, wd.node_tree.nodes['Background'].inputs[1].path_from_id('default_value'), FR, [.30*on(f) for f in FR]); c, r, P = grid(); jit = np.random.default_rng(5).random(len(c)); cov = coverage(PY_*math.sin(math.radians(41))+RK*math.cos(math.radians(41))); cl, wh, leg = principled('f-plushb', '#1B4FE4', rough=.8, sheen=.4, sheen_tint='#7FA6FF'), principled('f-shellb', '#FFFFFF', rough=.5, spec=.3, emit=.12), principled('f-leg', '#0E1A5A', rough=.45)
    def box(w, d, h, e=.8): x, y, z = w/2, d/2, h/2; V = [(sx*(x-e), sy*(y-e), sz*z) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[(sx*x, sy*y, sz*(z-e)) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F_ = [(3, 2, 1, 0), (4, 5, 6, 7)]+[(8+i, 8+(i+1) % 4, 12+(i+1) % 4, 12+i) for i in range(4)]+[(i, (i+1) % 4, 8+(i+1) % 4, 8+i) for i in range(4)]+[(12+i, 12+(i+1) % 4, 4+(i+1) % 4, 4+i) for i in range(4)]; return np.array(V, float), F_
    def many(name, V, F_, mat, X): n, m = len(X), len(V); Q = (np.arange(n)[:, None, None]*m); fl = [np.array([q for q in F_])]; I = (fl[0][None]+Q).reshape(-1, 4); o = mesh_obj(name, (V[None]+X[:, None]).reshape(-1, 3), [tuple(map(int, q)) for q in I], mat, False); return o
    V, Fb = box(46, 8, 58, 2.); a = math.radians(12); V = np.c_[V[:, 0], V[:, 1]*math.cos(a)-V[:, 2]*math.sin(a), V[:, 1]*math.sin(a)+V[:, 2]*math.cos(a)]+[0, -11, 70]; many('backs', V, Fb, cl, P); V, Fb = box(4.4, 36, 60, 1.2); Pa = np.concatenate([P-[27, 0, 0], P[c == NC-1]+[27, 0, 0]]); many('arms', V+[0, 4, 33], Fb, leg, Pa)
    st = [(NC/2+1)*PX_, NR]; S = []; Fs = []
    for i in range(NR): y0, z = -i*PY_+42, i*RK; b = len(S); S += [(-st[0], y0, z), (st[0], y0, z), (st[0], y0-PY_, z), (-st[0], y0-PY_, z), (-st[0], y0-PY_, z+RK), (st[0], y0-PY_, z+RK)]; Fs += [(b, b+1, b+2, b+3), (b+3, b+2, b+5, b+4)]
    mesh_obj('steps', S, Fs, principled('f-step', '#0D1F7A', rough=.6), False); mesh_obj('front', [(-4000, 42, 0), (4000, 42, 0), (4000, 1600, 0), (-4000, 1600, 0)], [(0, 1, 2, 3)], principled('f-floor', '#0A1448', rough=.28, spec=.5), False); yb = -NR*PY_; mesh_obj('wallb', [(-4000, yb, 0), (4000, yb, 0), (4000, yb, 4000), (-4000, yb, 4000)], [(0, 1, 2, 3)], principled('f-wallb', '#0C1A6A', rough=.8), False)
    Vc, Fc = box(46, 42, 9, 2.4); Vs, Fc2 = box(47.5, 43.5, 3.2, 1.); Vc = Vc+[0, 22.5, 1.6]; Vs = Vs+[0, 22.5, -4.4]; H_ = P+HINGE
    def pan(V, f): an = np.radians(80*state(f, P, cov, jit)-3); co, si = np.cos(an)[:, None], np.sin(an)[:, None]; return (np.stack([np.broadcast_to(V[:, 0], (len(P), len(V))), V[:, 1]*co-V[:, 2]*si, V[:, 1]*si+V[:, 2]*co], -1)+H_[:, None]).reshape(-1, 3)
    for n_, V, mat in (('cush', Vc, cl), ('shell', Vs, wh)): o = many(n_, V, Fc, mat, P*0); L = [pan(V, f) for f in FR]; o.data.vertices.foreach_set('co', L[0].astype(np.float32).ravel()); o.data.update(); (len(FR) > 1 and max(np.abs(q-L[0]).max() for q in L) > 1e-3) and shape_anim(o, FR, L)
    kl = area('stage', (0, 900, 1500), (0, -1500, 500), 700, 1., '#EAF1FF', 300); bake_value(kl.data, 'energy', FR, [1.25e8*on(f) for f in FR]); w = area('warm', (-1900, 500, 1700), (0, -1000, 300), 300, 1., '#FFD9A8', 300); bake_value(w.data, 'energy', FR, [5.e7*on(f) for f in FR]); em = emission('f-edge', '#2F6BFF', 7.); en = next(q for q in em.node_tree.nodes if q.type == 'EMISSION'); bake_value(em.node_tree, en.inputs[1].path_from_id('default_value'), FR, [7*on(f) for f in FR]); mesh_obj('edge', [(-4000, 330, .5), (4000, 330, .5), (4000, 336, .5), (-4000, 336, .5)], [(0, 1, 2, 3)], em, False)
    global WHERE; e0 = empty('w'); xw = NW*PX_/2; zc = lambda q: HINGE+np.array([0, 2., 20.]); rr = R0_+ROWS; WHERE = {k: (e0, tuple(np.array([x, -q*PY_, q*RK])+[0, 0, 60])) for k, x, q in (('left', xw, R0_), ('right', -xw, R0_), ('topleft', xw, rr), ('topright', -xw, rr))}
    Cam(cam, lens, FR); return None, lambda f: dict(bloom=.10, vig=.18, contrast=1.08, ev=-10*(1-on(f))**3)
