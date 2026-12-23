"""80-144: the drop runs. A wet stroke of ink, thick and thin, with a bead at its front; the lens rides behind it, goes up and reads a question mark. It is the P of the mark, seen from behind the paper."""
from ten.mark.things import *
A = START['m02_question']; BOUNCES = (4, 2); K = 6.6/LH; AT = (0., 0.); S0, S1 = 5, 38                              # the bead runs from S0 to S1
R0 = LR*K
def build(F):
    FR = list(F); T_ = lambda f: f-A; cam = begin(35); s_ = daylight(az=152, el=25, power=8.0, hex_='#FFEBD2', sky_hex='#6F9CFF', sky=.50, angle=.45); gobo(s_, (-2.0, .6, 0), 60, (2, 3), (11., 6.), .7, 26, 8, 8, (1.4, .8), 260)
    o = (76., 75.); P = part('P', K, AT, True, o); dot = spot('P', K, AT, True, o); P, u = along(P, .02); L_ = u[-1]                          # from the foot of the stem, up, round and in
    wd = lambda q: R0*np.interp(np.asarray(q)/L_, (0, .06, .24, .42, .60, .80, .93, 1.), (.62, .86, 1.12, .80, 1.34, 1.16, .74, .50))           # thick and thin, as a brush gives it
    box = (-4.6, 4.6, -5.0, 5.4); n = 1150; X, Y = mesh_xy(box, n); d, a = near(np.c_[P, np.zeros(len(P))][:, :2], X, Y); g = np.random.default_rng(4); br = gaussian_filter(g.normal(0, 1, X.shape), 5); br = br/br.std()*.010; d = d-wd(a)+br; dd = np.hypot(X-dot[0], Y-dot[1])-.60+br; m = dd < d; img = np.stack([np.where(m, dd, d), np.where(m, 0., a+1.0), 0*d], -1)
    head = lambda f: float(L_*spline(T_(f), [(S0, 0.), (S0+6, .13), (S0+16, .46), (S0+26, .80), (S1, 1.)])) if T_(f) >= S0 else -9.
    ink = dict(img=img, box=box, head=lambda f: head(f)+.45+max(0, T_(f)-S1)*.35 if T_(f) >= S0 else .9, soak=.17, slow=16., dry=9.)
    w = np.random.default_rng(6).normal(0, 1, (400, 400)); XX, YY = mesh_xy((-13, 13, -16, 10), 400); w = gaussian_filter(w, 26); pp = cotton('m-cotton', '#FFFFFF', '#F0EEEA', ink=ink, F=FR); field('sheet', XX, YY, w/w.std()*.02, pp); lint(420, (-4.6, 4.6, -5, 6), principled('m-hair', '#FFFFFF', rough=.9), r=.0028, z=.0, seed=2)
    room_(17.); blue_far()
    im = ink_blue('m-ink', '#1546E6', .05, 1.); prof = lambda q, h: wd(q)*(.34+.66*np.exp(-np.maximum(h-q, 0)/1.1))
    # the wet body: high at the front, sinking away behind
    PS = np.stack([gaussian_filter(P[:, i], 9, mode='nearest') for i in (0, 1)], 1); TS = np.stack([np.gradient(PS[:, i], u) for i in (0, 1)], 1)
    n_, sg = 150, 28; aa = np.linspace(0, math.pi, sg)
    def body(f):
        h = max(head(f), .02); run = 1-ramp(T_(f), S1, S1+16); ln_ = min(h, 5.2*max(run, .22)); q = h-ln_*(1-np.linspace(0, 1, n_))**1.9; c = np.stack([np.interp(q, u, PS[:, i]) for i in (0, 1)], 1); t = np.stack([np.interp(q, u, TS[:, i]) for i in (0, 1)], 1); t /= np.linalg.norm(t, axis=1)[:, None]; nn = np.stack([-t[:, 1], t[:, 0]], 1); v = (h-q)/max(ln_, 1e-6); tip = np.sqrt(np.clip(1-np.clip(1-(h-q)/(wd(h)*1.2), 0, 1)**2, 0, 1))*np.sqrt(np.clip(1-np.clip(1-(q-h+ln_)/.42, 0, 1)**2, 0, 1)); W_ = np.maximum(wd(q), .62*wd(h))*tip*(1.03+.16*np.exp(-((h-q-.5)/.4)**2)*run); H = (.42*np.exp(-((h-q-.46)/.50)**2)*(.35+.65*run)+.10*(1-v)**.7)*tip
        return np.stack([c[:, None, 0]+W_[:, None]*np.cos(aa)*nn[:, None, 0], c[:, None, 1]+W_[:, None]*np.cos(aa)*nn[:, None, 1], .004+H[:, None]*np.sin(aa)**.8], -1).reshape(-1, 3)
    S = [body(f) for f in FR]; b = mesh_obj('wet', S[0], [(i*sg+j, i*sg+j+1, (i+1)*sg+j+1, (i+1)*sg+j) for i in range(n_-1) for j in range(sg-1)], im); shape_anim(b, FR, S) if len(FR) > 1 else None; bake_vis(b, FR, [T_(f) >= S0+1 for f in FR])
    from ten.mark.m01_make import drop_shape
    cap = 40; Q = [(i*cap+j, i*cap+(j+1) % cap, (i+1)*cap+(j+1) % cap, (i+1)*cap+j) for i in range(17) for j in range(cap)]+[tuple(range(17*cap, 18*cap))]; S = [drop_shape(max(0., T_(f)-S0)+1.)*[1.25, 1.25, 1.] for f in FR]; q = mesh_obj('dot', S[0], Q, im); q.location = (*dot, .0); shape_anim(q, FR, S) if len(FR) > 1 else None
    area('front', (6, -34, 26), (0, 0, 0), 22, 1900., '#DCE7FF'); area('strip', (4, 34, 20), (0, 0, 0), 34, 3600., '#FFFFFF', 6)
    p = lambda k: np.array([np.interp(k*L_, u, P[:, i]) for i in (0, 1)])
    global WHERE; WHERE = dict(dot=(q, (0, 0, 0)), top=(q, (float(p(.4)[0]-dot[0]), float(p(.4)[1]-dot[1]), 0)))
    D = 7.0*35/18
    pc = path_cam([(-3, (dot[0]+.05, dot[1]-.25, .52), (dot[0], dot[1]+.02, .2), 0., 35, 16.), (3, (dot[0]+.35, dot[1]-1.7, 1.5), (dot[0]-.05, dot[1]+.55, .1), 5., 35, 16.), (12, (dot[0]+.75, dot[1]-.4, 2.3), (*p(.16), .1), 9., 32, 16.), (21, (dot[0]+1.0, dot[1]+2.9, 2.2), (*p(.44), .1), -4., 32, 16.), (30, (.7, -.9, 4.2), (*p(.74), .1), -13., 33, 15.), (40, (.15, -2.2, D-2.6), (.0, -1.2, 0), -3., 35, 13.), (48, (.05, -2.02, D+2.1), (.05, -1.95, 0), 0., 35, 13.), (62, (.05, -1.92, D+1.6), (.05, -1.87, 0), .6, 35, 13.), (67, (.4, -1.4, D-2.6), (.6, -1.2, 0), 8., 35, 13.)])
    Cam(cam, lambda f: level(pc(T_(f))), FR); return None, lambda f: dict(ev=.24, bloom=.05, vig=.14, contrast=1.13, sat=1.03)
